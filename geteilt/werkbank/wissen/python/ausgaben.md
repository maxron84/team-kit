# Text und Ausgaben

## Regel

- Auf stdout steht das Ergebnis, sonst nichts: je Fakt eine Zeile, vorn ein festes Label im Wortlaut der
  Schnittstelle (`print(f"Debian-Version: {version}")`). Hinweise und Meldungen gehen auf stderr:
  `print(f"werkzeug: {fehler}", file=sys.stderr)`.
- Text baust du mit f-Strings; Zahlen formatierst du dort (`f"{anteil:.1f} %"`, `f"{zahl:>5}"`).
- Typografische Anführungszeichen und Gedankenstriche stehen in Zeichenketten nur als Escape:
  `"\u201eja\u201c"` für „ja“, `"\u2014"` für den Gedankenstrich. Dann überlebt der Wortlaut jede Antwort des
  Modells, und der Vergleich im Test bleibt sicher.
- Zeilenenden: Gelesener Text wird mit `splitlines()` oder `.replace("\r\n", "\n")` gleich; geschrieben wird `\n`.
- Mehrzeiliger fester Text steht als Konstante (mit `textwrap.dedent` oder als Liste von Zeilen), nicht mitten in
  der Logik.
- Farbe oder Tabellen nur, wenn die Schnittstelle sie nennt und stdout ein Terminal ist (`sys.stdout.isatty()`);
  ein Test liest immer den reinen Text.

## Beispiel

```python
"""bericht: die Zeilen des Stands für stdout."""
import sys
import textwrap

KOPF = textwrap.dedent("""\
    Stand der Maschine
    ==================
""")


def zeilen(fakten):
    """Je (Label, Wert) eine Zeile Label: Wert, in der Folge der Fakten."""
    return [f"{label}: {wert}" for label, wert in fakten]


def zitat(text):
    """Der Text in deutschen Anführungszeichen, als Escape geschrieben."""
    return f"\u201e{text}\u201c"


def ausgeben(fakten, hinweis=None):
    """Der Kopf und die Zeilen auf stdout, der Hinweis auf stderr."""
    sys.stdout.write(KOPF)
    for zeile in zeilen(fakten):
        print(zeile)
    if hinweis:
        print(f"bericht: {zitat(hinweis)}", file=sys.stderr)
```

## Nicht so

- `print("Fehler: ...")` auf stdout: Die Meldung landet in der Ausgabe, die ein Test oder ein anderes Programm
  liest.
- Typografische Zeichen direkt in Zeichenketten, die ein Test wörtlich vergleicht.
- `"Version: " + str(v) + " (" + quelle + ")"`: Nimm einen f-String.
- Wechselnde Labels oder Spalten aus Leerzeichen, deren Breite vom Inhalt abhängt.
- `print(..., end="")` in einer Schleife und am Ende kein Zeilenende.
