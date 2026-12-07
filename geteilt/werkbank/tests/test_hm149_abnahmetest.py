from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmsteuerung
import protokoll


def test_strg_c_bei_eintritt_von_sitzung_liefert_code_130(tmp_path, monkeypatch):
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
    monkeypatch.setattr(protokoll, "anhaengen", lambda *a, **kw: None)

    class AttrappeSitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            raise KeyboardInterrupt()

        def __exit__(self, *a):
            return False

        def abbruch(self):
            pass

    monkeypatch.setattr(lmsteuerung, "Sitzung", AttrappeSitzung)

    ergebnis = abnahmetest.abnahme_lokal(wurzel, plan, stufe)

    assert ergebnis["code"] == 130
    assert ergebnis["fehler"] == ["abgebrochen (Strg+C)"]


def test_strg_c_im_with_block_liefert_code_130(tmp_path, monkeypatch):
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
    monkeypatch.setattr(protokoll, "anhaengen", lambda *a, **kw: None)

    class AttrappeSitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            raise KeyboardInterrupt()

        def abbruch(self):
            pass

    monkeypatch.setattr(lmsteuerung, "Sitzung", AttrappeSitzung)

    ergebnis = abnahmetest.abnahme_lokal(wurzel, plan, stufe)

    assert ergebnis["code"] == 130
