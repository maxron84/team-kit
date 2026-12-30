# Menü, Fragen und Ausgabe

## Regel

- Mit dem Menschen redet nur `src/oberflaeche/`: `Read-Host 'Kilometer'` fragt und liefert Text (den Doppelpunkt setzt
  PowerShell selbst), `Write-Host 'Gespeichert.'` zeigt. Gerechnet und geprüft wird in der Logik.
- Ein Menü ist eine Schleife `while ($true)`; heraus führt `return`. Je Punkt ein eigener Aufruf, das `switch`
  verteilt nur. Darin verlassen `break` und `continue` nur das `switch`, nicht die Schleife. Trifft kein Fall, sagt
  `default`, was es gibt.
- Passt eine Antwort nicht, zeigst du den Satz der Logik und fragst noch einmal: `catch [System.ArgumentException]` um
  genau diese eine Frage (`Read-Angabe` im Beispiel). Ein Tippfehler kostet nie die Angaben davor.
- Um das ganze `switch` steht noch ein `try`: Was die Logik erst danach ablehnt (zu viele Einträge, geht jetzt nicht),
  erscheint in Rot, und das Menü kommt wieder. Keine Eingabe beendet das Programm, nur der Punkt dafür.
- Gespeichert wird nach jeder Änderung: Das Fenster schließt jemand mit dem Kreuz.
- Vor dem Löschen kommt eine Frage mit Ja und Nein, die nennt, was weg ist. Alles außer Ja löscht nicht.
- Eine leere Liste zeigt einen Satz, keine leere Tabelle.
- Farbe hilft (`-ForegroundColor Green`, `Red`, `Yellow`), sagt aber nie allein, ob etwas richtig war.
- Heute und Zufall kommen als Parameter herein.
- Ein Wert, den eine Funktion der Oberfläche liefert, steht hinter `return`; was sie zeigt, geht über `Write-Host`.
  Ein Text allein auf einer Zeile landet in der Rückgabe, nicht auf dem Bildschirm.

## Beispiel

`src/oberflaeche/menue.ps1`: das Menü
```powershell
# Das Menü des Fahrtenbuchs
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

. "$PSScriptRoot/../logik/fahrten.ps1"
. "$PSScriptRoot/../logik/eingabe.ps1"
. "$PSScriptRoot/../logik/anzeige.ps1"
. "$PSScriptRoot/../daten/fahrten.ps1"

# Fragt, bis die Antwort gilt, und liefert, was der Block Wandeln aus ihr macht.
function Read-Angabe {
    param([Parameter(Mandatory)][string]$Frage, [Parameter(Mandatory)][scriptblock]$Wandeln)
    while ($true) {
        $text = Read-Host $Frage
        try { return & $Wandeln $text }
        catch [System.ArgumentException] { Write-Host $_.Exception.Message -ForegroundColor Red }
    }
}

# Fragt nach einer Fahrt und liefert die neue Liste.
function Read-NeueFahrt {
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten, [Parameter(Mandatory)][datetime]$Heute)
    $tag = Read-Angabe -Frage 'Tag, leer ist heute' -Wandeln { param($t) ConvertTo-Tag -Text $t -Heute $Heute }
    $meter = Read-Angabe -Frage 'Kilometer' -Wandeln { param($t) ConvertTo-Meter -Text $t }
    $zweck = (Read-Host 'Zweck, leer ist Privat').Trim()
    if ($zweck -eq '') { $zweck = 'Privat' }
    return Add-Fahrt -Fahrten $Fahrten -Tag $tag -Meter $meter -Zweck $zweck
}

# Zeigt je Zweck Fahrten und Strecke.
function Show-Uebersicht {
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten)
    if ($Fahrten.Count -eq 0) { Write-Host 'Noch keine Fahrten.' }
    $zeilen = @(foreach ($e in @(Get-Uebersicht -Fahrten $Fahrten)) {
            [pscustomobject]@{ Zweck = $e.Zweck; Fahrten = $e.Fahrten; Strecke = Format-Kilometer -Meter $e.Meter }
        })
    foreach ($zeile in Format-Tabelle -Eintraege $zeilen) { Write-Host $zeile }
}

# Das Menü, bis der Mensch es beendet.
function Start-Menue {
    param([Parameter(Mandatory)][string]$Pfad, [datetime]$Heute = (Get-Date).Date)
    $fahrten = @(Read-Fahrten -Pfad $Pfad)
    while ($true) {
        Write-Host "`n1  Neue Fahrt`n2  Übersicht`n0  Ende"
        try {
            switch ((Read-Host 'Deine Wahl').Trim()) {
                '1' {
                    $fahrten = @(Read-NeueFahrt -Fahrten $fahrten -Heute $Heute)
                    Save-Fahrten -Pfad $Pfad -Fahrten $fahrten
                    Write-Host 'Gespeichert.' -ForegroundColor Green
                }
                '2' { Show-Uebersicht -Fahrten $fahrten }
                '0' { return }
                default { Write-Host "Das steht nicht zur Wahl: $_" }
            }
        }
        catch [System.ArgumentException], [System.InvalidOperationException] {
            Write-Host $_.Exception.Message -ForegroundColor Red
        }
    }
}
```

## Nicht so

- `Read-Host 'Name:'`: Es erscheint `Name::`.
- `Clear-Host` nach jeder Ausgabe: Der Mensch sieht nicht, was geschah.
- `Out-GridView` oder `System.Windows.Forms`: Die Tests sehen es nicht.
