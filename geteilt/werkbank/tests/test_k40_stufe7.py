"""Stufe 7: _versuch liest getattr(lauf, "stack", "python") und übergibt es an bausteine.abnahme.
Die Schwellen-Meldungen gelten für dart und flutter wie für Python mit denselben Texten."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

import bau


class _Auftrag:
    def __init__(self):
        self.funktionen = []


class _Stand:
    def __init__(self):
        self.vorher = {}


class _Lauf:
    def __init__(self, stack=None):
        self.wurzel = Path("/tmp/wurzel")
        self.anbieter = None
        self.modell = "test-modell"
        self.aendern = []
        self.neu = []
        self.ziele = ["tests/test_x.py"]
        self.auftrag = _Auftrag()
        self.stand = _Stand()
        self.eigener_kopf = None
        self.versuche = []
        self.laden_s = 0.0
        self.modelle = ["test-modell"]
        if stack is not None:
            self.stack = stack

    def diff(self):
        return ""

    def fremd_bewegt(self):
        return False


def _versuch_aufrufen(stack_val, abnahme_dict, rot_dict=None):
    """Führt _versuch aus und liefert (stack_an_abnahme, meldung)."""
    if rot_dict is None:
        rot_dict = {"code": 1, "gesammelt": 3, "ausgabe": "rot-ausgabe"}

    lauf = _Lauf(stack=stack_val)
    v = bau._Versuch(1, 0.0)
    v.denksteufe = "medium"
    v.teile = None
    text = "Hallo"
    url = "http://localhost:9"

    ergebnis_m = MagicMock()
    ergebnis_m.text = ""
    ergebnis_m.ausgabe_token = 10
    ergebnis_m.stopgrund = "stop"

    captured = {}

    def fake_abnahme(wurzel, ziele, stack=None):
        captured["stack"] = stack
        return abnahme_dict

    with patch("bau.bauauftrag.max_tokens", return_value=100), \
         patch("bau.bauauftrag.schaetze", return_value=50), \
         patch("bau.lmrest.auftrag", return_value=ergebnis_m), \
         patch("bau.aenderung.lies", return_value=[]), \
         patch("bau.aenderung.wende_an"), \
         patch("bau.bausteine.abnahme", side_effect=fake_abnahme):
        try:
            bau._versuch(lauf, v, text, rot_dict, url)
            meldung = "ok"
        except bau._Gescheitert as e:
            meldung = str(e)
        except Exception as e:
            meldung = f"{type(e).__name__}: {e}"

    return captured.get("stack"), meldung


def test_stack_dart_wird_an_abnahme_uebergeben():
    stack, _ = _versuch_aufrufen(
        "dart",
        {"code": 1, "ausgabe": "x", "uebersprungen": 0, "bestanden": 0,
         "gesammelt": 0, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": False},
    )
    assert stack == "dart"


def test_stack_flutter_wird_an_abnahme_uebergeben():
    stack, _ = _versuch_aufrufen(
        "flutter",
        {"code": 1, "ausgabe": "x", "uebersprungen": 0, "bestanden": 0,
         "gesammelt": 0, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": False},
    )
    assert stack == "flutter"


def test_stack_python_wird_an_abnahme_uebergeben():
    stack, _ = _versuch_aufrufen(
        "python",
        {"code": 1, "ausgabe": "x", "uebersprungen": 0, "bestanden": 0,
         "gesammelt": 0, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": False},
    )
    assert stack == "python"


def test_stack_default_python_wenn_attribut_fehlt():
    stack, _ = _versuch_aufrufen(
        None,
        {"code": 1, "ausgabe": "x", "uebersprungen": 0, "bestanden": 0,
         "gesammelt": 0, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": False},
    )
    assert stack == "python"


def test_meldung_rot_identisch_fuer_dart_und_python():
    daten = {"code": 1, "ausgabe": "Testfehler", "uebersprungen": 0, "bestanden": 0,
             "gesammelt": 0, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": False}
    _, m_dart = _versuch_aufrufen("dart", daten)
    _, m_python = _versuch_aufrufen("python", dict(daten))
    assert m_dart == m_python
    assert "Abnahme bleibt rot" in m_dart


def test_meldung_rot_identisch_fuer_flutter_und_python():
    daten = {"code": 1, "ausgabe": "Testfehler", "uebersprungen": 0, "bestanden": 0,
             "gesammelt": 0, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": False}
    _, m_flutter = _versuch_aufrufen("flutter", daten)
    _, m_python = _versuch_aufrufen("python", dict(daten))
    assert m_flutter == m_python
    assert "Abnahme bleibt rot" in m_flutter


def test_meldung_uebersprungen_identisch_fuer_dart_und_python():
    daten = {"code": 0, "ausgabe": "", "uebersprungen": 2, "bestanden": 1,
             "gesammelt": 3, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": True}
    _, m_dart = _versuch_aufrufen("dart", daten)
    _, m_python = _versuch_aufrufen("python", dict(daten))
    assert m_dart == m_python
    assert "übersprungen" in m_dart


def test_meldung_uebersprungen_identisch_fuer_flutter_und_python():
    daten = {"code": 0, "ausgabe": "", "uebersprungen": 2, "bestanden": 1,
             "gesammelt": 3, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": True}
    _, m_flutter = _versuch_aufrufen("flutter", daten)
    _, m_python = _versuch_aufrufen("python", dict(daten))
    assert m_flutter == m_python
    assert "übersprungen" in m_flutter


def test_meldung_kein_bestanden_identisch_fuer_dart_und_python():
    daten = {"code": 0, "ausgabe": "", "uebersprungen": 0, "bestanden": 0,
             "gesammelt": 3, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": True}
    _, m_dart = _versuch_aufrufen("dart", daten)
    _, m_python = _versuch_aufrufen("python", dict(daten))
    assert m_dart == m_python
    assert "kein Test bestanden" in m_dart


def test_meldung_kein_bestanden_identisch_fuer_flutter_und_python():
    daten = {"code": 0, "ausgabe": "", "uebersprungen": 0, "bestanden": 0,
             "gesammelt": 3, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": True}
    _, m_flutter = _versuch_aufrufen("flutter", daten)
    _, m_python = _versuch_aufrufen("python", dict(daten))
    assert m_flutter == m_python
    assert "kein Test bestanden" in m_flutter


def test_meldung_ungleich_gesammelt_identisch_fuer_dart_und_python():
    rot = {"code": 1, "gesammelt": 5, "ausgabe": "rot"}
    daten = {"code": 0, "ausgabe": "", "uebersprungen": 0, "bestanden": 1,
             "gesammelt": 3, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": True}
    _, m_dart = _versuch_aufrufen("dart", daten, rot_dict=dict(rot))
    _, m_python = _versuch_aufrufen("python", dict(daten), rot_dict=dict(rot))
    assert m_dart == m_python
    assert "Abnahme sammelt 3 Tests" in m_dart
    assert "Rot-Lauf sammelte 5" in m_dart


def test_meldung_ungleich_gesammelt_identisch_fuer_flutter_und_python():
    rot = {"code": 1, "gesammelt": 5, "ausgabe": "rot"}
    daten = {"code": 0, "ausgabe": "", "uebersprungen": 0, "bestanden": 1,
             "gesammelt": 3, "sammelfehler": False, "gescheitert": 0, "fehler": 0, "an_sich": True}
    _, m_flutter = _versuch_aufrufen("flutter", daten, rot_dict=dict(rot))
    _, m_python = _versuch_aufrufen("python", dict(daten), rot_dict=dict(rot))
    assert m_flutter == m_python
    assert "Abnahme sammelt 3 Tests" in m_flutter
    assert "Rot-Lauf sammelte 5" in m_flutter
