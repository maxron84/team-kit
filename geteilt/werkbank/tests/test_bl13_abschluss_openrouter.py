"""Abnahme K17, Stufe 8 (BL-13, Teil 2): Die Spalte Weg im Abschluss-Doc nennt OpenRouter, wenn jedes Modell im
Trailer mit openrouter/ beginnt, dazu die USD aus Werkbank-USD. Lokal bleibt lokal, gemischt und ohne
Trailer bleibt Cloud. Am echten Repo, das nur gelesen wird."""
from pathlib import Path

import abschluss

WURZEL = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"


def _weg(monkeypatch, nachricht):
    monkeypatch.setattr(abschluss, "commits", lambda wurzel, plan: [
        {"hash": "0" * 40, "zeit": "2026-11-02 21:00", "betreff": "feat(stufe1): T", "nachricht": nachricht}])
    (stufe,) = abschluss.stufen(WURZEL, K10)
    return stufe["weg"]


def test_openrouter_mit_usd(monkeypatch):
    nachricht = "Werkbank-Modell: openrouter/qwen/qwen3.8-27b\nWerkbank-Versuche: 2 von 5\nWerkbank-USD: 0.0127\n"
    assert _weg(monkeypatch, nachricht) == "OpenRouter, 0,0127 USD"


def test_openrouter_ohne_usd_und_die_anderen_wege(monkeypatch):
    assert _weg(monkeypatch, "Werkbank-Modell: openrouter/x\n") == "OpenRouter"
    assert _weg(monkeypatch, "Werkbank-Modell: lokal/qwen\nWerkbank-USD: 0.5000\n") == "lokal"
    assert _weg(monkeypatch, "Werkbank-Modell: lokal/a, openrouter/b\n") == "Cloud"
    assert _weg(monkeypatch, "Gebaut von Ralph, ohne Werkbank-Trailer\n") == "Cloud"
