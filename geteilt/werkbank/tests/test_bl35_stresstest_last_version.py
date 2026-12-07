"""Abnahme K29, Stufe 2 (Lücke aus K28): Die Zeile im Verlauf trägt LAST_VERSION unter last; verglichen wird nur mit
früheren Läufen derselben Version, ein Lauf ohne sie zählt nicht; ein Plattentempo unter dem ersten Lauf steht im
Urteil als Hinweis und macht den Lauf nicht rot. Attrappen für LM Studio, lms und Platte wie in K28."""
import json
import os
from pathlib import Path

import pytest

import last
import messkern
import stresstest
from attrappe_server import Attrappe, stueck

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
STROM = [stueck({"content": "eins"}), stueck({}, finish="stop"),
         stueck(usage={"prompt_tokens": 100, "completion_tokens": 9,
                       "completion_tokens_details": {"reasoning_tokens": 1}}), b"data: [DONE]\n\n"]


@pytest.fixture
def wurzel(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    (tmp_path / "werkbank.toml").write_text("[stresstest]\nabfall_prozent = 10\n", encoding="utf-8")
    monkeypatch.setattr(stresstest, "lage", lambda: [("Werkbank-Lauf", "keiner", "")])
    monkeypatch.setattr(messkern, "auslagern", lambda: None)
    monkeypatch.setattr(last, "platte", lambda sekunden, ordner=None, groesse=None: (2e9, 9e9, []))
    with Attrappe("eigen", stuecke=STROM) as server:
        monkeypatch.setenv("WERKBANK_URL", server.url)
        yield tmp_path


def _verlauf(*eintraege):
    Path(os.environ["WERKBANK_VERLAUF"]).write_text("".join(json.dumps(e) + "\n" for e in eintraege),
                                                    encoding="utf-8")


def _bericht():
    return sorted((Path(os.environ["WERKBANK_NOTIZEN"]) / "stresstest").glob("*.md"))[-1].read_text(encoding="utf-8")


def test_der_verlauf_traegt_die_version(wurzel):
    assert stresstest.LAST_VERSION == 2
    code, meldung = stresstest.lauf(wurzel, ["platte"], 0.01)
    assert code == 0, meldung
    (zeile,) = stresstest.verlauf_lesen()
    assert zeile["last"] == stresstest.LAST_VERSION


def test_ein_lauf_ohne_version_zaehlt_nicht(wurzel):
    _verlauf({"zeit": "alt", "kennzahlen": {"platte.platte_schreiben": 3000.0}})
    code, meldung = stresstest.lauf(wurzel, ["platte"], 0.01)
    assert code == 0, meldung
    text = _bericht()
    assert "Maßstab: dieser Lauf ist der erste" in text
    assert "| platte.platte_schreiben | 2000.0 | - | - | kein Vergleich |" in text


def test_plattentempo_nur_hinweis_im_lauf(wurzel):
    _verlauf({"zeit": "erst", "last": 2, "kennzahlen": {"platte.platte_schreiben": 3000.0}})
    code, meldung = stresstest.lauf(wurzel, ["platte"], 0.01)
    assert code == 0 and meldung.startswith("Stresstest grün: "), meldung
    text = _bericht()
    assert "Maßstab: erster Lauf erst" in text
    assert ("| vergleich | Plattentempo | grün | platte.platte_schreiben 2000.0 MB/s, 33.3 % unter dem ersten Lauf "
            "(3000.0 MB/s), nur Hinweis |") in text
    assert "| platte.platte_schreiben | 2000.0 | 3000.0 | 3000.0 | grün |" in text
