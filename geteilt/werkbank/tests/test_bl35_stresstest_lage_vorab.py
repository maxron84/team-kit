"""Abnahme K28, Stufe 4 (Lücke aus K27): Die Lage endet mit hwinfo_lage, auch bei lage allein, und steht vor der Last
auf stdout, nicht erst im Bericht nach dem Lauf. Attrappen für LM Studio, lms und Last wie in K27."""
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
LAGE = "| Prüfung | Wert | Hinweis |\n|---|---|---|\n| Werkbank-Lauf | keiner |  |\n"


@pytest.fixture
def wurzel(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    hwinfo = (tmp_path / "fehlt" / "hwinfo.csv").as_posix()
    (tmp_path / "werkbank.toml").write_text(f'[stresstest]\nabfall_prozent = 100\nhwinfo = "{hwinfo}"\n',
                                            encoding="utf-8")
    monkeypatch.setattr(stresstest, "lage", lambda: [("Werkbank-Lauf", "keiner", "")])
    monkeypatch.setattr(messkern, "auslagern", lambda: None)
    with Attrappe("eigen", stuecke=STROM) as server:
        monkeypatch.setenv("WERKBANK_URL", server.url)
        yield tmp_path


def _zeile(wurzel):
    return f"| HWiNFO-Protokoll | fehlt | in HWiNFO64 Logging Start nach {(wurzel / 'fehlt' / 'hwinfo.csv').as_posix()} |\n"


def test_lage_allein_mit_hwinfo(wurzel):
    code, text = stresstest.lauf(wurzel, ["lage"])
    assert code == 0 and text == LAGE + _zeile(wurzel)


def test_lage_vor_der_last(wurzel, monkeypatch, capsys):
    vorher = []

    def last_attrappe(sekunden, rechner=0, fueller=0, je_fueller=None):
        vorher.append(capsys.readouterr().out)
        return [{"art": "rechnen", "von": 0.0, "bis": 1.0, "menge": 100, "fehler": 0}]

    monkeypatch.setattr(last, "last", last_attrappe)
    code, meldung = stresstest.lauf(wurzel, ["prozessor"], 0.01)
    assert code == 0, meldung
    assert len(vorher) == 1 and vorher[0].startswith("Lage vor der Last:\n" + LAGE + _zeile(wurzel))
    bericht = sorted((Path(os.environ["WERKBANK_NOTIZEN"]) / "stresstest").glob("*.md"))[0]
    assert _zeile(wurzel) in bericht.read_text(encoding="utf-8")
