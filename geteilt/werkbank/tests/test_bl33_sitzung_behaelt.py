"""Abnahme K26, Stufe 8 (BL-33): Nach dem Austritt, auch nach einem Fehler, bleibt das selbst geladene Modell geladen
(mit --ttl) und steht in der Zustandsdatei; die nächste Sitzung lädt es nicht neu und zählt es nicht als vorher geladen.
Ein verdrängtes Modell kommt erst bei Strg+C oder nach abbruch zurück (ohne --ttl); dann ist das Modell der Werkbank
entladen und die Zustandsdatei weg. Ein selbst geladenes Modell mit zu kleinem Fenster wird gleich entladen."""
import json
from pathlib import Path

import pytest

import lmsteuerung
from lmsteuerung import Sitzung, VORGABE_URL
from modellwahl import MODELL_TURBO, MODELL_GROSS

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
HAND = MODELL_GROSS


@pytest.fixture
def lms(tmp_path, monkeypatch):
    zustand = tmp_path / "zustand.json"
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))

    class Lms:
        def setze(self, geladen=(), fenster=None):
            z = {"server": True, "geladen": list(geladen), "aufrufe": []}
            if fenster:
                z["fenster"] = fenster
            zustand.write_text(json.dumps(z))

        def geladen(self):
            return json.loads(zustand.read_text())["geladen"]

        def ladungen(self):
            return [a for a in json.loads(zustand.read_text())["aufrufe"] if a[:1] in (["load"], ["unload"])]

    eins = Lms()
    eins.setze()
    return eins


def _sitzung():
    return Sitzung(url=VORGABE_URL, lms=str(LMS), erreichbar_fn=lambda u: True)


def test_modell_bleibt_und_die_naechste_sitzung_laedt_nicht_neu(lms):
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
    assert lms.geladen() == [MODELL_TURBO]
    assert lmsteuerung.zustand_lesen() == {"geladen": [MODELL_TURBO], "verdraengt": []}
    with _sitzung() as s:
        assert s.modell(MODELL_TURBO) == 0.0
        assert MODELL_TURBO not in s.vorher
    assert lms.ladungen() == [["load", MODELL_TURBO, "--yes", "--ttl", "900"]]


def test_wechsel_entlaedt_das_eigene_der_vorigen_sitzung(lms):
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
    with _sitzung() as s:
        s.modell(MODELL_GROSS)
    assert lms.geladen() == [MODELL_GROSS]
    assert lmsteuerung.zustand_lesen() == {"geladen": [MODELL_GROSS], "verdraengt": []}


def test_nach_einem_fehler_bleibt_es_geladen(lms):
    with pytest.raises(RuntimeError):
        with _sitzung() as s:
            s.modell(MODELL_TURBO)
            raise RuntimeError("mitten drin")
    assert lms.geladen() == [MODELL_TURBO]
    assert lmsteuerung.zustand_lesen()["geladen"] == [MODELL_TURBO]


def test_verdraengtes_kommt_erst_bei_strg_c_zurueck(lms, capfd):
    lms.setze([HAND])
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
    assert lms.geladen() == [MODELL_TURBO]
    assert lmsteuerung.zustand_lesen() == {"geladen": [MODELL_TURBO], "verdraengt": [HAND]}
    with pytest.raises(KeyboardInterrupt):
        with _sitzung() as s:
            assert s.modell(MODELL_TURBO) == 0.0
            raise KeyboardInterrupt
    assert lms.geladen() == [HAND]
    assert lms.ladungen()[-2:] == [["unload", MODELL_TURBO], ["load", HAND, "--yes"]]
    assert not lmsteuerung.zustand_pfad().exists()
    assert f"[lms] wieder geladen: {HAND}" in capfd.readouterr().err


def test_abbruch_raeumt_auf_wie_strg_c(lms):
    with _sitzung() as s:
        s.modell(MODELL_TURBO)
        s.abbruch()
    assert lms.geladen() == []
    assert not lmsteuerung.zustand_pfad().exists()


def test_zu_kleines_fenster_wird_gleich_entladen(lms):
    lms.setze(fenster={MODELL_TURBO: 1024})
    with pytest.raises(lmsteuerung.LmStudioFehler, match="Fenster"):
        with _sitzung() as s:
            s.modell(MODELL_TURBO)
    assert lms.geladen() == []
    assert not lmsteuerung.zustand_pfad().exists()
