"""Abnahme K17, Stufe 5 (BL-13, Teil 2): Auf dem entfernten Weg fragt bau das Modell aus der Sitzung, mit dem
Schluessel und dem Zusatz fuer Datenschutz und Denken; das Protokoll nennt openrouter/. Ohne Netz: Sitzung
und Server sind Attrappen, gebaut wird in einem Wegwerf-Repo unter tmp_path."""
import subprocess

import bau
import protokoll
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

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
    def __init__(self, *args, **kwargs):
        raise AssertionError("LM Studio benutzt")


def _sitzung(url):
    class _Entfernt:
        def __init__(self, wurzel, *args, **kwargs):
            self.url, self.schluessel, self.modell_id = url, "sk-or-attrappe", "qwen/qwen3.8-27b"
            self.name = "openrouter/qwen/qwen3.8-27b"

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def modell(self, schluessel):
            return 0.0

    return _Entfernt


def test_anfrage_geht_an_openrouter(git_repo, monkeypatch, tmp_path):
    _projekt(git_repo, monkeypatch)
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", _Lokal)
    echt = bau.lmrest.auftrag
    schluessel = []

    def auftrag(*args, **kwargs):
        schluessel.append(kwargs.get("schluessel"))
        return echt(*args, **kwargs)

    monkeypatch.setattr(bau.lmrest, "auftrag", auftrag)
    with Attrappe("drehbuch", drehbuch=[_strom(FIX)]) as a:
        monkeypatch.setattr(bau.openrouter, "Sitzung", _sitzung(a.url))
        assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo, entfernt=True) == 0
        anfragen = list(a.anfragen)
    (anfrage,) = anfragen
    koerper = anfrage["koerper"]
    assert koerper["model"] == "qwen/qwen3.8-27b"
    assert koerper["provider"] == {"data_collection": "deny", "zdr": True}
    assert koerper["reasoning"] == {"effort": "medium"}
    assert schluessel == ["sk-or-attrappe"]
    (zeile,) = protokoll.lies(tmp_path / "protokoll-notizen")
    assert (zeile["modell"], zeile["versuch"], zeile["ergebnis"]) == ("openrouter/qwen/qwen3.8-27b", 1, "ok")


def test_lokal_ohne_schluessel_und_zusatz(git_repo, monkeypatch):
    _projekt(git_repo, monkeypatch)
    gesehen = []

    def auftrag(*args, **kwargs):
        gesehen.append((args[1], sorted(kwargs)))
        raise bau.lmrest.ServerNichtErreichbar("Attrappe weg")

    class _Sitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def modell(self, schluessel):
            return 0.0

    monkeypatch.setattr(bau.lmrest, "auftrag", auftrag)
    monkeypatch.setattr(bau.lmsteuerung, "Sitzung", _Sitzung)
    assert bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo) == 4
    assert gesehen == [(MODELL_TURBO, ["denkstufe", "max_tokens"])]
