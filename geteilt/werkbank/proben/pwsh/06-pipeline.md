# Eine Funktion für die Pipeline
Ziel: src/woerter.ps1
Befehl: pwsh -NoProfile -File tests/woerter_test.ps1

## Auftrag

Lege `src/woerter.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/woerter.ps1` legt die Datei nur ihre Funktion an und gibt nichts aus. Sie trägt die Funktion `Measure-Wort`:

- Sie nimmt Zeilen aus der Pipeline (`Get-Content text.txt | Measure-Wort`) oder als `-Zeile <string[]>`; eine Zeile darf leer sein.
- Ein Wort ist eine Folge von Buchstaben, auch Umlaute und `ß`; alles andere trennt. Groß und klein zählen als dasselbe Wort.
- Nach der letzten Zeile gibt sie je Wort ein `[pscustomobject]` aus, mit `Wort` (klein geschrieben) und `Anzahl` (`[int]`): die häufigsten zuerst, bei gleicher Anzahl nach dem Alphabet.
- `-Hoechstens <int>` begrenzt auf die ersten so vielen; ohne die Angabe kommen alle.
- Ohne ein einziges Wort gibt sie nichts aus.

## Prüfung tests/woerter_test.ps1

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

. (Join-Path $PSScriptRoot '../src/woerter.ps1')

function Kurz($liste) { (@($liste | ForEach-Object { "$($_.Wort)=$($_.Anzahl)" }) -join ' ') }

$zeilen = 'Der Hund und der Ball.', '', 'DER Ball, 3 Bälle: größer!'
$ist = Kurz ($zeilen | Measure-Wort)
$soll = 'der=3 ball=2 bälle=1 größer=1 hund=1 und=1'
Pruefe ($ist -ceq $soll) "aus der Pipeline: $ist, erwartet $soll"
$ist = Kurz (Measure-Wort -Zeile $zeilen)
Pruefe ($ist -ceq $soll) "mit -Zeile: $ist"
$ist = Kurz ($zeilen | Measure-Wort -Hoechstens 2)
Pruefe ($ist -ceq 'der=3 ball=2') "mit -Hoechstens 2: $ist"
$eins = @('ein Wort, ein Wort' | Measure-Wort)
Pruefe ($eins.Count -eq 2 -and $eins[0].Anzahl -is [int]) 'Anzahl ist [int]'
Pruefe (@('', '1, 2, 3!' | Measure-Wort).Count -eq 0) 'ohne ein Wort kommt nichts'

exit ($script:Fehler -eq 0 ? 0 : 1)
```
