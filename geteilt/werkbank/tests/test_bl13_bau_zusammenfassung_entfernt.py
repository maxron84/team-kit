"""Abnahme K17, Stufe 7 (BL-13, Teil 2): Die Zusammenfassung von bau nennt auf dem entfernten Weg OpenRouter
statt LM Studio und die Kosten aller Versuche. Lokal und mit alten Attrappen ohne das Feld `entfernt`
bleibt sie wie bisher."""
import time
from types import SimpleNamespace

import bau


def _lauf(entfernt, usds=(0.0123,)):
    versuche = [SimpleNamespace(messung=SimpleNamespace(usd=u), pruefen_s=0.1, anfrage_s=1.0) for u in usds]
    return SimpleNamespace(versuche=versuche, laden_s=0.0, eigener_kopf="abc1234def", committet=lambda: False,
                           start=time.monotonic(), bestand_s=0.0, rot_s=0.0, entfernt=entfernt)


def test_entfernt_exit_4_nennt_openrouter():
    zeilen = bau._zusammenfassung(_lauf(True), SimpleNamespace(stufe=2), bau.EXIT_LMSTUDIO,
                                  "OpenRouter nicht erreichbar", None)
    assert "Ergebnis: Fehler bei OpenRouter, nichts gebaut" in zeilen
    assert "Weiter: OpenRouter prüfen (werkbank.py openrouter), dann neu starten" in zeilen
    assert not any("LM Studio" in z for z in zeilen)


def test_entfernt_nennt_kosten_nach_den_versuchen():
    lauf = _lauf(True, (0.0123, 0.0004))
    lauf.versuche.append(SimpleNamespace(messung=None, pruefen_s=0.1, anfrage_s=0.5))
    zeilen = bau._zusammenfassung(lauf, SimpleNamespace(stufe=2), bau.EXIT_OK, None, None)
    assert "Ergebnis: Stufe 2 gebaut, Commit abc1234" in zeilen
    assert zeilen[zeilen.index("Versuche: 3 von 5") + 1] == "Kosten: 0.0127 USD bei OpenRouter (ohne 1 Versuch(e) ohne Messung)"


def test_lokal_wie_bisher():
    zeilen = bau._zusammenfassung(_lauf(False), SimpleNamespace(stufe=2), bau.EXIT_LMSTUDIO, "weg", None)
    assert "Ergebnis: Fehler bei LM Studio, nichts gebaut" in zeilen
    assert "Weiter: LM Studio prüfen, dann neu starten" in zeilen
    assert not any(z.startswith("Kosten:") for z in zeilen)
    alt = SimpleNamespace(versuche=[], laden_s=None, eigener_kopf="abc1234def", committet=lambda: False)
    zeilen = bau._zusammenfassung(alt, SimpleNamespace(stufe=2), bau.EXIT_LMSTUDIO, "weg", None)
    assert "Ergebnis: Fehler bei LM Studio, nichts gebaut" in zeilen
