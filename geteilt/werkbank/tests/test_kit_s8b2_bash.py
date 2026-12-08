"""Skizze H, Welle S8b2 (BL-385): aushaertung und die Zeile funktion: in bau für Skripte in Bash.

DER ANLASS (2026-12-08)
    Mit S8b1 schreibt plan Stufen an src/<name>.sh mit Zeilen funktion: (Funktionen, Zuweisungen, start). Aber bau
    prüfte nur bei .py, ob ein Versuch außerhalb der genannten Teile änderte, und aushaertung nahm die Stämme der Naht
    und die Namen aus aendern nur aus .py — einen Plan in Bash ließ sie ungeprüft durch.

WAS HIER GEPRUEFT WIRD
    (1) bashteile.ausserhalb: eine Änderung in einem genannten Teil zählt nicht, eine an einem anderen Teil, am
        Startblock ohne start oder am Kopf zählt; Leerzeilen zählen nicht.
    (2) bau lehnt einen Versuch ab, der in einer .sh außerhalb von funktion: ändert.
    (3) aushaertung: die Naht nennt Skripte (auch mit -), funktion: prüft gegen die Teile des Skripts und die Vorlagen
        im Zaun bash, und eine .sh ohne funktion: ist ein Hinweis.
"""
import re
import shutil
from pathlib import Path

import pytest

import aushaertung
import bashteile
import bau
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, antwort_strom, _commit, _schreibe
from test_kit_s8a_bash import ALT_SH, SKRIPT, TEST_ALT, QUELLE_SH, TEST_NEU, _toml

BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")
Z = "`" * 3
SKRIPT_ALT = "#!/usr/bin/env bash\nset -eu\n\nLIMIT=3\n\neins() {\n    echo 1\n}\n\nzwei() {\n    echo 2\n}\n\neins\n"


# --- (1) ausserhalb ---------------------------------------------------------------------------------------------------

def test_ausserhalb_nach_teilen():
    innen = SKRIPT_ALT.replace("echo 1", "echo eins")
    assert not bashteile.ausserhalb(SKRIPT_ALT, innen, ["eins"])
    assert bashteile.ausserhalb(SKRIPT_ALT, innen, ["zwei"])
    start = SKRIPT_ALT.replace("\neins\n", "\neins\nzwei\n")
    assert not bashteile.ausserhalb(SKRIPT_ALT, start, [bashteile.START])
    assert bashteile.ausserhalb(SKRIPT_ALT, start, ["eins"])
    kopf = SKRIPT_ALT.replace("set -eu", "set -euo pipefail")
    assert bashteile.ausserhalb(SKRIPT_ALT, kopf, ["eins", "zwei", bashteile.START])
    wert = SKRIPT_ALT.replace("LIMIT=3", "LIMIT=4")
    assert not bashteile.ausserhalb(SKRIPT_ALT, wert, ["LIMIT"]) and bashteile.ausserhalb(SKRIPT_ALT, wert, ["eins"])
    assert not bashteile.ausserhalb(SKRIPT_ALT, SKRIPT_ALT.replace("\n\nzwei", "\n\n\nzwei"), ["eins"])
    neu = SKRIPT_ALT.replace("\neins\n", "\ndrei() {\n    echo 3\n}\n\neins\n")
    assert not bashteile.ausserhalb(SKRIPT_ALT, neu, ["drei"])


# --- (2) bau -----------------------------------------------------------------------------------------------------------

PLAN_FUNKTION = ("# Plan\n\n## Stufe 1 — Neu\n\nzeige gibt neu aus.\n\n```bauauftrag\naendern: src/status.sh\n"
                 "funktion: zeige\nabnahme: tests/test_neu.py\n```\n")
AUSSEN = ("datei: src/status.sh\n<<<<<<< SEARCH\n    echo alt\n}\nzeige\n=======\n    echo neu\n}\nzeige\n"
          "echo noch\n>>>>>>> REPLACE\n")


@pytest.fixture
def projekt_mit_funktion(git_repo):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "bash")
    _schreibe(git_repo, SKRIPT, ALT_SH)
    _schreibe(git_repo, "tests/test_status.py", TEST_ALT)
    _schreibe(git_repo, PLAN, PLAN_FUNKTION)
    _schreibe(git_repo, QUELLE_SH, TEST_NEU.replace("r.stdout == 'neu\\n'", "r.stdout.startswith('neu')"))
    _commit(git_repo, "projekt in bash")
    return git_repo


@BASH
def test_bau_lehnt_eine_aenderung_ausserhalb_von_funktion_ab(tmp_path, projekt_mit_funktion):
    umg = Umg(tmp_path, projekt_mit_funktion)
    with Attrappe("drehbuch", drehbuch=[antwort_strom(AUSSEN)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert re.search(r"geändert außerhalb von funktion: zeige \(in src/status\.sh\)", r.stderr), r.stderr[-1500:]


# --- (3) aushaertung --------------------------------------------------------------------------------------------------

def _plan(wurzel, stufe, fokus):
    text = (f"# Kaskade 1 — X\n\n## Stufe 1 — A\n\nText.\n\n{Z}bash\nzwei() {{\n    echo zwei\n}}\n{Z}\n\n"
            f"{Z}bauauftrag\n{stufe}abnahme: tests/test_a.py\n{Z}\n\n## Red-Team-Fokus\n\n{Z}fokus\n{fokus}{Z}\n")
    _schreibe(wurzel, "plans/team-kaskade-1-x.md", text)
    _schreibe(wurzel, "plans/team-kaskade-1-x/stufe-1/tests/test_a.py", "def test_a():\n    pass\n")
    return "plans/team-kaskade-1-x.md"


def test_aushaertung_prueft_naht_und_funktion_in_bash(tmp_path):
    _schreibe(tmp_path, "src/debian-assistent.sh", SKRIPT_ALT)
    plan = _plan(tmp_path, "aendern: src/debian-assistent.sh\nfunktion: eins\nfunktion: zwei\nfunktion: start\n",
                 "naht: debian-assistent.eins: gibt 1 aus.\n")
    assert aushaertung.naht_pruefen(tmp_path, plan) == []
    assert aushaertung.funktion_pruefen(tmp_path, plan) == ([], [])
    plan = _plan(tmp_path, "aendern: src/debian-assistent.sh\nfunktion: drei\n", "naht: andere.x: nichts.\n")
    assert aushaertung.naht_pruefen(tmp_path, plan) == [
        "fokus: naht andere.x: nichts. nennt keine Datei aus aendern oder neu einer Stufe"]
    assert aushaertung.funktion_pruefen(tmp_path, plan)[0] == [
        "Stufe 1: funktion drei steht in keiner Datei aus aendern und in keiner Vorlage"]
    plan = _plan(tmp_path, "aendern: src/debian-assistent.sh\n", "naht: debian-assistent.eins: gibt 1 aus.\n")
    assert aushaertung.funktion_pruefen(tmp_path, plan)[1] == [
        "Stufe 1: ändert src/debian-assistent.sh ohne Zeile funktion (kein Zaun, keine Teile)"]
