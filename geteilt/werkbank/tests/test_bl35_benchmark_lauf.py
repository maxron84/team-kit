"""Abnahme K28, Stufe 16 (BL-35): lauf löst je Modell jede Aufgabe mit einem inneren bau, das WERKBANK_MODELL festhält,
lädt jedes Modell über die Sitzung und nimmt sein Fenster aus LM Studio; je Aufgabe eine Zeile auf stdout; Exit 3 mit
Auftrag zu groß heißt zu groß. Danach der Bericht unter <Notizordner>/benchmark/ und je Modell eine Zeile im Verlauf;
der zweite Lauf vergleicht mit dem ersten, ein neues Modell sieht die anderen. Ein vorher geladenes Modell, eine
falsche Art, Exit 4 und Exit 130 enden den Lauf ohne Bericht."""
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

import benchmark
import lmsteuerung
import messkern
from modellwahl import MODELL_TURBO, MODELL_GROSS

AUFGABEN = [SimpleNamespace(benchmark="quixbugs", name="lis"), SimpleNamespace(benchmark="refactor", name="gross")]


class Sitzung:
    vorher = set()
    letzte = None

    def __init__(self, url=None):
        self.geladen, self.lms = [], "lms"

    def __enter__(self):
        Sitzung.letzte = self
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        self.geladen.append(schluessel)
        return 0.0


class Karte:
    def __init__(self):
        self.proben = []

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _ein_lauf(aufrufe):
    def ein_lauf(a, nummer, arbeit, extra):
        aufrufe.append((a.name, nummer, extra["WERKBANK_MODELL"]))
        if a.name == "gross" and extra["WERKBANK_MODELL"] == MODELL_TURBO:
            return 3, "werkbank: bau: abgelehnt: Auftrag zu groß: Auftrag: 1 Byte", {
                "benchmark": a.benchmark, "name": a.name, "exit": 3, "sekunden": 1.0, "versuche": 0}
        return 0, "", {"benchmark": a.benchmark, "name": a.name, "exit": 0, "sekunden": 30.0, "versuche": 1,
                       "prompt_token": 3000, "ausgabe_token": 300, "denk_token": 30, "einlesen_s": 1.5,
                       "erzeugen_s": 3.0, "leer": 0, "abgeschnitten": 0}
    return ein_lauf


@pytest.fixture
def umgebung(tmp_path, monkeypatch):
    aufrufe, innen = [], []
    monkeypatch.setattr(benchmark, "laden",
                        lambda wurzel, art: (AUFGABEN, _ein_lauf(aufrufe), lambda s, p: innen.append(p)))
    monkeypatch.setattr(lmsteuerung, "Sitzung", Sitzung)
    monkeypatch.setattr(messkern, "Karte", Karte)
    monkeypatch.setattr(lmsteuerung, "fenster", lambda lms, s: {MODELL_TURBO: 45056, MODELL_GROSS: 73728}.get(s))
    return SimpleNamespace(wurzel=tmp_path, aufrufe=aufrufe, innen=innen)


def _berichte():
    return sorted((Path(os.environ["WERKBANK_NOTIZEN"]) / "benchmark").glob("*.md"))


def test_lauf_ohne_namen(umgebung, capsys):
    code, meldung = benchmark.lauf(umgebung.wurzel, "kurz", [])
    berichte = _berichte()
    assert code == 0 and len(berichte) == 1 and meldung == f"Benchmark kurz: {berichte[0]}"
    assert umgebung.aufrufe == [("lis", 1, MODELL_TURBO), ("gross", 1, MODELL_TURBO),
                                ("lis", 2, MODELL_GROSS), ("gross", 2, MODELL_GROSS)]
    assert Sitzung.letzte.geladen == [MODELL_TURBO, MODELL_GROSS]
    sperre = Path(os.environ["WERKBANK_HEIM"]) / "arbeit" / "benchmark" / "messen" / "bau.sperre"  # Welle S5d
    assert umgebung.innen == [sperre] * 4
    aus = capsys.readouterr().out
    assert "[benchmark] Turbo refactor/gross: Exit 3, 1.0 s (2/4)" in aus and "(4/4)" in aus
    text = berichte[0].read_text(encoding="utf-8")
    for muss in ("| Fenster | 45056 | 73728 |", "| gelöst | 1 von 2 | 2 von 2 |", "| über dem Fenster | 1 | 0 |",
                 "| refactor/gross | zu groß | gelöst, 30.0 s |"):
        assert muss in text, muss
    verlauf = benchmark.verlauf_lesen()
    assert [(e["art"], e["modell"], e["aufgaben"]) for e in verlauf] == [("kurz", MODELL_TURBO, 2),
                                                                          ("kurz", MODELL_GROSS, 2)]
    assert verlauf[0]["kennzahlen"]["zu_gross"] == 1 and verlauf[1]["kennzahlen"]["fenster"] == 73728


def test_zweiter_lauf_vergleicht_neues_modell_sieht_die_anderen(umgebung):
    benchmark.lauf(umgebung.wurzel, "kurz", [])
    benchmark.lauf(umgebung.wurzel, "kurz", ["72k"])
    bericht = _berichte()[-1].read_text(encoding="utf-8")
    assert "| gelöst | 2 | 2 | 2 |" in bericht and "| geloest |" not in bericht
    benchmark.lauf(umgebung.wurzel, "kurz", ["lokal/neu"])
    zeilen = _berichte()[-1].read_text(encoding="utf-8").split("\n")
    rest = zeilen[zeilen.index("## Andere Modelle, letzter Lauf kurz"):]
    turbo = [z for z in rest if z.startswith("| Turbo | ")]
    gross = [z for z in rest if z.startswith("| 72K | ")]
    assert len(turbo) == 1 and "| 1 von 2 |" in turbo[0] and len(gross) == 1 and "| 2 von 2 |" in gross[0]


def test_vorher_geladen(umgebung, monkeypatch):
    monkeypatch.setattr(Sitzung, "vorher", {"hand"})
    with pytest.raises(benchmark.BenchmarkFalsch, match="schon ein Modell geladen: hand"):
        benchmark.lauf(umgebung.wurzel, "kurz", [])
    assert umgebung.aufrufe == [] and _berichte() == []


def test_exit_4_und_130_ohne_bericht(umgebung, monkeypatch):
    for code, fehler in ((4, lmsteuerung.LmStudioFehler), (130, KeyboardInterrupt)):
        monkeypatch.setattr(benchmark, "laden",
                            lambda w, a, c=code: (AUFGABEN, lambda *x: (c, "", None), lambda s, p: None))
        with pytest.raises(fehler):
            benchmark.lauf(umgebung.wurzel, "lang", [])
    assert _berichte() == [] and benchmark.verlauf_lesen() == []


def test_falsche_art(umgebung):
    with pytest.raises(benchmark.BenchmarkFalsch):
        benchmark.lauf(umgebung.wurzel, "mittel", [])
    assert umgebung.aufrufe == []
