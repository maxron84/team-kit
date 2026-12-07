"""Abnahme K24, Stufe 14 (BL-25): ablegen legt Akte, neuen Test, Status und Franks neuen Plan in einen Commit: Status
Fix-Plan liegt vor, bei Ursache Fund an Mensch eskaliert; der Plan nennt die Akte unter lesen. Scheitert etwas, bleibt
der Baum, wie er war. Unter tmp_path."""
import subprocess

import pytest

import axel
import bauauftrag
import bausteine
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
ALTER_TEST = "def test_add():\n    assert False\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`; `tests/test_alt.py` bleibt grün.\n"
        "- **Erwartung**: 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
AKTE = "plans/ermittlungsakten/AX-1.md"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "tests/test_alt.py": "def test_a():\n    assert True\n", "plans/beutebuch.md": BUCH,
                         QUELLE: ALTER_TEST, PLAN: frank.plan_text(f, ["src/rechner.py"], ["tests/test_alt.py"])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _fund(projekt):
    return frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")


def _akte(ursache):
    return axel.lies_akte(f"### Ursache\n{ursache}\n### Warum Franks Versuche scheiterten\nx\n### Fix-Plan\n1. y\n")


def _status(repo):
    return frank.fund((repo / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")["status"]


def test_fix_plan_mit_neuem_abnahmetest(projekt):
    nr, status = axel.ablegen(projekt, _fund(projekt), _akte("Test tests/test_hm7_add.py: verlangt False."),
                              "bericht.md", "tests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1", QUELLE, ROT)
    assert (nr, status) == ("AX-1", "Fix-Plan liegt vor") and _status(projekt) == "Fix-Plan liegt vor"
    assert _git(projekt, "log", "-1", "--format=%s").strip() == "docs(akte): AX-1 zu HM-7 — Ursache Test, Fix-Plan liegt vor"
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {AKTE, "plans/beutebuch.md",
                                                                                     QUELLE, PLAN}
    assert (projekt / QUELLE).read_text(encoding="utf-8") == ROT
    assert (projekt / AKTE).read_text(encoding="utf-8").startswith("# AX-1 — `rechner`: add zieht ab (Bezug: HM-7)\n")
    auftrag = bauauftrag.lies(projekt, PLAN, 1)
    assert auftrag.lesen == ["tests/test_alt.py", AKTE]
    assert "- **Status**: Fix-Plan liegt vor" in auftrag.aufgabe
    assert bausteine.unsauber(projekt) == []


def test_fund_an_den_menschen_ohne_neuen_plan(projekt):
    vorher = (projekt / PLAN).read_text(encoding="utf-8")
    nr, status = axel.ablegen(projekt, _fund(projekt), _akte("Fund: Absicht."), "bericht.md", "kein neuer Test: x")
    assert status == "an Mensch eskaliert" and _status(projekt) == "an Mensch eskaliert"
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {AKTE, "plans/beutebuch.md"}
    assert (projekt / PLAN).read_text(encoding="utf-8") == vorher


def test_naechste_nummer(projekt):
    (projekt / "plans/ermittlungsakten").mkdir(parents=True)
    (projekt / "plans/ermittlungsakten/AX-4.md").write_text("# AX-4 — alt (Bezug: HM-1)\n", encoding="utf-8")
    _git(projekt, "add", "-A")
    _git(projekt, "commit", "-q", "-m", "alte akte")
    nr, _ = axel.ablegen(projekt, _fund(projekt), _akte("Code: x."), "bericht.md", "kein neuer Test: x")
    assert nr == "AX-5"
    assert bauauftrag.lies(projekt, PLAN, 1).lesen == ["tests/test_alt.py", "plans/ermittlungsakten/AX-5.md"]


def test_scheitert_etwas_bleibt_der_baum(projekt, monkeypatch):
    vorher = _git(projekt, "rev-parse", "HEAD")

    def kaputt(*a, **k):
        raise frank.FrankFalsch("Werkzeug kaputt")
    monkeypatch.setattr(frank, "_status", kaputt)
    with pytest.raises(frank.FrankFalsch):
        axel.ablegen(projekt, _fund(projekt), _akte("Test tests/test_hm7_add.py: x."), "bericht.md", "z", QUELLE, ROT)
    assert _git(projekt, "rev-parse", "HEAD") == vorher and bausteine.unsauber(projekt) == []
    assert not (projekt / AKTE).exists() and (projekt / QUELLE).read_text(encoding="utf-8") == ALTER_TEST
