from pathlib import Path
from unittest.mock import patch

import bausteine
import bau
import bauauftrag


class _FakeAuftrag:
    def __init__(self):
        self.abnahme = []
        self.aendern = []
        self.lesen = []
        self.neu = []
        self.plan = "plans/test.md"
        self.stufe = 1
        self.titel = "Test"


class _FakeLauf:
    def __init__(self, wurzel, auftrag, stack=None):
        self.wurzel = Path(wurzel)
        self.auftrag = auftrag
        self.ziele = []
        self.aendern = []
        self.neu = []
        self.entfernt = False
        self.modell = bau.MODELL_TURBO
        self.modelle = []
        self.text = None
        self.bestand_s = 0.0
        self.rot_s = 0.0
        self.laden_s = None
        self.fest = None
        if stack is not None:
            self.stack = stack

    def festhalten(self):
        pass

    def zurueck(self):
        pass


def _rot(code, gesammelt):
    return {
        "code": code,
        "ausgabe": "test output",
        "sammelfehler": False,
        "gesammelt": gesammelt,
        "bestanden": 0,
        "gescheitert": gesammelt,
        "fehler": 0,
        "uebersprungen": 0,
        "an_sich": True,
    }


def _grenze():
    return {bau.MODELL_TURBO: 99999, bau.MODELL_GROSS: 999999}


def _ausfuehren(git_repo, stack=None, rot_code=1, rot_gesammelt=5):
    auftrag = _FakeAuftrag()
    lauf = _FakeLauf(git_repo, auftrag, stack=stack)
    rot_ergebnis = _rot(rot_code, rot_gesammelt)

    with patch("bausteine.smoke_test", return_value=(0, "", 0.0)) as smoke, \
         patch("bausteine.abnahme", return_value=rot_ergebnis) as abnahme, \
         patch("bauauftrag.baue", return_value="test"), \
         patch("bauauftrag.modell_fuer", return_value=bau.MODELL_TURBO), \
         patch("bauauftrag.passt", return_value=True), \
         patch("bauauftrag.schaetze", return_value=100), \
         patch("bauauftrag.GRENZE", _grenze()):
        try:
            ergebnis = bau._ablauf(git_repo, auftrag, lauf, trocken=True)
            fehler = None
        except Exception as e:
            ergebnis = None
            fehler = e
    return smoke, abnahme, ergebnis, fehler


def test_stack_wird_an_smoke_test_gegeben(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="dart", rot_code=0)
    assert fehler is not None
    assert smoke.call_args.kwargs.get("stack") == "dart"


def test_stack_wird_an_abnahme_gegeben(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="flutter", rot_code=0)
    assert fehler is not None
    assert abnahme.call_args.kwargs.get("stack") == "flutter"


def test_standard_stack_python(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack=None, rot_code=0)
    assert fehler is not None
    assert smoke.call_args.kwargs.get("stack") == "python"
    assert abnahme.call_args.kwargs.get("stack") == "python"


def test_dart_code_null_abgelehnt(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="dart", rot_code=0)
    assert isinstance(fehler, bau.Ablehnung)
    assert "Abnahmetests ohne Änderung grün" in str(fehler)


def test_dart_gesammelt_null_abgelehnt(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="dart", rot_code=1, rot_gesammelt=0)
    assert isinstance(fehler, bau.Ablehnung)
    assert "keine Tests gesammelt" in str(fehler)


def test_flutter_gesammelt_null_abgelehnt(git_repo):
    # Welle S92 (Kit-BL-396): Flutter fährt pytest, und das meldet „nichts gesammelt“ mit Code 5
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="flutter", rot_code=5, rot_gesammelt=0)
    assert isinstance(fehler, bau.Ablehnung)
    assert "keine Tests gesammelt" in str(fehler)


def test_dart_code_drei_gesammelt_groesser_null_kein_fehler(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="dart", rot_code=3, rot_gesammelt=5)
    assert fehler is None
    assert ergebnis == bau.EXIT_OK


def test_dart_code_fuenf_gesammelt_groesser_null_kein_fehler(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="dart", rot_code=5, rot_gesammelt=5)
    assert fehler is None
    assert ergebnis == bau.EXIT_OK


def test_python_code_fuenf_abgelehnt(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="python", rot_code=5, rot_gesammelt=5)
    assert isinstance(fehler, bau.Ablehnung)
    assert "keine Tests gesammelt" in str(fehler)


def test_python_code_drei_abgelehnt(git_repo):
    smoke, abnahme, ergebnis, fehler = _ausfuehren(git_repo, stack="python", rot_code=3, rot_gesammelt=5)
    assert isinstance(fehler, bau.Ablehnung)
    assert "Abnahmetests enden mit Code" in str(fehler)
