# Wissen PHP

So programmiert dieses Projekt in PHP: Seiten in PHP 8.4 auf dem Server, ohne Composer und ohne Framework, die
Datenbank MariaDB über PDO. Die Seiten liegen direkt in `src/` (der Server: `php -S localhost:8000 -t src`), die
Funktionen in Ordnern nach Aufgabe (`logik/` ohne Ausgabe und ohne Datenbank, `daten/` mit der Datenbank), der Stil
in `stil/`; die Tests bleiben pytest und rufen den Code über die Brücke zu PHP (`tests/phpbruecke.py`). Je Karte eine
Zeile: Thema, Stichworte, Datei. Nachschlagen heißt: erst diese Tabelle, dann die eine Karte, die passt —
`python3 team/werkbank/werkbank.py wissen php <thema>`, das Thema als Name der Datei ohne `.md`. `plan` gibt dem
Modell je Stufe bis zu drei Karten, deren Stichworte in der Stufe und im Auftrag stehen, zuerst die mit Stichworten
im Titel der Stufe; `neu:` trifft den Schnitt einer Stufe. Die Beispiele der Karten gehören zusammen zu einem
Haushaltsbuch: `logik/geld.php`, `logik/datum.php`, `logik/eingabe.php`, `daten/verbindung.php`, `daten/schema.php`,
`daten/buchungen.php`, die Seiten `index.php` und `neu.php`, ihr Stil `stil/style.css` und die Tests. Was der Browser
schon mitbringt, etwa aufklappen, prüfen, Hell und Dunkel, steht in den Karten unter `wissen web`.

| Thema | Stichworte | Datei |
|---|---|---|
| Gerüst: Ordner, Dateien und Start | neu:, Gerüst, Ordner, logik, src/daten, require_once, strict_types, declare, Einstieg, Start, Server, php -S, Verbindung, einstellungen.ini | `geruest.md` |
| Eine Seite | Seite, HTML, index.php, Liste, Anzeige, foreach, htmlspecialchars, Überschrift, Link, Browser, Stil, style.css, CSS | `seite.md` |
| Formular und POST | Formular, POST, Eingabe, Feld, Knopf, absenden, Weiterleitung, Location, 303, 422, neu.php | `formular.md` |
| Datenbank mit PDO und MariaDB | Datenbank, MariaDB, MySQL, PDO, SQL, Tabelle, Spalte, ALTER, Schema, Verbindung, Speicher, löschen, Summe, Transaktion, SELECT, INSERT, UPDATE, DELETE, LIKE | `datenbank.md` |
| Fehler und Ausnahmen | Fehler, Ausnahme, throw, catch, InvalidArgumentException, DomainException, ungültig, Meldung, prüft, prüfen, Prüfung, erreichbar, 503, Absturz | `fehler.md` |
| Tests mit pytest | pytest, Abnahmetest, rufe, phpbruecke, PhpFehler, Brücke, datenbank, abfrage | `tests.md` |
| Code-Stil | Code-Stil, Kommentar, Name, snake_case, Typ, Rückgabe, lesbar, Konvention, PSR-12 | `stil.md` |
| Fallen | Falle, Vergleich, ===, isset, array_key_exists, intdiv, float, Rundung, Geld, Cent, Betrag, Beträge, Datum, Zeitzone, Umlaut, mb_strlen, header | `fallen.md` |
