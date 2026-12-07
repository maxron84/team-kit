import json
from pathlib import Path
from unittest.mock import MagicMock

import pytest

import consultant
import lmsteuerung
from modellwahl import MODELL_GROSS


def test_cline_fenster_wert():
    """Konstante CLINE_FENSTER in consultant: das Fenster von LM Studio, 73728 (K40: 61440; Entscheid des Owners
    2026-12-01, seit HM-240 schaetzt Cline nur noch rund 5 % ueber den echten Token)."""
    assert consultant.CLINE_FENSTER == 73728 == lmsteuerung.FENSTER[MODELL_GROSS]


def test_cline_abweichungen_verwendet_cline_fenster(tmp_path, monkeypatch):
    """cline_abweichungen akzeptiert 73728 als korrektes Kontextfenster, unabhängig von
    lmsteuerung.FENSTER[MODELL_GROSS]."""
    monkeypatch.setitem(lmsteuerung.FENSTER, MODELL_GROSS, 99999)
    pfad = tmp_path / "globalState.json"
    daten = {
        "actModeApiProvider": "openai",
        "planModeApiProvider": "openai",
        "openAiBaseUrl": "http://127.0.0.1:1235/v1",
        "actModeOpenAiModelId": MODELL_GROSS,
        "planModeOpenAiModelId": MODELL_GROSS,
        "actModeOpenAiModelInfo": {"contextWindow": 73728},
        "planModeOpenAiModelInfo": {"contextWindow": 73728},
    }
    pfad.write_text(json.dumps(daten), encoding="utf-8")
    ergebnis = consultant.cline_abweichungen(str(pfad), 1235)
    assert ergebnis == []


def test_cline_abweichungen_warnung_nennt_73728(tmp_path, monkeypatch):
    """Bei einer Abweichung des Kontextfensters nennt die Warnung 73728 als richtigen Wert."""
    monkeypatch.setitem(lmsteuerung.FENSTER, MODELL_GROSS, 99999)
    pfad = tmp_path / "globalState.json"
    daten = {
        "actModeApiProvider": "openai",
        "planModeApiProvider": "openai",
        "openAiBaseUrl": "http://127.0.0.1:1235/v1",
        "actModeOpenAiModelId": MODELL_GROSS,
        "planModeOpenAiModelId": MODELL_GROSS,
        "actModeOpenAiModelInfo": {"contextWindow": 32768},
        "planModeOpenAiModelInfo": {"contextWindow": 32768},
    }
    pfad.write_text(json.dumps(daten), encoding="utf-8")
    ergebnis = consultant.cline_abweichungen(str(pfad), 1235)
    assert any("Context Window Size (Act)" in z and "73728" in z for z in ergebnis)
    assert any("Context Window Size (Plan)" in z and "73728" in z for z in ergebnis)


def test_lauf_druckt_context_window_size_cline_fenster(capsys, tmp_path, monkeypatch, kaefig_attrappe):
    """lauf druckt 'Context Window Size 73728' für Cline. alt oder neu (K42): ab K42 ruft lauf den Käfig;
    kaefig_attrappe (conftest) ersetzt ihn, vorher ersetzt sie nichts."""
    cline_pfad = tmp_path / "globalState.json"
    daten = {
        "actModeApiProvider": "openai",
        "planModeApiProvider": "openai",
        "openAiBaseUrl": "http://127.0.0.1:1235/v1",
        "actModeOpenAiModelId": MODELL_GROSS,
        "planModeOpenAiModelId": MODELL_GROSS,
        "actModeOpenAiModelInfo": {"contextWindow": 73728},
        "planModeOpenAiModelInfo": {"contextWindow": 73728},
    }
    cline_pfad.write_text(json.dumps(daten), encoding="utf-8")
    monkeypatch.setattr(consultant, "CLINE", cline_pfad)

    wurzel = tmp_path / "projekt"
    wurzel.mkdir()
    (wurzel / "werkbank.toml").write_text("", encoding="utf-8")

    sitzung = MagicMock()
    sitzung.__enter__ = MagicMock(return_value=sitzung)
    sitzung.__exit__ = MagicMock(return_value=False)
    monkeypatch.setattr(lmsteuerung, "Sitzung", lambda **kw: sitzung)

    server = MagicMock()
    server.server_address = ("127.0.0.1", 1235)
    server.shutdown = MagicMock()
    server.server_close = MagicMock()
    monkeypatch.setattr(consultant, "starte", lambda *a, **kw: server)

    def warten():
        raise KeyboardInterrupt()

    consultant.lauf(str(wurzel), warten=warten)

    ausgabe = capsys.readouterr().out
    assert "Context Window Size 73728" in ausgabe
