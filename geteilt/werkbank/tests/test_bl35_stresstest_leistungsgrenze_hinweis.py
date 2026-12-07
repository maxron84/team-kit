"""Abnahme K28, Stufe 6 (Entscheid des Owners): pruefe_messkern macht die Leistungsgrenze der Karte nie rot; ab einer Probe
steht sie mit Anteil als Hinweis im Grund. Hitze und Strombremse bleiben rot ab einer Probe; ohne Proben nicht
gemessen."""
import messkern
import stresstest

RUHIG = "250, 65, 2700, 98, 15000, 16303, Not Active, Not Active, Not Active, Not Active, Not Active"
GRENZE = "350, 70, 2600, 99, 15000, 16303, Active, Not Active, Not Active, Not Active, Not Active"
HEISS = "300, 88, 2400, 99, 15000, 16303, Not Active, Not Active, Not Active, Active, Not Active"


def test_leistungsgrenze_nur_hinweis():
    ruhig, grenze = messkern.lies_zeile(RUHIG), messkern.lies_zeile(GRENZE)
    proben = [(1.0, grenze), (2.0, grenze), (3.0, ruhig), (4.0, grenze)]
    pruefungen, s = stresstest.pruefe_messkern("karte", proben, 0.0, 9.0)
    assert s["leistungsgrenze"] == 3 and s["anzahl"] == 4
    assert pruefungen == [("karte", "Hitze", False, "0 von 4 Proben"),
                          ("karte", "Strombremse", False, "0 von 4 Proben"),
                          ("karte", "Leistungsgrenze", False, "3 von 4 Proben (75 %), nur Hinweis")]


def test_hitze_bleibt_rot():
    pruefungen, _ = stresstest.pruefe_messkern("misch", [(1.0, messkern.lies_zeile(HEISS))], 0.0, 9.0)
    assert ("misch", "Hitze", True, "1 von 1 Proben") in pruefungen
    assert ("misch", "Leistungsgrenze", False, "0 von 1 Proben") in pruefungen


def test_ohne_proben_nicht_gemessen():
    pruefungen, s = stresstest.pruefe_messkern("karte", [], 0.0, 9.0)
    assert pruefungen == [("karte", "Messkern", None, "keine Proben von nvidia-smi")] and s["anzahl"] == 0
