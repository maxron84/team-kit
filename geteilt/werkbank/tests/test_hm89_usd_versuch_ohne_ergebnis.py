"""HM-89: Versuche ohne Messung (Abbruch, Frist, HTTP-Fehler) fehlen in der USD-Summe; Trailer,
Zusammenfassung und Spalte Weg nennen sie, statt eine zu niedrige Zahl ohne Hinweis zu zeigen."""
import time
from pathlib import Path
from types import SimpleNamespace

import abschluss
import bau

AUFTRAG = SimpleNamespace(stufe=3, titel="Titel", plan="plans/p.md")
WURZEL = Path(__file__).resolve().parent.parent


def _mess(usd):
    e = SimpleNamespace(einlesen_s=1.0, erzeugen_s=2.0, prompt_token=1, ausgabe_token=1, denk_token=0, usd=usd)
    return SimpleNamespace(messung=e, pruefen_s=0.1, anfrage_s=1.0)


def _ohne():
    return SimpleNamespace(messung=None, pruefen_s=0.1, anfrage_s=1.0)


def test_trailer_nennt_versuche_ohne_messung():
    text = bau._nachricht(AUFTRAG, 0.0, [_ohne(), _mess(0.01)], ["openrouter/a/b"])
    assert "Werkbank-USD: 0.0100\nWerkbank-Ohne-Messung: 1\n" in text


def test_trailer_ohne_luecke_und_lokal_unveraendert():
    assert "Ohne-Messung" not in bau._nachricht(AUFTRAG, 0.0, [_mess(0.01)], ["openrouter/a/b"])
    assert "Ohne-Messung" not in bau._nachricht(AUFTRAG, 0.0, [_ohne()], ["lokal/x"])


def test_zusammenfassung_nennt_luecke():
    lauf = SimpleNamespace(versuche=[_ohne(), _mess(0.01)], laden_s=0.0, eigener_kopf="abc1234def",
                           committet=lambda: False, start=time.monotonic(), bestand_s=0.0, rot_s=0.0,
                           entfernt=True)
    zeilen = bau._zusammenfassung(lauf, SimpleNamespace(stufe=2), bau.EXIT_OK, None, None)
    assert "Kosten: 0.0100 USD bei OpenRouter (ohne 1 Versuch(e) ohne Messung)" in zeilen


def test_spalte_weg_nennt_luecke(monkeypatch):
    n = "Werkbank-Modell: openrouter/a/b\nWerkbank-Versuche: 2 von 5\nWerkbank-USD: 0.0100\nWerkbank-Ohne-Messung: 1\n"
    monkeypatch.setattr(abschluss, "commits", lambda w, p: [
        {"hash": "0" * 40, "zeit": "2026-11-02 18:00", "betreff": "feat(stufe1): T", "nachricht": n}])
    (s,) = abschluss.stufen(WURZEL, "plans/team-kaskade-10-verdichten-bilder.md")
    assert s["weg"] == "OpenRouter, 0,0100 USD (ohne 1 Versuch(e) ohne Messung)"
