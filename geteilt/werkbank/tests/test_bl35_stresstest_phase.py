"""Abnahme K27, Stufe 16 (BL-35): phase führt je Name die Last aus: karte über kartenlast.karte mit MODELLE,
prozessor je Kern ein Rechner, speicher je Kern ein Füller, platte über last.platte, misch alles zugleich (Karte und
Platte in eigenen Fäden, Rechner und Füller je zur Hälfte); ohne Modell läuft misch ohne Karte und nennt den Fehler."""
import os
import threading

import kartenlast
import last
import lmsteuerung
import stresstest
from modellwahl import MODELL_TURBO, MODELL_GROSS

KERNE = os.cpu_count() or 2


class Sitzung:
    def __init__(self, fehler=None):
        self.geladen = []
        self.fehler = fehler

    def modell(self, schluessel):
        if self.fehler:
            raise lmsteuerung.LmStudioFehler(self.fehler)
        self.geladen.append(schluessel)
        return 0.0


def test_modelle():
    assert stresstest.MODELLE == (MODELL_TURBO, MODELL_GROSS)


def test_karte(monkeypatch):
    aufrufe = []

    def karte(url, sitzung, sekunden, modelle, halt=None):
        aufrufe.append((url, sekunden, modelle))
        return [{"modell": MODELL_TURBO}], {MODELL_TURBO: 1.0}, ["f"]

    monkeypatch.setattr(kartenlast, "karte", karte)
    e = stresstest.phase("karte", 7, Sitzung(), "http://x")
    assert aufrufe == [("http://x", 7, stresstest.MODELLE)]
    assert e["name"] == "karte" and e["anfragen"] == [{"modell": MODELL_TURBO}] and e["fehler"] == ["f"]
    assert e["meldungen"] == [] and e["platte"] is None and e["von"] <= e["bis"]


def test_prozessor_speicher_platte(monkeypatch):
    aufrufe = []

    def last_(sekunden, rechner=0, fueller=0, je_fueller=None):
        aufrufe.append((sekunden, rechner, fueller))
        return [{"art": "rechnen"}]

    monkeypatch.setattr(last, "last", last_)
    monkeypatch.setattr(last, "platte", lambda sekunden, ordner=None, groesse=None: (1.0, 2.0, []))
    assert stresstest.phase("prozessor", 3, Sitzung(), "u")["meldungen"] == [{"art": "rechnen"}]
    assert stresstest.phase("speicher", 4, Sitzung(), "u")["meldungen"] == [{"art": "rechnen"}]
    assert aufrufe == [(3, KERNE, 0), (4, 0, KERNE)]
    e = stresstest.phase("platte", 5, Sitzung(), "u")
    assert e["platte"] == (1.0, 2.0, []) and e["meldungen"] == [] and e["anfragen"] == []


def _misch(monkeypatch):
    gestartet = []

    def anfragen(url, modell, sekunden, nummer=0, halt=None):
        gestartet.append(("karte", modell, sekunden, threading.current_thread() is not threading.main_thread()))
        return [{"modell": modell}]

    def platte(sekunden, ordner=None, groesse=None):
        gestartet.append(("platte", sekunden, threading.current_thread() is not threading.main_thread()))
        return 1.0, 2.0, []

    def last_(sekunden, rechner=0, fueller=0, je_fueller=None):
        gestartet.append(("last", sekunden, rechner, fueller))
        return [{"art": "speicher"}]

    monkeypatch.setattr(kartenlast, "anfragen", anfragen)
    monkeypatch.setattr(last, "platte", platte)
    monkeypatch.setattr(last, "last", last_)
    return gestartet


def test_misch_alles_zugleich(monkeypatch):
    gestartet = _misch(monkeypatch)
    sitzung = Sitzung()
    e = stresstest.phase("misch", 6, sitzung, "u")
    assert sitzung.geladen == [MODELL_TURBO]
    assert ("karte", MODELL_TURBO, 6, True) in gestartet and ("platte", 6, True) in gestartet
    assert ("last", 6, KERNE // 2, KERNE - KERNE // 2) in gestartet
    assert e["anfragen"] == [{"modell": MODELL_TURBO}] and e["platte"] == (1.0, 2.0, [])
    assert e["meldungen"] == [{"art": "speicher"}] and e["fehler"] == []


def test_misch_ohne_modell(monkeypatch):
    gestartet = _misch(monkeypatch)
    e = stresstest.phase("misch", 6, Sitzung("kein Modell"), "u")
    assert e["fehler"] == [f"{MODELL_TURBO}: kein Modell"] and e["anfragen"] == []
    assert [g[0] for g in gestartet if g[0] == "karte"] == []
    assert e["platte"] == (1.0, 2.0, []) and e["meldungen"] == [{"art": "speicher"}]
