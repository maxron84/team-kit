import stresstest


def test_boolean_in_verlauf_kein_vergleich():
    """HM-159: Ein Verlaufeintrag mit True als Kennzahl ist keine gültige Kennzahl;
    der Vergleich liefert rot=None (kein Vergleich)."""
    kennzahlen = {"karte.schreiben.Turbo": 0.5}
    verlauf = [{"zeit": "2024-01-01T12:00:00+00:00",
                "kennzahlen": {"karte.schreiben.Turbo": True}}]
    ergebnis = stresstest.vergleich(kennzahlen, verlauf, 10)
    assert ergebnis == [("karte.schreiben.Turbo", 0.5, None, None, None)]
