"""Abnahme K33, Stufe 2 (Entscheid des Owners): Nennt die Akte als Ursache den Reproducer eines erledigten oder überholten
Funds, schreibt Axel keinen neuen Test und fragt den Testschreiber nicht; der Fund geht dann über ablegen an den
Menschen. Der eigene Test des Funds und ein Test ohne abgeschlossenen Fund gehen weiter an den Testschreiber. Unter
tmp_path."""
import subprocess

import pytest

import abnahmetest
import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ALTER_TEST = "def test_add():\n    assert True\n"
BESTAND = "from rechner import add\n\n\ndef test_add_alt():\n    assert add(0, 0) == 0\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n"
        "### HM-3 — `rechner`: add\n- **Status**: erledigt (Frank-Fix, abc1234)\n"
        "- **Reproducer-Test**: `tests/test_hm3_add.py`\n\n"
        "### HM-4 — `rechner`: add, Fehlalarm\n- **Status**: überholt (Fehlalarm, Closeout K32)\n"
        "- **Reproducer-Test**: `tests/test_hm4_add.py`\n\n"
        "### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    dateien = {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
               "plans/beutebuch.md": BUCH, "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py": ALTER_TEST,
               PLAN: frank.plan_text(f, ["src/rechner.py"], []), "tests/test_hm3_add.py": BESTAND,
               "tests/test_hm4_add.py": BESTAND, "tests/test_frei.py": BESTAND}
    for name, inhalt in dateien.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


class _Sitzung:
    def modell(self, name):
        return 0.0


class _Gefragt(Exception):
    """Der Testschreiber wäre gefragt worden."""


def _neuer_test(projekt, monkeypatch, test):
    def anfrage(*a, **k):
        raise _Gefragt

    monkeypatch.setattr(abnahmetest, "anfrage_test", anfrage)
    akte = axel.lies_akte(f"### Ursache\nTest {test}: widerspricht der Erwartung.\n"
                          "### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
                          "### Fix-Plan\n1. y\n")
    return axel.neuer_test(projekt, "http://x", _Sitzung(), frank.fund(BUCH, "HM-7"),
                           bauauftrag.lies(projekt, PLAN, 1), akte, ALTER_TEST, [], gruen=True)


@pytest.mark.parametrize("test, hm", [("tests/test_hm3_add.py", "HM-3"), ("tests/test_hm4_add.py", "HM-4")])
def test_reproducer_eines_abgeschlossenen_funds(projekt, monkeypatch, test, hm):
    assert _neuer_test(projekt, monkeypatch, test) == (
        None, None, f"kein neuer Test: {test} ist der Reproducer eines abgeschlossenen Funds ({hm}); "
                    "den ändert nur der Architekt")


@pytest.mark.parametrize("test", ["tests/test_frei.py", "tests/test_hm7_add.py"])
def test_freier_und_eigener_test_gehen_an_den_testschreiber(projekt, monkeypatch, test):
    with pytest.raises(_Gefragt):
        _neuer_test(projekt, monkeypatch, test)
