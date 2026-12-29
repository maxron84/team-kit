# Listen, Objekte und die Pipeline

## Regel

- Ein Eintrag ist ein Objekt mit festen Feldern: `[pscustomobject]@{ Tag = '2026-12-24'; Meter = 12500 }`, keine
  Liste, deren Stellen man sich merken muss, keine `class`. Sein Feld ist `$fahrt.Meter`; ein Feld, das es nicht gibt,
  ist ein Fehler.
- Eine Liste ist `@(…)`, auch leer: `@()`. Dazu kommt ein Eintrag mit `$neu = @($Fahrten) + $fahrt`: Das ist eine neue
  Liste, die alte bleibt. Eine Funktion ändert die Liste nie, die sie bekommt, auch kein Feld eines Eintrags darin.
- Um jedes Ergebnis aus einem Rohr steht `@(…)`: `$treffer = @($namen | Where-Object { $_ -like 'E*' })`. Ohne es ist
  ein einziger Treffer keine Liste und gar keiner `$null`: `$treffer.Count` wirft, und `$treffer[0]` ist der erste
  Buchstabe.
- Filtern `Where-Object { … }`, umformen `ForEach-Object { … }`, ordnen
  `Sort-Object -Property Meter -Descending -Stable`, gruppieren `Group-Object -Property Zweck` (je Gruppe `.Name`,
  `.Count` und `.Group`; sie kommen nach Namen geordnet). Ohne `-Stable` geraten Gleiche durcheinander.
- Zusammenzählen: `($Fahrten | Measure-Object -Property Meter -Sum).Sum`, bei einer leeren Liste 0; `-Maximum` und
  `-Minimum` liefern dann `$null`.
- Über eine Liste läuft `foreach ($fahrt in $Fahrten) { … }`; brauchst du die Nummer,
  `for ($i = 0; $i -lt $Fahrten.Count; $i++)`. Der Mensch zählt ab 1, die Liste ab 0.
- Ein Nachschlagewerk ist eine Hashtable: `$preise = @{ Auto = 30 }`, `$preise['Auto']`, `$preise.ContainsKey('Rad')`;
  einen Schlüssel, den es nicht gibt, liefert `['Rad']` als `$null`. Mit fester Reihenfolge: `[ordered]@{ … }`.
- Text aus einer Liste: `$namen -join ', '`. Ist es darin: `$namen -contains 'Emil'`, groß und klein sind dabei
  gleich.

## Beispiel

`src/logik/fahrten.ps1`: dazulegen, streichen, zusammenzählen
```powershell
# Die Fahrten als Liste; ein Tag steht als Text da, '2026-12-24', so ordnet er sich von selbst
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Eine neue Liste mit der Fahrt, nach Tagen geordnet.
function Add-Fahrt {
    param(
        [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten,
        [Parameter(Mandatory)][datetime]$Tag,
        [Parameter(Mandatory)][int]$Meter,
        [Parameter(Mandatory)][string]$Zweck
    )
    $fahrt = [pscustomobject]@{ Tag = $Tag.ToString('yyyy-MM-dd'); Meter = $Meter; Zweck = $Zweck }
    return @(@($Fahrten) + $fahrt | Sort-Object -Property Tag -Stable)
}

# Eine neue Liste ohne die Fahrt mit dieser Nummer; die erste ist 1.
function Remove-Fahrt {
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten, [Parameter(Mandatory)][int]$Nummer)
    if ($Nummer -lt 1 -or $Nummer -gt $Fahrten.Count) {
        throw [System.ArgumentException]::new("Diese Fahrt gibt es nicht: $Nummer")
    }
    return @(for ($i = 0; $i -lt $Fahrten.Count; $i++) { if ($i -ne $Nummer - 1) { $Fahrten[$i] } })
}

# Je Zweck die Zahl der Fahrten und ihre Meter, die meisten zuerst.
function Get-Uebersicht {
    param([Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten)
    $zeilen = foreach ($gruppe in $Fahrten | Group-Object -Property Zweck) {
        $meter = ($gruppe.Group | Measure-Object -Property Meter -Sum).Sum
        [pscustomobject]@{ Zweck = $gruppe.Name; Fahrten = $gruppe.Count; Meter = [int]$meter }
    }
    return @($zeilen | Sort-Object -Property Meter -Descending -Stable)
}
```

## Nicht so

- `$Fahrten.Add($fahrt)` bei einer Liste aus `@(…)`: Sie hat eine feste Größe, es wirft.
- `foreach ($i in 0..($Fahrten.Count - 1))`: Bei einer leeren Liste zählt es 0, -1.
- `if ($namen -eq 'Emil')`: Mit einer Liste links liefert `-eq` die Treffer, nicht wahr oder falsch.
