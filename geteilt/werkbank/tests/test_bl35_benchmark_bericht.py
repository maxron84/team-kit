"""Abnahme K28, Stufe 14 (BL-35): Der Bericht nennt Art und Zeit, je Kennzahl eine Zeile mit einer Spalte je Modell
(gelöst als k von n), je Modell den Vergleich, die anderen Modelle mit ihrem letzten Lauf (sonst keine) und je
Aufgabe gelöst, zu groß oder Exit mit Sekunden."""
import benchmark
from modellwahl import MODELL_TURBO, MODELL_GROSS


def _kennzahlen(**werte):
    k = dict.fromkeys(schluessel for _, schluessel in benchmark.ZEILEN)
    k.update(aufgaben=2, geloest=1)
    k.update(werte)
    return k


def test_bericht():
    kopf = {"zeit": "2026-11-08T10:00:00+01:00", "art": "kurz", "modelle": [MODELL_TURBO, MODELL_GROSS], "aufgaben": 2,
            "preis": 0.35}
    ergebnisse = {MODELL_TURBO: _kennzahlen(fenster=45056, wh=1.5), MODELL_GROSS: _kennzahlen(fenster=73728, geloest=2)}
    zeilen = {MODELL_TURBO: [{"benchmark": "quixbugs", "name": "lis", "exit": 0, "sekunden": 41.2},
                           {"benchmark": "refactor", "name": "x", "exit": 3, "sekunden": 2.0, "zu_gross": True}],
              MODELL_GROSS: [{"benchmark": "quixbugs", "name": "lis", "exit": 6, "sekunden": 300.5},
                           {"benchmark": "refactor", "name": "x", "exit": 0, "sekunden": 80.0}]}
    vergleiche = {MODELL_TURBO: [("geloest", 1, None, None)], MODELL_GROSS: [("geloest", 2, 2, 1)]}
    andere = [("lokal/alt", "2026-11-01T09:00:00+01:00", {"geloest": 17, "aufgaben": 18, "minuten": 9.5,
                                                          "schreiben": True, "wh_je_geloeste": 1.25})]
    text = benchmark.bericht(kopf, ergebnisse, zeilen, vergleiche, andere).split("\n")
    assert text[0] == "# Benchmark kurz 2026-11-08T10:00:00+01:00"
    for muss in ("Modelle: Turbo, 72K; 2 Aufgaben je Modell; Strompreis 0.35 Euro je kWh, gemessen nur die Karte",
                 "| Kennzahl | Turbo | 72K |", "| Fenster | 45056 | 73728 |", "| gelöst | 1 von 2 | 2 von 2 |",
                 "| Wh | 1.5 | - |", "## Vergleich Turbo", "## Vergleich 72K", "| gelöst | 2 | 2 | 1 |",
                 "## Andere Modelle, letzter Lauf kurz",
                 "| lokal/alt | 2026-11-01T09:00:00+01:00 | 17 von 18 | 9.5 | - | 1.25 |",
                 "| quixbugs/lis | gelöst, 41.2 s | Exit 6, 300.5 s |", "| refactor/x | zu groß | gelöst, 80.0 s |"):
        assert muss in text, muss
    assert "| geloest |" not in text


def test_ohne_andere_modelle():
    kopf = {"zeit": "z", "art": "lang", "modelle": [MODELL_TURBO], "aufgaben": 0, "preis": 0.35}
    text = benchmark.bericht(kopf, {MODELL_TURBO: _kennzahlen()}, {MODELL_TURBO: []}, {MODELL_TURBO: []}, [])
    assert "## Andere Modelle, letzter Lauf lang\n\nkeine\n" in text
