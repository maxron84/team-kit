"""Abnahme K28, Stufe 3 (Lücke aus K27): hwinfo_lage nennt, ob das Protokoll von HWiNFO64 am Pfad aus werkbank.toml
liegt: ohne Pfad nicht eingerichtet, ohne Datei (auch bei einem Ordner) fehlt mit dem Hinweis auf Logging Start nach
dem Pfad, sonst liegt am Pfad mit der Größe in Byte."""
import stresstest


def test_ohne_pfad():
    assert stresstest.hwinfo_lage("") == ("HWiNFO-Protokoll", "nicht eingerichtet",
                                          "werkbank.toml [stresstest] hwinfo")


def test_fehlt(tmp_path):
    pfad = str(tmp_path / "hwinfo.csv")
    assert stresstest.hwinfo_lage(pfad) == ("HWiNFO-Protokoll", "fehlt", f"in HWiNFO64 Logging Start nach {pfad}")
    assert stresstest.hwinfo_lage(str(tmp_path))[1] == "fehlt"


def test_liegt_am_pfad(tmp_path):
    pfad = tmp_path / "hwinfo.csv"
    pfad.write_bytes(b"Date,Time\n")
    assert stresstest.hwinfo_lage(str(pfad)) == ("HWiNFO-Protokoll", "liegt am Pfad (10 Byte)", "")
