# Fehler und Ausnahmen

## Regel

- Jedes Modul hat seine Ausnahme, abgeleitet von `Exception`, mit einem Docstring, wann sie kommt:
  `class StatusFalsch(Exception)`. Ihr Text nennt, was fehlt und wo: `f"keine VERSION_ID in {datei}"`.
- Ein Fehler ist laut: `raise`, nie ein stilles `return None` oder ein leerer Wert, der wie ein Ergebnis aussieht.
- `except` fängt nur, was du an dieser Stelle behandelst, so eng wie möglich (`except OSError`, nicht
  `except Exception`), und tut etwas damit: neu werfen mit Grund oder eine Vorgabe nehmen, die die Schnittstelle
  nennt.
- Wirfst du aus einem `except` heraus, dann `raise NeuFalsch(...) from fehler` (die Ursache bleibt) oder
  `from None` (die Meldung sagt schon alles).
- Erst `main` macht aus einer Ausnahme des Projekts eine Meldung auf stderr und einen Exit-Code: 0 gelungen, 1 ein
  Fehler bei der Arbeit, 2 ein falscher Aufruf (das tut `argparse` selbst). Andere Codes nur, wenn die Schnittstelle
  sie nennt; Codes und Meldungen aus der Schnittstelle Zeichen für Zeichen.
- Ein Programmfehler (`KeyError`, `TypeError`) bleibt ein Programmfehler: `main` fängt ihn nicht, der Traceback
  zeigt die Stelle.

## Beispiel

```python
"""updates: zählt die wartenden Updates."""
import os
import subprocess
import sys

APT = "apt"


class UpdatesFalsch(Exception):
    """apt lässt sich nicht fragen; der Text nennt den Grund."""


def zaehlen():
    """Die Zahl der Pakete, die APT als aktualisierbar nennt (die Zeilen mit /). UpdatesFalsch, wenn APT fehlt, nicht
    antwortet oder mit einem Fehler endet."""
    apt = APT
    try:
        lauf = subprocess.run([apt, "list", "--upgradable"], check=False, capture_output=True, text=True,
                              timeout=120, env=dict(os.environ, LC_ALL="C"))
    except FileNotFoundError:
        raise UpdatesFalsch(f"{apt} fehlt") from None
    except subprocess.TimeoutExpired as fehler:
        raise UpdatesFalsch(f"{apt} antwortet nicht") from fehler
    if lauf.returncode != 0:
        raise UpdatesFalsch(f"{apt} endete mit {lauf.returncode}: {lauf.stderr.strip()[:200]}")
    return sum(1 for zeile in lauf.stdout.splitlines() if "/" in zeile)


def main(argv=None):
    """Der Einstieg: die Zahl auf stdout, Exit 0; ein Fehler auf stderr, Exit 1."""
    try:
        print(f"Wartende Updates: {zaehlen()}")
    except UpdatesFalsch as fehler:
        print(f"updates: {fehler}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Nicht so

- `except: pass` oder `except Exception: pass`: Der Fehler verschwindet, und das Ergebnis lügt.
- `except Exception as e: print(e)` mitten im Code: Meldung und Exit-Code gehören nach `main`.
- `return -1` oder `return ""` als Zeichen für einen Fehler: Der Aufrufer rechnet damit weiter.
- `assert` für Eingaben: Mit `python -O` fällt die Prüfung weg; prüf mit `if` und `raise`.
- Eine Meldung auf stdout: Sie mischt sich in die Ausgabe, die ein Test oder ein anderes Programm liest.
