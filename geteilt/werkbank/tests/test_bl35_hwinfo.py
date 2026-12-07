"""Abnahme K27, Stufe 9 (BL-35): hwinfo liest die CSV von HWiNFO64 (Auszug einer echten Datei vom 07.11. in
tests/daten/hwinfo-auszug.csv: cp1252, LF, Kopf und Gruppen am Ende noch einmal) ab einem Byte und prüft die Zeilen:
rot bei Yes in einer Spalte mit Throttling, Failure, Warning oder High Temperature und bei steigendem Errors-Zähler;
dazu die Spitzen der Temperaturen; eine halbe Zeile am Anfang zählt nicht."""
from pathlib import Path

import hwinfo

DATEN = Path(__file__).resolve().parent / "daten" / "hwinfo-auszug.csv"
ZEILE_7 = 1073


def test_lies_den_auszug():
    kopf, zeilen = hwinfo.lies(DATEN, 0)
    assert len(kopf) == 20 and kopf[:3] == ["Date", "Time", "CPU (Tctl/Tdie) [°C]"]
    assert len(zeilen) == 10 and all(len(z) == 20 for z in zeilen)
    assert zeilen[0][:3] == ["7.11.2026", "13:0:48.655", "34.0"]


def test_lies_ab_einem_byte():
    assert len(hwinfo.lies(DATEN, ZEILE_7)[1]) == 4
    assert len(hwinfo.lies(DATEN, ZEILE_7 + 3)[1]) == 3
    assert hwinfo.lies(DATEN, DATEN.stat().st_size)[1] == []
    assert hwinfo.lies(DATEN.parent / "fehlt.csv", 0) == ([], [])
    assert hwinfo.groesse(DATEN) == DATEN.stat().st_size and hwinfo.groesse(DATEN.parent / "fehlt.csv") is None


def test_pruefen_ohne_befund():
    befund = hwinfo.pruefen(*hwinfo.lies(DATEN, 0))
    assert befund["rot"] == [] and befund["zeilen"] == 10
    assert befund["temperaturen"] == [("Prozessor", 35.1), ("Arbeitsspeicher", 33.5), ("Platte", 46.0),
                                      ("Karte Hotspot", 33.4), ("Karte Speicher", 40.0),
                                      ("Spannungswandler", 39.0)]


def test_pruefen_mit_befund(tmp_path):
    roh = DATEN.read_bytes().decode("cp1252")
    zeilen = roh.split("\n")
    zeilen[3] = zeilen[3].replace(",No,No,", ",Yes,No,", 1)
    felder = zeilen[5].split(",")
    felder[17] = "2"
    zeilen[5] = ",".join(felder)
    datei = tmp_path / "hw.csv"
    datei.write_bytes("\n".join(zeilen).encode("cp1252"))
    befund = hwinfo.pruefen(*hwinfo.lies(datei, 0))
    assert befund["rot"] == ["Thermal Throttling (HTC): Ja", "Total Errors: 0 bis 2"]


def test_ersatzname_und_fehlende_spalte():
    kopf = ["Date", "Time", "CPU Package [°C]", "Drive Warning [Yes/No]"]
    befund = hwinfo.pruefen(kopf, [["1.1.2026", "1:0:0.0", "71.5", "No"], ["1.1.2026", "1:0:2.0", "80.25", "Yes"]])
    assert befund["rot"] == ["Drive Warning: Ja"]
    assert befund["temperaturen"][0] == ("Prozessor", 80.25)
    assert befund["temperaturen"][1] == ("Arbeitsspeicher", None)
