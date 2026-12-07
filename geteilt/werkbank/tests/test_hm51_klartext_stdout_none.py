"""HM-51: `_klartext` ist nie ein Grund zum Scheitern - auch nicht bei geschlossenem stdout (`sys.stdout is None`)."""
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bau  # noqa: E402


def test_klartext_bei_stdout_none(monkeypatch):
    monkeypatch.setattr(sys, "stdout", None)
    bau._klartext("> Bestand: volle Testsuite läuft …")


def test_klartext_ohne_buffer(monkeypatch):
    monkeypatch.setattr(sys, "stdout", io.StringIO())  # kein .buffer
    bau._klartext("> Versuch 1 von 3: Modell schreibt …")
