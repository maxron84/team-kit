# Datenbank mit sqlite3

## Regel

- Nur das Modul `sqlite3` der Standardbibliothek. Die Datenbank ist eine Datei: Ihr Pfad kommt als Parameter,
  sonst aus `WERKZEUG_DB`, gelesen beim Aufruf. Jeder Test bekommt eine frische unter `tmp_path`.
- Eine Funktion öffnet die Verbindung, mit `row_factory = sqlite3.Row` und `PRAGMA foreign_keys = ON`; ohne das
  prüft sqlite kein `REFERENCES`. Wer sie öffnet, schließt sie: `with contextlib.closing(verbinden()) as v:`.
- Werte stehen nie im SQL-Text, sondern als Parameter: `?` im SQL und ein Tupel dazu. Namen von Tabellen und
  Spalten kommen aus dem Code, nie aus einer Eingabe.
- Geschrieben wird in einer Transaktion: `with verbindung:` committet am Ende und nimmt bei einer Ausnahme alles
  zurück. Die Verbindung schließt es nicht.
- Das Schema legt eine Funktion an: `CREATE TABLE IF NOT EXISTS`, `NOT NULL`, `UNIQUE`, Fremdschlüssel. Eine
  vorhandene Tabelle ändert das nicht: Fehlt in `PRAGMA table_info(<tabelle>)` eine neue Spalte, ergänzt sie
  `ALTER TABLE … ADD COLUMN … DEFAULT …`.
- Geld in ganzen Cent (`INTEGER`), ein Datum als Text `JJJJ-MM-TT` (`date.isoformat()`), nie `REAL` für Beträge.
- Zählt die Folge, steht `ORDER BY` in der Abfrage; ohne ist sie zufällig.
- `sqlite3.IntegrityError` (`UNIQUE`, Fremdschlüssel) wird eine Ausnahme des Projekts, die den Wert nennt.

## Beispiel

```python
"""buchungen: Einnahmen und Ausgaben in einer sqlite-Datenbank."""
import os
import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS kategorien (id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS buchungen (id INTEGER PRIMARY KEY, datum TEXT NOT NULL,
    kategorie_id INTEGER NOT NULL REFERENCES kategorien(id), cent INTEGER NOT NULL);
"""


class BuchungenFalsch(Exception):
    """Die Datenbank lehnt eine Änderung ab; der Text nennt den Wert."""


def verbinden(pfad=None):
    """Die Verbindung zu pfad, sonst WERKZEUG_DB, sonst ~/.werkzeug/buchungen.db."""
    pfad = Path(pfad or os.environ.get("WERKZEUG_DB") or Path.home() / ".werkzeug" / "buchungen.db")
    pfad.parent.mkdir(parents=True, exist_ok=True)
    verbindung = sqlite3.connect(pfad)
    verbindung.row_factory = sqlite3.Row
    verbindung.execute("PRAGMA foreign_keys = ON")
    return verbindung


def anlegen(verbindung):
    """Legt die Tabellen an, die fehlen."""
    verbindung.executescript(SCHEMA)


def kategorie(verbindung, name):
    """Legt eine Kategorie an, gibt ihre id zurück. BuchungenFalsch, wenn es sie gibt."""
    try:
        with verbindung:
            zeiger = verbindung.execute("INSERT INTO kategorien (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        raise BuchungenFalsch(f"Kategorie {name} gibt es schon") from None
    return zeiger.lastrowid


def buchen(verbindung, datum, kategorie_id, cent):
    """Bucht cent am Tag datum (date). BuchungenFalsch ohne die Kategorie."""
    try:
        with verbindung:
            verbindung.execute("INSERT INTO buchungen (datum, kategorie_id, cent) VALUES (?, ?, ?)",
                               (datum.isoformat(), kategorie_id, cent))
    except sqlite3.IntegrityError:
        raise BuchungenFalsch(f"keine Kategorie mit id {kategorie_id}") from None


def summen(verbindung):
    """Je Kategorie (name, Summe in Cent), nach Namen geordnet."""
    zeilen = verbindung.execute("SELECT k.name, SUM(b.cent) AS cent FROM buchungen b "
                                "JOIN kategorien k ON k.id = b.kategorie_id GROUP BY k.name ORDER BY k.name")
    return [(z["name"], z["cent"]) for z in zeilen]
```

```python
import datetime

import pytest

import buchungen


@pytest.fixture
def verbindung(tmp_path):
    v = buchungen.verbinden(tmp_path / "test.db")
    buchungen.anlegen(v)
    yield v
    v.close()


def test_summen_je_kategorie(verbindung):
    essen = buchungen.kategorie(verbindung, "Essen")
    buchungen.buchen(verbindung, datetime.date(2026, 1, 2), essen, -1250)
    assert buchungen.summen(verbindung) == [("Essen", -1250)]
```

## Nicht so

- `f"... WHERE name = '{name}'"`: Ein Name mit `'` bricht die Abfrage, und eine Eingabe kann SQL einschleusen.
- `with sqlite3.connect(pfad) as v:` im Glauben, das schließe die Verbindung: Es committet nur.
- Schreiben ohne `with verbindung:`: Beim Schließen ist die Änderung weg.
- Eine Verbindung auf oberster Ebene: Sie öffnet sich bei jedem import.
- Eine Spalte über ihre Stelle lesen (`zeile[2]`): Eine neue verschiebt alles.
