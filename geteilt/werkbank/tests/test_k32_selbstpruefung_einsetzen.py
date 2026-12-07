"""Abnahme K32, Stufe 7: selbstpruefung.einsetzen setzt eine Vorlage in ihre Datei: bei neu der Code allein, sonst
ersetzt jeder Name den gleichnamigen an seiner Stelle (Dekoratoren eingeschlossen), ein neuer Name oder import kommt
seit K36 hinter seinen Vorgänger gleicher Art im Code, ein Docstring ersetzt den alten; Einrückung und CRLF fallen
weg; etwas anderes oberster Ebene oder kein Python ist EinsetzenFalsch."""
import pytest

import selbstpruefung

DATEI = '"""Alt."""\nimport os\n\nX = 1\n\n\n@staticmethod\ndef f():\n    return 1\n\n\ndef g():\n    return 2\n'


def test_neu_ist_der_code_allein():
    assert selbstpruefung.einsetzen("egal", "    def f():\n        return 3\n", True) == "def f():\n    return 3\n"


def test_name_an_seiner_stelle_und_neuer_hinter_seinen_vorgaenger():
    code = "def f():\n    return 10\n\n\ndef h():\n    return 30\n"
    assert selbstpruefung.einsetzen(DATEI, code, False) == (
        '"""Alt."""\nimport os\n\nX = 1\n\n\ndef f():\n    return 10\n\n\ndef h():\n    return 30\n\n\n'
        "def g():\n    return 2\n")


def test_import_nach_dem_letzten_und_docstring_ersetzt():
    code = '"""Neu."""\nimport os\nimport re\n\n\nX = 2\n'
    assert selbstpruefung.einsetzen(DATEI, code, False) == (
        '"""Neu."""\nimport os\nimport re\n\nX = 2\n\n\n@staticmethod\ndef f():\n    return 1\n\n\n'
        "def g():\n    return 2\n")


def test_eingerueckt_und_crlf():
    assert selbstpruefung.einsetzen(DATEI.replace("\n", "\r\n"), "    X = 5\r\n", False) == DATEI.replace(
        "X = 1", "X = 5")


def test_ohne_docstring_und_import_beides_an_den_anfang():
    assert selbstpruefung.einsetzen("X = 1\n", '"""Doc."""\nimport os\n', False) == '"""Doc."""\nimport os\nX = 1\n'


@pytest.mark.parametrize("code", ["print(1)\n", "if True:\n    x = 1\n", "x, y = 1, 2\n"])
def test_anderes_oberster_ebene(code):
    with pytest.raises(selbstpruefung.EinsetzenFalsch, match="oberster Ebene"):
        selbstpruefung.einsetzen(DATEI, code, False)


def test_kein_python():
    with pytest.raises(selbstpruefung.EinsetzenFalsch, match="Code ist kein Python"):
        selbstpruefung.einsetzen(DATEI, "def (:\n", False)
    with pytest.raises(selbstpruefung.EinsetzenFalsch, match="Datei ist kein Python"):
        selbstpruefung.einsetzen("def (:\n", "X = 1\n", False)
