"""Abnahme K32, Stufe 13: pruefe_stufe liest den Abnahmetest der Stufe aus dem Plan (oder nimmt den übergebenen) und
fährt ihn gegen die Vorlagen der Stufen 1 bis n in einer Wegwerf-Kopie; fehlt er, PlanFalsch. Echte pytest-Läufe
unter tmp_path."""
import pytest

import bauauftrag
import planer

S = chr(0x2014)
Z = "`" * 3
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\npythonpath = ["src"]\n'
A = {"pfad": "plans/team-kaskade-20-x/auftrag.md", "plan": "plans/team-kaskade-20-x.md", "n": 20,
     "kopf": {"Plan": "Kaskade 20 " + S + " X", "Typ": "Bau", "Auftrag": "BL-9", "Vorbild": "keins"},
     "rumpf": "## Lage\n\nNeu."}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/eins.py", "neu": True, "funktionen": [], "inhalt": "f."},
           {"nr": 2, "titel": "Zwei", "datei": "src/a.py", "neu": False, "funktionen": ["g"], "inhalt": "g."}]
TEXTE = [f"**Umsetzung:** neu.\n\n{Z}python\ndef f():\n    return 1\n{Z}",
         f"**Umsetzung:** g ganz.\n\n{Z}python\n    def g():\n        return 2\n{Z}"]
TEST = "from a import g\nfrom eins import f\n\n\ndef test_fg():\n    assert (f(), g()) == (1, 2)\n"


@pytest.fixture
def projekt(tmp_path):
    wurzel = tmp_path / "projekt"
    (wurzel / "src").mkdir(parents=True)
    (wurzel / "pyproject.toml").write_text(PYPROJECT, encoding="utf-8")
    (wurzel / "src" / "a.py").write_text("def g():\n    return 0\n", encoding="utf-8")
    (wurzel / "plans").mkdir()
    (wurzel / A["plan"]).write_text(planer.plan_text(A, SCHNITT, TEXTE, ["naht: g: liefert 2."]), encoding="utf-8")
    return wurzel


def test_gruen_gegen_die_vorlagen(projekt):
    quelle = projekt / bauauftrag.lies(projekt, A["plan"], 2).abnahme[0].quelle
    quelle.parent.mkdir(parents=True)
    quelle.write_text(TEST, encoding="utf-8")
    gruen, ausgabe, test = planer.pruefe_stufe(projekt, A["plan"], SCHNITT, TEXTE, 2)
    assert gruen and test == TEST, ausgabe[-300:]
    assert (projekt / "src" / "a.py").read_text(encoding="utf-8") == "def g():\n    return 0\n"


def test_der_uebergebene_test_gilt(projekt):
    rot = TEST.replace("(1, 2)", "(1, 3)")
    gruen, ausgabe, test = planer.pruefe_stufe(projekt, A["plan"], SCHNITT, TEXTE, 2, rot)
    assert not gruen and test == rot and "assert" in ausgabe


def test_nur_die_vorlagen_bis_zur_stufe(projekt):
    nur_eins = "from a import g\nfrom eins import f\n\n\ndef test_g():\n    assert (f(), g()) == (1, 0)\n"
    gruen, ausgabe, _ = planer.pruefe_stufe(projekt, A["plan"], SCHNITT, TEXTE, 1, nur_eins)
    assert gruen, ausgabe[-300:]


def test_ohne_test_planfalsch(projekt):
    with pytest.raises(planer.PlanFalsch, match="Abnahmetest Stufe 2 fehlt"):
        planer.pruefe_stufe(projekt, A["plan"], SCHNITT, TEXTE, 2)
