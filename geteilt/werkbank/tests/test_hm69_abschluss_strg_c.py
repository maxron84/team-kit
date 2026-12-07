"""HM-69: Strg+C an jeder Stelle von `abschluss.verb` endet mit Exit 130 und einer Zeile auf stderr."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import abschluss  # noqa: E402

PLAN = "plans/team-kaskade-11-modell-nach-zweck.md"


KOPF = ("# Kaskade 11 — Modell nach Zweck\n\n**Plan:** Kaskade 11 — Modell nach Zweck\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")


@pytest.fixture(autouse=True)
def _repo_mit_plan(git_repo, monkeypatch):
    """Im Kit: ein Test-Repo mit dem Plan — in `Feld H` las der Test den echten Plan von K11."""
    (git_repo / "plans").mkdir(exist_ok=True)
    (git_repo / PLAN).write_text(KOPF, encoding="utf-8")
    monkeypatch.chdir(git_repo)


def _fragen_datei(tmp_path, lokal):
    text = abschluss.fragen(11, "A", lokal=lokal).replace("Antwort:\n", "Antwort:\nja\n")
    (tmp_path / "abschluss-fragen.md").write_text(text, encoding="utf-8", newline="\n")


def _unterbrochen(*a, **k):
    raise KeyboardInterrupt


def test_strg_c_in_anfrage_lokal(tmp_path, monkeypatch, capsys):
    _fragen_datei(tmp_path, True)
    monkeypatch.setattr(abschluss, "stufen", _unterbrochen)
    code = abschluss.verb(PLAN, ziel=str(tmp_path / "abschluss.md"), lokal=True)
    assert code == 130
    assert "werkbank: abschluss:" in capsys.readouterr().err


def test_strg_c_ohne_lokal(tmp_path, monkeypatch, capsys):
    _fragen_datei(tmp_path, False)
    monkeypatch.setattr(abschluss, "doc", _unterbrochen)
    code = abschluss.verb(PLAN, ziel=str(tmp_path / "abschluss.md"))
    assert code == 130
    assert "werkbank: abschluss:" in capsys.readouterr().err
