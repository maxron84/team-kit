# Code-Stil

## Regel

- Namen: Funktionen `Verb-Nomen` mit einem englischen Verb von PowerShell und einem Hauptwort in der Einzahl
  (`Get-Fahrt`, `Add-Fahrt`; die Mehrzahl, wo eine ganze Liste kommt oder geht: `Read-Fahrten`), Parameter und Felder
  groß (`$Pfad`, `.Meter`), Variablen in einer Funktion klein (`$zeilen`), Konstanten oben in der Datei in
  Großbuchstaben (`$HOECHSTENS_KM`).
- Deutsche Hauptwörter ohne Umlaute und ß im Code (`Uebersicht`), Texte für den Menschen mit ihnen („Übersicht“).
- Groß und klein unterscheidet PowerShell nicht: `$ZWECK` und `$zweck` sind dieselbe Variable. Eine Konstante heißt
  darum nie wie ein Parameter.
- Belegt sind `$input`, `$args`, `$host`, `$matches`, `$error`, `$home`, `$profile`, `$switch`, `$this`, `$pid`: So
  heißt keine eigene Variable und kein Parameter.
- Jeder Befehl steht mit ganzem Namen da: `Where-Object`, `ForEach-Object`, `Sort-Object`, nicht `?`, `%`, `sort`.
  Seine Schalter ebenso: `-LiteralPath`, nicht `-l`.
- Vier Leerzeichen je Ebene, `{` am Ende der Zeile, `}` allein. `catch` und `else` beginnen eine neue Zeile. Zeilen
  höchstens 120 Zeichen; ein langes Rohr bricht nach dem `|` um, ein langes `param(…)` nach jedem Komma. Kein Backtick
  am Zeilenende.
- Vor jeder Funktion ein Kommentar aus einem Satz: was sie liefert und wann sie wirft. Was die Zeile schon sagt, steht
  nicht noch einmal da.
- Eine Funktion tut eine Sache und passt auf einen Bildschirm, rund 30 Zeilen.
- Ein Wert, der eine Bedeutung hat, hat einen Namen: `$TAGE_JE_WOCHE`, nicht 7 an drei Stellen.
- Ein kurzes Entweder-oder ist `$n -eq 1 ? 'Fahrt' : 'Fahrten'`, alles Längere ein `if`.

## Beispiel

`src/logik/auswahl.ps1`: Namen, Kommentar, umgebrochenes Rohr
```powershell
# Fahrten aussuchen
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$MONAT = 'yyyy-MM'

# Die Fahrten aus dem Monat, in dem der Tag liegt, die weiteste zuerst.
function Get-Monatsfahrt {
    param(
        [Parameter(Mandatory)][AllowEmptyCollection()][object[]]$Fahrten,
        [Parameter(Mandatory)][datetime]$Tag
    )
    $anfang = $Tag.ToString($MONAT)
    return @($Fahrten |
        Where-Object { $_.Tag.StartsWith($anfang) } |
        Sort-Object -Property Meter -Descending -Stable)
}

# Ein Satz wie '1 Fahrt, 12,5 km'.
function Format-Anzahl {
    param([Parameter(Mandatory)][int]$Anzahl, [Parameter(Mandatory)][string]$Strecke)
    $wort = $Anzahl -eq 1 ? 'Fahrt' : 'Fahrten'
    return "$Anzahl $wort, $Strecke"
}
```

## Nicht so

- `function berechneSumme` oder `function Get_Summe`: Verb, Strich, Hauptwort.
- `$l | ? { $_.Meter -gt 5 } | % { $_.Tag }`: Kürzel liest nur, wer sie kennt.
- `$HOECHSTENS = 5` oben und `param([int]$Hoechstens)` in der Funktion: Der Parameter verdeckt die Konstante.
- `# addiert eins` über `$i++`.
