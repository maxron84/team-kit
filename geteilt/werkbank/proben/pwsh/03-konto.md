# Eine Klasse mit Zustand
Ziel: src/Konto.ps1
Befehl: pwsh -NoProfile -File tests/konto_test.ps1

## Auftrag

Lege `src/Konto.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/Konto.ps1` legt die Datei nur ihre Klasse an und gibt nichts aus. Sie trägt die Klasse `Konto`; Beträge sind Cent als `[int]`:

- `[Konto]::new([string] $inhaber)` beginnt mit dem Stand 0, `[Konto]::new([string] $inhaber, [int] $stand)` mit `$stand`. Ein Inhaber, der leer ist oder nur Leerzeichen trägt, oder ein negativer Stand wirft eine `[System.ArgumentException]`.
- Die Eigenschaften `Inhaber` und `Stand` liefern Inhaber und Stand.
- `Einzahlen([int] $cent)` erhöht den Stand; `$cent` kleiner oder gleich 0 wirft eine `[System.ArgumentException]`.
- `Abheben([int] $cent)` senkt den Stand; `$cent` kleiner oder gleich 0 wirft eine `[System.ArgumentException]`. Ist `$cent` größer als der Stand, wirft sie eine `[System.InvalidOperationException]` mit der Meldung `Nicht genug Guthaben: {stand} Cent, verlangt {cent} Cent`, und der Stand bleibt.
- `Verlauf()` liefert je gelungener Buchung einen Text in ihrer Folge: `+500` für eine Einzahlung von 500, `-200` für eine Abhebung von 200. Eine Buchung, die wirft, steht nicht darin. Es ist immer eine Liste (`[string[]]`), auch mit einem Eintrag oder ohne.

## Prüfung tests/konto_test.ps1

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

. (Join-Path $PSScriptRoot '../src/Konto.ps1')

$k = [Konto]::new('Ada')
Pruefe ($k.Inhaber -ceq 'Ada' -and $k.Stand -eq 0) 'ein neues Konto'
$verlauf = $k.Verlauf()
Pruefe ($verlauf -is [array] -and $verlauf.Count -eq 0) 'Verlauf() ohne Buchung ist eine leere Liste'
$k.Einzahlen(500)
$verlauf = $k.Verlauf()
Pruefe ($verlauf -is [array] -and $verlauf.Count -eq 1) 'Verlauf() mit einer Buchung ist eine Liste'
$k.Abheben(200)
Pruefe ($k.Stand -eq 300) 'Stand nach +500 und -200'
Wirft { $k.Abheben(301) } ([System.InvalidOperationException]) 'zu viel' 'Nicht genug Guthaben: 300 Cent, verlangt 301 Cent'
Pruefe ($k.Stand -eq 300) 'der Stand bleibt nach einer abgelehnten Abhebung'
Wirft { $k.Einzahlen(0) } ([System.ArgumentException]) 'Einzahlen 0'
Wirft { $k.Abheben(-5) } ([System.ArgumentException]) 'Abheben -5'
Pruefe (($k.Verlauf() -join ' ') -ceq '+500 -200') "Verlauf(): $($k.Verlauf() -join ' ')"
Pruefe ([Konto]::new('Bo', 50).Stand -eq 50) 'der Stand am Anfang'
Wirft { [Konto]::new('   ') } ([System.ArgumentException]) 'ein leerer Inhaber'
Wirft { [Konto]::new('Cy', -1) } ([System.ArgumentException]) 'ein negativer Stand'

exit ($script:Fehler -eq 0 ? 0 : 1)
```
