# Dateien und Pfade

## Regel

- Pfade sind `pathlib.Path`, zusammengesetzt mit `/`: `ordner / "stand.txt"`. Nie Text mit `+` oder
  `os.path.join` mischen.
- Jeder Zugriff auf Text nennt `encoding="utf-8"`; geschrieben wird mit `newline="\n"`. Ohne die Angabe nimmt
  Windows cp1252, und dieselbe Datei liest sich dort anders.
- Ein Pfad im Projekt kommt aus der Lage des Moduls oder aus einer Angabe, nie aus dem Arbeitsordner:
  `WURZEL = Path(__file__).resolve().parents[1]`.
- Schreiben ganz oder gar nicht: erst eine Datei daneben, dann `os.replace` auf das Ziel. Den Ordner legst du mit
  `mkdir(parents=True, exist_ok=True)` an.
- Eine Datei, die fehlen darf, prüfst du nicht vorher mit `exists()`; du liest sie und fängst `FileNotFoundError`.
- Große Dateien Zeile für Zeile (`with datei.open(encoding="utf-8") as f:`, dann `for zeile in f:`), kleine ganz
  mit `read_text`.
- Einträge speicherst du als JSON: `json.loads` und `json.dumps(..., ensure_ascii=False, indent=2)`. Zeilen mit eigenem
  Trennzeichen (`split("\t")`) macht ein Tab oder Zeilenumbruch in einem Namen unlesbar. Nennt die Schnittstelle CSV
  oder TSV, nimm das Modul `csv` und öffne mit `newline=""`. TOML lesen mit `tomllib`.

## Beispiel

```python
"""ablage: Stand der Maschine lesen und schreiben, ganz oder gar nicht."""
import json
import os
import tempfile
from pathlib import Path


def schreiben(ziel, daten):
    """Schreibt daten als JSON nach ziel: erst eine Datei daneben, dann os.replace; der Ordner entsteht, wenn er
    fehlt."""
    ziel = Path(ziel)
    ziel.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", dir=ziel.parent, suffix=".tmp",
                                     delete=False) as f:
        f.write(json.dumps(daten, ensure_ascii=False, indent=2) + "\n")
    os.replace(f.name, ziel)


def lesen(quelle):
    """Die Daten aus quelle; {} ohne Datei."""
    try:
        return json.loads(Path(quelle).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def werte(datei):
    """Die Zeilen SCHLUESSEL=Wert einer Datei als dict, die Werte ohne Anführungszeichen; Kommentare fallen weg."""
    ergebnis = {}
    for zeile in Path(datei).read_text(encoding="utf-8").splitlines():
        schluessel, gleich, wert = zeile.partition("=")
        if gleich and not zeile.startswith("#"):
            ergebnis[schluessel.strip()] = wert.strip().strip("\"'")
    return ergebnis
```

## Nicht so

- `open(pfad)` ohne `encoding`: Unter Windows liest es cp1252, und Umlaute gehen kaputt.
- Direkt ins Ziel schreiben: Bricht das Programm ab, bleibt eine halbe Datei.
- `if datei.exists(): text = datei.read_text()`: Dazwischen kann sie verschwinden; fang den Fehler.
- `os.chdir` im Code: Danach stimmt jeder relative Pfad im ganzen Prozess nicht mehr.
- Pfade als Text mit `/` oder `\\` von Hand zusammensetzen.
