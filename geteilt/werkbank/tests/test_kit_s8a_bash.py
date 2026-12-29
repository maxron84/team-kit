"""Skizze H, Welle S8a (BL-385, BL-390): Die Werkbank lernt Bash — der Stack und der Bau.

DER ANLASS (2026-12-08)
    `Feld J` hat sein Produkt in Bash unter src/, die Tests in pytest; sie rufen die Skripte als Prozess auf. Die
    Werkbank kannte als Sprache des Produkts nur Python (BL-385). Beim Lesen für S8a fiel dazu auf: wege.stack wies
    den Wert der eigenen Vorlage ab — werkbank.toml trägt stack = "python", und bau endete mit „stack = python:
    erlaubt sind python, dart, flutter“ und Exit 3 (BL-390).

WAS HIER GEPRUEFT WIRD
    (1) stack nimmt python ausdrücklich und bash; ein anderer Wert nennt alle erlaubten.
    (2) Die Tabelle der Sprachen trägt je Sprache Endung, Zaun, Syntaxprüfung und Muster einer Funktion; pwsh
        (BL-387) ist dann eine weitere Zeile.
    (3) Der Bauauftrag nennt ein Bash-Projekt und zäunt .sh als bash ein.
    (4) Die Tests einer Änderung an src/<stamm>.sh: test_<stamm>.py (auch mit _ statt -) und jede Testdatei, die
        <stamm>.sh nennt.
    (5) bau baut eine Stufe in Bash; eine geänderte .sh mit Syntaxfehler scheitert an bash -n, bevor die Tests
        laufen. Mit stack = "python" ausdrücklich baut bau wie ohne (BL-390).
"""
import re
import shutil
from pathlib import Path

import pytest

import bau
import bauauftrag
import wege
from attrappe_server import Attrappe
from test_bau import PLAN, FIX, Umg, antwort_strom, eigen, projekt, _commit, _git, _schreibe  # noqa: F401 (projekt: Fixture)

SKRIPT = "src/status.sh"
ALT_SH = "#!/usr/bin/env bash\nset -euo pipefail\nzeige() {\n    echo alt\n}\nzeige\n"
TEST_ALT = ("import subprocess\n\n\ndef test_laeuft():\n"
            "    r = subprocess.run(['bash', 'src/status.sh'], capture_output=True, text=True)\n"
            "    assert r.returncode == 0\n")
TEST_NEU = ("import subprocess\n\n\ndef test_neu():\n"
            "    r = subprocess.run(['bash', 'src/status.sh'], capture_output=True, text=True)\n"
            "    assert r.stdout == 'neu\\n'\n")
QUELLE_SH = "plans/plan/stufe-1/tests/test_neu.py"
PLAN_SH = ("# Plan\n\n## Stufe 1 — Neu\n\nstatus.sh zeigt neu.\n\n```bauauftrag\naendern: src/status.sh\n"
           "abnahme: tests/test_neu.py\n```\n")
GUT_SH = "datei: src/status.sh\n<<<<<<< SEARCH\n    echo alt\n=======\n    echo neu\n>>>>>>> REPLACE\n"
KAPUTT_SH = ("datei: src/status.sh\n<<<<<<< SEARCH\n    echo alt\n=======\n    echo neu\n    if then\n"
             ">>>>>>> REPLACE\n")
BASH = pytest.mark.skipif(shutil.which("bash") is None, reason="bash fehlt")


def _toml(wurzel, stack):
    (Path(wurzel) / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")


# --- (1) der Stack ------------------------------------------------------------------------------

def test_stack_nimmt_python_ausdruecklich_und_bash(tmp_path):
    assert wege.stack(tmp_path) == "python"
    for wert in ("python", "bash", "dart", "flutter"):
        _toml(tmp_path, wert)
        assert wege.stack(tmp_path) == wert
    _toml(tmp_path, "ruby")
    # js seit Welle S75a, php seit S84a, flutter als Sprache mit eigener Brücke seit S92, pwsh seit S110
    with pytest.raises(wege.WegFalsch, match="erlaubt sind python, bash, js, php, flutter, pwsh, dart"):
        wege.stack(tmp_path)


# --- (2) die Tabelle der Sprachen ---------------------------------------------------------------

def test_die_tabelle_traegt_je_sprache_endung_zaun_pruefung_und_funktion():
    py, sh = wege.SPRACHEN["python"], wege.SPRACHEN["bash"]
    assert (py.endung, py.zaun, py.syntax) == (".py", "python", ())
    assert (sh.endung, sh.zaun, sh.syntax) == (".sh", "bash", ("bash", "-n"))
    assert wege.sprache("dart") is None and wege.sprache("bash") is sh
    skript = ("#!/usr/bin/env bash\nhilfe() {\n    echo h\n}\nfunction zeige {\n    :\n}\n"
              "function liste() {\n    :\n}\n  innen() { :; }\necho hilfe\n")
    assert wege.funktionen(sh, skript) == ["hilfe", "zeige", "liste"]
    assert wege.funktionen(py, "def a():\n    def b():\n        pass\nasync def c():\n    pass\n") == ["a", "c"]


# --- (3) der Bauauftrag -------------------------------------------------------------------------

def test_der_bauauftrag_nennt_ein_bash_projekt_und_zaeunt_bash_ein():
    auftrag = bauauftrag.Bauauftrag(plan=PLAN, stufe=1, titel="Neu", aufgabe="status.sh zeigt neu.",
                                    aendern=[SKRIPT])
    text = bauauftrag.baue(auftrag, {SKRIPT: ALT_SH}, "", stack="bash")
    assert "in einem Bash-Projekt" in text and "Python-Projekt" not in text
    assert "```bash\n#!/usr/bin/env bash" in text
    assert "in einem Python-Projekt" in bauauftrag.baue(auftrag, {SKRIPT: ALT_SH}, "")


# --- (4) die Tests einer Änderung ---------------------------------------------------------------

def test_die_tests_einer_aenderung_an_einem_skript(tmp_path, monkeypatch):
    monkeypatch.delenv("TEAM_TEST_ORDNER", raising=False)
    for name, text in (("tests/test_status.py", "x = 1\n"), ("tests/test_aufruf.py", "S = 'src/status.sh'\n"),
                       ("tests/test_fremd.py", "S = 'src/andere.sh'\n"), ("tests/test_debian_hilfe.py", "x\n"),
                       ("tests/test_geruest.py", "E = 'debian-hilfe.sh'\n")):
        _schreibe(tmp_path, name, text)
    assert bau._tests_der_aenderung(tmp_path, ["src/status.sh"], "bash") == ["tests/test_status.py",
                                                                             "tests/test_aufruf.py"]
    assert bau._tests_der_aenderung(tmp_path, ["src/debian-hilfe.sh"], "bash") == ["tests/test_debian_hilfe.py",
                                                                                   "tests/test_geruest.py"]
    assert bau._tests_der_aenderung(tmp_path, ["tests/test_fremd.py"], "bash") == ["tests/test_fremd.py"]
    assert bau._tests_der_aenderung(tmp_path, ["src/status.sh"], "python") == []


# --- (5) bau --------------------------------------------------------------------------------------

@pytest.fixture
def bash_projekt(git_repo):
    """Ein kleines Projekt in Bash: src/status.sh, ein Test, der es als Prozess ruft, ein Plan mit Abnahmequelle."""
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "bash")
    _schreibe(git_repo, SKRIPT, ALT_SH)
    _schreibe(git_repo, "tests/test_status.py", TEST_ALT)
    _schreibe(git_repo, PLAN, PLAN_SH)
    _schreibe(git_repo, QUELLE_SH, TEST_NEU)
    _commit(git_repo, "projekt in bash")
    return git_repo


@BASH
def test_bau_baut_eine_stufe_in_bash(tmp_path, bash_projekt):
    umg = Umg(tmp_path, bash_projekt)
    with eigen(GUT_SH) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
    assert "echo neu" in (Path(bash_projekt) / SKRIPT).read_text(encoding="utf-8")
    geaendert = set(_git(bash_projekt, "show", "--name-only", "--format=", "HEAD").split())
    assert geaendert == {SKRIPT, "tests/test_neu.py"}


@BASH
def test_ein_syntaxfehler_in_bash_scheitert_vor_den_tests(tmp_path, bash_projekt):
    umg = Umg(tmp_path, bash_projekt)
    vorher = umg.zustand_repo()
    with Attrappe("drehbuch", drehbuch=[antwort_strom(KAPUTT_SH)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr
    assert re.search(r"Syntax: bash -n src/status\.sh: .*syntax error", r.stderr), r.stderr[-1500:]
    assert "Abnahme bleibt rot" not in r.stderr
    assert umg.zustand_repo() == vorher


def test_mit_stack_python_ausdruecklich_baut_bau_wie_ohne(tmp_path, projekt):
    _toml(projekt, "python")
    _commit(projekt, "stack ausdruecklich")
    umg = Umg(tmp_path, projekt)
    with eigen(FIX) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr
