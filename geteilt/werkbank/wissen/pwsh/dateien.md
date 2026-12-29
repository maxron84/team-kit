# Dateien: JSON, Text und CSV

## Regel

- Daten liegen als JSON in UTF-8. Der Pfad kommt als Parameter; er steht hinter `-LiteralPath`, nicht hinter `-Path`:
  Klammern in einem Namen wie `Fahrten [alt].json` wären sonst ein Muster.
- Lesen: Gibt es die Datei noch nicht, ist die Liste leer. Lässt sie sich nicht lesen, wirft die Funktion und nennt
  die Datei. Nie eine leere Liste dafür: Das nächste Speichern überschriebe die Daten des Menschen.
- Schreiben: `ConvertTo-Json -InputObject @($Liste) -Depth 10`. Ohne `-Depth` wird Tiefes zu Text wie `@{Tag=…}`, und
  hinter einem Rohr wird aus einer Liste mit einem Eintrag ein einzelnes Objekt.
- Erst in eine Datei daneben schreiben, dann umbenennen: Bricht das Schreiben ab, liegt die alte noch da.
- Ein Tag steht als Text `'2026-12-24'` in der Datei und kommt so zurück. Einen Text mit Uhrzeit,
  `'2026-12-24T10:00:00'`, macht `ConvertFrom-Json` von selbst zu einem `[datetime]`.
- Kommt später ein Feld dazu, fehlt es in den alten Dateien, und `$eintrag.Zweck` wirft. Darum baut das Lesen jeden
  Eintrag neu und setzt für ein fehlendes Feld seine Vorgabe ein (Beispiel).
- Eine Textdatei: Zeilen mit `@(Get-Content -LiteralPath $Pfad)`, alles am Stück mit `-Raw`. Ohne `@(…)` ist eine
  einzige Zeile ein Text, und `[0]` ist ihr erster Buchstabe. Eine leere Datei liefert `$null`.
- Eine Tabelle für Excel: `Export-Csv -LiteralPath $Pfad -Delimiter ';' -Encoding utf8BOM`. `Import-Csv` liefert jedes
  Feld als Text, auch Zahlen.
- Dateien eines Ordners: `@(Get-ChildItem -LiteralPath $Ordner -Filter '*.txt' -File)`, je Datei `.Name`, `.FullName`,
  `.Length`. Einen Ordner legt `$null = New-Item -ItemType Directory -Path $Ordner -Force` an.
- Einen Pfad baut `Join-Path $Ordner 'fahrten.json'`, nie `+ '\'`.

## Beispiel

`src/daten/fahrten.ps1`: die Fahrten lesen und speichern
```powershell
# Die Fahrten in einer JSON-Datei
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Alle Fahrten; ohne Datei keine. InvalidDataException, wenn sich die Datei nicht lesen lässt.
function Read-Fahrten {
    param([Parameter(Mandatory)][string]$Pfad)
    if (-not (Test-Path -LiteralPath $Pfad)) { return @() }
    $text = Get-Content -LiteralPath $Pfad -Raw
    try { $eintraege = @(ConvertFrom-Json -InputObject "$text") }
    catch [System.ArgumentException] {
        throw [System.IO.InvalidDataException]::new("$Pfad ist nicht lesbar: $($_.Exception.Message)")
    }
    return @(foreach ($e in $eintraege) {
            $zweck = $e.PSObject.Properties['Zweck'] ? $e.Zweck : 'Privat'
            [pscustomobject]@{ Tag = $e.Tag; Meter = [int]$e.Meter; Zweck = $zweck }
        })
}

# Speichert alle Fahrten; die Datei ist danach ganz neu oder ganz die alte.
function Save-Fahrten {
    param(
        [Parameter(Mandatory)][string]$Pfad,
        [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten
    )
    $neu = "$Pfad.neu"
    ConvertTo-Json -InputObject @($Fahrten) -Depth 10 | Set-Content -LiteralPath $neu -Encoding utf8NoBOM
    Move-Item -LiteralPath $neu -Destination $Pfad -Force
}
```

## Nicht so

- `try { … | ConvertFrom-Json } catch { return @() }`: Eine kaputte Datei sieht aus wie eine leere und wird
  überschrieben.
- `$Fahrten | ConvertTo-Json | Set-Content $Pfad`: Bei einer einzigen Fahrt steht keine Liste in der Datei. Bei keiner
  wird nichts geschrieben, und die gelöschte letzte ist nach dem Neustart wieder da.
- `[System.IO.File]::WriteAllText('fahrten.json', $json)`: Methoden von .NET stehen in einem anderen Ordner als
  PowerShell; die Datei liegt dann woanders.
