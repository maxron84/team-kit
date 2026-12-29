# Vereinfacht einen Ausdruck der Schaltalgebra: je Schritt eine Regel an einer Stelle.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'baum.ps1')

function New-Schritt([string]$Regel, [hashtable]$Baum) {
    return [pscustomobject]@{ Regel = $Regel; Baum = $Baum }
}

# Eine Regel an der Wurzel des Baums; $null, wenn keine passt.
function Get-SchrittHier([hashtable]$Baum) {
    if ($Baum.Art -eq 'Nicht') {
        if ($Baum.Teil.Art -eq 'Wert') { return New-Schritt 'Verneinung eines Werts' (New-Wert (-not $Baum.Teil.Wert)) }
        if ($Baum.Teil.Art -eq 'Nicht') { return New-Schritt 'Doppelte Verneinung' $Baum.Teil.Teil }
        return $null
    }
    if ($Baum.Art -notin 'Und', 'Oder') { return $null }
    $neutral = $Baum.Art -eq 'Und'
    foreach ($paar in @(, @($Baum.Links, $Baum.Rechts)) + @(, @($Baum.Rechts, $Baum.Links))) {
        $x, $y = $paar
        if ($y.Art -eq 'Wert') {
            if ($y.Wert -eq $neutral) { return New-Schritt 'Neutrales Element' $x }
            return New-Schritt 'Dominanz' (New-Wert (-not $neutral))
        }
        if ($y.Art -eq 'Nicht' -and (ConvertTo-Text $y.Teil) -ceq (ConvertTo-Text $x)) {
            return New-Schritt 'Komplement' (New-Wert (-not $neutral))
        }
    }
    if ((ConvertTo-Text $Baum.Links) -ceq (ConvertTo-Text $Baum.Rechts)) { return New-Schritt 'Idempotenz' $Baum.Links }
    return $null
}

# Der erste Schritt irgendwo im Baum, die Wurzel zuerst; $null, wenn keiner passt.
function Get-Schritt([hashtable]$Baum) {
    $hier = Get-SchrittHier $Baum
    if ($hier) { return $hier }
    foreach ($seite in 'Teil', 'Links', 'Rechts') {
        if (-not $Baum.ContainsKey($seite)) { continue }
        $innen = Get-Schritt $Baum[$seite]
        if ($innen) {
            $neu = $Baum.Clone()
            $neu[$seite] = $innen.Baum
            return New-Schritt $innen.Regel $neu
        }
    }
    return $null
}

function Get-Loesungsweg {
    param([hashtable]$Baum)
    $schritt = Get-Schritt $Baum
    while ($schritt) {
        $schritt
        $schritt = Get-Schritt $schritt.Baum
    }
}
