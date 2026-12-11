"""Meldungen der Werkbank auf dem Bildschirm (Kit-BL-425, Skizze H, Welle S16).

Der Owner, 2026-12-11, beim ersten Plan in einem neuen Projekt, als der Bildschirm minutenlang nur `[sperre] erhalten`
zeigte: „Ich möchte aber in Zukunft deutlich mehr Rückmeldungen haben und nicht nur "sperre erhalten".“, auf den Rat,
das Protokoll mit `tail -f` mitzulesen: „Ja eben genau diesen tailen im Terminal ohne dass ich das extra machen muss“,
und: „Und leserlich, INFO ERROR WARNING levels meinetwegen, und sonstiges“.

Je Meldung eine Zeile auf stderr: Uhrzeit, Stufe, in eckigen Klammern wer meldet, dann der Text, etwa
`18:51:47 ERROR   [plan] stufe-1, Versuch 1: fehler (Exit 6), 30 s …`. stdout bleibt frei für das, was ein Verb
ausgibt. Eine Meldung bricht nie einen Lauf ab: Lässt sich stderr nicht schreiben, entfällt sie.
"""
import os
import sys
import time

STUFEN = ("INFO", "WARNING", "ERROR")
PULS_VORGABE_S = 30.0


def zeile(stufe, art, text, zeit=None):
    """Die Zeile ohne Zeilenende; Zeilenumbrüche und Mehrfach-Leerzeichen im Text werden zu einem Leerzeichen."""
    if stufe not in STUFEN:
        raise ValueError(f"stufe muss eines von {STUFEN} sein, nicht {stufe!r}")
    uhr = time.strftime("%H:%M:%S", time.localtime(zeit))
    return f"{uhr} {stufe:<7} [{art}] {' '.join(str(text).split())}"


def melde(stufe, art, text):
    z = zeile(stufe, art, text) + "\n"
    strom = sys.stderr
    try:
        try:
            strom.write(z)
        except UnicodeEncodeError:  # eine Konsole ohne UTF-8 (Windows): ersetzen statt abbrechen
            kodierung = getattr(strom, "encoding", None) or "ascii"
            strom.write(z.encode(kodierung, "replace").decode(kodierung))
        strom.flush()
    except (OSError, ValueError, AttributeError, LookupError):
        pass


def info(art, text):
    melde("INFO", art, text)


def warnung(art, text):
    melde("WARNING", art, text)


def fehler(art, text):
    melde("ERROR", art, text)


def puls_s():
    """Abstand der Lebenszeichen während einer Antwort des Modells in Sekunden: WERKBANK_PULS_S, Vorgabe 30; 0 schaltet
    sie ab, ein unlesbarer Wert gilt als Vorgabe."""
    try:
        wert = float(os.environ.get("WERKBANK_PULS_S", PULS_VORGABE_S))
    except ValueError:
        return PULS_VORGABE_S
    return wert if wert > 0 else 0.0
