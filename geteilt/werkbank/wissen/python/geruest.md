# Gerüst eines Moduls

## Regel

- Ein Modul unter `src/` hat auf oberster Ebene genau diese Folge:
  1. Der Docstring des Moduls, die erste Zeile `<name>: <was es tut>.` (die Übersicht von `plan` zeigt sie).
  2. Die imports, je einer in einer Zeile: erst die Standardbibliothek, dann die Module des Projekts.
  3. Konstanten groß geschrieben und die Ausnahmen des Moduls.
  4. Die Funktionen und Klassen, jede mit Docstring.
  5. Nur im Einstieg, ganz am Ende: `if __name__ == "__main__":` und darin nur `sys.exit(main())`.
- Auf oberster Ebene läuft nichts: Ein `import` des Moduls liest keine Datei, ruft kein Programm und gibt nichts
  aus. So laden die Tests es ohne Nebenwirkung.
- Eine Stufe ersetzt nur ganze Namen oberster Ebene: Funktion, Klasse, Konstante, import. Was du änderst, steht
  ganz da, mit Docstring.
- Der Einstieg hat `main(argv=None)`: Er liest die Angaben, ruft die Funktionen, fängt die Ausnahmen des Projekts,
  schreibt die Meldung auf stderr und gibt den Exit-Code zurück. Die Tests rufen `main([...])` direkt.
- Ein anderes Modul des Projekts nutzt du mit `import name` und `name.funktion(...)`, nie als Prozess.

## Beispiel

```python
"""status: zeigt den Stand der Maschine.

Liest die Version aus der os-release-Datei; der Einstieg ist main.
"""
import argparse
import sys
from pathlib import Path

OS_RELEASE = Path("/etc/os-release")


class StatusFalsch(Exception):
    """Ein Fakt lässt sich nicht lesen; der Text nennt welchen und warum."""


def version(datei=None):
    """Die VERSION_ID aus der os-release-Datei (Vorgabe OS_RELEASE), ohne Anführungszeichen.

    StatusFalsch, wenn die Datei fehlt oder keine VERSION_ID nennt.
    """
    datei = Path(datei or OS_RELEASE)
    try:
        zeilen = datei.read_text(encoding="utf-8").splitlines()
    except OSError as fehler:
        raise StatusFalsch(f"{datei} nicht lesbar: {fehler.strerror}") from None
    for zeile in zeilen:
        if zeile.startswith("VERSION_ID="):
            return zeile.partition("=")[2].strip("\"'")
    raise StatusFalsch(f"keine VERSION_ID in {datei}")


def main(argv=None):
    """Der Einstieg: status version zeigt die Version. Exit 0; 1 bei einem Fehler; 2 bei falschem Aufruf."""
    parser = argparse.ArgumentParser(prog="status")
    parser.add_argument("befehl", choices=["version"])
    args = parser.parse_args(argv)
    try:
        if args.befehl == "version":
            print(f"Version: {version()}")
    except StatusFalsch as fehler:
        print(f"status: {fehler}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## Nicht so

- Code oberster Ebene außer Definitionen, etwa `daten = lade()` oder ein `print`: Er läuft bei jedem import.
- `from modul import *`: Niemand sieht mehr, woher ein Name kommt.
- Logik im Block `if __name__ == "__main__":`: Kein Test erreicht sie; sie gehört in `main`.
- `sys.exit` tief in einer Funktion: Nur `main` kennt die Exit-Codes, und `sys.exit` steht nur im Startblock.
- Ein Modul mit dem Namen eines Moduls der Standardbibliothek (`json.py`, `string.py`): Es verdeckt das echte.
