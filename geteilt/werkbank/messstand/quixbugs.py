"""Umsetzer QuixBugs: python_testcases/test_<n>.py mit Original und Korrektur ist eine Aufgabe."""
import re
from pathlib import Path

from aufgabe import Aufgabe, DatenFehlen, Datenfehler, lies_text

NAME = "quixbugs"
IMPORT_NODE = re.compile(r"^\s*(?:from\s+node\s+import|import\s+node\b)", re.M)


def lade(daten):
    wurzel = Path(daten) / "quixbugs"
    if not wurzel.is_dir():
        raise DatenFehlen(f"Daten fehlen: {wurzel}")
    for rel in ("conftest.py", "python_testcases/load_testdata.py", "python_testcases/node.py"):
        if not (wurzel / rel).is_file():
            raise Datenfehler(f"{wurzel / rel}: fehlt")
    stuetz = {"tests/load_testdata.py": lies_text(wurzel / "python_testcases/load_testdata.py"),
              "tests/node.py": lies_text(wurzel / "python_testcases/node.py")}
    konftest = lies_text(wurzel / "conftest.py")
    aufgaben = []
    for test in sorted((wurzel / "python_testcases").glob("test_*.py")):
        n = test.name[len("test_"):-len(".py")]
        orig = wurzel / "python_programs" / f"{n}.py"
        korr = wurzel / "correct_python_programs" / f"{n}.py"
        if not (orig.is_file() and korr.is_file()):
            continue
        pfad = f"src/python_programs/{n}.py"
        test_text = lies_text(test)
        dateien = {pfad: lies_text(orig), **stuetz}
        json = wurzel / "json_testcases" / f"{n}.json"
        if json.is_file():
            dateien[f"json_testcases/{n}.json"] = lies_text(json)
        dateien["conftest.py"] = konftest
        aufgaben.append(Aufgabe(
            benchmark=NAME, name=n, art="fehler", titel=f"QuixBugs: {n}",
            text=(f"Die Funktion {n} in src/python_programs/{n}.py hat einen Fehler in einer Zeile. "
                  f"Behebe ihn, sodass tests/test_{n}.py grün wird."),
            dateien=dateien, aendern=[pfad],
            lesen=["tests/node.py"] if IMPORT_NODE.search(test_text) else [],
            abnahme={f"tests/test_{n}.py": test_text}, muster={pfad: lies_text(korr)}))
    return aufgaben
