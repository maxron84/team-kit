# Stil

## Regel

- Namen auf Deutsch wie im Projekt: Funktionen und Variablen klein mit `_` (`updates_zaehlen`, `zeile`), Klassen
  mit großem Wortanfang (`StatusFalsch`, `Fakt`), Konstanten ganz groß (`OS_RELEASE`). Ein Name sagt, was drin ist;
  Umlaute in Namen schreibst du aus (`zaehlen`).
- Jedes Modul, jede Klasse und jede Funktion hat einen Docstring: was sie tut, was sie zurückgibt, welche Ausnahme
  sie wirft. Kommentare nur, wo der Code nicht für sich spricht; kein auskommentierter Code.
- Eine Funktion tut eine Sache, mit höchstens rund 30 Zeilen; sonst teilst du sie.
- Zeilen höchstens 120 Zeichen, Einrückung vier Leerzeichen.
- imports oben, je einer in einer Zeile, ohne `*`; ungenutzte fallen weg.
- Kein veränderlicher globaler Zustand: Eine Funktion bekommt, was sie braucht, als Argument und gibt ihr Ergebnis
  zurück. Konstanten oben im Modul sind erlaubt.
- `pathlib` für Pfade, f-Strings für Text, `with` für Dateien, `enumerate` statt eines eigenen Zählers.
- Ziel ist Python ab 3.11: `tomllib`, `list[str]` und `X | None` gehen.

## Beispiel

```python
"""zusammenfassung: fasst die Fakten der Maschine in Zeilen."""
from pathlib import Path

BREITE = 20


def zeile_mit_label(label, wert):
    """Eine Zeile aus Label und Wert, das Label auf BREITE Zeichen aufgefüllt."""
    return f"{label + ':':<{BREITE}} {wert}"


def mit_praefix(namen, praefix):
    """Die Zahl der Namen, die mit praefix beginnen."""
    return sum(1 for name in namen if name.startswith(praefix))


def nummeriert(zeilen):
    """Die Zeilen mit Nummer ab 1."""
    return [f"{nummer}. {zeile}" for nummer, zeile in enumerate(zeilen, start=1)]


def bericht(ordner: Path) -> list[str]:
    """Die Zeilen des Berichts über die .deb-Dateien in ordner."""
    namen = sorted(p.name for p in ordner.glob("*.deb"))
    return nummeriert([zeile_mit_label("Bibliotheken", mit_praefix(namen, "lib")),
                       zeile_mit_label("Pakete", len(namen))])
```

## Nicht so

- `global zaehler` und Funktionen, die Werte anderer Module ändern.
- Englische und deutsche Namen gemischt, Abkürzungen wie `tmp2`, `d` oder `x`.
- Ein Docstring, der den Code nacherzählt, statt zu sagen, was die Funktion leistet.
- `try` und `if` über viele Ebenen verschachtelt: Kehre früh zurück.
- Zeilen über 120 Zeichen und Tabs.
