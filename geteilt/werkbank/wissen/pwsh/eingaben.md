# Eingaben prüfen: Zahlen, Beträge, Tage

## Regel

- Was der Mensch tippt, ist Text, auch eine Zahl. Erst prüfen, dann rechnen: `TryParse` sagt wahr oder falsch und legt
  den Wert in eine Variable, die es vorher gibt: `$zahl = 0`, dann `[int]::TryParse($Text, [ref]$zahl)`.
- `[int]$Text`, `[double]$Text` und ein Parameter mit Typ prüfen nicht: Aus `'2,5'` wird 25, aus `''` wird 0, und
  `'zwölf'` ist eine englische Meldung.
- Eine Zahl mit Komma: `[decimal]::TryParse($Text, $STIL, $DEUTSCH, [ref]$wert)` mit dem Stil `AllowDecimalPoint`. Der
  Punkt ist dann kein Komma: `'1.5'` ist falsch, nicht 15. Ein Minus erlaubt erst
  `[System.Globalization.NumberStyles]'AllowDecimalPoint, AllowLeadingSign'`.
- Gerechnet und gespeichert wird in ganzen Zahlen der kleinsten Einheit: Cent, Meter, Minuten. Eine Zahl mit Komma
  liest PowerShell aus einer Datei als `[double]`, und die ist nicht genau: `0.1 + 0.2 -eq 0.3` ist falsch.
- Ein Tag: `[datetime]::TryParseExact($Text, <Formate>, [cultureinfo]::InvariantCulture, 'None', [ref]$tag)`. Den
  31.02. gibt es damit nicht. `[datetime]$Text` liest den Monat zuerst: `'01.02.2026'` wäre der 2. Januar.
- Die Funktion wirft `[System.ArgumentException]` mit einem deutschen Satz und dem, was dastand; die Oberfläche zeigt
  ihn und fragt noch einmal (Karte `menue`).
- Heute und Zufall sind Parameter mit einer Vorgabe, `[datetime]$Heute = (Get-Date).Date`: Ein Test gibt sie mit. Ohne
  `.Date` trägt heute die Uhrzeit, und ein Tag von heute liegt schon zurück.
- Ein Ja oder Nein: `$Text.Trim() -in 'j', 'ja'`; groß und klein sind dabei gleich. Nennt der Auftrag nur „ja“, zählt
  nur `-eq 'ja'`. Alles andere als Ja und Nein fragt noch einmal, es ist kein Nein.
- Eine Auswahl vergleichst du als Text, `$wahl -eq '1'`; eine Nummer aus einer Liste prüfst du mit `TryParse` und
  gegen `1` und `$Liste.Count`.

## Beispiel

`src/logik/eingabe.ps1`: Meter und ein Tag aus Text
```powershell
# Was der Mensch tippt, geprüft
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$DEUTSCH = [cultureinfo]::GetCultureInfo('de-DE')
$STIL = [System.Globalization.NumberStyles]::AllowDecimalPoint
$TAGE = [string[]]('d.M.yyyy', 'd.M.yy')
$HOECHSTENS_KM = 2000

# Ganze Meter aus Kilometern wie '12,5'; ArgumentException, wenn es keine Strecke ist.
function ConvertTo-Meter {
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Text)
    $kilometer = 0d
    if (-not [decimal]::TryParse($Text.Trim(), $STIL, $DEUTSCH, [ref]$kilometer)) {
        throw [System.ArgumentException]::new("Keine Zahl: $Text")
    }
    if ($kilometer -le 0 -or $kilometer -gt $HOECHSTENS_KM) {
        throw [System.ArgumentException]::new("Eine Fahrt hat mehr als 0 und höchstens $HOECHSTENS_KM km: $Text")
    }
    return [int]($kilometer * 1000)
}

# Ein Tag aus '24.12.2026' oder '24.12.26'; nichts getippt ist heute.
function ConvertTo-Tag {
    param([Parameter(Mandatory)][AllowEmptyString()][string]$Text, [datetime]$Heute = (Get-Date).Date)
    if ($Text.Trim() -eq '') { return $Heute }
    $tag = [datetime]::MinValue
    if (-not [datetime]::TryParseExact($Text.Trim(), $TAGE, [cultureinfo]::InvariantCulture, 'None', [ref]$tag)) {
        throw [System.ArgumentException]::new("Kein Tag im Kalender: $Text")
    }
    return $tag
}
```

## Nicht so

- `try { $zahl = [int](Read-Host 'Zahl') } catch { … }`: `''` ist dann 0 und `'2,5'` 25, ohne Fehler.
- `$Text -match '\d+'`: Das trifft auch `'abc1'`; ein Muster für den ganzen Text beginnt mit `^` und endet mit `$`.
- `if ($Text -gt 10)`: Links steht Text, also vergleicht es Text; `'9'` ist dann größer als 10.
