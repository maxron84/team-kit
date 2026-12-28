"""Welle S102 (Kit-BL-412, BL-414 bis BL-417): Was in Bash läuft, grün ist und trotzdem falsch.

Alle fünf kommen aus Kaskade 1 von `Feld J` (2026-12-09 bis 2026-12-11), beim Gegenlesen gefunden, nicht vom Kit:
(1) Ein Test rief das echte apt der Maschine; ein anderer rief es und merkte es nicht, weil er nur den Exit-Code prüfte.
(2) Eine Funktion hieß start wie im Schnitt der Startblock. (3) Eine Vorlage überschrieb BASH_VERSION.
(4) Ein Fix schaltete mit set +e in einer Funktion den Abbruch bei Fehlern für das ganze Skript ab.
"""
import os
import re
import shutil
from pathlib import Path

import pytest

import bashteile
import bau
import planer
import selbstpruefung
import wege
import wissen
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, antwort_strom, _commit, _schreibe
from test_bl429_s18_startblock_bash import QUELLE, SKRIPT, _plan
from test_kit_s8a_bash import _toml

BASH = pytest.mark.skipif(os.name == "nt" or shutil.which("bash") is None, reason="ohne bash unter Linux")
KOPF = "#!/usr/bin/env bash\nset -euo pipefail\n\n"
START = f"\n{bashteile.WAECHTER}\n    zaehle\nfi\n"


# --- was eine Vorlage nicht darf ------------------------------------------------------------------------------------

def test_set_plus_e_ohne_rueckweg_faellt_auf():
    offen = KOPF + "zaehle() {\n    set +e\n    apt list\n}\n"
    assert bashteile.ohne_abbruch(offen) == ["zaehle"]
    zwei = KOPF + "a() { set +euo pipefail; true; }\nb() {\n    if true; then set +o errexit; fi\n}\n"
    assert bashteile.ohne_abbruch(zwei) == ["a", "b"]
    assert "if ! befehl; then" in bashteile.verboten(offen)[0]


@pytest.mark.parametrize("rumpf", [
    "    set +e\n    apt list\n    local rc=$?\n    set -e\n    return \"$rc\"\n",  # mit Rückweg
    "    ( set +e; false; true )\n",                      # in einer Subshell endet es mit ihr
    "    # nie set +e hier\n    printf 'set +e\\n'\n",      # nur davon die Rede
    "    cat <<EOF\nset +e\nEOF\n",                        # im Heredoc ist es Text
    "    set -e\n    set -u\n"])
def test_was_an_set_erlaubt_bleibt(rumpf):
    assert bashteile.ohne_abbruch(KOPF + "zaehle() {\n" + rumpf + "}\n" + START) == []


def test_ein_name_der_shell_ist_keine_eigene_variable():
    saetze = bashteile.verboten(KOPF + 'BASH_VERSION=""\nHOSTNAME="x"\n\nzaehle() {\n    true\n}\n' + START)
    assert [re.search(r"weist (\w+) zu", s).group(1) for s in saetze] == ["BASH_VERSION", "HOSTNAME"]
    # diese setzt ein Skript mit gutem Grund
    erlaubt = 'PATH="/usr/sbin:$PATH"\nIFS=$\'\\n\\t\'\nexport LC_ALL=C\nTZ=UTC\nSECONDS=0\nVERSION="1"\n'
    assert bashteile.verboten(KOPF + erlaubt + "\nzaehle() {\n    true\n}\n" + START) == []


def test_start_heisst_nur_der_startblock_und_ein_aelteres_skript_behaelt_seine_funktion():
    code = KOPF + "start() {\n    true\n}\n" + START
    assert len(bashteile.verboten(code)) == 1 and "So heißt im Schnitt der Startblock" in bashteile.verboten(code)[0]
    assert bashteile.verboten("start() {\n    true\n}\n", neu=False) == []


def test_plan_sagt_es_dem_modell_in_der_rueckmeldung():
    code = KOPF + "zaehle() {\n    set +e\n    apt list\n}\n" + START
    text = f"**Umsetzung:** Das neue Skript.\n\n```bash\n{code}```\n"
    with pytest.raises(planer.NichtInForm, match=r"die Funktion zaehle schaltet mit set \+e"):
        planer.vorlage_lesen(text, True, wege.SPRACHEN["bash"])
    assert "nie set +e" in planer.VORLAGE_BASH


def test_die_beispiele_der_karten_bestehen_die_neuen_sperren():
    """Eine Sperre, an der gute Skripte hängen, kostet Versuche und bringt nichts."""
    bloecke = 0
    for karte in sorted((wissen.ORDNER / "bash").glob("*.md")):
        for block in re.findall(r"```bash\n(.*?)```", karte.read_text(encoding="utf-8"), re.S):
            assert bashteile.verboten(block) == [], f"{karte.name}: {block[:200]}"
            bloecke += 1
    assert bloecke >= 8


# --- der Bau nimmt es auch nicht an ---------------------------------------------------------------------------------

BAU = KOPF + "zaehle() {\n    printf '0\\n'\n}\n" + START
TEST_BAU = ("import subprocess\n\n\ndef test_zaehle():\n"
            "    r = subprocess.run(['bash', 'src/werkzeug.sh'], capture_output=True, text=True)\n"
            "    assert r.stdout == '1\\n'\n")


def _antwort(rumpf):
    return (f"datei: {SKRIPT}\n<<<<<<< SEARCH\nzaehle() {{\n    printf '0\\n'\n}}\n=======\nzaehle() {{\n{rumpf}}}\n"
            ">>>>>>> REPLACE\n")


@BASH
@pytest.mark.parametrize("rumpf, gut", [("    set +e\n    printf '1\\n'\n", False),
                                        ("    set +e\n    false\n    set -e\n    printf '1\\n'\n", True)])
def test_bau_lehnt_set_plus_e_ohne_rueckweg_ab(tmp_path, git_repo, rumpf, gut):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "bash")
    _schreibe(git_repo, SKRIPT, BAU)
    _schreibe(git_repo, PLAN, _plan("zaehle"))
    _schreibe(git_repo, QUELLE, TEST_BAU)
    _commit(git_repo, "projekt in bash")
    umg = Umg(tmp_path, git_repo)
    with Attrappe("drehbuch", drehbuch=[antwort_strom(_antwort(rumpf))] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    if gut:
        assert r.returncode == 0, r.stdout + r.stderr
    else:
        assert r.returncode == bau.EXIT_UEBERGABE, r.stdout + r.stderr
        assert "set +e in der Funktion zaehle" in r.stderr, r.stderr[-1500:]


# --- kein Test erreicht das echte apt -------------------------------------------------------------------------------

STATUS = (KOPF + 'APT="${WERKZEUG_APT:-apt}"\n\n# Wie viele Updates warten.\nupdates() {\n'
          '    "$APT" list --upgradable 2>/dev/null | wc -l || true\n}\n\n' + bashteile.WAECHTER
          + "\n    updates\nfi\n")
NUR_EXIT = ("import subprocess\n\n\ndef test_status_endet_nicht_mit_2():\n"
            "    r = subprocess.run(['bash', 'src/status.sh'], capture_output=True, text=True)\n"
            "    assert r.returncode != 2\n")
MIT_ATTRAPPE = ("import os\nimport subprocess\n\n\ndef test_status(tmp_path):\n    apt = tmp_path / 'apt'\n"
                "    apt.write_text('#!/bin/sh\\necho eins\\necho zwei\\n')\n    apt.chmod(0o755)\n"
                "    r = subprocess.run(['bash', 'src/status.sh'], capture_output=True, text=True,\n"
                "                       env={**os.environ, %s})\n"
                "    assert r.stdout.split() == ['2']\n")


def _projekt(tmp_path):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "tests").mkdir()
    return w


@BASH
def test_ein_test_der_das_echte_apt_ruft_ist_rot_auch_wenn_er_nur_den_exit_code_prueft(tmp_path):
    w = _projekt(tmp_path)
    gruen, ausgabe = selbstpruefung.gruen(w, [("src/status.sh", STATUS, True)], NUR_EXIT, "tests/test_s.py")
    assert not gruen and ausgabe.startswith("Der Test ruft apt auf dieser Maschine: Er ersetzt es nicht."), ausgabe
    assert not (w / selbstpruefung.WACHE).exists(), "Die Wache steht nur in der Wegwerf-Kopie."


@BASH
@pytest.mark.parametrize("wie", ["'WERKZEUG_APT': str(apt)", "'PATH': f'{tmp_path}{os.pathsep}' + os.environ['PATH']"])
def test_eine_attrappe_ueber_die_variable_oder_vorn_in_path_geht_vor(tmp_path, wie):
    gruen, ausgabe = selbstpruefung.gruen(_projekt(tmp_path), [("src/status.sh", STATUS, True)], MIT_ATTRAPPE % wie,
                                          "tests/test_s.py")
    assert gruen, ausgabe


@BASH
def test_nachsehen_ob_es_apt_gibt_ruft_es_nicht(tmp_path):
    code = STATUS.replace('    "$APT" list --upgradable 2>/dev/null | wc -l || true\n',
                          '    command -v "$APT" >/dev/null && echo da\n')
    test = NUR_EXIT.replace("r.returncode != 2", "r.stdout == 'da\\n'")
    gruen, ausgabe = selbstpruefung.gruen(_projekt(tmp_path), [("src/status.sh", code, True)], test, "tests/test_s.py")
    assert gruen, ausgabe


def test_die_wache_merkt_sich_jeden_namen_einmal(tmp_path):
    ordner = Path(bashteile.wache_stellen(tmp_path / "w"))
    assert bashteile.gerufen(ordner) == []
    (ordner / "gerufen").write_text("apt\nsudo\napt\n", encoding="utf-8")
    assert bashteile.gerufen(ordner) == ["apt", "sudo"]
    assert {"apt", "systemctl", "sudo", "su"} <= {p.name for p in ordner.iterdir()}
