"""Abnahme K19, Stufe 1 (BL-8, Platz 8 Teil 2): modellwahl.kurzname nennt einen festen Eintrag kurz, aus seinem
Namen: …-turbo heißt Turbo, …-72k heißt 72K, alte Einträge wie bisher. Das Abschluss-Doc nennt die Modelle so."""
from pathlib import Path

import abschluss
import modellwahl

WURZEL = Path(__file__).resolve().parent.parent
K10 = "plans/team-kaskade-10-verdichten-bilder.md"


def test_kurzname_aus_dem_namen():
    assert modellwahl.kurzname("lokal/qwen3.8-27b-gsq-rco-44k-turbo") == "Turbo"
    assert modellwahl.kurzname("lokal/qwen3.8-27b-gsq-rco-32k-turbo") == "Turbo"
    assert modellwahl.kurzname("lokal/qwen3.8-27b-gsq-rco-72k") == "72K"
    assert modellwahl.kurzname("lokal/qwen3.8-27b-gsq-rco-64k") == "64K"
    assert modellwahl.kurzname("lokal/qwen3.8-27b-gsq-rco-128k") == "128K"


def test_andere_schluessel_bleiben():
    for schluessel in ("openrouter/qwen/qwen3.8-27b", "lokal/qwen", "lokal/x-72", "fremd-72k", "Ralph", ""):
        assert modellwahl.kurzname(schluessel) == schluessel


def test_abschluss_nennt_die_kurznamen(monkeypatch):
    nachricht = ("Werkbank-Modell: lokal/qwen3.8-27b-gsq-rco-44k-turbo, lokal/qwen3.8-27b-gsq-rco-72k\n"
                 "Werkbank-Versuche: 2 von 5\n")
    monkeypatch.setattr(abschluss, "commits", lambda wurzel, plan: [
        {"hash": "0" * 40, "zeit": "2026-11-03 18:00", "betreff": "feat(stufe1): T", "nachricht": nachricht}])
    (stufe,) = abschluss.stufen(WURZEL, K10)
    assert (stufe["modell"], stufe["weg"]) == ("Turbo, 72K", "lokal")
