"""Abnahme K32, Stufe 10: vorlage_lesen mit neu=False (eine Stufe aendern) lehnt jede Zeile oberster Ebene ab, die
keine Funktion, Klasse, Konstante, kein import und kein Docstring des Moduls ist; ohne neu oder mit neu=True bleibt
es, wie es war."""
import pytest

import planer

Z = "`" * 3


def _text(code):
    return f"**Umsetzung:** so. Alles andere bleibt, wie es ist.\n\n{Z}python\n{code}{Z}\n"


def test_ganze_namen_gehen():
    text = _text('"""Doc."""\nimport os\nX = 1\n\n\ndef f():\n    return X\n\n\nclass K:\n    pass\n')
    assert planer.vorlage_lesen(text, neu=False) == text.strip()


def test_anderes_oberster_ebene_geht_nicht():
    text = _text("def f():\n    return 1\n\n\nprint(f())\nif True:\n    f()\n")
    with pytest.raises(planer.NichtInForm) as e:
        planer.vorlage_lesen(text, neu=False)
    meldung = str(e.value)
    assert "Zeile 5 des Codes: bei aendern nur ganze Namen oberster Ebene" in meldung
    assert "Zeile 6 des Codes" in meldung


def test_neu_und_ohne_argument_wie_bisher():
    text = _text("print(1)\n")
    assert planer.vorlage_lesen(text) == text.strip() == planer.vorlage_lesen(text, neu=True)
