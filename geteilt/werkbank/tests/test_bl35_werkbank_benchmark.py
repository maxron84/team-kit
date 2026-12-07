"""Abnahme K28, Stufe 17 (BL-35): Das Verb benchmark reicht Art und Modelle an benchmark.lauf weiter und druckt die
Meldung; Exit 0, 3 bei BenchmarkFalsch, 4 bei LM Studio, 1 bei OSError, 130 bei Strg+C."""
import pytest

import benchmark
import lmsteuerung
import werkbank


def test_verb_reicht_art_und_modelle_durch(monkeypatch, capsys):
    aufrufe = []

    def lauf(wurzel, art, namen):
        aufrufe.append((art, namen))
        return 0, "Benchmark kurz: x.md"

    monkeypatch.setattr(benchmark, "lauf", lauf)
    assert werkbank.main(["benchmark", "kurz"]) == 0
    assert werkbank.main(["benchmark", "lang", "turbo", "lokal/neu"]) == 0
    assert aufrufe == [("kurz", []), ("lang", ["turbo", "lokal/neu"])]
    assert "Benchmark kurz: x.md" in capsys.readouterr().out


@pytest.mark.parametrize("fehler, code", [(benchmark.BenchmarkFalsch("Art 'mittel'"), 3),
                                           (lmsteuerung.LmStudioFehler("Sperre belegt"), 4),
                                           (OSError("Platte voll"), 1), (KeyboardInterrupt(), 130)])
def test_fehler_und_exit(monkeypatch, capsys, fehler, code):
    def lauf(wurzel, art, namen):
        raise fehler

    monkeypatch.setattr(benchmark, "lauf", lauf)
    assert werkbank.main(["benchmark", "mittel"]) == code
    fehlertext = capsys.readouterr().err
    assert ("werkbank: benchmark: " in fehlertext) == (code != 130)
