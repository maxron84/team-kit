"""Abnahme K36, Stufe 2 (Entscheid des Owners K36): selbstpruefung.einsetzen setzt einen neuen Namen und einen neuen import
an die Stelle der Vorlage: hinter den Vorgänger gleicher Art, den die Datei vor dem Startblock hat, sonst vor den
Nachfolger, sonst ans Ende vor den Startblock (ein import nach den letzten import); neue Knoten an derselben Stelle
in der Folge des Codes; zeigt der Code einen Namen mehrmals, gilt der letzte."""
import selbstpruefung

DATEI = ('"""Mod."""\nimport bau\nimport lmrest\n\nX = 1\n\n\ndef main():\n    return 0\n\n\n'
         'if __name__ == "__main__":\n    main()\n')


def _ein(code):
    return selbstpruefung.einsetzen(DATEI, code, False)


def test_import_hinter_seinen_vorgaenger():
    assert _ein("import bau\nimport interview\nimport lmrest\n") == DATEI.replace(
        "import bau\n", "import bau\nimport interview\n")


def test_import_vor_seinen_nachfolger():
    assert _ein("import interview\nimport lmrest\n") == DATEI.replace("import bau\n", "import bau\nimport interview\n")


def test_import_ohne_nachbarn_nach_dem_letzten():
    assert _ein("import interview\n") == DATEI.replace("import lmrest\n", "import lmrest\nimport interview\n")


def test_name_hinter_seinen_vorgaenger():
    assert _ein("X = 2\n\n\ndef _neu():\n    return 1\n") == DATEI.replace(
        "X = 1\n", "X = 2\n\n\ndef _neu():\n    return 1\n")


def test_name_vor_seinen_nachfolger():
    code = "def _neu():\n    return 1\n\n\ndef main():\n    return 2\n"
    assert _ein(code) == DATEI.replace("def main():\n    return 0\n", code)


def test_ohne_nachbarn_vor_den_startblock():
    assert _ein("def _neu():\n    return 1\n") == DATEI.replace(
        "if __name__", "def _neu():\n    return 1\n\n\nif __name__")


def test_ohne_startblock_ans_ende():
    assert selbstpruefung.einsetzen("def f():\n    return 1\n", "def g():\n    return 2\n", False) == (
        "def f():\n    return 1\n\n\ndef g():\n    return 2\n")


def test_neue_in_der_folge_des_codes():
    code = "def a():\n    pass\n\n\ndef b():\n    pass\n\n\ndef main():\n    return 0\n"
    assert _ein(code) == DATEI.replace("def main", "def a():\n    pass\n\n\ndef b():\n    pass\n\n\ndef main")


def test_nachbar_nur_gleicher_art():
    assert _ein("import interview\n\n\ndef _neu():\n    pass\n") == DATEI.replace(
        "import lmrest\n", "import lmrest\nimport interview\n").replace(
        "if __name__", "def _neu():\n    pass\n\n\nif __name__")


def test_nachbar_hinter_dem_startblock_zaehlt_nicht():
    datei = 'import os\nif __name__ == "__main__":\n    pass\nimport spaet\n\n\ndef spaet_f():\n    pass\n'
    ergebnis = selbstpruefung.einsetzen(datei, "def spaet_f():\n    pass\n\n\ndef neu():\n    pass\n", False)
    assert ergebnis.index("def neu") < ergebnis.index("if __name__")
    ergebnis = selbstpruefung.einsetzen(datei, "import spaet\nimport neu\n", False)
    assert ergebnis.startswith("import os\nimport neu\nif __name__")


def test_derselbe_name_zweimal_der_letzte_gilt():
    code = "def main():\n    x = 1\n    return x\n\n\ndef main():\n    return 2\n"
    assert _ein(code) == DATEI.replace("def main():\n    return 0\n", "def main():\n    return 2\n")


def test_docstring_nennt_die_stelle():
    doc = " ".join(selbstpruefung.einsetzen.__doc__.split())
    assert "Ein neuer Name kommt an die Stelle der Vorlage (K36, Entscheid des Owners)" in doc
    assert "ohne beide ans Ende, vor den Startblock" in doc
    assert "zeigt der Code einen Namen mehrmals, gilt der letzte" in doc
