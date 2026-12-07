"""Abnahme K27, Stufe 18 (BL-35): lauf hält eine Sitzung, misst im Hintergrund, prüft, schreibt den Bericht unter
<Notizordner>/stresstest/ und eine Zeile in den Verlauf; 0 grün, 6 rot; der zweite Lauf vergleicht mit dem ersten;
lage allein ohne Last und ohne Bericht; Minuten außerhalb von über 0 bis 600 sind ein Fehler. Attrappen für LM
Studio, lms, nvidia-smi, Last und Platte; das Tempo der Karte prüft der Test nicht (die Uhr unter Windows misst grob)."""
import json
import os
from pathlib import Path

import pytest

import last
import messkern
import stresstest
from attrappe_server import Attrappe, stueck

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
STROM = [stueck({"content": "eins\nzwei"}), stueck({}, finish="stop"),
         stueck(usage={"prompt_tokens": 27000, "completion_tokens": 900,
                       "completion_tokens_details": {"reasoning_tokens": 100}}), b"data: [DONE]\n\n"]
RUHIG = "250, 65, 2700, 98, 15000, 16303, Not Active, Not Active, Not Active, Not Active, Not Active"
GRENZE = "350, 70, 2600, 99, 15000, 16303, Active, Not Active, Not Active, Not Active, Not Active"


def _smi(ordner, zeile, monkeypatch):
    smi = ordner / "smi.py"
    smi.write_text("import sys, time\n"
                   f"zeile = {zeile!r}\n"
                   "while True:\n"
                   "    print(zeile, flush=True)\n"
                   "    if '-l' not in sys.argv:\n"
                   "        break\n"
                   "    time.sleep(0.05)\n", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NVIDIA_SMI", str(smi))


@pytest.fixture
def wurzel(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    (tmp_path / "werkbank.toml").write_text("[stresstest]\nabfall_prozent = 100\n", encoding="utf-8")
    monkeypatch.setattr(stresstest, "lage", lambda: [("Werkbank-Lauf", "keiner", "")])
    monkeypatch.setattr(messkern, "auslagern", lambda: {"pid": 1, "dediziert": 15 << 30, "geteilt": 0, "cpu_ms": 0})
    monkeypatch.setattr(last, "last", lambda sekunden, rechner=0, fueller=0, je_fueller=None: [
        {"art": "rechnen", "von": 0.0, "bis": 1.0, "menge": 100, "fehler": 0}])
    monkeypatch.setattr(last, "platte", lambda sekunden, ordner=None, groesse=None: (2e9, 9e9, []))
    # K29 (Halt vor Stufe 18): ohne Wartezeit schickt die Kartenphase über 1000 Anfragen in Sekunden, je mit eigener
    # Verbindung; eine hing rund 20 s, TimeoutError, der Lauf war rot. 20 ms je Antwort lassen rund ein Zehntel.
    with Attrappe("eigen", stuecke=STROM, warte_s=0.02) as server:
        monkeypatch.setenv("WERKBANK_URL", server.url)
        yield tmp_path


def _berichte():
    return sorted((Path(os.environ["WERKBANK_NOTIZEN"]) / "stresstest").glob("*.md"))


def test_gruener_lauf(wurzel, monkeypatch):
    _smi(wurzel, RUHIG, monkeypatch)
    code, meldung = stresstest.lauf(wurzel, ["karte", "prozessor"], 0.1)
    berichte = _berichte()
    assert code == 0, berichte[0].read_text(encoding="utf-8") if berichte else meldung
    assert len(berichte) == 1 and meldung == f"Stresstest grün: {berichte[0]}"
    zeilen = berichte[0].read_text(encoding="utf-8").split("\n")
    assert zeilen[0].startswith("# Stresstest ") and zeilen[0].endswith(": GRÜN")
    assert "Komponenten: karte, prozessor; 0.1 Minuten; Maßstab: dieser Lauf ist der erste" in zeilen
    for muss in ("| karte | Antworten | grün |", "| karte | Fehler | grün | keine |", "| karte | Leistungsgrenze | grün |",
                 "| karte | Hitze | grün |", "| prozessor | Tempo rechnen | grün |", "| prozessor | Fehler rechnen | grün |",
                 "| lauf | HWiNFO | nicht gemessen |"):
        assert [z for z in zeilen if z.startswith(muss)], muss
    verlauf = stresstest.verlauf_lesen()
    assert len(verlauf) == 1 and verlauf[0]["rot"] is False and verlauf[0]["komponenten"] == ["karte", "prozessor"]
    assert verlauf[0]["kennzahlen"]["prozessor.rechnen"] == 100.0 and verlauf[0]["minuten"] == 0.1


def test_leistungsgrenze_nur_hinweis(wurzel, monkeypatch):
    _smi(wurzel, GRENZE, monkeypatch)
    # K28 (Entscheid des Owners): die Leistungsgrenze nur als Hinweis
    code, meldung = stresstest.lauf(wurzel, ["karte"], 0.1)
    text = _berichte()[0].read_text(encoding="utf-8")
    assert code == 0 and meldung.startswith("Stresstest grün: ") and text.split("\n")[0].endswith(": GRÜN")
    assert "| karte | Leistungsgrenze | grün |" in text and "nur Hinweis" in text
    assert stresstest.verlauf_lesen()[0]["rot"] is False


def test_zweiter_lauf_vergleicht_mit_dem_ersten(wurzel, monkeypatch):
    _smi(wurzel, RUHIG, monkeypatch)
    assert stresstest.lauf(wurzel, ["prozessor"], 0.01)[0] == 0
    code, _ = stresstest.lauf(wurzel, ["prozessor"], 0.01)
    assert code == 0
    verlauf = stresstest.verlauf_lesen()
    assert len(verlauf) == 2
    text = _berichte()[-1].read_text(encoding="utf-8")
    assert f"Maßstab: erster Lauf {verlauf[0]['zeit']}" in text
    assert "| prozessor.rechnen | 100.0 | 100.0 | 100.0 | grün |" in text


def test_lage_allein(wurzel):
    code, text = stresstest.lauf(wurzel, ["lage"])
    # K28: die Lage endet mit der Zeile zum HWiNFO-Protokoll (hwinfo_lage)
    assert code == 0 and text == ("| Prüfung | Wert | Hinweis |\n|---|---|---|\n| Werkbank-Lauf | keiner |  |\n"
                                  "| HWiNFO-Protokoll | nicht eingerichtet | werkbank.toml [stresstest] hwinfo |\n")
    assert _berichte() == [] and stresstest.verlauf_lesen() == []


@pytest.mark.parametrize("minuten", [0, -1, 601, float("nan"), True, "3"])
def test_minuten_ausserhalb(wurzel, minuten):
    with pytest.raises(stresstest.StresstestFalsch):
        stresstest.lauf(wurzel, ["karte"], minuten)
    assert _berichte() == []
