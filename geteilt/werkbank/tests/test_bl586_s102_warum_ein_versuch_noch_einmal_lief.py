"""Welle S102 (Kit-BL-586): Warum ein Test neu geschrieben wurde und was eine Runde entschied, steht im Protokoll.

Im ersten Projekt in JavaScript dauerte der Plan von Kaskade 3 31 Minuten, zwei Drittel davon die Tests. Das Terminal
zeigte „Versuch 2: ok“ und „runde-1: ok“; ob die Zeit nötig war, ließ sich danach nicht mehr sagen.
"""
import json

import abnahmetest
import lmrest
import openrouter
import planer
import protokoll

GUT = "```python\ndef test_eins():\n    assert 1 == 1\n```\n"
LEER = "```python\ndef test_eins():\n    pass\n```\n"


def _erg(text):
    return lmrest.Ergebnis(text=text, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0, erzeugen_s=0.0,
                           stopgrund="stop", modell="m")


def _drehbuch(monkeypatch, *antworten):
    folge = list(antworten)

    def auftrag(*_, **__):
        a = folge.pop(0)
        if isinstance(a, Exception):
            raise a
        return _erg(a)
    monkeypatch.setattr(openrouter, "auftrag", auftrag)
    return folge


def test_jeder_abgelehnte_versuch_nennt_die_stelle_und_den_grund(monkeypatch):
    rest = _drehbuch(monkeypatch, LEER, lmrest.AntwortUnbrauchbar("leere Antwort"), GUT)
    erg = abnahmetest.test_schreiben("u", planer.MODELL, "Datei tests/test_k1_stufe1.py", pruefen=lambda test: [])
    assert erg["text"] and not rest and erg["versuche"] == 3
    form, unbrauchbar = erg["gruende"]
    assert form.startswith("Form: ") and unbrauchbar == "Antwort unbrauchbar: leere Antwort"
    satz = abnahmetest._abgelehnt(erg["gruende"])
    assert satz.startswith("abgelehnt: Versuch 1, Form: ") and "; Versuch 2, Antwort unbrauchbar" in satz


def test_die_probe_nennt_sich_und_ein_langer_grund_wird_eine_kurze_zeile(monkeypatch):
    _drehbuch(monkeypatch, GUT, GUT)
    gruende = iter([["Der Test ist rot:\n" + "x" * 400], []])
    erg = abnahmetest.test_schreiben("u", planer.MODELL, "Datei tests/test_k1_stufe1.py", pruefen=lambda test: next(gruende))
    assert len(erg["gruende"]) == 1 and erg["gruende"][0].startswith("Probe: Der Test ist rot: xxx")
    assert "\n" not in erg["gruende"][0] and len(erg["gruende"][0]) < 180


def test_ohne_ablehnung_bleibt_alles_wie_es_war(monkeypatch):
    _drehbuch(monkeypatch, GUT)
    erg = abnahmetest.test_schreiben("u", planer.MODELL, "Datei tests/test_k1_stufe1.py")
    assert "gruende" not in erg and abnahmetest._abgelehnt([]) == ""


def test_eine_runde_schreibt_ihr_urteil_ins_protokoll_und_ins_terminal(monkeypatch, tmp_path, capsys):
    _drehbuch(monkeypatch, "egal")
    wert, fehler = planer.fragen("u", "Frage", lambda t: ("Test", "Er verlangt\neinen Text, den keiner zusagte.", None),
                                 tmp_path, "plans/k1.md#runde-2",
                                 sagen=lambda g: f"Urteil {g[0]}: {' '.join(str(g[1]).split())[:200]}")
    assert wert[0] == "Test" and fehler == []
    zeile = json.loads((tmp_path / protokoll.DATEINAME).read_text(encoding="utf-8"))
    assert (zeile["ergebnis"], zeile["grund"]) == ("ok", "Urteil Test: Er verlangt einen Text, den keiner zusagte.")
    schirm = capsys.readouterr()
    assert "runde-2, Versuch 1: ok" in schirm.err + schirm.out and "Urteil Test: Er verlangt" in schirm.err + schirm.out
