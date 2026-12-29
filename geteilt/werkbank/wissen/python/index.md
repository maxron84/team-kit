# Wissen Python

So programmiert dieses Projekt in Python. Je Karte eine Zeile: Thema, Stichworte, Datei. Nachschlagen heißt: erst
diese Tabelle, dann die eine Karte, die passt — `python3 team/werkbank/werkbank.py wissen python <thema>`, das Thema
als Name der Datei ohne `.md`. `plan` gibt dem Modell je Stufe bis zu drei Karten, deren Stichworte in der Stufe
und im Auftrag stehen, zuerst die mit Stichworten im Titel der Stufe; `neu:` trifft den Schnitt einer Stufe.
`WERKZEUG_` steht in den Karten für das Präfix der Umgebungsvariablen; `plan` und der Testschreiber setzen das des
Projekts ein, aus dem Namen seines Ordners.

| Thema | Stichworte | Datei |
|---|---|---|
| Gerüst eines Moduls | neu:, Modul, Einstieg, main, Docstring, import, Startblock, __main__ | `geruest.md` |
| Fehler und Ausnahmen | Fehler, Ausnahme, raise, except, Exit, stderr, Meldung, scheitert | `fehler.md` |
| Eingaben und Optionen | Befehl, Option, Angabe, Argument, argparse, Hilfe, --hilfe, Eingabe, unbekannt | `eingaben.md` |
| Dateien und Pfade | Datei, Pfad, Ordner, lesen, liest, schreiben, JSON, TOML, encoding, os-release | `dateien.md` |
| Programme und Umgebung | Programm, subprocess, Prozess, Umgebungsvariable, überschreibbar, apt, sudo, dpkg, PATH, Attrappe, Quelle, Kopieren | `umgebung.md` |
| Daten und Typen | Datensatz, dataclass, Liste, dict, Typ, Rückgabe, None, Enum, Betrag, Zahl | `daten.md` |
| Text und Ausgaben | Ausgabe, stdout, Zeile, Label, Text, Format, Anführungszeichen, Gedankenstrich | `ausgaben.md` |
| Tests mit pytest | pytest, Abnahmetest, monkeypatch, tmp_path, capsys, conftest, parametrize, Spur | `tests.md` |
| Datenbank mit sqlite3 | sqlite, sqlite3, Datenbank, SQL, Abfrage, Transaktion, Schema, SELECT, INSERT, Fremdschlüssel | `sqlite.md` |
| REST-Schnittstelle anbieten | REST-, API, HTTP, http.server, Endpunkt, Route, Webserver, Browser, Statuscode | `rest-server.md` |
| REST-Dienst abfragen | REST-, API, HTTP, urllib, Abruf, Webdienst, Timeout, API-Schlüssel | `rest-client.md` |
| Stil | Stil, Docstring, Kommentar, lesbar, Konvention, snake_case | `stil.md` |
| Fallen | Vorgabewert, lambda, Schleife, Iterator, Generator, Kopie, float, Rundung, Geld, encoding, Datum, Frist, TT.MM.JJJJ | `fallen.md` |
