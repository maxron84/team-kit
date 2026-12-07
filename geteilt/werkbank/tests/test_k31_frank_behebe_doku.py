"""Abnahme K31, Stufe 10: Docstring und Kommentar von _behebe sagen, dass ein Abbruch der Suite (Strg+C) den Fix nur
zurücknimmt, wenn er oben liegt; sonst ändert sich nichts (HM-192)."""
import inspect

import frank


def test_docstring_nennt_oben():
    doc = " ".join(frank._behebe.__doc__.split())
    assert ("Bricht die Suite ab (Strg+C), ist der Fix zurückgenommen, wenn er oben liegt; sonst ändert sich nichts "
            "(HM-192), und der Abbruch geht weiter.") in doc


def test_kommentar_nennt_oben():
    quelle = inspect.getsource(frank._behebe)
    assert "# bricht die Suite ab (Strg+C): der Fix zurück, wenn er oben liegt (HM-192)" in quelle
