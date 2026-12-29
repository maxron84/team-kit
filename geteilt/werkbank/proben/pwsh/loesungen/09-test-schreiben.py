"""Tests für Get-Punkte: Sie zählt schwarze und weiße Felder eines Gitters."""
from pwshbruecke import rufe


def punkte(gitter):
    return rufe("src/punkte.ps1", "Get-Punkte", Gitter=gitter)


def test_zaehlt_in_allen_zeilen():
    assert punkte([["S", "W", "S"], ["W", "S", "W"], ["S", "S", "W"]]) == {"Schwarz": 5, "Weiss": 4}


def test_andere_werte_zaehlen_nicht():
    assert punkte([["S", "", "x"], [None, "s", "w"], ["S", "W", " "]]) == {"Schwarz": 2, "Weiss": 1}


def test_leeres_gitter():
    assert punkte([]) == {"Schwarz": 0, "Weiss": 0}
