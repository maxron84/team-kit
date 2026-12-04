#!/usr/bin/env python3
"""BL-361: Ein langsamer Python-Start unter Windows zeigte in jedem Symptom
auf die Tests statt auf die Maschine.

DER FELDBEFUND (`Feld H`, 2026-10-31)
    Ueber mehrere Tage starteten Python-Prozesse zeitweise langsam; Rollen
    rissen Fristen (`BL-359`, `BL-360`). Die Ursache war AMD Software
    (`RadeonSoftware.exe`): Sie fuehrt `python.exe` in ihrer Spieleliste und
    oeffnete ihre Datenbank bei jedem Python-Start - 0,35 bis 1,5 s je Start,
    die Suite 55 statt 5 1/2 Minuten. Weder die Einrichtung noch `TEAM.md`
    nannten einen langsamen Python-Start.

WAS GEBAUT IST (Entscheid des Owners, 2026-12-04: wie empfohlen)
    1. Eine Zeile in beiden Fehlertabellen: Symptom, die zwei bekannten
       Ursachen (AMD Software, der Virenscan je Start aus `BL-232`), Pruefung,
       Abhilfe. In `TEAM.md` eine Tabellenzeile, kein neuer Abschnitt.
    2. Statt einer Warnung nach Prozessnamen eine Messung in der
       Windows-Vorflugpruefung `pruefe-windows.ps1`: einige Starts von
       `python -c pass`, Warnung ab einer halben Sekunde im Mittel. Sie trifft
       jede Ursache, auch eine, die noch keiner kennt. Nicht in `team-status`:
       Das laeuft bei jedem Aufruf, und ein langsamer Start bremste es selbst.

WAS WO LAEUFT
    Die Messung selbst braucht pwsh und eine Interpreter-Attrappe, die
    schlaeft; ohne pwsh wird der Fall sichtbar uebersprungen (Nachweis auf
    Windows). Die Faelle zu Text und Tabellen laufen ueberall, nur im Kit:
    `pruefe-windows.ps1` und die Einrichtung werden nicht installiert.
"""
import os
import re
import subprocess
from pathlib import Path

import pytest

from conftest import IST_WINDOWS, pfad_voran, verlange_pwsh

WURZEL = Path(__file__).resolve().parents[2]
PROBE = WURZEL / "pwsh" / "pruefe-windows.ps1"
EINRICHTUNG = WURZEL / "doku" / "einrichtung.md"


def _nur_im_kit(pfad):
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt nur im Kit, nicht in einer "
                    f"Installation (Kit-BL-361)")
    return pfad.read_text(encoding="utf-8-sig")


def _team_md():
    for teile in (("bootstrap", "TEAM.md"), ("TEAM.md",)):
        pfad = WURZEL.joinpath(*teile)
        if pfad.is_file():
            return pfad.read_text(encoding="utf-8")
    pytest.skip("keine TEAM.md in dieser Ablage")


def _abschnitt(text, kopf, ende):
    """Der Text von `kopf` bis vor `ende` — damit die Zeile in DER Tabelle
    steht, nicht irgendwo in der Datei."""
    anfang = text.index(kopf)
    return text[anfang:text.index(ende, anfang + len(kopf))]


# --- Die Messung, am Text der Probe --------------------------------------------

def test_die_probe_misst_den_python_start():
    """Gemessen wird der Start (`python -c pass`, mehrere Runden, Warnung ab
    500 ms im Mittel), und die Warnung nennt beide bekannten Ursachen samt
    Pruefung und Abhilfe. Vorher: keine Messung."""
    text = _nur_im_kit(PROBE)
    assert "Measure-Command" in text and "-c pass" in text, (
        "pruefe-windows.ps1 misst den Python-Start nicht (BL-361).")
    assert re.search(r"\$PyStartGrenzeMs\s*=\s*500\b", text), (
        "Die Grenze von einer halben Sekunde fehlt.")
    for wort in ("RadeonSoftware", "Virenscan", "StartCN", "StartDVR"):
        assert wort in text, f"Die Warnung nennt '{wort}' nicht."


def test_die_messung_steht_nicht_in_team_status():
    """Die Falle aus der Triage: team-status laeuft bei jedem Aufruf, ein
    langsamer Start bremste es selbst. Vorher fehlte die Messung ganz - der
    Fall ist rot, bis sie in der Probe steht."""
    text = _nur_im_kit(PROBE)
    assert "Measure-Command" in text, (
        "Die Messung fehlt in pruefe-windows.ps1 (BL-361).")
    for name in ("team-status.ps1", "team-status.cmd"):
        status = WURZEL / "pwsh" / "entry" / name
        if status.is_file():
            assert "Measure-Command" not in status.read_text(
                encoding="utf-8-sig"), (
                f"{name} misst den Python-Start - das bremst jeden Aufruf.")


# --- Die Zeile in beiden Fehlertabellen ----------------------------------------

def test_die_einrichtung_nennt_den_langsamen_python_start():
    text = _nur_im_kit(EINRICHTUNG)
    tabelle = _abschnitt(text, "**Nur auf dem nativen Windows-Weg:**",
                         "\n---\n")
    zeilen = [z for z in tabelle.splitlines()
              if z.startswith("|") and "RadeonSoftware" in z]
    assert len(zeilen) == 1, (
        "Die Tabelle der Fehlerbilder fuer Windows nativ nennt AMD Software "
        "nicht (BL-361).")
    zeile = zeilen[0]
    for wort in ("Measure-Command { python -c pass }", "StartCN", "StartDVR",
                 "BL-232", "BL-361", "pruefe-windows.ps1"):
        assert wort in zeile, f"Die Zeile nennt '{wort}' nicht:\n{zeile}"


def test_team_md_nennt_ihn_als_tabellenzeile():
    """`TEAM.md` wird in jedes Projekt installiert: eine Zeile in der
    Tabelle "Wenn etwas schiefgeht", kein neuer Abschnitt."""
    text = _team_md()
    tabelle = _abschnitt(text, "## Wenn etwas schiefgeht", "**Budget-Caps")
    zeilen = [z for z in tabelle.splitlines()
              if z.startswith("|") and "RadeonSoftware" in z]
    assert len(zeilen) == 1, (
        "TEAM.md nennt den langsamen Python-Start nicht unter 'Wenn etwas "
        "schiefgeht' (Kit-BL-361).")
    for wort in ("Kit-BL-361", "Kit-BL-232", "Measure-Command", "StartCN"):
        assert wort in zeilen[0], f"Die Zeile nennt '{wort}' nicht."


# --- Die Messung, gefahren -----------------------------------------------------

def _attrappe(ordner, schlaeft):
    """Ein Interpreter, der `--version` beantwortet und bei `-c pass`
    schlaeft (oder nicht). Er heisst wie der ERSTE Kandidat der Probe: unter
    Windows `python`, sonst `python3`."""
    ordner.mkdir()
    if IST_WINDOWS:
        warten = "ping -n 2 127.0.0.1 >nul\r\n" if schlaeft else ""
        (ordner / "python.cmd").write_text(
            "@echo off\r\n"
            'if "%1"=="--version" (echo Python 3.99.0& exit /b 0)\r\n'
            f"{warten}exit /b 0\r\n", encoding="ascii")
        return
    datei = ordner / "python3"
    warten = "sleep 0.8\n" if schlaeft else ""
    datei.write_text("#!/bin/sh\n"
                     'if [ "$1" = "--version" ]; then echo "Python 3.99.0"; '
                     "exit 0; fi\n" + warten + "exit 0\n", encoding="ascii",
                     newline="\n")
    datei.chmod(0o755)


@pytest.mark.parametrize("schlaeft", [True, False],
                         ids=["langsam", "schnell"])
def test_die_probe_warnt_bei_einem_langsamen_start(tmp_path, schlaeft):
    """Eine Attrappe, die bei jedem Start schlaeft -> die Warnung mit den
    Ursachen; eine, die sofort endet -> eine gruene Zeile mit der Messung.
    Vorher: weder das eine noch das andere."""
    _nur_im_kit(PROBE)
    verlange_pwsh()
    _attrappe(tmp_path / "bin", schlaeft)
    umgebung = dict(os.environ)
    umgebung["PATH"] = pfad_voran(tmp_path / "bin", umgebung)
    umgebung.pop("ANTHROPIC_API_KEY", None)
    r = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File",
                        str(PROBE)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=umgebung,
                       stdin=subprocess.DEVNULL, timeout=300)
    ausgabe = r.stdout + r.stderr
    if schlaeft:
        assert "Python startet langsam" in ausgabe \
            and "RadeonSoftware" in ausgabe, (
                f"Ein Interpreter, der bei jedem Start schlaeft, bleibt "
                f"unbemerkt (BL-361).\n{ausgabe}")
    else:
        assert "Python-Start: im Mittel" in ausgabe \
            and "Python startet langsam" not in ausgabe, (
                f"Ein schneller Start wird nicht als gemessen gemeldet oder "
                f"trotzdem gewarnt.\n{ausgabe}")
