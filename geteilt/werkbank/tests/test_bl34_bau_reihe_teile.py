"""Abnahme K25, Stufe 9 (BL-34): Nach zwei leeren oder abgeschnittenen Antworten in Folge geht der nächste Versuch in
Teilen, wenn der Auftrag zwei oder mehr funktion-Zeilen nennt (höchstens TEILE Gruppen), auch vor der Regel, die nach
dem dritten Versuch bei gleichem Fehler endet; die Teile bleiben für die übrigen Versuche. Ohne zwei funktion-Zeilen
wie bisher. _versuch als Attrappe."""
from types import SimpleNamespace

import pytest

import bau
from modellwahl import MODELL_TURBO


def _lauf(funktionen):
    return SimpleNamespace(versuche=[], laden_s=0.5, modell=MODELL_TURBO, modelle=[MODELL_TURBO],
                           neu_beginnen=lambda: None, auftrag=SimpleNamespace(funktionen=funktionen))


def _attrappe(monkeypatch, ausgaenge):
    gesehen = []

    def versuch(lauf, v, text, rot, url):
        gesehen.append((v.nummer, v.denksteufe, v.teile))
        art = ausgaenge[v.nummer - 1]
        if art == "leer":
            v.messung = SimpleNamespace(text="")
            raise bau._Gescheitert(f"Versuch {v.nummer}: Antwort unbrauchbar: leere Antwort")
        if art == "rot":
            raise bau._Gescheitert(f"Versuch {v.nummer}: Abnahme bleibt rot (Code 1)\nE   assert {v.nummer}")
        return bau.EXIT_OK
    monkeypatch.setattr(bau, "_versuch", versuch)
    return gesehen


def test_zweimal_leer_dann_in_teilen(monkeypatch):
    gesehen = _attrappe(monkeypatch, ["leer", "leer", "rot", "ok"])
    assert bau._reihe(_lauf(["a", "b", "c"]), "t", {"code": 1}, "u", None) == bau.EXIT_OK
    teile = [["a"], ["b"], ["c"]]
    assert gesehen == [(1, "medium", None), (2, "low", None), (3, "low", teile), (4, "medium", teile)]


def test_teile_vor_der_regel_nach_dem_dritten(monkeypatch):
    gesehen = _attrappe(monkeypatch, ["rot", "leer", "leer", "ok"])
    assert bau._reihe(_lauf(["a", "b"]), "t", {"code": 1}, "u", None) == bau.EXIT_OK
    assert [t for _, _, t in gesehen] == [None, None, None, [["a"], ["b"]]]


def test_hoechstens_teile_gruppen_mit_gegenprobe(monkeypatch):
    gesehen = _attrappe(monkeypatch, ["leer", "leer", "ok"])
    bau._reihe(_lauf(["a", "b", "c", "d", "e"]), "t", {"code": 1}, "u", None)
    assert gesehen[2][2] == [["a", "b"], ["c"], ["d"], ["e"]]
    monkeypatch.setattr(bau.teile, "TEILE", 2)
    gesehen.clear()
    bau._reihe(_lauf(["a", "b", "c", "d", "e"]), "t", {"code": 1}, "u", None)
    assert gesehen[2][2] == [["a", "b", "c"], ["d", "e"]]


@pytest.mark.parametrize("funktionen", [[], ["a"]])
def test_ohne_zwei_funktionen_wie_bisher(monkeypatch, funktionen):
    gesehen = _attrappe(monkeypatch, ["leer", "leer", "leer", "ok"])
    with pytest.raises(bau.Uebergabe):
        bau._reihe(_lauf(funktionen), "t", {"code": 1}, "u", None)
    assert [t for _, _, t in gesehen] == [None, None, None]


def test_nicht_in_folge_keine_teile(monkeypatch):
    gesehen = _attrappe(monkeypatch, ["leer", "rot", "leer", "ok"])
    with pytest.raises(bau.Uebergabe):
        bau._reihe(_lauf(["a", "b"]), "t", {"code": 1}, "u", None)
    assert [t for _, _, t in gesehen] == [None, None, None]
