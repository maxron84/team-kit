"""Abnahme K29, Stufe 6 (Lücke aus K28): Bei Ursache Doppel setzt ablegen den Status überholt (Doppel von HM-<n>,
AX-<n>), schreibt Franks Plan nicht neu und nennt den anderen Fund in der Akte; Frank nimmt den Fund nicht mehr.
Unter tmp_path."""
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
DOPPEL = ("### Ursache\nDoppel HM-4: Der Fix zu HM-4 hält die Erwartung schon.\n"
          "### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
          "### Fix-Plan\n1. Nichts zu ändern.\n")


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a + b\n",
                         "plans/beutebuch.md": BUCH, QUELLE: "def test_add():\n    assert True\n",
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt")
    return git_repo


def _buch(repo):
    return (repo / "plans/beutebuch.md").read_text(encoding="utf-8")


def test_doppel_wird_ueberholt(projekt):
    vorher = (projekt / PLAN).read_text(encoding="utf-8")
    f = frank.fund(_buch(projekt), "HM-7")
    nr, status = axel.ablegen(projekt, f, axel.lies_akte(DOPPEL), "ohne Bericht", "kein neuer Test: x")
    assert (nr, status) == ("AX-1", "überholt (Doppel von HM-4, AX-1)")
    assert frank.fund(_buch(projekt), "HM-7")["status"] == status
    assert set(_git(projekt, "show", "--name-only", "--format=", "HEAD").split()) == {AKTE, "plans/beutebuch.md"}
    assert (projekt / PLAN).read_text(encoding="utf-8") == vorher
    assert frank.offene(_buch(projekt)) == []


def test_die_akte_nennt_den_anderen_fund(projekt):
    f = frank.fund(_buch(projekt), "HM-7")
    axel.ablegen(projekt, f, axel.lies_akte(DOPPEL), "ohne Bericht", "kein neuer Test: x")
    text = (projekt / AKTE).read_text(encoding="utf-8")
    assert "Ursache: Doppel (HM-4). Der Fix zu HM-4 hält die Erwartung schon." in text
