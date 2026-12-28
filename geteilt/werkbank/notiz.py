"""Notiz fuer einzelne Dateien: Auftrag bauen, ans Modell schicken, Notiz und Protokoll schreiben."""

import hashlib
import json
import time
from datetime import datetime
from pathlib import Path

import bauauftrag
import lmrest
import protokoll
import textmass
from lmsteuerung import LmStudioFehler
from modellwahl import Abgelehnt, waehle

DENKSTUFE = "medium"
MAX_TOKEN = {"bild": 4096, "text": 8192}
VERSUCHE = 3

# Zeichen fuer Zeichen wie in pruefstand/material_probe.py (BILD_NOTIZ, TEXT_NOTIZ).
BILD_AUFTRAG = """Du bekommst ein Bild aus dem Eingangsordner eines Softwareprojekts. Schreib daraus eine Notiz für den Architekten des Projekts, auf Deutsch, in Markdown, mit genau diesen drei Abschnitten:

## Was es ist
Ein bis zwei Sätze: Art des Bildes (Foto, Scan, Bildschirmfoto, Tabelle, Handschrift …) und worum es geht.

## Abschrift
Der gesamte lesbare Text im Bild, wörtlich und in der Sprache des Bildes, in der Reihenfolge des Bildes. Tabellen als Markdown-Tabelle. Unleserliches als [unleserlich].

## Angaben
Alle konkreten Angaben als Liste: Zahlen, Beträge, Termine, Namen, Kennungen, Dateinamen, Fehlermeldungen.

Erfinde nichts, was nicht im Bild steht."""

TEXT_AUFTRAG = """Du bekommst einen langen Text aus dem Eingangsordner eines Softwareprojekts. Schreib daraus eine Notiz für den Architekten des Projekts, auf Deutsch, in Markdown, mit genau diesen vier Abschnitten:

## Worum es geht
Drei bis fünf Sätze.

## Gliederung
Die Hauptteile des Textes als Liste, je eine Zeile.

## Angaben
Jede Angabe, die im Text ausdrücklich als wichtig markiert ist, wörtlich; dazu die wichtigsten Fristen, Beträge, Namen und Kennungen als Liste.

## Offene Fragen
Was der Text offen lässt, höchstens fünf Punkte.

Erfinde nichts, was nicht im Text steht.

--- TEXT ---
"""


class NotizpfadAusserhalb(Abgelehnt):
    """Der Notizpfad läge außerhalb des Notizordners."""


def _relativ(datei, raw):
    """Pfad relativ zum Eingang, ausserhalb extern/<kurzhash des Pfads>/<name>."""
    absolut = Path(datei).resolve()
    try:
        return absolut.relative_to(Path(raw).resolve())
    except ValueError:
        kurz = hashlib.sha256(str(absolut).casefold().encode("utf-8")).hexdigest()[:10]
        return Path("extern") / kurz / absolut.name


def notizpfad(datei, raw, notizen):
    """notizen/<pfad>.md; Pfad relativ zum Eingang, ausserhalb extern/<kurzhash des Pfads>/<name>."""
    datei = Path(datei)
    if ".." in datei.parts:
        raise NotizpfadAusserhalb(f"Notizpfad läge außerhalb des Notizordners: {datei}")
    relativ = _relativ(datei, raw)
    ziel = (Path(notizen).resolve() / relativ).with_name(relativ.name + ".md")
    try:
        ziel.relative_to(Path(notizen).resolve())
    except ValueError:
        raise NotizpfadAusserhalb(
            f"Notizpfad läge außerhalb des Notizordners: {datei}") from None
    return ziel, relativ.as_posix()


def protokoll_quelle(datei, raw):
    """Quelle fuers Protokoll: dieselbe Form wie im Notizkopf (notizpfad), auch ausserhalb des Eingangs."""
    try:
        return _relativ(datei, raw).as_posix()
    except OSError:
        return str(datei)


def ist_aktuell(datei, raw, notizen):
    """Wahr, wenn zur Datei eine Notiz liegt, deren sha256 im Kopf zur Quelle passt."""
    try:
        ziel, _ = notizpfad(datei, raw, notizen)
        zeilen = ziel.read_text(encoding="utf-8").splitlines()
        pruefsumme = hashlib.sha256(Path(datei).read_bytes()).hexdigest()
    except (OSError, UnicodeDecodeError, Abgelehnt):
        return False
    if not zeilen or zeilen[0] != "---":
        return False
    for zeile in zeilen[1:]:
        if zeile == "---":
            break
        name, _, wert = zeile.partition(": ")
        if name == "sha256":
            return wert == json.dumps(pruefsumme)
    return False


def offene_dateien(raw, notizen):
    """Alle Dateien unter dem Eingang ohne aktuelle Notiz; Verstecktes wird uebergangen."""
    wurzel = Path(raw)
    gefunden = []
    for pfad in sorted(wurzel.rglob("*")):
        relativ = pfad.relative_to(wurzel)
        if any(teil.startswith(".") for teil in relativ.parts) or not pfad.is_file():
            continue
        if not ist_aktuell(pfad, raw, notizen):
            gefunden.append(pfad)
    return gefunden


def baue_auftrag(pfad, art):
    """Gibt (Text, Bilder) des Auftrags zurueck."""
    if art == "bild":
        return BILD_AUFTRAG, [pfad]
    return TEXT_AUFTRAG + Path(pfad).read_text(encoding="utf-8"), []


def kopf(**felder):
    zeilen = ["---"]
    for name, wert in felder.items():
        zeilen.append(f"{name}: {json.dumps(wert, ensure_ascii=False)}")
    zeilen.append("---")
    return "\n".join(zeilen) + "\n\n"


def notizfehler(text):
    """Liste der Fehler; leer heißt in Grenzen. \\r\\n zählt wie \\n."""
    text = text.replace("\r\n", "\n")
    zeilen = text.split("\n")
    gefiltert = []
    in_abschrift = False
    for zeile in zeilen:
        if in_abschrift:
            if zeile.startswith("## "):
                in_abschrift = False
                gefiltert.append(zeile)
            continue
        if zeile.strip() == "## Abschrift":
            in_abschrift = True
            continue
        gefiltert.append(zeile)
    gemessen = "\n".join(gefiltert)
    masse = textmass.mass(gemessen)
    token = masse["token"]
    woerter_je_satz = masse["woerter_je_satz"]
    fehler = []
    if token > textmass.GRENZE_KURZ:
        fehler.append(f"Token: {token}, höchstens {textmass.GRENZE_KURZ}")
    if woerter_je_satz > textmass.SATZ_WOERTER:
        fehler.append(f"Wörter je Satz: {woerter_je_satz}, höchstens {textmass.SATZ_WOERTER}")
    return fehler


def erzeuge(datei, raw, notizen, url, sitzung_fn):
    """Eine Notiz erzeugen. Wirft Abgelehnt oder die Fehler des REST-Kerns.

    `sitzung_fn()` liefert die Sitzung und wird erst nach der Pruefung der Eingabe
    gerufen: eine abgelehnte Datei startet nie den Server. Jeder Ausgang schreibt
    genau eine Protokollzeile.
    """
    start = time.monotonic()
    roh = {"quelle": protokoll_quelle(datei, raw)}
    try:
        wahl = waehle(datei)
        ziel, quelle = notizpfad(datei, raw, notizen)
    except Abgelehnt as grund:
        protokoll.anhaengen(notizen, ergebnis="abgelehnt", grund=str(grund), exit=3, **roh)
        raise
    roh.update(quelle=quelle, art=wahl.art, modell=wahl.modell)
    laden_s = None
    sum_prompt = sum_ausgabe = sum_denk = 0
    sum_einlesen = sum_erzeugen = 0.0
    try:
        text, bilder = baue_auftrag(datei, wahl.art)
        pruefsumme = hashlib.sha256(Path(datei).read_bytes()).hexdigest()
        sitzung = sitzung_fn()
        sitzung.bild = bool(bilder)  # Welle S96 (Kit-BL-694): nur für ein Bild lädt der Teil für Bilder mit
        laden_s = sitzung.modell(wahl.modell)
        antwort = None
        fehler = []
        for versuch in range(1, VERSUCHE + 1):
            if versuch == 1:
                auftrag_text = text
            else:
                auftrag_text = bauauftrag.wiederholung_menschen(
                    text, antwort, fehler, wahl.modell)
            ergebnis = lmrest.auftrag(
                url, wahl.modell, auftrag_text, bilder,
                max_tokens=MAX_TOKEN[wahl.art], denkstufe=DENKSTUFE,
            )
            sum_prompt += ergebnis.prompt_token
            sum_ausgabe += ergebnis.ausgabe_token
            sum_denk += ergebnis.denk_token
            sum_einlesen += ergebnis.einlesen_s
            sum_erzeugen += ergebnis.erzeugen_s
            antwort = ergebnis.text
            fehler = notizfehler(antwort)
            if not fehler:
                break
        if fehler:
            raise lmrest.AntwortUnbrauchbar(
                f"Notiz nach {VERSUCHE} Versuchen zu lang: {'; '.join(fehler)}")
        sekunden = round(time.monotonic() - start, 2)
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(
            kopf(
                quelle=quelle, sha256=pruefsumme, modell=wahl.modell,
                erstellt=datetime.now().astimezone().isoformat(timespec="seconds"),
                sekunden=sekunden, prompt_token=sum_prompt,
                ausgabe_token=sum_ausgabe, denk_token=sum_denk,
            ) + antwort + "\n",
            encoding="utf-8", newline="\n",
        )
    except lmrest.AntwortUnbrauchbar as fehler:
        if sum_prompt or sum_ausgabe or sum_einlesen or sum_erzeugen:
            # bezahlte, verworfene Versuche (HM-81): Summen wie in der Erfolgszeile
            roh.update(laden_s=round(laden_s or 0.0, 2),
                       einlesen_s=round(sum_einlesen, 2), erzeugen_s=round(sum_erzeugen, 2),
                       prompt_token=sum_prompt, ausgabe_token=sum_ausgabe, denk_token=sum_denk)
        protokoll.anhaengen(notizen, ergebnis="fehler", grund=str(fehler), exit=5,
                            sekunden=round(time.monotonic() - start, 2), **roh)
        raise
    except KeyboardInterrupt:
        protokoll.anhaengen(notizen, ergebnis="fehler", grund="abgebrochen (Strg+C)", exit=130,
                            sekunden=round(time.monotonic() - start, 2), **roh)
        raise
    except Exception as fehler:
        code = 4 if isinstance(fehler, (lmrest.ServerNichtErreichbar, LmStudioFehler)) else 1
        protokoll.anhaengen(notizen, ergebnis="fehler", grund=str(fehler), exit=code,
                            sekunden=round(time.monotonic() - start, 2), **roh)
        raise
    protokoll.anhaengen(
        notizen, ergebnis="ok", exit=0, sekunden=sekunden, laden_s=round(laden_s, 2),
        einlesen_s=round(sum_einlesen, 2), erzeugen_s=round(sum_erzeugen, 2),
        prompt_token=sum_prompt, ausgabe_token=sum_ausgabe,
        denk_token=sum_denk, **roh,
    )
    return ziel
