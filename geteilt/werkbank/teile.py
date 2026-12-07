"""Teile (K25, BL-34): Bleibt die Antwort einer Rolle zweimal leer oder abgeschnitten, zerlegt das Programm den
Auftrag in höchstens TEILE Teile und fügt die Antworten wieder zusammen. Hier die Hilfen, die jede Rolle nutzt."""
import ast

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


def _rest(text, namen):
    """Die Zeilen ohne import-Zeilen und ohne die Knoten oberster Ebene mit diesen Namen, ohne Leerzeilen; None, wenn
    der Text kein Python ist."""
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
                or ziele & set(namen)):
            anfang = min([knoten.lineno] + [d.lineno for d in getattr(knoten, "decorator_list", [])])
            weg.update(range(anfang - 1, knoten.end_lineno))
    return [z for i, z in enumerate(text.split("\n")) if i not in weg and z.strip()]


def ausserhalb(vorher, nachher, namen):
    """True, wenn sich zwischen vorher und nachher etwas außerhalb der Funktionen, Klassen und Werte namen geändert
    hat; import-Zeilen und Leerzeilen zählen nicht. Ist einer der Texte kein Python: False, das zeigen die Tests
    (K25)."""
    alt, neu = _rest(vorher, namen), _rest(nachher, namen)
    return alt is not None and neu is not None and alt != neu
