"""HM-94: eine riesige ganze Zahl aus fremden Daten (Größe, Parameter) bricht den Bericht nicht mit OverflowError ab."""
from datetime import date

import ausschau


def test_riesige_zahl_laesst_bericht_bestehen():
    z = {"quelle": "HF", "modell": "a/b", "neu": date(2026, 11, 1), "parameter": 10 ** 400,
         "fenster": 10 ** 400, "datei": 10 ** 400, "bild": False, "art": "Sprache", "lizenz": None,
         "de": False, "hf": None}
    text = ausschau.bericht([z], date(2026, 11, 3), ["q"])
    assert "a/b" in text


def test_riesige_zahl_aus_fremden_daten_gilt_als_unlesbar():
    assert ausschau._ganz(10 ** 400) is None
    assert ausschau._ganz(10 ** 18) == 10 ** 18
