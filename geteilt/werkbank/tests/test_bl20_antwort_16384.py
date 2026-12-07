"""Abnahme K11, Stufe 6 (BL-20, Entscheid des Owners 2026-10-31): Im 64K-Modell bekommt jede Antwort
16.384 Token — die Grenze des Auftrags ist das Fenster minus AUSGABE_TOKEN, also 49.152. `notiz`
bleibt bei 56.000; die Grenze des Turbo hält Stufe 7 fest. Seit K19 gelten die Zahlen aus GRENZE
(großes Modell 57.344), festgehalten in tests/test_bl8_fenster_grenzen.py."""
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


def test_grenze_des_64k_modells_laesst_die_volle_antwort():
    assert G64 == FENSTER[MODELL_GROSS] - bauauftrag.AUSGABE_TOKEN


def test_modell_fuer_an_der_neuen_grenze():
    assert bauauftrag.modell_fuer_token(G64) == MODELL_GROSS
    assert bauauftrag.modell_fuer_token(G64 + 1) is None
    assert bauauftrag.modell_fuer("a" * (3 * G64)) == MODELL_GROSS  # 3 Byte je Token
    assert bauauftrag.modell_fuer("a" * (3 * G64 + 1)) is None
    assert bauauftrag.passt("a" * (3 * G64), MODELL_GROSS)
    assert not bauauftrag.passt("a" * (3 * G64 + 1), MODELL_GROSS)


def test_jede_antwort_im_64k_modell_hat_16384_token():
    for n in (3 * G32 + 3, 3 * (G32 + G64) // 2, 3 * G64):
        text = "a" * n
        assert bauauftrag.modell_fuer(text) == MODELL_GROSS
        assert bauauftrag.max_tokens(text, MODELL_GROSS) == FENSTER[MODELL_GROSS] - bauauftrag.schaetze(text)


def test_bau_trocken_lehnt_einen_auftrag_ueber_der_grenze_ab(git_repo, tmp_path):
    # rund 2.700 geschätzte Token über der Grenze des großen Modells: zu groß
    zaun = "aendern: src/rechner.py\nlesen: src/gross.py\nabnahme: tests/test_add.py\n"
    dateien = {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "src/gross.py": "x = 1\n" * (G64 // 2 + 1000),
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: f"# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n```bauauftrag\n{zaun}```\n",
        "plans/plan/stufe-1/tests/test_add.py": "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }
    for name, inhalt in dateien.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    for args in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(git_repo), *args], check=True, capture_output=True)
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_URL="http://127.0.0.1:9")
    r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1", "--trocken"],
                       cwd=git_repo, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert r.returncode == 3, r.stderr[-2000:]
    m = re.match(rf"Auftrag: \d+ Byte, geschätzt (\d+) Token, Grenze {G64} — zu groß\n", r.stdout)
    assert m, r.stdout[:300]
    assert G64 < int(m.group(1)) <= G64 + 5000
    assert re.search(rf"^\[bau\] auftrag token=\d+ grenze={G64} passt=False modell=-$", r.stderr, flags=re.M), r.stderr[-2000:]
    assert json.loads(zustand.read_text())["aufrufe"] == []
