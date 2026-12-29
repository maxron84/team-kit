# Die Einstellungen als JSON: lesen mit Vorgaben, schreiben in UTF-8 ohne BOM.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Read-Einstellungen {
    param([string]$Pfad)
    $werte = @{ Sprache = 'de'; Schrift = 16; Zuletzt = @() }
    if (-not (Test-Path -LiteralPath $Pfad -PathType Leaf)) { return $werte }
    $text = Get-Content -LiteralPath $Pfad -Raw -Encoding utf8
    try {
        $daten = ConvertFrom-Json -InputObject "$text" -AsHashtable -NoEnumerate
    } catch {
        throw [System.IO.InvalidDataException]::new("Kein JSON: $Pfad", $_.Exception)
    }
    if ($daten -isnot [hashtable]) { throw [System.IO.InvalidDataException]::new("Kein Objekt in JSON: $Pfad") }
    foreach ($name in @($werte.Keys)) {
        if ($daten.ContainsKey($name)) { $werte[$name] = $daten[$name] }
    }
    $werte.Zuletzt = @($werte.Zuletzt)
    return $werte
}

function Save-Einstellungen {
    param([string]$Pfad, [hashtable]$Werte)
    $ordner = Split-Path -Parent $Pfad
    if ($ordner) { $null = New-Item -ItemType Directory -Force -Path $ordner }
    ConvertTo-Json -InputObject $Werte -Depth 5 | Set-Content -LiteralPath $Pfad -Encoding utf8NoBOM
}
