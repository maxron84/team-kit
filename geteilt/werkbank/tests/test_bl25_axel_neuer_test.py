"""Abnahme K24, Stufe 13 (BL-25): Nennt die Akte einen Test als Ursache, schreibt Franks Testschreiber ihn neu: den
Abnahmetest mit TESTSCHREIBER, einen Bestandstest mit BESTANDSTEST, beide mit Akte und altem Test im Auftrag und der
Prüfung aus pruefer. Ohne Test als Ursache oder ohne Versuche kein neuer Test. Testschreiber als Attrappe, echte
pytest-Läufe unter tmp_path."""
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
ALTER_TEST = "def test_add():\n    assert False\n"
FALSCH = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a * b\n>>>>>>> REPLACE"
RICHTIG = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`; `tests/test_alt.py` bleibt grün.\n"
        "- **Erwartung**: 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "tests/test_alt.py": ALT,
                         "plans/beutebuch.md": BUCH, QUELLE: ALTER_TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], ["tests/test_alt.py"])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


class _Sitzung:
    def __init__(self):
        self.geladen = []

    def modell(self, name):
        self.geladen.append(name)
        return 0.0


def _schreiber(monkeypatch, test):
    gesehen = {}

    def schreiben(url, modell, anfrage, aufgabe=None, wurzel=None, neu=(), gegenleser=None, pruefen=None):
        gesehen.update(anfrage=anfrage, aufgabe=aufgabe, gegenleser=gegenleser)
        fehler = pruefen(test)
        return {"text": None if fehler else test, "fehler": fehler, "versuche": 1, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    return gesehen


def _akte(ursache):
    return axel.lies_akte(f"### Ursache\n{ursache}\n### Warum Franks Versuche scheiterten\nx\n### Fix-Plan\n1. y\n")


def _lauf(projekt, akte, liste):
    auftrag = bauauftrag.lies(projekt, PLAN, 1)
    sitzung = _Sitzung()
    erg = axel.neuer_test(projekt, "http://x", sitzung, frank.fund(BUCH, "HM-7"), auftrag, akte, ALTER_TEST, liste)
    return erg, sitzung


def test_neuer_abnahmetest(projekt, monkeypatch):
    gesehen = _schreiber(monkeypatch, ROT)
    (ziel, text, zeile), sitzung = _lauf(projekt, _akte("Test tests/test_hm7_add.py: verlangt False."),
                                         [(1, RICHTIG, "")])
    assert (ziel, text) == ("tests/test_hm7_add.py", ROT)
    assert zeile == "tests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1"
    anfrage = gesehen["anfrage"]
    assert anfrage.startswith(frank.TESTSCHREIBER)
    assert "=== AKTE ===\nUrsache: Test (tests/test_hm7_add.py). verlangt False.\n\nFix-Plan:\n1. y\n\n" in anfrage
    assert "=== ALTER TEST ===\n```python\n" + ALTER_TEST + "```\n" in anfrage
    assert anfrage.endswith("=== TESTDATEI ===\ntests/test_hm7_add.py\n")
    assert gesehen["aufgabe"] == bauauftrag.lies(projekt, PLAN, 1).aufgabe and gesehen["gegenleser"] == frank.GEGENLESER
    assert len(sitzung.geladen) == 1


def test_neuer_bestandstest(projekt, monkeypatch):
    neu = ALT.replace("    assert add(2, 3) == -1\n", "    assert add(2, 3) in (-1, 5)\n")
    gesehen = _schreiber(monkeypatch, neu)
    (ziel, text, zeile), _ = _lauf(projekt, _akte("Test tests/test_alt.py: test_falsch verlangt -1."),
                                   [(1, RICHTIG, "")])
    assert (ziel, text) == ("tests/test_alt.py", neu)
    assert zeile == "tests/test_alt.py: grün ohne Fix, grün mit Franks Versuch 1"
    assert gesehen["anfrage"].startswith(axel.BESTANDSTEST) and gesehen["aufgabe"] is None
    assert "=== ALTER TEST ===\n```python\n" + ALT + "```\n" in gesehen["anfrage"]
    assert (projekt / "tests/test_alt.py").read_text(encoding="utf-8") == ALT


def test_kein_gruener_versuch_kein_test(projekt, monkeypatch):
    _schreiber(monkeypatch, ROT)
    (ziel, text, zeile), _ = _lauf(projekt, _akte("Test tests/test_hm7_add.py: verlangt False."), [(1, FALSCH, "")])
    assert (ziel, text) == (None, None) and zeile.startswith("kein neuer Test: ")


@pytest.mark.parametrize("ursache, liste", [("Code: der Fix fehlt.", [(1, RICHTIG, "")]),
                                            ("Fund: Absicht.", [(1, RICHTIG, "")]),
                                            ("Test tests/test_hm7_add.py: x.", []),
                                            ("Test tests/test_gibtsnicht.py: x.", [(1, RICHTIG, "")])])
def test_ohne_test_als_ursache_oder_ohne_versuche(projekt, monkeypatch, ursache, liste):
    gesehen = _schreiber(monkeypatch, ROT)
    (ziel, text, zeile), sitzung = _lauf(projekt, _akte(ursache), liste)
    assert (ziel, text) == (None, None) and zeile.startswith("kein neuer Test")
    assert gesehen == {} and sitzung.geladen == []
