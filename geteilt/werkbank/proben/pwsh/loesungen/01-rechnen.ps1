# Rechnen mit einer Liste von Zahlen.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Assert-Zahlen {
    param([object[]]$Zahlen)
    if ($null -eq $Zahlen -or $Zahlen.Count -eq 0) {
        throw [System.ArgumentException]::new('Die Liste ist leer.')
    }
    foreach ($zahl in $Zahlen) {
        if ($zahl -isnot [int] -and $zahl -isnot [double]) {
            throw [System.ArgumentException]::new("Keine Zahl: $zahl")
        }
    }
}

function Get-Mittelwert {
    param([object[]]$Zahlen)
    Assert-Zahlen -Zahlen $Zahlen
    $summe = 0.0
    foreach ($zahl in $Zahlen) { $summe += $zahl }
    return [double]($summe / $Zahlen.Count)
}

function Get-Spanne {
    param([object[]]$Zahlen)
    Assert-Zahlen -Zahlen $Zahlen
    $min = $Zahlen[0]
    $max = $Zahlen[0]
    foreach ($zahl in $Zahlen) {
        if ($zahl -lt $min) { $min = $zahl }
        if ($zahl -gt $max) { $max = $zahl }
    }
    return [pscustomobject]@{ Min = $min; Max = $max }
}
