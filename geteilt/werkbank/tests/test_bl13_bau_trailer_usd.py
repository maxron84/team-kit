"""Abnahme K17, Stufe 6 (BL-13, Teil 2): Die Commit-Nachricht von bau nennt auf dem entfernten Weg
OpenRouter und die USD aller Versuche, dazu den Trailer Werkbank-USD. Lokal bleibt sie wie bisher."""
from types import SimpleNamespace

import bau

AUFTRAG = SimpleNamespace(stufe=3, titel="Titel", plan="plans/p.md")


def _versuch(usd=None, messung=True):
    if not messung:
        return SimpleNamespace(messung=None, pruefen_s=0.5)
    e = SimpleNamespace(einlesen_s=1.0, erzeugen_s=2.0, prompt_token=100, ausgabe_token=50, denk_token=20)
    if usd is not None:
        e.usd = usd
    return SimpleNamespace(messung=e, pruefen_s=0.5)


def test_entfernt_nennt_openrouter_und_usd():
    text = bau._nachricht(AUFTRAG, 0.0, [_versuch(0.0123), _versuch(messung=False), _versuch(0.0004)],
                          ["openrouter/qwen/qwen3.8-27b"])
    assert text.startswith("feat(stufe3): Titel\n\nGebaut von der Werkbank mit openrouter/qwen/qwen3.8-27b, "
                           "entfernt über OpenRouter — 0.0127 USD.\n\n")
    assert "Werkbank-Modell: openrouter/qwen/qwen3.8-27b\nWerkbank-Versuche: 3 von 5\n" in text
    assert text.endswith("Werkbank-Token: prompt 200, ausgabe 100, denken 40\nWerkbank-USD: 0.0127\n"
                           "Werkbank-Ohne-Messung: 1\n")


def test_lokal_wie_bisher():
    text = bau._nachricht(AUFTRAG, 5.8, [_versuch(), _versuch(0.0)], ["lokal/qwen3.8-27b-gsq-rco-32k-turbo"])
    assert text == (
        "feat(stufe3): Titel\n\n"
        "Gebaut von der Werkbank mit lokal/qwen3.8-27b-gsq-rco-32k-turbo, lokal — nicht in USD.\n\n"
        "Werkbank-Plan: plans/p.md, Stufe 3\n"
        "Werkbank-Modell: lokal/qwen3.8-27b-gsq-rco-32k-turbo\n"
        "Werkbank-Versuche: 2 von 5\n"
        "Werkbank-Sekunden: 12.8 (laden 5.8, einlesen 2.0, erzeugen 4.0, pruefen 1.0)\n"
        "Werkbank-Token: prompt 200, ausgabe 100, denken 40\n")
