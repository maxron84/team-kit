"""HM-217 (Rest von HM-216, Aushärtung K33): Der Docstring von einsetzen nennt die Regel für einen Knoten mit
mehreren Namen."""
import selbstpruefung

SATZ = ("Bindet ein Knoten des Codes mehrere Namen, steht er an der ersten ihrer Stellen in der Datei, und die anderen "
        "gleichnamigen Knoten fallen weg")


def test_docstring_nennt_mehrere_namen():
    assert SATZ in " ".join(selbstpruefung.einsetzen.__doc__.split())
