# Fallen

## Regel

- Ein Vorgabewert wird einmal beim Laden gebildet: `def f(liste=[])` teilt die Liste über alle Aufrufe, und
  `def f(datei=OS_RELEASE)` sieht ein `monkeypatch` auf `OS_RELEASE` nie. Schreib `def f(datei=None)` und darin
  `datei = datei or OS_RELEASE`.
- Eine Funktion, die in einer Schleife entsteht (`lambda`), sieht die Variable der Schleife erst beim Aufruf, also
  ihren letzten Wert. Gib sie als Vorgabe mit: `lambda w=wert: w`.
- `is` prüft, ob es dasselbe Objekt ist; für Werte nimm `==`. `is` nur mit `None`, `True` und `False`.
- Ein Iterator (`map`, `filter`, ein Generator, eine offene Datei) lässt sich nur einmal lesen; brauchst du ihn
  zweimal, mach eine Liste daraus.
- `b = a` macht bei einer Liste keine Kopie: Ändert sich `b`, ändert sich `a`. Eine Kopie: `list(a)`, `dict(a)`.
- `float` rundet: Vergleiche mit `math.isclose`, rechne Geld in ganzen Cent.
- Den 31.02. gibt es nicht: Ein Datum liest `datetime.strptime(text, "%d.%m.%Y")`, es wirft dann `ValueError`. Wer Tag
  und Monat selbst mit 31 und 12 vergleicht, lässt ihn durch.
- `open` ohne `encoding` liest unter Windows cp1252, `subprocess.run(..., text=True)` ebenso: Gib
  `encoding="utf-8"` mit, wenn Umlaute vorkommen können.
- Ein Modul mit dem Namen eines Moduls der Standardbibliothek (`json.py`, `test.py`) verdeckt das echte.
- `except Exception` fängt auch Programmfehler wie `KeyError` und versteckt sie; fang die Ausnahme, die du meinst.

## Beispiel

```python
"""fallen: die sicheren Formen nebeneinander."""
import math
from datetime import datetime

OS_RELEASE = "/etc/os-release"


def sammeln(neu, liste=None):
    """Eine neue Liste mit neu am Ende; ohne liste beginnt sie leer."""
    return [*(liste or []), neu]


def quelle(datei=None):
    """Die Datei des Aufrufs oder OS_RELEASE, gelesen beim Aufruf (so wirkt monkeypatch)."""
    return datei or OS_RELEASE


def rechner(werte):
    """Je Wert eine Funktion, die genau diesen Wert liefert."""
    return [lambda w=wert: w for wert in werte]


def gleich(a, b):
    """Ob zwei Beträge in Euro gleich sind, auf den Cent."""
    return math.isclose(a, b, abs_tol=0.005)


def tag_aus(text):
    """Der Tag aus TT.MM.JJJJ oder T.M.JJJJ; ValueError, wenn es ihn nicht gibt."""
    return datetime.strptime(text, "%d.%m.%Y").date()


def zweimal(zahlen):
    """Summe und Anzahl aus einem Iterator: erst eine Liste, dann zweimal lesen."""
    liste = list(zahlen)
    return sum(liste), len(liste)
```

## Nicht so

- `def f(cache={})` als Speicher über Aufrufe: Niemand sieht, dass er wächst.
- `if wert is "ja"` oder `if zahl is 1000`: Das trifft mal, mal nicht.
- `for x in daten:` und danach noch einmal über `daten`, wenn `daten` ein Generator war: Die zweite Runde ist leer.
- `except Exception: return None` um einen ganzen Block.
- `round(2.675, 2)` für Geld: ergibt 2.67.
