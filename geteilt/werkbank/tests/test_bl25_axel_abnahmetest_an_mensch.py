"""Abnahme K30, Stufe 8 (Lücke aus K29): Ist die Ursache ein Abnahmetest einer Kaskade und gibt es keinen neuen
Test, setzt ablegen an Mensch eskaliert und schreibt Franks Plan nicht neu; ein anderer Test als Ursache ohne neuen
Test geht seit K32 ebenfalls an den Menschen. Unter tmp_path."""
import subprocess

import pytest

import axel
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
VORLAGE = "plans/team-kaskade-7-rechner/stufe-2/tests/test_alt.py"
AKTE = "plans/ermittlungsakten/AX-1.md"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "tests/test_alt.py": "def test_a():\n    assert True\n", VORLAGE: "def test_a():\n    pass\n",
                         "tests/test_frei.py": "def test_f():\n    assert True\n", "plans/beutebuch.md": BUCH,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _fund(projekt):
    return frank.fund((projekt / "plans/beutebuch.md").read_text(encoding="utf-8"), "HM-7")


def _akte(test):
    return axel.lies_akte(f"### Ursache\nTest {test}: widerspricht.\n### Warum Franks Versuche scheiterten\nx\n"
                          "### Fix-Plan\n1. y\n")


def test_abnahmetest_einer_kaskade_geht_an_den_menschen(projekt):
    vorher = (projekt / PLAN).read_text(encoding="utf-8")
    zeile = f"kein neuer Test: tests/test_alt.py ist ein Abnahmetest einer Kaskade ({VORLAGE})"
    nr, status = axel.ablegen(projekt, _fund(projekt), _akte("tests/test_alt.py"), "bericht.md", zeile)
    assert (nr, status) == ("AX-1", "an Mensch eskaliert")
    assert _fund(projekt)["status"] == "an Mensch eskaliert"
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {AKTE, "plans/beutebuch.md"}
    assert (projekt / PLAN).read_text(encoding="utf-8") == vorher


def test_anderer_test_ohne_neuen_test_geht_an_den_menschen(projekt):
    nr, status = axel.ablegen(projekt, _fund(projekt), _akte("tests/test_frei.py"), "bericht.md", "kein neuer Test: x")
    assert status == "an Mensch eskaliert"
