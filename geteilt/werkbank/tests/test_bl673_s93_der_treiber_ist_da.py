"""Welle S93 (Kit-BL-673): Der Installer meldet den Treiber für MariaDB nur, wenn er wirklich fehlt.

DER ANLASS (2026-12-28, beide Suiten neben einem Lauf des Modells)
    Ein Test des Installers war rot, eine halbe Stunde vorher grün. Schuld ist die Bauart `php -m | grep -q
    pdo_mysql`: grep hört beim Treffer auf, php schreibt weiter und bricht ab, und unter `set -o pipefail` gilt die
    ganze Zeile dann als gescheitert. Teilen sich beide einen Kern, kam bei php in 200 von 300 Läufen „Der Treiber fuer
    MariaDB fehlt in PHP“, obwohl er da war. Der Mensch hätte dafür umsonst ein Paket als root installiert.

GEPRÜFT
    Die Funktion des Installers mit einem php, das nach dem Treffer noch weiterschreibt: keine Warnung. Mit einem php
    ohne den Treiber: die Warnung, samt der Zeile zum Installieren.
"""
import os
import re
import stat
import subprocess
from pathlib import Path

import pytest

INSTALLER = Path(__file__).resolve().parents[3] / "bash" / "install.sh"


def _funktion(text, name):
    m = re.search(rf"^{name}\(\) \{{(?: +#[^\n]*)?\n.*?^\}}\n", text, re.M | re.S)
    assert m, f"{name} steht nicht mehr in install.sh"
    return m.group(0)


def _programm(pfad, text):
    pfad.write_text("#!/bin/bash\n" + text, encoding="utf-8")
    pfad.chmod(pfad.stat().st_mode | stat.S_IXUSR)


@pytest.mark.parametrize("module, fehlt", [
    ("echo '[PHP Modules]'; echo pdo_mysql; sleep 0.3; echo readline; echo zlib", False),
    ("echo '[PHP Modules]'; echo PDO; echo pdo_mysql_alt; echo zlib", True),
    ("exit 1", True)])
def test_die_warnung_kommt_nur_wenn_der_treiber_fehlt(tmp_path, module, fehlt):
    if not INSTALLER.is_file() or os.name == "nt":
        pytest.skip("install.sh liegt nur im Kit und läuft unter Linux")
    text = INSTALLER.read_text(encoding="utf-8")
    assert re.search(r"^set -euo pipefail$", text, re.M), "ohne pipefail prüft dieser Test nichts"
    (tmp_path / "bin").mkdir()
    _programm(tmp_path / "bin" / "php", module + "\n")
    _programm(tmp_path / "bin" / "mariadb-install-db", "exit 0\n")
    ziel = tmp_path / "projekt"
    ziel.mkdir()
    (ziel / "werkbank.toml").write_text('[techstack]\nstack = "php"\n', encoding="utf-8")
    skript = ("set -euo pipefail\ngruen() { echo \"$*\"; }\ngelb() { echo \"$*\"; }\nGESCHRIEBEN=0\nUEBERSPRUNGEN=0\nFORCE=0\n"
              "TEST_ORDNER=tests\n"
              f"KIT='{INSTALLER.parents[1]}'\nZIEL='{ziel}'\nPATH='{tmp_path / 'bin'}':$PATH\n"
              + "".join(_funktion(text, name) for name in ("kopiere", "apt_zeile", "projekt_sprache", "werkbank_php"))
              + "werkbank_php\necho \"fertig $GESCHRIEBEN\"\n")
    r = subprocess.run(["bash", "-c", skript], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0 and r.stdout.endswith("fertig 2\n"), r.stdout + r.stderr
    assert ("Der Treiber fuer MariaDB fehlt in PHP" in r.stdout) is fehlt, r.stdout
    assert "PHP fehlt" not in r.stdout and "MariaDB fehlt:" not in r.stdout
    assert not fehlt or "apt install" in r.stdout
