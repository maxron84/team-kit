"""Abnahme K19, Stufe 6 (BL-8, Platz 8 Teil 2): Der Bericht nennt das Sieb und zählt je Art, was es aussortiert hat:
zu groß oder ohne Größe. Ohne raus wie bisher, ohne Zeile „Ausgesiebt“."""
from datetime import date

import ausschau


def _zeile(art="Sprache", datei=None, modell="a/b"):
    return {"quelle": "HF", "modell": modell, "neu": date(2026, 10, 26), "parameter": None, "fenster": 262144,
            "datei": datei, "bild": False, "art": art, "lizenz": None, "de": False, "hf": None}


def test_kopf_nennt_das_sieb():
    text = ausschau.bericht([], date(2026, 11, 3), [])
    assert ("Gesiebt: nur was ganz auf die 5080 passt, Datei höchstens 13,3 GB; ohne Datei geschätzt mit "
            "3,5 Bit je Parameter. Heruntergeladen wird nur auf Wort des Menschen.") in text
    assert "Gesiebt wird noch nicht" not in text and "Ausgesiebt" not in text


def test_ausgesiebt_je_art():
    raus = [_zeile(datei=20000000000, modell="g/1"), _zeile(datei=14000000000, modell="g/2"), _zeile(modell="o/1"),
            _zeile(art="Decision", modell="d/1")]
    text = ausschau.bericht([_zeile(datei=5000000000)], date(2026, 11, 3), [], raus)
    assert "## Sprache (1)\n\nAusgesiebt: 2 zu groß, 1 ohne Größe.\n\n| Quelle |" in text
    assert "## Embedding (0)\n\nKeine neuen Modelle." in text
    assert "## Decision (0)\n\nAusgesiebt: 0 zu groß, 1 ohne Größe.\n\nKeine neuen Modelle." in text
    assert "g/1" not in text and "o/1" not in text and "d/1" not in text
