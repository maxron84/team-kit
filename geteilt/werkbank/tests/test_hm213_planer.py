"""Reproducer-Test HM-213: Alter Test geht verloren, wenn der Testschreiber eine rote Datei hinterlässt."""
import types
from pathlib import Path

import pytest

import abnahmetest
import bauauftrag
import lmrest
import lmsteuerung
import planer
import protokoll

ORIG_TEST = "def test_alt():\n    assert True\n"
NEU_TEST = "# neuer roter Test\nassert False\n"


@pytest.fixture
def einrichtung(tmp_path, monkeypatch):
    """Minimales Projekt: Stufe 1 mit rotem Test, rest = {1: 1}."""
    wurzel = tmp_path / "root"
    (wurzel / "tests").mkdir(parents=True)
    (wurzel / "src").mkdir()
    test_pfad = wurzel / "tests" / "test_k1_stufe1.py"
    test_pfad.write_text(ORIG_TEST, encoding="utf-8")

    a = {
        "pfad": "plans/team-kaskade-1-test/auftrag.md",
        "plan": "plans/team-kaskade-1-test.md",
        "n": 1,
        "text": "**Plan:** Kaskade 1 \u2014 Test\n**Typ:** Test\n**Auftrag:** Test\n**Vorbild:** Test\n---\nTest\n",
        "kopf": {"Plan": "Kaskade 1 \u2014 Test", "Typ": "Test", "Auftrag": "Test", "Vorbild": "Test"},
        "rumpf": "Test",
        "dateien": [],
    }
    schnitt = [{"nr": 1, "titel": "Stufe 1", "datei": "src/modul.py", "neu": True,
                "funktionen": ["test_alt"], "inhalt": "Test"}]
    texte = ["def test_alt():\n    assert True\n"]
    fokus = ["naht: test_alt: prueft X"]
    s = {"nr": 1, "titel": "Stufe 1", "datei": "src/modul.py", "neu": True,
         "funktionen": ["test_alt"], "inhalt": "Test"}
    rest = {1: 1}

    # pruefe_stufe: Stufe ist rot
    monkeypatch.setattr(
        planer, "pruefe_stufe",
        lambda *args, **kwargs: (False, "FAILED test_k1_stufe1.py::test_alt", ORIG_TEST),
    )

    # bauauftrag.lies: liefert den Pfad zur Testdatei
    abnahme_obj = types.SimpleNamespace(
        abnahme=[types.SimpleNamespace(quelle="tests/test_k1_stufe1.py", ziel="src/modul.py")]
    )
    monkeypatch.setattr(bauauftrag, "lies", lambda *args, **kwargs: abnahme_obj)

    # bauauftrag.passt: Fenster ist immer groß genug
    monkeypatch.setattr(bauauftrag, "passt", lambda *args, **kwargs: True)

    # protokoll.anhaengen: keine Protokollzeile schreiben
    monkeypatch.setattr(protokoll, "anhaengen", lambda *args, **kwargs: None)

    # lmsteuerung.Sitzung: Attrappe
    class SitzungsAttrappe:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def modell(self, m):
            pass

    monkeypatch.setattr(lmsteuerung, "Sitzung", SitzungsAttrappe)

    # lmrest.auftrag: gültige Runde-Antwort (Urteil: Test)
    antwort_text = "Urteil: Test\nGrund: Der Test war falsch."
    monkeypatch.setattr(
        lmrest, "auftrag",
        lambda *args, **kwargs: types.SimpleNamespace(text=antwort_text),
    )

    # abnahmetest.abnahme_lokal: schreibt den neuen roten Test, liefert Code 6
    def abnahme_lokal_attrappe(*args, **kwargs):
        test_pfad.write_text(NEU_TEST, encoding="utf-8")
        return {"code": 6, "fehler": []}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal_attrappe)

    return wurzel, a, schnitt, texte, fokus, s, rest


def test_hm213_alter_test_wiederhergestellt(einrichtung):
    """Gelingt das nicht, steht der alte Test wieder da: die Datei enthält den ursprünglichen Testtext."""
    wurzel, a, schnitt, texte, fokus, s, rest = einrichtung
    url = "http://127.0.0.1:9/kein-lm-studio-im-test"
    notizen = Path(wurzel) / "notizen"

    code, grund = planer.selbst(str(wurzel), a, url, notizen, schnitt, texte, fokus, s, rest)

    test_pfad = wurzel / "tests" / "test_k1_stufe1.py"
    assert test_pfad.read_text(encoding="utf-8") == ORIG_TEST
