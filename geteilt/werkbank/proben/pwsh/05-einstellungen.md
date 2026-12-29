# Einstellungen als JSON
Ziel: src/einstellungen.ps1
Befehl: pwsh -NoProfile -File tests/einstellungen_test.ps1

## Auftrag

Lege `src/einstellungen.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Geladen mit `. ./src/einstellungen.ps1` legt die Datei nur ihre Funktionen an und gibt nichts aus. Es gibt drei Einstellungen: `Sprache` (Vorgabe `'de'`), `Schrift` (Vorgabe `16`) und `Zuletzt` (eine Liste von Texten, Vorgabe leer). Die Datei trägt zwei Funktionen:

- `Read-Einstellungen -Pfad <string>` liest die Datei (JSON, UTF-8) und liefert ein Hashtable mit genau den drei Schlüsseln. Fehlt die Datei, sind es die Vorgaben; fehlt ein Schlüssel, gilt seine Vorgabe; fremde Schlüssel bleiben weg. `Zuletzt` ist immer eine Liste, auch mit einem Eintrag oder ohne. Ist der Inhalt kein JSON oder kein Objekt, wirft sie eine `[System.IO.InvalidDataException]`, und die Meldung nennt den Pfad.
- `Save-Einstellungen -Pfad <string> -Werte <hashtable>` schreibt die Werte als JSON über mehrere Zeilen, in UTF-8 ohne BOM, Umlaute als Umlaute; einen fehlenden Ordner legt sie an. Sie gibt nichts aus.

## Prüfung tests/einstellungen_test.ps1

```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$script:Fehler = 0

function Pruefe([bool]$Ok, [string]$Was) {
    if (-not $Ok) {
        [Console]::Error.WriteLine("FEHLER: $Was")
        $script:Fehler++
    }
}

function Wirft([scriptblock]$Block, [type]$Klasse, [string]$Was, [string]$Meldung = '') {
    try {
        $null = & $Block
    } catch {
        $e = $_.Exception
        while ($e -is [System.Management.Automation.MethodInvocationException] -and $e.InnerException) {
            $e = $e.InnerException
        }
        Pruefe ($e -is $Klasse) "${Was}: $($e.GetType().FullName) statt $($Klasse.FullName) ($($e.Message))"
        Pruefe ($e.Message.Contains($Meldung)) "${Was}: die Meldung ist '$($e.Message)', erwartet '$Meldung'"
        return
    }
    Pruefe $false "${Was}: keine Ausnahme, erwartet $($Klasse.FullName)"
}

. (Join-Path $PSScriptRoot '../src/einstellungen.ps1')

$ordner = Join-Path ([System.IO.Path]::GetTempPath()) "einstellungen-$PID"
$null = New-Item -ItemType Directory -Force $ordner
try {
    $e = Read-Einstellungen -Pfad (Join-Path $ordner 'fehlt.json')
    Pruefe ($e -is [hashtable] -and $e.Count -eq 3 -and $e.Sprache -ceq 'de' -and $e.Schrift -eq 16) 'die Vorgaben ohne Datei'
    Pruefe ($e.Zuletzt -is [array] -and $e.Zuletzt.Count -eq 0) 'Zuletzt ohne Datei ist eine leere Liste'

    $pfad = Join-Path $ordner 'eins.json'
    [System.IO.File]::WriteAllText($pfad, '{"Schrift": 20, "Zuletzt": ["Übung"], "Fremd": 1}')
    $e = Read-Einstellungen -Pfad $pfad
    Pruefe ($e.Count -eq 3 -and $e.Sprache -ceq 'de' -and $e.Schrift -eq 20) 'ein Schlüssel fehlt, ein fremder bleibt weg'
    Pruefe ($e.Zuletzt -is [array] -and $e.Zuletzt.Count -eq 1 -and $e.Zuletzt[0] -ceq 'Übung') 'Zuletzt mit einem Eintrag ist eine Liste'

    $pfad = Join-Path $ordner 'neu/tief/e.json'
    $aus = Save-Einstellungen -Pfad $pfad -Werte @{ Sprache = 'en'; Schrift = 12; Zuletzt = @('Käse') }
    Pruefe ($null -eq $aus) 'Save-Einstellungen gibt nichts aus'
    $bytes = [System.IO.File]::ReadAllBytes($pfad)
    Pruefe ($bytes[0] -eq 0x7B) 'die Datei beginnt mit { und ohne BOM'
    $text = [System.IO.File]::ReadAllText($pfad)
    Pruefe ($text.Contains('Käse') -and $text.Contains("`n")) "Umlaute bleiben, und es sind mehrere Zeilen: $text"
    $e = Read-Einstellungen -Pfad $pfad
    Pruefe ($e.Sprache -ceq 'en' -and $e.Schrift -eq 12 -and $e.Zuletzt -is [array] -and $e.Zuletzt[0] -ceq 'Käse') 'gelesen, was geschrieben wurde'

    foreach ($falsch in '{"Schrift": ', '[1, 2]', '"Text"', '') {
        [System.IO.File]::WriteAllText($pfad, $falsch)
        Wirft { Read-Einstellungen -Pfad $pfad } ([System.IO.InvalidDataException]) "Inhalt '$falsch'" 'e.json'
    }
} finally {
    Remove-Item -Recurse -Force $ordner
}

exit ($script:Fehler -eq 0 ? 0 : 1)
```
