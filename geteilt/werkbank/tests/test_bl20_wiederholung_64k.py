"""Abnahme K11, Stufe 4 (BL-20): Passt die Wiederholung nicht mehr ins Turbo, wohl aber ins
64K-Modell, lädt `bau` das 64K-Modell für die übrigen Versuche. Zurück zum Turbo geht ein Lauf nie."""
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
G32 = bauauftrag.GRENZE[MODELL_TURBO]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest
G64 = bauauftrag.GRENZE[MODELL_GROSS]  # die Zahl hält seit K19 tests/test_bl8_fenster_grenzen.py fest
KNAPP = (G32 - 4000) // 2                     # Zeilen in src/gross.py (je 2 Token): der erste Auftrag passt ins Turbo
LANG = "Ich weiß es nicht. " * 1100           # rund 7.300 Token: die Wiederholung passt nur ins 64K-Modell
SEHR_LANG = "Ich weiß es nicht. " * 6000      # rund 40.000 Token: die Wiederholung passt in keins
WECHSEL = re.compile(r"> Wiederholung passt nicht ins Turbo, das \d+K-Modell wird geladen …")  # 64K, seit K19 72K


def _wechsel(stdout):
    return [z for z in stdout.splitlines() if WECHSEL.fullmatch(z)]


def _schreibe(wurzel, name, inhalt):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(inhalt, encoding="utf-8")


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def _projekt(wurzel, zeilen):
    dateien = {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return a - b\n",
        "src/gross.py": "x = 1\n" * zeilen,
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: ("# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n```bauauftrag\n"
               "aendern: src/rechner.py\nlesen: src/gross.py\nabnahme: tests/test_add.py\n```\n"),
        "plans/plan/stufe-1/tests/test_add.py": "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }
    for name, inhalt in dateien.items():
        _schreibe(wurzel, name, inhalt)
    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "projekt")


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _bau(wurzel, tmp_path, antworten):
    """`bau` für Stufe 1 wie dokumentiert; liefert Ergebnis, Anfragen an den Server und Zustand von `lms`."""
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand))
    befehl = [sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1"]
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        env["WERKBANK_URL"] = a.url
        r = subprocess.run(befehl, cwd=wurzel, env=env, capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        anfragen = list(a.anfragen)
    return r, anfragen, json.loads(zustand.read_text())


def _ladungen(lms, was="load"):
    return [a[1] for a in lms["aufrufe"] if a[:1] == [was]]


def _text(anfrage):
    return anfrage["koerper"]["messages"][0]["content"][0]["text"]


def test_zu_grosse_wiederholung_wechselt_aufs_64k_modell(git_repo, tmp_path):
    _projekt(git_repo, KNAPP)
    r, anfragen, lms = _bau(git_repo, tmp_path, [LANG, FIX])
    assert r.returncode == 0, r.stderr[-300:]
    assert [x["koerper"]["model"] for x in anfragen] == [MODELL_TURBO, MODELL_GROSS]
    t1, t2 = (bauauftrag.schaetze(_text(x)) for x in anfragen)
    assert t1 <= G32 < t2 <= G64
    assert anfragen[0]["koerper"]["max_tokens"] == FENSTER[MODELL_TURBO] - t1  # K25 (BL-34)
    assert anfragen[1]["koerper"]["max_tokens"] == FENSTER[MODELL_GROSS] - t2
    assert _ladungen(lms) == [MODELL_TURBO, MODELL_GROSS]
    assert _ladungen(lms, "unload") == [MODELL_TURBO]  # K26 (BL-33): das 72K bleibt geladen
    assert lms["geladen"] == [MODELL_GROSS]
    assert len(_wechsel(r.stdout)) == 1
    assert f"[bau] wiederholung token={t2} grenze={G64} passt=True modell={MODELL_GROSS}\n" in r.stderr
    nachricht = _git(git_repo, "log", "-1", "--format=%B")
    assert f"Gebaut von der Werkbank mit {MODELL_TURBO}, {MODELL_GROSS}, lokal — nicht in USD." in nachricht
    assert f"Werkbank-Modell: {MODELL_TURBO}, {MODELL_GROSS}\n" in nachricht
    zeilen = protokoll.lies(tmp_path / "protokoll-notizen")
    assert [(z["versuch"], z["modell"]) for z in zeilen] == [(1, MODELL_TURBO), (2, MODELL_GROSS)]
    assert "laden_s" in zeilen[0] and "laden_s" in zeilen[1]


def test_nach_dem_wechsel_nie_zurueck_zum_turbo(git_repo, tmp_path):
    # Die dritte Anfrage (erster Auftrag, kurze Antwort) passte wieder ins Turbo; sie bleibt beim 64K-Modell.
    _projekt(git_repo, KNAPP)
    r, anfragen, lms = _bau(git_repo, tmp_path, [LANG, FALSCH, FALSCH])
    assert r.returncode == 6, r.stderr[-300:]
    assert [x["koerper"]["model"] for x in anfragen] == [MODELL_TURBO, MODELL_GROSS, MODELL_GROSS]
    assert bauauftrag.schaetze(_text(anfragen[2])) <= G32
    assert _ladungen(lms) == [MODELL_TURBO, MODELL_GROSS]
    assert len(_wechsel(r.stdout)) == 1
    (bericht,) = sorted((tmp_path / "protokoll-notizen" / "bau").glob("*.md"))
    assert f"- Modell: {MODELL_TURBO}, {MODELL_GROSS}\n" in bericht.read_text(encoding="utf-8")


def test_wiederholung_zu_gross_fuer_beide_endet_wie_bisher(git_repo, tmp_path):
    _projekt(git_repo, KNAPP)
    r, anfragen, lms = _bau(git_repo, tmp_path, [SEHR_LANG, FIX])
    assert r.returncode == 6, r.stderr[-300:]
    assert len(anfragen) == 1
    assert _ladungen(lms) == [MODELL_TURBO]
    # stderr kommt unter dem Test in der Zeichentafel des Systems an, der Klartext auf stdout in UTF-8
    assert "Grund: Wiederholung zu groß" in r.stdout, r.stdout[-300:]
    zeile = rf"^\[bau\] wiederholung token=\d+ grenze={G64} passt=False modell=-$"
    assert re.search(zeile, r.stderr, flags=re.M), r.stderr[-3000:]
    assert _wechsel(r.stdout) == []
