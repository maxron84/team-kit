"""HM-86: Der Gegenleser darf sein wörtliches Zitat auch typografisch einfassen."""
import pytest

import abnahmetest

TEST = "def test_a():\n    assert True\n"
AUFGABE = "Die Funktion soll zusagen, dass die Summe stimmt."
ERWARTET = ['test_a: "zusagen, dass die Summe" zu streng']


@pytest.mark.parametrize("auf,zu", [('„', '“'), ('„', '”'), ('“', '”'), ('«', '»'), ('»', '«'), ('"', '"')])
def test_zitat_in_allen_anfuehrungszeichen(auf, zu):
    antwort = f'test_a: {auf}zusagen, dass die Summe{zu} zu streng'
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == ERWARTET


def test_typografisches_zitat_ohne_beleg_zaehlt_nicht():
    assert abnahmetest.einwaende('test_a: „steht nirgends in der Aufgabe“ x', TEST, AUFGABE) == []


def test_typografisches_kurzes_zitat_zaehlt_nicht():
    assert abnahmetest.einwaende('test_a: „die“ x', TEST, AUFGABE) == []
