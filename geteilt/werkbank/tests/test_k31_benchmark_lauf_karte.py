"""Abnahme K31, Stufe 6: benchmark.lauf liest die Karte über messkern.karte_name, vergleicht und listet die anderen
Modelle nur mit Läufen derselben Karte, nennt sie im Bericht und schreibt sie in jede Zeile des Verlaufs. Attrappen aus
der Abnahme von K28."""
import benchmark
import messkern
from modellwahl import MODELL_TURBO
from test_bl35_benchmark_lauf import _berichte, umgebung  # noqa: F401

KARTE = "NVIDIA GeForce RTX 5060 Ti"


def test_karte_im_verlauf_im_vergleich_und_im_bericht(umgebung, monkeypatch):  # noqa: F811
    monkeypatch.setattr(messkern, "karte_name", lambda: KARTE)
    benchmark.verlauf_schreiben({"zeit": "alt", "art": "kurz", "modell": MODELL_TURBO, "aufgaben": 2,
                                 "karte": "NVIDIA GeForce RTX 5080", "kennzahlen": {"geloest": 2}})
    benchmark.verlauf_schreiben({"zeit": "anders", "art": "kurz", "modell": "lokal/fremd", "aufgaben": 2,
                                 "karte": "NVIDIA GeForce RTX 5080", "kennzahlen": {"geloest": 1}})
    code, _ = benchmark.lauf(umgebung.wurzel, "kurz", ["turbo"])
    assert code == 0
    assert [e.get("karte") for e in benchmark.verlauf_lesen()[2:]] == [KARTE]
    text = _berichte()[-1].read_text(encoding="utf-8")
    assert f"Karte: {KARTE}; verglichen nur mit Läufen dieser Karte" in text
    assert "| gelöst | 1 | - | - |" in text
    assert "lokal/fremd" not in text
