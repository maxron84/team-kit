"""Abnahme K19, Stufe 3 (BL-8, Platz 8 Teil 2): Passt die Wiederholung nicht ins Turbo, nennt bau das Modell,
das es lädt, mit seinem Kurznamen — seit K19 das 72K-Modell. Ohne Karte: lms und Server sind Attrappen."""
import json
import os
import subprocess
import sys
from pathlib import Path

import bauauftrag
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO, MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/plan.md"
FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"
KNAPP = (bauauftrag.GRENZE[MODELL_TURBO] - 4000) // 2  # Zeilen zu je 2 Token: der erste Auftrag passt ins Turbo
LANG = "Ich weiß es nicht. " * 1100                  # rund 7.300 Token: die Wiederholung passt nur ins große Modell


def _projekt(wurzel):
    dateien = {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "src/gross.py": "x = 1\n" * KNAPP,
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: ("# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n```bauauftrag\n"
               "aendern: src/rechner.py\nlesen: src/gross.py\nabnahme: tests/test_add.py\n```\n"),
        "plans/plan/stufe-1/tests/test_add.py": "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }
    for name, inhalt in dateien.items():
        pfad = Path(wurzel) / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    for args in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def test_wechsel_nennt_das_72k_modell(git_repo, tmp_path):
    _projekt(git_repo)
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
    with Attrappe("drehbuch", drehbuch=[_strom(LANG), _strom(FIX)]) as a:
        env["WERKBANK_URL"] = a.url
        r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1"], cwd=git_repo,
                           env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        modelle = [x["koerper"]["model"] for x in a.anfragen]
    assert r.returncode == 0, r.stderr[-300:]
    assert modelle == [MODELL_TURBO, MODELL_GROSS]
    assert "> Wiederholung passt nicht ins Turbo, das 72K-Modell wird geladen …" in r.stdout.splitlines()
    assert "64K-Modell" not in r.stdout
