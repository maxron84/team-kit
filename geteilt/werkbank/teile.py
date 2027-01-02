"""Teile (K25, BL-34): Bleibt die Antwort einer Rolle zweimal leer oder abgeschnitten, zerlegt das Programm den
Auftrag in höchstens TEILE Teile und fügt die Antworten wieder zusammen. Hier die Hilfen, die jede Rolle nutzt."""
import ast
import re

TEILE = 4


def gruppen(liste, hoechstens=None):
    """Die Liste in höchstens TEILE zusammenhängende Gruppen, in ihrer Folge und so gleich groß wie möglich; leer bei
    leerer Liste (K25)."""
    hoechstens = TEILE if hoechstens is None else hoechstens
    n = min(len(liste), hoechstens)
    ergebnis, i = [], 0
    for k in range(n):
        j = i + len(liste) // n + (1 if k < len(liste) % n else 0)
        ergebnis.append(list(liste[i:j]))
        i = j
    return ergebnis


def _ist_start(knoten):
    """Ist der Knoten oberster Ebene der Startblock if __name__ == "__main__":?"""
    return (isinstance(knoten, ast.If) and isinstance(knoten.test, ast.Compare) and len(knoten.test.comparators) == 1
            and {ast.unparse(knoten.test.left), ast.unparse(knoten.test.comparators[0])} == {"__name__",
                                                                                            "'__main__'"})


def hat_start(text):
    """Hat der Text in Python einen Startblock? False auch, wenn er kein Python ist."""
    try:
        return any(_ist_start(k) for k in ast.parse(text.replace("\r\n", "\n").lstrip(chr(0xFEFF))).body)
    except SyntaxError:
        return False


def _rest(text, namen, ohne_start=False):
    """Die Zeilen ohne import-Zeilen und ohne die Knoten oberster Ebene mit diesen Namen, ohne Leerzeilen; None, wenn
    der Text kein Python ist. Mit ohne_start auch ohne den Startblock (Welle S60, Kit-BL-541)."""
    text = text.replace("\r\n", "\n").lstrip(chr(0xFEFF))
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return None
    weg = set()
    for knoten in baum.body:
        ziele = {z.id for z in getattr(knoten, "targets", []) if isinstance(z, ast.Name)}
        ziel = getattr(knoten, "target", None)
        if isinstance(ziel, ast.Name):
            ziele.add(ziel.id)
        if (isinstance(knoten, (ast.Import, ast.ImportFrom)) or getattr(knoten, "name", None) in namen
                or ziele & set(namen) or (ohne_start and _ist_start(knoten))):
            anfang = min([knoten.lineno] + [d.lineno for d in getattr(knoten, "decorator_list", [])])
            weg.update(range(anfang - 1, knoten.end_lineno))
    return [z for i, z in enumerate(text.split("\n")) if i not in weg and z.strip()]


def ausserhalb(vorher, nachher, namen):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Funktionen, Klassen und Werte namen geändert
    hat; import-Zeilen und Leerzeilen zählen nicht. Ist einer der Texte kein Python: False, das zeigen die Tests
    (K25). Der Startblock zählt zu main, und einer, der fehlte, darf dazukommen (Welle S60, Kit-BL-541): Im Feld
    fehlte er in einem Einstieg, und die Kaskade, die ihn nachtragen sollte, durfte nur Funktionen ändern."""
    ohne_start = "main" in namen or not hat_start(vorher)
    alt, neu = _rest(vorher, namen, ohne_start), _rest(nachher, namen, ohne_start)
    return alt is not None and neu is not None and alt != neu


def _genutzt(baum):
    """Die Namen, die der Code nutzt; auch die in __all__ und in einer Annotation in Anführungszeichen."""
    wo = [f for k in ast.walk(baum) for f in (getattr(k, "annotation", None), getattr(k, "returns", None)) if f is not None]
    wo += [k.value for k in baum.body if isinstance(k, ast.Assign) for z in k.targets if getattr(z, "id", "") == "__all__"]
    texte = [x.value for f in wo for x in ast.walk(f) if isinstance(x, ast.Constant) and isinstance(x.value, str)]
    return {k.id for k in ast.walk(baum) if isinstance(k, ast.Name)}.union(*(re.findall(r"\w+", t) for t in texte))


def ohne_tote_importe(vorher, nachher):
    """Welle S134 (Kit-BL-829): nachher ohne jeden import oberster Ebene, den der Code vorher nutzte und jetzt nicht mehr;
    Zeilenenden LF. Das Modell schreibt in einer Stufe nur ganze Funktionen: Ruft die neue etwas nicht mehr auf, kann es
    den import dazu nicht entfernen, und ruff lehnte den Code ab (F401), zweimal im Plan und noch einmal im Bau. Ein
    import, den vorher schon niemand nutzte, bleibt, ebenso einer mit noqa: Der hat einen anderen Grund."""
    try:
        alt, neu = (ast.parse(t.lstrip(chr(0xFEFF))) for t in (vorher, nachher))
    except SyntaxError:
        return nachher
    tot, zeilen = _genutzt(alt) - _genutzt(neu), nachher.split("\n")
    for k in reversed(neu.body):
        if not isinstance(k, (ast.Import, ast.ImportFrom)) or getattr(k, "module", None) == "__future__":
            continue
        bleiben = [a for a in k.names if (a.asname or a.name.split(".")[0]) not in tot]
        allein = not any(x is not k and x.lineno <= k.end_lineno and x.end_lineno >= k.lineno for x in neu.body)
        if len(bleiben) < len(k.names) and allein and "noqa" not in "".join(zeilen[k.lineno - 1:k.end_lineno]):
            k.names = bleiben
            zeilen[k.lineno - 1:k.end_lineno] = [ast.unparse(k)] if bleiben else []
    return "\n".join(zeilen)
