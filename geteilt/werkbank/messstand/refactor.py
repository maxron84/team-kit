"""Umsetzer Refactoring (aider): ein Ordner mit Quelle und Test ist eine Aufgabe (Stufe 4)."""
import ast
import re
from pathlib import Path

from aufgabe import Aufgabe, DatenFehlen, Datenfehler, lies_text

NAME = "refactor"
ORT = ("aider-refactor", "refactor-benchmark")
WERTE = ("method", "method_children", "class_name", "class_children")
TOLERANZ = 0.10

# Nachbau nach dem README des Benchmarks: das Werkzeug von aider liegt nicht bei.
WERKZEUG = '''"""verify_refactor, nachgebaut nach dem README von aider-refactor (Knoten mit ast.walk gezählt)."""
import ast

TOLERANZ = 0.10


def _knoten(baum):
    return sum(1 for _ in ast.walk(baum))


def _innerhalb(ist, soll):
    return abs(ist - soll) <= TOLERANZ * soll


def verify_refactor(fname, method, method_children, class_name, class_children):
    try:
        baum = ast.parse(open(fname, encoding="utf-8").read())
    except SyntaxError as fehler:
        raise AssertionError(f"{fname} parst nicht: {fehler}") from None
    funktion = next((n for n in baum.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                     and n.name == method), None)
    if funktion is None:
        raise AssertionError(f"die Funktion {method} steht nicht direkt im Modul")
    ist = _knoten(funktion)
    if not _innerhalb(ist, method_children):
        raise AssertionError(f"{method} hat {ist} Knoten, erwartet {method_children} (höchstens 10 % Abweichung)")
    klasse = next((n for n in baum.body if isinstance(n, ast.ClassDef) and n.name == class_name), None)
    if klasse is None:
        raise AssertionError(f"die Klasse {class_name} steht nicht mehr im Modul")
    soll = class_children - method_children
    ist = _knoten(klasse)
    if not _innerhalb(ist, soll):
        raise AssertionError(f"{class_name} hat {ist} Knoten, erwartet {soll} (höchstens 10 % Abweichung)")
'''


def _werte(datei, text):
    """method, method_children, class_name, class_children aus dem Test (Zuweisungen mit Wert)."""
    try:
        baum = ast.parse(text)
    except SyntaxError as fehler:
        raise Datenfehler(f"{datei}: Test parst nicht ({fehler.msg})") from None
    gefunden = {}
    for n in ast.walk(baum):
        if (isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name)
                and n.targets[0].id in WERTE and isinstance(n.value, ast.Constant)):
            gefunden.setdefault(n.targets[0].id, n.value.value)
    fehlt = [w for w in WERTE if w not in gefunden]
    if fehlt:
        raise Datenfehler(f"{datei}: im Test fehlt {', '.join(fehlt)}")
    return gefunden


def _spalte(zeile, byte):
    return len(zeile.encode("utf-8")[:byte].decode("utf-8"))


def _ohne_erstes(zeilen, funktion, anfang):
    """Zeilen der Methode (ab Zeile `anfang`) ohne ersten Parameter samt Komma; `None` ohne Parameter."""
    a = funktion.args
    positional = a.posonlyargs + a.args
    if not positional:
        return None
    erst = positional[0]
    ganz = "\n".join(zeilen)
    vor = [len(z) + 1 for z in zeilen]

    def stelle(nummer, byte):
        i = nummer - anfang
        return sum(vor[:i]) + _spalte(zeilen[i], byte)

    von, bis = stelle(erst.lineno, erst.col_offset), stelle(erst.end_lineno, erst.end_col_offset)
    komma = re.match(r"\s*,\s*", ganz[bis:])
    return (ganz[:von] + ganz[bis + (komma.end() if komma else 0):]).split("\n")


def baue_muster(quelle, methode, klasse):
    """`(neuer Text, None)` oder `(None, Grund)`: Methode als Funktion hinter die Klasse (Plan, Stufe 4)."""
    try:
        baum = ast.parse(quelle)
    except SyntaxError as fehler:
        return None, f"Quelle parst nicht: {fehler.msg}"
    k = next((n for n in baum.body if isinstance(n, ast.ClassDef) and n.name == klasse), None)
    if k is None:
        return None, f"Klasse {klasse} nicht im Modul"
    m = next((n for n in k.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == methode),
             None)
    if m is None:
        return None, f"Methode {methode} fehlt in der Klasse {klasse}"
    zeilen = quelle.split("\n")
    anfang = min([m.lineno] + [d.lineno for d in m.decorator_list])
    teil = _ohne_erstes(zeilen[anfang - 1:m.end_lineno], m, anfang)
    if teil is None:
        return None, f"Methode {methode} hat keinen Parameter"
    einzug = " " * m.col_offset
    teil = [z[len(einzug):] if z.startswith(einzug) else z for z in teil]
    von, bis = anfang - 1, m.end_lineno       # Zeilen [von, bis) fallen weg, dazu eine Leerzeile daneben
    if bis < len(zeilen) and not zeilen[bis].strip():
        bis += 1
    elif von > 0 and not zeilen[von - 1].strip():
        von -= 1
    rest = zeilen[:von] + zeilen[bis:]
    ende = k.end_lineno - (bis - von)
    nach = rest[ende:]
    neu = rest[:ende] + ["", ""] + teil + ([""] if nach and nach[0].strip() else []) + nach
    text = re.sub(rf"\bself\.{re.escape(methode)}(?![A-Za-z0-9_])", methode, "\n".join(neu))
    return (text if text.endswith("\n") else text + "\n"), None


def lade(daten):
    wurzel = Path(daten).joinpath(*ORT)
    if not wurzel.is_dir():
        raise DatenFehlen(f"Daten fehlen: {wurzel}")
    aufgaben = []
    for ordner in sorted(p for p in wurzel.iterdir() if p.is_dir()):
        quellen = [p for p in ordner.glob("*.py") if not p.name.endswith("_test.py")]
        tests = list(ordner.glob("*_test.py"))
        anleitung = ordner / ".docs" / "instructions.md"
        if len(quellen) != 1 or len(tests) != 1 or not anleitung.is_file():
            continue
        q = quellen[0].stem
        if tests[0].name != f"{q}_test.py":
            continue
        quelle, testtext = lies_text(quellen[0]), lies_text(tests[0])
        alt = f'Path(__file__).parent / "{q}.py"'
        if alt not in testtext:
            raise Datenfehler(f"{tests[0]}: der Pfad zur Quelle {alt} fehlt im Test")
        w = _werte(tests[0], testtext)
        text = lies_text(anleitung).strip("\n")
        if not text:
            raise Datenfehler(f"{anleitung}: Text der Aufgabe ist leer")
        neu, _grund = baue_muster(quelle, w["method"], w["class_name"])
        aufgaben.append(Aufgabe(
            benchmark=NAME, name=ordner.name, art="refactoring", teil="", titel=f"Refactor: {ordner.name}",
            text=text,
            dateien={f"src/{q}.py": quelle, "tests/benchmark/__init__.py": "",
                     "tests/benchmark/refactor_tools.py": WERKZEUG},
            aendern=[f"src/{q}.py"], lesen=[],
            abnahme={f"tests/test_{q}.py": testtext.replace(
                alt, f'Path(__file__).parent.parent / "src" / "{q}.py"')},
            # ohne Muster: die Quelle bleibt, wie sie ist — die Referenz ist rot, die Meldung nennt die Methode
            muster={f"src/{q}.py": neu if neu is not None else quelle}))
    return aufgaben
