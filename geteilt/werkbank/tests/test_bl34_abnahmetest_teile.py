"""Abnahme K25, Stufe 15 (BL-34): Der Testschreiber fragt nach einer leeren oder abgeschnittenen Antwort mit Denkstufe
low (nach einem Fehler ohne Ergebnis wieder medium); nach zweien in Folge mit teile je Teil einmal, mit dem Text des
Teils am Ende, und die Tests werden eine Datei. Bleibt ein Teil unbrauchbar: zu_lang. Ohne teile wie bisher. Modell
als Attrappe."""
from types import SimpleNamespace

import abnahmetest
import lmrest
from modellwahl import MODELL_TURBO

GUT_A = "def test_a():\n    assert True\n"
GUT_B = "def test_b():\n    assert True\n"
TEILE = ["\nTEIL 1\n", "\nTEIL 2\n"]


def _erg(text):
    return SimpleNamespace(text=text, prompt_token=10, ausgabe_token=5, denk_token=2, einlesen_s=1.0, erzeugen_s=1.0)


def _leer():
    return lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=_erg(""))


def _modell(monkeypatch, antworten):
    anfragen = []

    def auftrag(url, modell, text, max_tokens=None, denkstufe=None, **_):
        anfragen.append((text, denkstufe))
        antwort = antworten[len(anfragen) - 1]
        if isinstance(antwort, BaseException):
            raise antwort
        return antwort
    monkeypatch.setattr(abnahmetest.lmrest, "auftrag", auftrag)
    return anfragen


def test_nach_leerer_antwort_low(monkeypatch):
    anfragen = _modell(monkeypatch, [_leer(), _erg(GUT_A)])
    erg = abnahmetest.test_schreiben("u", MODELL_TURBO, "ANFRAGE")
    assert erg["text"] == GUT_A and erg["versuche"] == 2
    assert [d for _, d in anfragen] == ["medium", "low"]


def test_nach_fehler_ohne_ergebnis_medium(monkeypatch):
    anfragen = _modell(monkeypatch, [lmrest.AntwortUnbrauchbar("LM Studio antwortet mit HTTP 500: x"), _erg(GUT_A)])
    abnahmetest.test_schreiben("u", MODELL_TURBO, "ANFRAGE")
    assert [d for _, d in anfragen] == ["medium", "medium"]


def test_zweimal_leer_dann_in_teilen(monkeypatch):
    anfragen = _modell(monkeypatch, [_leer(), _leer(), _erg(GUT_A), _erg(GUT_B)])
    erg = abnahmetest.test_schreiben("u", MODELL_TURBO, "ANFRAGE", teile=TEILE)
    assert erg["text"] == abnahmetest.tests_zusammen([GUT_A, GUT_B]).strip() + "\n"
    assert erg["versuche"] == 3 and erg["prompt_token"] == 40 and "zu_lang" not in erg
    assert [d for _, d in anfragen] == ["medium", "low", "low", "low"]
    assert anfragen[2][0].endswith("\nTEIL 1\n") and anfragen[3][0].endswith("\nTEIL 2\n")


def test_teil_leer_ist_zu_lang(monkeypatch):
    _modell(monkeypatch, [_leer(), _leer(), _erg(GUT_A), _leer()])
    erg = abnahmetest.test_schreiben("u", MODELL_TURBO, "ANFRAGE", teile=TEILE)
    assert erg["text"] is None and erg["zu_lang"] is True and erg["fehler"] == ["Antwort unbrauchbar, auch in Teilen"]


def test_ohne_teile_drei_versuche_wie_bisher(monkeypatch):
    anfragen = _modell(monkeypatch, [_leer(), _leer(), _leer()])
    erg = abnahmetest.test_schreiben("u", MODELL_TURBO, "ANFRAGE")
    assert erg["text"] is None and erg["fehler"] == ["Antwort unbrauchbar"] and len(anfragen) == 3
    assert "zu_lang" not in erg and erg["prompt_token"] == 30
