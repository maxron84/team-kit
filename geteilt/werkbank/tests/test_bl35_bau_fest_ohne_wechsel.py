"""Abnahme K28, Stufe 9 (BL-35): Mit WERKBANK_MODELL wechselt bau auch in der Wiederholung nie das Modell. Passt die
Wiederholung nicht ins feste Modell, endet die Reihe mit Wiederholung zu groß und der Grenze des festen Modells;
passt sie, bleibt es beim festen Modell. Ohne die Variable wechselt bau wie bisher (K11, tests/test_bl20_*)."""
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
G32 = bauauftrag.GRENZE[MODELL_TURBO]
KNAPP = (G32 - 4000) // 2                     # Zeilen in src/gross.py (je 2 Token): der erste Auftrag passt ins Turbo
LANG = "Ich weiß es nicht. " * 1100           # rund 7.300 Token: die Wiederholung passt nur ins 72K-Modell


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


def _bau(wurzel, tmp_path, antworten, modell):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_MODELL=modell)
    befehl = [sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1"]
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        env["WERKBANK_URL"] = a.url
        r = subprocess.run(befehl, cwd=wurzel, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        anfragen = list(a.anfragen)
    return r, anfragen, json.loads(zustand.read_text())


def test_festes_turbo_wechselt_nie(git_repo, tmp_path):
    _projekt(git_repo)
    r, anfragen, lms = _bau(git_repo, tmp_path, [LANG, FIX], MODELL_TURBO)
    assert r.returncode == 6, r.stderr[-300:]
    assert [x["koerper"]["model"] for x in anfragen] == [MODELL_TURBO]
    assert [a[1] for a in lms["aufrufe"] if a[:1] == ["load"]] == [MODELL_TURBO]
    ausgabe = r.stdout + r.stderr
    assert "Wiederholung zu gro" in ausgabe and f"Grenze {G32} " in ausgabe
    assert "Wiederholung passt nicht ins Turbo" not in ausgabe


def test_festes_72k_bleibt_beim_72k(git_repo, tmp_path):
    _projekt(git_repo)
    r, anfragen, lms = _bau(git_repo, tmp_path, [LANG, FIX], MODELL_GROSS)
    assert r.returncode == 0, r.stderr[-300:]
    assert [x["koerper"]["model"] for x in anfragen] == [MODELL_GROSS, MODELL_GROSS]
    assert [a[1] for a in lms["aufrufe"] if a[:1] == ["load"]] == [MODELL_GROSS]
