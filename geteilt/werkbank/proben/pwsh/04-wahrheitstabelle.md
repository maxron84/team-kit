# Eine Wahrheitstabelle
Ziel: src/tabelle.ps1
Befehl: pwsh -NoProfile -File tests/tabelle_test.ps1

## Auftrag

Lege `src/tabelle.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/tabelle.ps1` legt die Datei nur ihre Funktion an und gibt nichts aus. Sie trägt die Funktion `Get-Wahrheitstabelle -Variablen <string[]> -Ausdruck <scriptblock>`:

- Sie gibt je Belegung der Variablen eine Zeile aus, ein `[pscustomobject]` mit einer Eigenschaft je Variable (in der Folge von `Variablen`) und danach `Ergebnis`, alle Werte `[bool]`.
- Die Zeilen zählen wie eine Binärzahl hoch: In der ersten sind alle Variablen `$false`, die letzte Variable wechselt am schnellsten, in der letzten sind alle `$true`. Zwei Variablen ergeben vier Zeilen.
- `Ergebnis` ist, was `Ausdruck` für die Belegung liefert. Er bekommt sie als einziges Argument, ein Hashtable `Name → [bool]`: `{ param($w) $w.A -and -not $w.B }`.
- Keine Variable, ein leerer Name oder zwei gleiche Namen (Groß und klein zählen als gleich) werfen eine `[System.ArgumentException]`.

## Prüfung tests/tabelle_test.ps1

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

. (Join-Path $PSScriptRoot '../src/tabelle.ps1')

function Zeile($z) { (@($z.PSObject.Properties | ForEach-Object { '{0}={1}' -f $_.Name, [int]$_.Value }) -join ' ') }

$t = @(Get-Wahrheitstabelle -Variablen A, B -Ausdruck { param($w) $w.A -and -not $w.B })
$ist = @($t | ForEach-Object { Zeile $_ }) -join '; '
$soll = 'A=0 B=0 Ergebnis=0; A=0 B=1 Ergebnis=0; A=1 B=0 Ergebnis=1; A=1 B=1 Ergebnis=0'
Pruefe ($ist -ceq $soll) "A und nicht B: $ist, erwartet $soll"
foreach ($zeile in $t) {
    foreach ($wert in $zeile.PSObject.Properties) { Pruefe ($wert.Value -is [bool]) "$($wert.Name) ist [bool]" }
}
$t = @(Get-Wahrheitstabelle -Variablen X -Ausdruck { param($w) -not $w.X })
Pruefe ((@($t | ForEach-Object { Zeile $_ }) -join '; ') -ceq 'X=0 Ergebnis=1; X=1 Ergebnis=0') 'eine Variable'
$t = @(Get-Wahrheitstabelle -Variablen C, B, A -Ausdruck { param($w) $w.A -or $w.C })
Pruefe ($t.Count -eq 8 -and (Zeile $t[1]) -ceq 'C=0 B=0 A=1 Ergebnis=1' -and (Zeile $t[4]) -ceq 'C=1 B=0 A=0 Ergebnis=1') 'drei Variablen in ihrer Folge'
Wirft { Get-Wahrheitstabelle -Variablen @() -Ausdruck { $true } } ([System.ArgumentException]) 'keine Variable'
Wirft { Get-Wahrheitstabelle -Variablen A, '' -Ausdruck { $true } } ([System.ArgumentException]) 'ein leerer Name'
Wirft { Get-Wahrheitstabelle -Variablen A, B, a -Ausdruck { $true } } ([System.ArgumentException]) 'zwei gleiche Namen'

exit ($script:Fehler -eq 0 ? 0 : 1)
```
