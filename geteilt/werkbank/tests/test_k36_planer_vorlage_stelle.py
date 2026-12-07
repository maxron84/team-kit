"""Abnahme K36, Stufe 3 (Entscheid des Owners K36): Die Anfrage nach einer Vorlage nennt dem 72K die Stelle eines neuen
Namens wie selbstpruefung.einsetzen; die alte Regel (ein neuer kommt ans Ende) ist weg, die anderen Regeln bleiben."""
import planer

NEU = ("Jeder ersetzt den gleichnamigen der Datei an seiner Stelle; ein neuer kommt hinter den Namen, der in deinem "
       "Code davor steht, sonst vor den danach, sonst ans Ende vor if __name__; ein neuer import ebenso unter den "
       "imports; eine geänderte Funktion steht ganz da.")


def test_vorlage_nennt_die_stelle():
    assert NEU in " ".join(planer.VORLAGE.split())


def test_alte_regel_ist_weg():
    text = " ".join(planer.VORLAGE.split())
    assert "ein neuer kommt ans Ende" not in text and "ein import zu den imports" not in text


def test_die_anderen_regeln_bleiben():
    text = " ".join(planer.VORLAGE.split())
    assert "Bei aendern nur ganze Namen oberster Ebene: Funktion, Klasse, Konstante oder import." in text
    assert "- Genau ein Codeblock, kein Test." in text and "- Zeilen höchstens 120 Zeichen." in text
