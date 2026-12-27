"""Welle S89 (Kit-BL-620): Ein alter Test bekommt die Datenbank, die seine Seite neuerdings braucht.

DER ANLASS (2026-12-26, Kaskade 2 in `Feld N`)
    Ein Test aus Kaskade 1 lud die Startseite ohne db=, denn eine Datenbank gab es noch nicht. In Kaskade 2 las die
    Startseite ihre Liste daraus. planer.bestand_vorab hielt den alten Test für den Beweis, dass die neue Seite falsch
    ist, und bat das Modell: „Schreib den Text neu, ohne diese Fehler.“ Das Modell tat es: Es fing die PDOException und
    zeigte eine leere Liste. Alle Tests waren grün, keine Prüfrolle meldete es, und wäre die Datenbank einmal nicht
    erreichbar, sähe es für den Menschen aus, als wären alle Einträge weg.

WAS DAS MODUL TUT, ohne Modell
    fehlt: Scheitert ein Fall nur, weil er kein db= mitgab? Die Brücke zu PHP sagt es in ihrer Meldung
        (phpbruecke.OHNE_DB_HINWEIS, Kit-BL-611).
    mitgeben: derselbe Test mit Datenbank: with datenbank() as db: um den Rumpf des Falls und db=db in jedem Aufruf von
        seite und rufe. Was er prüft, bleibt Zeichen für Zeichen. None, wenn das nicht sicher geht; dann gilt der
        bisherige Weg.
"""
import ast
import re

MARKE = "Der Test gab kein db= mit"  # so beginnt phpbruecke.OHNE_DB_HINWEIS
MODUL = "phpbruecke"
AUFRUFE = ("seite", "rufe")
SCHEMA = 'rufe("src/daten/schema.php", "schema_anlegen", DB, db=db)'


def fehlt(ausgabe, fall):
    """Ob der Abschnitt des Falls in der Ausgabe von pytest (--tb=short) die MARKE trägt; None ohne seinen Abschnitt."""
    drin, teile = False, []
    for zeile in ausgabe.split("\n"):
        kopf = re.fullmatch(r"_{3,} (\S+) _{3,}", zeile.strip())
        if kopf:
            drin = re.search(rf"(?<!\w){re.escape(fall)}(?!\w)", kopf.group(1)) is not None
        elif zeile.startswith("="):
            drin = False
        elif drin:
            teile.append(zeile)
    return MARKE in " ".join(" ".join(teile).split()) if teile else None


def _ohne_db(fall):
    """Die Aufrufe von seite und rufe im Fall, die kein db= tragen."""
    return [k for k in ast.walk(fall) if isinstance(k, ast.Call) and isinstance(k.func, ast.Name)
            and k.func.id in AUFRUFE and not any(w.arg == "db" for w in k.keywords)]


def _geht(fall):
    """Ob sich der Rumpf des Falls einrücken lässt: kein Name db darin, kein Text über mehrere Zeilen (er bekäme
    Leerzeichen dazu), jede Anweisung unter der Zeile def."""
    namen = {k.id for k in ast.walk(fall) if isinstance(k, ast.Name)} | {k.arg for k in ast.walk(fall)
                                                                        if isinstance(k, ast.arg)}
    mehrzeilig = any(isinstance(k, (ast.Constant, ast.JoinedStr)) and k.end_lineno != k.lineno
                     and not (isinstance(k, ast.Constant) and not isinstance(k.value, (str, bytes)))
                     for k in ast.walk(fall))
    return "db" not in namen and not mehrzeilig and fall.body[0].lineno > fall.lineno


def _mit_argument(zeilen, aufruf):
    """Setzt db=db vor die Klammer zu des Aufrufs (zeilen sind Bytes; ast zählt die Spalten so)."""
    nr, spalte = aufruf.end_lineno - 1, aufruf.end_col_offset - 1
    while True:
        davor = zeilen[nr][:spalte].rstrip()
        if davor:
            break
        nr -= 1
        spalte = len(zeilen[nr])
    zusatz = b"db=db" if davor.endswith(b"(") else (b" db=db" if davor.endswith(b",") else b", db=db")
    zeilen[nr] = davor + zusatz + zeilen[nr][len(davor):]


def mitgeben(quelle, faelle, schema=False):
    """Der Test quelle, in dem die Fälle ihre Aufrufe mit einer leeren Datenbank machen (siehe oben), mit schema vorher
    die Tabellen anlegen (SCHEMA). None, wenn ein Fall fehlt, schon eine Datenbank hat, nichts aufruft oder der Umbau
    nicht sicher ist."""
    try:
        baum = ast.parse(quelle)
    except SyntaxError:
        return None
    laden = [k for k in baum.body if isinstance(k, ast.ImportFrom) and k.module == MODUL and not k.level]
    funktionen = {k.name: k for k in baum.body if isinstance(k, ast.FunctionDef)}
    ziele = [funktionen.get(name) for name in dict.fromkeys(faelle)]
    if len(laden) != 1 or any(a.asname or a.name == "*" for a in laden[0].names) or not ziele or None in ziele:
        return None
    if not all(_ohne_db(f) and _geht(f) for f in ziele):
        return None
    zeilen = [z.encode("utf-8") for z in quelle.split("\n")]
    for fall in sorted(ziele, key=lambda f: -f.lineno):  # von unten nach oben: So bleiben die Zeilen darüber
        for aufruf in sorted(_ohne_db(fall), key=lambda k: (-k.end_lineno, -k.end_col_offset)):
            _mit_argument(zeilen, aufruf)
        rumpf = fall.body[1:] if ast.get_docstring(fall, clean=False) is not None else fall.body
        if not rumpf:
            return None
        erste, letzte = rumpf[0].lineno - 1, fall.end_lineno
        ein = b" " * rumpf[0].col_offset
        kopf = [ein + b"with datenbank() as db:"] + ([ein + b"    " + SCHEMA.encode()] if schema else [])
        zeilen[erste:letzte] = kopf + [b"    " + z if z.strip() else z for z in zeilen[erste:letzte]]
    namen = {a.name for a in laden[0].names} | {"datenbank"} | ({"DB", "rufe"} if schema else set())
    # wie ruff sie ordnet: KONSTANTEN, Klassen, dann der Rest
    namen = sorted(namen, key=lambda n: (0 if n.isupper() else 1 if n[:1].isupper() else 2, n.lower()))
    zeilen[laden[0].lineno - 1:laden[0].end_lineno] = [f"from {MODUL} import {', '.join(namen)}".encode()]
    neu = b"\n".join(zeilen).decode("utf-8")
    try:
        danach = {k.name: k for k in ast.parse(neu).body if isinstance(k, ast.FunctionDef)}
    except SyntaxError:
        return None
    return neu if not any(_ohne_db(danach[f.name]) for f in ziele) else None
