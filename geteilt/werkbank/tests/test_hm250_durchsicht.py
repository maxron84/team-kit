"""HM-250: Der Bericht der Durchsicht ersetzt ein | im Text einer Zeile mit Marke durch / (Docstring von bericht:
"ein | im Text wird zu /"). Reproducer vom Finder, xfail strict bis zum Fix; die Marke steht zusammengesetzt, damit
die Durchsicht diese Datei nicht trifft (wie in tests/test_bl36_durchsicht_suche.py)."""
import pytest

import durchsicht

MARKE = "alt oder " + "neu"


def test_ein_strich_im_text_einer_marke_wird_zum_schraegstrich():
    text = durchsicht.bericht("T", [], [], [("tests/test_a.py", 2, f"# K26: {MARKE} | x")])
    assert f"| tests/test_a.py | 2 | # K26: {MARKE} / x |\n" in text
    assert text.endswith("\n## Tests mit Marke\n\n| Datei | Zeile | Text |\n|---|---|---|\n"
                         f"| tests/test_a.py | 2 | # K26: {MARKE} / x |\n")
