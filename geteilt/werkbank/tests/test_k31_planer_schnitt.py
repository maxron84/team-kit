"""Abnahme K31, Stufe 14: schnitt_lesen liest je Stufe Überschrift, neu: oder aendern:, funktion: und inhalt: aus der
Antwort (Gedankenstrich, Doppelpunkt, Bindestrich, Backticks); NichtInForm nennt alle Fehler. schnitt_text schreibt den
Schnitt für die nächsten Anfragen."""
import pytest

import planer

S = chr(0x2014)
ANTWORT = (f"Hier der Schnitt.\n\n## Stufe 1 {S} Die Fragen\nneu: `src/interview.py`\n"
           "inhalt: Konstanten und fragen.\n\n### Stufe 2: Das Verb\naendern: src/werkbank.py\n"
           "funktion: `_interview`, _parser, main\ninhalt: Das Verb interview.\n")


def _wurzel(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "werkbank.py").write_text("x = 1\n", encoding="utf-8")
    return tmp_path


def test_schnitt(tmp_path):
    schnitt = planer.schnitt_lesen(ANTWORT, _wurzel(tmp_path))
    assert schnitt == [
        {"nr": 1, "titel": "Die Fragen", "datei": "src/interview.py", "neu": True, "funktionen": [],
         "inhalt": "Konstanten und fragen."},
        {"nr": 2, "titel": "Das Verb", "datei": "src/werkbank.py", "neu": False,
         "funktionen": ["_interview", "_parser", "main"], "inhalt": "Das Verb interview."}]
    assert planer.schnitt_text(schnitt) == (
        f"## Stufe 1 {S} Die Fragen\nneu: src/interview.py\ninhalt: Konstanten und fragen.\n"
        f"## Stufe 2 {S} Das Verb\naendern: src/werkbank.py\nfunktion: _interview, _parser, main\n"
        "inhalt: Das Verb interview.\n")


def test_spaetere_stufe_aendert_die_neue_datei(tmp_path):
    antwort = ANTWORT + "## Stufe 3 - Mehr\naendern: src/interview.py\nfunktion: lesen\ninhalt: lesen.\n"
    assert planer.schnitt_lesen(antwort, _wurzel(tmp_path))[2]["titel"] == "Mehr"


@pytest.mark.parametrize("antwort, teil", [
    ("Kein Schnitt.", "keine Stufe"),
    ("## Stufe 2: X\nneu: src/a.py\ninhalt: a\n", "nicht 1 bis n"),
    ("## Stufe 1: X\ninhalt: a\n", "genau eine Zeile neu: oder aendern:"),
    ("## Stufe 1: X\nneu: src/a.py\naendern: src/werkbank.py\nfunktion: f\ninhalt: a\n", "gefunden 2"),
    ("## Stufe 1: X\nneu: lib/a.py\ninhalt: a\n", "keine Datei src/<name>.py"),
    ("## Stufe 1: X\nneu: src/werkbank.py\ninhalt: a\n", "gibt es schon"),
    # ein Verschreiber für src/werkbank.py; heißt keine Datei ähnlich, ist sie neu (Welle S98, Kit-BL-698)
    ("## Stufe 1: X\naendern: src/werkbanc.py\nfunktion: f\ninhalt: a\n", "gibt es nicht"),
    ("## Stufe 1: X\naendern: src/werkbank.py\ninhalt: a\n", "ohne Zeile funktion"),
    ("## Stufe 1: X\naendern: src/werkbank.py\nfunktion: a-b\ninhalt: a\n", "ist kein Name"),
    ("## Stufe 1: X\nneu: src/a.py\n", "Titel oder inhalt fehlt"),
])
def test_formfehler(tmp_path, antwort, teil):
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(antwort, _wurzel(tmp_path))
    assert teil in str(e.value)


def test_alle_fehler_zusammen(tmp_path):
    antwort = "".join(f"## Stufe {n}: X\nneu: src/a{n}.py\ninhalt: a\n" for n in range(1, 14)) + "## Stufe 15: Y\n"
    with pytest.raises(planer.NichtInForm) as e:
        planer.schnitt_lesen(antwort, _wurzel(tmp_path))
    assert "14 Stufen, höchstens 12" in str(e.value) and "nicht 1 bis n" in str(e.value)
