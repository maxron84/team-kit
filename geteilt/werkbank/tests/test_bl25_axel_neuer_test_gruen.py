"""Abnahme K29, Stufe 8 (Lücke aus K28): War Franks Test ohne Änderung grün (gruen), schreibt Axel einen neuen
Abnahmetest auch ohne Franks Versuche; er muss nur ohne Fix rot sein. Ohne gruen und ohne Versuche bleibt es bei kein
neuer Test. Testschreiber als Attrappe, echte pytest-Läufe unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
GRUEN = "from rechner import add\n\n\ndef test_add():\n    assert add(0, 0) == 0\n"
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
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH, QUELLE: ALTER_TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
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
    def schreiben(url, modell, anfrage, aufgabe=None, wurzel=None, neu=(), gegenleser=None, pruefen=None):
        fehler = pruefen(test)
        return {"text": None if fehler else test, "fehler": fehler, "versuche": 1, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)


def _akte():
    return axel.lies_akte("### Ursache\nTest tests/test_hm7_add.py: prüft nichts.\n"
                          "### Warum Franks Versuche scheiterten\nDer Test war ohne Änderung grün.\n"
                          "### Fix-Plan\n1. y\n")


def test_neuer_abnahmetest_ohne_versuche(projekt, monkeypatch):
    _schreiber(monkeypatch, ROT)
    sitzung = _Sitzung()
    ziel, text, zeile = axel.neuer_test(projekt, "http://x", sitzung, frank.fund(BUCH, "HM-7"),
                                        bauauftrag.lies(projekt, PLAN, 1), _akte(), ALTER_TEST, [], gruen=True)
    assert (ziel, text) == (ZIEL, ROT)
    assert zeile == "tests/test_hm7_add.py: rot ohne Fix, Franks Test war ohne Änderung grün"
    assert len(sitzung.geladen) == 1


def test_ohne_gruen_und_ohne_versuche_kein_neuer_test(projekt, monkeypatch):
    _schreiber(monkeypatch, ROT)
    erg = axel.neuer_test(projekt, "http://x", _Sitzung(), frank.fund(BUCH, "HM-7"),
                          bauauftrag.lies(projekt, PLAN, 1), _akte(), ALTER_TEST, [])
    assert erg == (None, None, "kein neuer Test: die Ursache liegt nicht im Test, oder Franks Versuche fehlen")
