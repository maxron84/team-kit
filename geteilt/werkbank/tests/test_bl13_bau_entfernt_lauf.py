"""Abnahme K17, Stufe 4 (BL-13, Teil 2): bau mit entfernt=True nimmt die Sitzung von OpenRouter statt LM
Studio, laedt nichts und baut mit denselben Pruefungen. Ein Fehler beim Schluessel ist Exit 3, OpenRouter
weg ist Exit 4, der Baum bleibt wie vorher. Ohne Zuruf bleibt LM Studio. Ohne Netz: Sitzung und Server
sind Attrappen, gebaut wird in einem Wegwerf-Repo unter tmp_path."""
import subprocess

import pytest

import bau
import openrouter
from attrappe_server import Attrappe, stueck

NUTZUNG = {"prompt_tokens": 900, "completion_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 7},
           "cost": 0.0123}
PLAN = ("# Plan\n\n## Stufe 1 — Addieren\n\nAdd soll addieren.\n\n"
        "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_neu.py\n```\n")
FIX = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE\n"


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"), stueck(usage=NUTZUNG), b"data: [DONE]\n\n"]


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True,
                          capture_output=True).stdout.decode("utf-8", "replace")


def _projekt(repo, monkeypatch):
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
    monkeypatch.chdir(repo)


class _Lokal:
    """LM Studio darf auf dem entfernten Weg nicht vorkommen."""

    def __init__(self, *args, **kwargs):
        raise AssertionError("LM Studio benutzt")


class _LokalWeg:
    def __init__(self, *args, **kwargs):
        raise bau.lmsteuerung.LmStudioFehler("LM Studio Attrappe weg")


def _sitzung(url, fehler=None):
    class _Entfernt:
        def __init__(self, wurzel, *args, **kwargs):
            self.url, self.schluessel, self.modell_id = url, "sk-or-attrappe", "qwen/qwen3.8-27b"
            self.name = "openrouter/qwen/qwen3.8-27b"

        def __enter__(self):
            if fehler is not None:
                raise fehler
            return self

        def __exit__(self, *args):
            return False

        def modell(self, schluessel):
            return 0.0

    return _Entfernt


def test_entfernt_baut_ohne_lm_studio(git_repo, monkeypatch):
    _projekt(git_repo, monkeypatch)
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", _Lokal)
    with Attrappe("drehbuch", drehbuch=[_strom(FIX)]) as a:
        monkeypatch.setattr(bau.openrouter, "Sitzung", _sitzung(a.url))
        code = bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo, entfernt=True)
        anfragen = list(a.anfragen)
    assert code == 0
    assert len(anfragen) == 1
    nachricht = _git(git_repo, "log", "-1", "--format=%B")
    assert "Werkbank-Modell: openrouter/qwen/qwen3.8-27b\n" in nachricht
    assert "(laden 0.0, " in nachricht
    assert "return a + b" in (git_repo / "src" / "rechner.py").read_text(encoding="utf-8")


@pytest.mark.parametrize("fehler,code,text", [
    (openrouter.OpenRouterFalsch("OPENROUTER_API_KEY fehlt"), 3, "abgelehnt: OPENROUTER_API_KEY fehlt"),
    (openrouter.OpenRouterWeg("OpenRouter nicht erreichbar"), 4, "OpenRouter: OpenRouter nicht erreichbar")])
def test_fehler_der_sitzung(git_repo, monkeypatch, capsys, fehler, code, text):
    _projekt(git_repo, monkeypatch)
    vorher = _git(git_repo, "rev-parse", "HEAD")
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", _Lokal)
    monkeypatch.setattr(bau.openrouter, "Sitzung", _sitzung("http://127.0.0.1:9", fehler))
    assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo, entfernt=True) == code
    assert text in capsys.readouterr().err
    assert _git(git_repo, "rev-parse", "HEAD") == vorher
    assert _git(git_repo, "status", "--porcelain") == ""


def test_ohne_zuruf_bleibt_lm_studio(git_repo, monkeypatch):
    _projekt(git_repo, monkeypatch)
    monkeypatch.setattr(bau.openrouter, "Sitzung", _sitzung("http://127.0.0.1:9", AssertionError("OpenRouter")))
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", _LokalWeg)
    assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo) == 4
    assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo, entfernt=False) == 4
