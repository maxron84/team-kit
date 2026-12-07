"""Abnahme K29, Stufe 5 (Lücke aus K28): lies_akte nimmt Doppel HM-<n> als Ursache, auch klein, mit Doppelpunkt,
Klammer oder von; nur dann steht doppel in der Akte. Doppel ohne Nummer ist nicht in Form."""
import pytest

import axel

AKTE = ("### Ursache\n{}\n### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
        "### Fix-Plan\n1. Nichts zu ändern.\n")


def test_doppel():
    akte = axel.lies_akte(AKTE.format("Doppel HM-164: Der Fix zu HM-164 hält die Erwartung schon."))
    assert akte == {"ursache": "Doppel", "test": None, "doppel": "HM-164",
                    "grund": "Der Fix zu HM-164 hält die Erwartung schon.", "warum": "Der Test war ohne Änderung grün.",
                    "plan": "1. Nichts zu ändern."}


def test_doppel_in_anderen_formen():
    assert axel.lies_akte(AKTE.format("doppel von hm-5, weil x"))["doppel"] == "HM-5"
    assert axel.lies_akte(AKTE.format("Doppel: HM-12. x"))["doppel"] == "HM-12"
    assert axel.lies_akte(AKTE.format("**Doppel (HM-3)** x"))["doppel"] == "HM-3"


def test_ohne_doppel_kein_feld():
    code, fund = axel.lies_akte(AKTE.format("Code: x")), axel.lies_akte(AKTE.format("Fund: x"))
    test = axel.lies_akte(AKTE.format("Test tests/test_a.py: x"))
    assert (code["ursache"], fund["ursache"], test["ursache"]) == ("Code", "Fund", "Test")
    assert "doppel" not in code and "doppel" not in fund and "doppel" not in test


def test_doppel_ohne_nummer_nicht_in_form():
    with pytest.raises(axel.FormFalsch):
        axel.lies_akte(AKTE.format("Doppel: x"))
