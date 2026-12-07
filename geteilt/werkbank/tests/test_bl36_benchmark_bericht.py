"""Abnahme K29, Stufe 15 (BL-36, Reste aus K28): Die Tabellen Vergleich im Bericht nennen jede Kennzahl mit ihrem
Namen aus ZEILEN, eine unbekannte mit ihrem Schlüssel; lauf prüft Exit 4 nur noch an einer Stelle."""
import inspect

import benchmark

TURBO = "lokal/qwen3.8-27b-gsq-rco-44k-turbo"


def test_vergleich_mit_den_namen_aus_zeilen():
    kopf = {"art": "kurz", "zeit": "t", "modelle": [TURBO], "aufgaben": 1, "preis": 0.35}
    ergebnisse = {TURBO: {"geloest": 1, "aufgaben": 1}}
    zeilen = {TURBO: [{"benchmark": "b", "name": "n", "exit": 0, "sekunden": 1.0}]}
    vergleiche = {TURBO: [("geloest", 1, 1, 1), ("token_je_geloeste", 2.5, None, None), ("neu", 3, None, None)]}
    text = benchmark.bericht(kopf, ergebnisse, zeilen, vergleiche, [])
    assert "\n## Vergleich Turbo\n\n| Kennzahl | jetzt | erster Lauf | letzter Lauf |\n|---|---|---|---|\n" in text
    assert "| gelöst | 1 | 1 | 1 |\n" in text
    assert "| Token je gelöste Aufgabe | 2.5 | - | - |\n" in text
    assert "| neu | 3 | - | - |\n" in text
    assert "| geloest |" not in text and "| token_je_geloeste |" not in text


def test_exit_4_nur_an_einer_stelle():
    assert "if code == 4" not in inspect.getsource(benchmark.lauf)
