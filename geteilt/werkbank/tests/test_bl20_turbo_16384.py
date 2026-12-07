"""Abnahme K11, Stufe 7 (BL-20, Entscheid des Owners 2026-10-31 beim Closeout): Auch im Turbo bekommt jede
Antwort 16.384 Token — die Grenze des Auftrags ist das Fenster minus AUSGABE_TOKEN, also 16.384.
Ein größerer Auftrag geht ins 64K-Modell. `notiz` bleibt bei 24.000 und 56.000. Seit K19 gelten die
Zahlen aus GRENZE (Turbo 28.672, großes Modell 57.344), festgehalten in tests/test_bl8_fenster_grenzen.py."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import bauauftrag
from lmsteuerung import FENSTER
from modellwahl import MODELL_TURBO, MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/plan.md"
G32 = bauauftrag.GRENZE[MODELL_TURBO]
G64 = bauauftrag.GRENZE[MODELL_GROSS]


def test_grenze_des_turbo_laesst_die_volle_antwort():
    assert G32 == FENSTER[MODELL_TURBO] - bauauftrag.AUSGABE_TOKEN
    assert G32 < G64
    # die Grenzen von bau stehen nur noch in GRENZE
    assert not hasattr(bauauftrag, "GRENZE_TURBO_TOKEN") and not hasattr(bauauftrag, "PROMPT_GRENZE_TOKEN")


def test_modell_fuer_an_der_neuen_grenze():
    assert bauauftrag.modell_fuer_token(G32) == MODELL_TURBO
    assert bauauftrag.modell_fuer_token(G32 + 1) == MODELL_GROSS
    assert bauauftrag.modell_fuer("a" * (3 * G32)) == MODELL_TURBO  # 3 Byte je Token
    assert bauauftrag.modell_fuer("a" * (3 * G32 + 1)) == MODELL_GROSS
    assert bauauftrag.passt("a" * (3 * G32)) and not bauauftrag.passt("a" * (3 * G32 + 1))
    assert bauauftrag.passt("a" * (3 * G32 + 1), MODELL_GROSS)


def test_jede_antwort_hat_16384_token():
    for modell, groessen in ((MODELL_TURBO, (3, 30000, 3 * G32)),
                             (MODELL_GROSS, (3 * G32 + 1, 3 * (G32 + G64) // 2, 3 * G64))):
        for n in groessen:
            text = "a" * n
            assert bauauftrag.modell_fuer(text) == modell
            assert bauauftrag.max_tokens(text, modell) == FENSTER[modell] - bauauftrag.schaetze(text)


def _projekt(wurzel, zeilen):
    """Kleines Projekt mit einer Stufe; `zeilen` > 0 legt `src/gross.py` (je Zeile 2 Token) als `lesen` dazu."""
    zaun = "aendern: src/rechner.py\n" + ("lesen: src/gross.py\n" if zeilen else "") + "abnahme: tests/test_add.py\n"
    dateien = {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: f"# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n```bauauftrag\n{zaun}```\n",
        "plans/plan/stufe-1/tests/test_add.py": "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }
    if zeilen:
        dateien["src/gross.py"] = "x = 1\n" * zeilen
    for name, inhalt in dateien.items():
        pfad = Path(wurzel) / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    for args in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def _trocken(wurzel, tmp_path):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_URL="http://127.0.0.1:9")
    r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1", "--trocken"],
                       cwd=wurzel, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r, json.loads(zustand.read_text())


def test_bau_trocken_kleiner_auftrag_nennt_die_grenze_des_turbo(git_repo, tmp_path):
    _projekt(git_repo, 0)
    r, lms = _trocken(git_repo, tmp_path)
    assert r.returncode == 0, r.stderr[-300:]
    assert re.match(rf"Auftrag: \d+ Byte, geschätzt \d+ Token, Grenze {G32} — passt\n", r.stdout), r.stdout[:300]
    zeile = rf"^\[bau\] auftrag token=\d+ grenze={G32} passt=True modell={re.escape(MODELL_TURBO)}$"
    assert re.search(zeile, r.stderr, flags=re.M), r.stderr[-300:]
    assert lms["aufrufe"] == []


def test_bau_trocken_auftrag_ueber_der_grenze_des_turbo_geht_ans_64k_modell(git_repo, tmp_path):
    # rund 4.700 geschätzte Token über der Grenze des Turbo: das große Modell
    _projekt(git_repo, G32 // 2 + 2000)
    r, lms = _trocken(git_repo, tmp_path)
    assert r.returncode == 0, r.stderr[-300:]
    m = re.match(rf"Auftrag: \d+ Byte, geschätzt (\d+) Token, Grenze {G64} — passt\n", r.stdout)
    assert m, r.stdout[:300]
    assert G32 < int(m.group(1)) <= G32 + 7000
    zeile = rf"^\[bau\] auftrag token=\d+ grenze={G64} passt=True modell={re.escape(MODELL_GROSS)}$"
    assert re.search(zeile, r.stderr, flags=re.M), r.stderr[-300:]
    assert lms["aufrufe"] == []
