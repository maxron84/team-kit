"""Abnahme K19, Stufe 4 (BL-8, Platz 8 Teil 2): die Fenster der festen Einträge, gemessen am 2026-11-03 — 44K mit
Turbo, 72K ohne, 128K für den Consultant —, daraus die Grenzen von bau. Das Textmaß bleibt bei 8.192 und 4.096
Token. Feste Zahlen, nicht aus den Konstanten gerechnet. Der Eintrag des Consultants weicht, wenn bau die Karte
braucht, und kommt danach zurück."""
import json
from pathlib import Path

import pytest

import bauauftrag
import lmsteuerung
import modellwahl
import notiz
import textmass
from modellwahl import MODELL_128K, MODELL_TURBO, MODELL_GROSS

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"


def test_fenster():
    assert lmsteuerung.FENSTER == {MODELL_TURBO: 45056, MODELL_GROSS: 73728, MODELL_128K: 131072}


def test_grenzen_von_bau():
    assert bauauftrag.GRENZE == {MODELL_TURBO: 28672, MODELL_GROSS: 57344}
    assert bauauftrag.modell_fuer_token(28672) == MODELL_TURBO
    assert bauauftrag.modell_fuer_token(28673) == MODELL_GROSS
    assert bauauftrag.modell_fuer_token(57344) == MODELL_GROSS
    assert bauauftrag.modell_fuer_token(57345) is None
    assert bauauftrag.max_tokens("a" * 86016) == 16384  # 28.672 Token: Antwort genau 16.384


def test_textmass_bleibt():
    assert (textmass.GRENZE_DATEI, textmass.GRENZE_KURZ) == (8192, 4096)


def test_notiz_laesst_platz_fuer_die_antwort():
    assert modellwahl.GRENZE_TURBO_TOKEN + notiz.MAX_TOKEN["text"] <= lmsteuerung.FENSTER[MODELL_TURBO]
    assert modellwahl.GRENZE_GROSS_TOKEN + notiz.MAX_TOKEN["text"] <= lmsteuerung.FENSTER[MODELL_GROSS]


@pytest.fixture
def lms(tmp_path, monkeypatch):
    zustand = tmp_path / "lms.json"
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    return zustand


def _sitzung():
    return lmsteuerung.Sitzung(url=lmsteuerung.VORGABE_URL, lms=str(LMS), erreichbar_fn=lambda u: True)


@pytest.mark.parametrize("schluessel,zahl", [(MODELL_TURBO, 45055), (MODELL_GROSS, 73727)])
def test_eins_zu_klein_ist_fehler(lms, schluessel, zahl):
    lms.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": [], "fenster": {schluessel: zahl}}))
    with pytest.raises(lmsteuerung.LmStudioFehler, match=str(zahl)):
        with _sitzung() as s:
            s.modell(schluessel)


def test_consultant_weicht_und_kommt_zurueck(lms):
    lms.write_text(json.dumps({"server": True, "geladen": [MODELL_128K], "aufrufe": []}))
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
        assert json.loads(lms.read_text())["geladen"] == [MODELL_TURBO]
    assert json.loads(lms.read_text())["geladen"] == [MODELL_TURBO]  # K26 (BL-33): zurück erst bei Strg+C oder entladen
