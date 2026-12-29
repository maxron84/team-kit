# Einen Lösungsweg finden
Ziel: src/loesungsweg.ps1
Befehl: pwsh -NoProfile -File tests/loesungsweg_test.ps1

## Auftrag

Lege `src/loesungsweg.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, mit `Set-StrictMode -Version Latest` und `$ErrorActionPreference = 'Stop'` oben. Sie lädt `src/baum.ps1` (unten) mit `. (Join-Path $PSScriptRoot 'baum.ps1')`, gibt beim Laden nichts aus und trägt die Funktion `Get-Loesungsweg -Baum <hashtable>`: Sie vereinfacht einen Ausdruck der Schaltalgebra Schritt für Schritt.

Je Schritt gibt sie ein `[pscustomobject]` aus, mit `Regel` (der Name der Regel) und `Baum` (der ganze Ausdruck nach diesem Schritt). Ein Schritt wendet genau eine Regel an genau einer Stelle an. Der Weg endet, wenn an keiner Stelle des Baums mehr eine Regel passt; ist schon am Anfang nichts zu tun, gibt sie nichts aus. Den Baum, den sie bekommt, ändert sie nicht.

Die Regeln; `X` steht für einen beliebigen Teil, und jede gilt auch mit vertauschten Seiten:

- `Verneinung eines Werts`: `NICHT WAHR` wird `FALSCH`, `NICHT FALSCH` wird `WAHR`.
- `Doppelte Verneinung`: `NICHT NICHT X` wird `X`.
- `Neutrales Element`: `X UND WAHR` wird `X`, `X ODER FALSCH` wird `X`.
- `Dominanz`: `X UND FALSCH` wird `FALSCH`, `X ODER WAHR` wird `WAHR`.
- `Idempotenz`: `X UND X` wird `X`, `X ODER X` wird `X`.
- `Komplement`: `X UND NICHT X` wird `FALSCH`, `X ODER NICHT X` wird `WAHR`.

Zwei Teile sind gleich, wenn ihr Text (`ConvertTo-Text`) gleich ist.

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

## Prüfung tests/loesungsweg_test.ps1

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

. (Join-Path $PSScriptRoot '../src/loesungsweg.ps1')

$a = New-Buchstabe 'A'; $b = New-Buchstabe 'B'; $c = New-Buchstabe 'C'
$wahr = New-Wert $true; $falsch = New-Wert $false
$regeln = 'Verneinung eines Werts', 'Doppelte Verneinung', 'Neutrales Element', 'Dominanz', 'Idempotenz', 'Komplement'

function Gleich($x, $y) {
    foreach ($n in 0..7) {
        $w = @{ A = [bool]($n -band 4); B = [bool]($n -band 2); C = [bool]($n -band 1) }
        if ((Test-Baum $x $w) -ne (Test-Baum $y $w)) { return $false }
    }
    return $true
}

$faelle = @(
    @((New-Nicht (New-Nicht $a)), 'A', 1), @((New-Und $a $wahr), 'A', 1), @((New-Oder $falsch $a), 'A', 1),
    @((New-Und $falsch $a), 'FALSCH', 1), @((New-Oder $a $wahr), 'WAHR', 1), @((New-Und $a $a), 'A', 1),
    @((New-Oder (New-Nicht $b) $b), 'WAHR', 1), @((New-Nicht $wahr), 'FALSCH', 1),
    @((New-Und (New-Oder $a $b) (New-Oder $a $b)), 'A ODER B', 1),
    @((New-Oder (New-Und $a (New-Nicht (New-Nicht $b))) (New-Und $a $b)), 'A UND B', 2),
    @((New-Und $c (New-Oder $b (New-Nicht $b))), 'C', 2),
    @((New-Oder (New-Und $a (New-Nicht $a)) (New-Und (New-Oder $b $falsch) $wahr)), 'B', 4),
    @((New-Und $a $b), 'A UND B', 0), @($c, 'C', 0)
)
foreach ($fall in $faelle) {
    $baum, $ende, $anzahl = $fall
    $text = ConvertTo-Text $baum
    $weg = @(Get-Loesungsweg -Baum $baum)
    Pruefe ((ConvertTo-Text $baum) -ceq $text) "${text}: der Baum am Anfang bleibt, wie er war"
    Pruefe ($weg.Count -eq $anzahl) "${text}: $($weg.Count) Schritte, erwartet $anzahl"
    $vorher = $baum
    foreach ($schritt in $weg) {
        Pruefe ($schritt.Regel -cin $regeln) "${text}: Regel '$($schritt.Regel)'"
        Pruefe (Gleich $vorher $schritt.Baum) "${text}: '$($schritt.Regel)' ändert den Wert: $(ConvertTo-Text $schritt.Baum)"
        $vorher = $schritt.Baum
    }
    Pruefe ((ConvertTo-Text $vorher) -ceq $ende) "${text}: am Ende $(ConvertTo-Text $vorher), erwartet $ende"
}
$weg = @(Get-Loesungsweg -Baum (New-Oder $a $wahr))
Pruefe ($weg[0].Regel -ceq 'Dominanz') "A ODER WAHR: Regel '$($weg[0].Regel)', erwartet Dominanz"

exit ($script:Fehler -eq 0 ? 0 : 1)
```
