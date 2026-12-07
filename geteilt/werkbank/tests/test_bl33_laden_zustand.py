"""Abnahme K26, Stufe 7 (BL-33): laden gibt mit leerlauf_s --ttl an lms weiter, ohne wie bisher nicht; LEERLAUF_S ist
900. Die Zustandsdatei liegt neben der Sperre (.json); zustand_lesen liefert zwei Listen, auch ohne Datei oder bei
kaputter Datei, zustand_schreiben löscht sie, wenn beide leer sind. Unter tmp_path."""
import json
import os
from pathlib import Path

import lmsteuerung

LMS = str(Path(__file__).resolve().parent / "attrappe_lms.py")


def test_laden_mit_und_ohne_leerlauf(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    lmsteuerung.laden(LMS, "m1", lmsteuerung.LEERLAUF_S)
    lmsteuerung.laden(LMS, "m2")
    assert lmsteuerung.LEERLAUF_S == 900
    assert json.loads(zustand.read_text())["aufrufe"] == [["load", "m1", "--yes", "--ttl", "900"],
                                                          ["load", "m2", "--yes"]]


def test_zustandsdatei_neben_der_sperre():
    assert lmsteuerung.zustand_pfad() == Path(os.environ["WERKBANK_SPERRE"]).with_suffix(".json")


def test_lesen_ohne_datei_und_kaputt(capsys):
    pfad = lmsteuerung.zustand_pfad()
    assert lmsteuerung.zustand_lesen() == {"geladen": [], "verdraengt": []}
    pfad.write_text("{kaputt", encoding="utf-8")
    assert lmsteuerung.zustand_lesen() == {"geladen": [], "verdraengt": []}
    assert "[lms] Zustand nicht lesbar" in capsys.readouterr().err
    pfad.write_text(json.dumps({"geladen": ["a", 3], "verdraengt": "b"}), encoding="utf-8")
    assert lmsteuerung.zustand_lesen() == {"geladen": ["a"], "verdraengt": []}


def test_schreiben_und_leer_heisst_weg():
    lmsteuerung.zustand_schreiben({"geladen": ["m1"], "verdraengt": ["h"]})
    assert lmsteuerung.zustand_lesen() == {"geladen": ["m1"], "verdraengt": ["h"]}
    lmsteuerung.zustand_schreiben({"geladen": [], "verdraengt": []})
    assert not lmsteuerung.zustand_pfad().exists()
