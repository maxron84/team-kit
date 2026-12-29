# Ein Programm für die Kommandozeile
Ziel: src/rechner.ps1
Befehl: pwsh -NoProfile -File tests/rechner_test.ps1

## Auftrag

Lege `src/rechner.ps1` an, PowerShell 7 (pwsh) ohne Module aus der Galerie, ein Programm für die Kommandozeile: `pwsh -NoProfile -File src/rechner.ps1 addiere 2 3`.

- `addiere <a> <b>` schreibt die Summe, `teile <a> <b>` den Quotienten auf die Standardausgabe, sonst nichts, und endet mit 0. Zahlen haben einen Punkt vor den Nachkommastellen, in der Eingabe und in der Ausgabe, auch unter einem deutschen Windows: `teile 7 2` schreibt `3.5`, `teile 6 2` schreibt `3`. Eine Zahl darf negativ sein: `addiere -2 3` schreibt `1`.
- `teile <a> 0` schreibt `Fehler: Teilen durch 0 geht nicht` auf die Fehlerausgabe und endet mit 1.
- Ist ein Wert keine Zahl, etwa `zwölf` oder `3,5`, schreibt das Programm `Fehler: keine Zahl: zwölf` auf die Fehlerausgabe und endet mit 2.
- Ein anderes Verb, kein Verb oder eine andere Anzahl von Werten schreibt `Aufruf: rechner.ps1 addiere|teile <a> <b>` auf die Fehlerausgabe und endet mit 2.
- Bei einem Fehler bleibt die Standardausgabe leer, und auf der Fehlerausgabe steht nur diese eine Zeile, ohne Zeilennummern und ohne roten Text von PowerShell. Umlaute kommen auf beiden Ausgaben in UTF-8 an.
- Geladen mit `. ./src/rechner.ps1` legt die Datei nur ihre Funktionen an: Sie gibt nichts aus und beendet nichts.

## Prüfung tests/rechner_test.ps1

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


$programm = Join-Path $PSScriptRoot '../src/rechner.ps1'

function Starte([string[]]$Werte) {
    $start = [System.Diagnostics.ProcessStartInfo]::new('pwsh')
    foreach ($wert in @('-NoLogo', '-NoProfile', '-File', $programm) + $Werte) { $start.ArgumentList.Add($wert) }
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $start.StandardOutputEncoding = [System.Text.Encoding]::UTF8
    $start.StandardErrorEncoding = [System.Text.Encoding]::UTF8
    $start.UseShellExecute = $false
    $start.CreateNoWindow = $true
    $start.Environment['NO_COLOR'] = '1'
    $lauf = [System.Diagnostics.Process]::Start($start)
    $fehler = $lauf.StandardError.ReadToEndAsync()
    $aus = $lauf.StandardOutput.ReadToEnd()
    $lauf.WaitForExit()
    return '{0}|{1}|{2}' -f $lauf.ExitCode, $aus.Trim(), $fehler.Result.Trim()
}

$aufruf = 'Aufruf: rechner.ps1 addiere|teile <a> <b>'
$faelle = @(
    @('addiere 2 3', '0|5|'), @('addiere -2 3', '0|1|'), @('teile 7 2', '0|3.5|'), @('teile 6 2', '0|3|'),
    @('addiere 0.5 0.25', '0|0.75|'), @('teile 1 0', '1||Fehler: Teilen durch 0 geht nicht'),
    @('addiere zwölf 3', '2||Fehler: keine Zahl: zwölf'), @('addiere 3,5 1', '2||Fehler: keine Zahl: 3,5'),
    @('male 2 3', "2||$aufruf"), @('addiere 2', "2||$aufruf"), @('', "2||$aufruf")
)
foreach ($fall in $faelle) {
    $werte = @($fall[0] -split ' ' | Where-Object { $_ })
    $ist = Starte $werte
    Pruefe ($ist -ceq $fall[1]) "rechner.ps1 $($fall[0]): $ist, erwartet $($fall[1])"
}
$aus = & pwsh -NoLogo -NoProfile -Command "`$global:LASTEXITCODE = 99; . '$programm'; 'geladen|' + `$LASTEXITCODE" 2>&1
Pruefe ("$aus" -ceq 'geladen|99') "geladen gibt die Datei nichts aus und beendet nichts: $aus"

exit ($script:Fehler -eq 0 ? 0 : 1)
```
