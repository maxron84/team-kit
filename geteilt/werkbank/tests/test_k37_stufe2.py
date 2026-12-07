import pytest

import bauauftrag
import planer


def test_uebersicht_grenze_true_wenn_token_zahl_groesser(monkeypatch):
    """_uebersicht_grenze liefert True, wenn die Token-Zahl mehr als GRENZE_UEBERSICHT_TOKEN ist."""
    grenze = planer.GRENZE_UEBERSICHT_TOKEN
    monkeypatch.setattr(planer, "_uebersicht_flach", lambda wurzel: "flache uebersicht")
    monkeypatch.setattr(bauauftrag, "schaetze", lambda text: grenze + 1)
    assert planer._uebersicht_grenze("/irgendein/wurzel") is True


def test_uebersicht_grenze_false_wenn_token_zahl_gleich(monkeypatch):
    """_uebersicht_grenze liefert False, wenn die Token-Zahl gleich GRENZE_UEBERSICHT_TOKEN ist."""
    grenze = planer.GRENZE_UEBERSICHT_TOKEN
    monkeypatch.setattr(planer, "_uebersicht_flach", lambda wurzel: "flache uebersicht")
    monkeypatch.setattr(bauauftrag, "schaetze", lambda text: grenze)
    assert planer._uebersicht_grenze("/irgendein/wurzel") is False


def test_uebersicht_grenze_false_wenn_token_zahl_kleiner(monkeypatch):
    """_uebersicht_grenze liefert False, wenn die Token-Zahl weniger als GRENZE_UEBERSICHT_TOKEN ist."""
    grenze = planer.GRENZE_UEBERSICHT_TOKEN
    monkeypatch.setattr(planer, "_uebersicht_flach", lambda wurzel: "flache uebersicht")
    monkeypatch.setattr(bauauftrag, "schaetze", lambda text: grenze - 1)
    assert planer._uebersicht_grenze("/irgendein/wurzel") is False


def test_uebersicht_grenze_ruft_uebersicht_flach_mit_wurzel_auf(monkeypatch):
    """_uebersicht_grenze ruft _uebersicht_flach(wurzel) auf und übergibt wurzel unverändert."""
    aufgerufen = []

    def _fake_flach(wurzel):
        aufgerufen.append(wurzel)
        return "test"

    monkeypatch.setattr(planer, "_uebersicht_flach", _fake_flach)
    monkeypatch.setattr(bauauftrag, "schaetze", lambda text: 0)
    planer._uebersicht_grenze("/meine/wurzel")
    assert aufgerufen == ["/meine/wurzel"]


def test_uebersicht_grenze_ruft_bauauftrag_schaetze_mit_flachem_text_auf(monkeypatch):
    """_uebersicht_grenze ruft bauauftrag.schaetze mit dem Ergebnis von _uebersicht_flach auf."""
    aufgerufen = []

    def _fake_schaetze(text):
        aufgerufen.append(text)
        return 0

    monkeypatch.setattr(planer, "_uebersicht_flach", lambda wurzel: "flacher text")
    monkeypatch.setattr(bauauftrag, "schaetze", _fake_schaetze)
    planer._uebersicht_grenze("/meine/wurzel")
    assert aufgerufen == ["flacher text"]
