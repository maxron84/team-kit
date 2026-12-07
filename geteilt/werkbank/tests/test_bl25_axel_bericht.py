"""Abnahme K24, Stufe 10 (BL-25): axel liest aus dem Bericht von bau Franks Versuche (Antwort des Modells, Ende der
Testausgabe) bis zum Abschnitt Der erste Auftrag, nimmt den neuesten Bericht zum Fund und vergibt die nächste Nummer
AX-<n>. Der Bericht entsteht mit bau._bericht_text aus Attrappen; unter tmp_path."""
import os
from datetime import datetime
from types import SimpleNamespace

import axel
import bau

ANTWORT = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"
ZAUN_IM_TEXT = "Erst so:\n```python\nx = 1\n```\n" + ANTWORT


def _versuch(nr, antwort, ausgabe):
    ergebnis = None if antwort is None else SimpleNamespace(text=antwort, prompt_token=100)
    return SimpleNamespace(nummer=nr, ergebnis=ergebnis, grund=f"Versuch {nr}: Abnahme bleibt rot (Code 1)",
                           diff="--- a/src/rechner.py\n+++ b/src/rechner.py\n", ausgabe=ausgabe, max_tokens=16384,
                           sekunden=lambda: 1.0)


def _bericht(versuche):
    lauf = SimpleNamespace(versuche=versuche, laden_s=0.5, modelle=["lokal/m"], kopf="abc1234", modell="lokal/m",
                           text="## Versuch 9\n\nAntwort des Modells:\n\n```\nfalsch\n```\n", zurueckgelegt=[],
                           ablage=lambda: "x")
    auftrag = SimpleNamespace(plan="plans/frank/hm-7.md", stufe=1, titel="add zieht ab (HM-7)")
    return bau._bericht_text(lauf, auftrag, "Versuch 3: Abnahme bleibt rot", datetime(2026, 11, 4, 20, 0).astimezone())


def test_versuche_aus_dem_bericht():
    text = _bericht([_versuch(1, ANTWORT, "F  [100%]\nE   assert 5 == -1\n"), _versuch(2, None, ""),
                     _versuch(3, ZAUN_IM_TEXT, "x" * 2000)])
    liste = axel.versuche(text)
    assert [n for n, _, _ in liste] == [1, 3]
    assert liste[0][1:] == (ANTWORT.rstrip("\n"), "F  [100%]\nE   assert 5 == -1")
    assert liste[1][1] == ZAUN_IM_TEXT.rstrip("\n") and liste[1][2] == "x" * axel.AUSGABE_ENDE


def test_ohne_versuche_leer():
    assert axel.versuche("# Übergabe\n\n## Letzter Grund\n\n```\nrot\n```\n") == []
    assert axel.versuche(_bericht([_versuch(1, None, "")])) == []


def test_neuester_bericht_zum_fund(tmp_path):
    ordner = tmp_path / "protokoll-notizen" / "bau"
    ordner.mkdir(parents=True)
    alt, neu = ordner / "hm-7-stufe-1-20261104-100000.md", ordner / "hm-7-stufe-1-20261104-090000.md"
    alt.write_text("alt", encoding="utf-8")
    neu.write_text("neu", encoding="utf-8")
    os.utime(alt, ns=(1_000_000_000, 1_000_000_000))
    os.utime(neu, ns=(2_000_000_000, 2_000_000_000))
    (ordner / "hm-70-stufe-1-20261104-110000.md").write_text("fremd", encoding="utf-8")
    assert axel.bericht("HM-7") == neu
    assert axel.bericht("HM-9") is None


def test_naechste_nummer(tmp_path):
    assert axel.nummer(tmp_path) == "AX-1"
    akten = tmp_path / "plans" / "ermittlungsakten"
    akten.mkdir(parents=True)
    for name in ("AX-1.md", "AX-12.md", "AX-x.md", "AX-3.txt", ".gitkeep"):
        (akten / name).write_text("x", encoding="utf-8")
    assert axel.nummer(tmp_path) == "AX-13"
