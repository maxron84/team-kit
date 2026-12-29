# Ein kleiner Rechner für die Kommandozeile: rechner.ps1 addiere|teile <a> <b>
param([Parameter(ValueFromRemainingArguments)][string[]]$Werte = @())

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function ConvertTo-Zahl {
    param([string]$Text)
    $zahl = 0.0
    $art = [System.Globalization.NumberStyles]'AllowLeadingSign, AllowDecimalPoint'
    if (-not [double]::TryParse($Text, $art, [cultureinfo]::InvariantCulture, [ref]$zahl)) {
        throw [System.FormatException]::new("keine Zahl: $Text")
    }
    return $zahl
}

function Get-Ergebnis {
    param([string]$Verb, [double]$A, [double]$B)
    if ($Verb -ceq 'addiere') { return $A + $B }
    if ($B -eq 0) { throw [System.DivideByZeroException]::new('Teilen durch 0 geht nicht') }
    return $A / $B
}

if ($MyInvocation.InvocationName -ne '.') {
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    if ($Werte.Count -ne 3 -or $Werte[0] -cnotin 'addiere', 'teile') {
        [Console]::Error.WriteLine('Aufruf: rechner.ps1 addiere|teile <a> <b>')
        exit 2
    }
    try {
        $ergebnis = Get-Ergebnis -Verb $Werte[0] -A (ConvertTo-Zahl $Werte[1]) -B (ConvertTo-Zahl $Werte[2])
    } catch [System.FormatException] {
        [Console]::Error.WriteLine("Fehler: $($_.Exception.Message)")
        exit 2
    } catch [System.DivideByZeroException] {
        [Console]::Error.WriteLine("Fehler: $($_.Exception.Message)")
        exit 1
    }
    [Console]::Out.WriteLine($ergebnis.ToString([cultureinfo]::InvariantCulture))
    exit 0
}
