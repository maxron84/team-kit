"""Abnahme K31, Stufe 2: stresstest.vergleich zählt einen Kartenwert (zweiter Teil des Namens in KARTENWERTE) nur
gegen Läufe derselben Karte im Verlauf, jede andere Kennzahl gegen jeden Lauf; ein Lauf ohne karte zählt als None."""
import stresstest

VERLAUF = [
    {"zeit": "a", "karte": "RTX 5080", "kennzahlen": {"karte.schreiben.72K": 40.0, "prozessor.rechnen": 100.0}},
    {"zeit": "b", "karte": "RTX 5060 Ti", "kennzahlen": {"karte.schreiben.72K": 20.0, "prozessor.rechnen": 99.0}},
    {"zeit": "c", "karte": "RTX 5060 Ti", "kennzahlen": {"karte.schreiben.72K": 19.0}},
]


def test_kartenwerte():
    assert stresstest.KARTENWERTE == ("einlesen", "schreiben")


def test_kartenwert_nur_gegen_dieselbe_karte():
    jetzt = {"karte.schreiben.72K": 19.5, "prozessor.rechnen": 95.0}
    assert stresstest.vergleich(jetzt, VERLAUF, 10, "RTX 5060 Ti") == [
        ("karte.schreiben.72K", 19.5, 20.0, 19.0, False), ("prozessor.rechnen", 95.0, 100.0, 99.0, False)]


def test_andere_karte_kein_vergleich():
    verlauf = [{"karte": "RTX 5080", "kennzahlen": {"misch.einlesen.Turbo": 100.0}}]
    assert stresstest.vergleich({"misch.einlesen.Turbo": 30.0}, verlauf, 10, "RTX 5060 Ti") == [
        ("misch.einlesen.Turbo", 30.0, None, None, None)]


def test_dieselbe_karte_rot():
    verlauf = [{"karte": "RTX 5060 Ti", "kennzahlen": {"misch.einlesen.Turbo": 100.0}}]
    assert stresstest.vergleich({"misch.einlesen.Turbo": 30.0}, verlauf, 10, "RTX 5060 Ti")[0][4] is True


def test_ohne_karte():
    verlauf = [{"kennzahlen": {"karte.einlesen.Turbo": 100.0}}]
    assert stresstest.vergleich({"karte.einlesen.Turbo": 80.0}, verlauf, 10) == [
        ("karte.einlesen.Turbo", 80.0, 100.0, 100.0, True)]
    assert stresstest.vergleich({"karte.einlesen.Turbo": 80.0}, verlauf, 10, "RTX 5060 Ti")[0][2] is None
