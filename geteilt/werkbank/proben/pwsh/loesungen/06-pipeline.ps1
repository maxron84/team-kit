# Wörter zählen, aus der Pipeline oder als Liste von Zeilen.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Measure-Wort {
    param(
        [Parameter(ValueFromPipeline)][AllowEmptyString()][string[]]$Zeile,
        [int]$Hoechstens = 0
    )
    begin { $anzahl = @{} }
    process {
        foreach ($text in $Zeile) {
            foreach ($treffer in [regex]::Matches($text, '\p{L}+')) {
                $wort = $treffer.Value.ToLowerInvariant()
                $anzahl[$wort] = 1 + [int]$anzahl[$wort]
            }
        }
    }
    end {
        $liste = @($anzahl.GetEnumerator() |
            Sort-Object -Property @{ Expression = 'Value'; Descending = $true }, @{ Expression = 'Name' } |
            ForEach-Object { [pscustomobject]@{ Wort = $_.Name; Anzahl = [int]$_.Value } })
        if ($Hoechstens -gt 0) { $liste = @($liste | Select-Object -First $Hoechstens) }
        $liste
    }
}
