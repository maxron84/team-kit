"""Abnahme K27, Stufe 5 (BL-35): messkern liest eine Zeile von nvidia-smi (Form gemessen am 07.11.), fasst Proben
zwischen zwei Zeiten zusammen und fragt nvidia-smi einmal; der Pfad kommt aus WERKBANK_NVIDIA_SMI, ohne nvidia-smi
gibt es keine Probe."""
import sys

import messkern

ECHT = "12.91, 30.58, 180, 0, 0, 16303, Not Active, Not Active, Not Active, Not Active, Not Active"
VOLL = "100, 60, 2000, 90, 15000, 16303, Not Active, Not Active, Not Active, Not Active, Not Active"
HEISS = "300, 70, 2600, 100, 15500, 16303, Active, Not Active, Not Active, Active, Not Active"


def test_echte_zeile():
    assert messkern.lies_zeile(ECHT) == {
        "leistung": 12.91, "temperatur": 30.58, "takt": 180.0, "auslastung": 0.0, "speicher": 0.0,
        "speicher_gesamt": 16303.0, "leistungsgrenze": False, "strombremse": False, "hitze": False}


def test_gruende_und_fehlende_werte():
    p = messkern.lies_zeile("[N/A], 80, 2800, 99, 15000, 16303, Active, Not Active, Active, Not Active, Active")
    assert p["leistung"] is None and p["temperatur"] == 80.0
    assert p["leistungsgrenze"] is True and p["strombremse"] is True and p["hitze"] is True
    q = messkern.lies_zeile("nan, 1, 2, 3, 4, 5, Not Active, Active, Not Active, Not Active, Not Active")
    assert q["leistung"] is None and q["strombremse"] is True and q["hitze"] is False
    assert messkern.lies_zeile("1, 2, 3") is None
    assert messkern.lies_zeile(ECHT + ", 9") is None


def test_befehl_und_einmal(tmp_path, monkeypatch):
    smi = tmp_path / "smi.py"
    smi.write_text(f"print({ECHT!r})\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(smi))
    befehl = messkern.befehl()
    assert befehl[:2] == [sys.executable, str(smi)]
    assert befehl[2:4] == ["-i", "0"] and befehl[-1] == "--format=csv,noheader,nounits"
    assert befehl[4] == "--query-gpu=" + ",".join(messkern.FELDER)
    assert messkern.einmal()["speicher_gesamt"] == 16303.0
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(tmp_path / "fehlt" / "nvidia-smi"))
    assert messkern.befehl()[0] == str(tmp_path / "fehlt" / "nvidia-smi")
    assert messkern.einmal() is None


def test_zusammenfassen():
    voll, heiss = messkern.lies_zeile(VOLL), messkern.lies_zeile(HEISS)
    s = messkern.zusammenfassen([(1.0, voll), (2.0, heiss), (9.0, heiss)], 0.5, 2.5)
    assert s == {"anzahl": 2, "leistung_mittel": 200.0, "leistung_spitze": 300.0, "temperatur_spitze": 70.0,
                 "auslastung_mittel": 95.0, "takt_mittel": 2300.0, "speicher_spitze": 15500.0,
                 "leistungsgrenze": 1, "strombremse": 0, "hitze": 1}
    leer = messkern.zusammenfassen([], 0, 1)
    assert leer["anzahl"] == 0 and leer["leistung_mittel"] is None and leer["temperatur_spitze"] is None
    assert leer["hitze"] == 0
