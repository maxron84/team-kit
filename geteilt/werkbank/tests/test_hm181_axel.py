"""Reproducer für HM-181 (Rest von HM-176, Closeout K29): Im Zweig gruen von pruefen steht nur die Rückgabe der
leeren Liste. Einen Abnahmetest, der ohne Fix grün ist, lehnt im grünen Pfad weiter frank._urteil ab."""
import ast
import inspect
import textwrap

import axel
import frank

GRUEN = {"code": 0, "ausgabe": "1 passed in 0.01s", "gesammelt": 1, "bestanden": 1, "gescheitert": 0, "fehler": 0,
         "uebersprungen": 0, "an_sich": []}


def _zweig_gruen():
    baum = ast.parse(textwrap.dedent(inspect.getsource(axel.pruefer)))
    pruefen = next(k for k in ast.walk(baum) if isinstance(k, ast.FunctionDef) and k.name == "pruefen")
    return next(k for k in ast.walk(pruefen)
                if isinstance(k, ast.If) and isinstance(k.test, ast.Name) and k.test.id == "gruen")


def test_zweig_gruen_gibt_nur_die_leere_liste_zurueck():
    zweig = _zweig_gruen()
    assert len(zweig.body) == 1
    assert isinstance(zweig.body[0], ast.Return)
    assert isinstance(zweig.body[0].value, ast.List) and zweig.body[0].value.elts == []


def test_gruener_abnahmetest_scheitert_im_gruenen_pfad_an_urteil(tmp_path, monkeypatch):
    monkeypatch.setattr(frank, "_laufen", lambda wurzel, inhalt, ziel: dict(GRUEN))
    pruefen, treffer = axel.pruefer(tmp_path, "tests/test_neu.py", None, [], ["src/mod.py"], None, gruen=True)
    fehler = pruefen("def test_x():\n    assert True\n")
    assert len(fehler) == 1
    assert fehler[0].startswith("Der Test schlägt ohne Fix nicht fehl (Code 0)")
    assert treffer == {}
