"""Abnahme K27, Stufe 14 (BL-35): Prüfungen der Lastprozesse (Tempo je Prozess, Fehler, Absturz), der Platte (rot ab
einem Fehler, Kennzahlen nur ohne Fehler), aus dem HWiNFO-Protokoll (nicht gemessen ohne Pfad, Datei oder neue
Zeilen) und der Vergleich mit dem ersten und letzten früheren Lauf."""
from pathlib import Path

import stresstest

DATEN = Path(__file__).resolve().parent / "daten" / "hwinfo-auszug.csv"


def _m(art, von, bis, menge, fehler=0):
    return {"art": art, "von": von, "bis": bis, "menge": menge, "fehler": fehler}


def test_last():
    meldungen = [_m("rechnen", 10, 15, 400), _m("rechnen", 0, 5, 500), _m("rechnen", 5, 10, 500),
                 _m("speicher", 0, 1, 4 << 30), _m("speicher", 1, 2, 4 << 30, fehler=1), _m("absturz", 2, 2, 0, 1)]
    pruefungen, kennzahlen = stresstest.pruefe_last("prozessor", meldungen, 10)
    assert kennzahlen == {"prozessor.rechnen": 100.0, "prozessor.speicher": 4.0}
    assert {p[1]: p[2] for p in pruefungen} == {"Tempo rechnen": True, "Fehler rechnen": False,
                                                "Tempo speicher": False, "Fehler speicher": True, "Absturz": True}
    grund = {p[1]: p[3] for p in pruefungen}
    assert grund["Tempo rechnen"] == "100.0 Ketten/s je Prozess, Abfall im Lauf 20.0 %"
    assert grund["Fehler speicher"] == "1 falsch"
    assert stresstest.pruefe_last("misch", [], 10) == ([], {})


def test_platte():
    pruefungen, kennzahlen = stresstest.pruefe_platte("platte", (2.5e9, 9.0e9, []))
    assert kennzahlen == {"platte.platte_schreiben": 2500.0, "platte.platte_lesen": 9000.0}
    assert pruefungen == [("platte", "Fehler Platte", False, "keine; schreiben 2500.0 MB/s, lesen 9000.0 MB/s "
                                                              "(meist aus dem Zwischenspeicher)")]
    pruefungen, kennzahlen = stresstest.pruefe_platte("misch", (0.0, 0.0, ["Platte: voll"]))
    assert kennzahlen == {} and pruefungen[0][2] is True and pruefungen[0][3].startswith("Platte: voll; ")


def test_hwinfo(tmp_path):
    p, befund = stresstest.pruefe_hwinfo("", None)
    assert p == [("lauf", "HWiNFO", None, "nicht eingerichtet (werkbank.toml [stresstest] hwinfo)")] and befund is None
    pfad = tmp_path / "hw.csv"
    p, befund = stresstest.pruefe_hwinfo(str(pfad), None)
    assert p[0][2] is None and p[0][3].startswith("kein Protokoll beim Start: ") and befund is None
    roh = DATEN.read_bytes()
    pfad.write_bytes(roh)
    p, befund = stresstest.pruefe_hwinfo(str(pfad), len(roh))
    assert p[0][2] is None and p[0][3].startswith("keine neuen Zeilen in ") and befund is None
    p, befund = stresstest.pruefe_hwinfo(str(pfad), 0)
    assert p == [("lauf", "HWiNFO", False, "10 Zeilen, kein Drosseln, keine Warnung, kein Fehler")]
    assert befund["zeilen"] == 10 and befund["temperaturen"][0] == ("Prozessor", 35.1)
    pfad.write_bytes(roh.replace(b",No,No,", b",Yes,No,", 1))
    p, befund = stresstest.pruefe_hwinfo(str(pfad), 0)
    assert p == [("lauf", "HWiNFO", True, "Thermal Throttling (HTC): Ja")]


def test_vergleich():
    verlauf = [{"zeit": "a", "kennzahlen": {"x": 100.0}}, ["kaputt"], {"kennzahlen": {"x": "viel"}},
               {"zeit": "b", "kennzahlen": {"x": 95.0, "y": 50.0}}]
    assert stresstest.vergleich({"x": 89.0, "y": 50.0, "z": 1.0}, verlauf, 10) == [
        ("x", 89.0, 100.0, 95.0, True), ("y", 50.0, 50.0, 50.0, False), ("z", 1.0, None, None, None)]
    assert stresstest.vergleich({"x": 90.0}, verlauf, 10) == [("x", 90.0, 100.0, 95.0, False)]
