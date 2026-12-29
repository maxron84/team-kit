# Gerüst: Ordner, Dateien und Start

## Regel

- PowerShell 7 ohne Module aus dem Netz: Was pwsh mitbringt, reicht.
- Die Ordner: `src/logik/` rechnet, prüft und formatiert, ohne Bildschirm und ohne Dateien; `src/daten/` liest und
  speichert; `src/oberflaeche/` redet mit dem Menschen (Menü, Fragen, Tabellen). Direkt in `src/` liegt nur das
  Programm, das er startet. Die Tests liegen unter `tests/`.
- Jede Datei beginnt mit einem Kommentar, was sie ist, dann `Set-StrictMode -Version Latest` und
  `$ErrorActionPreference = 'Stop'`. Ohne die zwei Zeilen ist eine verschriebene Variable still leer, und nach einem
  Fehler läuft der Code weiter.
- Eine Datei in einem Ordner trägt danach nur Zeilen, die laden, Konstanten (`$HOECHSTENS_KM = 2000`) und `function`.
  Beim Laden tut sie nichts.
- Geladen wird mit Punkt, Leerzeichen und dem Pfad ab der Datei selbst, `$PSScriptRoot`: aus `oberflaeche/` in die
  Logik `. "$PSScriptRoot/../logik/fahrten.ps1"`, im selben Ordner `. "$PSScriptRoot/anzeige.ps1"`, aus dem Programm
  `. "$PSScriptRoot/oberflaeche/menue.ps1"`. Jede Datei lädt selbst, was sie braucht; doppelt laden schadet nicht.
- Das Programm hat `param(…)` ganz oben, gleich unter dem Kommentar. Jeder Parameter trägt eine Vorgabe, auch der Ort
  der Daten: So übt kein Test an den Daten des Menschen. Ein Ja oder Nein ist `[switch]$Kurz`, im Aufruf `-Kurz`.
- Nach den zwei Zeilen und dem Laden kommt der Wächter `if ($MyInvocation.InvocationName -ne '.') { … }` mit dem, was
  das Programm tut: Er läuft, wenn der Mensch es startet, und nicht, wenn ein Test es lädt. Darin steht der Aufruf
  einer Funktion aus `oberflaeche/`; gerechnet und gefragt wird dort.
- `exit 1` steht nur im Wächter, nach der Meldung: Der Mensch sieht einen Satz statt einer roten Fehlerliste, und ein
  anderes Programm merkt am Exit-Code, dass es schiefging.
- Start im Ordner des Projekts: `pwsh src/fahrtenbuch.ps1`, mit einer Angabe
  `pwsh src/fahrtenbuch.ps1 -Pfad fahrten.json`.

## Beispiel

`src/fahrtenbuch.ps1`: das Programm
```powershell
# Das Fahrtenbuch im Terminal
param(
    [string]$Pfad = (Join-Path $HOME 'fahrtenbuch.json')
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. "$PSScriptRoot/oberflaeche/menue.ps1"

if ($MyInvocation.InvocationName -ne '.') {
    try {
        Start-Menue -Pfad $Pfad
    }
    catch {
        Write-Host "Das Fahrtenbuch hört auf: $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
}
```

## Nicht so

- `. ./logik/fahrten.ps1` ohne `$PSScriptRoot`: Der Pfad gilt ab dem Ordner, in dem der Mensch gerade steht.
- `if ($MyInvocation.CommandName)` oder `if ($MyInvocation.Line -notmatch …)` als Wächter: nur die Zeile oben, genau
  so.
- `param(…)` unter `Set-StrictMode`: In einem Skript steht es als Erstes, sonst ist es ein Fehler.
- `Start-Menue` ohne Wächter am Ende der Datei: Ein Test, der sie lädt, hängt an der ersten Frage.
- `Import-Module`, `Install-Module`, `using module`, eine `.psm1`: Das Projekt lädt Dateien `.ps1` mit dem Punkt.
