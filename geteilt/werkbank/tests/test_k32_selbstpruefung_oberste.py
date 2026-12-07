"""Abnahme K32, Stufe 6: selbstpruefung.oberste nennt je Knoten oberster Ebene import, doc (nur als erster), name
(Funktion, Klasse, Konstante, auch mit Annotation, mehrere Ziele nur als Namen) oder None; EinsetzenFalsch ist eine
Ausnahme."""
import ast

import selbstpruefung

CODE = ('"""Doc."""\nimport os\nfrom pathlib import Path\nX = 1\nY: int = 2\na = b = 3\nx, y = 1, 2\n'
        'def f():\n    pass\nasync def g():\n    pass\nclass K:\n    pass\nprint(1)\nif X:\n    pass\n"""spaet"""\n')


def test_arten():
    koerper = ast.parse(CODE).body
    assert [selbstpruefung.oberste(k, i == 0) for i, k in enumerate(koerper)] == [
        "doc", "import", "import", "name", "name", "name", None, "name", "name", "name", None, None, None]


def test_docstring_nur_als_erster():
    knoten = ast.parse('"""Doc."""\n').body[0]
    assert selbstpruefung.oberste(knoten) is None and selbstpruefung.oberste(knoten, True) == "doc"


def test_einsetzen_falsch_ist_eine_ausnahme():
    assert issubclass(selbstpruefung.EinsetzenFalsch, Exception)
