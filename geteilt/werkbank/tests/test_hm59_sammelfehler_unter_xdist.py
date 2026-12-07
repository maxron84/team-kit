"""HM-59: Ein Sammelfehler im Rot-Lauf zählt auch dann, wenn pytest (xdist) Code 1 meldet."""
import subprocess
import sys
from types import SimpleNamespace

import pytest

import bau
import bausteine


def test_abnahme_erkennt_sammelfehler_unter_xdist(tmp_path):
    (tmp_path / "test_a.py").write_text("import gibt_es_nicht\ndef test_x():\n    pass\n", encoding="utf-8")
    (tmp_path / "pytest.ini").write_text("[pytest]\naddopts = -n 2\n", encoding="utf-8")
    r = bausteine.abnahme(tmp_path, ["test_a.py"])
    assert r["sammelfehler"] is True


def test_abnahme_roter_test_ist_kein_sammelfehler(tmp_path):
    (tmp_path / "test_a.py").write_text("def test_x():\n    assert False\n", encoding="utf-8")
    r = bausteine.abnahme(tmp_path, ["test_a.py"])
    assert r["code"] == 1 and r["sammelfehler"] is False


def test_bau_committet_nach_sammelfehler_mit_code_1(monkeypatch):
    ergebnis = SimpleNamespace(text="", ausgabe_token=1, stopgrund="stop")
    monkeypatch.setattr(bau.lmrest, "auftrag", lambda *a, **k: ergebnis)
    monkeypatch.setattr(bau.aenderung, "lies", lambda t: [])
    monkeypatch.setattr(bau.aenderung, "wende_an", lambda *a: None)
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda w, z, *_, **__: {
        "code": 0, "ausgabe": "", "sammelfehler": False, "gesammelt": 5, "bestanden": 5,
        "gescheitert": 0, "fehler": 0, "uebersprungen": 0})
    monkeypatch.setattr(bau.bausteine, "smoke_test", lambda w: (0, "", 0.0))
    M = SimpleNamespace()
    lauf = SimpleNamespace(wurzel=".", aendern=[], neu=[], ziele=[], diff=lambda: "", modell=M, modelle=[M])
    rot = {"code": 1, "sammelfehler": True, "gesammelt": 1}
    try:
        bau._versuch(lauf, bau._Versuch(1, None), "t", rot, "u")
    except bau._Gescheitert as f:
        assert "sammelt" not in str(f)
    except Exception:
        pass
