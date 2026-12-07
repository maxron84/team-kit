"""Abnahme K9, Stufe 2 (BL-21): Nach dem Lauf schreibt `bau` das Ergebnis im Klartext auf stdout —
nicht bei `--trocken` und nicht bei einer Ablehnung vor dem Lauf."""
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
RECHNER = "def add(a, b):\n    return 0\n"
DAUER = re.compile(r"Dauer: (\d+ min )?\d+ s \(Tests \d+ s, Modell \d+ s\)")
KLARTEXT = ("Ergebnis:", "Grund:", "Dauer:", "Versuche:", "Weiter:")


def _fix(rumpf):
    return ("datei: src/rechner.py\n<<<<<<< SEARCH\ndef add(a, b):\n    return 0\n=======\n"
            f"def add(a, b):\n    return {rumpf}\n>>>>>>> REPLACE\n")


def _schreibe(wurzel, name, inhalt):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


def _commit(wurzel, text):
    for args in (["add", "-A"], ["commit", "-q", "-m", text]):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True,
                          text=True).stdout.strip()


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


@pytest.fixture
def projekt(git_repo):
    """Kleines Projekt mit einer Stufe."""
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": RECHNER,
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: ("# Plan\n\n## Stufe 1 — Addieren\n\nAddieren.\n\n"
               "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_add.py\n```\n"),
        "plans/plan/stufe-1/tests/test_add.py":
            "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }.items():
        _schreibe(git_repo, name, inhalt)
    _commit(git_repo, "projekt")
    return git_repo


def _bau(repo, tmp_path, *args, antworten=(), **extra):
    """`bau` für Stufe 1 wie dokumentiert; `antworten`: die Antwort des Modells je Versuch."""
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_URL="http://127.0.0.1:1")
    env.update(extra)
    befehl = [sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1", *args]

    def starte():
        return subprocess.run(befehl, cwd=repo, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    if not antworten:
        return starte()
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        env["WERKBANK_URL"] = a.url
        return starte()


def test_ergebnis_eines_gruenen_laufs(projekt, tmp_path):
    r = _bau(projekt, tmp_path, antworten=[_fix("a + b")])
    assert r.returncode == 0, r.stderr
    ende = r.stdout.splitlines()[-5:]
    assert ende[0] == "", ende
    assert ende[1] == f"Ergebnis: Stufe 1 gebaut, Commit {_git(projekt, 'rev-parse', 'HEAD')[:7]}", ende
    assert DAUER.fullmatch(ende[2]), ende
    assert ende[3] == f"Versuche: 1 von {bau.VERSUCHE}", ende
    assert ende[4] == "Weiter: nächste Stufe, nach der Kette volle Suite", ende
    assert r.stdout.count("Ergebnis:") == 1
    # stderr bleibt, wie es ist
    assert not [z for z in r.stderr.splitlines() if z.startswith(KLARTEXT)]


def test_ergebnis_einer_ablehnung(projekt, tmp_path):
    _schreibe(projekt, "tests/test_kaputt.py", "def test_kaputt():\n    assert False\n")
    _commit(projekt, "kaputt")
    r = _bau(projekt, tmp_path)
    assert r.returncode == 3, r.stderr
    assert r.stdout.splitlines()[-4:] == ["", "Ergebnis: abgelehnt, bevor das Modell lief",
                                          "Grund: Bestand rot (Code 1)",
                                          "Weiter: Suite reparieren, dann neu starten"], r.stdout
    assert "Dauer:" not in r.stdout and "Versuche:" not in r.stdout
    assert "werkbank: bau: abgelehnt: Bestand rot (Code 1):" in r.stderr.splitlines()


def test_ergebnis_einer_uebergabe(projekt, tmp_path):
    falsch = _fix("a - b")
    r = _bau(projekt, tmp_path, antworten=[falsch, falsch, falsch])
    assert r.returncode == 6, r.stderr
    bericht = re.search(r"^werkbank: bau: Bericht: (.+)$", r.stderr, flags=re.M)
    assert bericht, r.stderr
    ende = r.stdout.splitlines()[-6:]
    assert ende[0] == "", ende
    assert ende[1] == "Ergebnis: nicht gebaut, an dich übergeben; Baum zurückgesetzt", ende
    assert ende[2] == "Grund: Versuch 3: Abnahme bleibt rot (Code 1)", ende
    assert DAUER.fullmatch(ende[3]), ende
    assert ende[4] == f"Versuche: 3 von {bau.VERSUCHE}", ende
    assert ende[5] == f"Weiter: Bericht lesen: {bericht.group(1).strip()}", ende


def test_trocken_ohne_ergebnis(projekt, tmp_path):
    r = _bau(projekt, tmp_path, "--trocken")
    assert r.returncode == 0, r.stderr
    assert r.stdout.startswith("Auftrag: ")
    assert not [z for z in r.stdout.splitlines() if z.startswith(KLARTEXT)]


def test_ablehnung_vor_dem_lauf_ohne_ergebnis(projekt, tmp_path):
    # Notizordner im Repo, nicht ignoriert: abgelehnt, bevor der Lauf beginnt
    r = _bau(projekt, tmp_path, WERKBANK_NOTIZEN=str(projekt / "notizen"))
    assert r.returncode == 3, r.stderr
    assert r.stdout == ""
