"""Abnahme K24, Stufe 9 (BL-25): Endet Frank lokal bei einem Fund mit Exit 6, geht der Fund an Axel, nach einem
Fix-Plan an den Menschen; Franks Meldung steht unter <Notizordner>/axel/, der Status in einem eigenen Commit. Mit
Fix-Plan baut Frank mit der Akte unter lesen; andere Ausgänge wie bisher. Testschreiber und bau sind Attrappen."""
import subprocess

import pytest

import abnahmetest
import bau
import bauauftrag
import bausteine
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n"
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Frank übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
LOG = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n"
GUT = RECHNER.replace("a - b", "a + b")
PLAN = "plans/frank/hm-7.md"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo, monkeypatch):
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "plans/beutebuch.md": BUCH,
                         "CHANGELOG.md": LOG}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")

    def schreibe(wurzel, plan, stufe, **_):
        quelle = bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        (wurzel / quelle).parent.mkdir(parents=True, exist_ok=True)
        (wurzel / quelle).write_text(ROT, encoding="utf-8", newline="\n")
        return {"code": 0, "geschrieben": [quelle], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    return git_repo


def _bau(neu, code=0):
    """Attrappe für bau.baue_stufe: schreibt src/rechner.py, legt die Abnahme an und committet wie bau."""
    def baue(plan, stufe, trocken=False, wurzel=None, entfernt=False):
        if code != 0:
            return code
        auftrag = bauauftrag.lies(wurzel, plan, stufe)
        (wurzel / "src/rechner.py").write_text(neu, encoding="utf-8", newline="\n")
        a = auftrag.abnahme[0]
        (wurzel / a.ziel).write_bytes((wurzel / a.quelle).read_bytes())
        bausteine.committe(wurzel, ["src/rechner.py", a.ziel], bau._nachricht(auftrag, 0.0, [], ["lokal/m"]))
        return 0
    return baue


def _status(repo):
    text = (repo / "plans/beutebuch.md").read_text(encoding="utf-8")
    return text.split("### HM-7 ")[1].split("- **Status**: ")[1].split("\n")[0]


def _fix_plan(projekt):
    """Was Axel ablegt (Stufe 14), hier von Hand: Status Fix-Plan liegt vor, Akte, Franks Plan neu."""
    frank._status(projekt, "HM-7", frank.FIX_PLAN)
    (projekt / "plans/ermittlungsakten").mkdir(parents=True, exist_ok=True)
    (projekt / "plans/ermittlungsakten/AX-1.md").write_text("# AX-1 — add (Bezug: HM-7)\n", encoding="utf-8",
                                                           newline="\n")
    f = frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")
    (projekt / PLAN).write_text(frank.plan_text(f, *frank.pruefe(f, projekt)), encoding="utf-8", newline="\n")
    _git(projekt, "add", "-A")
    _git(projekt, "commit", "-q", "-m", "akte")


def test_exit_6_geht_an_axel(projekt, monkeypatch, tmp_path):
    monkeypatch.setattr(bau, "baue_stufe", _bau("", code=6))
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 6 and "nicht behoben (bau Exit 6)" in meldung and "HM-7: Status an Axel übergeben" in meldung
    assert _status(projekt) == "an Axel übergeben"
    assert _git(projekt, "log", "-1", "--format=%s").strip() == "docs(beute): HM-7 an Axel übergeben (Frank lokal Exit 6)"
    notiz = (tmp_path / "protokoll-notizen" / "axel" / "hm-7.md").read_text(encoding="utf-8")
    assert notiz.startswith("# Frank lokal: HM-7, Exit 6\n\n") and "nicht behoben (bau Exit 6)" in notiz
    assert bausteine.unsauber(projekt) == []
    assert (projekt / "CHANGELOG.md").read_text(encoding="utf-8") == LOG


def test_nach_fix_plan_an_den_menschen(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau("", code=6))
    assert frank.behebe(projekt, "HM-7")[0] == 6
    _fix_plan(projekt)
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 6 and "HM-7: Status an Mensch eskaliert" in meldung
    assert _status(projekt) == "an Mensch eskaliert"
    assert _git(projekt, "log", "-1", "--format=%s").strip() == (
        "docs(beute): HM-7 an Mensch eskaliert (Frank lokal Exit 6)")


def test_fix_plan_baut_mit_der_akte(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau("", code=6))
    frank.behebe(projekt, "HM-7")
    _fix_plan(projekt)
    gesehen = []

    def baue(plan, stufe, trocken=False, wurzel=None, entfernt=False):
        gesehen.append(bauauftrag.lies(wurzel, plan, stufe).lesen)
        return _bau(GUT)(plan, stufe, trocken, wurzel, entfernt)
    monkeypatch.setattr(bau, "baue_stufe", baue)
    code, meldung = frank.behebe(projekt, "HM-7")
    assert code == 0 and "HM-7 erledigt" in meldung
    assert gesehen == [["plans/ermittlungsakten/AX-1.md"]]
    assert _status(projekt).startswith("erledigt (Frank-Fix, ")


def test_andere_ausgaenge_wie_bisher(projekt, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", lambda *a, **k: 4)
    code, _ = frank.behebe(projekt, "HM-7")
    assert code == 4 and _status(projekt) == "an Frank übergeben"
