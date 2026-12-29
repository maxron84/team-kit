# Einen Fehler beheben
Ziel: src/rangliste.ps1
Befehl: pwsh -NoProfile -File tests/rangliste_test.ps1

## Auftrag

In `src/rangliste.ps1` (unten) steckt ein Fehler, den `tests/rangliste_test.ps1` (unten) zeigt: Nach einem Gleichstand bekommt der nächste Name den falschen Platz. Behebe den Fehler in `src/rangliste.ps1`. Die Schnittstelle bleibt: `Get-Rangliste -Punkte <hashtable>` nimmt `Name → Punkte` und gibt je Name ein `[pscustomobject]` mit `Platz`, `Name` und `Punkte` aus, nach Punkten absteigend, bei gleichen Punkten nach Name aufsteigend. Gleiche Punkte teilen sich den Platz, und der nächste Platz zählt die Namen davor mit: 1, 1, 3, nicht 1, 1, 2.

## Datei src/rangliste.ps1

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Die Rangliste: nach Punkten absteigend, bei Gleichstand nach Name; Gleichstand teilt den Platz.
function Get-Rangliste {
    param([hashtable]$Punkte)
    $eintraege = $Punkte.GetEnumerator() |
        Sort-Object -Property @{ Expression = 'Value'; Descending = $true }, @{ Expression = 'Name' }
    $platz = 0
    $vorher = $null
    foreach ($eintrag in $eintraege) {
        if ($eintrag.Value -ne $vorher) {
            $platz++
            $vorher = $eintrag.Value
        }
        [pscustomobject]@{ Platz = $platz; Name = $eintrag.Name; Punkte = $eintrag.Value }
    }
}
```

## Datei tests/rangliste_test.ps1

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$script:Fehler = 0

function Pruefe([bool]$Ok, [string]$Was) {
    if (-not $Ok) {
        [Console]::Error.WriteLine("FEHLER: $Was")
        $script:Fehler++
    }
}

function Wirft([scriptblock]$Block, [type]$Klasse, [string]$Was, [string]$Meldung = '') {
    try {
        $null = & $Block
    } catch {
        $e = $_.Exception
        while ($e -is [System.Management.Automation.MethodInvocationException] -and $e.InnerException) {
            $e = $e.InnerException
        }
        Pruefe ($e -is $Klasse) "${Was}: $($e.GetType().FullName) statt $($Klasse.FullName) ($($e.Message))"
        Pruefe ($e.Message.Contains($Meldung)) "${Was}: die Meldung ist '$($e.Message)', erwartet '$Meldung'"
        return
    }
    Pruefe $false "${Was}: keine Ausnahme, erwartet $($Klasse.FullName)"
}

. (Join-Path $PSScriptRoot '../src/rangliste.ps1')

function Kurz($liste) { (@($liste | ForEach-Object { "$($_.Platz) $($_.Name) $($_.Punkte)" }) -join '; ') }

$ist = Kurz (Get-Rangliste -Punkte @{ Cy = 7; Ada = 9; Bo = 9; Di = 3 })
Pruefe ($ist -ceq '1 Ada 9; 1 Bo 9; 3 Cy 7; 4 Di 3') "vier Namen: $ist"
$ist = Kurz (Get-Rangliste -Punkte @{ A = 5; B = 5; C = 5 })
Pruefe ($ist -ceq '1 A 5; 1 B 5; 1 C 5') "alle gleich: $ist"
$ist = Kurz (Get-Rangliste -Punkte @{ A = 0; B = -1; C = 0 })
Pruefe ($ist -ceq '1 A 0; 1 C 0; 3 B -1') "null und weniger Punkte: $ist"
Pruefe (@(Get-Rangliste -Punkte @{}).Count -eq 0) 'ohne Namen kommt nichts'

exit ($script:Fehler -eq 0 ? 0 : 1)
```
