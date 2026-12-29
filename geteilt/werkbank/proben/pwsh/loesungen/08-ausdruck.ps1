# Ausdrücke der Schaltalgebra: UND, ODER, NICHT, Klammern und Variablen von A bis Z.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-Zeichenfolge {
    param([string]$Text)
    $muster = [regex]::new('\G(?:\s+|(?<teil>UND(?![A-Za-z])|ODER(?![A-Za-z])|NICHT(?![A-Za-z])|[A-Z](?![A-Za-z])|[()]))')
    $stelle = 0
    while ($stelle -lt $Text.Length) {
        $treffer = $muster.Match($Text, $stelle)
        if (-not $treffer.Success) {
            throw [System.FormatException]::new("Kein Ausdruck, Zeichen $($stelle + 1): $Text")
        }
        if ($treffer.Groups['teil'].Success) { $treffer.Groups['teil'].Value }
        $stelle += $treffer.Length
    }
}

function Read-Oder {
    param([System.Collections.Generic.Queue[string]]$Rest, [hashtable]$Werte)
    $wert = Read-Und $Rest $Werte
    while ($Rest.Count -gt 0 -and $Rest.Peek() -ceq 'ODER') {
        $null = $Rest.Dequeue()
        $rechts = Read-Und $Rest $Werte
        $wert = $wert -or $rechts
    }
    return $wert
}

function Read-Und {
    param([System.Collections.Generic.Queue[string]]$Rest, [hashtable]$Werte)
    $wert = Read-Nicht $Rest $Werte
    while ($Rest.Count -gt 0 -and $Rest.Peek() -ceq 'UND') {
        $null = $Rest.Dequeue()
        $rechts = Read-Nicht $Rest $Werte
        $wert = $wert -and $rechts
    }
    return $wert
}

function Read-Nicht {
    param([System.Collections.Generic.Queue[string]]$Rest, [hashtable]$Werte)
    if ($Rest.Count -eq 0) { throw [System.FormatException]::new('Der Ausdruck endet zu früh.') }
    $teil = $Rest.Dequeue()
    if ($teil -ceq 'NICHT') { return -not (Read-Nicht $Rest $Werte) }
    if ($teil -ceq '(') {
        $wert = Read-Oder $Rest $Werte
        if ($Rest.Count -eq 0 -or $Rest.Dequeue() -cne ')') { throw [System.FormatException]::new('Eine Klammer fehlt.') }
        return $wert
    }
    if ($teil -cnotmatch '^[A-Z]$') { throw [System.FormatException]::new("Hier steht $teil, erwartet eine Variable.") }
    if (-not $Werte.ContainsKey($teil)) { throw [System.ArgumentException]::new("Kein Wert für die Variable $teil.") }
    return [bool]$Werte[$teil]
}

function Test-Ausdruck {
    param([string]$Text, [hashtable]$Werte)
    $rest = [System.Collections.Generic.Queue[string]]::new([string[]]@(Get-Zeichenfolge $Text))
    $wert = Read-Oder $rest $Werte
    if ($rest.Count -gt 0) { throw [System.FormatException]::new("Zu viel im Ausdruck: $($rest.Peek())") }
    return [bool]$wert
}
