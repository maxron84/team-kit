"""Abnahme K25, Stufe 1 (BL-34): max_tokens ist der ganze Rest des Fensters, auch über AUSGABE_TOKEN; GRENZE bleibt
das Fenster minus AUSGABE_TOKEN. Gegenprobe: ein anderes Fenster verschiebt die Antwortlänge mit."""
import bauauftrag
from lmsteuerung import FENSTER
from modellwahl import MODELL_TURBO, MODELL_GROSS


def test_kleiner_auftrag_bekommt_den_ganzen_rest():
    text = "a" * 3000
    assert bauauftrag.max_tokens(text) == FENSTER[MODELL_TURBO] - 1000
    assert bauauftrag.max_tokens(text, MODELL_GROSS) == FENSTER[MODELL_GROSS] - 1000
    assert bauauftrag.max_tokens(text) > bauauftrag.AUSGABE_TOKEN


def test_an_der_grenze_bleibt_ausgabe_token():
    text = "a" * (3 * bauauftrag.GRENZE[MODELL_TURBO])
    assert bauauftrag.max_tokens(text) == bauauftrag.AUSGABE_TOKEN
    assert bauauftrag.GRENZE[MODELL_TURBO] == FENSTER[MODELL_TURBO] - bauauftrag.AUSGABE_TOKEN


def test_gegenprobe_anderes_fenster(monkeypatch):
    text = "a" * 3000
    for fenster in (20000, 90000):
        monkeypatch.setitem(bauauftrag.FENSTER, MODELL_TURBO, fenster)
        assert bauauftrag.max_tokens(text) == fenster - 1000
