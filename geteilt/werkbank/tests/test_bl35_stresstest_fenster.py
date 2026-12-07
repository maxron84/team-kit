"""Abnahme K27, Stufe 17 (BL-35): stresstest fenster entlädt erst mit dem Schlussbefehl, hält dann die Sperre und
startet pruefstand/fenster.py mit dem Python aus pruefstand/.venv aus der Wurzel, ohne Umleitung; die Meldung nennt
das neueste Ergebnis. Ohne Prüfstand Code 3, bei belegter Sperre Code 4."""
import subprocess

import lmsteuerung
import stresstest


def _pruefstand(wurzel):
    (wurzel / "pruefstand" / "ergebnisse").mkdir(parents=True)
    (wurzel / "pruefstand" / "fenster.py").write_text("# Attrappe\n", encoding="utf-8")
    python = wurzel / "pruefstand" / ".venv" / ("Scripts/python.exe" if stresstest.messkern.WINDOWS else "bin/python")
    python.parent.mkdir(parents=True)
    python.write_text("", encoding="utf-8")
    return python


def test_ohne_pruefstand(tmp_path):
    code, meldung = stresstest.fenster(tmp_path)
    assert code == 3 and "fehlt der Prüfstand" in meldung


def test_ruft_fenster_mit_dem_python_des_pruefstands(tmp_path, monkeypatch):
    python = _pruefstand(tmp_path)
    schritte = []
    monkeypatch.setattr(lmsteuerung, "schluss", lambda lms=None: schritte.append("schluss") or ([], []))

    def run(befehl, **kwargs):
        frei = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
        if frei is not None:
            lmsteuerung._sperre_geben(frei)
        schritte.append(("lauf", befehl, kwargs, frei is None))
        (tmp_path / "pruefstand" / "ergebnisse" / "fenster-20261107-130000.md").write_text("x", encoding="utf-8")
        return subprocess.CompletedProcess(befehl, 0)

    monkeypatch.setattr(stresstest.subprocess, "run", run)
    code, meldung = stresstest.fenster(tmp_path)
    assert code == 0
    assert schritte == ["schluss", ("lauf", [str(python), "-I", str(tmp_path / "pruefstand" / "fenster.py")],
                                    {"cwd": str(tmp_path)}, True)]
    assert meldung.startswith("Fenster messen: Exit 0, Ergebnis ") and meldung.endswith("fenster-20261107-130000.md")
    danach = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    assert danach is not None
    lmsteuerung._sperre_geben(danach)


def test_sperre_belegt(tmp_path, monkeypatch):
    _pruefstand(tmp_path)
    monkeypatch.setattr(lmsteuerung, "schluss", lambda lms=None: ([], []))
    gestartet = []
    monkeypatch.setattr(stresstest.subprocess, "run", lambda *a, **k: gestartet.append(a))
    sperre = lmsteuerung._sperre_nehmen(lmsteuerung.sperrdatei())
    try:
        code, meldung = stresstest.fenster(tmp_path)
    finally:
        lmsteuerung._sperre_geben(sperre)
    assert code == 4 and "Werkbank-Lauf" in meldung and gestartet == []
