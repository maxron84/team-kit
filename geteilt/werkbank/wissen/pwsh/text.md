# Text, Zahlen und Tabellen

## Regel

- Ein Text ohne Werte steht in `'…'`, einer mit Werten in `"…"`: `"Fahrt $nummer"`, ein Feld oder ein Aufruf in
  `$(…)`: `"$($fahrt.Zweck): $(Format-Kilometer -Meter 900)"`. Ohne `$(…)` käme das ganze Objekt und danach `.Zweck`
  als Text.
- „ und “ beenden in PowerShell einen Text wie `"`. In `"…"` steht darum ein Backtick davor: ``"`„$zweck`“ ist weg"``;
  in `'…'` stehen sie einfach da: `'Tipp „ende“, um aufzuhören.'`
- Ein Zeichen nach einer Variable gehört nicht zu ihrem Namen, wenn sie in Klammern steht: `"${nummer}_a"`,
  `"${name}: ja"`.
- Zahlen für Menschen formatierst du mit der deutschen Kultur: `(12.5).ToString('N1', $DEUTSCH)` ist `12,5`, mit Punkt
  bei Tausend. `"$zahl"` und `[string]$zahl` schreiben immer einen Punkt, und `'{0:N1}' -f $zahl` hängt davon ab, wie
  der Rechner eingestellt ist. Führende Null: `$minuten.ToString('00')`.
- Ein Tag für Menschen: `$tag.ToString('dd.MM.yyyy', [cultureinfo]::InvariantCulture)`.
- Eine Tabelle baut die Logik als Liste von Zeilen, die Oberfläche gibt sie aus. Spalten macht `.PadRight(<Breite>)`,
  rechtsbündig `.PadLeft(<Breite>)`; die Breite ist der längste Text der Spalte. Ein Strich ist `'-' * 20`.
- Zusammensetzen `$teile -join ' | '`, zerlegen `$text.Split(';')`, Ränder weg `$text.Trim()`, ersetzen
  `$text.Replace('.', ',')`: Diese Methoden nehmen jedes Zeichen, wie es ist. `-split`, `-replace` und `-match` nehmen
  ein Muster: `'a.b' -split '.'` trennt an jedem Zeichen.
- Enthält ein Text ein Wort: `$text.Contains('Bahn')`, ohne groß und klein `$text -like '*bahn*'`. Leer ist er mit
  `[string]::IsNullOrWhiteSpace($text)`.

## Beispiel

`src/logik/anzeige.ps1`: Kilometer und eine Tabelle als Text
```powershell
# Fahrten als Text für den Menschen
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$DEUTSCH = [cultureinfo]::GetCultureInfo('de-DE')

# 1234500 Meter sind '1.234,5 km'.
function Format-Kilometer {
    param([Parameter(Mandatory)][int]$Meter)
    return ($Meter / 1000).ToString('N1', $DEUTSCH) + ' km'
}

# Eine Tabelle als Liste von Zeilen: die Felder der Einträge als Kopf, ein Strich, je Eintrag eine Zeile.
function Format-Tabelle {
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Eintraege)
    if ($Eintraege.Count -eq 0) { return @() }
    $felder = @($Eintraege[0].PSObject.Properties.Name)
    $breiten = @{}
    foreach ($feld in $felder) {
        $texte = @($feld) + @($Eintraege | ForEach-Object { "$($_.$feld)" })
        $breiten[$feld] = ($texte | Measure-Object -Property Length -Maximum).Maximum
    }
    $zeilen = @(($felder | ForEach-Object { $_.PadRight($breiten[$_]) }) -join ' | ')
    $zeilen += ($felder | ForEach-Object { '-' * $breiten[$_] }) -join '-+-'
    foreach ($eintrag in $Eintraege) {
        $zeilen += ($felder | ForEach-Object { "$($eintrag.$_)".PadRight($breiten[$_]) }) -join ' | '
    }
    return $zeilen
}
```

## Nicht so

- `"Zweck: $fahrt.Zweck"`: Es erscheint `Zweck: @{Tag=…}.Zweck`.
- `return $Eintraege | Format-Table`: Das liefert Objekte für den Bildschirm, keinen Text.
- `$text.Substring(0, 10)` bei einem kürzeren Text: Es wirft; erst `$text.Length` prüfen.
