"""Kit-BL-429, Skizze H, Welle S18: In einem Skript in Bash bleibt der Startblock am Ende.

DER ANLASS (2026-12-12)
    Im Feld legte Stufe 1 einer Kaskade ein Skript mit zwei Zuweisungen und dem Startblock im Wächter an, noch ohne
    Funktion. Die Stufen 2 bis 5 hängten ihre Funktionen hinter den Startblock an, und bau ließ das durch. Die
    Selbstprüfung des Plans hatte sie dagegen vor die Zuweisungen gesetzt: Ohne Funktion zählt bashteile alles nach dem
    Kopf zum Startblock, auch die Zuweisungen. Stufe 6 (funktion: start) sollte den Startblock nach der letzten
    Funktion ersetzen, den es so in der Datei nicht gab. Das Modell schob den Wächter samt Zuweisungen ans Ende, wie es
    richtig ist, und bau lehnte dreimal ab: „geändert außerhalb von funktion: start“.

WAS HIER GEPRUEFT WIRD
    (1) ausserhalb mit start: Ein Block im Wächter vor der letzten Funktion zählt zum Startblock, und eine Zuweisung,
        die unverändert in den Startblock wandert, zählt nicht als Änderung; eine geänderte zählt weiter, und ohne
        start bleibt alles, wie es war.
    (2) bau baut die Stufe aus dem Feld: Wächter und Zuweisung wandern ans Ende.
    (3) hinter_dem_startblock: Eine neue Funktion hinter dem Wächter ist ein Fehler, davor nicht; bau lehnt sie ab und
        nennt den Grund.
    (4) einsetzen: Ohne Funktion kommt eine neue Funktion hinter die Zuweisungen oben, vor den Wächter.
    (5) Der Bauauftrag in Bash nennt die Regel, und die Meldung zum Zaun sagt, was start in Bash ist.
"""
import re
import shutil
from pathlib import Path

import pytest

import bashteile
import bau
import bauauftrag
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, antwort_strom, eigen, _commit, _schreibe
from test_kit_s8a_bash import _toml

BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")

SKRIPT = "src/werkzeug.sh"
QUELLE = "plans/plan/stufe-1/tests/test_werkzeug_start.py"
KOPF = "#!/usr/bin/env bash\n# werkzeug — gibt eine Frage weiter.\nset -euo pipefail\n"
ZUWEISUNG = 'WERKZEUG_PROGRAMM="${PROJEKT_WERKZEUG_PROGRAMM:-echo}"\n'
OBEN = KOPF + "\n# shellcheck disable=SC2034\n" + ZUWEISUNG + "\n"
WACHE_LEER = 'if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then\n    true\nfi\n'
FUNKTIONEN = ('\n# Die Hilfe auf stdout.\nhilfe() {\n    echo "Aufruf: werkzeug.sh FRAGE"\n}\n\n'
              '# Die Frage weitergeben.\nfrage() {\n    "$WERKZEUG_PROGRAMM" "frage: $1"\n}\n')
START_NEU = ('if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then\n    case "${1:-}" in\n        --hilfe) hilfe ;;\n'
             '        "") hilfe >&2; exit 2 ;;\n        *) frage "$1" ;;\n    esac\nfi\n')
# So stand das Skript im Feld vor der Stufe, die den Startblock verdrahtet: der Wächter vor den Funktionen.
FELD = OBEN + WACHE_LEER + FUNKTIONEN


# --- (1) ausserhalb mit start -------------------------------------------------------------------------------------------

def test_ein_waechter_vor_den_funktionen_darf_ans_ende_wandern():
    richtig = OBEN + FUNKTIONEN + "\n" + START_NEU
    assert not bashteile.ausserhalb(FELD, richtig, [bashteile.START])
    # ohne start im Zaun bleibt das eine Änderung außerhalb
    assert bashteile.ausserhalb(FELD, richtig, ["hilfe"])


def test_eine_zuweisung_darf_unveraendert_in_den_startblock_wandern():
    wie_das_modell = KOPF + FUNKTIONEN + "\n" + ZUWEISUNG + "\n" + START_NEU
    assert not bashteile.ausserhalb(FELD, wie_das_modell, [bashteile.START])
    doppelt = OBEN + FUNKTIONEN + "\n" + ZUWEISUNG + "\n" + START_NEU
    assert not bashteile.ausserhalb(FELD, doppelt, [bashteile.START])


def test_eine_geaenderte_zuweisung_bleibt_eine_aenderung_ausserhalb():
    anders = ZUWEISUNG.replace(":-echo}", ":-printf}")
    oben_anders = OBEN.replace(ZUWEISUNG, anders) + FUNKTIONEN + "\n" + ZUWEISUNG + "\n" + START_NEU
    assert bashteile.ausserhalb(FELD, oben_anders, [bashteile.START])
    gewandert_und_anders = KOPF + FUNKTIONEN + "\n" + anders + "\n" + START_NEU
    assert bashteile.ausserhalb(FELD, gewandert_und_anders, [bashteile.START])
    funktion_anders = (OBEN + FUNKTIONEN).replace('echo "Aufruf', 'printf "%s\\n" "Aufruf') + "\n" + START_NEU
    assert bashteile.ausserhalb(FELD, funktion_anders, [bashteile.START])


# --- (2) bau baut die Stufe aus dem Feld --------------------------------------------------------------------------------

TEST_BESTAND = ("import subprocess\n\n\ndef test_hilfe_geladen():\n"
                "    r = subprocess.run(['bash', '-c', 'source src/werkzeug.sh && hilfe'], capture_output=True, "
                "text=True)\n    assert r.stdout == 'Aufruf: werkzeug.sh FRAGE\\n'\n")
TEST_START = ("import subprocess\n\n\ndef _lauf(*angaben):\n"
              "    return subprocess.run(['bash', 'src/werkzeug.sh', *angaben], capture_output=True, text=True)\n\n\n"
              "def test_hilfe():\n    r = _lauf('--hilfe')\n"
              "    assert r.returncode == 0 and r.stdout == 'Aufruf: werkzeug.sh FRAGE\\n'\n\n\n"
              "def test_frage():\n    r = _lauf('wetter')\n    assert r.returncode == 0 and r.stdout == 'frage: wetter\\n'\n")


def _plan(funktion):
    return (f"# Plan\n\n## Stufe 1 — Startblock\n\nDer Startblock ruft hilfe und frage.\n\n```bauauftrag\n"
            f"aendern: {SKRIPT}\nfunktion: {funktion}\nabnahme: tests/test_werkzeug_start.py\n```\n")


def _projekt(git_repo, skript, funktion, abnahme):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "bash")
    _schreibe(git_repo, SKRIPT, skript)
    _schreibe(git_repo, "tests/test_werkzeug.py", TEST_BESTAND)
    _schreibe(git_repo, PLAN, _plan(funktion))
    _schreibe(git_repo, QUELLE, abnahme)
    _commit(git_repo, "projekt in bash")
    return git_repo


# Die Antwort, wie das Modell im Feld sie gab: oben Wächter und Zuweisung weg, unten beides neu.
WIE_IM_FELD = (f"datei: {SKRIPT}\n<<<<<<< SEARCH\n# shellcheck disable=SC2034\n{ZUWEISUNG}\n{WACHE_LEER}\n"
               "# Die Hilfe auf stdout.\n=======\n# Die Hilfe auf stdout.\n>>>>>>> REPLACE\n\n"
               f"datei: {SKRIPT}\n<<<<<<< SEARCH\n    \"$WERKZEUG_PROGRAMM\" \"frage: $1\"\n}}\n=======\n"
               f"    \"$WERKZEUG_PROGRAMM\" \"frage: $1\"\n}}\n\n{ZUWEISUNG}\n{START_NEU}>>>>>>> REPLACE\n")


@BASH
def test_bau_verdrahtet_den_startblock_wie_im_feld(tmp_path, git_repo):
    _projekt(git_repo, FELD, "start", TEST_START)
    umg = Umg(tmp_path, git_repo)
    with eigen(WIE_IM_FELD) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stdout + r.stderr
    text = (Path(git_repo) / SKRIPT).read_text(encoding="utf-8")
    assert text.index("frage() {") < text.index(ZUWEISUNG) < text.index("case")
    assert text.count("BASH_SOURCE") == 1


AUSSEN = (f"datei: {SKRIPT}\n<<<<<<< SEARCH\n    echo \"Aufruf: werkzeug.sh FRAGE\"\n=======\n"
          f"    echo \"Aufruf: werkzeug.sh FRAGE\"\n    echo \"mehr\"\n>>>>>>> REPLACE\n")


@BASH
def test_die_meldung_zum_zaun_sagt_was_start_in_bash_ist(tmp_path, git_repo):
    _projekt(git_repo, FELD, "start", TEST_START)
    umg = Umg(tmp_path, git_repo)
    with Attrappe("drehbuch", drehbuch=[antwort_strom(AUSSEN)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_UEBERGABE, r.stdout + r.stderr
    assert re.search(r"geändert außerhalb von funktion: start \(in src/werkzeug\.sh\)", r.stderr), r.stderr[-1500:]
    assert "start ist der Startblock" in r.stderr and "import-Zeilen" not in r.stderr


# --- (3) eine neue Funktion hinter dem Wächter --------------------------------------------------------------------------

OHNE_FUNKTION = OBEN + WACHE_LEER
HILFE = 'hilfe() {\n    echo "Aufruf: werkzeug.sh FRAGE"\n}\n'


def test_eine_funktion_hinter_dem_waechter_ist_ein_fehler():
    dahinter = OHNE_FUNKTION + "\n" + HILFE
    assert bashteile.hinter_dem_startblock(OHNE_FUNKTION, dahinter) == "hilfe"
    davor = OBEN + HILFE + "\n" + WACHE_LEER
    assert bashteile.hinter_dem_startblock(OHNE_FUNKTION, davor) is None
    # stand der Wächter schon vorher vor einer Funktion, bleibt es dabei: kein neuer Fehler
    assert bashteile.hinter_dem_startblock(FELD, FELD + "\nnoch() {\n    :\n}\n") is None
    # ohne Wächter (ein Startblock wie ein case nach der letzten Funktion) gibt es nichts zu prüfen
    alt = KOPF + HILFE + 'case "${1:-}" in\n    *) hilfe ;;\nesac\n'
    assert bashteile.hinter_dem_startblock(alt, alt + "noch() {\n    :\n}\n") is None


TEST_HILFE = ("import subprocess\n\n\ndef test_hilfe():\n"
              "    r = subprocess.run(['bash', '-c', 'source src/werkzeug.sh && hilfe'], capture_output=True, "
              "text=True)\n    assert r.stdout == 'Aufruf: werkzeug.sh FRAGE\\n'\n")
DAHINTER = (f"datei: {SKRIPT}\n<<<<<<< SEARCH\n    true\nfi\n=======\n    true\nfi\n\n{HILFE}>>>>>>> REPLACE\n")
DAVOR = (f"datei: {SKRIPT}\n<<<<<<< SEARCH\n{ZUWEISUNG}=======\n{ZUWEISUNG}\n{HILFE}>>>>>>> REPLACE\n")


def _projekt_ohne_funktion(git_repo):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "bash")
    _schreibe(git_repo, SKRIPT, OHNE_FUNKTION)
    _schreibe(git_repo, PLAN, _plan("hilfe"))
    _schreibe(git_repo, QUELLE, TEST_HILFE)
    _commit(git_repo, "projekt in bash, noch ohne Funktion")
    return git_repo


@BASH
def test_bau_lehnt_eine_funktion_hinter_dem_waechter_ab(tmp_path, git_repo):
    _projekt_ohne_funktion(git_repo)
    umg = Umg(tmp_path, git_repo)
    with Attrappe("drehbuch", drehbuch=[antwort_strom(DAHINTER)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_UEBERGABE, r.stdout + r.stderr
    assert "die Funktion hilfe steht hinter dem Startblock" in r.stderr, r.stderr[-1500:]
    assert bashteile.WAECHTER in r.stderr


@BASH
def test_bau_nimmt_eine_funktion_vor_dem_waechter(tmp_path, git_repo):
    _projekt_ohne_funktion(git_repo)
    umg = Umg(tmp_path, git_repo)
    with eigen(DAVOR) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stdout + r.stderr
    text = (Path(git_repo) / SKRIPT).read_text(encoding="utf-8")
    assert text.index(ZUWEISUNG) < text.index("hilfe() {") < text.index("BASH_SOURCE")


# --- (4) einsetzen ohne Funktion ----------------------------------------------------------------------------------------

def test_einsetzen_ohne_funktion_setzt_die_funktion_vor_den_waechter():
    neu = bashteile.einsetzen(OHNE_FUNKTION, HILFE, neu=False)
    assert neu.index(ZUWEISUNG) < neu.index("hilfe() {") < neu.index(bashteile.WAECHTER), neu
    assert bashteile.namen(neu) == ["WERKZEUG_PROGRAMM", "hilfe", bashteile.START]
    zwei = bashteile.einsetzen(OHNE_FUNKTION, 'WERKZEUG_FRIST="${PROJEKT_WERKZEUG_FRIST:-5}"\n', neu=False)
    assert zwei.index(ZUWEISUNG) < zwei.index("WERKZEUG_FRIST=") < zwei.index(bashteile.WAECHTER), zwei
    # ohne Wächter bleibt die Regel von S8b1: vor den Startblock
    ohne_wache = KOPF + "\necho hallo\n"
    assert bashteile.einsetzen(ohne_wache, HILFE, neu=False).index("hilfe() {") < \
        bashteile.einsetzen(ohne_wache, HILFE, neu=False).index("echo hallo")


# --- (5) der Bauauftrag -------------------------------------------------------------------------------------------------

def test_der_bauauftrag_in_bash_nennt_die_regel():
    auftrag = bauauftrag.Bauauftrag(plan=PLAN, stufe=1, titel="Neu", aufgabe="hilfe gibt die Hilfe aus.",
                                    aendern=[SKRIPT])
    inhalte = {SKRIPT: OHNE_FUNKTION}
    regel = "eine neue Funktion kommt davor"
    assert regel in bauauftrag.baue(auftrag, inhalte, "(rot)", stack="bash")
    assert regel not in bauauftrag.baue(auftrag, inhalte, "(rot)", stack="python")
