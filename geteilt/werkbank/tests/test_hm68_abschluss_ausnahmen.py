"""HM-68: `abschluss.verb` meldet Programmfehler mit Code statt Traceback."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import abschluss  # noqa: E402
import bausteine  # noqa: E402
import werkbank  # noqa: E402

PLAN = "plans/team-kaskade-11-modell-nach-zweck.md"

KOPF = ("# Kaskade 11 — Modell nach Zweck\n\n**Plan:** Kaskade 11 — Modell nach Zweck\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")


@pytest.fixture(autouse=True)
def _repo_mit_plan(git_repo, monkeypatch):
    """Im Kit: ein Test-Repo mit dem Plan — in `Feld H` las der Test den echten Plan von K11 im Repo der Werkbank
    (und uebersprang sich in einer Kopie ohne .git)."""
    (git_repo / "plans").mkdir(exist_ok=True)
    (git_repo / PLAN).write_text(KOPF, encoding="utf-8")
    monkeypatch.chdir(git_repo)


def test_fragen_datei_in_ansi(tmp_path, capsys):
    ziel = tmp_path / "abschluss.md"
    text = abschluss.fragen(11, "A", lokal=True).replace("Antwort:\n", "Antwort:\nfür\n")
    (tmp_path / "abschluss-fragen.md").write_bytes(text.encode("cp1252"))

    code = werkbank.main(["abschluss", PLAN, "--ziel", str(ziel)])

    assert code == 3
    assert "werkbank: abschluss:" in capsys.readouterr().err


def test_bausteinfehler(tmp_path, monkeypatch, capsys):
    ziel = tmp_path / "abschluss.md"
    text = abschluss.fragen(11, "A", lokal=False)
    text = text.replace("Antwort:\n", "Antwort:\nja\n")
    (tmp_path / "abschluss-fragen.md").write_text(text, encoding="utf-8", newline="\n")

    def kaputt(*a, **k):
        raise bausteine.BausteinFehler("git kaputt")

    monkeypatch.setattr(abschluss, "doc", kaputt)
    code = abschluss.verb(PLAN, ziel=str(ziel))

    assert code == 1
    assert "git kaputt" in capsys.readouterr().err


def test_oserror_beim_schreiben(tmp_path, monkeypatch, capsys):
    ziel = tmp_path / "abschluss.md"

    def kaputt(*a, **k):
        raise PermissionError("schreibgeschuetzt")

    monkeypatch.setattr(abschluss, "fragen", kaputt)
    code = abschluss.verb(PLAN, ziel=str(ziel))

    assert code == 1
    assert "schreibgeschuetzt" in capsys.readouterr().err
