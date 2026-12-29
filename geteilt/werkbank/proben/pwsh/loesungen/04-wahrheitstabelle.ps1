# Die Wahrheitstabelle eines Ausdrucks über alle Belegungen seiner Variablen.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-Wahrheitstabelle {
    param([string[]]$Variablen, [scriptblock]$Ausdruck)
    if ($null -eq $Variablen -or $Variablen.Count -eq 0) {
        throw [System.ArgumentException]::new('Keine Variable genannt.')
    }
    $gesehen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($name in $Variablen) {
        if ([string]::IsNullOrWhiteSpace($name)) { throw [System.ArgumentException]::new('Eine Variable ohne Namen.') }
        if (-not $gesehen.Add($name)) { throw [System.ArgumentException]::new("Die Variable $name steht zweimal da.") }
    }
    $anzahl = $Variablen.Count
    for ($nummer = 0; $nummer -lt (1 -shl $anzahl); $nummer++) {
        $werte = @{}
        $zeile = [ordered]@{}
        for ($i = 0; $i -lt $anzahl; $i++) {
            $wert = [bool](($nummer -shr ($anzahl - 1 - $i)) -band 1)
            $werte[$Variablen[$i]] = $wert
            $zeile[$Variablen[$i]] = $wert
        }
        $zeile['Ergebnis'] = [bool](& $Ausdruck $werte)
        [pscustomobject]$zeile
    }
}
