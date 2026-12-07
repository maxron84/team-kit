"""Abnahme K9, Stufe 1 (BL-21): `bau` zeigt seine Schritte im Klartext auf stdout; stderr bleibt,
wie es ist, und `--trocken` zeigt keinen Klartext."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

import bau
from attrappe_server import Attrappe, stueck

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/plan.md"
RECHNER = "def add(a, b):\n    return 0\n\n\ndef sub(a, b):\n    return 0\n"
LAEUFT = "> Bestand: volle Testsuite läuft …"
MODELL = "> Modell wird geladen …"
ANTWORT = r"> Antwort nach \d+ s, Prüfung läuft …"


def _fix(name, rumpf):
    return (f"datei: src/rechner.py\n<<<<<<< SEARCH\ndef {name}(a, b):\n    return 0\n=======\n"
            f"def {name}(a, b):\n    return {rumpf}\n>>>>>>> REPLACE\n")


def _stufe(n, titel, abnahme):
    return (f"## Stufe {n} — {titel}\n\n{titel}.\n\n"
            f"```bauauftrag\naendern: src/rechner.py\nabnahme: tests/{abnahme}\n```\n\n")


def _schreibe(wurzel, name, inhalt):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


def _commit(wurzel, text):
    for args in (["add", "-A"], ["commit", "-q", "-m", text]):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _schritte(ausgabe):
    return [z for z in ausgabe.splitlines() if z.startswith("> ")]


@pytest.fixture
def projekt(git_repo):
    """Kleines Projekt: Stufe 1 ist zu bauen, die Abnahme von Stufe 2 ist schon grün."""
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": RECHNER,
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: "# Plan\n\n" + _stufe(1, "Addieren", "test_add.py") + _stufe(2, "Schon gebaut", "test_null.py"),
        "plans/plan/stufe-1/tests/test_add.py":
            "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
        "plans/plan/stufe-2/tests/test_null.py":
            "from rechner import sub\n\n\ndef test_null():\n    assert sub(1, 1) == 0\n",
    }.items():
        _schreibe(git_repo, name, inhalt)
    _commit(git_repo, "projekt")
    return git_repo


def _bau(repo, tmp_path, stufe, *args, antworten=()):
    """`bau` wie dokumentiert; `antworten`: die Antwort des Modells je Versuch."""
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_URL="http://127.0.0.1:1")
    befehl = [sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, str(stufe), *args]

    def starte():
        return subprocess.run(befehl, cwd=repo, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    if not antworten:
        return starte()
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        env["WERKBANK_URL"] = a.url
        return starte()


def test_schritte_eines_gruenen_laufs(projekt, tmp_path):
    r = _bau(projekt, tmp_path, 1, antworten=[_fix("add", "a + b")])
    assert r.returncode == 0, r.stderr
    schritte = _schritte(r.stdout)
    assert len(schritte) == 5, schritte
    assert schritte[0] == LAEUFT
    assert re.fullmatch(r"> Bestand grün \(\d+ s\)", schritte[1]), schritte[1]
    assert schritte[2] == MODELL
    assert schritte[3] == f"> Versuch 1 von {bau.VERSUCHE}: Modell schreibt …"
    assert re.fullmatch(ANTWORT, schritte[4]), schritte[4]
    # stderr bleibt, wie es ist: die [bau]-Zeilen stehen dort, der Klartext nur auf stdout
    zeilen = r.stderr.splitlines()
    for zeile in ("[bau] zustand ok", "[bau] bestand gruen", "[bau] versuch=1 gruen", "[bau] commit gemacht"):
        assert zeile in zeilen, zeile
    assert not [z for z in zeilen if z.startswith("> ")]


def test_gescheiterter_versuch_nennt_den_grund(projekt, tmp_path):
    r = _bau(projekt, tmp_path, 1, antworten=[_fix("add", "a - b"), _fix("add", "a + b")])
    assert r.returncode == 0, r.stderr
    schritte = _schritte(r.stdout)
    assert "> Versuch 1: Abnahme bleibt rot (Code 1)" in schritte, schritte
    i = schritte.index("> Versuch 1: Abnahme bleibt rot (Code 1)")
    assert re.fullmatch(ANTWORT, schritte[i - 1]), schritte
    assert schritte[i + 1] == f"> Versuch 2 von {bau.VERSUCHE}: Modell schreibt …", schritte
    assert schritte.count(MODELL) == 1, schritte


def test_gemerkter_bestand(projekt, tmp_path):
    # Stufe 2: der Bestand läuft voll und wird gemerkt, dann lehnt bau ab (Abnahme ohne Änderung grün)
    r = _bau(projekt, tmp_path, 2)
    assert r.returncode == 3, r.stderr
    r = _bau(projekt, tmp_path, 1, antworten=[_fix("add", "a + b")])
    assert r.returncode == 0, r.stderr
    schritte = _schritte(r.stdout)
    assert schritte[:1] == ["> Bestand grün (gemerkt, ohne Testlauf)"], schritte
    assert LAEUFT not in schritte


def test_roter_bestand_zeigt_nur_den_start(projekt, tmp_path):
    _schreibe(projekt, "tests/test_kaputt.py", "def test_kaputt():\n    assert False\n")
    _commit(projekt, "kaputt")
    r = _bau(projekt, tmp_path, 1)
    assert r.returncode == 3, r.stderr
    assert _schritte(r.stdout) == [LAEUFT]


def test_trocken_ohne_klartext(projekt, tmp_path):
    r = _bau(projekt, tmp_path, 1, "--trocken")
    assert r.returncode == 0, r.stderr
    assert r.stdout.startswith("Auftrag: ")
    assert LAEUFT not in r.stdout and "> Bestand grün" not in r.stdout
