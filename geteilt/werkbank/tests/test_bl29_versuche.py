"""Abnahme K15, Stufe 3 (BL-29): bau macht bis zu fünf Versuche, den vierten und fünften nur nach einem
neuen Fehler. Ab dem dritten Versuch stehen die Fehler der früheren im Auftrag; nach einer
abgeschnittenen Antwort fragt der nächste Versuch mit weniger Denken. Ohne Karte: Attrappen."""
import json
import os
import subprocess
import sys
from pathlib import Path

import bau
import protokoll
from attrappe_server import Attrappe, stueck

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
NUTZUNG = {"prompt_tokens": 900, "completion_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 7}}
LANG = {"prompt_tokens": 700, "completion_tokens": 16384, "completion_tokens_details": {"reasoning_tokens": 16000}}
PLAN = ("# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n"
        "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_neu.py\n```\n")


def _block(neu):
    return f"datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    {neu}\n>>>>>>> REPLACE\n"


FIX = _block("return a + b")
SECHS = _block("return a * b")
SIEBEN = _block("return a + b + 2")
ACHT = _block("return a + b + 3")
NEUN = _block("return a + b + 4")
ZEHN = _block("return a + b + 5")


def _strom(text, grund="stop", usage=NUTZUNG):
    teile = [stueck({"content": text})] if text else []
    return teile + [stueck({}, finish=grund), stueck(usage=usage), b"data: [DONE]\n\n"]


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True,
                          capture_output=True).stdout.decode("utf-8", "replace")


def _bau(repo, tmp_path, stroeme):
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        "plans/plan.md": PLAN,
        "plans/plan/stufe-1/tests/test_neu.py": "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }.items():
        pfad = repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "projekt")
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    with Attrappe("drehbuch", drehbuch=stroeme) as a:
        env.update(WERKBANK_URL=a.url, WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
        r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", "plans/plan.md", "1"],
                           cwd=repo, env=env, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        anfragen = list(a.anfragen)
    return r, anfragen


def _text(anfrage):
    return anfrage["koerper"]["messages"][0]["content"][0]["text"]


def test_konstanten():
    assert (bau.VERSUCHE, bau.VERSUCHE_IMMER, bau.DENKSTUFE, bau.DENKSTUFE_KNAPP) == (5, 3, "medium", "low")


def test_vierter_versuch_nach_neuem_fehler(git_repo, tmp_path):
    r, anfragen = _bau(git_repo, tmp_path, [_strom(t) for t in (SECHS, "Kein Block.", SIEBEN, FIX)])
    assert r.returncode == 0, r.stderr[-300:]
    assert len(anfragen) == 4
    trailer = _git(git_repo, "log", "-1", "--format=%(trailers:only,unfold)")
    assert "Werkbank-Versuche: 4 von 5" in trailer
    zeilen = protokoll.lies(tmp_path / "protokoll-notizen")
    assert [z["versuch"] for z in zeilen] == [1, 2, 3, 4]


def test_gleicher_fehler_endet_nach_drei(git_repo, tmp_path):
    r, anfragen = _bau(git_repo, tmp_path, [_strom(t) for t in (SECHS, "Kein Block.", SECHS, FIX)])
    assert r.returncode == 6, r.stderr[-300:]
    assert len(anfragen) == 3
    assert "Versuche: 3 von 5" in r.stdout.splitlines()
    assert "[bau] versuch=3 fehler wie zuvor, keine weitere wiederholung" in r.stderr


def test_hoechstens_fuenf_versuche(git_repo, tmp_path):
    r, anfragen = _bau(git_repo, tmp_path, [_strom(t) for t in (SECHS, SIEBEN, ACHT, NEUN, ZEHN, FIX)])
    assert r.returncode == 6, r.stderr[-300:]
    assert len(anfragen) == 5
    assert "Versuche: 5 von 5" in r.stdout.splitlines()


def test_fruehere_versuche_ab_dem_dritten(git_repo, tmp_path):
    r, anfragen = _bau(git_repo, tmp_path, [_strom(t) for t in (SECHS, SIEBEN, FIX)])
    assert r.returncode == 0, r.stderr[-300:]
    zwei, drei = _text(anfragen[1]), _text(anfragen[2])
    assert "=== FRÜHERE VERSUCHE ===" not in zwei
    assert "=== FRÜHERE VERSUCHE ===" in drei
    assert "Versuch 1: Abnahme bleibt rot (Code 1)" in drei and "assert 6 == 5" in drei
    assert "=== DEIN VORIGER VERSUCH ===\n" + SIEBEN in drei
    assert drei.index("=== FRÜHERE VERSUCHE ===") < drei.index("=== DEIN VORIGER VERSUCH ===")


def test_weniger_denken_nach_abgeschnittener_antwort(git_repo, tmp_path):
    stroeme = [_strom("TEILTEXT", "length", LANG), _strom(SECHS), _strom(FIX)]
    r, anfragen = _bau(git_repo, tmp_path, stroeme)
    assert r.returncode == 0, r.stderr[-300:]
    assert [a["koerper"]["reasoning_effort"] for a in anfragen] == ["medium", "low", "medium"]
