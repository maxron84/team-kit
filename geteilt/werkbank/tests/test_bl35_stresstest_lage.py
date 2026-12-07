"""Abnahme K27, Stufe 12 (BL-35): Die Lage vorab ohne Last: Sperre, AMD-Software (nur Windows), freier Grafikspeicher,
Version von LM Studio aus package.json und Python-Start; als Tabelle in Markdown."""
import json
import subprocess

import lmsteuerung
import messkern
import stresstest

PROBE = {"leistung": 20.0, "temperatur": 31.0, "takt": 180.0, "auslastung": 0.0, "speicher": 1000.0,
         "speicher_gesamt": 16303.0, "leistungsgrenze": False, "strombremse": False, "hitze": False}


def _paket(tmp_path, monkeypatch, version="0.4.28+2"):
    paket = tmp_path / "Programs" / "LM Studio" / "resources" / "app" / "package.json"
    paket.parent.mkdir(parents=True)
    paket.write_text(json.dumps({"version": version}), encoding="utf-8")
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))


def test_lage_ohne_windows(tmp_path, monkeypatch):
    _paket(tmp_path, monkeypatch)
    monkeypatch.setattr(messkern, "WINDOWS", False)
    monkeypatch.setattr(messkern, "einmal", lambda: dict(PROBE))
    zeilen = stresstest.lage()
    assert [z[0] for z in zeilen] == ["Werkbank-Lauf", "Grafikspeicher frei", "LM Studio", "Python-Start"]
    assert zeilen[0] == ("Werkbank-Lauf", "keiner", "")
    assert zeilen[1] == ("Grafikspeicher frei", "15303 von 16303 MiB", "")
    assert zeilen[2] == ("LM Studio", "0.4.28+2", "")
    assert zeilen[3][1].endswith(" s")


def test_lage_mit_belegter_sperre_ohne_messkern(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "leer"))
    monkeypatch.setattr(messkern, "WINDOWS", False)
    monkeypatch.setattr(messkern, "einmal", lambda: None)
    sperre = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    try:
        zeilen = stresstest.lage()
    finally:
        lmsteuerung._sperre_geben(sperre)
    assert zeilen[0] == ("Werkbank-Lauf", "läuft", "erst nach seinem Ende starten")
    assert zeilen[1][1] == "nicht gemessen" and zeilen[2] == ("LM Studio", "unbekannt", "")
    nachher = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    assert nachher is not None
    lmsteuerung._sperre_geben(nachher)


def test_lage_unter_windows_mit_amd_software(tmp_path, monkeypatch):
    _paket(tmp_path, monkeypatch)
    monkeypatch.setattr(messkern, "WINDOWS", True)
    monkeypatch.setattr(messkern, "einmal", lambda: dict(PROBE))

    def run(befehl, **_):
        aus = "RadeonSoftware.exe   4711 Console   1   120.000 K\n" if befehl[0] == "tasklist" else ""
        return subprocess.CompletedProcess(befehl, 0, stdout=aus, stderr="")

    monkeypatch.setattr(stresstest.subprocess, "run", run)
    zeilen = stresstest.lage()
    amd = [z for z in zeilen if z[0] == "AMD-Software"]
    assert amd == [("AMD-Software", "läuft",
                    "Python startet langsam; beenden: Stop-Process -Name RadeonSoftware, cncmd")]
    assert [z[0] for z in zeilen][:2] == ["Werkbank-Lauf", "AMD-Software"]
    assert zeilen[-1][0] == "Python-Start" and zeilen[-1][2] == ""


def test_lage_text():
    text = stresstest.lage_text([("A", "1", ""), ("B", "2", "Hinweis")])
    assert text == "| Prüfung | Wert | Hinweis |\n|---|---|---|\n| A | 1 |  |\n| B | 2 | Hinweis |\n"
    assert stresstest.PYTHON_LANGSAM_S == 0.3
