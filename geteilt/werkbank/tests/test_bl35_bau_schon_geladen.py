"""Abnahme K27, Stufe 3 (Schönheitsfehler, Owner 07.11.): Ist das Modell beim Start von bau schon geladen, zeigt der
Klartext "> Schon geladen: Turbo" statt "> Modell wird geladen …"; ist es nicht geladen, bleibt die alte Zeile."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import bau
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/plan.md"
ALT = "> Modell wird geladen …"
NEU = "> Schon geladen: Turbo"
FIX = ("datei: src/rechner.py\n<<<<<<< SEARCH\ndef add(a, b):\n    return 0\n=======\n"
       "def add(a, b):\n    return a + b\n>>>>>>> REPLACE\n")


def _schreibe(wurzel, name, inhalt):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


@pytest.fixture
def projekt(git_repo):
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return 0\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: ("# Plan\n\n## Stufe 1 — Addieren\n\nAddieren.\n\n"
               "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_add.py\n```\n"),
        "plans/plan/stufe-1/tests/test_add.py":
            "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }.items():
        _schreibe(git_repo, name, inhalt)
    for args in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(git_repo), *args], check=True, capture_output=True)
    return git_repo


def _bau(repo, tmp_path, geladen):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": geladen, "aufrufe": []}), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    strom = [stueck({"content": FIX}), stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                           "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]
    with Attrappe("drehbuch", drehbuch=[strom]) as server:
        env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_URL=server.url)
        r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1"], cwd=repo,
                           env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r, [z for z in r.stdout.splitlines() if z.startswith("> ")]


def test_schon_geladen(projekt, tmp_path):
    r, schritte = _bau(projekt, tmp_path, [MODELL_TURBO])
    assert r.returncode == 0, r.stderr[-300:]
    assert NEU in schritte and ALT not in schritte, schritte
    assert schritte.index(NEU) < schritte.index(f"> Versuch 1 von {bau.VERSUCHE}: Modell schreibt …")


def test_nicht_geladen_bleibt_die_alte_zeile(projekt, tmp_path):
    r, schritte = _bau(projekt, tmp_path, [])
    assert r.returncode == 0, r.stderr[-300:]
    assert ALT in schritte and NEU not in schritte, schritte
