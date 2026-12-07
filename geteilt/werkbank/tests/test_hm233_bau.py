"""Reproducer HM-233: Dart-Rot-Lauf mit Code 124 (Timeout) muss abgelehnt werden."""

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


class _FakeAbnahme:
    def __init__(self, ziel, quelle):
        self.ziel = ziel
        self.quelle = quelle


class _FakeAuftrag:
    def __init__(self, wurzel):
        self.aendern = ["src/main.dart"]
        self.lesen = []
        self.neu = []
        self.abnahme = [_FakeAbnahme("test/abnahme_test.dart", "test/main_test.dart")]
        self.plan = "plans/test.md"
        self.stufe = 1
        self.titel = "Dart Timeout"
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


def _commit_files(wurzel):
    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(wurzel), "commit", "-q", "-m", "add files"],
                   check=True, capture_output=True)


def test_dart_timeout_124_muss_abgelehnt_werden(git_repo, monkeypatch, tmp_path):
    """Rot-Lauf mit Code 124 bei dart: kein Commit, sondern Ablehnung."""
    wurzel = git_repo

    # Dart-Projekt aufbauen
    (wurzel / "pubspec.yaml").write_text("name: test\n")
    (wurzel / "src").mkdir()
    (wurzel / "src" / "main.dart").write_text("void main() {}\n")
    (wurzel / "test").mkdir()
    (wurzel / "test" / "main_test.dart").write_text("void main() { print('t'); }\n")
    _commit_files(wurzel)

    # wege.stack → dart
    monkeypatch.setattr(wege, "stack", lambda w: "dart")

    # smoke_test: Bestand grün
    monkeypatch.setattr(bausteine, "smoke_test",
                        lambda w, stack="python": (0, "ok\n", 1.0))

    # abnahme: 1. Aufruf (rot) → Code 124, 3 Tests gesammelt
    #           2. Aufruf (nach) → Code 0, 2 Tests gesammelt (Modell hat einen entfernt)
    rot_er = {"code": 124, "ausgabe": "test output with timeout\n",
              "sammelfehler": False, "gesammelt": 3, "bestanden": 0,
              "gescheitert": 3, "fehler": 0, "uebersprungen": 0, "an_sich": []}
    nach_er = {"code": 0, "ausgabe": "2 passed\n",
               "sammelfehler": False, "gesammelt": 2, "bestanden": 2,
               "gescheitert": 0, "fehler": 0, "uebersprungen": 0, "an_sich": []}
    aufrufe = [0]

    def _fake_abnahme(w, ziele, frist_s=600, stack="python"):
        aufrufe[0] += 1
        return dict(rot_er if aufrufe[0] == 1 else nach_er)

    monkeypatch.setattr(bausteine, "abnahme", _fake_abnahme)

    # aenderung: kein echter Diff
    monkeypatch.setattr(aenderung, "lies", lambda t: [])
    monkeypatch.setattr(aenderung, "wende_an", lambda w, b, a, n: None)
    monkeypatch.setattr(aenderung, "diff", lambda w, s: "")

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

    # committe: liefert einen Hash, committiert aber nicht wirklich
    monkeypatch.setattr(bausteine, "committe",
                        lambda w, p, m: "a" * 40)

    code = bau.baue_stufe("plans/test.md", 1, wurzel=wurzel)

    assert code != bau.EXIT_OK
