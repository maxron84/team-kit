"""Umsetzer Polyglot (aider): ein Übungsordner unter practice/ ist eine Aufgabe (Stufe 3)."""
from pathlib import Path

from aufgabe import Aufgabe, DatenFehlen, Datenfehler, lies_text

NAME = "polyglot"
TEXTE = (".docs/introduction.md", ".docs/instructions.md", ".docs/instructions.append.md")


def lade(daten):
    wurzel = Path(daten) / "aider-polyglot" / "python" / "exercises" / "practice"
    if not wurzel.is_dir():
        raise DatenFehlen(f"Daten fehlen: {wurzel}")
    aufgaben = []
    for ordner in sorted(p for p in wurzel.iterdir() if p.is_dir()):
        u = ordner.name
        m = u.replace("-", "_")
        stub, test, beispiel = ordner / f"{m}.py", ordner / f"{m}_test.py", ordner / ".meta" / "example.py"
        if not (stub.is_file() and test.is_file() and beispiel.is_file()
                and (ordner / ".docs" / "instructions.md").is_file()):
            continue
        text = "\n\n".join(lies_text(ordner / t).strip("\n") for t in TEXTE if (ordner / t).is_file())
        dateien = {f"src/{m}.py": lies_text(stub)}
        lesen = []
        for hilfe in sorted(ordner.glob("*.py")):
            if hilfe.name in (stub.name, test.name):
                continue
            dateien[f"tests/{hilfe.name}"] = lies_text(hilfe)
            lesen.append(f"tests/{hilfe.name}")
        if not text:
            raise Datenfehler(f"{ordner}: Text der Übung ist leer")
        aufgaben.append(Aufgabe(
            benchmark=NAME, name=u, art="vorgabe", teil="", titel=f"Polyglot: {u}", text=text,
            dateien=dateien, aendern=[f"src/{m}.py"], lesen=lesen,
            abnahme={f"tests/test_{m}.py": lies_text(test)}, muster={f"src/{m}.py": lies_text(beispiel)}))
    return aufgaben
