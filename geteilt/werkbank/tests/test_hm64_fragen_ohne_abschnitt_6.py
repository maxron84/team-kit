"""HM-64: Fragen-Datei aus einem --lokal-Lauf (ohne Abschnitt 6) bekommt ihn beim Lauf ohne --lokal."""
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


def test_fehlender_abschnitt_6_wird_angehaengt(tmp_path, capsys):
    ziel = tmp_path / "abschluss.md"
    text = abschluss.fragen(11, "A", lokal=True).replace("Antwort:\n", "Antwort:\nja\n")
    assert "## 6." not in text
    fragen_pfad = tmp_path / "abschluss-fragen.md"
    fragen_pfad.write_text(text, encoding="utf-8", newline="\n")

    code = abschluss.verb(PLAN, ziel=str(ziel))

    assert code == abschluss.EXIT_FRAGEN_OFFEN
    neu = fragen_pfad.read_text(encoding="utf-8")
    assert "## 6. Für Menschen" in neu
    assert neu.startswith(text)
    assert "Abschnitt 6 fehlte" in capsys.readouterr().out
    assert not ziel.exists()
