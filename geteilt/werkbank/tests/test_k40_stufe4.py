import inspect
from pathlib import Path

import pytest

import bausteine


def test_signature_stack():
    """abnahme besitzt einen Keyword-Parameter stack mit Standardwert 'python'."""
    sig = inspect.signature(bausteine.abnahme)
    assert "stack" in sig.parameters
    assert sig.parameters["stack"].default == "python"
    assert sig.parameters["frist_s"].default == bausteine.FRIST_SMOKE_S


def test_dart_pruefe_in_wurzel(monkeypatch, tmp_path):
    """stack='dart': pruefe in der Wurzel, rein=False, Befehl dart test --reporter json."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    ziele = ["lib/foo_test.dart"]

    aufrufe = []

    def fake_pruefe(w, befehl, frist_s, rein=True):
        aufrufe.append((w, befehl, frist_s, rein))
        return 0, '{"tests":[]}', 0.1

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)
    zahlen = {"gesammelt": 3, "bestanden": 1, "gescheitert": 1, "fehler": 1, "uebersprungen": 0}
    monkeypatch.setattr(bausteine, "_zähl_json", lambda t: zahlen)

    r = bausteine.abnahme(wurzel, ziele, frist_s=42, stack="dart")

    assert len(aufrufe) == 1
    w, befehl, frist, rein = aufrufe[0]
    assert w == wurzel
    assert befehl == ["dart", "test", "--reporter", "json", "lib/foo_test.dart"]
    assert frist == 42
    assert rein is False
    assert r["code"] == 0
    assert r["sammelfehler"] is False
    assert r["an_sich"] == []
    assert r["gesammelt"] == 3
    assert r["bestanden"] == 1
    assert r["gescheitert"] == 1
    assert r["fehler"] == 1
    assert r["uebersprungen"] == 0


def test_flutter_pruefe_in_wurzel(monkeypatch, tmp_path):
    """stack='flutter': pruefe in der Wurzel, rein=False, Befehl flutter test --machine."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    ziele = ["test/bar_test.dart"]

    aufrufe = []

    def fake_pruefe(w, befehl, frist_s, rein=True):
        aufrufe.append((w, befehl, frist_s, rein))
        return 1, '{"tests":[]}', 0.1

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)
    zahlen = {"gesammelt": 2, "bestanden": 0, "gescheitert": 2, "fehler": 0, "uebersprungen": 0}
    monkeypatch.setattr(bausteine, "_zähl_json", lambda t: zahlen)

    r = bausteine.abnahme(wurzel, ziele, frist_s=10, stack="flutter")

    assert len(aufrufe) == 1
    w, befehl, frist, rein = aufrufe[0]
    assert w == wurzel
    assert befehl == ["flutter", "test", "--machine", "test/bar_test.dart"]
    assert frist == 10
    assert rein is False
    assert r["code"] == 1
    assert r["sammelfehler"] is False
    assert r["an_sich"] == []
    assert r["gesammelt"] == 2
    assert r["bestanden"] == 0
    assert r["gescheitert"] == 2
    assert r["fehler"] == 0
    assert r["uebersprungen"] == 0


def test_python_default_benutzt_kopie(monkeypatch, tmp_path):
    """stack='python' (Default): pruefe läuft in einer Wegwerf-Kopie, nicht in der Wurzel."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    ziele = ["tests/test_a.py"]

    pruefe_wurzeln = []

    def fake_pruefe(w, befehl, frist_s, rein=True):
        pruefe_wurzeln.append(w)
        return 0, "", 0.1

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    r = bausteine.abnahme(wurzel, ziele)

    assert len(pruefe_wurzeln) == 1
    assert Path(pruefe_wurzeln[0]).resolve() != wurzel.resolve()
