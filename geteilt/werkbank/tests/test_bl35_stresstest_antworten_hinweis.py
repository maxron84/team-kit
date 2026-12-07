"""Abnahme K28, Stufe 5 (Entscheid des Owners und Lücke aus K27): pruefe_karte macht unbrauchbare Antworten nie rot, sie
stehen mit Anteil als Hinweis im Grund; ohne unbrauchbare bleibt der Grund wie bisher. Liefert _abfall None, etwa
bei nur einer Anfrage, heißt es kein Abfall messbar statt Abfall im Lauf - %."""
import stresstest
from modellwahl import MODELL_TURBO


def _a(prompt, einlesen, ausgabe, erzeugen, unbrauchbar=None, fehler=None):
    return {"modell": MODELL_TURBO, "von": 0.0, "bis": 1.0, "prompt_token": prompt, "einlesen_s": einlesen,
            "ausgabe_token": ausgabe, "erzeugen_s": erzeugen, "unbrauchbar": unbrauchbar, "fehler": fehler}


def test_unbrauchbare_nur_hinweis():
    anfragen = [_a(100, 1.0, 10, 1.0, unbrauchbar="leere Antwort")] + [_a(100, 1.0, 10, 1.0) for _ in range(3)]
    pruefungen, _ = stresstest.pruefe_karte("karte", anfragen, [], 10)
    zeile = {p[1]: p for p in pruefungen}
    assert zeile["Antworten"] == ("karte", "Antworten", False,
                                  "1 von 4 unbrauchbar (25 %), nur Hinweis: leere Antwort")
    assert zeile["Fehler"] == ("karte", "Fehler", False, "keine")


def test_ohne_unbrauchbare_wie_bisher():
    pruefungen, _ = stresstest.pruefe_karte("misch", [_a(100, 1.0, 10, 1.0)], [], 10)
    assert ("misch", "Antworten", False, "0 von 1 unbrauchbar") in pruefungen


def test_eine_anfrage_kein_abfall_messbar():
    pruefungen, kennzahlen = stresstest.pruefe_karte("karte", [_a(2000, 1.0, 65, 1.0)], [], 10)
    grund = {p[1]: p[3] for p in pruefungen}
    assert grund["Tempo einlesen Turbo"] == "2000.0 Token/s, kein Abfall messbar"
    assert grund["Tempo schreiben Turbo"] == "65.0 Token/s, kein Abfall messbar"
    assert kennzahlen == {"karte.einlesen.Turbo": 2000.0, "karte.schreiben.Turbo": 65.0}


def test_bei_zwei_anfragen_bleibt_der_abfall():
    pruefungen, _ = stresstest.pruefe_karte("karte", [_a(2000, 1.0, 70, 1.0), _a(2000, 1.0, 60, 1.0)], [], 10)
    grund = {p[1]: p[3] for p in pruefungen}
    assert grund["Tempo schreiben Turbo"] == "65.0 Token/s, Abfall im Lauf 14.3 %"
