"""Abnahme K25, Stufe 6 (BL-34): Ein Versuch mit Teilen fragt je Gruppe einmal, mit TEIL am Ende des Auftrags; die
Antworten hintereinander sind seine Antwort, Token summiert. Bleibt ein Teil leer oder abgeschnitten: ZuLang (Exit
7) mit Teil und Grund. Modell als Attrappe."""
from types import SimpleNamespace

import pytest

import bau
import lmrest
from modellwahl import MODELL_TURBO

LAUF = SimpleNamespace(modell=MODELL_TURBO)


def _erg(text):
    return SimpleNamespace(text=text, prompt_token=10, ausgabe_token=5, denk_token=2, einlesen_s=1.0, erzeugen_s=2.0,
                           usd=0.0)


def _modell(monkeypatch, antworten):
    anfragen = []

    def auftrag(url, modell, text, max_tokens=None, denkstufe=None, **_):
        anfragen.append((text, denkstufe))
        antwort = antworten[len(anfragen) - 1]
        if isinstance(antwort, BaseException):
            raise antwort
        return antwort
    monkeypatch.setattr(bau.lmrest, "auftrag", auftrag)
    return anfragen


def _v(teile):
    v = bau._Versuch(3, None)
    v.denksteufe = "low"
    v.teile = teile
    return v


def test_je_gruppe_ein_auftrag(monkeypatch):
    anfragen = _modell(monkeypatch, [_erg("A"), _erg("B")])
    erg = bau._teile(LAUF, _v([["f"], ["g", "h"]]), "AUFGABE", "u")
    assert erg.text == "A\n\nB" and (erg.prompt_token, erg.ausgabe_token, erg.denk_token) == (20, 10, 4)
    assert [d for _, d in anfragen] == ["low", "low"]
    assert anfragen[0][0] == "AUFGABE" + bau.TEIL.format(k=1, n=2, namen="f", rest="g, h")
    assert anfragen[1][0] == "AUFGABE" + bau.TEIL.format(k=2, n=2, namen="g, h", rest="f")


def test_teil_leer_ist_zu_lang(monkeypatch):
    leer = lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg(""))
    _modell(monkeypatch, [_erg("A"), leer])
    v = _v([["f"], ["g"]])
    with pytest.raises(bau.ZuLang) as fehler:
        bau._teile(LAUF, v, "AUFGABE", "u")
    assert "Teil 2 von 2 (g)" in str(fehler.value) and "leere Antwort" in str(fehler.value)
    assert v.messung is leer.ergebnis and bau.EXIT_ZU_LANG == 7


def test_versuch_mit_teilen_nimmt_die_teile(monkeypatch):
    anfragen = _modell(monkeypatch, [_erg("kein Block")] * 2)
    lauf = SimpleNamespace(wurzel=None, modell=MODELL_TURBO, aendern=[], neu=[])
    with pytest.raises(bau._Gescheitert, match="kein Änderungsblock"):
        bau._versuch(lauf, _v([["f"], ["g"]]), "AUFGABE", {"code": 1}, "u")
    assert len(anfragen) == 2
