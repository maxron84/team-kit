"""Abnahme K7, Stufe 2 (BL-22): Je Versuch prüft `bau` nach der grünen Abnahme nur noch die Tests
der geänderten Dateien; die volle Suite läuft vor der Kette (Bestand) und nach ihr."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import bau
import bausteine
from modellwahl import MODELL_TURBO

ROT = {"code": 1, "gesammelt": 1}
GRUEN = {"code": 0, "ausgabe": "1 passed", "gesammelt": 1, "bestanden": 1, "gescheitert": 0,
         "fehler": 0, "uebersprungen": 0}


class _Halt(Exception):
    """Der Versuch ist grün bis vor den Commit gekommen."""


def _halt():
    raise _Halt


def _lauf(wurzel, aendern, neu=()):
    return SimpleNamespace(wurzel=Path(wurzel), aendern=list(aendern), neu=list(neu),
                           ziele=["tests/test_neu.py"], diff=lambda: "", fremd_bewegt=_halt,
                           modell=MODELL_TURBO, modelle=[MODELL_TURBO])


def _testdateien(wurzel, *namen):
    (Path(wurzel) / "tests").mkdir(exist_ok=True)
    for name in namen:
        (Path(wurzel) / "tests" / name).write_text("def test_x():\n    pass\n", encoding="utf-8")


@pytest.fixture
def versuch(monkeypatch):
    """Ein Versuch ohne Modell und ohne echte Testläufe; jeder Lauf über `pruefe` wird mitgeschrieben."""
    laeufe = []
    antwort = {"code": 0, "ausgabe": "1 passed"}

    def pruefe(wurzel, befehl, frist_s, rein=True):
        laeufe.append((Path(wurzel), list(befehl), frist_s, rein))
        return antwort["code"], antwort["ausgabe"], 0.1

    def voll(wurzel, stack="python"):  # Welle S98 (Kit-BL-697): einmal, erst nach der grünen Abnahme
        laeufe.append((Path(wurzel), ["voll"], None, None))
        return 0, "1 passed", 0.1

    monkeypatch.setattr(bau.lmrest, "auftrag",
                        lambda *a, **k: SimpleNamespace(text="", ausgabe_token=1, stopgrund="stop"))
    monkeypatch.setattr(bau.aenderung, "lies", lambda text: [])
    monkeypatch.setattr(bau.aenderung, "wende_an", lambda *a: None)
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda wurzel, ziele, *_, **__: dict(GRUEN))
    monkeypatch.setattr(bau.bausteine, "smoke_test", voll)
    monkeypatch.setattr(bau.bausteine, "pruefe", pruefe)
    return laeufe, antwort


def test_zuordnung_der_testdateien(tmp_path):
    _testdateien(tmp_path, "test_rechner.py", "test_alt.py")
    pfade = ["src/rechner.py", "src/ohne_test.py", "tests/test_alt.py", "lib/rechner.py", "LIESMICH.md",
             "tests/hilfe.py"]
    assert bau._tests_der_aenderung(tmp_path, pfade) == ["tests/test_rechner.py", "tests/test_alt.py"]


def test_versuch_prueft_nur_die_tests_der_geaenderten_dateien(tmp_path, versuch):
    laeufe, _ = versuch
    _testdateien(tmp_path, "test_rechner.py", "test_alt.py")
    with pytest.raises(_Halt):
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"]), bau._Versuch(1, None), "t", ROT, "u")
    # Welle S98 (Kit-BL-697): danach die volle Suite, weil test_alt.py in diesem Versuch noch nicht lief
    assert len(laeufe) == 2 and laeufe[1][1] == ["voll"]
    wurzel, befehl, frist_s, rein = laeufe[0]
    # K30: die Tests der geänderten Dateien laufen in der Wegwerf-Kopie (bausteine.kopie)
    assert wurzel != tmp_path and wurzel.name.startswith("werkbank-kopie-")
    assert befehl[:4] == [sys.executable, "-m", "pytest", "-q"]
    assert [Path(t).as_posix() for t in befehl[4:]] == ["tests/test_rechner.py"]
    assert (frist_s, rein) == (bausteine.FRIST_SMOKE_S, False)  # wie der Smoke-Test (HM-16)


def test_rot_dort_ist_ein_gescheiterter_versuch_mit_der_ausgabe(tmp_path, versuch):
    _, antwort = versuch
    antwort.update(code=1, ausgabe="FAILED tests/test_rechner.py::test_x - assert Prüfung")
    _testdateien(tmp_path, "test_rechner.py")
    v = bau._Versuch(1, None)
    with pytest.raises(bau._Gescheitert) as fehler:
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"]), v, "t", ROT, "u")
    assert str(fehler.value).startswith(
        "Versuch 1: Abnahme grün, aber die Tests der geänderten Dateien sind rot (Code 1)\n")
    assert "FAILED tests/test_rechner.py::test_x - assert Prüfung" in str(fehler.value)
    assert v.ausgabe == antwort["ausgabe"]


def test_ohne_testdatei_zur_aenderung_nur_die_volle_suite(tmp_path, versuch):
    """Bis Welle S98 lief hier nichts; dass eine Stufe einen anderen Test bricht, zeigte sich erst vor der nächsten."""
    laeufe, _ = versuch
    _testdateien(tmp_path, "test_alt.py")
    with pytest.raises(_Halt):
        bau._versuch(_lauf(tmp_path, ["src/rechner.py"], ["src/neu.py"]), bau._Versuch(1, None), "t", ROT, "u")
    assert [befehl for _, befehl, _, _ in laeufe] == [["voll"]]
