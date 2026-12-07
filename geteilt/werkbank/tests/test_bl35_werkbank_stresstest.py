"""Abnahme K27, Stufe 19 (BL-35): Das Verb stresstest reicht Komponenten und --minuten (Vorgabe 20) an stresstest.lauf
weiter und druckt die Meldung; Exit 0 grün, 6 rot, 3 bei StresstestFalsch, 4 bei LM Studio, 1 bei OSError, 130 bei
Strg+C."""
import pytest

import lmsteuerung
import stresstest
import werkbank


def test_verb_reicht_namen_und_minuten_durch(monkeypatch, capsys):
    aufrufe = []

    def lauf(wurzel, namen, minuten):
        aufrufe.append((namen, minuten))
        return 0, "Stresstest grün: x.md"

    monkeypatch.setattr(stresstest, "lauf", lauf)
    assert werkbank.main(["stresstest"]) == 0
    assert werkbank.main(["stresstest", "karte", "platte", "--minuten", "3"]) == 0
    assert aufrufe == [([], 20), (["karte", "platte"], 3.0)]
    assert "Stresstest grün: x.md" in capsys.readouterr().out


def test_rot_ist_exit_6(monkeypatch, capsys):
    monkeypatch.setattr(stresstest, "lauf", lambda wurzel, namen, minuten: (6, "Stresstest rot: y.md"))
    assert werkbank.main(["stresstest"]) == 6
    assert "Stresstest rot: y.md" in capsys.readouterr().out


@pytest.mark.parametrize("fehler, code", [(stresstest.StresstestFalsch("unbekannt: gpu"), 3),
                                           (lmsteuerung.LmStudioFehler("Sperre belegt"), 4),
                                           (OSError("Platte voll"), 1), (KeyboardInterrupt(), 130)])
def test_fehler_und_exit(monkeypatch, capsys, fehler, code):
    def lauf(wurzel, namen, minuten):
        raise fehler

    monkeypatch.setattr(stresstest, "lauf", lauf)
    assert werkbank.main(["stresstest", "karte"]) == code
    fehlertext = capsys.readouterr().err
    assert ("werkbank: stresstest: " in fehlertext) == (code != 130)
