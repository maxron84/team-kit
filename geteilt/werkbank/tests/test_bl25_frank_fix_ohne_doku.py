"""Abnahme K30, Stufe 5 (Lücke aus K29): Steht Franks Fix schon, aber ohne Doku, fährt der nächste Lauf erst die
volle Suite: grün wie bisher Dreisatz und erledigt; rot nimmt sie den Fix zurück (Exit 6), wenn er oben liegt, sonst
Exit 3, und nichts ändert sich. Testschreiber und bau als Attrappen, unter tmp_path."""
import pytest

import bau
import bausteine
import frank
from test_bl25_frank_behebe import GUT, LOG, PLAN, RECHNER, _bau, _git, _status, projekt  # noqa: F401

AUFTRAG = "docs(frank): HM-7 Auftrag und Reproducer-Test für Frank lokal"


@pytest.fixture
def fix_ohne_doku(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau("", code=6))
    assert frank._behebe(projekt, "HM-7")[0] == 6
    assert _bau(GUT)(PLAN, 1, wurzel=projekt) == 0
    return projekt


def _suite(code, aufrufe):
    def suite(wurzel):
        aufrufe.append(wurzel)
        return code, "suite-ausgabe", 0.0
    return suite


def test_gruene_suite_dann_erledigt(fix_ohne_doku, monkeypatch):
    aufrufe = []
    monkeypatch.setattr(bausteine, "smoke_test", _suite(0, aufrufe))
    code, meldung = frank._behebe(fix_ohne_doku, "HM-7")
    assert code == 0 and "HM-7 erledigt" in meldung
    assert len(aufrufe) == 1
    assert _status(fix_ohne_doku, "HM-7").startswith("erledigt (Frank-Fix, ")


def test_rote_suite_nimmt_den_fix_zurueck(fix_ohne_doku, monkeypatch):
    monkeypatch.setattr(bausteine, "smoke_test", _suite(1, []))
    code, meldung = frank._behebe(fix_ohne_doku, "HM-7")
    assert code == 6 and "Fix zurückgenommen" in meldung
    assert _git(fix_ohne_doku, "log", "-1", "--format=%s").strip() == AUFTRAG
    assert (fix_ohne_doku / "src/rechner.py").read_text(encoding="utf-8") == RECHNER
    assert _status(fix_ohne_doku, "HM-7") == "an Frank übergeben"
    assert (fix_ohne_doku / "CHANGELOG.md").read_text(encoding="utf-8") == LOG


def test_rote_suite_mit_spaeterem_commit_aendert_nichts(fix_ohne_doku, monkeypatch):
    (fix_ohne_doku / "notiz.md").write_text("später\n", encoding="utf-8")
    _git(fix_ohne_doku, "add", "notiz.md")
    _git(fix_ohne_doku, "commit", "-q", "-m", "docs: später")
    vorher = _git(fix_ohne_doku, "rev-parse", "HEAD")
    monkeypatch.setattr(bausteine, "smoke_test", _suite(1, []))
    code, meldung = frank._behebe(fix_ohne_doku, "HM-7")
    assert code == 3 and "nicht oben" in meldung
    assert _git(fix_ohne_doku, "rev-parse", "HEAD") == vorher
    assert _status(fix_ohne_doku, "HM-7") == "an Frank übergeben"
