"""Abnahme K32, Stufe 3: Nennt die Akte einen Test als Ursache und gibt es keinen neuen Test, setzt ablegen an Mensch
eskaliert und schreibt Franks Plan nicht neu, auch bei einem Test, der kein Abnahmetest einer Kaskade ist; mit neuem
Test bleibt es bei Fix-Plan liegt vor, bei Ursache Code ebenso. Unter tmp_path."""
import subprocess

import pytest

import axel
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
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
                         "tests/test_frei.py": "def test_f():\n    assert True\n", "plans/beutebuch.md": BUCH,
                         QUELLE: "def test_add():\n    assert False\n",
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _fund(projekt):
    return frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")


def _akte(ursache):
    return axel.lies_akte(f"### Ursache\n{ursache}\n### Warum Franks Versuche scheiterten\nx\n### Fix-Plan\n1. y\n")


def test_ohne_neuen_test_an_den_menschen(projekt):
    vorher = (projekt / PLAN).read_text(encoding="utf-8")
    nr, status = axel.ablegen(projekt, _fund(projekt), _akte("Test tests/test_frei.py: prüft das Falsche."),
                              "bericht.md", "kein neuer Test: x")
    assert (nr, status) == ("AX-1", "an Mensch eskaliert")
    assert _fund(projekt)["status"] == "an Mensch eskaliert"
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {AKTE, "plans/beutebuch.md"}
    assert (projekt / PLAN).read_text(encoding="utf-8") == vorher
    assert _git(projekt, "log", "-1", "--format=%s").strip() == (
        "docs(akte): AX-1 zu HM-7 — Ursache Test, an Mensch eskaliert")


def test_mit_neuem_test_bleibt_der_fix_plan(projekt):
    rot = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
    _, status = axel.ablegen(projekt, _fund(projekt), _akte("Test tests/test_hm7_add.py: verlangt False."),
                             "bericht.md", "tests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1",
                             QUELLE, rot)
    assert status == "Fix-Plan liegt vor" and _fund(projekt)["status"] == "Fix-Plan liegt vor"
    assert (projekt / QUELLE).read_text(encoding="utf-8") == rot


def test_ursache_code_bleibt_beim_fix_plan(projekt):
    _, status = axel.ablegen(projekt, _fund(projekt), _akte("Code: add zieht ab."), "bericht.md", "kein neuer Test: x")
    assert status == "Fix-Plan liegt vor"
