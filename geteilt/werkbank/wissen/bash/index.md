# Wissen Bash

So programmiert dieses Projekt in Bash. Je Karte eine Zeile: Thema, Stichworte, Datei. Nachschlagen heißt: erst
diese Tabelle, dann die eine Karte, die passt — `python3 team/werkbank/werkbank.py wissen bash <thema>`, das Thema
als Name der Datei ohne `.md`. `plan` gibt dem Modell je Stufe bis zu drei Karten, deren Stichworte in der Stufe und
im Auftrag stehen; `neu:` und `start` treffen den Schnitt einer Stufe.

| Thema | Stichworte | Datei |
|---|---|---|
| Gerüst eines Skripts | neu:, start, Startblock, Gerüst, Einstieg, Skript, Shebang, set -euo pipefail | `geruest.md` |
| Quoting | Quoting, Anführungszeichen, Leerzeichen, Pfad, Liste, Array, Argument, Variable | `quoting.md` |
| Fehler und Exit-Codes | Fehler, Exit, stderr, Meldung, scheitert, Abbruch, trap, Rückgabe | `fehler.md` |
| Eingaben und Optionen | Befehl, Option, Angabe, Argument, Hilfe, --hilfe, case, Eingabe, Parameter, unbekannt | `eingaben.md` |
| Umgebung und Attrappen | Umgebungsvariable, überschreibbar, Attrappe, apt, sudo, dpkg, PATH, Programm, Quelle, command -v, LC_ALL | `umgebung.md` |
| Dateien und Text | Datei, lesen, liest, schreiben, Zeile, Label, Ausgabe, stdout, os-release, Version, mktemp, grep, awk, sed | `dateien.md` |
| Befehle zum Kopieren | Kopieren, kopierfertig, sudo, root, printf %q, nicht ausführen | `kopieren.md` |
| Tests mit pytest | pytest, Abnahmetest, subprocess, tmp_path, Attrappe, conftest, monkeypatch, Spur | `tests.md` |
| Stil | Stil, Kommentar, local, Einrückung, printf, echo, lesbar, Konvention | `stil.md` |
| Fallen | set -e, pipefail, Pipe, Zähler, zählt, Schleife, read, Subshell, Unterprozess, cd, grep -q, head, Rechnen | `fallen.md` |
