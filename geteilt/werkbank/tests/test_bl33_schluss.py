"""Abnahme K26, Stufe 10 (BL-33): schluss entlädt unter der Sperre jedes Modell aus der Zustandsdatei, das noch geladen
ist, lädt jedes verdrängte ohne --ttl zurück und löscht die Datei; ein fremdes Modell bleibt. Ist die Sperre belegt:
LmStudioFehler, nichts geändert. Unter tmp_path."""
import json
from pathlib import Path

import pytest

import lmsteuerung

LMS = str(Path(__file__).resolve().parent / "attrappe_lms.py")


def _lms(tmp_path, monkeypatch, geladen):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": False, "geladen": geladen, "aufrufe": []}))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    return zustand


def test_entlaedt_eigene_und_laedt_verdraengte_zurueck(tmp_path, monkeypatch):
    zustand = _lms(tmp_path, monkeypatch, ["eigen", "fremd"])
    lmsteuerung.zustand_schreiben({"geladen": ["eigen", "weg"], "verdraengt": ["hand"]})
    assert lmsteuerung.schluss(LMS) == (["eigen"], ["hand"])
    z = json.loads(zustand.read_text())
    assert sorted(z["geladen"]) == ["fremd", "hand"]
    assert [a for a in z["aufrufe"] if a[:1] in (["load"], ["unload"])] == [["unload", "eigen"],
                                                                             ["load", "hand", "--yes"]]
    assert not lmsteuerung.zustand_pfad().exists()


def test_ohne_zustand_nichts_zu_tun(tmp_path, monkeypatch):
    zustand = _lms(tmp_path, monkeypatch, ["fremd"])
    assert lmsteuerung.schluss(LMS) == ([], [])
    assert json.loads(zustand.read_text())["geladen"] == ["fremd"]


def test_sperre_belegt(tmp_path, monkeypatch):
    zustand = _lms(tmp_path, monkeypatch, ["eigen"])
    lmsteuerung.zustand_schreiben({"geladen": ["eigen"], "verdraengt": []})
    sperre = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    try:
        with pytest.raises(lmsteuerung.LmStudioFehler, match="Sperre"):
            lmsteuerung.schluss(LMS)
    finally:
        lmsteuerung._sperre_geben(sperre)
    assert json.loads(zustand.read_text())["geladen"] == ["eigen"]
    assert lmsteuerung.zustand_lesen()["geladen"] == ["eigen"]
