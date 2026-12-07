"""Abnahme K32, Stufe 11: runde_lesen liest die Antwort einer Runde: Urteil Vorlage oder Test (auch fett, Leerzeilen
davor zählen nicht), Grund mit Text, bei Vorlage der neue Text nach vorlage_lesen; RUNDE verlangt genau das, RUNDEN
ist 2."""
import pytest

import planer

Z = "`" * 3
VORLAGE = f"**Umsetzung:** neu.\n\n{Z}python\ndef f():\n    return 2\n{Z}"


def test_urteil_vorlage():
    text = f"\n\nUrteil: Vorlage\nGrund: Der Auftrag sagt 2.\n\n{VORLAGE}\n"
    assert planer.runde_lesen(text, neu=False) == ("Vorlage", "Der Auftrag sagt 2.", VORLAGE)


def test_urteil_test_fett():
    assert planer.runde_lesen("**Urteil:** Test\n**Grund:** Der Test zählt falsch.\n") == (
        "Test", "Der Test zählt falsch.", None)


@pytest.mark.parametrize("text, teil", [
    ("Urteil: vielleicht\nGrund: x\n", "Urteil: Vorlage oder Urteil: Test"),
    ("Urteil: Test\n", "Grund: mit einem Satz"),
    (f"Urteil: Vorlage\nGrund: x\n{Z}python\nprint(1)\n{Z}\n", "Zeile 1 des Codes")])
def test_nicht_in_form(text, teil):
    with pytest.raises(planer.NichtInForm) as e:
        planer.runde_lesen(text, neu=False)
    assert teil in str(e.value)


def test_runde_und_runden():
    assert planer.RUNDEN == 2
    text = " ".join(planer.RUNDE.split())
    assert "Urteil: Vorlage" in text and "Grund:" in text and "Testschreiber" in text
