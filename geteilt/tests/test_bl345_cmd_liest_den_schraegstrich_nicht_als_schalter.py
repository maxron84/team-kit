#!/usr/bin/env python3
"""BL-345: `smoke_warten.py` meldete unter Windows ROT, ohne dass ein Test
lief, wenn der Interpreterpfad relativ mit Schraegstrichen stand.

WAS GEMELDET WURDE (`Feld B`, 2026-10-26, nachgestellt am Kit-Stand danach)
    `TEAM_SMOKE_TEST` war `.venv/Scripts/python.exe -m pytest …` — die Form,
    die auf beiden Bahnen laeuft und die der Nachsatz jeder Rolle hinter
    `--befehl` weitergibt. `_lauf()` faehrt den Befehl mit `shell=True`, unter
    Windows also durch `cmd.exe`, und cmd.exe liest den Schraegstrich im
    ungequoteten Programmnamen als Schalter: `'.venv' is not recognized …`,
    Exit 1. Gegenprobe der Meldung, sonst gleich:

        .venv/Scripts/python.exe -m pytest --version     1
        ".venv/Scripts/python.exe" -m pytest --version   0
        .venv\\Scripts\\python.exe -m pytest --version     0

    Der Weg, der den vierten Ausgang verhindern soll, schickte die Rolle damit
    in den Produktivcode — dieselbe Fehlerklasse wie `BL-320`.

WAS GEBAUT IST
    Eine reine Funktion schreibt unter Windows das ERSTE Wort mit
    Rueckstrichen, wenn es ungequotet ist und einen Schraegstrich traegt.
    Alles andere bleibt Zeichen fuer Zeichen. Das Betriebssystem ist ein
    Parameter, damit der Kern auf jeder Maschine pruefbar ist; der Fall mit
    echtem `cmd.exe` laeuft nur unter Windows.
"""
import importlib.util
import os
import subprocess
import sys

import pytest

from conftest import kit_pfad

SMOKE_WARTEN = kit_pfad("tools", "smoke_warten.py")


def _modul():
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    spec = importlib.util.spec_from_file_location("smoke_warten_bl345",
                                                  SMOKE_WARTEN)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


UNVERAENDERT = [
    '".venv/Scripts/python.exe" -m pytest --version',
    ".venv\\Scripts\\python.exe -m pytest --version",
    "python -m pytest tests/unit -q",
    "uv run pytest -n 2",
    '"C:/Program Files/Python312/python.exe" -m pytest',
    "py -3.12 -m pytest tests/x.py",
    "",
]


@pytest.mark.parametrize("befehl,erwartet", [
    (".venv/Scripts/python.exe -m pytest --version",
     ".venv\\Scripts\\python.exe -m pytest --version"),
    ("sub/probe.cmd", "sub\\probe.cmd"),
    ("  ./lauf.cmd --schnell tests/a", "  .\\lauf.cmd --schnell tests/a"),
] + [(b, b) for b in UNVERAENDERT])
def test_unter_windows_wird_nur_das_erste_ungequotete_wort_umgeschrieben(
        befehl, erwartet):
    assert _modul()._fuer_die_shell(befehl, "nt") == erwartet


@pytest.mark.parametrize("befehl", [
    ".venv/Scripts/python.exe -m pytest --version", "sub/probe.cmd",
] + UNVERAENDERT)
def test_ausserhalb_von_windows_bleibt_der_befehl_wie_er_ist(befehl):
    assert _modul()._fuer_die_shell(befehl, "posix") == befehl


def test_der_lauf_faehrt_den_umgeschriebenen_befehl(tmp_path, monkeypatch):
    """Die Funktion allein hilft nichts, wenn `_lauf` sie nicht nimmt."""
    modul = _modul()
    monkeypatch.setattr(modul, "_fuer_die_shell",
                        lambda befehl, betriebssystem=None: "UMGESCHRIEBEN")
    gefahren = []

    class Ergebnis:
        returncode = 0

    def lauf(befehl, **optionen):
        gefahren.append((befehl, optionen.get("shell")))
        return Ergebnis()

    monkeypatch.setattr(modul.subprocess, "run", lauf)
    modul._lauf(tmp_path / "s.log", tmp_path / "s.rc", ".venv/Scripts/x.exe")
    assert gefahren == [("UMGESCHRIEBEN", True)], (
        "shell=True bleibt (TEAM_SMOKE_TEST darf Shell-Syntax tragen), "
        f"gefahren wird das Ergebnis der Funktion: {gefahren}")


@pytest.mark.skipif(os.name != "nt", reason="cmd.exe gibt es nur unter Windows")
def test_unter_windows_laeuft_ein_relativer_pfad_mit_schraegstrich(tmp_path):
    """Gegen den alten Stand bei der Triage gemessen: Exit 1 mit
    "'sub' is not recognized …"."""
    if not SMOKE_WARTEN.is_file():
        pytest.skip("smoke_warten.py liegt hier nicht")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "probe.cmd").write_text("@exit /b 0\r\n",
                                                encoding="utf-8")

    def werkzeug(*argv):
        return subprocess.run([sys.executable, str(SMOKE_WARTEN), *argv],
                              cwd=tmp_path, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=120)

    s = werkzeug("start", "--befehl", "sub/probe.cmd")
    assert s.returncode == 0, s.stderr
    kennung = s.stdout.strip().splitlines()[0]
    w = werkzeug("warten", "--max", "60", kennung)
    assert w.returncode == 0, w.stdout + w.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
