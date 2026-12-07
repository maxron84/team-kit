"""HM-216 (Rest von HM-214, Closeout K32): einsetzen setzt einen Knoten mit mehreren Namen genau einmal ein, an der
ersten ihrer Stellen; die anderen gleichnamigen Knoten fallen weg."""
import ast

import selbstpruefung


def test_gleiche_zuweisung_laesst_die_zeilen_danach_stehen():
    datei = "X = Y = [\n    1,\n    2,\n    3,\n]\ndef f():\n    return X\n"
    ergebnis = selbstpruefung.einsetzen(datei, "X = Y = [1, 2, 3]\n", False)
    assert ergebnis == "X = Y = [1, 2, 3]\ndef f():\n    return X\n"


def test_zwei_funktionen_eine_zuweisung():
    datei = "def a():\n    return 1\n\n\ndef b():\n    return 2\n"
    ergebnis = selbstpruefung.einsetzen(datei, "a = b = 42\n", False)
    assert ergebnis.count("a = b = 42") == 1
    assert "def a" not in ergebnis and "def b" not in ergebnis
    ast.parse(ergebnis)
