"""Abnahme K24, Stufe 1 (BL-25): sweep.suche fragt mit dem Rest des Fensters als Grenze; ist die Antwort leer oder
abgeschnitten, folgt ein zweiter Versuch mit kurzer Denkstufe, sonst keiner. Das Modell ist eine Attrappe."""
from types import SimpleNamespace

import pytest

import bauauftrag
import lmrest
import lmsteuerung
import sweep
from modellwahl import MODELL_TURBO, MODELL_GROSS

TEXT = "Prüfe die Naht. " * 200


def _erg(text):
    return SimpleNamespace(text=text, einlesen_s=1.0, erzeugen_s=2.0, prompt_token=10, ausgabe_token=5,
                           denk_token=3, stopgrund="stop")


def _modell(monkeypatch, antworten):
    aufrufe = []

    def auftrag(url, modell, text, max_tokens=None, denkstufe=None, **_):
        aufrufe.append((modell, max_tokens, denkstufe))
        antwort = antworten[len(aufrufe) - 1]
        if isinstance(antwort, BaseException):
            raise antwort
        return antwort
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    return aufrufe


@pytest.mark.parametrize("modell", [MODELL_TURBO, MODELL_GROSS])
def test_grenze_ist_der_rest_des_fensters(monkeypatch, modell):
    aufrufe = _modell(monkeypatch, [_erg("KEIN FUND")])
    versuche = sweep.suche("http://x", modell, TEXT)
    grenze = lmsteuerung.FENSTER[modell] - bauauftrag.schaetze(TEXT)
    assert aufrufe == [(modell, grenze, "medium")]
    assert grenze > bauauftrag.AUSGABE_TOKEN
    assert [(e.text, g) for e, g, _ in versuche] == [("KEIN FUND", "")]


@pytest.mark.parametrize("grund", ["leere Antwort", "Antwort abgeschnitten (finish_reason length bei max_tokens 9)"])
def test_leer_oder_abgeschnitten_zweiter_versuch_kurz(monkeypatch, grund):
    erste = lmrest.AntwortUnbrauchbar(grund, ergebnis=_erg(""))
    aufrufe = _modell(monkeypatch, [erste, _erg("KEIN FUND")])
    versuche = sweep.suche("http://x", MODELL_TURBO, TEXT)
    grenze = lmsteuerung.FENSTER[MODELL_TURBO] - bauauftrag.schaetze(TEXT)
    assert aufrufe == [(MODELL_TURBO, grenze, "medium"), (MODELL_TURBO, grenze, "low")]
    assert versuche[0][0] is erste.ergebnis and versuche[0][1] == f"Antwort unbrauchbar: {grund}"
    assert (versuche[1][0].text, versuche[1][1]) == ("KEIN FUND", "")


def test_zweimal_leer_bleibt_bei_zwei(monkeypatch):
    aufrufe = _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg("")),
                                    lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg(""))])
    versuche = sweep.suche("http://x", MODELL_TURBO, TEXT)
    assert len(aufrufe) == 2
    assert [g for _, g, _ in versuche] == ["Antwort unbrauchbar: leere Antwort"] * 2


def test_ohne_ergebnis_kein_zweiter_versuch(monkeypatch):
    aufrufe = _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("LM Studio antwortet mit HTTP 500: kaputt")])
    versuche = sweep.suche("http://x", MODELL_TURBO, TEXT)
    assert len(aufrufe) == 1
    assert versuche == [(None, "Antwort unbrauchbar: LM Studio antwortet mit HTTP 500: kaputt", versuche[0][2])]


def test_server_weg_geht_durch(monkeypatch):
    _modell(monkeypatch, [lmrest.ServerNichtErreichbar("Server nicht erreichbar: http://x")])
    with pytest.raises(lmrest.ServerNichtErreichbar):
        sweep.suche("http://x", MODELL_TURBO, TEXT)


def test_sekunden_je_versuch(monkeypatch):
    _modell(monkeypatch, [_erg("KEIN FUND")])
    (_, _, sekunden), = sweep.suche("http://x", MODELL_TURBO, TEXT)
    assert isinstance(sekunden, float) and sekunden >= 0
