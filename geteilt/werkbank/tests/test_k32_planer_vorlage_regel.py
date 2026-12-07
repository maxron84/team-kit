"""Abnahme K32, Stufe 9: Die Anfrage nach einer Vorlage verlangt bei aendern nur ganze Namen oberster Ebene, die das
Programm an die Stelle des gleichnamigen setzt; die Platzwahl direkt nach oder vor einer Zeile fällt weg."""
import planer


def test_vorlage_verlangt_ganze_namen():
    text = " ".join(planer.VORLAGE.split())
    assert "Bei aendern nur ganze Namen oberster Ebene: Funktion, Klasse, Konstante oder import." in text
    assert "Jeder ersetzt den gleichnamigen der Datei an seiner Stelle; ein neuer kommt hinter den Namen" in text
    assert "eine geänderte Funktion steht ganz da" in text
    assert "direkt nach oder direkt vor" not in text
    assert "**Umsetzung:**" in text and "Zeichen für Zeichen" in text
