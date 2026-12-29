# Aufgaben mit einem Startwert erzeugen
Ziel: src/aufgaben.ps1
Befehl: pwsh -NoProfile -File tests/aufgaben_test.ps1

## Auftrag

Lege `src/aufgaben.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Sie lädt `src/baum.ps1` (unten) mit `. (Join-Path $PSScriptRoot 'baum.ps1')`, gibt beim Laden nichts aus und trägt die Funktion `New-Aufgabe -Buchstaben <int> -Operatoren <int> -Startwert <int>`: Sie erzeugt einen zufälligen Ausdruck der Schaltalgebra und liefert ihn als Baum aus `src/baum.ps1`.

- Derselbe Aufruf liefert immer denselben Ausdruck, auch wenn dazwischen andere Zufallszahlen gezogen werden; verschiedene Startwerte liefern meist verschiedene. Den Zufall von PowerShell (`Get-Random` ohne eigenen Startwert) ändert sie nicht.
- Der Ausdruck trägt genau `Operatoren` Knoten der Art `Und` oder `Oder`; `Nicht` darf dazu beliebig oft stehen, aber nie zweimal hintereinander und nie über einem Wert.
- Er benutzt genau die ersten `Buchstaben` Buchstaben des Alphabets, jeden mindestens einmal, und keinen Knoten der Art `Wert`.
- `Buchstaben` liegt von 1 bis 5, `Operatoren` von `Buchstaben - 1` bis 10; alles andere wirft eine `[System.ArgumentException]`.

## Datei src/baum.ps1

```powershell
# Ausdrücke der Schaltalgebra als Baum aus Hashtables:
#   @{ Art = 'Wert'; Wert = $true }       @{ Art = 'Variable'; Name = 'A' }       @{ Art = 'Nicht'; Teil = <Baum> }
#   @{ Art = 'Und'; Links = <Baum>; Rechts = <Baum> }        @{ Art = 'Oder'; Links = <Baum>; Rechts = <Baum> }
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function New-Wert([bool]$Wert) { return @{ Art = 'Wert'; Wert = $Wert } }
function New-Buchstabe([string]$Name) { return @{ Art = 'Variable'; Name = $Name } }
function New-Nicht([hashtable]$Teil) { return @{ Art = 'Nicht'; Teil = $Teil } }
function New-Und([hashtable]$Links, [hashtable]$Rechts) { return @{ Art = 'Und'; Links = $Links; Rechts = $Rechts } }
function New-Oder([hashtable]$Links, [hashtable]$Rechts) { return @{ Art = 'Oder'; Links = $Links; Rechts = $Rechts } }

# Der Baum als Text; jedes UND und ODER unter einem anderen Knoten steht in Klammern: 'A UND (B ODER NICHT C)'.
function ConvertTo-Text([hashtable]$Baum, [bool]$Innen = $false) {
    switch ($Baum.Art) {
        'Wert' { return $(if ($Baum.Wert) { 'WAHR' } else { 'FALSCH' }) }
        'Variable' { return $Baum.Name }
        'Nicht' { return 'NICHT ' + (ConvertTo-Text $Baum.Teil $true) }
    }
    $wort = if ($Baum.Art -eq 'Und') { 'UND' } else { 'ODER' }
    $text = "$(ConvertTo-Text $Baum.Links $true) $wort $(ConvertTo-Text $Baum.Rechts $true)"
    return $(if ($Innen) { "($text)" } else { $text })
}

# Der Wert des Baums für eine Belegung: @{ A = $true; B = $false }.
function Test-Baum([hashtable]$Baum, [hashtable]$Werte) {
    switch ($Baum.Art) {
        'Wert' { return $Baum.Wert }
        'Variable' { return [bool]$Werte[$Baum.Name] }
        'Nicht' { return -not (Test-Baum $Baum.Teil $Werte) }
        'Und' { return (Test-Baum $Baum.Links $Werte) -and (Test-Baum $Baum.Rechts $Werte) }
        'Oder' { return (Test-Baum $Baum.Links $Werte) -or (Test-Baum $Baum.Rechts $Werte) }
    }
}
```

## Prüfung tests/aufgaben_test.ps1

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

. (Join-Path $PSScriptRoot '../src/aufgaben.ps1')

function Knoten([hashtable]$Baum) {
    $Baum
    foreach ($seite in 'Teil', 'Links', 'Rechts') {
        if ($Baum.ContainsKey($seite)) { Knoten $Baum[$seite] }
    }
}

$texte = [System.Collections.Generic.HashSet[string]]::new()
foreach ($buchstaben in 1..5) {
    foreach ($startwert in 1..12) {
        $operatoren = [Math]::Max($buchstaben - 1, $startwert % 7)
        $wo = "New-Aufgabe -Buchstaben $buchstaben -Operatoren $operatoren -Startwert $startwert"
        $baum = New-Aufgabe -Buchstaben $buchstaben -Operatoren $operatoren -Startwert $startwert
        $null = Get-Random
        $noch = New-Aufgabe -Buchstaben $buchstaben -Operatoren $operatoren -Startwert $startwert
        $text = ConvertTo-Text $baum
        $null = $texte.Add($text)
        Pruefe ($text -ceq (ConvertTo-Text $noch)) "${wo}: zweimal derselbe Ausdruck, statt $text und $(ConvertTo-Text $noch)"
        $alle = @(Knoten $baum)
        $zahl = @($alle | Where-Object { $_.Art -in 'Und', 'Oder' }).Count
        Pruefe ($zahl -eq $operatoren) "${wo}: $zahl Operatoren in $text"
        $namen = @($alle | Where-Object { $_.Art -eq 'Variable' } | ForEach-Object { $_.Name } | Sort-Object -Unique) -join ''
        Pruefe ($namen -ceq 'ABCDE'.Substring(0, $buchstaben)) "${wo}: Buchstaben $namen in $text"
        $arten = @($alle | Where-Object { $_.Art -eq 'Nicht' } | ForEach-Object { $_.Teil.Art })
        Pruefe ('Nicht' -notin $arten -and 'Wert' -notin @($alle | ForEach-Object { $_.Art })) "${wo}: doppeltes NICHT oder ein Wert in $text"
    }
}
Pruefe ($texte.Count -ge 40) "nur $($texte.Count) verschiedene Ausdrücke aus 60 Aufrufen"
$null = Get-Random -SetSeed 7
$soll = Get-Random
$null = Get-Random -SetSeed 7
$null = New-Aufgabe -Buchstaben 3 -Operatoren 4 -Startwert 99
Pruefe ((Get-Random) -eq $soll) 'der Zufall von PowerShell bleibt, wie er ist'
foreach ($falsch in @(0, 3, 1), @(6, 8, 1), @(3, 1, 1), @(2, 11, 1), @(1, -1, 1)) {
    Wirft { New-Aufgabe -Buchstaben $falsch[0] -Operatoren $falsch[1] -Startwert $falsch[2] } ([System.ArgumentException]) "Buchstaben $($falsch[0]), Operatoren $($falsch[1])"
}

exit ($script:Fehler -eq 0 ? 0 : 1)
```
