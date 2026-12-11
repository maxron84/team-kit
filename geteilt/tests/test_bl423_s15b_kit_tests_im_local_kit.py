"""Skizze H, Welle S15b (Kit-BL-423, Kit-BL-424): die Tests des Kits in einer Installation mit --lokal.

DER ANLASS (2026-12-11)
    Beim Einrichten des nächsten Projekts nach dem Howto meldete der Selbsttest des Installers:
    „ERROR collecting team/tests/test_bl15_reproducer_zeile_ankertauglich.py … Regeldatei: keine der Quellen existiert:
    ['bootstrap/CLAUDE.md.vorlage', 'CLAUDE.md']“ und „Interrupted: 1 error during collection“. Welle S15a legt mit
    --lokal keine CLAUDE.md mehr an. Ihre Tests installierten mit --ohne-selbsttest, und kit-test.sh fuhr in der
    Installation mit --lokal nur die Suite der Werkbank: Die Tests des Kits liefen dort nirgends.
    Dabei fiel auf, dass das Howto als Prüfbefehl `python3 -m pytest -q` empfahl. Ohne Ordner sammelt pytest in einem
    Projekt auch die Tests des Kits unter team/ ein, in einer frischen Installation mit --lokal 5493 statt der eigenen.

WAS HIER GEPRUEFT WIRD
    (1) In einer frischen Installation mit --lokal sammelt pytest team/tests ohne Fehler, und test_bl15 überspringt
        die Regeldatei sichtbar, mit Kit-BL-423 im Grund.
    (2) Der Selbsttest des Kits fährt die Tests des Kits in der Installation mit --lokal: kit-test.sh in Schritt 5d,
        kit-test.ps1 in Schritt 6d (blind geschrieben, plans/windows-nachweis.md).
    (3) Das Howto nennt als Prüfbefehl `python3 -m pytest -q tests`, mit dem Ordner der Tests (Kit-BL-424).
"""
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_bl354_s5a_die_werkbank_im_kit as h5a  # noqa: E402

WURZEL = h5a.WURZEL


def _pytest(ziel, *argumente):
    umgebung = {k: v for k, v in os.environ.items()
                if not k.startswith(("TEAM_", "CLAUDE", "WERKBANK_")) and k != "OPENROUTER_API_KEY"}
    r = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *argumente], cwd=ziel,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=umgebung,
                       stdin=subprocess.DEVNULL, timeout=600)
    return r.returncode, r.stdout + r.stderr


# --- (1) die Tests des Kits in der Installation -----------------------------------------------------------------------

def test_die_tests_des_kits_sammeln_sich_in_einer_installation_mit_lokal(tmp_path):
    h5a._nur_im_kit()
    ziel = h5a._ziel(tmp_path)
    rc, aus = h5a._installiere(ziel, "--lokal")
    assert rc == 0, aus
    assert not (ziel / "CLAUDE.md").exists() and (ziel / "AGENTS.md").is_file()
    rc, aus = _pytest(ziel, "--collect-only", "-q", "team/tests")
    assert rc == 0, aus[-3000:]
    assert re.search(r"^\d+ tests collected in ", aus, re.M), aus[-3000:]
    rc, aus = _pytest(ziel, "-q", "-rs", "team/tests/test_bl15_reproducer_zeile_ankertauglich.py")
    assert rc == 0, aus[-3000:]
    assert re.search(r"SKIPPED \[3\] .*Kit-BL-423", aus), aus[-3000:]


# --- (2) der Selbsttest des Kits --------------------------------------------------------------------------------------

def test_der_selbsttest_des_kits_faehrt_die_tests_des_kits_in_der_installation_mit_lokal():
    h5a._nur_im_kit()
    sh = (WURZEL / "bash" / "kit-test.sh").read_text(encoding="utf-8")
    aufruf = '(cd "$LOKAL_ZIEL" && suite_mitschnitt "$LOKAL_ZIEL.team.log" "$KIT_PYTHON")'
    assert aufruf in sh, "kit-test.sh, Schritt 5d"
    assert sh.index('kopf "5d/11') < sh.index(aufruf) < sh.index("# BL-8: --update")
    ps1 = (WURZEL / "pwsh" / "kit-test.ps1").read_text(encoding="utf-8-sig")
    aufruf = "$rcLokal = Suite-Mitschnitt $lokalZiel $teamLog $ptBefehl @('-m', 'pytest')"
    assert aufruf in ps1, "kit-test.ps1, Schritt 6d"
    assert ps1.index("Kopf '6d/9") < ps1.index(aufruf) < ps1.index("Kopf '7/9")


# --- (3) das Howto ----------------------------------------------------------------------------------------------------

def test_das_howto_nennt_den_pruefbefehl_mit_dem_ordner_der_tests():
    h5a._nur_im_kit()
    howto = (WURZEL / "doku" / "howto-lokal-mit-cline.md").read_text(encoding="utf-8")
    assert "| Prüfbefehl | `python3 -m pytest -q tests`" in howto
    assert "`python3 -m pytest -q`," not in howto, "Ohne Ordner sammelt pytest die Tests des Kits unter team/ ein."
