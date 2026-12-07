"""Abnahme K29, Stufe 16 (BL-36): Der Docstring von erste_abweichung nennt den Fall vor Zeile 1 (Closeout HM-160);
der Kommentar über den Plätzen in modellwahl nennt sie nach Zweck, nicht mehr ihre Herkunft aus K11."""
from pathlib import Path

import aenderung

WURZEL = Path(__file__).resolve().parent.parent


def test_docstring_von_erste_abweichung():
    assert "vor Zeile 1" in aenderung.erste_abweichung.__doc__


def test_kommentar_zu_den_plaetzen():
    text = (WURZEL / "modellwahl.py").read_text(encoding="utf-8")
    assert "stammen aus K11" not in text
    assert "# Die Plätze nach Zweck (K29, BL-36): Turbo mit 44K und groß mit 72K." in text
