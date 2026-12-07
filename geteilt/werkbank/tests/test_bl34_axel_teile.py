"""Abnahme K25, Stufe 25 (BL-34): axel.teiltexte macht je Gruppe von Franks Versuchen einen Auftrag (höchstens TEILE,
TEIL am Ende, unter zwei Versuchen keinen); axel._teile fragt je Teil über sweep.suche, schreibt je Versuch eine
Zeile im Protokoll und nimmt die erste Akte in Form, sonst die erste brauchbare Antwort; ohne Antwort oder ohne Teile
(None, Grund). Modell als Attrappe, unter tmp_path."""
from types import SimpleNamespace

import axel
import protokoll

LISTE = [(1, "A1", "E1"), (2, "A2", "E2"), (3, "A3", "E3")]
AKTE = ("### Ursache\nCode: add zieht ab.\n### Warum Franks Versuche scheiterten\nDer Test verlangt False.\n"
        "### Fix-Plan\n1. add addiert.\n")
LEER = "Antwort unbrauchbar: leere Antwort"
PLAN = "plans/frank/hm-7.md"


def _erg(text):
    return SimpleNamespace(text=text, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50, denk_token=10)


def _suche(monkeypatch, runden):
    texte = []

    def suche(url, modell, text):
        texte.append(text)
        return runden.pop(0)
    monkeypatch.setattr(axel.sweep, "suche", suche)
    return texte


def test_teiltexte_je_versuch():
    texte = axel.teiltexte({"block": "b"}, "m", "tests/t.py", "", LISTE, {"src/a.py": "x = 1\n"})
    assert len(texte) == 3 and "=== VERSUCH 1 ===" in texte[0] and "=== VERSUCH 2 ===" not in texte[0]
    assert texte[2].endswith(axel.TEIL.format(k=3, n=3, nummern="3"))
    assert axel.teiltexte({"block": "b"}, "m", "tests/t.py", "", LISTE[:1], {}) == []


def test_erste_akte_aus_den_teilen(monkeypatch, tmp_path):
    _suche(monkeypatch, [[(_erg(""), LEER, 1.0), (_erg(""), LEER, 1.0)], [(_erg(AKTE), "", 1.0)]])
    erg, grund = axel._teile("u", "m", ["T1", "T2"], tmp_path / "n", PLAN, "x")
    assert erg.text == AKTE and grund == ""
    quellen = [z["quelle"] for z in protokoll.lies(tmp_path / "n")]
    assert quellen == [f"{PLAN}#akte-teil-1"] * 2 + [f"{PLAN}#akte-teil-2"]


def test_brauchbar_ohne_form_und_ohne_antwort(monkeypatch, tmp_path):
    _suche(monkeypatch, [[(_erg("Keine Ahnung."), "", 1.0)], [(_erg("Auch nicht."), "", 1.0)]])
    erg, grund = axel._teile("u", "m", ["T1", "T2"], tmp_path / "n", PLAN, "x")
    assert (erg.text, grund) == ("Keine Ahnung.", "")
    _suche(monkeypatch, [[(_erg(""), LEER, 1.0)], [(_erg(""), LEER, 1.0)]])
    assert axel._teile("u", "m", ["T1", "T2"], tmp_path / "n", PLAN, "x") == (
        None, f"auch in Teilen ohne Antwort (Teil 2 von 2): {LEER}")
    assert axel._teile("u", "m", [], tmp_path / "n", PLAN, LEER) == (None, f"{LEER}; nicht in Teile zerlegbar")
