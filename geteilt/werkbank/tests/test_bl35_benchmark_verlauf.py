"""Abnahme K28, Stufe 13 (BL-35): Der Verlauf des Benchmarks liegt als benchmark.jsonl neben dem des Stresstests;
vergleich nennt je Kennzahl jetzt, ersten und letzten früheren Lauf derselben Art und desselben Modells, nur endliche
Zahlen; rangliste nennt die anderen Modelle derselben Art mit ihrem letzten Lauf."""
import os
from pathlib import Path

import benchmark


def test_verlauf_neben_dem_stresstest():
    assert benchmark.verlauf_pfad() == Path(os.environ["WERKBANK_VERLAUF"]).with_name("benchmark.jsonl")
    assert benchmark.verlauf_lesen() == []
    benchmark.verlauf_schreiben({"art": "kurz", "modell": "m", "kennzahlen": {"geloest": 3}})
    pfad = benchmark.verlauf_pfad()
    pfad.write_text(pfad.read_text(encoding="utf-8") + "kaputt\n[1]\n", encoding="utf-8")
    benchmark.verlauf_schreiben({"art": "lang", "modell": "m", "kennzahlen": {}})
    assert [e["art"] for e in benchmark.verlauf_lesen()] == ["kurz", "lang"]


def test_vergleich():
    verlauf = [{"art": "kurz", "modell": "m", "kennzahlen": {"geloest": 16, "minuten": 12.0, "schreiben": True}},
               {"art": "lang", "modell": "m", "kennzahlen": {"geloest": 100}},
               {"art": "kurz", "modell": "x", "kennzahlen": {"geloest": 1}},
               {"art": "kurz", "modell": "m", "kennzahlen": "kaputt"},
               {"art": "kurz", "modell": "m", "kennzahlen": {"geloest": 17, "minuten": float("nan"), "schreiben": 40.0}}]
    zeilen = benchmark.vergleich("kurz", "m", {"geloest": 18, "minuten": 11.0, "schreiben": 41.0}, verlauf)
    assert [z[0] for z in zeilen] == list(benchmark.VERGLEICH)
    assert zeilen[0] == ("geloest", 18, 16, 17)
    assert zeilen[1] == ("minuten", 11.0, 12.0, None)
    assert zeilen[3] == ("schreiben", 41.0, None, 40.0)
    assert benchmark.vergleich("kurz", "neu", {"geloest": 5}, verlauf)[0] == ("geloest", 5, None, None)


def test_rangliste():
    verlauf = [{"art": "kurz", "modell": "a", "zeit": "1", "kennzahlen": {"geloest": 1}},
               {"art": "kurz", "modell": "b", "zeit": "2", "kennzahlen": {"geloest": 2}},
               {"art": "lang", "modell": "c", "zeit": "3", "kennzahlen": {}},
               {"art": "kurz", "modell": "a", "zeit": "4", "kennzahlen": {"geloest": 4}},
               {"art": "kurz", "modell": 7, "zeit": "5", "kennzahlen": {}},
               {"art": "kurz", "modell": "d", "zeit": "6", "kennzahlen": None}]
    assert benchmark.rangliste("kurz", ["b"], verlauf) == [("a", "4", {"geloest": 4})]
    assert benchmark.rangliste("lang", [], verlauf) == [("c", "3", {})]
