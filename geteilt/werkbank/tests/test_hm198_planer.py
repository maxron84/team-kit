import pytest

import planer


def test_schnitt_lesen_meldet_samtliche_fehler(tmp_path):
    """HM-198: Schnitt ohne neu:/aendern: und mit leerem Inhalt nennt beide Fehler."""
    text = "## Stufe 1 \u2014 Test\ninhalt: \n"
    with pytest.raises(planer.NichtInForm) as exc_info:
        planer.schnitt_lesen(text, str(tmp_path))
    meldung = str(exc_info.value)
    assert "genau eine Zeile neu: oder aendern:, gefunden 0" in meldung
    assert "Titel oder inhalt fehlt" in meldung
