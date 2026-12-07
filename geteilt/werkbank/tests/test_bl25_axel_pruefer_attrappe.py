"""Abnahme K30, Stufe 13 (Lücke aus K29, Entscheid des Owners Nr. 4): Axels pruefer zählt einen Abnahmetest nicht, der die
Funktion aus dem Fund durch eine Attrappe ersetzt: der Grund ohne Lauf; ein Bestandstest bleibt davon frei, und
neuer_test gibt den Block des Funds mit. Testschreiber als Attrappe, unter tmp_path."""
import subprocess

import pytest

import abnahmetest
import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
ATTRAPPE = ("import rechner\n\n\ndef test_add(monkeypatch):\n"
            "    monkeypatch.setattr(rechner, 'add', lambda a, b: 0)\n    assert rechner.add(2, 3) == 5\n")
ALTER_TEST = "def test_add():\n    assert True\n"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Erwartung**: 5.\n- **Ort des Fixes**: `src/rechner.py` (`add`)\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
ZIEL = "tests/test_hm7_add.py"


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": "def add(a, b):\n    return a - b\n",
                         "plans/beutebuch.md": BUCH, "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py": ALTER_TEST,
                         PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8", newline="\n")
    subprocess.run(["git", "-C", str(git_repo), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(git_repo), "commit", "-q", "-m", "projekt"], check=True, capture_output=True)
    return git_repo


class _Sitzung:
    def modell(self, name):
        return 0.0


def test_pruefer_zaehlt_keine_attrappe_aus_dem_fund(projekt):
    block = frank.fund(BUCH, "HM-7")["block"]
    pruefen, _ = axel.pruefer(projekt, ZIEL, None, [], ["src/rechner.py"], [], gruen=True, block=block)
    assert pruefen(ATTRAPPE) == [f"{frank.ATTRAPPE}: rechner.add"]
    assert not (projekt / ZIEL).exists()


def test_neuer_test_gibt_den_block_mit(projekt, monkeypatch):
    gesehen = []

    def schreiben(url, modell, anfrage, aufgabe=None, wurzel=None, neu=(), gegenleser=None, pruefen=None):
        gesehen.append(pruefen(ATTRAPPE))
        return {"text": None, "fehler": ["kein Test"], "versuche": 1, "prompt_token": 1, "ausgabe_token": 1,
                "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    akte = axel.lies_akte(f"### Ursache\nTest {ZIEL}: prüft nichts.\n### Warum Franks Versuche scheiterten\n"
                          "Der Test war ohne Änderung grün.\n### Fix-Plan\n1. y\n")
    erg = axel.neuer_test(projekt, "http://x", _Sitzung(), frank.fund(BUCH, "HM-7"),
                          bauauftrag.lies(projekt, PLAN, 1), akte, ALTER_TEST, [], gruen=True)
    assert erg[:2] == (None, None)
    eine = [f"{frank.ATTRAPPE}: rechner.add"]
    assert gesehen == [eine] * axel.TEST_RUNDEN  # ohne Test fragt Axel jede Runde (K32)
