"""Abnahme K26, Stufe 2: Schreibt Axel eine Akte mit Fix-Plan, steht in Franks neuem Plan je Funktion aus dem Fix-Plan
eine Zeile funktion (ablegen gibt plan_text die Wurzel); auftrag_anlegen gibt plan_text ebenso die Wurzel. Unter
tmp_path."""
import subprocess

import pytest

import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
CODE = "def add(a, b):\n    return a - b\n\n\ndef sub(a, b):\n    return a - b\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": CODE, "plans/beutebuch.md": BUCH,
                         QUELLE: "def test_add():\n    assert False\n",
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def test_ablegen_schreibt_funktion_aus_dem_fix_plan(projekt):
    f = frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")
    akte = axel.lies_akte("### Ursache\nCode: add zieht ab.\n### Warum Franks Versuche scheiterten\nx\n"
                          "### Fix-Plan\n1. In `add` plus statt minus; `sub` bleibt.\n")
    nr, status = axel.ablegen(projekt, f, akte, "bericht.md", "kein neuer Test: x")
    assert status == "Fix-Plan liegt vor"
    auftrag = bauauftrag.lies(projekt, PLAN, 1)
    assert auftrag.funktionen == ["add", "sub"]
    assert auftrag.lesen == [f"plans/ermittlungsakten/{nr}.md"]


def test_auftrag_anlegen_gibt_plan_text_die_wurzel(tmp_path, monkeypatch):
    gerufen = []

    class Halt(Exception):
        pass

    def spion(*a, **k):
        gerufen.append((a, k))
        raise Halt

    monkeypatch.setattr(frank, "plan_text", spion)
    with pytest.raises(Halt):
        frank.auftrag_anlegen(tmp_path, frank.fund(BUCH, "HM-7"), ["src/rechner.py"], [])
    a, k = gerufen[0]
    assert (a[3] if len(a) > 3 else k.get("wurzel")) == tmp_path
