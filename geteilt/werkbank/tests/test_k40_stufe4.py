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


def test_flutter_benutzt_kopie_und_pytest(monkeypatch, tmp_path):
    """stack='flutter' seit Welle S92 (Kit-BL-396): pytest in einer Wegwerf-Kopie, die Zahlen aus dem Bericht."""
    wurzel = tmp_path / "repo"
    (wurzel / "tests").mkdir(parents=True)
    (wurzel / "tests" / "test_bar.py").write_text("def test_gut():\n    pass\n\n\ndef test_rot():\n    assert 1 == 2\n",
                                                  encoding="utf-8")
    echt, aufrufe = bausteine.pruefe, []

    def fake_pruefe(w, befehl, frist_s, *rest, **kw):
        aufrufe.append((w, befehl, frist_s))
        return echt(w, befehl, frist_s, *rest, **kw)

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)
    monkeypatch.setattr(bausteine, "_zähl_json", lambda t: pytest.fail("flutter liest kein JSON mehr"))

    r = bausteine.abnahme(wurzel, ["tests/test_bar.py"], frist_s=60, stack="flutter")

    (w, befehl, frist), = aufrufe
    assert w != wurzel and befehl[1:3] == ["-m", "pytest"] and befehl[-1] == "tests/test_bar.py" and frist == 60
    assert (r["code"], r["gesammelt"], r["bestanden"], r["gescheitert"]) == (1, 2, 1, 1)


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
