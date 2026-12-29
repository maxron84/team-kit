Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Die Rangliste: nach Punkten absteigend, bei Gleichstand nach Name; Gleichstand teilt den Platz.
function Get-Rangliste {
    param([hashtable]$Punkte)
    $eintraege = $Punkte.GetEnumerator() |
        Sort-Object -Property @{ Expression = 'Value'; Descending = $true }, @{ Expression = 'Name' }
    $platz = 0
    $nummer = 0
    $vorher = $null
    foreach ($eintrag in $eintraege) {
        $nummer++
        if ($eintrag.Value -ne $vorher) {
            $platz = $nummer
            $vorher = $eintrag.Value
        }
        [pscustomobject]@{ Platz = $platz; Name = $eintrag.Name; Punkte = $eintrag.Value }
    }
}
