"""Abnahme K31, Stufe 5: benchmark.vergleich und rangliste zählen nur Läufe derselben Karte (ein Lauf ohne karte zählt
als None); der Bericht nennt die Karte unter der Zeile Modelle, ohne karte unbekannt."""
import benchmark
from modellwahl import MODELL_TURBO

VERLAUF = [{"zeit": "1", "art": "kurz", "modell": "m", "karte": "RTX 5080", "kennzahlen": {"geloest": 18}},
           {"zeit": "2", "art": "kurz", "modell": "m", "karte": "RTX 5060 Ti", "kennzahlen": {"geloest": 16}},
           {"zeit": "3", "art": "kurz", "modell": "a", "karte": "RTX 5080", "kennzahlen": {"geloest": 17}},
           {"zeit": "4", "art": "kurz", "modell": "b", "karte": "RTX 5060 Ti", "kennzahlen": {"geloest": 15}}]


def test_vergleich_nur_dieselbe_karte():
    assert benchmark.vergleich("kurz", "m", {"geloest": 17}, VERLAUF, "RTX 5060 Ti")[0] == ("geloest", 17, 16, 16)
    assert benchmark.vergleich("kurz", "m", {"geloest": 17}, VERLAUF, "RTX 4090")[0] == ("geloest", 17, None, None)


def test_rangliste_nur_dieselbe_karte():
    assert benchmark.rangliste("kurz", ["m"], VERLAUF, "RTX 5060 Ti") == [("b", "4", {"geloest": 15})]
    assert benchmark.rangliste("kurz", ["m"], VERLAUF, "RTX 5080") == [("a", "3", {"geloest": 17})]


def test_ohne_karte_nur_laeufe_ohne_karte():
    verlauf = VERLAUF + [{"zeit": "5", "art": "kurz", "modell": "m", "kennzahlen": {"geloest": 3}}]
    assert benchmark.vergleich("kurz", "m", {"geloest": 4}, verlauf)[0] == ("geloest", 4, 3, 3)
    assert benchmark.rangliste("kurz", ["m"], verlauf) == []


def test_bericht_nennt_die_karte():
    kopf = {"zeit": "t", "art": "kurz", "modelle": [MODELL_TURBO], "aufgaben": 1, "preis": 0.35, "karte": "RTX 5060 Ti"}
    argumente = ({MODELL_TURBO: {"geloest": 1, "aufgaben": 1}}, {MODELL_TURBO: []}, {MODELL_TURBO: []}, [])
    zeilen = benchmark.bericht(kopf, *argumente).split("\n")
    assert "Karte: RTX 5060 Ti; verglichen nur mit Läufen dieser Karte" in zeilen
    assert "Modelle: Turbo; 1 Aufgaben je Modell; Strompreis 0.35 Euro je kWh, gemessen nur die Karte" in zeilen
    ohne = benchmark.bericht(dict(kopf, karte=None), *argumente).split("\n")
    assert "Karte: unbekannt; verglichen nur mit Läufen dieser Karte" in ohne
