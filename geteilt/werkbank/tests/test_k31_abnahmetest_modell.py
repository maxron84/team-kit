"""Abnahme K31, Stufe 11: abnahme_lokal schreibt mit modell genau dieses Modell, ohne modell wählt bauauftrag nach
Größe; passt die Anfrage nicht in das Fenster des übergebenen Modells: AuftragFalsch, ohne Anfrage."""
import pytest

import abnahmetest
import bauauftrag
import lmsteuerung
from modellwahl import MODELL_GROSS, MODELL_TURBO

PLAN = "plans/team-kaskade-9-x.md"
PLANTEXT = ("# Kaskade 9: x\n\n## Stufe 1: Eins\n\nBaue add.\n\n```bauauftrag\naendern: src/rechner.py\n"
            "abnahme: tests/test_eins.py\n```\n")


class _Sitzung:
    def __init__(self, url=None):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0

    def abbruch(self):
        pass


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    (tmp_path / "plans").mkdir()
    (tmp_path / PLAN).write_text(PLANTEXT, encoding="utf-8")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "rechner.py").write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
    gewaehlt = []

    def schreiben(url, modell, anfrage, **_):
        gewaehlt.append(modell)
        return {"text": "def test_add():\n    assert False\n", "fehler": [], "versuche": 1, "prompt_token": 1,
                "ausgabe_token": 1, "denk_token": 0, "einlesen_s": 0.0, "erzeugen_s": 0.0}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(abnahmetest, "test_schreiben", schreiben)
    return tmp_path, gewaehlt


def test_mit_modell(projekt):
    wurzel, gewaehlt = projekt
    assert abnahmetest.abnahme_lokal(wurzel, PLAN, 1, modell=MODELL_GROSS)["code"] == 0
    assert gewaehlt == [MODELL_GROSS]
    assert (wurzel / "plans/team-kaskade-9-x/stufe-1/tests/test_eins.py").is_file()


def test_ohne_modell_nach_groesse(projekt):
    wurzel, gewaehlt = projekt
    assert abnahmetest.abnahme_lokal(wurzel, PLAN, 1)["code"] == 0 and gewaehlt == [MODELL_TURBO]


def test_zu_gross_fuer_das_modell(projekt):
    wurzel, gewaehlt = projekt
    (wurzel / "src" / "rechner.py").write_text("x = 1\n" * 20000, encoding="utf-8")
    with pytest.raises(bauauftrag.AuftragFalsch):
        abnahmetest.abnahme_lokal(wurzel, PLAN, 1, modell=MODELL_TURBO)
    assert gewaehlt == []
