"""HM-172: WERKBANK_MODELL mit einem Auftrag über der Grenze des festen Modells endet
mit Exit 3, bevor eine Sitzung mit LM Studio beginnt — gleich ob das Modell schon geladen ist."""
import subprocess

import pytest

import bau
import bauauftrag
import lmrest
import lmsteuerung
from modellwahl import MODELL_TURBO


def _projekt(git_repo):
    """Minimalprojekt: grüner Bestand, rote Abnahme."""
    for name, inhalt in {
        "src/rechner.py": "def add(a, b):\n    return 0\n",
        "tests/test_alt.py": "def test_alt():\n    assert True\n",
        "plans/plan.md": ("# Plan\n\n## Stufe 1 — Addieren\n\n"
                          "```bauauftrag\naendern: src/rechner.py\nabnahme: tests/test_add.py\n```\n"),
        "plans/plan/stufe-1/tests/test_add.py":
            "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n",
    }.items():
        pfad = git_repo / name
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(inhalt, encoding="utf-8")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


class _Sitzung:
    """Attrappe für lmsteuerung.Sitzung: merkt jeden Aufruf von modell."""
    def __init__(self, url=None, geladen=()):
        self.vorher = geladen
        self.benutzt = ()
        self.geladen = []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, m):
        self.geladen.append(m)
        return 0.0


def test_festes_modell_nicht_geladen(git_repo, monkeypatch):
    """Modell nicht geladen, Auftrag über der Grenze: Exit 3, nichts geladen, keine Anfrage."""
    _projekt(git_repo)
    monkeypatch.setenv("WERKBANK_MODELL", MODELL_TURBO)
    monkeypatch.chdir(git_repo)

    monkeypatch.setattr(bauauftrag, "schaetze", lambda t: bauauftrag.GRENZE[MODELL_TURBO] + 1)

    sitzungen = []

    def _fabrik(url=None):
        s = _Sitzung(url)
        sitzungen.append(s)
        return s

    monkeypatch.setattr(lmsteuerung, "Sitzung", _fabrik)

    anfragen = []
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **k: anfragen.append(1) or None)

    code = bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo)
    assert code == 3
    assert all(s.geladen == [] for s in sitzungen)
    assert anfragen == []


def test_festes_modell_geladen(git_repo, monkeypatch):
    """Modell schon geladen, Auftrag über der Grenze: Exit 3, nichts neu geladen, keine Anfrage."""
    _projekt(git_repo)
    monkeypatch.setenv("WERKBANK_MODELL", MODELL_TURBO)
    monkeypatch.chdir(git_repo)

    monkeypatch.setattr(bauauftrag, "schaetze", lambda t: bauauftrag.GRENZE[MODELL_TURBO] + 1)

    sitzungen = []

    def _fabrik(url=None):
        s = _Sitzung(url, geladen=(MODELL_TURBO,))
        sitzungen.append(s)
        return s

    monkeypatch.setattr(lmsteuerung, "Sitzung", _fabrik)

    anfragen = []
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **k: anfragen.append(1) or None)

    code = bau.baue_stufe("plans/plan.md", 1, wurzel=git_repo)
    assert code == 3
    assert all(s.geladen == [] for s in sitzungen)
    assert anfragen == []
