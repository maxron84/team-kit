"""Abnahme K32, Stufe 2: Gelingt Axel in einer Runde kein neuer Test, fragt die nächste mit den Gründen der vorigen,
bis zu TEST_RUNDEN (2) Runden, je Runde eine Zeile im Protokoll; danach kein neuer Test mit dem Grund der letzten.
Testschreiber als Attrappe, echte pytest-Läufe für Franks Versuch unter tmp_path."""
import json
import subprocess

import pytest

import abnahmetest
import axel
import bauauftrag
import frank

PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
RECHNER = "def add(a, b):\n    return a - b\n"
ROT = "from rechner import add\n\n\ndef test_add():\n    assert add(2, 3) == 5\n"
ALTER_TEST = "def test_add():\n    assert False\n"
RICHTIG = "datei: src/rechner.py\n<<<<<<< SEARCH\n    return a - b\n=======\n    return a + b\n>>>>>>> REPLACE"
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: an Axel übergeben\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`.\n"
        "- **Erwartung**: 5.\n- **Reproducer-Test**: `tests/test_hm7_add.py`\n")
PLAN = "plans/frank/hm-7.md"
QUELLE = "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py"


@pytest.fixture
def projekt(git_repo):
    f = frank.fund(BUCH, "HM-7")
    for name, inhalt in {"pyproject.toml": PYPROJECT, "src/rechner.py": RECHNER, "plans/beutebuch.md": BUCH,
                         QUELLE: ALTER_TEST, PLAN: frank.plan_text(f, ["src/rechner.py"], [])}.items():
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


def _schreiber(monkeypatch, antworten):
    anfragen = []

    def schreiben(url, modell, anfrage, aufgabe=None, wurzel=None, neu=(), gegenleser=None, pruefen=None):
        anfragen.append(anfrage)
        test, grund = antworten[len(anfragen) - 1]
        fehler = [grund] if test is None else pruefen(test)
        return {"text": None if fehler else test, "fehler": fehler, "versuche": 3, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    return anfragen


def _lauf(projekt):
    akte = axel.lies_akte("### Ursache\nTest tests/test_hm7_add.py: verlangt False.\n"
                          "### Warum Franks Versuche scheiterten\nx\n### Fix-Plan\n1. y\n")
    sitzung = _Sitzung()
    erg = axel.neuer_test(projekt, "http://x", sitzung, frank.fund(BUCH, "HM-7"), bauauftrag.lies(projekt, PLAN, 1),
                          akte, ALTER_TEST, [(1, RICHTIG, "")])
    return erg, sitzung


def _protokoll(tmp_path):
    pfad = tmp_path / "protokoll-notizen" / "protokoll.jsonl"
    return [json.loads(z) for z in pfad.read_text(encoding="utf-8").splitlines()]


def test_zweite_runde_mit_den_gruenden(projekt, monkeypatch, tmp_path):
    anfragen = _schreiber(monkeypatch, [(None, "Gegenleser: prueft nichts"), (ROT, "")])
    (ziel, text, zeile), sitzung = _lauf(projekt)
    assert axel.TEST_RUNDEN == 2
    assert (ziel, text) == ("tests/test_hm7_add.py", ROT)
    assert zeile == "tests/test_hm7_add.py: rot ohne Fix, grün mit Franks Versuch 1"
    assert len(anfragen) == 2 and "GRÜNDE DER RUNDE" not in anfragen[0]
    assert "=== GRÜNDE DER RUNDE 1 ===\nGegenleser: prueft nichts\n" in anfragen[1]
    assert anfragen[1].endswith("=== TESTDATEI ===\ntests/test_hm7_add.py\n")
    assert len(sitzung.geladen) == 1
    zeilen = [(z["quelle"], z["ergebnis"]) for z in _protokoll(tmp_path) if z["art"] == "axel"]
    assert zeilen == [(f"{PLAN}#test", "fehler"), (f"{PLAN}#test", "ok")]


def test_nach_allen_runden_kein_test(projekt, monkeypatch):
    anfragen = _schreiber(monkeypatch, [(None, "kein Test eins"), (None, "kein Test zwei"), (None, "drei")])
    (ziel, text, zeile), _ = _lauf(projekt)
    assert (ziel, text, zeile) == (None, None, "kein neuer Test: kein Test zwei")
    assert len(anfragen) == axel.TEST_RUNDEN


def test_erste_runde_reicht(projekt, monkeypatch):
    anfragen = _schreiber(monkeypatch, [(ROT, "")])
    (ziel, text, _), _ = _lauf(projekt)
    assert (ziel, text) == ("tests/test_hm7_add.py", ROT) and len(anfragen) == 1
