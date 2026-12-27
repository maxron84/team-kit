import sys

import pytest

import bausteine


def test_smoke_test_python_befehl(tmp_path, monkeypatch):
    """Default (stack='python') ruft pruefe mit [sys.executable, -m, pytest, -q, tests] auf."""
    wurzel = tmp_path
    aufgerufen = {}

    def fake_pruefe(w, befehl, frist_s, rein=True):
        aufgerufen["befehl"] = befehl
        aufgerufen["frist_s"] = frist_s
        aufgerufen["rein"] = rein
        aufgerufen["wurzel"] = w
        return 0, "ok", 1.5

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    code, ausgabe, sekunden = bausteine.smoke_test(wurzel)

    assert aufgerufen["befehl"] == [sys.executable, "-m", "pytest", "-q", "tests"]
    assert aufgerufen["frist_s"] == bausteine.FRIST_SMOKE_S
    assert aufgerufen["rein"] is False
    assert code == 0
    assert ausgabe == "ok"
    assert sekunden == 1.5


def test_smoke_test_python_explicit(tmp_path, monkeypatch):
    """stack='python' explizit ergibt denselben Befehl wie der Default."""
    wurzel = tmp_path
    aufgerufen = {}

    def fake_pruefe(w, befehl, frist_s, rein=True):
        aufgerufen["befehl"] = befehl
        aufgerufen["frist_s"] = frist_s
        aufgerufen["rein"] = rein
        return 0, "", 0.0

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    bausteine.smoke_test(wurzel, stack="python")

    assert aufgerufen["befehl"] == [sys.executable, "-m", "pytest", "-q", "tests"]
    assert aufgerufen["frist_s"] == bausteine.FRIST_SMOKE_S
    assert aufgerufen["rein"] is False


def test_smoke_test_dart_befehl(tmp_path, monkeypatch):
    """stack='dart' ruft pruefe mit ['dart', 'test', '--reporter', 'json'] auf."""
    wurzel = tmp_path
    aufgerufen = {}

    def fake_pruefe(w, befehl, frist_s, rein=True):
        aufgerufen["befehl"] = befehl
        aufgerufen["frist_s"] = frist_s
        aufgerufen["rein"] = rein
        return 1, "dart-ausgabe", 2.5

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    code, ausgabe, sekunden = bausteine.smoke_test(wurzel, stack="dart")

    assert aufgerufen["befehl"] == ["dart", "test", "--reporter", "json"]
    assert aufgerufen["frist_s"] == bausteine.FRIST_SMOKE_S
    assert aufgerufen["rein"] is False
    assert code == 1
    assert ausgabe == "dart-ausgabe"
    assert sekunden == 2.5


def test_smoke_test_flutter_befehl(tmp_path, monkeypatch):
    """stack='flutter' fährt seit Welle S92 pytest über die Brücke, wie jede Sprache außer dart (Kit-BL-396)."""
    wurzel = tmp_path
    aufgerufen = {}

    def fake_pruefe(w, befehl, frist_s, rein=True):
        aufgerufen["befehl"] = befehl
        aufgerufen["frist_s"] = frist_s
        aufgerufen["rein"] = rein
        return 2, "flutter-ausgabe", 3.5

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    code, ausgabe, sekunden = bausteine.smoke_test(wurzel, stack="flutter")

    assert aufgerufen["befehl"] == [sys.executable, "-m", "pytest", "-q", "tests"]
    assert aufgerufen["frist_s"] == bausteine.FRIST_SMOKE_S
    assert aufgerufen["rein"] is False
    assert code == 2
    assert ausgabe == "flutter-ausgabe"
    assert sekunden == 3.5


def test_smoke_test_rueckgabe_dreier(tmp_path, monkeypatch):
    """Rückgabe ist ein Dreier-Tupel (Code, Ausgabe, Sekunden) für jeden Stack."""
    wurzel = tmp_path

    def fake_pruefe(w, befehl, frist_s, rein=True):
        return 0, "", 0.1

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    for stack in ("python", "dart", "flutter"):
        ergebnis = bausteine.smoke_test(wurzel, stack=stack)
        assert isinstance(ergebnis, tuple)
        assert len(ergebnis) == 3
