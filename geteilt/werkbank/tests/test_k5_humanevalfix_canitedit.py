"""K5 Stufe 2 (plans/team-kaskade-5-benchmarks.md): HumanEvalFix und CanItEdit — ohne Karte.
Testdaten: nachgebaute Zeilen mit den Feldern der echten Daten (JSONL aus Parquet)."""
from k5_hilfe import abnahme_einsetzen, aufgaben, baue, jsonl, messstand, pytest_code, repo, sieben

KOPF = ("import aufgabe\n"
        'globals().update({k: v for k, v in vars(aufgabe).items() if not k.startswith("__")})\n')


def _he(nummer, einstieg, deklaration, fehler, richtig, pruefung, art):
    return {"task_id": f"Python/{nummer}", "prompt": deklaration, "declaration": deklaration,
            "canonical_solution": richtig, "buggy_solution": fehler, "bug_type": art,
            "failure_symptoms": "incorrect output", "entry_point": einstieg, "import": "", "test_setup": "",
            "test": pruefung, "example_test": "", "signature": "", "docstring": "", "instruction": ""}


HUMANEVALFIX = [
    _he(0, "verdopple", "def verdopple(x):\n", "    return x + x + 1\n", "    return x + x\n",
        "\n\ndef check(verdopple):\n    assert verdopple(2) == 4\n    assert verdopple(0) == 0\n\ncheck(verdopple)",
        "value misuse"),
    _he(1, "summe", "from typing import List\n\n\ndef summe(zahlen: List[int]) -> int:\n",
        "    return sum(zahlen[1:])\n", "    return sum(zahlen)\n",
        "\n\ndef check(summe):\n    assert summe([1, 2, 3]) == 6\n\ncheck(summe)", "missing logic"),
    # Hilfsfunktion mit Unterstrich: der Kopf der Abnahme holt auch sie
    _he(2, "nutze", "def _hilfe(x):\n    return x * 2\n\n\ndef nutze(x):\n", "    return _hilfe(x)\n",
        "    return _hilfe(x) + 1\n", "\n\ndef check(nutze):\n    assert nutze(3) == _hilfe(3) + 1\n\ncheck(nutze)",
        "missing logic"),
]


def _ce(nummer, name, vorher, nachher, pruefung, ausfuehrlich, knapp, art):
    return {"id": nummer, "name": name, "full_name": f"{nummer}_{name}", "before": vorher, "after": nachher,
            "tests": pruefung, "instruction_descriptive": ausfuehrlich, "instruction_lazy": knapp,
            "taxonomy": {"change_kind": art, "libraries": [], "topic": "Language"}}


ZAEHLER = "class Zaehler:\n    def __init__(self):\n        self.stand = 0\n\n    def zaehle(self):\n        self.stand += 1\n"
CANITEDIT = [
    _ce(1, "zaehler", ZAEHLER, ZAEHLER + "\n    def zuruecksetzen(self):\n        self.stand = 0\n",
        ("### START TESTS ###\nif True:  # pragma: no cover\n    z = Zaehler()\n    z.zaehle()\n    z.zaehle()\n"
         "    assert z.stand == 2\n    z.zuruecksetzen()\n    assert z.stand == 0\n"
         # mehrzeilige Literale, auch ein f-String: ihre Folgezeilen werden nicht eingerückt
         '    text = """a\nb"""\n    assert text == "a\\nb"\n'
         '    ftext = f"""{z.stand}\nb"""\n    assert ftext == "0\\nb"\n'),
        "Add a method `zuruecksetzen` that sets the counter back to 0.", "Add a reset method.", "adaptive"),
    # braucht ein Paket, das es hier nicht gibt: die Referenz bleibt rot
    _ce(2, "fehlt", "import gibt_es_nicht_k5\n\n\ndef f():\n    return 1\n",
        "import gibt_es_nicht_k5\n\n\ndef f():\n    return 2\n",
        "### START TESTS ###\nif True:  # pragma: no cover\n    assert f() == 2\n", "Return 2 instead of 1.",
        "Return 2.", "corrective"),
]

DATEN = {"humanevalfix/humanevalfix.jsonl": jsonl(HUMANEVALFIX), "canitedit/canitedit.jsonl": jsonl(CANITEDIT)}


def test_aufgaben_humanevalfix(tmp_path):
    a = aufgaben(tmp_path, "humanevalfix", baue(tmp_path, DATEN))
    assert set(a) == {"python-0", "python-1", "python-2"}
    assert (a["python-0"]["art"], a["python-0"]["teil"], a["python-0"]["titel"]) == (
        "fehler", "value misuse", "HumanEvalFix: verdopple")
    assert a["python-1"]["teil"] == "missing logic"
    for x in a.values():
        assert (x["aendern"], x["lesen"], x["abnahme"]) == (["src/aufgabe.py"], [], ["tests/test_aufgabe.py"])


def test_repo_humanevalfix(tmp_path):
    ziel = repo(tmp_path, "humanevalfix", "python-1", baue(tmp_path, DATEN))
    assert (ziel / "src" / "aufgabe.py").read_text(encoding="utf-8") == (
        "from typing import List\n\n\ndef summe(zahlen: List[int]) -> int:\n    return sum(zahlen[1:])\n")
    test = (ziel / "plans" / "aufgabe" / "stufe-1" / "tests" / "test_aufgabe.py").read_text(encoding="utf-8")
    assert test.startswith(KOPF)
    assert "def check(summe):" in test and test.rstrip().endswith("def test_check():\n    check(summe)")
    assert "\ncheck(summe)" not in test, "der Aufruf auf Modulebene ist gestrichen"
    assert "Fix bugs in summe." in (ziel / "plans" / "aufgabe.md").read_text(encoding="utf-8")
    abnahme_einsetzen(ziel, "tests/test_aufgabe.py")
    assert pytest_code(ziel) == 1


def test_datenfehler_jsonl(tmp_path):
    """Halbe Zeile oder fehlendes Feld: Exit 3 mit Datei und Zeile, nichts wird still übergangen."""
    ohne_feld = {k: v for k, v in HUMANEVALFIX[1].items() if k != "buggy_solution"}
    for inhalt, zeile in ((jsonl(HUMANEVALFIX) + '{"task_id": "Python/9"\n', 4),
                          (jsonl([HUMANEVALFIX[0], ohne_feld]), 2)):
        daten = baue(tmp_path / f"z{zeile}", {"humanevalfix/humanevalfix.jsonl": inhalt})
        r = messstand(tmp_path, "aufgaben", "humanevalfix", "--daten", daten)
        assert r.returncode == 3 and "humanevalfix.jsonl" in r.stderr and f"Zeile {zeile}" in r.stderr, r.stderr


def test_datenfehler_doppelter_name(tmp_path):
    """Namen, die sich nur in Groß- und Kleinschreibung unterscheiden, teilen unter Windows einen Ordner."""
    doppelt = CANITEDIT + [dict(CANITEDIT[1], name="Fehlt", full_name="2_Fehlt")]
    daten = baue(tmp_path, {"canitedit/canitedit.jsonl": jsonl(doppelt)})
    r = messstand(tmp_path, "aufgaben", "canitedit", "--daten", daten)
    assert r.returncode == 3 and "canitedit" in r.stderr and "2_Fehlt" in r.stderr, r.stderr


def test_aufgaben_canitedit(tmp_path):
    a = aufgaben(tmp_path, "canitedit", baue(tmp_path, DATEN))
    assert set(a) == {"1_zaehler-ausfuehrlich", "1_zaehler-knapp", "2_fehlt-ausfuehrlich", "2_fehlt-knapp"}
    assert (a["1_zaehler-knapp"]["art"], a["1_zaehler-knapp"]["teil"]) == ("anweisung", "knapp")
    assert a["1_zaehler-ausfuehrlich"]["teil"] == "ausfuehrlich"
    assert a["1_zaehler-knapp"]["titel"] == "CanItEdit: 1_zaehler-knapp"


def test_repo_canitedit(tmp_path):
    ziel = repo(tmp_path, "canitedit", "1_zaehler-ausfuehrlich", baue(tmp_path, DATEN))
    assert (ziel / "src" / "aufgabe.py").read_text(encoding="utf-8") == ZAEHLER
    test = (ziel / "plans" / "aufgabe" / "stufe-1" / "tests" / "test_aufgabe.py").read_text(encoding="utf-8")
    assert test.startswith(KOPF + "def test_aufgabe():\n    ### START TESTS ###\n    if True:  # pragma: no cover\n")
    assert '\n        text = """a\nb"""\n        assert text == "a\\nb"\n' in test, test
    assert '\n        ftext = f"""{z.stand}\nb"""\n        assert ftext == "0\\nb"\n' in test, test
    plan = (ziel / "plans" / "aufgabe.md").read_text(encoding="utf-8")
    assert "Add a method `zuruecksetzen` that sets the counter back to 0." in plan
    abnahme_einsetzen(ziel, "tests/test_aufgabe.py")
    assert pytest_code(ziel) == 1


def test_sieben_humanevalfix(tmp_path):
    r, inhalt, a = sieben(tmp_path, "humanevalfix", baue(tmp_path, DATEN))
    assert all(x["tauglich"] for x in a.values()), a
    assert inhalt["benchmarks"]["humanevalfix"] == {"aufgaben": 3, "tauglich": 3, "gruende": {}}
    assert "humanevalfix: 3 Aufgaben, 3 tauglich" in r.stdout


def test_sieben_canitedit(tmp_path):
    r, inhalt, a = sieben(tmp_path, "canitedit", baue(tmp_path, DATEN))
    assert a["1_zaehler-ausfuehrlich"]["tauglich"] and a["1_zaehler-knapp"]["tauglich"]
    for name in ("2_fehlt-ausfuehrlich", "2_fehlt-knapp"):
        assert (a[name]["tauglich"], a[name]["grund"]) == (False, "Referenz rot")
        assert "ModuleNotFoundError" in a[name]["detail"] and "gibt_es_nicht_k5" in a[name]["detail"]
    assert inhalt["benchmarks"]["canitedit"] == {"aufgaben": 4, "tauglich": 2, "gruende": {"Referenz rot": 2}}
