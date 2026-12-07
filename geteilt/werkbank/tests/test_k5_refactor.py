"""K5 Stufe 4 (plans/team-kaskade-5-benchmarks.md): Refactoring (aider) — ohne Karte.
Testdaten: nachgebaute Aufgaben im Format von aider-refactor; Knotenzahlen mit ast.walk gezählt."""
from k5_hilfe import abnahme_einsetzen, aufgaben, baue, pytest_code, repo, sieben

ORT = "aider-refactor/refactor-benchmark"


def _test(quelle, methode, mk, klasse, kk):
    return (f'\nimport unittest\nfrom benchmark.refactor_tools import verify_refactor\nfrom pathlib import Path\n\n'
            f'class TheTest(unittest.TestCase):\n    def test_{methode}(self):\n'
            f'        fname = Path(__file__).parent / "{quelle}.py"\n        method = "{methode}"\n'
            f'        method_children = {mk}\n\n        class_name = "{klasse}"\n        class_children = {kk}\n\n'
            f'        verify_refactor(fname, method, method_children, class_name, class_children)\n\n'
            f'if __name__ == "__main__":\n    unittest.main()\n')


def _anleitung(methode, klasse):
    return (f"# Refactor {klasse}.{methode}\n\nRefactor the `{methode}` method in the `{klasse}` class to be a stand "
            f"alone, top level function.\nName the new function `{methode}`, exactly the same name as the existing "
            f"method.\nUpdate any existing `self.{methode}` calls to work with the new `{methode}` function.\n")


HILFE = ("summe = x + y\n{e}produkt = x * y\n{e}if summe > produkt:\n{e}    return summe - produkt\n"
         "{e}return produkt - summe\n")
RECHNER = ("class Rechner:\n    def __init__(self, start):\n        self.wert = start\n\n"
           "    def hilfe(self, x, y):\n        " + HILFE.format(e="        ") +
           "\n    def rechne(self, x):\n        self.wert = self.hilfe(self.wert, x)\n        return self.wert\n")
RECHNER_NEU = ("class Rechner:\n    def __init__(self, start):\n        self.wert = start\n\n"
               "    def rechne(self, x):\n        self.wert = hilfe(self.wert, x)\n        return self.wert\n\n\n"
               "def hilfe(x, y):\n    " + HILFE.format(e="    "))
RECHNER_BEIDES = RECHNER + "\n\ndef hilfe(x, y):\n    " + HILFE.format(e="    ")
RECHNER_WEG = ("class Rechner:\n    def __init__(self, start):\n        self.wert = start\n\n"
               "    def rechne(self, x):\n        self.wert = self.wert + x\n        return self.wert\n")
# mehrzeilige Signatur, die Methode wird als Wert weitergegeben
FORM = ("class Form:\n    def __init__(self, felder):\n        self.felder = felder\n\n"
        "    def pruefe(\n        self,\n        wert,\n        grenze=10,\n    ):\n"
        "        if wert is None:\n            return False\n        if wert > grenze:\n            return False\n"
        "        return wert >= 0\n\n    def alle(self):\n        return all(map(self.pruefe, self.felder))\n")
LEER = "class Leer:\n    def __init__(self):\n        self.x = 1\n"

REFACTOR = {
    f"{ORT}/rechner_Rechner_hilfe/.docs/instructions.md": _anleitung("hilfe", "Rechner"),
    f"{ORT}/rechner_Rechner_hilfe/rechner.py": RECHNER,
    f"{ORT}/rechner_Rechner_hilfe/rechner_test.py": _test("rechner", "hilfe", 44, "Rechner", 81),
    f"{ORT}/form_Form_pruefe/.docs/instructions.md": _anleitung("pruefe", "Form"),
    f"{ORT}/form_Form_pruefe/form.py": FORM,
    f"{ORT}/form_Form_pruefe/form_test.py": _test("form", "pruefe", 29, "Form", 59),
    # die Methode steht nicht in der Klasse: keine Referenz baubar
    f"{ORT}/leer_Leer_fehlt/.docs/instructions.md": _anleitung("fehlt", "Leer"),
    f"{ORT}/leer_Leer_fehlt/leer.py": LEER,
    f"{ORT}/leer_Leer_fehlt/leer_test.py": _test("leer", "fehlt", 20, "Leer", 40),
}


def test_aufgaben_refactor(tmp_path):
    a = aufgaben(tmp_path, "refactor", baue(tmp_path, REFACTOR))
    assert set(a) == {"rechner_Rechner_hilfe", "form_Form_pruefe", "leer_Leer_fehlt"}
    x = a["rechner_Rechner_hilfe"]
    assert (x["art"], x["teil"], x["titel"]) == ("refactoring", "", "Refactor: rechner_Rechner_hilfe")
    assert (x["aendern"], x["lesen"], x["abnahme"]) == (["src/rechner.py"], [], ["tests/test_rechner.py"])


def test_repo_und_pruefwerkzeug(tmp_path):
    ziel = repo(tmp_path, "refactor", "rechner_Rechner_hilfe", baue(tmp_path, REFACTOR))
    assert (ziel / "tests" / "benchmark" / "__init__.py").is_file()
    assert "def verify_refactor(" in (ziel / "tests" / "benchmark" / "refactor_tools.py").read_text(encoding="utf-8")
    test = (ziel / "plans" / "aufgabe" / "stufe-1" / "tests" / "test_rechner.py").read_text(encoding="utf-8")
    assert test == _test("rechner", "hilfe", 44, "Rechner", 81).replace(
        'Path(__file__).parent / "rechner.py"', 'Path(__file__).parent.parent / "src" / "rechner.py"')
    plan = (ziel / "plans" / "aufgabe.md").read_text(encoding="utf-8")
    assert "Refactor the `hilfe` method in the `Rechner` class" in plan
    assert "\n### Refactor Rechner.hilfe\n" in plan, "Überschrift des Textes zwei Ebenen tiefer"
    abnahme_einsetzen(ziel, "tests/test_rechner.py")
    quelle = ziel / "src" / "rechner.py"
    assert pytest_code(ziel) == 1, "vorher"
    for text, code, was in ((RECHNER_NEU, 0, "richtig umgebaut"), (RECHNER_BEIDES, 1, "Methode bleibt in der Klasse"),
                            (RECHNER_WEG, 1, "Methode ganz weg"), ("class Rechner(:\n", 1, "parst nicht")):
        quelle.write_text(text, encoding="utf-8")
        assert pytest_code(ziel) == code, was


def test_sieben_refactor(tmp_path):
    r, inhalt, a = sieben(tmp_path, "refactor", baue(tmp_path, REFACTOR))
    assert a["rechner_Rechner_hilfe"]["tauglich"] and a["form_Form_pruefe"]["tauglich"], a
    assert (a["leer_Leer_fehlt"]["tauglich"], a["leer_Leer_fehlt"]["grund"]) == (False, "Referenz rot")
    assert "fehlt" in a["leer_Leer_fehlt"]["detail"]
    assert inhalt["benchmarks"]["refactor"] == {"aufgaben": 3, "tauglich": 2, "gruende": {"Referenz rot": 1}}
