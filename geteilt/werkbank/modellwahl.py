"""Modellwahl: welches Modell nimmt welche Datei, oder warum wird sie abgelehnt."""

import re
from dataclasses import dataclass
from pathlib import Path

import einstellungen

# Die Plätze nach Zweck (K29, BL-36): Turbo mit 44K und groß mit 72K.
# Seit Welle S30 (Kit-BL-455) kommen sie aus den Einstellungen dieses Rechners (werkbank.py einstellen); die Vorgabe
# ist die von vorher.
_WERTE = einstellungen.geltend()[0]
MODELL_TURBO = _WERTE["turbo"]
MODELL_GROSS = _WERTE["modell"]
MODELL_128K = "lokal/qwen3.8-27b-gsq-rco-128k"  # nur der Consultant in Cline, mit Auslagerung; nie notiz oder bau

# Was eine Notiz an Text höchstens trägt: das Fenster weniger dem Platz für die Antwort (Vorgabe 36000 und 64000).
GRENZE_TURBO_TOKEN = _WERTE["turbo_fenster"] - 9056
GRENZE_GROSS_TOKEN = _WERTE["fenster"] - 9728
BYTE_JE_TOKEN = 3.5

TON = {".wav", ".mp3", ".m4a", ".ogg", ".flac"}
BILD = {".png", ".jpg", ".jpeg", ".gif"}
BILD_ABGELEHNT = {".bmp", ".tif", ".tiff", ".webp", ".heic"}
BILD_KOPF = {
    ".png": (b"\x89PNG\r\n\x1a\n",),
    ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",),
    ".gif": (b"GIF87a", b"GIF89a"),
}
BILD_MAX_BYTE = 20 * 1024 * 1024
TEXT = {".txt", ".md", ".markdown", ".csv", ".json", ".log"}


class Abgelehnt(Exception):
    """Exit 3: die Eingabe wird nicht verarbeitet; der Text nennt den Grund."""


@dataclass
class Wahl:
    modell: str
    art: str


def waehle(pfad):
    pfad = Path(pfad)
    if not pfad.is_file():
        raise Abgelehnt(f"Datei fehlt: {pfad}")
    endung = pfad.suffix.lower()
    if endung in TON:
        raise Abgelehnt("Ton geht über LM Studio nicht (Strang C, noch nicht gebaut)")
    if endung in BILD_ABGELEHNT:
        raise Abgelehnt("Bildformat nicht unterstützt — als PNG oder JPEG ablegen")
    groesse = pfad.stat().st_size
    if endung in BILD:
        if groesse == 0:
            raise Abgelehnt("leere Datei")
        if groesse > BILD_MAX_BYTE:
            raise Abgelehnt(f"Bild zu groß (über {BILD_MAX_BYTE // 1024 // 1024} MB)")
        try:
            with pfad.open("rb") as strom:
                kopf = strom.read(8)
        except OSError as fehler:
            raise Abgelehnt(f"Bild nicht lesbar: {fehler.strerror or fehler}") from None
        if not kopf.startswith(BILD_KOPF[endung]):
            raise Abgelehnt(
                f"Inhalt passt nicht zur Endung {endung} — als PNG oder JPEG ablegen"
            )
        return Wahl(MODELL_TURBO, "bild")
    if endung in TEXT:
        if groesse == 0:
            raise Abgelehnt("leere Datei")
        try:
            pfad.read_bytes().decode("utf-8")
        except UnicodeDecodeError:
            raise Abgelehnt("Text ist nicht als UTF-8 lesbar") from None
        token = groesse / BYTE_JE_TOKEN
        if token <= GRENZE_TURBO_TOKEN:
            return Wahl(MODELL_TURBO, "text")
        if token <= GRENZE_GROSS_TOKEN:
            return Wahl(MODELL_GROSS, "text")
        raise Abgelehnt(
            f"zu lang für diese Fassung (über {GRENZE_GROSS_TOKEN:,} Token; "
            "Bonsai oder Zerlegen: später)".replace(",", ".")
        )
    raise Abgelehnt(f"Art nicht unterstützt: {endung or 'ohne Endung'}")


_EINTRAG = re.compile(r"lokal/.+-(\d+k)(-turbo)?")


def kurzname(schluessel):
    """Kurzname eines festen Eintrags für Bericht und Klartext: lokal/…-44k-turbo heißt Turbo, lokal/…-72k
    heißt 72K; jeder andere Schlüssel bleibt, wie er ist."""
    m = _EINTRAG.fullmatch(schluessel)
    if m is None:
        return schluessel
    return "Turbo" if m.group(2) else m.group(1).upper()
