from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmsteuerung
import protokoll


def test_abnahme_lokal_faengt_keyboardinterrupt_von_protokoll(tmp_path, monkeypatch):
    wurzel = tmp_path / "projekt"
    (wurzel / "src").mkdir(parents=True)

    plan = "testplan"
    stufe = 1

    auftrag = SimpleNamespace(
        abnahme=[SimpleNamespace(quelle="src/test_datei.py", ziel="tests/test_datei.py")],
        aufgabe="Testaufgabe",
        lesen=["src/test_datei.py"],
        aendern=[],
        neu=[],
    )

    monkeypatch.setattr(bauauftrag, "lies", lambda w, p, s: auftrag)
    monkeypatch.setattr(abnahmetest, "anfrage_test", lambda *a, **kw: "Einfache Anfrage")
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda anfrage: "test-modell")

    monkeypatch.setattr(
        abnahmetest, "test_schreiben",
        lambda *a, **kw: {
            "text": "def test_x():\n    assert True\n",
            "fehler": [],
            "versuche": 1,
            "prompt_token": 10,
            "ausgabe_token": 20,
            "denk_token": 0,
            "einlesen_s": 1.0,
            "erzeugen_s": 2.0,
        },
    )

    monkeypatch.setattr(
        protokoll, "anhaengen",
        lambda *a, **kw: (_ for _ in ()).throw(KeyboardInterrupt()),
    )

    abbruch_aufgerufen = []

    class AttrappeSitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            return "geladen"

        def abbruch(self):
            abbruch_aufgerufen.append(True)

    monkeypatch.setattr(lmsteuerung, "Sitzung", AttrappeSitzung)

    try:
        ergebnis = abnahmetest.abnahme_lokal(wurzel, plan, stufe)
    except KeyboardInterrupt:
        ergebnis = None

    assert ergebnis is not None and ergebnis["code"] == 130
    assert abbruch_aufgerufen
