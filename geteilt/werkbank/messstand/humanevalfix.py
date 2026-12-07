"""Umsetzer HumanEvalFix: eine Zeile der JSONL-Datei ist eine Aufgabe (Stufe 2 des Plans)."""
from pathlib import Path

from aufgabe import Aufgabe, DatenFehlen, Datenfehler, lies_jsonl

NAME = "humanevalfix"
KOPF = ("import aufgabe\n"
        'globals().update({k: v for k, v in vars(aufgabe).items() if not k.startswith("__")})\n')
FELDER = ("task_id", "entry_point", "bug_type", "import", "declaration", "buggy_solution",
          "canonical_solution", "test_setup", "test")


def _quelle(eintrag, loesung):
    kopf = eintrag["import"]
    if kopf and not kopf.endswith("\n"):
        kopf += "\n"
    return kopf + eintrag["declaration"] + eintrag[loesung]


def lade(daten):
    datei = Path(daten) / "humanevalfix" / "humanevalfix.jsonl"
    if not datei.is_file():
        raise DatenFehlen(f"Daten fehlen: {datei}")
    aufgaben = []
    for nummer, e in lies_jsonl(datei, FELDER):
        einstieg = e["entry_point"]
        zeilen = e["test"].rstrip().split("\n")
        if zeilen[-1].strip() != f"check({einstieg})":
            raise Datenfehler(f"{datei} Zeile {nummer}: test endet nicht mit check({einstieg})")
        pruefung = "\n".join(zeilen[:-1]).rstrip("\n")
        setup = e["test_setup"] + ("\n" if e["test_setup"] and not e["test_setup"].endswith("\n") else "")
        abnahme = (f"{KOPF}{setup}{pruefung}\n\n\ndef test_check():\n    check({einstieg})\n")
        aufgaben.append(Aufgabe(
            benchmark=NAME, name=e["task_id"].lower().replace("/", "-"), art="fehler", teil=e["bug_type"],
            titel=f"HumanEvalFix: {einstieg}", text=f"Fix bugs in {einstieg}.",
            dateien={"src/aufgabe.py": _quelle(e, "buggy_solution")}, aendern=["src/aufgabe.py"], lesen=[],
            abnahme={"tests/test_aufgabe.py": abnahme}, muster={"src/aufgabe.py": _quelle(e, "canonical_solution")}))
    return aufgaben
