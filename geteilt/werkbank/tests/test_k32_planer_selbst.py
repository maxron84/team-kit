"""Abnahme K32, Stufe 14: selbst prüft eine Stufe gegen ihren Test und fragt bei Rot je Runde das 72K nach dem
Urteil: Vorlage ersetzt den Text und schreibt den Plan neu, Test lässt den Testschreiber den Test mit Grund, altem
Test und roter Ausgabe neu schreiben, mit der Prüfung gegen die Vorlagen; jede Runde zählt, ohne Runde Code 6 mit der
Zeile FAILED. Attrappen für LM Studio, die Prüfung und den Testschreiber."""
from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmrest
import lmsteuerung
import planer

S = chr(0x2014)
Z = "`" * 3
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20,
     "kopf": {"Plan": "Kaskade 20 " + S + " X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": "## Lage\n\nNeu.", "text": "AUFTRAG\n", "dateien": []}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/a.py", "neu": False, "funktionen": ["g"], "inhalt": "g."}]
ALT = f"**Umsetzung:** g.\n\n{Z}python\ndef g():\n    return 1\n{Z}"
NEU = f"**Umsetzung:** g richtig.\n\n{Z}python\ndef g():\n    return 2\n{Z}"
ROT = "E   assert 1 == 2\nFAILED tests/test_k20_stufe1.py::test_g - assert 1 == 2\n1 failed in 0.1s\n"
ALTER_TEST = "def test_g():\n    assert False\n"


class _Sitzung:
    geladen = []

    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        _Sitzung.geladen.append(schluessel)
        return 0.0


@pytest.fixture
def lage(tmp_path, monkeypatch):
    wurzel = tmp_path / "projekt"
    (wurzel / "src").mkdir(parents=True)
    (wurzel / "src" / "a.py").write_text("def g():\n    return 0\n", encoding="utf-8")
    (wurzel / "plans").mkdir()
    (wurzel / A["plan"]).write_text(planer.plan_text(A, SCHNITT, [ALT], ["naht: g."]), encoding="utf-8")
    quelle = wurzel / bauauftrag.lies(wurzel, A["plan"], 1).abnahme[0].quelle
    quelle.parent.mkdir(parents=True)
    quelle.write_text(ALTER_TEST, encoding="utf-8")
    lage = SimpleNamespace(wurzel=wurzel, texte=[ALT], quelle=quelle, ergebnisse=[], antworten=[], anfragen=[],
                           tests=[])

    def pruefe(w, plan, schnitt, texte, nr, test=None):
        gruen = lage.ergebnisse.pop(0)
        return gruen, "" if gruen else ROT, test or quelle.read_text(encoding="utf-8")

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        lage.anfragen.append(text)
        return SimpleNamespace(text=lage.antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(w, plan, stufe, **weiter):
        lage.tests.append(weiter)
        quelle.write_text("def test_g():\n    assert True\n", encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    _Sitzung.geladen = []
    monkeypatch.setattr(planer, "pruefe_stufe", pruefe)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    return lage


def _selbst(lage, rest):
    return planer.selbst(lage.wurzel, A, "http://x", lage.wurzel / "notizen", SCHNITT, lage.texte, ["naht: g."],
                         SCHNITT[0], rest)


def test_gruen_ohne_frage(lage):
    lage.ergebnisse = [True]
    rest = {1: 2}
    assert _selbst(lage, rest) == (0, "") and rest == {1: 2} and lage.anfragen == []


def test_urteil_vorlage_schreibt_den_plan_neu(lage):
    lage.ergebnisse = [False, True]
    lage.antworten = [f"Urteil: Vorlage\nGrund: Der Auftrag sagt 2.\n\n{NEU}"]
    rest = {1: 2}
    assert _selbst(lage, rest) == (0, "") and rest == {1: 1}
    assert lage.texte == [NEU] and "return 2" in (lage.wurzel / A["plan"]).read_text(encoding="utf-8")
    assert lage.anfragen[0].startswith(planer.RUNDE) and _Sitzung.geladen == [planer.MODELL]


def test_urteil_test_schreibt_den_test_neu(lage):
    lage.ergebnisse = [False, True]
    lage.antworten = ["Urteil: Test\nGrund: Der Test verlangt False.\n"]
    rest = {1: 2}
    assert _selbst(lage, rest) == (0, "") and rest == {1: 1} and lage.texte == [ALT]
    weiter, = lage.tests
    assert weiter["modell"] == planer.MODELL and callable(weiter["pruefen"])
    assert "=== DER ALTE TEST WAR FALSCH ===\nGrund: Der Test verlangt False." in weiter["zusatz"]
    assert ALTER_TEST in weiter["zusatz"] and "FAILED tests/test_k20_stufe1.py::test_g" in weiter["zusatz"]
    assert lage.quelle.read_text(encoding="utf-8") == "def test_g():\n    assert True\n"


def test_ohne_runde_code_6_mit_failed(lage):
    lage.ergebnisse = [False, False, False]
    lage.antworten = ["kein Urteil"] * 3 + [f"Urteil: Vorlage\nGrund: x\n\n{NEU}"]
    rest = {1: 2}
    assert _selbst(lage, rest) == (6, "rot nach den Runden: FAILED tests/test_k20_stufe1.py::test_g - assert 1 == 2")
    assert rest == {1: 0} and len(lage.anfragen) == 4 and lage.texte == [NEU]
