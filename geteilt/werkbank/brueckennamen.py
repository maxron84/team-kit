"""Die Namen, die ein Test aus einer Brücke holt (Welle S93, Kit-BL-661): flutterbruecke, jsbruecke, phpbruecke und
pwshbruecke bringt das Kit mit, niemand ändert sie. Einen Namen, den es dort nicht gibt, sieht das Kit darum ohne Modell und ohne
Lauf, bevor der Test gilt.

In der Generalprobe für Flutter schrieb das Modell from flutterbruecke import …, gespeicherte statt gespeichert. Der
Test galt, denn rot soll er vor dem Bau ja sein; erst die Selbstprüfung von plan zeigte es, und der neue Test kostete
drei Minuten.

richten(text, wurzel) liefert (Text, Fehler): Verfehlt ein Name genau einen, den es gibt, nur knapp
(selbstpruefung.naechster_name), steht im Text der richtige; sonst nennt ein Satz je Name alle, die es gibt. Geprüft
wird, was der Test importiert, was er über import flutterbruecke ruft und was er mit der App tut (with app() as a: a.…)."""
import ast
import re
from pathlib import Path

import kitpfade
import selbstpruefung

HIER = Path(__file__).resolve().parent
BRUECKEN = {"flutterbruecke": "flutter", "jsbruecke": "js", "browserblick": "js", "phpbruecke": "php",
            "pwshbruecke": "pwsh"}
OEFFNEN = ("app", "zeige")


def _baum(bruecke, wurzel):
    """Der Syntaxbaum der Brücke: die im Testordner des Projekts, sonst die des Kits; None, wenn es keine gibt."""
    for pfad in (Path(wurzel) / kitpfade.testordner() / f"{bruecke}.py", HIER / BRUECKEN[bruecke] / f"{bruecke}.py"):
        try:
            return ast.parse(pfad.read_text(encoding="utf-8"))
        except (OSError, SyntaxError, UnicodeDecodeError):
            continue
    return None


def _oeffentlich(knoten):
    """Was ein Test nehmen soll: die Funktionen und Klassen auf der obersten Ebene ohne _ vorn, dazu die Konstanten, die
    der Docstring nennt; die übrigen braucht nur die Brücke selbst."""
    raus, doku = [], ast.get_docstring(knoten) or ""
    for k in knoten.body:
        if isinstance(k, (ast.FunctionDef, ast.ClassDef)):
            raus.append(k.name)
        elif isinstance(k, ast.Assign):
            raus += [z.id for ziel in k.targets for z in ast.walk(ziel)
                     if isinstance(z, ast.Name) and re.search(rf"\b{z.id}\b", doku)]
    return [n for n in dict.fromkeys(raus) if not n.startswith("_")]


def _alle(knoten):
    """Jeder Name, der irgendwo darin entsteht, auch in einem if oder als Feld (self.x): Was hier steht, gilt."""
    raus = set()
    for k in ast.walk(knoten):
        if isinstance(k, (ast.FunctionDef, ast.ClassDef)):
            raus.add(k.name)
        elif isinstance(k, ast.Name) and isinstance(k.ctx, ast.Store):
            raus.add(k.id)
        elif isinstance(k, ast.Attribute) and isinstance(k.ctx, ast.Store):
            raus.add(k.attr)
        elif isinstance(k, ast.alias):
            raus.add((k.asname or k.name).split(".")[0])
    return raus


def _apps(funktion, oeffner):
    """Die Namen, unter denen eine Funktion eine App hält (with app() as a), ohne solche, die dort auch etwas anderes
    sind."""
    ziele, namen = set(), set()
    for k in ast.walk(funktion):
        for teil in getattr(k, "items", ()) if isinstance(k, (ast.With, ast.AsyncWith)) else ():
            ruf, ziel = teil.context_expr, teil.optional_vars
            if isinstance(ruf, ast.Call) and isinstance(ziel, ast.Name) and _name(ruf.func) in oeffner:
                ziele.add(id(ziel))
                namen.add(ziel.id)
    andere = {k.id for k in ast.walk(funktion)
              if isinstance(k, ast.Name) and isinstance(k.ctx, ast.Store) and id(k) not in ziele}
    return namen - andere - {a.arg for a in ast.walk(funktion) if isinstance(a, ast.arg)}


def _name(knoten):
    """app, flutterbruecke.app; sonst leer."""
    if isinstance(knoten, ast.Name):
        return knoten.id
    if isinstance(knoten, ast.Attribute) and isinstance(knoten.value, ast.Name):
        return f"{knoten.value.id}.{knoten.attr}"
    return ""


def richten(text, wurzel):
    """(Text, Fehler), siehe oben. Ohne Brücke im Test, ohne ihre Datei oder bei falscher Syntax bleibt der Text, wie er
    ist."""
    try:
        test = ast.parse(text)
    except SyntaxError:
        return text, []
    stellen, fehler = [], {}

    def pruefe(name, bekannt, gute, satz, orte):
        if name in bekannt or name.startswith("__") or name == "*":
            return
        richtig = selbstpruefung.naechster_name(name, gute)
        if richtig is None:
            fehler.setdefault(name, f"{satz}; es gibt: {', '.join(gute)}")
        stellen.extend((*ort, name, richtig) for ort in orte if richtig)

    def vorn(knoten):
        return knoten.lineno, knoten.col_offset

    def hinten(attribut):
        return attribut.end_lineno, attribut.end_col_offset - len(attribut.attr.encode("utf-8"))

    for bruecke in BRUECKEN:
        module, oeffner, importe = set(), set(), []
        for k in ast.walk(test):
            if isinstance(k, ast.Import):
                module |= {a.asname or a.name for a in k.names if a.name == bruecke}
            elif isinstance(k, ast.ImportFrom) and k.module == bruecke and not k.level:
                importe += k.names
        baum = _baum(bruecke, wurzel) if module or importe else None
        if baum is None:
            continue
        bekannt, gute = _alle(baum), _oeffentlich(baum)
        for a in importe:
            orte = [vorn(a)] + [vorn(k) for k in ast.walk(test) if isinstance(k, ast.Name) and k.id == a.name
                                and a.asname is None]
            pruefe(a.name, bekannt, gute, f"{bruecke} hat kein {a.name}", orte)
            oeffner |= {a.asname or a.name} if a.name in OEFFNEN else set()
        oeffner |= {f"{m}.{o}" for m in module for o in OEFFNEN}
        for k in ast.walk(test):
            if isinstance(k, ast.Attribute) and isinstance(k.value, ast.Name) and k.value.id in module:
                pruefe(k.attr, bekannt, gute, f"{bruecke} hat kein {k.attr}", [hinten(k)])
        klasse = next((k for k in baum.body if isinstance(k, ast.ClassDef) and k.name == "App"), None)
        if klasse is None:
            continue
        griffe, taten = _alle(klasse), [n for n in _oeffentlich(klasse)] + ["aufrufe"]
        for funktion in [k for k in ast.walk(test) if isinstance(k, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            apps = _apps(funktion, oeffner)
            for k in ast.walk(funktion):
                if isinstance(k, ast.Attribute) and isinstance(k.value, ast.Name) and k.value.id in apps:
                    pruefe(k.attr, griffe, taten, f"Die App hat kein {k.value.id}.{k.attr}", [hinten(k)])
    zeilen = [z.encode("utf-8") for z in text.split("\n")]
    for zeile, spalte, alt, neu in sorted(set(stellen), reverse=True):
        z = zeilen[zeile - 1]
        zeilen[zeile - 1] = z[:spalte] + neu.encode("utf-8") + z[spalte + len(alt.encode("utf-8")):]
    return "\n".join(z.decode("utf-8") for z in zeilen), list(fehler.values())
