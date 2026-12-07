"""Abnahme K20, Stufe 2 (BL-9): interview.lesen liest die Antworten der Fragen-Datei. Offen sind die leeren
Pflichtfragen 1, 2, 3 und 5; Formfehler kommen alle zusammen laut als InterviewFalsch."""
import pytest

import interview

VOLL = ("Ein Werkzeug fuer Notizen", "kommandozeile", "python 3, C# 2, delphi 1", "objektorientiert", "Stark", "")


def _datei(*antworten):
    teile = interview.fragen().split("Antwort:\n")
    assert len(teile) == 7
    text = teile[0]
    for antwort, teil in zip(antworten, teile[1:]):
        text += "Antwort:\n" + (antwort + "\n" if antwort else "") + teil
    return text


def test_alle_pflichtantworten():
    daten, offen = interview.lesen(_datei(*VOLL))
    assert offen == []
    assert daten == {"aufgabe": "Ein Werkzeug fuer Notizen", "plattform": "kommandozeile",
                     "kenntnis": {"python": 3, "csharp": 2}, "unbekannt": ["delphi"],
                     "vorlieben": "objektorientiert", "gewicht": "stark", "entscheid": ""}


def test_offen_sind_leere_pflichtfragen():
    assert interview.lesen(interview.fragen())[1] == [1, 2, 3, 5]
    assert interview.lesen(_datei("Aufgabe", "", "python 3", "", "", ""))[1] == [2, 5]


def test_schreibweisen_und_entscheid():
    daten, _ = interview.lesen(_datei("A", " `Mobil` ", "c++ 1\nkotlin 0", "", "wenig", "`Kotlin`"))
    assert daten["plattform"] == "mobil" and daten["gewicht"] == "wenig" and daten["entscheid"] == "kotlin"
    assert daten["kenntnis"] == {"cpp": 1, "kotlin": 0} and daten["unbekannt"] == []
    daten, offen = interview.lesen(_datei("A", "daten", "keine", "", "mittel", "c#"))
    assert daten["kenntnis"] == {} and daten["entscheid"] == "csharp" and offen == []


@pytest.mark.parametrize("antworten, teil", [
    (("A", "spiel", "python 3", "", "stark", ""), "2. Zielplattform"),
    (("A", "daten", "python 4", "", "stark", ""), "3. 'python 4'"),
    (("A", "daten", "python", "", "stark", ""), "3. 'python'"),
    (("A", "daten", "python 3, Python 2", "", "stark", ""), "3. python doppelt"),
    (("A", "daten", "c# 2, csharp 3", "", "stark", ""), "3. csharp doppelt"),
    (("A", "daten", "python 3", "", "sehr", ""), "5. Gewicht"),
    (("A", "daten", "python 3", "", "stark", "delphi"), "6. Entscheid"),
])
def test_formfehler_laut(antworten, teil):
    with pytest.raises(interview.InterviewFalsch) as e:
        interview.lesen(_datei(*antworten))
    assert teil in str(e.value)


def test_alle_fehler_zusammen():
    with pytest.raises(interview.InterviewFalsch) as e:
        interview.lesen(_datei("A", "spiel", "python 9", "", "sehr", "delphi"))
    for teil in ("2. Zielplattform", "3. 'python 9'", "5. Gewicht", "6. Entscheid"):
        assert teil in str(e.value), teil
