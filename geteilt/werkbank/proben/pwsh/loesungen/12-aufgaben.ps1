# Zufällige Ausdrücke der Schaltalgebra, je Startwert immer derselbe.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'baum.ps1')

function New-Zufallsbaum {
    param([int]$Operatoren, [System.Collections.Generic.Queue[string]]$Namen, [System.Random]$Zufall)
    if ($Operatoren -eq 0) {
        $baum = New-Buchstabe $Namen.Dequeue()
    } else {
        $links = $Zufall.Next($Operatoren)
        $l = New-Zufallsbaum -Operatoren $links -Namen $Namen -Zufall $Zufall
        $r = New-Zufallsbaum -Operatoren ($Operatoren - 1 - $links) -Namen $Namen -Zufall $Zufall
        $baum = if ($Zufall.Next(2) -eq 0) { New-Und $l $r } else { New-Oder $l $r }
    }
    if ($Zufall.Next(4) -eq 0) { $baum = New-Nicht $baum }
    return $baum
}

function New-Aufgabe {
    param([int]$Buchstaben, [int]$Operatoren, [int]$Startwert)
    if ($Buchstaben -lt 1 -or $Buchstaben -gt 5) { throw [System.ArgumentException]::new("Buchstaben von 1 bis 5: $Buchstaben") }
    if ($Operatoren -lt $Buchstaben - 1 -or $Operatoren -gt 10) {
        throw [System.ArgumentException]::new("Operatoren von $($Buchstaben - 1) bis 10: $Operatoren")
    }
    $zufall = [System.Random]::new($Startwert)
    $alle = 'A', 'B', 'C', 'D', 'E' | Select-Object -First $Buchstaben
    # Jeder Buchstabe einmal, der Rest gewürfelt, dann gemischt.
    $namen = [System.Collections.Generic.List[string]]::new([string[]]@($alle))
    while ($namen.Count -lt $Operatoren + 1) { $namen.Add(@($alle)[$zufall.Next($Buchstaben)]) }
    for ($i = $namen.Count - 1; $i -gt 0; $i--) {
        $j = $zufall.Next($i + 1)
        $namen[$i], $namen[$j] = $namen[$j], $namen[$i]
    }
    return New-Zufallsbaum -Operatoren $Operatoren -Namen ([System.Collections.Generic.Queue[string]]::new($namen)) -Zufall $zufall
}
