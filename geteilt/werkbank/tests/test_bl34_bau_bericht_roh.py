"""Abnahme K25, Stufe 10 (BL-34): Der Bericht zeigt bei einem Versuch ohne Antwort, dessen Messung Rohtext oder Ende
des Denkens trägt, beides nach der Antwort des Modells; sonst wie bisher. Lauf als Attrappe."""
from datetime import datetime
from types import SimpleNamespace

import bau
from modellwahl import MODELL_TURBO

AUFTRAG = SimpleNamespace(plan="plans/p.md", stufe=1, titel="t")
ROH = "KEIN FUND\n<" + "/think>"


def _text(v):
    lauf = SimpleNamespace(versuche=[v], laden_s=None, modelle=["lokal/m"], kopf="abc", text="AUFTRAG",
                           modell=MODELL_TURBO, zurueckgelegt=[])
    return bau._bericht_text(lauf, AUFTRAG, v.grund, datetime.now().astimezone())


def _versuch(messung, ergebnis=None):
    v = bau._Versuch(1, None)
    v.grund = "Versuch 1: Antwort unbrauchbar: leere Antwort"
    v.messung, v.ergebnis = messung, ergebnis
    return v


def test_leere_antwort_mit_rohtext_und_denken():
    text = _text(_versuch(SimpleNamespace(roh=ROH, denken="ENDE DES DENKENS", prompt_token=1)))
    assert "\nRohtext vor dem Bereinigen:\n\n```\n" + ROH + "\n```\n" in text
    assert "\nEnde des Denkens:\n\n```\nENDE DES DENKENS\n```\n" in text
    assert text.index("Antwort des Modells:") < text.index("Rohtext vor dem") < text.index("Angewendeter Diff:")


def test_ohne_rohtext_oder_mit_antwort_wie_bisher():
    assert "Rohtext vor dem" not in _text(_versuch(SimpleNamespace(prompt_token=1)))
    mit = SimpleNamespace(roh=ROH, denken="d", text="KEIN FUND", prompt_token=1)
    assert "Rohtext vor dem" not in _text(_versuch(mit, ergebnis=mit))
