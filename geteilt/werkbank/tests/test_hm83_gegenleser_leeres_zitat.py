"""HM-83: Ein leeres oder winziges Zitat belegt keinen Einwand des Gegenlesers."""
import pytest

import abnahmetest

TEST = "def test_a():\n    assert True\n"
AUFGABE = "Die Funktion liefert die Summe. Zu streng ist das nicht."


@pytest.mark.parametrize("zitat", [" ", "   ", "a", "die", "Die"])
def test_kurzes_zitat_zaehlt_nicht(zitat):
    assert abnahmetest.einwaende(f'test_a: "{zitat}" zu streng', TEST, AUFGABE) == []


def test_echtes_zitat_zaehlt_weiter():
    assert abnahmetest.einwaende('test_a: "liefert die Summe" Grund', TEST, AUFGABE) == [
        'test_a: "liefert die Summe" Grund']
