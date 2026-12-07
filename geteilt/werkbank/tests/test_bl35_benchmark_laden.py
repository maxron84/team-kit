"""Abnahme K28, Stufe 15 (BL-35): laden holt die Aufgaben für kurz oder lang aus dem Messstand des Projekts
(Stichprobe von K5, Daten über messstand._lade) in der Folge von waehle und liefert dazu messen._ein_lauf und
messen._innen_uebernehmen; ohne Messstand, ohne Daten oder mit fehlender Aufgabe BenchmarkFalsch."""
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import benchmark

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL / "messstand"))
import messen  # noqa: E402
import messstand  # noqa: E402

BENCHMARKS = ["quixbugs", "humanevalfix", "canitedit", "classeval", "polyglot", "refactor"]


def _daten(namen, daten):
    k5 = json.loads((WURZEL / "messstand" / "ergebnisse" / "stichprobe-k5.json").read_text(encoding="utf-8"))
    return [(b, [SimpleNamespace(benchmark=b, name=e["name"]) for e in k5["aufgaben"] if e["benchmark"] == b])
            for b in namen]


def test_ohne_messstand(tmp_path, monkeypatch):
    # Im Kit liegt der Messstand neben der Werkbank (Welle S5d), nicht unter der Wurzel des Projekts
    monkeypatch.setattr(benchmark, "MESSSTAND", tmp_path / "messstand")
    with pytest.raises(benchmark.BenchmarkFalsch, match="fehlt der Messstand"):
        benchmark.laden(tmp_path, "kurz")


def test_kurz_aus_dem_messstand(monkeypatch):
    gerufen = []
    monkeypatch.setattr(messstand, "_lade", lambda namen, daten: gerufen.append((namen, daten)) or _daten(namen, daten))
    aufgaben, ein_lauf, innen = benchmark.laden(WURZEL, "kurz")
    assert len(aufgaben) == 18 and [a.name for a in aufgaben[:3]] == ["shunting_yard", "next_palindrome", "lis"]
    assert [a.benchmark for a in aufgaben[::3]] == BENCHMARKS
    assert ein_lauf is messen._ein_lauf and innen is messen._innen_uebernehmen
    assert gerufen == [(BENCHMARKS, Path(os.environ["WERKBANK_HEIM"]) / "benchmarks")]
    assert len(benchmark.laden(WURZEL, "lang")[0]) == 120


def test_daten_fehlen(monkeypatch):
    def fehlt(namen, daten):
        raise messstand.Aufruf("Daten fehlen: pruefstand/benchmarks/quixbugs")

    monkeypatch.setattr(messstand, "_lade", fehlt)
    with pytest.raises(benchmark.BenchmarkFalsch, match="Daten fehlen"):
        benchmark.laden(WURZEL, "lang")


def test_aufgabe_fehlt_in_den_daten(monkeypatch):
    monkeypatch.setattr(messstand, "_lade", lambda namen, daten: [(b, []) for b in namen])
    with pytest.raises(benchmark.BenchmarkFalsch, match="Aufgaben fehlen in den Daten: quixbugs/shunting_yard"):
        benchmark.laden(WURZEL, "kurz")
