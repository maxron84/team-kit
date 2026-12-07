"""Abnahme K27, Stufe 13 (BL-35): Prüfungen der Karte: Tempo je Modell beim Einlesen und Schreiben (rot bei einem
Abfall über der Grenze vom ersten zum letzten Drittel), Antworten, Fehler; Messkern mit Hitze, Strombremse und
Leistungsgrenze; Auslagern ab dem geteilten Grafikspeicher der Grenze. Ohne Proben nicht gemessen (rot None)."""
import messkern
import stresstest
from modellwahl import MODELL_TURBO, MODELL_GROSS

RUHIG = "250, 65, 2700, 98, 15000, 16303, Not Active, Not Active, Not Active, Not Active, Not Active"
HEISS = "300, 88, 2400, 99, 15000, 16303, Not Active, Not Active, Not Active, Active, Not Active"
GB = 1 << 30


def _a(modell, prompt, einlesen, ausgabe, erzeugen, unbrauchbar=None, fehler=None):
    return {"modell": modell, "von": 0.0, "bis": 1.0, "prompt_token": prompt, "einlesen_s": einlesen,
            "ausgabe_token": ausgabe, "erzeugen_s": erzeugen, "unbrauchbar": unbrauchbar, "fehler": fehler}


def test_abfall():
    assert stresstest._abfall([100, 80]) == 20.0
    assert stresstest._abfall([100, 100, 100, 90, 90, 90]) == 10.0
    assert stresstest._abfall([5]) is None and stresstest._abfall([0, 1]) is None


def test_tempo_je_modell():
    anfragen = [_a(MODELL_TURBO, 20000, 10.0, 700, 10.0), _a(MODELL_TURBO, 20000, 10.0, 600, 10.0),
                _a(MODELL_GROSS, 30000, 15.0, 500, 10.0), _a(MODELL_GROSS, 30000, 15.0, 500, 10.0),
                _a(MODELL_GROSS, 1, 0.0, 1, 0.0)]
    pruefungen, kennzahlen = stresstest.pruefe_karte("karte", anfragen, [], 10)
    assert kennzahlen == {"karte.einlesen.Turbo": 2000.0, "karte.schreiben.Turbo": 65.0,
                          "karte.einlesen.72K": 2000.0, "karte.schreiben.72K": 50.0}
    rot = {p[1]: p[2] for p in pruefungen}
    assert rot == {"Tempo einlesen Turbo": False, "Tempo schreiben Turbo": True, "Tempo einlesen 72K": False,
                   "Tempo schreiben 72K": False, "Antworten": False, "Fehler": False}
    grund = {p[1]: p[3] for p in pruefungen}
    assert grund["Tempo schreiben Turbo"] == "65.0 Token/s, Abfall im Lauf 14.3 %"
    assert all(p[0] == "karte" for p in pruefungen)


def test_antworten_und_fehler():
    anfragen = [_a(MODELL_TURBO, 1, 1.0, 1, 1.0, unbrauchbar="leere Antwort"),
                _a(MODELL_TURBO, None, None, None, None, fehler="HTTP 500")]
    pruefungen, _ = stresstest.pruefe_karte("misch", anfragen, ["72K: nicht ladbar"], 10)
    zeile = {p[1]: p for p in pruefungen}
    # K28 (Entscheid des Owners): unbrauchbare Antworten nur als Hinweis mit Anteil
    assert zeile["Antworten"] == ("misch", "Antworten", False, "1 von 2 unbrauchbar (50 %), nur Hinweis: leere Antwort")
    assert zeile["Fehler"] == ("misch", "Fehler", True, "72K: nicht ladbar")
    leer, kennzahlen = stresstest.pruefe_karte("karte", [], [], 10)
    assert kennzahlen == {}
    assert leer == [("karte", "Antworten", False, "0 von 0 unbrauchbar"),
                    ("karte", "Fehler", True, "keine Anfrage gelaufen")]


def test_messkern():
    ruhig, heiss = messkern.lies_zeile(RUHIG), messkern.lies_zeile(HEISS)
    pruefungen, s = stresstest.pruefe_messkern("karte", [(1.0, ruhig), (2.0, heiss), (5.0, heiss)], 0.0, 3.0)
    assert s["anzahl"] == 2
    assert pruefungen == [("karte", "Hitze", True, "1 von 2 Proben"), ("karte", "Strombremse", False, "0 von 2 Proben"),
                          ("karte", "Leistungsgrenze", False, "0 von 2 Proben")]
    keine, s = stresstest.pruefe_messkern("karte", [], 0.0, 3.0)
    assert keine == [("karte", "Messkern", None, "keine Proben von nvidia-smi")] and s["anzahl"] == 0


def test_auslagern():
    proben = [(0.0, {"pid": 7, "dediziert": 15 * GB, "geteilt": GB // 5, "cpu_ms": 1000}), (2.0, None),
              (4.0, {"pid": 7, "dediziert": 15 * GB, "geteilt": GB // 5, "cpu_ms": 5000}), (20.0, None)]
    assert stresstest.pruefe_auslagern("karte", proben, 0.0, 9.0, 1) == [
        ("karte", "Auslagern", False, "geteilt bis 0.20 GB, 1.0 Kerne")]
    proben.append((5.0, {"pid": 7, "dediziert": 14 * GB, "geteilt": 2 * GB, "cpu_ms": 9000}))
    assert stresstest.pruefe_auslagern("misch", proben, 0.0, 9.0, 1) == [
        ("misch", "Auslagern", True, "geteilt bis 2.00 GB, 1.6 Kerne")]
    assert stresstest.pruefe_auslagern("karte", [(1.0, {"pid": 1, "dediziert": GB, "geteilt": 0, "cpu_ms": 0})],
                                       0.0, 9.0, 1) == [("karte", "Auslagern", False, "geteilt bis 0.00 GB")]
    assert stresstest.pruefe_auslagern("karte", [(1.0, None)], 0.0, 9.0, 1) == [
        ("karte", "Auslagern", None, "nicht gemessen")]
