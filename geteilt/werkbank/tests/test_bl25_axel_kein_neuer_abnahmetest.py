"""Abnahme K30, Stufe 7 (Lücke aus K29): Nennt die Akte einen Abnahmetest einer Kaskade als Ursache, schreibt Axel
keinen neuen Test, gleich ob Bestandstest oder Abnahmetest aus Franks Plan; der Testschreiber wird nie gefragt.
Unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ALTER_TEST = "def test_add():\n    assert True\n"
BESTAND = "from rechner import add\n\n\ndef test_add_alt():\n    assert add(0, 0) == 0\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
VORLAGE = "plans/team-kaskade-7-rechner/stufe-2/tests/test_alt.py"


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH, "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py": ALTER_TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], []), "tests/test_alt.py": BESTAND,
                         VORLAGE: BESTAND}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


class _Sitzung:
    def modell(self, name):
        return 0.0


def _akte(test):
    return axel.lies_akte(f"### Ursache\nTest {test}: widerspricht der Erwartung.\n"
                          "### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
                          "### Fix-Plan\n1. y\n")


def _neuer_test(projekt, monkeypatch, test):
    gefragt = []

    def schreiben(*a, **k):
        gefragt.append(a)
        return {"text": None, "fehler": ["gefragt"], "versuche": 1, "prompt_token": 1, "ausgabe_token": 1,
                "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    erg = axel.neuer_test(projekt, "http://x", _Sitzung(), frank.fund(BUCH, "HM-7"),
                          bauauftrag.lies(projekt, PLAN, 1), _akte(test), ALTER_TEST, [], gruen=True)
    return erg, gefragt


def test_bestandstest_einer_kaskade(projekt, monkeypatch):
    erg, gefragt = _neuer_test(projekt, monkeypatch, "tests/test_alt.py")
    assert erg == (None, None, f"kein neuer Test: tests/test_alt.py ist ein Abnahmetest einer Kaskade ({VORLAGE}); "
                               "den ändert nur der Architekt")
    assert gefragt == []


def test_abnahmetest_aus_franks_plan_einer_kaskade(projekt, monkeypatch):
    vorlage = "plans/team-kaskade-8-x/stufe-1/tests/test_hm7_add.py"
    (projekt / vorlage).parent.mkdir(parents=True)
    (projekt / vorlage).write_text(ALTER_TEST, encoding="utf-8")
    erg, gefragt = _neuer_test(projekt, monkeypatch, "tests/test_hm7_add.py")
    assert erg[:2] == (None, None) and f"({vorlage})" in erg[2]
    assert gefragt == []
