"""Abnahme K28, Stufe 11 (BL-35): benchmark wählt kurz je Benchmark die ersten drei der Stichprobe in ihrer Folge (18
aus der Stichprobe von K5), lang alle 120; die Modelle ohne Namen Turbo und 72K, turbo und 72k als Kurzform, sonst
Schlüssel aus LM Studio; der Strompreis aus werkbank.toml [benchmark], Vorgabe 0,35 Euro je kWh."""
import json
from pathlib import Path

import pytest

import benchmark
from modellwahl import MODELL_TURBO, MODELL_GROSS

WURZEL = Path(__file__).resolve().parent.parent


def test_kurz_die_ersten_drei_je_benchmark():
    stichprobe = [{"benchmark": b, "name": f"{b}-{i}"} for i in range(5) for b in ("a", "b")]
    kurz = benchmark.waehle(stichprobe, "kurz")
    assert [e["name"] for e in kurz] == ["a-0", "b-0", "a-1", "b-1", "a-2", "b-2"]
    assert benchmark.waehle(stichprobe, "lang") == stichprobe
    with pytest.raises(benchmark.BenchmarkFalsch):
        benchmark.waehle(stichprobe, "mittel")


def test_kurz_aus_der_stichprobe_von_k5():
    k5 = json.loads((WURZEL / "messstand" / "ergebnisse" / "stichprobe-k5.json").read_text(encoding="utf-8"))
    kurz = benchmark.waehle(k5["aufgaben"], "kurz")
    assert len(kurz) == 18 and len(benchmark.waehle(k5["aufgaben"], "lang")) == 120
    assert [e["name"] for e in kurz if e["benchmark"] == "quixbugs"] == ["shunting_yard", "next_palindrome", "lis"]


def test_modelle():
    assert benchmark.modelle([]) == [MODELL_TURBO, MODELL_GROSS]
    assert benchmark.modelle(["72K", "Turbo", "lokal/neu", "72k"]) == [MODELL_GROSS, MODELL_TURBO, "lokal/neu"]
    for falsch in ([""], ["lokal/a b"], ["\t"]):
        with pytest.raises(benchmark.BenchmarkFalsch):
            benchmark.modelle(falsch)


def test_strompreis(tmp_path):
    assert benchmark.strompreis(tmp_path) == 0.35
    toml = tmp_path / "werkbank.toml"
    toml.write_text("[benchmark]\nstrompreis = 0.4\n", encoding="utf-8")
    assert benchmark.strompreis(tmp_path) == 0.4
    toml.write_text("[stresstest]\nabfall_prozent = 10\n", encoding="utf-8")
    assert benchmark.strompreis(tmp_path) == 0.35
    for falsch in ("strompreis = 0", "strompreis = -1", "strompreis = 11", "strompreis = true",
                   'strompreis = "0.35"', "strompreis = nan", "preis = 0.3"):
        toml.write_text(f"[benchmark]\n{falsch}\n", encoding="utf-8")
        with pytest.raises(benchmark.BenchmarkFalsch):
            benchmark.strompreis(tmp_path)


def test_strompreis_im_projekt():
    assert benchmark.strompreis(WURZEL) == 0.35
