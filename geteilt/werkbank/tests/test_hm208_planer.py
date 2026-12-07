"""HM-208 (Rest von HM-198, Closeout K31): schnitt_lesen nennt auch bei falscher Zahl der Zeilen neu: oder aendern:
jeden Namen aus funktion:, der keiner ist."""
import pytest

import planer


def test_namen_auch_ohne_datei_geprueft(tmp_path):
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen("## Stufe 1 — Test\nfunktion: a b\ninhalt: x\n", str(tmp_path))
    meldung = str(e.value)
    assert "genau eine Zeile neu: oder aendern:, gefunden 0" in meldung
    assert "funktion a b ist kein Name" in meldung
