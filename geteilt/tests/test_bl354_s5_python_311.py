#!/usr/bin/env python3
"""Skizze H, vor Welle S5: Das ganze Kit verlangt Python 3.11.

DER ENTSCHEID (Owner, 2026-12-07)
    Die Werkbank zieht mit S5 ins Kit, und sie braucht Python 3.11 (`tomllib`
    in sieben Modulen; `ast.unparse` und `Path.is_relative_to` ab 3.9). Das
    Kit verlangte 3.8. Gefragt war, ob nur `install --lokal` 3.11 verlangt;
    gewaehlt hat der Owner woertlich „Ganzes Kit auf 3.11“ — ein Mindeststand
    fuer alles.

WAS DAS HEISST
    Jede Stelle, die den Interpreter sucht oder prueft, verlangt 3.11 und sagt
    es: die Installer beider Bahnen (`finde_python`, `Finde-Python`, der
    Abgleich der konfigurierten Namen), `kit-einrichten` beider Bahnen und
    `kit-test.sh`. Eine Stelle, die bei 3.8 bliebe, naehme ein Python 3.10 und
    liesse die Werkbank spaeter an `import tomllib` scheitern — weit weg von
    der Ursache.

DIE GEGENPROBE AM VERHALTEN
    Ein Python 3.10 laesst sich nachstellen: ein Skript, das den echten
    Interpreter mit `sys.version_info = (3, 10, …)` vor dem Code startet.
    `finde_python()` aus install.sh und `kit_python()` aus kit-test.sh laufen
    isoliert (wie in `test_bl131`) und muessen es ueberspringen.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import BASH, verlange_bash  # noqa: E402

WURZEL = Path(__file__).resolve().parents[2]

# (Datei, wie viele Proben `sys.version_info[:2] >= (3, N)` sie traegt)
PROBEN = (("bash/install.sh", 2), ("bash/kit-einrichten.sh", 1),
          ("bash/kit-test.sh", 1), ("pwsh/install.ps1", 1))
# Die pwsh-Bahn vergleicht in zwei Faellen die Zahlen selbst.
VERGLEICHE = (("pwsh/install.ps1", r"\$gross -eq 3 -and \$klein -ge (\d+)"),
              ("pwsh/kit-einrichten.ps1",
               r"\[int\]\$teile\[0\] -eq 3 -and \[int\]\$teile\[1\] -ge (\d+)"))
MELDUNGEN = (("bash/install.sh", "Python 3.11+"),
             ("bash/kit-einrichten.sh", "gebraucht wird 3.11 oder neuer"),
             ("bash/kit-test.sh", "Python 3.11+"),
             ("pwsh/install.ps1", "Python 3.11+"),
             ("pwsh/kit-einrichten.ps1", "gebraucht wird 3.11 oder neuer"))
PROBE_RE = re.compile(r"sys\.version_info\[:2\] >= \(3, (\d+)\)")


def _lies(rel):
    pfad = WURZEL / rel
    if not pfad.is_file():
        pytest.skip(f"{rel} liegt in dieser Ablage nicht (nur im Kit)")
    return pfad.read_text(encoding="utf-8-sig")


@pytest.mark.parametrize("rel,anzahl", PROBEN)
def test_jede_probe_verlangt_3_11(rel, anzahl):
    gefunden = PROBE_RE.findall(_lies(rel))
    assert len(gefunden) == anzahl, (
        f"{rel}: {len(gefunden)} Versionsprobe(n) statt {anzahl} — eine neue "
        f"Probe gehoert in diese Liste, eine fehlende ist ein Befund.")
    assert set(gefunden) == {"11"}, (
        f"{rel}: Die Probe verlangt 3.{'/3.'.join(sorted(set(gefunden)))}, "
        f"nicht 3.11 (Entscheid des Owners vor S5).")


@pytest.mark.parametrize("rel,muster", VERGLEICHE)
def test_die_pwsh_vergleiche_verlangen_3_11(rel, muster):
    gefunden = re.findall(muster, _lies(rel))
    assert gefunden, f"{rel}: Der Versionsvergleich ist nicht mehr auffindbar."
    assert set(gefunden) == {"11"}, f"{rel}: verlangt 3.{gefunden}, nicht 3.11."


@pytest.mark.parametrize("rel,satz", MELDUNGEN)
def test_die_meldungen_nennen_3_11(rel, satz):
    text = _lies(rel)
    assert satz in text, f"{rel}: Die Meldung nennt nicht „{satz}“."
    for alt in ("3.8+", "3.8 oder neuer", "3.8 ist die"):
        assert alt not in text, f"{rel}: nennt noch „{alt}“."


def test_die_anleitung_nennt_3_11():
    text = _lies("doku/einrichtung.md")
    assert text.count("`python3` ≥ 3.11") == 2, (
        "doku/einrichtung.md nennt die Untergrenze nicht an beiden Stellen "
        "(Bordmittel, Werkzeuge) als 3.11.")
    assert "≥ 3.8" not in text


def _python_310(ordner):
    """Ein `python3`, der sich als 3.10 ausgibt, und ein echtes `python`."""
    ordner.mkdir()
    alt = ordner / "python3"
    alt.write_text(
        "#!/bin/sh\n"
        'if [ "$1" = "-c" ]; then\n'
        f'    exec "{sys.executable}" -c "import sys; sys.version_info = (3, 10, 0, \'final\', 0)\n$2"\n'
        "fi\n"
        f'exec "{sys.executable}" "$@"\n', encoding="utf-8", newline="\n")
    alt.chmod(0o755)
    echt = ordner / "python"
    echt.write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n',
                    encoding="utf-8", newline="\n")
    echt.chmod(0o755)


@pytest.mark.parametrize("rel,funktion", (("bash/install.sh", "finde_python"),
                                          ("bash/kit-test.sh", "kit_python")))
def test_ein_python_3_10_wird_uebersprungen(tmp_path, rel, funktion):
    verlange_bash()
    block = re.search(rf"{funktion}\(\)\s*\{{.*?\n\}}", _lies(rel), re.S)
    assert block, f"{funktion}() ist in {rel} nicht mehr auffindbar"
    _python_310(tmp_path / "bin")
    r = subprocess.run([BASH, "-c", block.group(0) + f"\n{funktion}\n"],
                       env={"PATH": str(tmp_path / "bin"), "HOME": str(tmp_path)},
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    assert r.returncode == 0, f"{funktion}() fand kein Python 3.11.\n{r.stderr}"
    assert r.stdout.strip() == "python", (
        f"{funktion}() nahm {r.stdout.strip()!r} — das gibt sich als Python 3.10 "
        f"aus, und die Werkbank braucht `tomllib` (3.11).")



def test_das_update_nennt_ein_zu_altes_python_beim_namen(tmp_path):
    """Ein Projekt, das mit Python 3.10 eingerichtet ist, trifft beim naechsten
    Update den Abgleich der konfigurierten Namen. Der Interpreter antwortet —
    er ist nur zu alt. Die Meldung sagt das, und nennt den Namen, unter dem
    hier ein 3.11 laeuft; „antwortet nicht“ schickte den Menschen auf die
    Suche nach einem Namen, den es schon gibt."""
    verlange_bash()
    block = re.search(r"python_abgleich\(\)\s*\{.*?\n\}", _lies("bash/install.sh"), re.S)
    assert block, "python_abgleich() ist in install.sh nicht mehr auffindbar"
    _python_310(tmp_path / "bin")
    ziel = tmp_path / "projekt"
    ziel.mkdir()
    (ziel / "team.config.sh").write_text(
        'TEAM_KOSTEN_TOOL="${TEAM_KOSTEN_TOOL:-python3 team/tools/kosten.py}"\n',
        encoding="utf-8", newline="\n")
    stummel = ("gelb() { echo \"$*\"; }; rot() { echo \"$*\"; }; gruen() { echo \"$*\"; }\n"
               "python_aus_config() { echo python3; }\n"
               f"ZIEL='{ziel}'; PYTHON=python; PYTHON_GEFUNDEN=1\n")
    r = subprocess.run([BASH, "-c", stummel + block.group(0) + "\npython_abgleich\n"],
                       env={"PATH": str(tmp_path / "bin"), "HOME": str(tmp_path)},
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=60)
    assert r.returncode != 0, r.stdout
    assert "'python3' ist Python 3.10 — zu alt (gebraucht wird 3.11 oder neuer)" in r.stdout, (
        r.stdout)
    assert "Hier laeuft Python 3.11+ unter dem Namen 'python'" in r.stdout, r.stdout

if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
