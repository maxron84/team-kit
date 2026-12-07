"""Reproducer für HM-180 (Rest von HM-174, Closeout K29): Mit gruen muss ein neuer Abnahmetest ohne Fix rot sein; die
Zeile der Akte nennt ihn deshalb rot ohne Fix. Ein neuer Bestandstest bleibt grün ohne Fix. Testschreiber als
Attrappe, echte pytest-Läufe unter tmp_path, wie in tests/test_bl25_axel_neuer_test_gruen.py."""
import subprocess

import pytest

import abnahmetest
import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n"
ALT = ("from rechner import add\n\n\ndef test_null():\n    assert add(0, 0) == 0\n\n\n"
       "def test_falsch():\n    assert add(2, 3) == -1\n")
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
ALTER_TEST = "def test_add():\n    assert True\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n- **Erwartung**: 5.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"
ZIEL = "tests/test_hm7_add.py"


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "tests/test_alt.py": ALT,
                         "plans/beutebuch.md": BUCH, QUELLE: ALTER_TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


class _Sitzung:
    def modell(self, name):
        return 0.0


def _schreiber(monkeypatch, test):
    def schreiben(url, modell, anfrage, aufgabe=None, wurzel=None, neu=(), gegenleser=None, pruefen=None):
        fehler = pruefen(test)
        return {"text": None if fehler else test, "fehler": fehler, "versuche": 1, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)


def _akte(ursache):
    return axel.lies_akte(f"### Ursache\n{ursache}\n### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung "
                          "grün.\n### Fix-Plan\n1. y\n")


def test_neuer_abnahmetest_mit_gruen_heisst_rot_ohne_fix(projekt, monkeypatch):
    _schreiber(monkeypatch, ROT)
    ziel, text, zeile = axel.neuer_test(projekt, "http://x", _Sitzung(), frank.fund(BUCH, "HM-7"),
                                        bauauftrag.lies(projekt, PLAN, 1),
                                        _akte("Test tests/test_hm7_add.py: prüft nichts."), ALTER_TEST, [],
                                        gruen=True)
    assert (ziel, text) == (ZIEL, ROT)
    assert zeile == "tests/test_hm7_add.py: rot ohne Fix, Franks Test war ohne Änderung grün"


def test_neuer_bestandstest_mit_gruen_heisst_gruen_ohne_fix(projekt, monkeypatch):
    neu = ALT.replace("    assert add(2, 3) == -1\n", "    assert add(2, 3) in (-1, 5)\n")
    _schreiber(monkeypatch, neu)
    ziel, text, zeile = axel.neuer_test(projekt, "http://x", _Sitzung(), frank.fund(BUCH, "HM-7"),
                                        bauauftrag.lies(projekt, PLAN, 1),
                                        _akte("Test tests/test_alt.py: test_falsch verlangt -1."), ALTER_TEST, [],
                                        gruen=True)
    assert (ziel, text) == ("tests/test_alt.py", neu)
    assert zeile == "tests/test_alt.py: grün ohne Fix, Franks Test war ohne Änderung grün"
    assert (projekt / "tests/test_alt.py").read_text(encoding="utf-8") == ALT
