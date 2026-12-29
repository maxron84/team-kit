# Wissen PowerShell

So programmiert dieses Projekt in PowerShell 7: ein Programm im Terminal, ohne Module aus dem Netz. Der Code liegt in
`src/` in Ordnern nach Aufgabe (`logik/` ohne Bildschirm und ohne Dateien, `daten/` mit den Dateien, `oberflaeche/`
mit Menü und Fragen), das Programm direkt darin; die Tests bleiben pytest und rufen den Code über die Brücke zu
PowerShell (`tests/pwshbruecke.py`). Je Karte eine Zeile: Thema, Stichworte, Datei. Nachschlagen heißt: erst diese
Tabelle, dann die eine Karte, die passt — `python3 team/werkbank/werkbank.py wissen pwsh <thema>`, das Thema als Name
der Datei ohne `.md`. `plan` gibt dem Modell je Stufe bis zu drei Karten: Der Ordner der Datei sagt, welche in Frage
kommen, die Stichworte in Stufe und Auftrag, welche davon. Die Beispiele der Karten gehören zusammen zu einem
Fahrtenbuch: das Programm `fahrtenbuch.ps1`, `logik/fahrten.ps1`, `logik/eingabe.ps1`, `logik/anzeige.ps1`,
`logik/erstattung.ps1`, `logik/auswahl.ps1`, `logik/tage.ps1`, `daten/fahrten.ps1`, `daten/ausfuhr.ps1`,
`daten/sicherung.ps1`, `oberflaeche/menue.ps1` und die Tests.

Für die Schnittstelle eines Auftrags: Funktionen heißen `Verb-Nomen` mit einem englischen Verb von PowerShell, ihre
Parameter beginnen groß: `Get-Alter(Geboren: [datetime], Heute: [datetime]): [int]`, `Read-Fahrten(Pfad: [string])`,
`Save-Fahrten(Pfad: [string], Fahrten: [object[]])`, nicht `alterBerechnen` oder `laden`. Eine Frage steht mit ihrem
Doppelpunkt da, „Name:“; im Fenster setzt ihn PowerShell. Die Daten liegen unter `$HOME`, nie unter `src/`.

| Thema | Stichworte | Datei |
|---|---|---|
| Gerüst: Ordner, Dateien und Start | Gerüst, Ordner, Programm, Start, startet, Wächter, param, Argument, Angabe, Exit-Code, laden, PSScriptRoot | `geruest.md` |
| Funktionen und Parameter | Funktion, Parameter, Mandatory, ValidateSet, Schalter, Rückgabe, liefert, Aufruf, berechnet, rechnet, erlaubte | `funktionen.md` |
| Listen, Objekte und die Pipeline | Liste, Eintrag, Einträge, Objekt, pscustomobject, Hashtable, sortiert, geordnet, filtert, gruppiert, Summe, zählt, Anzahl, Übersicht, dazu, entfernt, löscht | `listen.md` |
| Text, Zahlen und Tabellen | Text, Tabelle, Spalte, Zeile, formatiert, Ausgabe, Format, ausgerichtet, Breite, Anführungszeichen, Satz | `text.md` |
| Eingaben prüfen: Zahlen, Beträge, Tage | Eingabe, prüft, Prüfung, ungültig, Zahl, Betrag, Datum, Tag, Komma, TryParse, umwandeln, wandelt, liest aus Text | `eingaben.md` |
| Menü, Fragen und Ausgabe | src/oberflaeche, Oberfläche, Menü, fragt, Frage, Read-Host, Write-Host, Auswahl, Antwort, zeigt, Farbe, Mensch, beenden | `menue.md` |
| Dateien: JSON, Text und CSV | src/daten, Datei, JSON, speichert, gespeichert, Speicher, laden, lesen, schreiben, CSV, Excel, Pfad, UTF-8 | `dateien.md` |
| Fehler melden und fangen | Fehler, wirft, throw, catch, Ausnahme, Meldung, ArgumentException, InvalidOperationException, scheitert, Regel, verboten | `fehler.md` |
| Andere Programme und Umgebung | git, robocopy, winget, Prozess, Umgebungsvariable, Administrator, Rechte, LASTEXITCODE, Attrappe, Windows, Dienst | `programme.md` |
| Tests mit pytest | pytest, Abnahmetest, rufe, bediene, starte, pwshbruecke, PwshFehler, Brücke | `tests.md` |
| Code-Stil | Code-Stil, Kommentar, Bezeichner, Umlaut, Konvention, lesbar, Verb-Nomen | `stil.md` |
| Fallen | Falle, Vergleich, vergleicht, Rundung, gerundet, Zufall, zufällig, Reihenfolge, Kombination, rekursiv, wahr, falsch, Tage, Frist | `fallen.md` |
