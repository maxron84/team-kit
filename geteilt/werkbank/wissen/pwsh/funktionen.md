# Funktionen und Parameter

## Regel

- Der Name ist Verb-Nomen wie bei PowerShell selbst: `Get-` holt oder rechnet, `New-` baut, `Add-` legt dazu,
  `Remove-` nimmt weg, `Test-` sagt wahr oder falsch, `ConvertTo-` wandelt um, `Format-` macht Text, `Read-` und
  `Save-` gehören zu Dateien, `Show-` zeigt, `Start-` läuft, bis der Mensch aufhört.
- `param(…)` steht als Erstes in der Funktion, je Zeile ein Parameter mit seinem Typ. Was sie braucht, trägt
  `[Parameter(Mandatory)]`; darf der Text leer sein, dazu `[AllowEmptyString()]`, darf die Liste leer sein,
  `[AllowEmptyCollection()]`. Sonst lehnt PowerShell `''` und `@()` ab, ehe die Funktion läuft.
- Erlaubte Werte nennt `[ValidateSet('Auto', 'Motorrad')]`, Grenzen `[ValidateRange(0, 100)]`. Ein Schalter ist
  `[switch]$Alle`, im Aufruf nur `-Alle`.
- Ein Typ wandelt Text still um: `[int]` macht aus `'2,5'` 25 und aus `''` 0. Was der Mensch tippt, nimmt eine
  Funktion als `[string]` und prüft es (Karte `eingaben`).
- Der Aufruf nennt die Parameter, mit Leerzeichen, ohne Klammern und Kommas:
  `Get-Erstattung -Meter 12500 -Fahrzeug 'Auto'`. Mitten in einem Ausdruck steht er in Klammern:
  `(Get-Erstattung -Meter 12500) / 100`, `if (Test-Tag -Text $text) { … }`.
- Zurück kommt alles, was eine Zeile liefert und niemand auffängt, nicht nur der Wert hinter `return`. Eine Methode,
  deren Wert du nicht brauchst, fängst du auf: `$null = $namen.Remove('Emil')`.
- Eine Liste mit einem Eintrag kommt beim Aufrufer als dieser Eintrag an, eine leere als nichts. Darum schreibt er
  `@(…)`: `$zeilen = @(Get-Abrechnung -Strecken $strecken)`.
- Eine Funktion sieht die Variablen dessen, der sie ruft, ändert sie aber nicht: Nach `$summe += 1` in ihr ist die
  Summe außen, wie sie war. Was sie braucht, kommt als Parameter; was sich ändert, liefert sie.
- `return` im Block von `ForEach-Object` beendet nur diesen einen Durchgang. Willst du heraus, nimm
  `foreach (… in …)`.

## Beispiel

`src/logik/erstattung.ps1`: Parameter mit Grenzen, ein Schalter, eine Liste als Ergebnis
```powershell
# Was es für gefahrene Strecken zurückgibt
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$CENT_JE_KM = @{ Auto = 30; Motorrad = 20 }

# Die Erstattung für eine Strecke in ganzen Cent; mit -HinUndZurueck für beide Wege.
function Get-Erstattung {
    param(
        [Parameter(Mandatory)][ValidateRange(0, 2000000)][int]$Meter,
        [ValidateSet('Auto', 'Motorrad')][string]$Fahrzeug = 'Auto',
        [switch]$HinUndZurueck
    )
    $strecke = $HinUndZurueck ? 2 * $Meter : $Meter
    return [int][Math]::Round($strecke * $CENT_JE_KM[$Fahrzeug] / 1000, [MidpointRounding]::AwayFromZero)
}

# Je Strecke ein Eintrag mit Metern und Cent, für Hin- und Rückweg.
function Get-Abrechnung {
    param([Parameter(Mandatory)][AllowEmptyCollection()][int[]]$Strecken)
    return @(foreach ($meter in $Strecken) {
            [pscustomobject]@{ Meter = $meter; Cent = Get-Erstattung -Meter $meter -HinUndZurueck }
        })
}
```

## Nicht so

- `Get-Erstattung(12500, 'Auto')`: So ruft man Methoden; bei einer Funktion wirft PowerShell.
- `if (Test-Tag $a -and Test-Tag $b)`: `-and` geht als Argument an `Test-Tag`; jeder Aufruf braucht eigene Klammern.
- `function Get-Summe($a, $b) { "Summe:"; $a + $b }`: Der Aufrufer bekommt den Text und die Zahl.
- `$global:fahrten` oder `$script:summe` als Weg zwischen zwei Funktionen: Parameter hinein, Rückgabe heraus.
