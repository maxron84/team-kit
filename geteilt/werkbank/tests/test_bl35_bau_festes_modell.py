"""Abnahme K28, Stufe 8 (BL-35): WERKBANK_MODELL hält das Modell von bau fest. Leer wählt bau wie bisher nach Größe; ein
Schlüssel aus FENSTER gilt ohne Frage an LM Studio, ein neuer bekommt sein Fenster aus LM Studio (lms ps) und steht
danach in FENSTER und GRENZE; ohne gemeldetes Fenster und mit --entfernt lehnt bau ab. Ein Auftrag über dem Fenster
des festen Modells ist zu groß, auch wenn er in ein anderes passte."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import bau
import bauauftrag
import lmsteuerung
import protokoll
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO, MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent
LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/plan.md"
FIX = ("datei: src/rechner.py\n<<<<<<< SEARCH\ndef add(a, b):\n    return 0\n=======\n"
       "def add(a, b):\n    return a + b\n>>>>>>> REPLACE\n")


def _neu_aufraeumen(monkeypatch, schluessel):
    """Was _festes_modell für einen neuen Schlüssel einträgt, ist nach dem Test wieder weg."""
    for tabelle in (lmsteuerung.FENSTER, bauauftrag.GRENZE):
        monkeypatch.setitem(tabelle, schluessel, 0)
        monkeypatch.delitem(tabelle, schluessel)


def test_ohne_variable_wie_bisher(monkeypatch):
    monkeypatch.delenv("WERKBANK_MODELL", raising=False)
    assert bau._festes_modell() is None and bau._festes_modell(True) is None
    monkeypatch.setenv("WERKBANK_MODELL", "  ")
    assert bau._festes_modell() is None


def test_bekanntes_modell_ohne_frage_an_lm_studio(monkeypatch):
    monkeypatch.setenv("WERKBANK_MODELL", MODELL_GROSS)
    monkeypatch.setattr(lmsteuerung, "fenster", lambda *a: pytest.fail("LM Studio gefragt"))
    assert bau._festes_modell() == MODELL_GROSS


def test_neues_modell_fenster_aus_lm_studio(monkeypatch):
    _neu_aufraeumen(monkeypatch, "lokal/neu")
    monkeypatch.setenv("WERKBANK_MODELL", "lokal/neu")
    monkeypatch.setattr(lmsteuerung, "finde_lms", lambda *a: "lms")
    monkeypatch.setattr(lmsteuerung, "fenster", lambda lms, s: 50000 if (lms, s) == ("lms", "lokal/neu") else None)
    assert bau._festes_modell() == "lokal/neu"
    assert lmsteuerung.FENSTER["lokal/neu"] == 50000
    assert bauauftrag.GRENZE["lokal/neu"] == 50000 - bauauftrag.AUSGABE_TOKEN


def test_neues_modell_nicht_geladen(monkeypatch):
    _neu_aufraeumen(monkeypatch, "lokal/neu")
    monkeypatch.setenv("WERKBANK_MODELL", "lokal/neu")
    monkeypatch.setattr(lmsteuerung, "finde_lms", lambda *a: "lms")
    monkeypatch.setattr(lmsteuerung, "fenster", lambda lms, s: None)
    with pytest.raises(bau.Ablehnung, match="nicht geladen"):
        bau._festes_modell()
    assert "lokal/neu" not in lmsteuerung.FENSTER


def test_entfernt_lehnt_ab(monkeypatch):
    monkeypatch.setenv("WERKBANK_MODELL", MODELL_TURBO)
    with pytest.raises(bau.Ablehnung, match="nur lokal"):
        bau._festes_modell(True)


def _projekt(git_repo):
    for name, inhalt in {
        "pyproject.toml": '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n',
        "src/rechner.py": "def add(a, b):\n    return 0\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        PLAN: ("# Plan\n\n## Stufe 1 — Addieren\n\nAddieren.\n\n"
               "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_add.py\n```\n"),
        "plans/plan/stufe-1/tests/test_add.py":
            "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    for args in (["add", "-A"], ["commit", "-q", "-m", "projekt"]):
        subprocess.run(["git", "-C", str(git_repo), *args], check=True, capture_output=True)
    return git_repo


def _bau(repo, tmp_path, modell, lms):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps(dict({"server": True, "geladen": [], "aufrufe": []}, **lms)), encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PYTHONPATH"}
    strom = [stueck({"content": FIX}), stueck({}, finish="stop"),
             stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                           "completion_tokens_details": {"reasoning_tokens": 5}}), b"data: [DONE]\n\n"]
    with Attrappe("drehbuch", drehbuch=[strom]) as server:
        env.update(WERKBANK_LMS=str(LMS), ATTRAPPE_LMS_ZUSTAND=str(zustand), WERKBANK_URL=server.url,
                   WERKBANK_MODELL=modell)
        r = subprocess.run([sys.executable, str(WURZEL / "werkbank.py"), "bau", PLAN, "1"], cwd=repo,
                           env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        anfragen = list(server.anfragen)
    return r, anfragen, json.loads(zustand.read_text(encoding="utf-8"))


def test_bau_nimmt_das_feste_modell(git_repo, tmp_path):
    r, anfragen, lms = _bau(_projekt(git_repo), tmp_path, MODELL_GROSS, {})
    assert r.returncode == 0, r.stderr[-300:]
    assert [a["koerper"]["model"] for a in anfragen] == [MODELL_GROSS]
    assert [a[1] for a in lms["aufrufe"] if a[:1] == ["load"]] == [MODELL_GROSS]
    assert [z["modell"] for z in protokoll.lies(tmp_path / "protokoll-notizen")] == [MODELL_GROSS]


def test_neues_modell_mit_fenster_aus_lm_studio(git_repo, tmp_path):
    lms = {"geladen": ["lokal/neu"], "fenster": {"lokal/neu": 40000}}
    r, anfragen, _ = _bau(_projekt(git_repo), tmp_path, "lokal/neu", lms)
    assert r.returncode == 0, r.stderr[-300:]
    (a,) = anfragen
    t = bauauftrag.schaetze(a["koerper"]["messages"][0]["content"][0]["text"])
    assert a["koerper"]["model"] == "lokal/neu"
    assert a["koerper"]["max_tokens"] in (40000 - t, min(16384, 40000 - t))


def test_ueber_dem_fenster_zu_gross(git_repo, tmp_path):
    lms = {"geladen": ["lokal/klein"], "fenster": {"lokal/klein": 8000}}
    r, anfragen, _ = _bau(_projekt(git_repo), tmp_path, "lokal/klein", lms)
    assert r.returncode == 3, r.stderr[-300:]
    assert "Auftrag zu gro" in r.stderr + r.stdout and anfragen == []
