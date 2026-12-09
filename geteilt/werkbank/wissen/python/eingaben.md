# Eingaben und Optionen

## Regel

- Den Aufruf liest `argparse` in `main(argv=None)`: `parser.parse_args(argv)`. Ohne `argv` nimmt es `sys.argv`, im
  Test bekommt es eine Liste.
- Je Befehl ein Unterbefehl (`add_subparsers(dest="befehl", required=True)`), je Option ein `add_argument` mit
  `help=` im Wortlaut der Schnittstelle. Ein neuer Befehl kommt in `main` und in die Hilfe, in derselben Stufe.
- Einen falschen Aufruf beendet `argparse` selbst: Meldung und Kurzhilfe auf stderr, Exit 2. Dafür fängt `main`
  kein `SystemExit`.
- Werte prüft `argparse` mit `type=` und `choices=`. Was es nicht prüfen kann, prüfst du in `main`, bevor du den
  Wert brauchst, und meldest es mit `parser.error("…")` (auch Exit 2).
- `main` gibt die Werte als einfache Argumente an die Funktionen weiter, nie das ganze `args`: So lassen sich die
  Funktionen ohne `argparse` testen.
- Fragen an den Menschen (`input`) nur, wenn die Schnittstelle sie nennt, und nur am Terminal
  (`sys.stdin.isatty()`); sonst gilt die Vorgabe oder eine Option.

## Beispiel

```python
"""werkzeug: der Einstieg mit dem Befehl status."""
import argparse
import sys
from pathlib import Path


def status(ziel, kurz):
    """Der Stand für den Ordner ziel, mit kurz nur der Pfad."""
    print(ziel if kurz else f"Ziel: {ziel}")


def main(argv=None):
    """Liest den Aufruf und ruft den Befehl. Exit 0; 2 bei falschem Aufruf (argparse)."""
    parser = argparse.ArgumentParser(prog="werkzeug", description="Der Stand der Maschine.")
    befehle = parser.add_subparsers(dest="befehl", required=True, metavar="befehl")
    st = befehle.add_parser("status", help="den Stand zeigen")
    st.add_argument("--kurz", action="store_true", help="nur den Pfad")
    st.add_argument("--ziel", type=Path, default=Path("."), help="der Ordner (Vorgabe: der aktuelle)")
    args = parser.parse_args(argv)
    if args.befehl == "status":
        if not args.ziel.is_dir():
            parser.error(f"--ziel: kein Ordner: {args.ziel}")
        status(args.ziel, args.kurz)
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Nicht so

- `sys.argv[1]` von Hand lesen: Fehlt die Angabe, endet das Programm mit einem `IndexError` statt mit Exit 2.
- `except SystemExit` um `parse_args`: Der falsche Aufruf soll mit Exit 2 enden.
- `args` an jede Funktion durchreichen: Jede hängt dann an allen Optionen.
- `print` für die Meldung eines falschen Aufrufs: `parser.error` schreibt auf stderr und endet mit Exit 2.
- Eine Hilfe, die einen Befehl nicht nennt, oder einen, den es nicht mehr gibt.
