#!/usr/bin/env python3
"""BL-353: Die Suite ist in jeder Rolle gruen und im Terminal des Menschen rot.

DER FELDBEFUND (`Feld H`, 2026-10-28)
    Eine Lebenspruefung im Produktivcode rief `os.kill(pid, 0)`; unter
    Windows ist 0 der Wert von CTRL_C_EVENT, der Aufruf schickt also ein
    Strg+C in die eigene Konsole. In jedem Rollenlauf gruen — die Rolle erbt
    vom Bash-Werkzeug eine Konsole mit abgeschaltetem Strg+C —, im Terminal
    des Menschen Abbruch bei 60 %.

WAS GEBAUT IST (Entscheid des Owners 2026-12-04: der Satz UND das Werkzeug)
    * Der Satz in der Verifikationskette (erster Commit des Tages): Auch was
      die Sitzung vererbt, gehoert zur Umgebung.
    * `team/tools/konsolenprobe.py pruefen --befehl CMD`: unter Windows der
      Smoke-Test einmal in einer EIGENEN, verborgenen Konsole mit
      eingeschaltetem Strg+C, in pwsh getippt wie vom Menschen; Exit 3 = rot.
      Auf jeder anderen Plattform: nichts, Exit 0.
    * Die pwsh-Vollautomatik ruft es am Ende einmal; rot setzt das Gate. Nicht
      im Trockenlauf, nicht bei schon rotem Gate. Die bash-Bahn ruft es nicht:
      Unter Windows liefe der Befehl dort durch Git Bash, das Strg+C selbst
      abschaltet.

NUR IN EINER EIGENEN KONSOLE: Das Strg+C-Ereignis erreicht jeden Prozess
seiner Konsole. Die Faelle unten schicken es nur innerhalb der Konsole, die
die Probe anlegt — nie in die, in der dieser Test laeuft.
"""
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

import test_bl241_fixphase_hat_einen_eigenen_einstieg as v
from conftest import kit_pfad, quelle, ueberspringe_ohne_bahn, verlange_pwsh

WERKZEUG = kit_pfad("tools", "konsolenprobe.py")
NUR_WINDOWS = pytest.mark.skipif(
    os.name != "nt", reason="die Lage gibt es nur unter Windows (Kit-BL-353)")

STRG_C_KIND = textwrap.dedent("""\
    import ctypes, sys, time
    # Strg+C an jeden Prozess DIESER Konsole — der eigenen der Probe.
    ctypes.windll.kernel32.GenerateConsoleCtrlEvent(0, 0)
    time.sleep(5)
    sys.exit(0)
""")


def _probe(*args, cwd=None):
    return subprocess.run([sys.executable, str(WERKZEUG), "pruefen", *args],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=300, cwd=cwd)


# --- Das Werkzeug, ueberall ---------------------------------------------------

@pytest.mark.skipif(os.name == "nt", reason="prueft die Plattformen ohne die Lage")
def test_ausserhalb_von_windows_tut_es_nichts():
    """Selbst ein roter Befehl laeuft nicht: Die Lage gibt es hier nicht."""
    r = _probe("--befehl", "exit 7")
    assert (r.returncode, r.stdout, r.stderr) == (0, "", ""), r


@pytest.mark.parametrize("args, satz", [
    ((), "--befehl"),
    (("--befehl", "x", "--frist", "bald"), "Sekunden"),
    (("--befehl", "x", "--schale", "bash"), "pwsh und cmd"),
    (("--befehl",), "braucht einen Wert"),
])
def test_die_bedienung(args, satz):
    r = _probe(*args)
    assert r.returncode == 2 and satz in r.stderr, (r.returncode, r.stderr)
    assert "Traceback" not in r.stderr


# --- Die Probe, unter Windows -------------------------------------------------

@NUR_WINDOWS
def test_ein_gruener_befehl_ist_gruen(tmp_path):
    verlange_pwsh()
    r = _probe("--befehl", f'& "{sys.executable}" -c "import sys; sys.exit(0)"',
               "--frist", "120")
    assert r.returncode == 0 and "gruen" in r.stdout, r.stdout + r.stderr


@NUR_WINDOWS
def test_ein_strg_c_in_der_eigenen_konsole_ist_rot(tmp_path):
    """Der Feldfall in klein: Der Befehl schickt seiner Konsole ein Strg+C.
    In der Konsole einer Rolle (Strg+C abgeschaltet) liefe er gruen durch;
    in der eigenen Konsole der Probe, wie im Terminal des Menschen, bricht
    er ab — und die Probe ist rot."""
    verlange_pwsh()
    kind = tmp_path / "strg_c.py"
    kind.write_text(STRG_C_KIND, encoding="utf-8")
    ausgabe = tmp_path / "aus.log"
    r = _probe("--befehl", f'& "{sys.executable}" "{kind}"', "--frist", "120",
               "--ausgabe", str(ausgabe))
    assert r.returncode == 3, r.stdout + r.stderr
    assert "ROT" in r.stdout and "os.kill(pid, 0)" in r.stdout, r.stdout


@NUR_WINDOWS
def test_die_frist_bricht_ab_und_sagt_nicht_geprueft(tmp_path):
    verlange_pwsh()
    r = _probe("--befehl", "Start-Sleep -Seconds 60", "--frist", "3")
    assert r.returncode == 1 and "NICHT geprueft" in r.stderr, r.stdout + r.stderr


# --- Die Vollautomatik der pwsh-Bahn ------------------------------------------

def _pwsh_projekt_mit_probe(tmp_path):
    verlange_pwsh()
    ueberspringe_ohne_bahn("pwsh")
    repo = v._pwsh_projekt(tmp_path)
    shutil.copy(WERKZEUG, repo / "team" / "tools" / "konsolenprobe.py")
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", "probe"], check=True,
                   capture_output=True)
    return repo


@NUR_WINDOWS
def test_die_vollautomatik_setzt_bei_roter_probe_das_gate(tmp_path):
    """Die Fix-Phase hat nichts committet, ein schneller Befehl fehlt — ausser
    der Probe faehrt nichts den Smoke-Test. Sie ist rot: Gate, Exit 44."""
    repo = _pwsh_projekt_mit_probe(tmp_path)
    kind = repo / "strg_c.py"
    kind.write_text(STRG_C_KIND, encoding="utf-8")
    r = v._pwsh(repo, "fixphase.ps1",
                TEAM_SMOKE_TEST=f'& "{sys.executable}" "{kind}"',
                TEAM_SMOKE_TEST_SCHNELL="", TEAM_SMOKE_TEST_TIMEOUT="120")
    aus = r.stdout + r.stderr
    assert r.returncode == 44, f"Exit {r.returncode}\n{aus}"
    assert "Konsolenprobe ROT" in aus and "GATE ROT" in aus, aus


@NUR_WINDOWS
def test_die_vollautomatik_mit_gruener_probe_endet_gruen(tmp_path):
    repo = _pwsh_projekt_mit_probe(tmp_path)
    r = v._pwsh(repo, "fixphase.ps1", TEAM_SMOKE_TEST="exit 0",
                TEAM_SMOKE_TEST_SCHNELL="", TEAM_SMOKE_TEST_TIMEOUT="120")
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"Exit {r.returncode}\n{aus}"
    assert "✓ Konsolenprobe" in aus, aus


@NUR_WINDOWS
def test_im_trockenlauf_keine_probe(tmp_path):
    """kit-test.ps1 faehrt die Vollautomatik trocken, mit einem Smoke-Test,
    den es dort nicht gibt — die Probe muss schweigen, sonst endet der
    Trockenlauf mit 44."""
    repo = _pwsh_projekt_mit_probe(tmp_path)
    r = v._pwsh(repo, "fixphase.ps1", TEAM_SMOKE_TEST="./gibt-es-nicht.ps1",
                TEAM_SMOKE_TEST_SCHNELL="", TEAM_DRY_RUN="1")
    aus = r.stdout + r.stderr
    assert r.returncode == 0, f"Exit {r.returncode}\n{aus}"
    assert "Konsolenprobe übersprungen — Trockenlauf" in aus, aus


# --- Die Texte -------------------------------------------------------------------

def test_die_pwsh_vollautomatik_ruft_die_probe_am_ende():
    ueberspringe_ohne_bahn("pwsh")
    t = quelle("pwsh/entry/vollautomatik.ps1", "vollautomatik.ps1").read_text(encoding="utf-8")
    ende = t[t.index("Voller-Smoke-Am-Phasenende 'Fix-Phase'"):]
    assert re.search(r"^Konsolenprobe-Am-Ende$", ende, re.M), (
        "BL-353: Die Vollautomatik ruft die Probe am Ende nicht.")
    assert "TEAM_DRY_RUN" in t and "Kit-BL-353" in t


def test_die_bash_vollautomatik_sagt_warum_nicht():
    """Eine Bahn ohne den Aufruf ist eine Entscheidung, keine Luecke — sie
    steht deshalb an der Stelle, an der der Aufruf stuende."""
    ueberspringe_ohne_bahn("bash")
    t = quelle("bash/entry/vollautomatik.sh", "vollautomatik.sh").read_text(encoding="utf-8")
    assert "Die Konsolenprobe (team/tools/konsolenprobe.py) ruft nur die" in t
    assert "Git Bash" in t


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
