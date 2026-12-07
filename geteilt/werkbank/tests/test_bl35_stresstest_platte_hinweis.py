"""Abnahme K29, Stufe 1 (Lücke aus K28): Das Plattentempo ist im Vergleich mit dem ersten Lauf nie rot; liegt es mehr
als die Grenze darunter, nennt hinweise es als Prüfung Plattentempo mit Anteil und nur Hinweis. Prozessor und
Speicher bleiben streng."""
import stresstest

VERLAUF = [{"zeit": "a", "kennzahlen": {"misch.platte_schreiben": 680.0, "platte.platte_lesen": 9000.0,
                                        "misch.rechnen": 100.0, "speicher.speicher": 20.0}}]


def test_platte_nie_rot_prozessor_und_speicher_streng():
    jetzt = {"misch.platte_schreiben": 592.0, "platte.platte_lesen": 8000.0, "misch.rechnen": 80.0,
             "speicher.speicher": 17.0}
    assert stresstest.vergleich(jetzt, VERLAUF, 10) == [
        ("misch.platte_schreiben", 592.0, 680.0, 680.0, False), ("platte.platte_lesen", 8000.0, 9000.0, 9000.0, False),
        ("misch.rechnen", 80.0, 100.0, 100.0, True), ("speicher.speicher", 17.0, 20.0, 20.0, True)]


def test_hinweis_mit_anteil():
    vergleiche = stresstest.vergleich({"misch.platte_schreiben": 592.0, "misch.rechnen": 80.0}, VERLAUF, 10)
    assert stresstest.hinweise(vergleiche, 10) == [
        ("vergleich", "Plattentempo", False,
         "misch.platte_schreiben 592.0 MB/s, 12.9 % unter dem ersten Lauf (680.0 MB/s), nur Hinweis")]


def test_kein_hinweis_innerhalb_der_grenze_und_ohne_ersten_lauf():
    vergleiche = stresstest.vergleich({"misch.platte_schreiben": 640.0, "platte.platte_schreiben": 1.0}, VERLAUF, 10)
    assert stresstest.hinweise(vergleiche, 10) == []
