# Texte: ein Titel als Teil einer Adresse, ein Text auf eine Länge gekürzt.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function ConvertTo-Slug {
    param([string]$Text)
    $klein = $Text.ToLowerInvariant().Replace('ä', 'ae').Replace('ö', 'oe').Replace('ü', 'ue').Replace('ß', 'ss')
    return ($klein -creplace '[^a-z0-9]+', '-').Trim('-')
}

function Limit-Text {
    param([string]$Text, [int]$Laenge)
    if ($Laenge -lt 1) {
        throw [System.ArgumentException]::new("Die Länge ist kleiner als 1: $Laenge")
    }
    if ($Text.Length -le $Laenge) { return $Text }
    return $Text.Substring(0, $Laenge - 1) + '…'
}
