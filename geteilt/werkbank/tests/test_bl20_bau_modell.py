"""Abnahme K11, Stufe 3 (BL-20): `bau` wählt das Modell nach dem Auftrag — das Turbo bis zu seiner
Grenze, das 64K-Modell bis zu seiner (beide `bauauftrag.GRENZE`), darüber abgelehnt wie bisher."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import bauauftrag
import protokoll
from attrappe_server import Attrappe, stueck
from lmsteuerung import FENSTER
from modellwahl import MODELL_TURBO, MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/plan.md"
FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"
FALSCH = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a * b\n>>>>>>> REPLACE\n"
MITTEL = 15000    # Zeilen in src/gross.py: rund 31.000 geschätzte Token, passt nur ins 64K-Modell
ZU_GROSS = 30000  # rund 61.000 Token, für beide Modelle zu groß
G32 = bauauftrag.GRENZE[MODELL_TURBO]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest
G64 = bauauftrag.GRENZE[MODELL_GROSS]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest


def _schreibe(wurzel, name, inhalt):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def _projekt(wurzel, zeilen=0):
    """Kleines Projekt mit einer Stufe; `zeilen` > 0 legt `src/gross.py` als `lesen` dazu."""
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
        _schreibe(wurzel, name, inhalt)
    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "projekt")


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _bau(wurzel, tmp_path, *args, antworten=()):
    """`bau` für Stufe 1 wie dokumentiert; liefert Ergebnis, Anfragen an den Server und Zustand von `lms`."""
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
    befehl = [sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1", *args]
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        env["WERKBANK_URL"] = a.url
        r = subprocess.run(befehl, cwd=wurzel, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        anfragen = list(a.anfragen)
    return r, anfragen, json.loads(zustand.read_text())


def _ladungen(lms):
    return [a[1] for a in lms["aufrufe"] if a[:1] == ["load"]]


def _text(anfrage):
    return anfrage["koerper"]["messages"][0]["content"][0]["text"]


def test_kleiner_auftrag_bleibt_beim_turbo(git_repo, tmp_path):
    _projekt(git_repo)
    r, anfragen, lms = _bau(git_repo, tmp_path, antworten=[FIX])
    assert r.returncode == 0, r.stderr[-300:]
    assert _ladungen(lms) == [MODELL_TURBO]
    assert [x["koerper"]["model"] for x in anfragen] == [MODELL_TURBO]
    zeile = rf"^\[bau\] auftrag token=\d+ grenze={G32} passt=True modell={re.escape(MODELL_TURBO)}$"
    assert re.search(zeile, r.stderr, flags=re.M), r.stderr[-300:]
    nachricht = _git(git_repo, "log", "-1", "--format=%B")
    assert f"Gebaut von der Werkbank mit {MODELL_TURBO}, lokal — nicht in USD." in nachricht
    assert f"Werkbank-Modell: {MODELL_TURBO}\n" in nachricht


def test_mittlerer_auftrag_geht_ans_64k_modell(git_repo, tmp_path):
    _projekt(git_repo, MITTEL)
    r, anfragen, lms = _bau(git_repo, tmp_path, antworten=[FIX])
    assert r.returncode == 0, r.stderr[-300:]
    assert _ladungen(lms) == [MODELL_GROSS] and lms["geladen"] == [MODELL_GROSS]  # K26 (BL-33): bleibt geladen
    (anfrage,) = anfragen
    token = bauauftrag.schaetze(_text(anfrage))
    assert G32 < token <= G64
    assert anfrage["koerper"]["model"] == MODELL_GROSS
    assert anfrage["koerper"]["max_tokens"] == FENSTER[MODELL_GROSS] - token  # K25 (BL-34)
    assert f"[bau] auftrag token={token} grenze={G64} passt=True modell={MODELL_GROSS}\n" in r.stderr
    nachricht = _git(git_repo, "log", "-1", "--format=%B")
    assert f"Gebaut von der Werkbank mit {MODELL_GROSS}, lokal — nicht in USD." in nachricht
    assert f"Werkbank-Modell: {MODELL_GROSS}\n" in nachricht
    assert [z["modell"] for z in protokoll.lies(tmp_path / "protokoll-notizen")] == [MODELL_GROSS]


def test_zu_grosser_auftrag_wird_abgelehnt_ohne_zu_laden(git_repo, tmp_path):
    _projekt(git_repo, ZU_GROSS)
    r, anfragen, lms = _bau(git_repo, tmp_path, antworten=[FIX])
    assert r.returncode == 3, r.stderr[-300:]
    # stderr kommt unter dem Test in der Zeichentafel des Systems an, der Klartext auf stdout in UTF-8
    assert "Grund: Auftrag zu groß: Auftrag: " in r.stdout and f"Grenze {G64} — zu groß" in r.stdout, r.stdout[-300:]
    assert re.search(rf"^\[bau\] auftrag token=\d+ grenze={G64} passt=False modell=-$", r.stderr, flags=re.M), r.stderr[-300:]
    assert anfragen == [] and _ladungen(lms) == []


def test_trocken_nennt_die_grenze_des_gewaehlten_modells(git_repo, tmp_path):
    _projekt(git_repo, MITTEL)
    r, anfragen, lms = _bau(git_repo, tmp_path, "--trocken")
    assert r.returncode == 0, r.stderr[-300:]
    kopf = r.stdout.split("\n", 1)[0]
    assert re.fullmatch(rf"Auftrag: \d+ Byte, geschätzt \d+ Token, Grenze {G64} — passt", kopf), kopf
    assert anfragen == [] and lms["aufrufe"] == []


def test_trocken_zu_gross_nennt_die_grenze_des_64k_modells(git_repo, tmp_path):
    _projekt(git_repo, ZU_GROSS)
    r, anfragen, lms = _bau(git_repo, tmp_path, "--trocken")
    assert r.returncode == 3, r.stderr[-300:]
    kopf = r.stdout.split("\n", 1)[0]
    assert re.fullmatch(rf"Auftrag: \d+ Byte, geschätzt \d+ Token, Grenze {G64} — zu groß", kopf), kopf
    assert anfragen == [] and lms["aufrufe"] == []


def test_bericht_und_jeder_versuch_nennen_das_64k_modell(git_repo, tmp_path):
    _projekt(git_repo, MITTEL)
    r, anfragen, lms = _bau(git_repo, tmp_path, antworten=[FALSCH, FALSCH, FALSCH])
    assert r.returncode == 6, r.stderr[-300:]
    assert [x["koerper"]["model"] for x in anfragen] == [MODELL_GROSS] * 3
    rest = [FENSTER[MODELL_GROSS] - bauauftrag.schaetze(_text(x)) for x in anfragen]
    assert [x["koerper"]["max_tokens"] for x in anfragen] == rest  # K25 (BL-34): der ganze Rest des Fensters
    assert _ladungen(lms) == [MODELL_GROSS]
    (bericht,) = sorted((tmp_path / "protokoll-notizen" / "bau").glob("*.md"))
    text = bericht.read_text(encoding="utf-8")
    assert f"- Modell: {MODELL_GROSS}\n" in text
    assert f"- max_tokens: {anfragen[0]['koerper']['max_tokens']} (Versuch 1)\n" in text
    assert [z["modell"] for z in protokoll.lies(tmp_path / "protokoll-notizen")] == [MODELL_GROSS] * 3
