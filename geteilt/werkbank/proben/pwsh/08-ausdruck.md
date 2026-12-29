# Einen Ausdruck lesen und auswerten
Ziel: src/ausdruck.ps1
Befehl: pwsh -NoProfile -File tests/ausdruck_test.ps1

## Auftrag

Lege `src/ausdruck.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/ausdruck.ps1` legt die Datei nur ihre Funktionen an und gibt nichts aus. Sie trägt die Funktion `Test-Ausdruck -Text <string> -Werte <hashtable>`; sie wertet einen Ausdruck der Schaltalgebra aus und liefert `[bool]`:

- Eine Variable ist ein einzelner großer Buchstabe von `A` bis `Z`; ihr Wert steht als `[bool]` in `Werte` (`@{ A = $true; B = $false }`). Die Wörter `UND`, `ODER` und `NICHT` sind groß geschrieben, dazu gibt es runde Klammern. Leerzeichen trennen und dürfen um Klammern fehlen: `NICHT(A ODER B)UND C`.
- `NICHT` bindet am stärksten, dann `UND`, dann `ODER`: `A ODER B UND NICHT C` heißt `A ODER (B UND (NICHT C))`.
- Ein Text, der kein Ausdruck ist, wirft eine `[System.FormatException]`: leer, `A UND`, `UND A`, `A B`, `(A ODER B`, `A)`, `A & B`, `a UND B`.
- Fehlt in `Werte` eine Variable des Ausdrucks, wirft sie eine `[System.ArgumentException]`, und die Meldung nennt den Buchstaben; auch dann, wenn das Ergebnis ohne sie schon feststeht.

Werte den Text nicht als PowerShell aus (kein `Invoke-Expression`, kein `[scriptblock]::Create`).

## Prüfung tests/ausdruck_test.ps1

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

. (Join-Path $PSScriptRoot '../src/ausdruck.ps1')

$w = @{ A = $true; B = $false; C = $false; D = $true }
$faelle = [ordered]@{
    'A' = $true; 'B' = $false; 'NICHT B' = $true; 'NICHT NICHT A' = $true; 'A UND B' = $false; 'A ODER B' = $true
    'A ODER B UND NICHT A' = $true; '(A ODER B) UND NICHT A' = $false; 'NICHT B UND C' = $false; 'NICHT (B UND C)' = $true
    'NICHT(B ODER C)UND D' = $true; '((A))' = $true; '  A   UND  D ' = $true; 'B UND C ODER A UND D' = $true
}
foreach ($text in $faelle.Keys) {
    $ist = Test-Ausdruck -Text $text -Werte $w
    Pruefe ($ist -is [bool] -and $ist -eq $faelle[$text]) "$text ergibt $ist, erwartet $($faelle[$text])"
}
foreach ($text in '', '   ', 'A UND', 'UND A', 'A B', '(A ODER B', 'A)', 'A & B', 'a UND B', 'NICHT', '()', 'A UND ODER B') {
    Wirft { Test-Ausdruck -Text $text -Werte $w } ([System.FormatException]) "kein Ausdruck: '$text'"
}
Wirft { Test-Ausdruck -Text 'A UND X' -Werte $w } ([System.ArgumentException]) 'X fehlt' 'X'
Wirft { Test-Ausdruck -Text 'A ODER X' -Werte $w } ([System.ArgumentException]) 'X fehlt, das Ergebnis steht schon fest' 'X'
$quelle = [System.IO.File]::ReadAllText((Join-Path $PSScriptRoot '../src/ausdruck.ps1'))
Pruefe ($quelle -notmatch 'Invoke-Expression|\biex\b|scriptblock\]::Create') 'der Text wird nicht als PowerShell ausgewertet'

exit ($script:Fehler -eq 0 ? 0 : 1)
```
