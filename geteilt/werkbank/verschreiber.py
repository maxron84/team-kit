"""Welle S93 (Kit-BL-667): Ein Wort, das das Kit-Modell immer gleich falsch schreibt.

DER ANLASS (2026-12-28, nachts, die Generalprobe in Flutter)
    Die Todolisten der Probe zeigten dem Menschen „Die gespeicherten To-Da-Einträge sind nicht lesbar.“ In ihren Plänen,
    Tests und Dateien stand, Kopien mitgezählt, 194-mal „To-Da…“ und nur 25-mal „To-Do…“, dazu 26-mal „ToDOS“, auch als
    Name der ersten Liste in der App. Keine Prüfrolle merkte es, und Claude erst beim Lesen des dritten Plans. Eine
    Todoliste ist das erste Projekt des Owners in Flutter. Andere feste Verschreiber gab es darin nicht: Jedes Wort,
    das einem aus der Doku des Kits bis auf einen Buchstaben glich, war selbst richtig.

WAS DAS MODUL TUT
    richten(text, bekannt) setzt das Wort richtig, in jeder Antwort des Modells (lmrest.auftrag) und in dem, was der
    Berater schreibt, denn auch er ist dieses Modell (im_projekt: der Auftrag und ein Frank-Fix). Wie es in der Anfrage
    schon steht, bleibt es: Dann steht es im Code des Projekts, oder es geht gerade um diesen Fehler.
"""
import re
from pathlib import Path

import kitpfade

# To-Da, ToDa, ToDO und ToDOS als eigenes Wort oder vor einem Bindestrich; TODO und Todo sind richtig
VERSCHRIEBEN = re.compile(r"\b(To-?)(?:Da|DO)([sS]?)\b")


def richten(text, bekannt=""):
    """text mit To-Do, ToDo und ToDos; was bekannt schon so schreibt, bleibt."""
    return VERSCHRIEBEN.sub(lambda m: m[0] if m[0] in bekannt else f"{m[1]}Do{m[2].lower()}", text)


def im_projekt(wurzel, text):
    """text gerichtet, außer der Code des Projekts schreibt es selbst so."""
    if not VERSCHRIEBEN.search(text):
        return text
    code = Path(wurzel) / kitpfade.produktivcode()
    return richten(text, "\n".join(p.read_text(encoding="utf-8", errors="replace")
                                   for p in sorted(code.rglob("*")) if p.is_file()))
