"""OpenRouter: entfernte Modelle nur auf Zuruf (BL-13, Teil 2). Der Schlüssel kommt nur aus der Umgebung. Mit
WERKBANK_OPENROUTER (Owner 2026-11-20, Zusatz für eine Maschine ohne GPU) fragen plan, bau, der Testschreiber,
harry, marv, axel und der Consultant OpenRouter statt LM Studio (an, sitzung, auftrag)."""
import http.client
import json
import math
import os
import re
import sys
import tomllib
import urllib.error
import urllib.request
from pathlib import Path

import lmrest
import lmsteuerung
import wege
import zugleich

URL = "https://openrouter.ai/api"
SCHLUESSEL_VARIABLE = "OPENROUTER_API_KEY"
SCHALTER = "WERKBANK_OPENROUTER"
VORGABE_MODELL = "qwen/qwen3.8-27b"
MINDEST_REST_USD = 1.0
FRIST_S = 30


class OpenRouterFalsch(Exception):
    """Schlüssel, Limit, Rest oder Modell passen nicht (Exit 3)."""


class OpenRouterWeg(Exception):
    """OpenRouter nicht erreichbar oder Antwort unlesbar (Exit 4)."""


def einstellung(wurzel):
    """Das Modell aus werkbank.toml, Tabelle [openrouter]; ohne Datei oder Tabelle VORGABE_MODELL."""
    p = Path(wurzel) / wege.DATEI
    if not p.exists():
        return VORGABE_MODELL
    try:
        daten = tomllib.loads(p.read_text(encoding="utf-8-sig"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError, OSError) as e:
        raise OpenRouterFalsch(f"{wege.DATEI} nicht lesbar: {e}")
    if "openrouter" not in daten:
        return VORGABE_MODELL
    tabelle = daten["openrouter"]
    modell = tabelle.get("modell") if isinstance(tabelle, dict) else None
    if not isinstance(modell, str) or not re.fullmatch(r"[\w.-]+/[\w.:-]+", modell):
        raise OpenRouterFalsch(f"{wege.DATEI}: [openrouter] modell muss Anbieter/Modell sein, steht {modell!r}")
    return modell


def schluessel(umgebung=None):
    """Der Schlüssel aus OPENROUTER_API_KEY; er steht in keiner Meldung."""
    umgebung = os.environ if umgebung is None else umgebung
    wert = (umgebung.get(SCHLUESSEL_VARIABLE) or "").strip()
    if not wert:
        raise OpenRouterFalsch(f"{SCHLUESSEL_VARIABLE} fehlt: als Benutzer-Umgebungsvariable setzen, nie ins Repo")
    if not re.fullmatch(r"[!-~]+", wert):
        raise OpenRouterFalsch(f"{SCHLUESSEL_VARIABLE} enthält Leer- oder Steuerzeichen oder Nicht-ASCII: neu setzen")
    return wert


def zusatz(denkstufe):
    """Felder je Anfrage: nur Anbieter ohne Speichern und Training, dazu die Denkstufe."""
    return {"provider": {"data_collection": "deny", "zdr": True}, "reasoning": {"effort": denkstufe}}


def _holen(pfad, schluessel):
    """GET auf OpenRouter mit dem Schlüssel; die Antwort als JSON."""
    anfrage = urllib.request.Request(URL + pfad, headers={"Authorization": f"Bearer {schluessel}"},
                                     method="GET")
    try:
        with urllib.request.urlopen(anfrage, timeout=FRIST_S) as antwort:
            return json.loads(antwort.read().decode("utf-8"))
    except urllib.error.HTTPError as fehler:
        if fehler.code in (401, 402, 403):
            raise OpenRouterFalsch(f"Schlüssel abgelehnt (HTTP {fehler.code})") from None
        raise OpenRouterWeg(f"OpenRouter antwortet mit HTTP {fehler.code}") from None
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException,
            RecursionError) as fehler:
        text = str(fehler).replace(schluessel, "***") if schluessel else str(fehler)
        raise OpenRouterWeg(f"OpenRouter nicht erreichbar oder Antwort unlesbar: {text}") from None


def _zahl(wert):
    return wert if type(wert) in (int, float) and math.isfinite(wert) else None


def konto(schluessel, holen=None):
    """(Limit, Rest, Verbrauch) des Schlüssels in USD; ohne Limit oder unter MINDEST_REST_USD laut (Exit 3)."""
    antwort = (holen or _holen)("/v1/key", schluessel)
    daten = antwort.get("data") if isinstance(antwort, dict) else None
    daten = daten if isinstance(daten, dict) else {}
    limit, rest = _zahl(daten.get("limit")), _zahl(daten.get("limit_remaining"))
    if limit is None:
        raise OpenRouterFalsch("Schlüssel ohne Limit: bei OpenRouter ein Limit setzen")
    if rest is None or rest < MINDEST_REST_USD:
        stand = "unbekannt" if rest is None else f"{rest:.2f} USD"
        raise OpenRouterFalsch(f"Rest {stand}, verlangt sind mindestens {MINDEST_REST_USD:.2f} USD")
    return float(limit), float(rest), float(_zahl(daten.get("usage")) or 0.0)


def modell_da(modell_id, schluessel, holen=None):
    """Gibt es das Modell bei OpenRouter? Sonst laut (Exit 3)."""
    antwort = (holen or _holen)("/v1/models", schluessel)
    liste = antwort.get("data") if isinstance(antwort, dict) else None
    if not isinstance(liste, list) or not any(isinstance(m, dict) and m.get("id") == modell_id for m in liste):
        raise OpenRouterFalsch(f"Modell {modell_id} gibt es bei OpenRouter nicht")


class Sitzung:
    """Wie lmsteuerung.Sitzung, nur entfernt: prüft beim Eintritt Modell, Schlüssel und Rest, lädt nichts."""

    def __init__(self, wurzel, umgebung=None, holen=None):
        self.wurzel = Path(wurzel)
        self.umgebung = umgebung
        self.holen = holen
        self.url = URL
        self.schluessel = None
        self.modell_id = None
        self.name = None
        self.rest_usd = None

    def __enter__(self):
        self.modell_id = einstellung(self.wurzel)
        self.schluessel = schluessel(self.umgebung)
        self.rest_usd = konto(self.schluessel, self.holen)[1]
        modell_da(self.modell_id, self.schluessel, self.holen)
        self.name = "openrouter/" + self.modell_id
        sys.stderr.write(f"[openrouter] modell={self.modell_id} rest={self.rest_usd:.2f} USD\n")
        return self

    def modell(self, schluessel_lokal):
        """Nichts zu laden: 0.0 Sekunden."""
        return 0.0

    def abbruch(self):
        """Nichts aufzuräumen (wie lmsteuerung.Sitzung.abbruch nach Strg+C)."""

    def __exit__(self, art, wert, spur):
        return False


class _Fern(Sitzung):
    """Die Sitzung eines Verbs mit dem Schalter: Fehler beim Öffnen (Schlüssel, Rest, Modell, Netz) kommen als
    lmsteuerung.LmStudioFehler mit „OpenRouter: “ an, wie ein Fehler von LM Studio (Exit 4 mit Grund)."""

    def __enter__(self):
        try:
            return super().__enter__()
        except (OpenRouterFalsch, OpenRouterWeg) as fehler:
            raise lmsteuerung.LmStudioFehler(f"OpenRouter: {fehler}") from None


def an(umgebung=None):
    """Ob der Schalter WERKBANK_OPENROUTER gesetzt ist (nicht leer, nicht 0)."""
    umgebung = os.environ if umgebung is None else umgebung
    return (umgebung.get(SCHALTER) or "").strip() not in ("", "0")


def sitzung(url, wurzel=None):
    """Die Sitzung eines Verbs: mit dem Schalter eine Sitzung von OpenRouter (prüft Modell, Schlüssel und Rest im
    Ordner wurzel, sonst im aktuellen; lädt nichts), sonst lmsteuerung.Sitzung(url=url) wie bisher. Läuft ein Betrieb
    (zugleich.betrieb, Welle S96), hält er Sperre und Modell für alle Schritte."""
    if an():
        return _Fern(wurzel or Path.cwd())
    return zugleich.teil() or lmsteuerung.Sitzung(url=url)


def auftrag(url, modell, text, **werte):
    """lmrest.auftrag wie bisher; mit dem Schalter an OpenRouter: das Modell aus werkbank.toml im aktuellen Ordner,
    der Schlüssel und nur Anbieter ohne Speichern und Training, mit der Denkstufe der Anfrage. Die Größen der
    Anfrage bleiben die des lokalen Modells. Läuft ein Betrieb (Welle S96), geht sie über ihn."""
    if not an():
        betrieb = zugleich.laeuft()
        if betrieb is not None:
            return betrieb.auftrag(modell, text, **werte)
        return lmrest.auftrag(url, modell, text, **werte)
    return lmrest.auftrag(URL, einstellung(Path.cwd()), text, schluessel=schluessel(),
                          zusatz=zusatz(werte.get("denkstufe", "low")), **werte)


def name(modell):
    """Der Name des Modells für das Protokoll: mit dem Schalter openrouter/<Modell aus werkbank.toml>, sonst
    modell."""
    return "openrouter/" + einstellung(Path.cwd()) if an() else modell
