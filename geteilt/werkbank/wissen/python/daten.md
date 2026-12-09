# Daten und Typen

## Regel

- Ein Datensatz mit festen Feldern ist eine `dataclass`, unveränderlich, wo es geht (`@dataclass(frozen=True)`).
  Kein dict mit festen Schlüsseln, kein Tupel, dessen Stellen man sich merken muss.
- Eine Funktion gibt einen Typ zurück. Fehlt ein Ergebnis, ist das entweder ein Wert, den die Schnittstelle nennt
  (`None`, `[]`), oder eine Ausnahme, nie mal das eine, mal das andere.
- Listen und dicts, die du bekommen hast, änderst du nicht; du baust neue: `[f for f in fakten if f.wert]`.
- Ein Vorgabewert ist unveränderlich: `None`, eine Zahl, ein Text, ein Tupel, nie `[]` oder `{}`.
- Feste Auswahlen sind Konstanten (`STUFEN = ("ok", "warnung", "fehler")`) oder ein `Enum`, keine Texte, die an
  mehreren Stellen stehen.
- Zahlen für Menschen formatierst du beim Ausgeben; gerechnet wird mit `int` und `float`, Geld in ganzen Cent oder
  mit `decimal.Decimal`.
- Typangaben an Funktionen, wo sie dem Leser helfen: `def fakten(datei: Path) -> list[Fakt]:`.

## Beispiel

```python
"""fakten: die Fakten der Maschine als Datensätze."""
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Fakt:
    """Ein Fakt für die Ausgabe: ein festes Label und sein Wert."""
    label: str
    wert: str

    def zeile(self) -> str:
        """Die Zeile für stdout: Label, Doppelpunkt, Wert."""
        return f"{self.label}: {self.wert}"


def fakten(werte: dict[str, str], labels: dict[str, str]) -> list[Fakt]:
    """Je Schlüssel aus labels, den werte kennt, ein Fakt, in der Folge von labels."""
    return [Fakt(label, werte[schluessel]) for schluessel, label in labels.items() if schluessel in werte]


def ohne(fakten_liste: list[Fakt], labels: tuple[str, ...] = ()) -> list[Fakt]:
    """Eine neue Liste ohne die Fakten, deren Label in labels steht; die alte bleibt, wie sie ist."""
    return [f for f in fakten_liste if f.label not in labels]


def ausgabe(datei: Path) -> list[str]:
    """Die Zeilen für die Version aus einer os-release-Datei."""
    werte = dict(z.split("=", 1) for z in datei.read_text(encoding="utf-8").splitlines() if "=" in z)
    return [f.zeile() for f in fakten(werte, {"VERSION_ID": "Debian-Version"})]
```

## Nicht so

- `def sammeln(neu, liste=[])`: Die Liste lebt über alle Aufrufe; jeder Aufruf hängt an die vom vorigen an.
- Eine Funktion, die die Liste ändert, die sie bekommen hat, und sie zurückgibt: Der Aufrufer sieht beide
  Änderungen.
- `return None` in einem Zweig und eine Liste im anderen, ohne dass die Schnittstelle es sagt.
- Geldbeträge in `float` vergleichen: `0.1 + 0.2 == 0.3` ist falsch.
- Ein dict als Datensatz durch viele Funktionen reichen: Ein Tippfehler im Schlüssel fällt erst spät auf.
