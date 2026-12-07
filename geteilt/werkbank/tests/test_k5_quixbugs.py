"""K5 Stufe 1 (plans/team-kaskade-5-benchmarks.md): Gerüst, QuixBugs, Sieb — ohne Karte.
Testdaten: nachgebaute Mini-Aufgaben im Format von QuixBugs."""
import os
from pathlib import Path

from k5_hilfe import abnahme_einsetzen, aufgaben, baue, git, messstand, pytest_code, repo, sieben
from lmsteuerung import _sperre_geben, _sperre_nehmen

KONFTEST = '''import pytest


def pytest_addoption(parser):
    parser.addoption("--correct", action="store_true", help="gegen die korrigierte Fassung")
    parser.addoption("--runslow", action="store_true", help="auch langsame Tests")


def pytest_configure(config):
    pytest.use_correct = config.getoption("--correct")
    pytest.run_slow = config.getoption("--runslow")
'''

LADEN = '''import json
from pathlib import Path


def load_json_testcases(algorithm):
    wurzel = Path(__file__).parent / ".."
    with open(wurzel / f"json_testcases/{algorithm}.json") as datei:
        return [json.loads(zeile) for zeile in datei]
'''

KNOTEN = '''class Node:
    def __init__(self, value=None, successors=None):
        self.value = value
        self.successors = successors or []
'''


def _test(name, rumpf, kopf="import pytest\n"):
    return (f"{kopf}\nif pytest.use_correct:\n    from correct_python_programs.{name} import {name}\n"
            f"else:\n    from python_programs.{name} import {name}\n\n\n{rumpf}")


QUIXBUGS = {
    "quixbugs/conftest.py": KONFTEST,
    "quixbugs/python_testcases/load_testdata.py": LADEN,
    "quixbugs/python_testcases/node.py": KNOTEN,
    "quixbugs/python_programs/node.py": KNOTEN,
    # gelöst nur mit der Korrektur; Testdaten aus json_testcases/
    "quixbugs/python_programs/addiere.py": "def addiere(a, b):\n    return a - b\n",
    "quixbugs/correct_python_programs/addiere.py": "def addiere(a, b):\n    return a + b\n",
    "quixbugs/json_testcases/addiere.json": "[[1, 2], 3]\n[[0, 0], 0]\n[[-1, 5], 4]\n",
    "quixbugs/python_testcases/test_addiere.py": _test("addiere", (
        "testdata = load_json_testcases(addiere.__name__)\n\n\n"
        '@pytest.mark.parametrize("input_data,expected", testdata)\n'
        "def test_addiere(input_data, expected):\n    assert addiere(*input_data) == expected\n"),
        "import pytest\nfrom load_testdata import load_json_testcases\n"),
    # schon richtig: die Abnahme ist ohne Änderung grün
    "quixbugs/python_programs/gleich.py": "def gleich(a, b):\n    return a == b\n",
    "quixbugs/correct_python_programs/gleich.py": "def gleich(a, b):\n    return a == b\n",
    "quixbugs/python_testcases/test_gleich.py": _test("gleich", "def test_gleich():\n    assert gleich(1, 1)\n"),
    # das Original hängt: die Testfrist macht es rot
    "quixbugs/python_programs/schleife.py": ("def schleife(n):\n    schritte = 0\n    while n != 0:\n        n -= 2\n"
                                             "        schritte += 1\n    return schritte\n"),
    "quixbugs/correct_python_programs/schleife.py": ("def schleife(n):\n    schritte = 0\n    while n > 0:\n"
                                                     "        n -= 1\n        schritte += 1\n    return schritte\n"),
    "quixbugs/python_testcases/test_schleife.py": _test(
        "schleife", "def test_schleife():\n    assert schleife(3) == 3\n",
        "import pytest\nfrom node import Node  # noqa: F401\n"),
    # die Korrektur enthält eine Zeile, die wie eine Marke aussieht
    "quixbugs/python_programs/markiert.py": "def markiert(x):\n    return x + 1\n",
    "quixbugs/correct_python_programs/markiert.py": ('def markiert(x):\n    """Gibt x zurück.\n\n    =======\n'
                                                     '    """\n    return x\n'),
    "quixbugs/python_testcases/test_markiert.py": _test("markiert",
                                                        "def test_markiert():\n    assert markiert(1) == 1\n"),
    # ohne Test: keine Aufgabe
    "quixbugs/python_programs/ohne_test.py": "def ohne_test():\n    return 1\n",
    "quixbugs/correct_python_programs/ohne_test.py": "def ohne_test():\n    return 1\n",
}
NAMEN = {"addiere", "gleich", "markiert", "schleife"}


def test_aufgaben(tmp_path):
    a = aufgaben(tmp_path, "quixbugs", baue(tmp_path, QUIXBUGS))
    assert set(a) == NAMEN
    for name, x in a.items():
        assert (x["benchmark"], x["art"], x["teil"], x["titel"]) == ("quixbugs", "fehler", "", f"QuixBugs: {name}")
        assert x["aendern"] == [f"src/python_programs/{name}.py"]
        assert x["abnahme"] == [f"tests/test_{name}.py"]
    assert a["schleife"]["lesen"] == ["tests/node.py"]
    assert a["addiere"]["lesen"] == []


def test_repo_nach_vertrag(tmp_path):
    daten = baue(tmp_path, QUIXBUGS)
    ziel = repo(tmp_path, "quixbugs", "addiere", daten)
    assert git(ziel, "rev-list", "--count", "HEAD").strip() == "1"
    assert git(ziel, "status", "--porcelain", "--untracked-files=all") == ""
    assert (ziel / "pyproject.toml").read_bytes() == (b'[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'
                                                      b'pythonpath = ["src"]\n')
    ignoriert = (ziel / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "__pycache__/" in ignoriert and ".pytest_cache/" in ignoriert
    assert git(ziel, "config", "--local", "commit.gpgsign").strip() == "false"
    konftest = (ziel / "conftest.py").read_text(encoding="utf-8")
    assert "--correct" in konftest and "faulthandler.dump_traceback_later" in konftest
    for pfad in ("src/python_programs/addiere.py", "tests/load_testdata.py", "tests/node.py",
                 "json_testcases/addiere.json", "tests/test_bestand.py"):
        assert (ziel / pfad).is_file(), pfad
    assert not (ziel / "tests" / "test_addiere.py").exists(), "das Ziel legt erst bau an"
    assert not [p for p in ziel.rglob("*") if "correct" in p.name], "die Lösung liegt nicht im Repo"
    quelle = ziel / "plans" / "aufgabe" / "stufe-1" / "tests" / "test_addiere.py"
    assert quelle.read_text(encoding="utf-8") == QUIXBUGS["quixbugs/python_testcases/test_addiere.py"]
    plan = (ziel / "plans" / "aufgabe.md").read_text(encoding="utf-8")
    assert plan.startswith("# quixbugs/addiere\n\n## Stufe 1 — QuixBugs: addiere\n\nDie Funktion addiere in ")
    assert "```bauauftrag\naendern: src/python_programs/addiere.py\nabnahme: tests/test_addiere.py\n```" in plan
    # vorher rot, mit der Korrektur grün — im Repo, wie bau es prüft
    abnahme_einsetzen(ziel, "tests/test_addiere.py")
    assert pytest_code(ziel) == 1
    (ziel / "src" / "python_programs" / "addiere.py").write_text(
        QUIXBUGS["quixbugs/correct_python_programs/addiere.py"], encoding="utf-8")
    assert pytest_code(ziel) == 0


def test_testfrist_macht_einen_haengenden_test_rot(tmp_path):
    ziel = repo(tmp_path, "quixbugs", "schleife", baue(tmp_path, QUIXBUGS))
    abnahme_einsetzen(ziel, "tests/test_schleife.py")
    assert pytest_code(ziel) == 1


def test_sieben(tmp_path):
    # Das Sieb braucht die Maschinensperre nie: Hier ist sie belegt, als liefe gerade ein Messlauf.
    datei = _sperre_nehmen(Path(os.environ["WERKBANK_SPERRE"]))
    assert datei is not None
    try:
        r, inhalt, a = sieben(tmp_path, "quixbugs", baue(tmp_path, QUIXBUGS))
    finally:
        _sperre_geben(datei)
    assert set(a) == NAMEN
    for name in ("addiere", "schleife"):
        assert (a[name]["tauglich"], a[name]["grund"], a[name]["detail"]) == (True, None, None), a[name]
        assert a[name]["token"] > 0 and a[name]["art"] == "fehler"
    assert (a["gleich"]["tauglich"], a["gleich"]["grund"]) == (False, "ohne Änderung grün")
    assert a["gleich"]["detail"].startswith("werkbank: bau: abgelehnt: ") and "ohne Änderung grün" in a["gleich"]["detail"]
    assert (a["markiert"]["tauglich"], a["markiert"]["grund"]) == (False, "Muster nicht darstellbar")
    assert a["markiert"]["detail"] == "src/python_programs/markiert.py"
    assert inhalt["benchmarks"]["quixbugs"] == {
        "aufgaben": 4, "tauglich": 2, "gruende": {"Muster nicht darstellbar": 1, "ohne Änderung grün": 1}}
    assert "quixbugs: 4 Aufgaben, 2 tauglich; Muster nicht darstellbar 1; ohne Änderung grün 1" in r.stdout
    assert len(inhalt["stand"]) >= 7


def test_falscher_aufruf(tmp_path):
    daten = baue(tmp_path, QUIXBUGS)
    r = messstand(tmp_path, "sieben", "--nur", "gibtsnicht", "--daten", daten, "--arbeit", tmp_path / "a",
                  "--sieb", tmp_path / "s.json")
    assert r.returncode == 2 and "gibtsnicht" in r.stderr and "quixbugs" in r.stderr, r.stderr
    assert not (tmp_path / "s.json").exists()
    r = messstand(tmp_path, "aufgaben", "quixbugs", "--daten", tmp_path / "leer")
    assert r.returncode == 2 and r.stderr.startswith("messstand: aufgaben: "), r.stderr
    r = messstand(tmp_path, "repo", "quixbugs", "gibtsnicht", tmp_path / "r", "--daten", daten)
    assert r.returncode == 2 and not (tmp_path / "r").exists()
    voll = tmp_path / "voll"
    voll.mkdir()
    (voll / "x.txt").write_text("x", encoding="utf-8")
    r = messstand(tmp_path, "repo", "quixbugs", "addiere", voll, "--daten", daten)
    assert r.returncode == 2 and [p.name for p in voll.iterdir()] == ["x.txt"], r.stderr
    r = messstand(tmp_path, "gibtsnicht")
    assert r.returncode == 2


def test_datenfehler_name(tmp_path):
    """Ein Eintrag mit einem Namen außerhalb des Alphabets wird nicht still übergangen."""
    kaputt = dict(QUIXBUGS)
    for ordner in ("python_programs", "correct_python_programs"):
        kaputt[f"quixbugs/{ordner}/mit leer.py"] = "def f():\n    return 1\n"
    kaputt["quixbugs/python_testcases/test_mit leer.py"] = "def test_f():\n    assert True\n"
    daten = baue(tmp_path, kaputt)
    for verb in (["aufgaben", "quixbugs"], ["sieben", "--nur", "quixbugs", "--arbeit", tmp_path / "a",
                                            "--sieb", tmp_path / "s.json"]):
        r = messstand(tmp_path, *verb, "--daten", daten)
        assert r.returncode == 3 and "mit leer" in r.stderr, (verb, r.stderr)
    assert not (tmp_path / "s.json").exists()
