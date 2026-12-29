# Rechnen mit einer Liste
Ziel: src/rechnen.ps1
Befehl: pwsh -NoProfile -File tests/rechnen_test.ps1

## Auftrag

Lege `src/rechnen.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/rechnen.ps1` legt die Datei nur ihre Funktionen an und gibt nichts aus. Sie trägt zwei Funktionen:

- `Get-Mittelwert -Zahlen <object[]>` liefert den Mittelwert der Einträge als `[double]`.
- `Get-Spanne -Zahlen <object[]>` liefert ein `[pscustomobject]` mit `Min` (der kleinste Wert) und `Max` (der größte), jeden Wert in seiner Art: Ein `[int]` bleibt `[int]`, ein `[double]` bleibt `[double]`.

Jeder Eintrag ist `[int]` oder `[double]`. Eine leere Liste oder ein anderer Eintrag (auch ein Text wie `'3'`, `$true` oder `$null`) wirft in beiden Funktionen eine `[System.ArgumentException]`.

## Prüfung tests/rechnen_test.ps1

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

. (Join-Path $PSScriptRoot '../src/rechnen.ps1')

Pruefe ((Get-Mittelwert -Zahlen @(1, 2, 3)) -eq 2.0) 'Get-Mittelwert von 1, 2, 3 ist 2'
Pruefe ((Get-Mittelwert -Zahlen @(1, 2, 3)) -is [double]) 'Get-Mittelwert liefert [double]'
Pruefe ((Get-Mittelwert -Zahlen @(1.5, 2.5)) -eq 2.0) 'Get-Mittelwert von 1.5, 2.5 ist 2'
Pruefe ((Get-Mittelwert -Zahlen @(7)) -eq 7.0) 'Get-Mittelwert von 7 ist 7'
$s = Get-Spanne -Zahlen @(3, 1, 2)
Pruefe ($s.Min -eq 1 -and $s.Max -eq 3) 'Get-Spanne von 3, 1, 2'
$s = Get-Spanne -Zahlen @(2.5, -1)
Pruefe ($s.Min -is [int] -and $s.Min -eq -1 -and $s.Max -is [double] -and $s.Max -eq 2.5) 'Get-Spanne behält die Art'
$faelle = [ordered]@{ 'leere Liste' = @(); 'Text' = @(1, '3'); 'Wahrheitswert' = @($true); 'null' = @(1, $null)
    'Liste in der Liste' = @(1, @(2, 3)) }
foreach ($fall in $faelle.Keys) {
    $falsch = $faelle[$fall]
    Wirft { Get-Mittelwert -Zahlen $falsch } ([System.ArgumentException]) "Get-Mittelwert, $fall"
    Wirft { Get-Spanne -Zahlen $falsch } ([System.ArgumentException]) "Get-Spanne, $fall"
}

exit ($script:Fehler -eq 0 ? 0 : 1)
```
