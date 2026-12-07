"""K5 Stufe 3 (plans/team-kaskade-5-benchmarks.md): ClassEval und Polyglot — ohne Karte.
Testdaten: nachgebaute Einträge im Format von ClassEval und Übungen im Format von aider-polyglot."""
import json

from k5_hilfe import abnahme_einsetzen, aufgaben, baue, messstand, pytest_code, repo, sieben

KOPF = ("import aufgabe\n"
        'globals().update({k: v for k, v in vars(aufgabe).items() if not k.startswith("__")})\n')


def _cl(nummer, klasse, importe, geruest, loesung, test):
    return {"task_id": f"ClassEval_{nummer}", "class_name": klasse, "import_statement": importe,
            "class_description": "", "class_constructor": "", "fields": [], "methods_info": [],
            "skeleton": geruest, "solution_code": loesung, "test": test, "test_classes": [f"{klasse}Test"]}


CLASSEVAL = [
    _cl(0, "Stapel", ["import math"],
        ('class Stapel:\n    """Ein Stapel."""\n\n    def __init__(self):\n        self.daten = []\n\n'
         '    def lege(self, x):\n        """Legt x oben auf."""\n\n'
         '    def nimm(self):\n        """Nimmt das oberste Element und gibt es zurück."""\n'),
        ('class Stapel:\n    """Ein Stapel."""\n\n    def __init__(self):\n        self.daten = []\n\n'
         '    def lege(self, x):\n        self.daten.append(x)\n\n    def nimm(self):\n        return self.daten.pop()\n'),
        ("import unittest\n\n\nclass StapelTest(unittest.TestCase):\n    def test_lege_nimm(self):\n"
         "        s = Stapel()\n        s.lege(1)\n        s.lege(math.floor(2.5))\n"
         "        self.assertEqual(s.nimm(), 2)\n")),
    _cl(1, "Fehlt", ["import gibt_es_nicht_k5"],
        'import gibt_es_nicht_k5\n\n\nclass Fehlt:\n    def wert(self):\n        """Gibt 1 zurück."""\n',
        "import gibt_es_nicht_k5\n\n\nclass Fehlt:\n    def wert(self):\n        return 1\n",
        "import unittest\n\n\nclass FehltTest(unittest.TestCase):\n    def test_wert(self):\n"
        "        self.assertEqual(Fehlt().wert(), 1)\n"),
]

UEBUNG = "aider-polyglot/python/exercises/practice"
POLYGLOT = {
    f"{UEBUNG}/zwei-fer/.docs/introduction.md": "Einleitung zur Übung.\n",
    f"{UEBUNG}/zwei-fer/.docs/instructions.md": "# Zwei für\n\nGib `Eins für <name>, eins für mich.` zurück.\n",
    f"{UEBUNG}/zwei-fer/.docs/instructions.append.md": "# Anhang\n\nOhne Namen gilt `du`.\n",
    f"{UEBUNG}/zwei-fer/.meta/config.json": "{}\n",
    f"{UEBUNG}/zwei-fer/.meta/example.py": 'def zwei_fer(name="du"):\n    return f"Eins für {name}, eins für mich."\n',
    f"{UEBUNG}/zwei-fer/zwei_fer.py": 'def zwei_fer(name="du"):\n    pass\n',
    f"{UEBUNG}/zwei-fer/zwei_fer_test.py": (
        "import unittest\n\nfrom zwei_fer import (\n    zwei_fer,\n)\n\n\nclass ZweiFerTest(unittest.TestCase):\n"
        '    def test_name(self):\n        self.assertEqual(zwei_fer("Ada"), "Eins für Ada, eins für mich.")\n\n'
        '    def test_ohne(self):\n        self.assertEqual(zwei_fer(), "Eins für du, eins für mich.")\n'),
    # Modul gleichnamig mit der Standardbibliothek: wird nicht gebaut
    f"{UEBUNG}/json/.docs/instructions.md": "# Json\n",
    f"{UEBUNG}/json/.meta/example.py": "def lade():\n    return {}\n",
    f"{UEBUNG}/json/json.py": "def lade():\n    pass\n",
    f"{UEBUNG}/json/json_test.py": ("import unittest\n\nfrom json import lade\n\n\nclass T(unittest.TestCase):\n"
                                     "    def test_lade(self):\n        self.assertEqual(lade(), {})\n"),
    # weitere Datei im Übungsordner: Hilfe für den Test
    f"{UEBUNG}/mit-hilfe/.docs/instructions.md": "# Mit Hilfe\n\nRufe zweimal und gib die Zahl der Aufrufe zurück.\n",
    f"{UEBUNG}/mit-hilfe/.meta/example.py": "def zaehle(ding):\n    ding.rufe()\n    ding.rufe()\n    return ding.anzahl\n",
    f"{UEBUNG}/mit-hilfe/mit_hilfe.py": "def zaehle(ding):\n    pass\n",
    f"{UEBUNG}/mit-hilfe/test_utils.py": ("class Ding:\n    def __init__(self):\n        self.anzahl = 0\n\n"
                                          "    def rufe(self):\n        self.anzahl += 1\n"),
    f"{UEBUNG}/mit-hilfe/mit_hilfe_test.py": (
        "import unittest\n\nfrom mit_hilfe import zaehle\nfrom test_utils import Ding\n\n\n"
        "class T(unittest.TestCase):\n    def test_zaehle(self):\n        self.assertEqual(zaehle(Ding()), 2)\n"),
}

DATEN = {"classeval/ClassEval_data.json": json.dumps(CLASSEVAL, ensure_ascii=False), **POLYGLOT}


def test_aufgaben_classeval(tmp_path):
    a = aufgaben(tmp_path, "classeval", baue(tmp_path, DATEN))
    assert set(a) == {"classeval-0", "classeval-1"}
    assert (a["classeval-0"]["art"], a["classeval-0"]["teil"], a["classeval-0"]["titel"]) == (
        "vorgabe", "", "ClassEval: Stapel")
    assert (a["classeval-0"]["aendern"], a["classeval-0"]["abnahme"]) == (["src/aufgabe.py"], ["tests/test_aufgabe.py"])


def test_repo_classeval(tmp_path):
    ziel = repo(tmp_path, "classeval", "classeval-0", baue(tmp_path, DATEN))
    assert (ziel / "src" / "aufgabe.py").read_text(encoding="utf-8") == CLASSEVAL[0]["skeleton"]
    test = (ziel / "plans" / "aufgabe" / "stufe-1" / "tests" / "test_aufgabe.py").read_text(encoding="utf-8")
    assert test.startswith(KOPF) and "import math\n" in test and "class StapelTest(unittest.TestCase):" in test
    abnahme_einsetzen(ziel, "tests/test_aufgabe.py")
    assert pytest_code(ziel) == 1


def test_aufgaben_polyglot(tmp_path):
    a = aufgaben(tmp_path, "polyglot", baue(tmp_path, DATEN))
    assert set(a) == {"zwei-fer", "json", "mit-hilfe"}
    assert (a["zwei-fer"]["art"], a["zwei-fer"]["titel"]) == ("vorgabe", "Polyglot: zwei-fer")
    assert (a["zwei-fer"]["aendern"], a["zwei-fer"]["lesen"], a["zwei-fer"]["abnahme"]) == (
        ["src/zwei_fer.py"], [], ["tests/test_zwei_fer.py"])
    assert a["mit-hilfe"]["lesen"] == ["tests/test_utils.py"]


def test_repo_polyglot(tmp_path):
    ziel = repo(tmp_path, "polyglot", "zwei-fer", baue(tmp_path, DATEN))
    plan = (ziel / "plans" / "aufgabe.md").read_text(encoding="utf-8")
    teile = ["Einleitung zur Übung.", "Gib `Eins für <name>, eins für mich.` zurück.", "Ohne Namen gilt `du`."]
    stellen = [plan.find(t) for t in teile]
    assert -1 not in stellen and stellen == sorted(stellen), stellen
    # Überschriften des Textes zwei Ebenen tiefer: sonst endet der Stufenblock vor dem Zaun
    assert "\n### Zwei für\n" in plan and "\n### Anhang\n" in plan and "\n# Zwei für\n" not in plan
    quelle = ziel / "plans" / "aufgabe" / "stufe-1" / "tests" / "test_zwei_fer.py"
    assert quelle.read_text(encoding="utf-8") == POLYGLOT[f"{UEBUNG}/zwei-fer/zwei_fer_test.py"]
    assert not (ziel / "src" / "example.py").exists() and not list(ziel.rglob(".meta"))
    abnahme_einsetzen(ziel, "tests/test_zwei_fer.py")
    assert pytest_code(ziel) == 1


def test_sieben_classeval(tmp_path):
    r, inhalt, a = sieben(tmp_path, "classeval", baue(tmp_path, DATEN))
    assert a["classeval-0"]["tauglich"], a["classeval-0"]
    assert (a["classeval-1"]["tauglich"], a["classeval-1"]["grund"]) == (False, "Referenz rot")
    assert "ModuleNotFoundError" in a["classeval-1"]["detail"]
    assert inhalt["benchmarks"]["classeval"] == {"aufgaben": 2, "tauglich": 1, "gruende": {"Referenz rot": 1}}


def test_sieben_polyglot(tmp_path):
    r, inhalt, a = sieben(tmp_path, "polyglot", baue(tmp_path, DATEN))
    assert a["zwei-fer"]["tauglich"] and a["mit-hilfe"]["tauglich"], a
    assert (a["json"]["tauglich"], a["json"]["grund"], a["json"]["detail"]) == (False, "Modulname", "json")
    assert inhalt["benchmarks"]["polyglot"] == {"aufgaben": 3, "tauglich": 2, "gruende": {"Modulname": 1}}
    assert "polyglot: 3 Aufgaben, 2 tauglich; Modulname 1" in r.stdout


def test_repo_modulname(tmp_path):
    ziel = tmp_path / "repo"
    r = messstand(tmp_path, "repo", "polyglot", "json", ziel, "--daten", baue(tmp_path, DATEN))
    assert r.returncode == 3 and "json" in r.stderr, r.stderr
    assert not ziel.exists() or not list(ziel.iterdir())
