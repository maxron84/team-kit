"""Reproducer HM-236: Dart-Rot-Lauf mit Ladefehler (fehlende lib/neu.dart) wird als Sammelfehler behandelt."""

import subprocess
from pathlib import Path

import pytest

import aenderung
import bau
import bausteine
import bauauftrag
import lmrest
import lmsteuerung
import wege


# Echte JSON-Ausgabe von dart test --reporter json (Dart 3.14.0) bei fehlender lib/neu.dart
_JSON_LADEFEHLER = (
    '{"test":{"id":1,"name":"loading test/neu_test.dart"},"type":"testStart"}\n'
    '{"testID":1,"result":"error","skipped":false,"hidden":false,"type":"testDone","time":111}\n'
    '{"success":false,"type":"done","time":112}\n'
)

_JSON_3_PASSEN = (
    '{"test":{"id":1,"name":"adds one"},"type":"testStart"}\n'
    '{"testID":1,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":100}\n'
    '{"test":{"id":2,"name":"handles zero"},"type":"testStart"}\n'
    '{"testID":2,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":101}\n'
    '{"test":{"id":3,"name":"handles negative"},"type":"testStart"}\n'
    '{"testID":3,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":102}\n'
    '{"success":true,"type":"done","time":103}\n'
)

_JSON_3_LADEFEHLER = (
    '{"test":{"id":1,"name":"loading test/a_test.dart"},"type":"testStart"}\n'
    '{"testID":1,"result":"error","skipped":false,"hidden":false,"type":"testDone","time":100}\n'
    '{"test":{"id":2,"name":"loading test/b_test.dart"},"type":"testStart"}\n'
    '{"testID":2,"result":"error","skipped":false,"hidden":false,"type":"testDone","time":101}\n'
    '{"test":{"id":3,"name":"loading test/c_test.dart"},"type":"testStart"}\n'
    '{"testID":3,"result":"error","skipped":false,"hidden":false,"type":"testDone","time":102}\n'
    '{"success":false,"type":"done","time":103}\n'
)

_JSON_2_PASSEN = (
    '{"test":{"id":1,"name":"test one"},"type":"testStart"}\n'
    '{"testID":1,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":50}\n'
    '{"test":{"id":2,"name":"test two"},"type":"testStart"}\n'
    '{"testID":2,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":51}\n'
    '{"success":true,"type":"done","time":52}\n'
)


def test_abnahme_dart_ladefehler_sammelfehler(monkeypatch, tmp_path):
    """abnahme mit stack='dart': ein Ladefehler in der JSON-Ausgabe setzt sammelfehler auf True."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    ziele = ["test/neu_test.dart"]

    def fake_pruefe(w, befehl, frist_s, rein=True):
        return 1, _JSON_LADEFEHLER, 0.1

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    r = bausteine.abnahme(wurzel, ziele, stack="dart")
    assert r["sammelfehler"] is True


def test_bau_dart_ladefehler_bestaht(git_repo, monkeypatch):
    """baue_stufe: Dart-Rot-Lauf mit Ladefehler (1 Test gesammelt) und nach dem Bau 3 Tests bestanden
    — der Versuch besteht, Exit 0."""
    wurzel = git_repo

    # Dart-Projekt aufbauen
    (wurzel / "pubspec.yaml").write_text("name: test\n")
    (wurzel / "plans").mkdir()
    (wurzel / "plans" / "test_neu_test.dart").write_text(
        "import 'package:test/test.dart';\n"
        "import 'package:myapp/neu.dart';\n"
        "void main() {\n"
        "  test('adds one', () { expect(neu(1), 2); });\n"
        "  test('handles zero', () { expect(neu(0), 1); });\n"
        "  test('handles negative', () { expect(neu(-1), 0); });\n"
        "}\n"
    )
    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "add files"],
                   check=True, capture_output=True)

    # wege.stack → dart
    monkeypatch.setattr(wege, "stack", lambda w: "dart")

    # smoke_test: Bestand grün
    monkeypatch.setattr(bausteine, "smoke_test",
                        lambda w, stack="python": (0, "ok\n", 1.0))

    # pruefe: 1. Aufruf = abnahme (rot) → Ladefehler, 2. Aufruf = abnahme (nach) → 3 Tests
    pruefe_results = [
        (1, _JSON_LADEFEHLER, 0.1),
        (0, _JSON_3_PASSEN, 0.1),
    ]
    pruefe_calls = [0]

    def fake_pruefe(w, befehl, frist_s, rein=True):
        idx = min(pruefe_calls[0], len(pruefe_results) - 1)
        pruefe_calls[0] += 1
        return pruefe_results[idx]

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    # aenderung: kein echter Diff
    monkeypatch.setattr(aenderung, "lies", lambda t: [])
    monkeypatch.setattr(aenderung, "wende_an", lambda w, b, a, n: None)
    monkeypatch.setattr(aenderung, "diff", lambda w, s: "")
    monkeypatch.setattr(aenderung, "zuruecksetzen", lambda w, s: None)

    # LM Studio / Modell: Attrappen
    monkeypatch.setattr(lmsteuerung, "Sitzung", _FakeSitzung)
    monkeypatch.setattr(lmsteuerung, "_sperre_nehmen", lambda p: 1)
    monkeypatch.setattr(lmsteuerung, "_sperre_geben", lambda fd: None)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **kw: _FakeErgebnis())

    # bauauftrag; K40 Nachlauf (HM-237, HM-238): lies und baue nehmen auch den Stack am Ende, vorher wie nachher grün
    monkeypatch.setattr(bauauftrag, "lies", lambda w, *_, **__: _FakeAuftrag(w))
    monkeypatch.setattr(bauauftrag, "baue", lambda *_, **__: "auftrag text")
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda t: bau.MODELL_TURBO)
    monkeypatch.setattr(bauauftrag, "passt", lambda t, m: True)
    monkeypatch.setattr(bauauftrag, "max_tokens", lambda t, m: 4096)
    monkeypatch.setattr(bauauftrag, "schaetze", lambda t: 100)
    monkeypatch.setattr(bauauftrag, "neuer_fehler", lambda g: False)

    code = bau.baue_stufe("plans/test.md", 1, wurzel=wurzel)

    assert code == bau.EXIT_OK


def test_bau_dart_ladefehler_weniger_scheitert(git_repo, monkeypatch):
    """baue_stufe: Dart-Rot-Lauf mit 3 Ladefehlern (sammelfehler True) und nach dem Bau nur 2 Tests
    — weniger als im Rot-Lauf, scheitert mit der Sammelfehler-Meldung."""
    wurzel = git_repo

    # Dart-Projekt aufbauen
    (wurzel / "pubspec.yaml").write_text("name: test\n")
    (wurzel / "plans").mkdir()
    (wurzel / "plans" / "test_neu_test.dart").write_text(
        "import 'package:test/test.dart';\n"
        "import 'package:myapp/neu.dart';\n"
        "void main() {\n"
        "  test('test one', () { expect(neu(1), 2); });\n"
        "  test('test two', () { expect(neu(2), 3); });\n"
        "}\n"
    )
    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "add files"],
                   check=True, capture_output=True)

    # wege.stack → dart
    monkeypatch.setattr(wege, "stack", lambda w: "dart")

    # smoke_test: Bestand grün
    monkeypatch.setattr(bausteine, "smoke_test",
                        lambda w, stack="python": (0, "ok\n", 1.0))

    # pruefe: 1. Aufruf = abnahme (rot) → 3 Ladefehler, 2. Aufruf = abnahme (nach) → 2 Tests
    pruefe_results = [
        (1, _JSON_3_LADEFEHLER, 0.1),
        (0, _JSON_2_PASSEN, 0.1),
    ]
    pruefe_calls = [0]

    def fake_pruefe(w, befehl, frist_s, rein=True):
        idx = min(pruefe_calls[0], len(pruefe_results) - 1)
        pruefe_calls[0] += 1
        return pruefe_results[idx]

    monkeypatch.setattr(bausteine, "pruefe", fake_pruefe)

    # aenderung: kein echter Diff
    monkeypatch.setattr(aenderung, "lies", lambda t: [])
    monkeypatch.setattr(aenderung, "wende_an", lambda w, b, a, n: None)
    monkeypatch.setattr(aenderung, "diff", lambda w, s: "")
    monkeypatch.setattr(aenderung, "zuruecksetzen", lambda w, s: None)

    # LM Studio / Modell: Attrappen
    monkeypatch.setattr(lmsteuerung, "Sitzung", _FakeSitzung)
    monkeypatch.setattr(lmsteuerung, "_sperre_nehmen", lambda p: 1)
    monkeypatch.setattr(lmsteuerung, "_sperre_geben", lambda fd: None)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **kw: _FakeErgebnis())

    # bauauftrag; K40 Nachlauf (HM-237, HM-238): lies und baue nehmen auch den Stack am Ende, vorher wie nachher grün
    monkeypatch.setattr(bauauftrag, "lies", lambda w, *_, **__: _FakeAuftrag(w))
    monkeypatch.setattr(bauauftrag, "baue", lambda *_, **__: "auftrag text")
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda t: bau.MODELL_TURBO)
    monkeypatch.setattr(bauauftrag, "passt", lambda t, m: True)
    monkeypatch.setattr(bauauftrag, "max_tokens", lambda t, m: 4096)
    monkeypatch.setattr(bauauftrag, "schaetze", lambda t: 100)
    monkeypatch.setattr(bauauftrag, "neuer_fehler", lambda g: False)

    code = bau.baue_stufe("plans/test.md", 1, wurzel=wurzel)

    assert code != bau.EXIT_OK


class _FakeAbnahme:
    def __init__(self, ziel, quelle):
        self.ziel = ziel
        self.quelle = quelle


class _FakeAuftrag:
    def __init__(self, wurzel):
        self.aendern = []
        self.lesen = []
        self.neu = ["lib/neu.dart"]
        self.abnahme = [_FakeAbnahme("test/neu_test.dart", "plans/test_neu_test.dart")]
        self.plan = "plans/test.md"
        self.stufe = 1
        self.titel = "Dart Ladefehler"
        self.funktionen = []


class _FakeErgebnis:
    text = ""
    stopgrund = "stop"
    prompt_token = 10
    ausgabe_token = 10
    denk_token = 0
    einlesen_s = 0.1
    erzeugen_s = 0.1
    usd = 0.0


class _FakeSitzung:
    def __init__(self, url=None):
        self.vorher = ()
        self.benutzt = ()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, m):
        return 0.5
