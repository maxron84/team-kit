# Bahn: pwsh | Gegenstueck: keines (prueft Programme in PowerShell, auf beiden Bahnen)
# Der Prüfer der Werkbank für PowerShell (Skizze H, Welle S110, Kit-BL-387). Er liest Code und führt ihn nicht aus.
#
# Aufruf: pwsh -NoLogo -NoProfile -NonInteractive -File pwshpruefer.ps1, der Auftrag als JSON in UTF-8 auf der
# Standardeingabe, die Antwort als JSON in UTF-8 auf der Standardausgabe. Eine Liste von Aufträgen bekommt eine Liste von
# Antworten.
#   {"art": "befehle"}                       → {"befehle": [Namen, die PowerShell mitbringt]}
#   {"art": "pruefe", "text": …, "nur": "syntax"}  → {"syntax": [{zeile, meldung}], "befunde": []}
#   {"art": "pruefe", "text": …, "ordner": "logik", "andere": [Texte der übrigen Dateien des Projekts]}
#       → {"syntax": […], "befunde": [{zeile, spalte, regel, meldung}]}
#   {"art": "fremdes", "texte": [alle Dateien eines Programms]}
#       → {"fremdes": [was darin mehr anfasst als den Menschen am Terminal und die Dateien des Programms]}
# Mit einer Datei als Argument prüft er nur deren Syntax, wie bash -n: je Fehler eine Zeile, Exit 1.
# Die Regeln und ihr Grund stehen in pwshguete.py. Einen Typ oder Befehl schlägt der Prüfer nur nach; geladen werden die
# Module, die PowerShell mitbringt, und die Teile von .NET, die der Code mit Add-Type -AssemblyName nennt.
using namespace System.Management.Automation.Language
param([string]$Datei)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$PSModuleAutoLoadingPreference = 'None'
$script:Oeffentlich = [System.Reflection.BindingFlags]'Public, Static, Instance, FlattenHierarchy, IgnoreCase'
# Namen, die PowerShell selbst belegt: Ein Parameter oder eine Zuweisung mit so einem Namen geht schief
$script:Belegt = @('args', 'consolefilename', 'error', 'executioncontext', 'false', 'foreach', 'home', 'host', 'input',
    'iscoreclr', 'islinux', 'ismacos', 'iswindows', 'lastexitcode', 'matches', 'myinvocation', 'nestedpromptlevel',
    'null', 'pid', 'profile', 'psboundparameters', 'pscmdlet', 'pscommandpath', 'psculture', 'psedition', 'pshome',
    'psitem', 'psscriptroot', 'psuiculture', 'psversiontable', 'pwd', 'shellid', 'stacktrace', 'switch', 'this', 'true', '_')
$script:Zahltypen = @('double', 'decimal', 'float', 'single', 'system.double', 'system.decimal', 'system.single')
$script:Ganzzahlen = @('int', 'int32', 'long', 'int64', 'system.int32', 'system.int64')
# Schalter, die jede Funktion mit [CmdletBinding()] kennt; ohne Wert die ersten vier
$script:Gemeinsam = @('verbose', 'debug', 'whatif', 'confirm', 'erroraction', 'warningaction', 'informationaction',
    'progressaction', 'errorvariable', 'warningvariable', 'informationvariable', 'outvariable', 'outbuffer', 'pipelinevariable')
# Befehle, die eine Datei lesen oder schreiben: Was sie werfen, darf niemand verschlucken
$script:Laden = @('get-content', 'set-content', 'add-content', 'clear-content', 'out-file', 'convertfrom-json', 'import-csv',
    'export-csv', 'import-clixml', 'export-clixml')
# Befehle, mit denen ein Programm höchstens mit dem Menschen redet, rechnet und seine eigenen Dateien liest und schreibt
# (Welle S117, Kit-BL-752)
$script:Harmlos = @('Add-Content', 'Add-Member', 'Clear-Content', 'Clear-Host', 'Clear-Variable', 'Compare-Object',
    'ConvertFrom-Csv', 'ConvertFrom-Json', 'ConvertFrom-StringData', 'ConvertTo-Csv', 'ConvertTo-Json', 'Convert-Path',
    'Copy-Item', 'Export-Clixml', 'Export-Csv', 'ForEach-Object', 'Format-List', 'Format-Table', 'Format-Wide',
    'Get-ChildItem', 'Get-Content', 'Get-Culture', 'Get-Date', 'Get-FileHash', 'Get-Item', 'Get-Location', 'Get-Member',
    'Get-Random', 'Get-UICulture', 'Get-Unique', 'Get-Variable', 'Group-Object', 'Import-Clixml', 'Import-Csv', 'Join-Path', 'Join-String', 'Measure-Object',
    'Move-Item', 'New-Guid', 'New-Item', 'New-Object', 'New-TimeSpan', 'New-Variable', 'Out-File', 'Out-Host', 'Out-Null',
    'Out-String', 'Pop-Location', 'Push-Location', 'Read-Host', 'Remove-Item', 'Remove-Variable', 'Rename-Item',
    'Resolve-Path', 'Select-Object', 'Select-String', 'Set-Content', 'Set-Location', 'Set-StrictMode', 'Set-Variable',
    'Sort-Object', 'Split-Path', 'Start-Sleep', 'Tee-Object', 'Test-Path', 'Where-Object', 'Write-Debug',
    'Write-Error', 'Write-Host', 'Write-Information', 'Write-Output', 'Write-Progress', 'Write-Verbose', 'Write-Warning')
# Von [Console] nur, was auch ohne ein echtes Fenster geht: Clear und WindowWidth werfen in der Brücke
$script:HarmloseKonsole = @('BackgroundColor', 'Beep', 'Error', 'ForegroundColor', 'InputEncoding', 'IsErrorRedirected',
    'IsInputRedirected', 'IsOutputRedirected', 'Out', 'OutputEncoding', 'ResetColor', 'Title', 'Write', 'WriteLine')
$script:HarmloseTypen = '^System\.(?:(?!Activator$|AppDomain$|Console$|Environment$|Type$)\w+|(?:Collections|Globalization|Linq|Numerics|Text)\.[\w.]+|' +
    'IO\.(?:Directory|DirectoryInfo|File|FileInfo|Path|SearchOption|Stream(?:Reader|Writer)|String(?:Reader|Writer)|\w+Exception)|' +
    'Management\.Automation\.(?:ErrorRecord|PSCustomObject|PSObject|PSReference|SwitchParameter|\w+Exception)|Diagnostics\.Stopwatch|Security\.Cryptography\.\w+|Threading\.Thread)$'
$script:HarmloseVariablen = @('appdata', 'computername', 'home', 'lang', 'localappdata', 'temp', 'tmp', 'user', 'username', 'userprofile')
$script:Info = @{}
$script:Typografisch = '\u201c\u201d\u201e\u2018\u2019\u201a\u201b'
$script:Pfadwurzel = [System.IO.Path]::GetPathRoot([System.Environment]::CurrentDirectory)

function Get-Syntax($Fehler, [string]$Text) {
    # Die Fehler des Parsers, je einer mit Zeile und Meldung; „Unable to find type“ meldet er nur bei einer Klasse, die
    # von einer aus einer anderen Datei erbt
    $zeilen = $Text -split "`r?`n"
    $folge = @($Fehler)
    [array]::Sort([int[]]@(foreach ($f in $folge) { $f.Extent.StartOffset }), $folge)  # ohne Sort-Object: Es ist hier noch nicht geladen
    foreach ($f in $folge) {
        $nummer = $f.Extent.StartLineNumber
        $meldung = (($f.Message -split '\s+') -join ' ').TrimEnd('.')
        # Ein Anführungszeichen wie im Druck beendet den Text; die Meldung von PowerShell sagt davon nichts
        if ($nummer -le $zeilen.Count -and $zeilen[$nummer - 1] -match "[$script:Typografisch]") {
            $meldung += ". In dieser Zeile steht ein Anführungszeichen wie im Druck (`u{201e} `u{201c} `u{201d} `u{201a} `u{2018} `u{2019}): PowerShell beendet damit den Text; schreib `` davor"
        }
        @{ zeile = $nummer; meldung = $meldung }
    }
}

if ($Datei) {
    $token = $null
    $fehler = $null
    $text = [System.IO.File]::ReadAllText([System.IO.Path]::Combine([System.Environment]::CurrentDirectory, $Datei))
    $null = [Parser]::ParseInput($text, [ref]$token, [ref]$fehler)
    [Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    foreach ($s in Get-Syntax $fehler $text) { [Console]::Out.WriteLine("Zeile $($s.zeile): $($s.meldung)") }
    exit [int]($fehler.Count -gt 0)
}

foreach ($modul in 'Microsoft.PowerShell.Management', 'Microsoft.PowerShell.Utility', 'Microsoft.PowerShell.Security') {
    Import-Module $modul -ErrorAction Ignore
}

function Get-Befehl([string]$Name) {
    # Der Befehl zu einem Namen samt den Schaltern, die erst der Anbieter für Dateien dazugibt (-Raw, -Encoding)
    if ($script:Info.ContainsKey($Name)) { return $script:Info[$Name] }
    $gefunden = Get-Command -Name $Name -CommandType Alias, Function, Cmdlet, Application, ExternalScript -ErrorAction Ignore |
        Select-Object -First 1
    if (-not $gefunden -and $Name -match '^\w+-\w+$') {
        # Erst jetzt die Module, die es sonst noch gibt: Diese Suche dauert
        $script:PSModuleAutoLoadingPreference = 'All'
        $gefunden = Get-Command -Name $Name -ErrorAction Ignore | Select-Object -First 1
        $script:PSModuleAutoLoadingPreference = 'None'
    }
    if ($gefunden -and $gefunden.CommandType -eq 'Cmdlet') {
        $mit = $null
        try { $mit = Get-Command -Name $Name -ArgumentList $script:Pfadwurzel -ErrorAction Ignore | Select-Object -First 1 } catch { $mit = $null }
        if ($mit) { $gefunden = $mit }
    }
    $script:Info[$Name] = $gefunden
    return $gefunden
}

function Get-Deklaration($Baum) {
    # Die Funktionen (Name, Schalter, offen für weitere Werte) und Klassen eines Baums
    $funktionen = @{}
    $klassen = @{}
    foreach ($f in $Baum.FindAll({ param($k) $k -is [FunctionDefinitionAst] -and $k.Parent -isnot [FunctionMemberAst] }, $true)) {
        $param = @()
        if ($f.Body.ParamBlock) { $param = @($f.Body.ParamBlock.Parameters) } elseif ($f.Parameters) { $param = @($f.Parameters) }
        $schalter = @{}
        $offen = $false
        foreach ($p in $param) {
            $name = $p.Name.VariablePath.UserPath
            $schalter[$name.ToLowerInvariant()] = @{ name = $name; ohne = ($p.StaticType -eq [switch]); typ = $p.StaticType }
            foreach ($a in $p.Attributes) {
                if ($a -is [AttributeAst] -and $a.TypeName.Name -in 'Alias', 'AliasAttribute') {
                    foreach ($w in $a.PositionalArguments) {
                        if ($w -is [StringConstantExpressionAst]) { $schalter[$w.Value.ToLowerInvariant()] = @{ name = $w.Value; ohne = ($p.StaticType -eq [switch]); typ = $p.StaticType } }
                    }
                }
                if ($a -is [AttributeAst] -and @($a.NamedArguments | Where-Object ArgumentName -EQ 'ValueFromRemainingArguments').Count) { $offen = $true }
            }
        }
        if (@($f.Body.FindAll({ param($k) $k -is [VariableExpressionAst] -and $k.VariablePath.UserPath -eq 'args' }, $false)).Count) { $offen = $true }
        if ($f.Body.DynamicParamBlock) { $offen = $true }
        $funktionen[($f.Name -replace '^(?:script|global|local|private):', '').ToLowerInvariant()] = @{
            name = $f.Name; schalter = $schalter; offen = $offen; anzahl = $param.Count; koerper = $f.Body
            folge = @($param | ForEach-Object { $_.Name.VariablePath.UserPath.ToLowerInvariant() })
        }
    }
    foreach ($t in $Baum.FindAll({ param($k) $k -is [TypeDefinitionAst] }, $true)) { $klassen[$t.Name.ToLowerInvariant()] = $t }
    return @{ funktionen = $funktionen; klassen = $klassen }
}

function Get-Aehnlich([string]$Wort, [string[]]$Aus) {
    # Bis zu fünf Namen, die dem Wort am nächsten sind: derselbe Anfang oder dasselbe Ende, bei einem Befehl wie
    # Get-Inhalt in seinem Hauptwort
    $klein = ($Wort -replace '^[A-Za-z]+-', '').ToLowerInvariant()
    $punkte = foreach ($n in @($Aus | Sort-Object -Unique)) {
        $m = ($n -replace '^[A-Za-z]+-', '').ToLowerInvariant()
        $gleich = 0
        while ($gleich -lt [Math]::Min($klein.Length, $m.Length) -and $klein[$gleich] -eq $m[$gleich]) { $gleich++ }
        $hinten = 0
        while ($hinten -lt [Math]::Min($klein.Length, $m.Length) -and $klein[$klein.Length - 1 - $hinten] -eq $m[$m.Length - 1 - $hinten]) { $hinten++ }
        [pscustomobject]@{ Name = $n; Punkte = [Math]::Max($gleich, $hinten); Abstand = [Math]::Abs($m.Length - $klein.Length) }
    }
    return @($punkte | Where-Object Punkte -GE 3 | Sort-Object -Property @{ Expression = 'Punkte'; Descending = $true }, Abstand, Name |
            Select-Object -First 5 -ExpandProperty Name)
}

function Get-Funktion($Knoten) {
    # Die Funktion, in der ein Knoten steht (nicht die Methode einer Klasse); $null außerhalb
    $k = $Knoten.Parent
    while ($k) {
        if ($k -is [FunctionMemberAst]) { return $null }
        if ($k -is [FunctionDefinitionAst]) { return $k }
        $k = $k.Parent
    }
    return $null
}

function Get-Konstante($Ausdruck) {
    # Der Text einer festen Zeichenkette, sonst $null
    if ($Ausdruck -is [StringConstantExpressionAst]) { return $Ausdruck.Value }
    return $null
}

function Get-Textquelle($Knoten, $Rahmen, [int]$Tiefe = 0) {
    # Ob ein Wert Text vom Menschen ist, und sein Name: aus Read-Host, direkt oder über eine Variable, oder ein Parameter
    # [string] der Funktion; sonst ''
    if ($Tiefe -gt 5 -or -not $Knoten) { return '' }
    if ($Knoten -is [PipelineAst] -and $Knoten.PipelineElements.Count -eq 1) { return Get-Textquelle $Knoten.PipelineElements[0] $Rahmen ($Tiefe + 1) }
    if ($Knoten -is [CommandAst]) { return $(if ($Knoten.GetCommandName() -eq 'Read-Host') { '(Read-Host …)' } else { '' }) }
    if ($Knoten -is [CommandExpressionAst]) { return Get-Textquelle $Knoten.Expression $Rahmen ($Tiefe + 1) }
    if ($Knoten -is [ParenExpressionAst]) { return Get-Textquelle $Knoten.Pipeline $Rahmen ($Tiefe + 1) }
    if ($Knoten -is [InvokeMemberExpressionAst] -and -not $Knoten.Static -and "$($Knoten.Member)" -in 'Trim', 'TrimStart', 'TrimEnd') {
        return Get-Textquelle $Knoten.Expression $Rahmen ($Tiefe + 1)
    }
    if ($Knoten -isnot [VariableExpressionAst] -or $Knoten.Splatted) { return '' }
    $name = "$Knoten"
    foreach ($z in $Rahmen.FindAll({ param($n) $n -is [AssignmentStatementAst] -and "$($n.Left)" -eq $name }.GetNewClosure(), $true)) {
        if (Get-Textquelle $z.Right $Rahmen ($Tiefe + 1)) { return $name }
    }
    if ($Rahmen -is [FunctionDefinitionAst]) {
        $param = if ($Rahmen.Body.ParamBlock) { @($Rahmen.Body.ParamBlock.Parameters) } else { @($Rahmen.Parameters | Where-Object { $_ }) }
        if (@($param | Where-Object { $_.Name.VariablePath.UserPath -eq $Knoten.VariablePath.UserPath -and $_.StaticType -eq [string] }).Count) { return $name }
    }
    return ''
}

function Test-Geprueft([string]$Name, $Rahmen) {
    # Ob der Code den Text schon prüft, bevor er eine Zahl daraus macht: -match, TryParse oder ein Muster am Parameter
    return "$Rahmen" -match "(?i)$([regex]::Escape($Name))(?:\.Trim\(\))?\s+-c?(?:not)?match\b|TryParse(?:Exact)?\(\s*$([regex]::Escape($Name))\b|ValidatePattern|::IsMatch\("
}

function Get-Werte($Aufruf, $Funktion) {
    # Die Werte eines Aufrufs einer Funktion des Projekts mit dem Parameter, an den jeder geht: zuerst die mit Namen, dann
    # die übrigen der Reihe nach
    $teile = @($Aufruf.CommandElements | Select-Object -Skip 1)
    $frei = [System.Collections.Generic.List[object]]::new()
    $vergeben = [System.Collections.Generic.HashSet[string]]::new()
    for ($i = 0; $i -lt $teile.Count; $i++) {
        if ($teile[$i] -isnot [CommandParameterAst]) { $frei.Add($teile[$i]); continue }
        $wort = $teile[$i].ParameterName.ToLowerInvariant()
        $ziel = @(@($Funktion.schalter.Keys | Where-Object { $_ -eq $wort }) + @($Funktion.schalter.Keys | Where-Object { $_.StartsWith($wort) }))
        if (-not $ziel.Count) { if (-not $teile[$i].Argument) { $i++ }; continue }
        $null = $vergeben.Add($ziel[0])
        if ($Funktion.schalter[$ziel[0]].ohne) { continue }
        if ($teile[$i].Argument) { @{ schalter = $Funktion.schalter[$ziel[0]]; wert = $teile[$i].Argument }; continue }
        $i++
        if ($i -lt $teile.Count) { @{ schalter = $Funktion.schalter[$ziel[0]]; wert = $teile[$i] } }
    }
    $platz = @($Funktion.folge | Where-Object { -not $vergeben.Contains($_) -and -not $Funktion.schalter[$_].ohne })
    for ($i = 0; $i -lt [Math]::Min($frei.Count, $platz.Count); $i++) { @{ schalter = $Funktion.schalter[$platz[$i]]; wert = $frei[$i] } }
}

function Test-Rueckgabe($Rohr) {
    # Ob der Wert dieser Pipeline in die Rückgabe der Funktion geht: Sie steht als Anweisung in ihr, auch in einem if,
    # einer Schleife oder einem try, und niemand fängt den Wert ab ($x = …, $(…), | Out-Null, > $null)
    if ($Rohr -isnot [PipelineAst] -or $Rohr.PipelineElements.Count -ne 1 -or $Rohr.PipelineElements[0].Redirections.Count) { return $false }
    $k = $Rohr.Parent
    if ($k -isnot [StatementBlockAst] -and $k -isnot [NamedBlockAst]) { return $false }  # eine Bedingung
    while ($k) {
        if ($k -is [NamedBlockAst]) { return $k.Parent.Parent -is [FunctionDefinitionAst] -and $k.Parent.Parent.Parent -isnot [FunctionMemberAst] }
        if ($k -isnot [StatementBlockAst] -and $k -isnot [IfStatementAst] -and $k -isnot [LoopStatementAst] -and
            $k -isnot [TryStatementAst] -and $k -isnot [CatchClauseAst] -and $k -isnot [SwitchStatementAst]) { return $false }
        $k = $k.Parent
    }
    return $false
}

function Get-Typ($Name, $Namensraeume) {
    # Der Typ zu einem TypeName, auch über using namespace; $null, wenn es ihn nicht gibt
    $typ = $null
    try { $typ = $Name.GetReflectionType() } catch { $typ = $null }
    if (-not $typ -and $Name -is [TypeName]) {
        foreach ($raum in $Namensraeume) {
            $typ = "$raum.$($Name.FullName)" -as [type]
            if ($typ) { break }
        }
    }
    return $typ
}

function Get-Ausdruckstyp($Ausdruck, $Funktion, $Namensraeume, [int]$Tiefe = 0) {
    # Der Typ eines Ausdrucks wie $liste, $raum.Path oder [List[string]]::new(), soweit ihn der Code in der Funktion
    # nennt; nach fünf Schritten Schluss, denn $a = $b.x und $b = $a.y fragen einander ewig
    if ($Tiefe -gt 5) { return $null }
    if ($Ausdruck -is [ConvertExpressionAst]) { return Get-Typ $Ausdruck.Type.TypeName $Namensraeume }
    if ($Ausdruck -is [InvokeMemberExpressionAst]) {
        $was = Get-Konstante $Ausdruck.Member
        if (-not $was) { return $null }
        $basis = if ($Ausdruck.Static) { Get-Typ $Ausdruck.Expression.TypeName $Namensraeume } else { Get-Ausdruckstyp $Ausdruck.Expression $Funktion $Namensraeume ($Tiefe + 1) }
        if ($basis -and $Ausdruck.Static -and $was -eq 'new') { return $basis }
        $zahl = @($Ausdruck.Arguments | Where-Object { $_ }).Count
        $arten = @($(if ($basis) { $basis.GetMethods() | Where-Object { $_.Name -eq $was -and $_.GetParameters().Count -eq $zahl } }) |
                ForEach-Object ReturnType | Select-Object -Unique)
        return $(if ($arten.Count -eq 1) { $arten[0] })
    }
    if ($Ausdruck -is [MemberExpressionAst]) {
        $was = Get-Konstante $Ausdruck.Member
        $basis = if ($was -and -not $Ausdruck.Static) { Get-Ausdruckstyp $Ausdruck.Expression $Funktion $Namensraeume ($Tiefe + 1) }
        $feld = if ($basis) { @($basis.GetProperties() | Where-Object Name -EQ $was) } else { @() }
        return $(if (@($feld).Count) { $feld[0].PropertyType })
    }
    if ($Ausdruck -isnot [VariableExpressionAst]) { return $null }
    $typ = $null
    foreach ($z in $Funktion.FindAll({ param($n) $n -is [AssignmentStatementAst] }, $true)) {
        $links = $z.Left
        if ($links -is [ConvertExpressionAst] -and "$($links.Child)" -eq "$Ausdruck") { $typ = Get-Typ $links.Type.TypeName $Namensraeume }
        if ("$links" -ne "$Ausdruck" -or $z.Right -isnot [CommandExpressionAst] -or "$($z.Right)" -match "\$Ausdruck\b") { continue }
        $neu = Get-Ausdruckstyp $z.Right.Expression $Funktion $Namensraeume ($Tiefe + 1)
        if ($neu) { $typ = $neu }
    }
    return $typ
}

function Get-Lader($Funktionen) {
    # Die Namen der Funktionen, die eine Datei lesen oder schreiben, selbst oder über eine andere
    $lader = [System.Collections.Generic.HashSet[string]]::new()
    $rufe = @{}
    foreach ($n in $Funktionen.Keys) {
        $rufe[$n] = @($Funktionen[$n].koerper.FindAll({ param($k) $k -is [CommandAst] }, $true) | ForEach-Object { "$($_.GetCommandName())".ToLowerInvariant() })
        if (Test-Laedt $Funktionen[$n].koerper $lader) { $null = $lader.Add($n) }
    }
    do {
        $vorher = $lader.Count
        foreach ($n in $rufe.Keys) { if (@($rufe[$n] | Where-Object { $lader.Contains($_) }).Count) { $null = $lader.Add($n) } }
    } while ($lader.Count -gt $vorher)
    return , $lader
}

function Test-Laedt($Knoten, $Lader) {
    # Ob ein Stück Code eine Datei liest oder schreibt: ein Befehl aus $script:Laden, [System.IO.File]:: oder ein Lader
    foreach ($k in $Knoten.FindAll({ param($k) $k -is [CommandAst] -or $k -is [InvokeMemberExpressionAst] }, $true)) {
        if ($k -is [CommandAst]) {
            $n = "$($k.GetCommandName())".ToLowerInvariant()
            if ($n -in $script:Laden -or $Lader.Contains($n)) { return $true }
        } elseif ($k.Static -and "$($k.Expression)" -match '^\[(?:System\.)?(?:IO\.)?File\]$' -and "$($k.Member)" -match '^(?:Read|Write|Append|Open)') { return $true }
    }
    return $false
}

function Test-Laut($Fang, $Versuch) {
    # Ob ein catch den Fehler weitergibt oder jemandem sagt: throw, exit, ein Befehl, [Console], $_ oder ein Merker, den der
    # Code danach liest
    foreach ($k in $Fang.Body.FindAll({ $true }, $true)) {
        if ($k -is [ThrowStatementAst] -or $k -is [ExitStatementAst]) { return $true }
        if ($k -is [CommandAst] -and $k.GetCommandName() -notin 'Out-Null', 'New-Object') { return $true }
        if ($k -is [TypeExpressionAst] -and $k.TypeName.Name -match '(?:^|\.)Console$') { return $true }
        if ($k -is [VariableExpressionAst] -and $k.VariablePath.UserPath -in '_', 'PSItem', 'Error') { return $true }
        if ($k -is [AssignmentStatementAst] -and $k.Left -is [VariableExpressionAst] -and
            "$($k.Right)" -notmatch '^(?:@\(\)|(?:\[\w.\[\]]+\])?@[({]\s*[)}]|\$null|\$false|0|\x27\x27|"")$') {
            $rahmen = $Versuch
            while ($rahmen.Parent -and $rahmen -isnot [FunctionDefinitionAst]) { $rahmen = $rahmen.Parent }
            $name = "$($k.Left)"
            $ab = $Versuch.Extent.EndOffset
            if (@($rahmen.FindAll({ param($n) $n -is [VariableExpressionAst] -and "$n" -eq $name -and $n.Extent.StartOffset -ge $ab }.GetNewClosure(), $true)).Count) { return $true }
        }
    }
    return $false
}

function Get-Wurfstelle($Koerper, $Funktionen) {
    # Die Stellen eines Rumpfs, an denen eine Ausnahme für den Menschen entstehen kann: throw mit ArgumentException (eine
    # falsche Eingabe) oder InvalidOperationException (geht jetzt nicht) und der Aufruf einer Funktion des Projekts; je mit
    # den Typen, die ein try darum fängt. Ein Block, den der Aufruf einer eigenen Funktion mitgibt (Read-Angabe -Wandeln
    # { … }), zählt nicht: Ihn führt sie aus
    foreach ($k in $Koerper.FindAll({ param($k) $k -is [ThrowStatementAst] -or $k -is [CommandAst] }, $true)) {
        $typ = $null
        $satz = ''
        $ruft = ''
        if ($k -is [ThrowStatementAst]) {
            $neu = $k.Find({ param($n) $n -is [InvokeMemberExpressionAst] -and $n.Static -and "$($n.Member)" -eq 'new' }, $true)
            if ($neu -and $neu.Expression -is [TypeExpressionAst]) { $typ = Get-Typ $neu.Expression.TypeName @('System') }
            if (-not $typ -or -not ([System.ArgumentException].IsAssignableFrom($typ) -or [System.InvalidOperationException].IsAssignableFrom($typ))) { continue }
            if ($neu.Arguments) { $satz = "$($neu.Arguments[0])" }
        } else {
            $ruft = "$($k.GetCommandName())".ToLowerInvariant()
            if (-not $ruft -or -not $Funktionen.ContainsKey($ruft)) { continue }
        }
        $gefangen = @()
        $schleifen = @()
        $fremd = $false
        for ($n = $k; $n -ne $Koerper -and $n.Parent; $n = $n.Parent) {
            $um = $n.Parent
            if ($um -is [FunctionDefinitionAst] -or ($n -is [ScriptBlockExpressionAst] -and $um -is [CommandAst] -and
                    $Funktionen.ContainsKey("$($um.GetCommandName())".ToLowerInvariant()))) { $fremd = $true; break }
            if ($um -is [LoopStatementAst]) { $schleifen += $um }
            if ($um -isnot [TryStatementAst] -or $um.Body -ne $n) { continue }
            foreach ($c in $um.CatchClauses) {
                $gefangen += if ($c.CatchTypes.Count) { @($c.CatchTypes | ForEach-Object { Get-Typ $_.TypeName @('System') } | Where-Object { $_ }) } else { [Exception] }
            }
        }
        if (-not $fremd) { @{ stelle = $k; typ = $typ; satz = $satz; ruft = $ruft; gefangen = $gefangen; schleifen = $schleifen } }
    }
}

function Get-Offen($Stelle, $Wurf) {
    # Was an einer Stelle herauskommt und niemand darum fängt: je @{ typ; satz }
    $alle = if ($Stelle.ruft) { @($Wurf[$Stelle.ruft].Values) } else { @($Stelle) }
    foreach ($w in $alle) {
        if (-not @($Stelle.gefangen | Where-Object { $_.IsAssignableFrom($w.typ) }).Count) { @{ typ = $w.typ; satz = $w.satz } }
    }
}

function Get-Fremdes($Auftrag) {
    # Was ein Programm mehr anfasst als den Menschen am Terminal und seine eigenen Dateien: ein Befehl, ein Typ, eine
    # Umgebungsvariable oder ein fester Pfad, je einmal; dazu, was nur in einem echten Fenster geht. Was der Prüfer nicht
    # kennt, zählt dazu
    $baeume = @(foreach ($text in $Auftrag.texte) { $f = $null; $z = $null; [Parser]::ParseInput($text, [ref]$z, [ref]$f) })
    $bekannt = [System.Collections.Generic.HashSet[string]]::new([string[]]$script:Harmlos, [System.StringComparer]::OrdinalIgnoreCase)
    $klassen = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
    foreach ($baum in $baeume) {
        $eigen = Get-Deklaration $baum
        foreach ($n in $eigen.funktionen.Keys) { $null = $bekannt.Add($n) }
        foreach ($n in $eigen.klassen.Keys) { $null = $klassen.Add($n) }
    }
    $alle = foreach ($baum in $baeume) {
        $raeume = @('System') + @($baum.UsingStatements | Where-Object UsingStatementKind -EQ 'Namespace' | ForEach-Object { $_.Name.Value })
        foreach ($k in $baum.FindAll({ $true }, $true)) {
            if ($k -is [CommandAst]) {
                $n = $k.GetCommandName()
                if ($n) {
                    if (-not $bekannt.Contains(($n -replace '^(?:script|global|local|private):', '')) -and "$($k.InvocationOperator)" -ne 'Dot') { $n }
                    if ($n -eq 'New-Object') {
                        $typ = if ("$k" -match '^\S+\s+(?:-TypeName\s+)?[''"]?(?<typ>[\w.]+)') { "$($Matches.typ)" -as [type] }
                        if (-not $typ -or "$($typ.FullName)" -notmatch $script:HarmloseTypen) { "$k" }
                    }
                } elseif ($k.InvocationOperator -eq 'Dot') {
                    if ("$k" -notmatch '\$PSScriptRoot') { "$k" }
                } else {
                    # & $Wandeln: ein Block, den ein Parameter [scriptblock] hereinbringt, steht selbst im Code
                    $was = $k.CommandElements[0]
                    $rahmen = Get-Funktion $k
                    $param = if (-not $rahmen) { @() } elseif ($rahmen.Body.ParamBlock) { @($rahmen.Body.ParamBlock.Parameters) } else { @($rahmen.Parameters | Where-Object { $_ }) }
                    $block = $was -is [ScriptBlockExpressionAst] -or ($was -is [VariableExpressionAst] -and
                        @($param | Where-Object { $_.Name.VariablePath.UserPath -eq $was.VariablePath.UserPath -and $_.StaticType -eq [scriptblock] }).Count)
                    if (-not $block) { "$k" }
                }
            } elseif ($k -is [TypeExpressionAst] -or $k -is [ConvertExpressionAst]) {
                $name = $k -is [ConvertExpressionAst] ? $k.Type.TypeName : $k.TypeName
                $glied = $k.Parent -is [MemberExpressionAst] -and $k.Parent.Expression -eq $k ? "$($k.Parent.Member)" : ''
                foreach ($n in Get-Einfach $name) {
                    if ($n.FullName -eq 'ordered' -or $klassen.Contains($n.FullName)) { continue }
                    $typ = Get-Typ $n $raeume
                    $voll = if ($typ) { "$($typ.FullName)" -replace '`.*$', '' } else { '' }
                    if ($voll -match $script:HarmloseTypen) { continue }
                    if ($voll -eq 'System.Console' -and $glied -in $script:HarmloseKonsole) { continue }
                    if ($voll -eq 'System.Environment' -and $glied -in 'MachineName', 'NewLine', 'TickCount', 'TickCount64', 'UserName') { continue }
                    "[$($n.FullName)]$(if ($glied) { "::$glied" })"
                }
            } elseif ($k -is [VariableExpressionAst]) {
                $n = $k.VariablePath.UserPath
                if (($n -match '^env:(?<name>.+)$' -and $Matches.name -notin $script:HarmloseVariablen) -or $n -in 'PROFILE', 'PSHOME') { "`$$n" }
                if ($n -eq 'Host') {
                    for ($m = $k; $m.Parent -is [MemberExpressionAst] -and $m.Parent.Expression -eq $m; $m = $m.Parent) { }
                    if ("$m" -notmatch '^\$Host\.(?:Current\w*Culture|Name|Version|UI\.Write\w*)\b') { "$m" -replace '\(.*$', '' }
                }
            } elseif (($k -is [StringConstantExpressionAst] -or $k -is [ExpandableStringExpressionAst]) -and
                $k.Value -match '^(?:[A-Za-z]:[\\/]|\\\\|~[\\/]|/(?:dev|etc|home|media|mnt|opt|root|srv|tmp|usr|var)\b|(?:Cert|HK\w+|Registry|WSMan):)') { "$($k.Value)" }
        }
    }
    return @{ fremdes = @($alle | Where-Object { $_ } | ForEach-Object { ($_ -split "`r?`n")[0] } | Select-Object -Unique) }
}

function Get-Einfach($Name) {
    # Die einfachen Namen in einem TypeName: aus List[Konto[]] werden List und Konto
    if ($Name -is [ArrayTypeName]) { return @(Get-Einfach $Name.ElementType) }
    if ($Name -is [GenericTypeName]) { return @(Get-Einfach $Name.TypeName) + @($Name.GenericArguments | ForEach-Object { Get-Einfach $_ }) }
    return @($Name)
}

function Get-Bericht($Auftrag) {
    $fehler = $null
    $token = $null
    $baum = [Parser]::ParseInput($Auftrag.text, [ref]$token, [ref]$fehler)
    $syntax = @(Get-Syntax $fehler $Auftrag.text)
    $befunde = [System.Collections.Generic.List[object]]::new()
    if ($syntax.Count -or $Auftrag['nur'] -eq 'syntax') { return @{ syntax = $syntax; befunde = @() } }
    $melde = {
        param($Stelle, $Regel, $Meldung)
        $befunde.Add(@{ zeile = $Stelle.StartLineNumber; spalte = $Stelle.StartColumnNumber; regel = $Regel; meldung = $Meldung })
    }.GetNewClosure()
    $ordner = "$($Auftrag['ordner'])"

    $eigen = Get-Deklaration $baum
    $funktionen = $eigen.funktionen
    $klassen = $eigen.klassen
    foreach ($text in @($Auftrag['andere'] | Where-Object { $_ })) {
        $f2 = $null
        $t2 = $null
        $andere = Get-Deklaration ([Parser]::ParseInput($text, [ref]$t2, [ref]$f2))
        foreach ($n in $andere.funktionen.Keys) { if (-not $funktionen.ContainsKey($n)) { $funktionen[$n] = $andere.funktionen[$n] } }
        foreach ($n in $andere.klassen.Keys) { if (-not $klassen.ContainsKey($n)) { $klassen[$n] = $andere.klassen[$n] } }
    }
    $raeume = @($baum.UsingStatements | Where-Object UsingStatementKind -EQ 'Namespace' | ForEach-Object { $_.Name.Value })
    $befehle = @($baum.FindAll({ param($k) $k -is [CommandAst] }, $true))
    $fremdeTypen = $false
    foreach ($b in $befehle | Where-Object { $_.GetCommandName() -eq 'Add-Type' }) {
        $text = "$b"
        if ($text -match '-AssemblyName\s+(?<namen>[\w.,\s''"]+)$') {
            foreach ($n in $Matches.namen -split '[,\s''"]+' | Where-Object { $_ }) { try { Add-Type -AssemblyName $n } catch { $fremdeTypen = $true } }
        } else { $fremdeTypen = $true }
    }

    # --- PWSH01, PWSH02: Typen und ihre statischen Mitglieder
    foreach ($k in $baum.FindAll({ param($k) $k -is [TypeExpressionAst] -or $k -is [TypeConstraintAst] -or $k -is [AttributeAst] }, $true)) {
        if ($fremdeTypen) { break }
        if ($k -is [AttributeAst]) {
            if (-not $k.TypeName.GetReflectionAttributeType() -and -not (Get-Typ $k.TypeName $raeume)) {
                & $melde $k.Extent 'PWSH01' "das Attribut [$($k.TypeName.FullName)] gibt es nicht"
            }
            continue
        }
        foreach ($n in Get-Einfach $k.TypeName) {
            if ($n.FullName -eq 'ordered' -or $klassen.ContainsKey($n.FullName.ToLowerInvariant()) -or (Get-Typ $n $raeume)) { continue }
            if ($k.TypeName -is [GenericTypeName] -and (Get-Typ $k.TypeName $raeume)) { continue }
            & $melde $k.Extent 'PWSH01' "den Typ [$($n.FullName)] gibt es nicht, weder in .NET noch im Projekt"
        }
    }
    foreach ($k in $baum.FindAll({ param($k) $k -is [MemberExpressionAst] -and $k.Static }, $true)) {
        $name = Get-Konstante $k.Member
        if (-not $name -or $k.Expression -isnot [TypeExpressionAst]) { continue }
        $kurz = $k.Expression.TypeName.FullName
        $definition = $klassen[$kurz.ToLowerInvariant()]
        if ($definition) {
            if ($name -eq 'new' -or @($definition.Members | Where-Object Name -EQ $name).Count) { continue }
            & $melde $k.Extent 'PWSH02' "[$kurz] hat kein $name; es gibt: $(@($definition.Members | ForEach-Object Name | Select-Object -Unique) -join ', ')"
            continue
        }
        $typ = Get-Typ $k.Expression.TypeName $raeume
        if (-not $typ -or ($name -eq 'new' -and $k -is [InvokeMemberExpressionAst])) { continue }
        if (@($typ.GetMember($name, [System.Reflection.BindingFlags]'Public, Static, FlattenHierarchy, IgnoreCase')).Count) { continue }
        # Ein Mitglied des Typs selbst ([string]::Name liest System.Type)
        if (@([type].GetMember($name, $script:Oeffentlich)).Count) { continue }
        $namen = @($typ.GetMembers([System.Reflection.BindingFlags]'Public, Static, FlattenHierarchy') |
                Where-Object { $_.Name -notmatch '^(?:get_|set_|add_|remove_|op_|value__)' } | ForEach-Object Name)
        $nah = @(Get-Aehnlich $name $namen)
        $rat = if ($nah.Count) { "; es gibt: $($nah -join ', ')" } else { '' }
        & $melde $k.Extent 'PWSH02' "[$kurz] hat kein statisches $name$rat"
    }

    # --- PWSH03 bis PWSH05: Befehle und ihre Schalter
    foreach ($b in $befehle) {
        $name = $b.GetCommandName()
        if (-not $name) { continue }
        $teile = @($b.CommandElements | Select-Object -Skip 1)
        $schalter = @($teile | Where-Object { $_ -is [CommandParameterAst] })
        $klein = ($name -replace '^(?:script|global|local|private):', '').ToLowerInvariant()
        $eigene = $funktionen[$klein]
        if ($eigene) {
            if ($teile.Count -eq 1 -and $teile[0] -is [ParenExpressionAst] -and $teile[0].Extent.StartOffset -eq $b.CommandElements[0].Extent.EndOffset -and
                $teile[0].Pipeline -is [PipelineAst] -and $teile[0].Pipeline.PipelineElements[0] -is [CommandExpressionAst] -and
                $teile[0].Pipeline.PipelineElements[0].Expression -is [ArrayLiteralAst]) {
                & $melde $b.Extent 'PWSH04' "$name(…, …) ist die Form für Methoden, bei einer Funktion wirft PowerShell; Argumente stehen mit Leerzeichen getrennt und ohne Klammern: $name `$a `$b"
                continue
            }
            if ($eigene.offen) { continue }
            $fremd = 0
            foreach ($s in $schalter) {
                $wort = $s.ParameterName.ToLowerInvariant()
                $treffer = @($eigene.schalter.Keys | Where-Object { $_ -eq $wort -or $_.StartsWith($wort) })
                if (-not $treffer.Count -and $wort -notin $script:Gemeinsam) {
                    $gibt = @($eigene.schalter.Values | ForEach-Object { "-$($_.name)" } | Sort-Object -Unique) -join ', '
                    $fremd++
                    & $melde $s.Extent 'PWSH04' "$name kennt -$($s.ParameterName) nicht; es gibt: $(if ($gibt) { $gibt } else { 'keine' })"
                }
            }
            # Werte ohne Schalter: mehr, als die Funktion Parameter hat, gehen still verloren
            $werte = 0
            $genannt = 0
            for ($i = 0; $i -lt $teile.Count; $i++) {
                if ($teile[$i] -isnot [CommandParameterAst]) { $werte++; continue }
                $wort = $teile[$i].ParameterName.ToLowerInvariant()
                $treffer = @($eigene.schalter.Keys | Where-Object { $_ -eq $wort }) + @($eigene.schalter.Keys | Where-Object { $_.StartsWith($wort) })
                if ($treffer.Count) { $genannt++ }
                $ohne = if ($treffer.Count) { $eigene.schalter[$treffer[0]].ohne } else { $wort -in $script:Gemeinsam[0..3] }
                if (-not $ohne -and -not $teile[$i].Argument) { $i++ }
            }
            $verteilt = @($teile | Where-Object { $_ -is [VariableExpressionAst] -and $_.Splatted }).Count
            if (-not $verteilt -and -not $fremd -and $werte -gt 0 -and $werte + $genannt -gt $eigene.anzahl) {
                & $melde $b.Extent 'PWSH04' "$name bekommt $($werte + $genannt) Werte und nimmt nur $($eigene.anzahl)"
            }
            continue
        }
        $befehl = Get-Befehl $name
        if (-not $befehl) {
            if ($name -match '^(?<verb>[A-Za-z]+)-\w+$' -and (Get-Verb -Verb $Matches.verb)) {
                $nah = @(Get-Aehnlich $name (@($funktionen.Values | ForEach-Object { $_.name }) + @(Get-Command -CommandType Cmdlet, Function -Module Microsoft.PowerShell.* | ForEach-Object Name)))
                $rat = if ($nah.Count) { "; ähnlich heißen: $($nah -join ', ')" } else { '' }
                & $melde $b.CommandElements[0].Extent 'PWSH03' "den Befehl $name gibt es weder in PowerShell noch im Projekt$rat"
            }
            continue
        }
        if ($befehl.CommandType -eq 'Alias') {
            $ziel = $befehl.ResolvedCommandName
            & $melde $b.CommandElements[0].Extent 'PWSH05' "$name ist ein Kürzel: schreib $(if ($ziel) { $ziel } else { $befehl.Definition })"
            if (-not $ziel) { continue }
            $befehl = Get-Befehl $ziel
        }
        if (-not $befehl -or $befehl.CommandType -notin 'Cmdlet', 'Function' -or $null -eq $befehl.Parameters) { continue }
        $gebunden = @()
        foreach ($s in $schalter) {
            $wort = $s.ParameterName
            $p = $null
            if ($befehl.Parameters.ContainsKey($wort)) { $p = $befehl.Parameters[$wort] }
            if (-not $p) { $p = $befehl.Parameters.Values | Where-Object { $_.Aliases -contains $wort } | Select-Object -First 1 }
            if (-not $p) {
                $anfang = @($befehl.Parameters.Values | Where-Object { $_.Name -like "$wort*" })
                if ($anfang.Count -ge 1) { $p = $anfang[0] }
            }
            if (-not $p) {
                $nah = @(Get-Aehnlich $wort @($befehl.Parameters.Keys))
                $rat = if ($nah.Count) { "; ähnlich heißen: $(@($nah | ForEach-Object { "-$_" }) -join ', ')" } else { '' }
                & $melde $s.Extent 'PWSH04' "$($befehl.Name) kennt -$wort nicht$rat"
                continue
            }
            $gebunden += $p
        }
        # Die Sätze, in denen jeder Schalter vorkommt, der nicht in allen steht
        $eng = @($gebunden | Where-Object { -not $_.ParameterSets.ContainsKey('__AllParameterSets') })
        $saetze = @($befehl.ParameterSets | ForEach-Object Name | Where-Object {
                $satz = $_
                -not @($eng | Where-Object { -not $_.ParameterSets.ContainsKey($satz) }).Count })
        if ($eng.Count -and -not $saetze.Count) {
            $wege = foreach ($satz in $befehl.ParameterSets) {
                $mit = @($gebunden | Where-Object { $_.ParameterSets.ContainsKey($satz.Name) -or $_.ParameterSets.ContainsKey('__AllParameterSets') } | ForEach-Object { "-$($_.Name)" })
                if ($mit.Count) { $mit -join ' ' }
            }
            $weg = @($wege | Sort-Object -Property @{ Expression = 'Length'; Descending = $true } -Unique) -join ' oder '
            & $melde $b.Extent 'PWSH04' "$($befehl.Name): $(@($gebunden | ForEach-Object { "-$($_.Name)" }) -join ' und ') gehen nicht zusammen; möglich ist $weg"
        }
    }

    # --- PWSH06: Namen, die schon vergeben sind
    foreach ($f in $baum.FindAll({ param($k) $k -is [FunctionDefinitionAst] -and $k.Parent -isnot [FunctionMemberAst] }, $true)) {
        $kurz = $f.Name -replace '^\w+:', ''
        $alias = Get-Command -Name $kurz -CommandType Alias -ErrorAction Ignore | Select-Object -First 1
        if ($alias) { & $melde $f.Extent 'PWSH06' "$kurz ist schon ein Kürzel für $($alias.Definition): Ein Aufruf nähme das Kürzel, nie diese Funktion" }
    }
    $benannt = @($baum.FindAll({ param($k) $k -is [ParameterAst] }, $true) | ForEach-Object Name) +
        @($baum.FindAll({ param($k) $k -is [AssignmentStatementAst] -and "$($k.Operator)" -eq 'Equals' }, $true) | ForEach-Object {
            $links = $_.Left
            while ($links -is [AttributedExpressionAst]) { $links = $links.Child }
            if ($links -is [VariableExpressionAst]) { $links } }) +
        @($baum.FindAll({ param($k) $k -is [ForEachStatementAst] }, $true) | ForEach-Object Variable)
    foreach ($v in $benannt) {
        $kurz = $v.VariablePath.UserPath -replace '^(?:script|global|local|private):', ''
        if ($kurz -ne 'null' -and $kurz -in $script:Belegt -and $v.VariablePath.UserPath -ne 'global:LASTEXITCODE') {
            & $melde $v.Extent 'PWSH06' "`$$kurz gehört PowerShell: nimm einen anderen Namen"
        }
    }
    foreach ($t in $baum.FindAll({ param($k) $k -is [TypeDefinitionAst] -and $k.IsClass }, $true)) {
        $felder = @($t.Members | Where-Object { $_ -is [PropertyMemberAst] } | ForEach-Object { $_.Name.ToLowerInvariant() })
        foreach ($m in $t.Members | Where-Object { $_ -is [FunctionMemberAst] -and $_.Name.ToLowerInvariant() -in $felder }) {
            & $melde $m.Extent 'PWSH06' "$($t.Name) hat schon ein Feld $($m.Name) (groß und klein ist dasselbe): Die Methode $($m.Name)() ruft so niemand; gib dem Feld einen anderen Namen"
        }
    }

    # --- PWSH07: Vergleiche, die etwas anderes tun
    foreach ($k in $baum.FindAll({ param($k) $k -is [BinaryExpressionAst] -and "$($k.Operator)" -in 'Ieq', 'Ine', 'Ceq', 'Cne' }, $true)) {
        if ($k.Right -is [VariableExpressionAst] -and $k.Right.VariablePath.UserPath -eq 'null') {
            & $melde $k.Extent 'PWSH07' "`$null steht links: `$null $($k.ErrorPosition.Text) $($k.Left.Extent.Text); rechts vergleicht PowerShell bei einer Liste jeden Eintrag"
        }
    }
    foreach ($k in $baum.FindAll({ param($k) $k -is [IfStatementAst] -or $k -is [LoopStatementAst] }, $true)) {
        $bedingungen = if ($k -is [IfStatementAst]) { @($k.Clauses | ForEach-Object Item1) } elseif ($k -is [ForEachStatementAst]) { @() } else { @($k.Condition) }
        foreach ($c in $bedingungen | Where-Object { $_ }) {
            if ($c -is [AssignmentStatementAst] -and $c.Right -is [CommandExpressionAst] -and $c.Right.Expression -is [ConstantExpressionAst]) {
                & $melde $c.Extent 'PWSH07' '= weist zu; zum Vergleichen nimm -eq (für Texte -ceq)'
            }
            foreach ($r in $c.FindAll({ param($n) $n -is [FileRedirectionAst] }, $false)) {
                & $melde $r.Extent 'PWSH07' '> und < schreiben und lesen Dateien; zum Vergleichen nimm -gt, -lt, -ge und -le'
            }
        }
    }

    # --- PWSH08: Fehler, die niemand sieht; PWSH09: Text als Code; PWSH10: exit
    foreach ($k in $baum.FindAll({ param($k) $k -is [CatchClauseAst] }, $true)) {
        if (-not $k.Body.Statements.Count) { & $melde $k.Extent 'PWSH08' 'leeres catch: der Fehler verschwindet; wirf ihn weiter oder zeig ihn' }
    }
    # --- PWSH17: ein verschluckter Fehler beim Lesen oder Schreiben. Die Datei, die es noch nicht gibt, ist keiner
    $lader = Get-Lader $funktionen
    $folge = 'sähe der Mensch eine leere Liste, als wären seine Daten weg, und das nächste Speichern überschriebe sie'
    foreach ($v in $baum.FindAll({ param($k) $k -is [TryStatementAst] }, $true)) {
        # Test-Datei sagt mit $true und $false, ob es geht: Das ist eine Antwort
        if ("$((Get-Funktion $v)?.Name)" -like 'Test-*' -or -not (Test-Laedt $v.Body $lader)) { continue }
        foreach ($c in $v.CatchClauses) {
            $arten = @($c.CatchTypes | ForEach-Object { $_.TypeName.Name -replace '^.*\.', '' })
            if ($arten.Count -and -not @($arten | Where-Object { $_ -notin 'ItemNotFoundException', 'FileNotFoundException', 'DirectoryNotFoundException' }).Count) { continue }
            if (-not $c.Body.Statements.Count -or (Test-Laut $c $v)) { continue }
            & $melde $c.Extent 'PWSH17' "catch macht still weiter; lässt sich die Datei nicht lesen oder schreiben, $folge. Lass das catch weg oder wirf den Fehler weiter, src/oberflaeche/ zeigt ihn dem Menschen; ob es die Datei schon gibt, fragst du vorher mit Test-Path"
        }
    }
    foreach ($b in $befehle | Where-Object { "$($_.GetCommandName())".ToLowerInvariant() -in $script:Laden }) {
        $teile = @($b.CommandElements)
        for ($i = 1; $i -lt $teile.Count; $i++) {
            if ($teile[$i] -isnot [CommandParameterAst] -or ($teile[$i].ParameterName -ne 'ea' -and $teile[$i].ParameterName -notmatch '^errora')) { continue }
            $wert = if ($teile[$i].Argument) { $teile[$i].Argument } elseif ($i + 1 -lt $teile.Count) { $teile[$i + 1] }
            if ("$wert" -match 'SilentlyContinue|Ignore') {
                & $melde $teile[$i].Extent 'PWSH17' "-ErrorAction $wert verschluckt den Fehler; lässt sich die Datei nicht lesen oder schreiben, $folge. Lass den Schalter weg; ob es die Datei schon gibt, fragst du vorher mit Test-Path"
            }
        }
    }
    foreach ($z in $baum.FindAll({ param($k) $k -is [AssignmentStatementAst] -and "$($k.Left)" -match '^\$(?:script:|global:)?ErrorActionPreference$' }, $true)) {
        if ("$($z.Right)" -notmatch '^[''"]?Stop[''"]?$') { & $melde $z.Extent 'PWSH17' "$z lässt Fehler durchlaufen: `$ErrorActionPreference bleibt 'Stop'; einen erwarteten Fehler fängst du mit try und catch" }
    }

    # --- PWSH18: ConvertTo-Json; PWSH19: rückwärts zählen; PWSH20: ein Treffer ist keine Liste
    foreach ($b in $befehle | Where-Object { $_.GetCommandName() -eq 'ConvertTo-Json' }) {
        $rohr = $b.Parent
        if ($rohr -is [PipelineAst] -and $rohr.PipelineElements.IndexOf($b) -gt 0) {
            $quelle = $rohr.PipelineElements[0]
            $eins = $quelle -is [CommandExpressionAst] -and ($quelle.Expression -is [HashtableAst] -or $quelle.Expression -is [ConvertExpressionAst] -or
                ($quelle.Expression -is [ArrayLiteralAst] -and $quelle.Expression.Elements.Count -eq 1))
            if (-not $eins) {
                & $melde $b.Extent 'PWSH18' "hinter einem Rohr macht ConvertTo-Json aus einer Liste mit einem Eintrag einen einzelnen Wert und aus einer leeren nichts: schreib ConvertTo-Json -InputObject $(if ("$quelle".Length -le 40) { "$quelle" } else { '…' }) -Depth 10"
                continue
            }
        }
        if (-not @($b.CommandElements | Where-Object { $_ -is [CommandParameterAst] -and 'depth'.StartsWith($_.ParameterName.ToLowerInvariant()) }).Count -and "$b" -notmatch '\s@\w') {
            & $melde $b.Extent 'PWSH18' 'ConvertTo-Json schneidet ohne -Depth nach zwei Ebenen ab: schreib -Depth 10 dazu'
        }
    }
    foreach ($k in $baum.FindAll({ param($k) $k -is [BinaryExpressionAst] -and "$($k.Operator)" -eq 'DotDot' }, $true)) {
        if ("$($k.Right)" -notmatch '(?<was>\$[\w.:]+)\.(?:Count|Length)\s*-\s*\d+') { continue }
        $was = [regex]::Escape($Matches.was)
        $vorher = $k.Parent
        $gefragt = $false
        while ($vorher -and -not $gefragt) {
            if ($vorher -is [IfStatementAst]) { $gefragt = @($vorher.Clauses | Where-Object { "$($_.Item1)" -match $was }).Count -gt 0 }
            if ($vorher -is [LoopStatementAst] -and $vorher.Condition -and $vorher -isnot [ForEachStatementAst]) { $gefragt = $gefragt -or "$($vorher.Condition)" -match $was }
            if ($vorher -is [StatementBlockAst] -or $vorher -is [NamedBlockAst]) {
                foreach ($s in $vorher.Statements) {
                    if ($s.Extent.EndOffset -le $k.Extent.StartOffset -and $s -is [IfStatementAst] -and "$($s.Clauses[0].Item1)" -match $was) { $gefragt = $true }
                }
            }
            if ($vorher -is [FunctionDefinitionAst]) { break }
            $vorher = $vorher.Parent
        }
        if (-not $gefragt) { & $melde $k.Extent 'PWSH19' "$k zählt rückwärts, wenn die Liste zu kurz ist (0..-1 sind 0 und -1): nimm for (`$i = 0; `$i -lt $($Matches.was).Count; `$i++) oder foreach über die Liste selbst" }
    }
    $viele = 'where-object', 'foreach-object', 'sort-object', 'select-object', 'get-childitem', 'group-object', 'get-unique'
    $istViele = {
        param($Rohr)
        if ($Rohr -isnot [PipelineAst]) { return $false }
        $letzter = $Rohr.PipelineElements[$Rohr.PipelineElements.Count - 1]
        if ($letzter -isnot [CommandAst]) { return $false }
        $n = "$($letzter.GetCommandName())".ToLowerInvariant()
        return $n -in $viele -or ($n -eq 'get-content' -and "$letzter" -notmatch '\s-Raw\b')
    }.GetNewClosure()
    foreach ($k in $baum.FindAll({ param($k) ($k -is [MemberExpressionAst] -and "$($k.Member)" -in 'Count', 'Length' -and $k.Expression -is [ParenExpressionAst]) -or ($k -is [IndexExpressionAst] -and $k.Target -is [ParenExpressionAst]) }, $true)) {
        $innen = if ($k -is [IndexExpressionAst]) { $k.Target } else { $k.Expression }
        if (& $istViele $innen.Pipeline) { & $melde $k.Extent 'PWSH20' "bei einem Treffer ist das keine Liste und bei keinem `$null: schreib @$innen statt $innen" }
    }
    foreach ($z in $baum.FindAll({ param($k) $k -is [AssignmentStatementAst] -and "$($k.Operator)" -eq 'Equals' -and $k.Left -is [VariableExpressionAst] }, $true)) {
        if (-not (& $istViele $z.Right)) { continue }
        $rahmen = Get-Funktion $z
        if (-not $rahmen) { $rahmen = $baum }
        $name = "$($z.Left)"
        $nutzt = $rahmen.Find({ param($n) ($n -is [MemberExpressionAst] -and "$($n.Expression)" -eq $name -and "$($n.Member)" -in 'Count', 'Length') -or ($n -is [IndexExpressionAst] -and "$($n.Target)" -eq $name) }.GetNewClosure(), $true)
        if ($nutzt) { & $melde $z.Extent 'PWSH20' "bei einem Treffer ist $name keine Liste und bei keinem `$null, und $nutzt geht dann schief: schreib $name = @(…)" }
    }

    foreach ($b in $befehle | Where-Object { $_.GetCommandName() -in 'Invoke-Expression', 'iex' }) {
        & $melde $b.Extent 'PWSH09' 'Invoke-Expression führt Text als Code aus'
    }
    foreach ($k in $baum.FindAll({ param($k) $k -is [InvokeMemberExpressionAst] -and $k.Static }, $true)) {
        if ("$($k.Expression)" -match '^\[(?:System\.Management\.Automation\.)?ScriptBlock\]$' -and (Get-Konstante $k.Member) -eq 'Create') {
            & $melde $k.Extent 'PWSH09' '[scriptblock]::Create führt Text als Code aus'
        }
    }
    foreach ($k in $baum.FindAll({ param($k) $k -is [ExitStatementAst] }, $true)) {
        $in = $k.Parent
        while ($in -and $in -isnot [FunctionDefinitionAst]) { $in = $in.Parent }
        if ($in) { & $melde $k.Extent 'PWSH10' "exit in $($in.Name) beendet das ganze Programm: wirf eine Ausnahme; exit steht nur im Wächter des Programms" }
    }

    # --- PWSH11: Logik und Daten reden nicht mit dem Menschen
    if ($ordner -in 'logik', 'daten') {
        foreach ($b in $befehle | Where-Object { $_.GetCommandName() -in 'Write-Host', 'Read-Host', 'Clear-Host' }) {
            & $melde $b.Extent 'PWSH11' "$($b.GetCommandName()) gehört nach src/oberflaeche/: Was unter src/$ordner/ liegt, gibt Werte zurück und wirft Ausnahmen"
        }
        foreach ($k in $baum.FindAll({ param($k) $k -is [MemberExpressionAst] -and $k.Static -and "$($k.Expression)" -match '^\[(?:System\.)?Console\]$' }, $true)) {
            & $melde $k.Extent 'PWSH11' "[Console] gehört nach src/oberflaeche/: Was unter src/$ordner/ liegt, gibt Werte zurück und wirft Ausnahmen"
        }
    }

    # --- PWSH26: Was die Logik dem Menschen sagen will, beendet das Menü
    if ($ordner -eq 'oberflaeche') {
        $stellen = @{}
        $wurf = @{}
        $fragt = [System.Collections.Generic.HashSet[string]]::new([string[]]@('read-host'))
        foreach ($n in $funktionen.Keys) {
            $stellen[$n] = @(Get-Wurfstelle $funktionen[$n].koerper $funktionen)
            $wurf[$n] = @{}
            if ("$($funktionen[$n].koerper)" -match '\bRead-Host\b') { $null = $fragt.Add($n) }
        }
        do {
            $neu = $false
            foreach ($n in $stellen.Keys) {
                foreach ($s in $stellen[$n]) {
                    if ($s.ruft -and $fragt.Contains($s.ruft) -and $fragt.Add($n)) { $neu = $true }
                    foreach ($w in Get-Offen $s $wurf) {
                        $wort = "$($w.typ.Name) $($w.satz)"
                        if (-not $wurf[$n].ContainsKey($wort)) { $wurf[$n][$wort] = $w; $neu = $true }
                    }
                }
            }
        } while ($neu)
        foreach ($f in $baum.FindAll({ param($k) $k -is [FunctionDefinitionAst] -and $k.Parent -isnot [FunctionMemberAst] }, $true)) {
            $kurz = ($f.Name -replace '^\w+:', '').ToLowerInvariant()
            # Ruft eine andere Funktion sie, fängt die es
            if (-not $stellen.ContainsKey($kurz) -or @($stellen.Keys | Where-Object { $_ -ne $kurz -and @($stellen[$_] | Where-Object ruft -EQ $kurz).Count }).Count) { continue }
            $offen = @(foreach ($s in $stellen[$kurz]) {
                    $menue = @($s.schleifen | Where-Object { @($_.FindAll({ param($k) $k -is [CommandAst] -and $fragt.Contains("$($k.GetCommandName())".ToLowerInvariant()) }, $true)).Count })
                    $erster = @(Get-Offen $s $wurf)
                    if ($menue.Count -and $erster.Count) { @{ stelle = $s.stelle; wer = "$(if ($s.ruft) { "$($s.stelle.GetCommandName()): " })$($erster[0].typ.Name) $($erster[0].satz)" } }
                })
            if (-not $offen.Count) { continue }
            & $melde $offen[0].stelle.Extent 'PWSH26' "in $($f.Name) fängt niemand, was hier geworfen wird ($(@($offen | ForEach-Object { $_.wer } | Select-Object -Unique) -join '; ')): Das Programm endet dann, statt dem Menschen den Satz zu zeigen und weiterzufragen. In die Schleife gehört um das ganze switch: try { switch … } catch [System.ArgumentException], [System.InvalidOperationException] { Write-Host `$_.Exception.Message -ForegroundColor Red }"
        }
    }

    # --- PWSH12: Zahlen aus Text
    $rat = "nimm [double]::TryParse(`$text, [System.Globalization.NumberStyles]'AllowLeadingSign, AllowDecimalPoint', [cultureinfo]::InvariantCulture, [ref]`$zahl)"
    foreach ($k in $baum.FindAll({ param($k) $k -is [InvokeMemberExpressionAst] -and $k.Static }, $true)) {
        $was = Get-Konstante $k.Member
        if ($was -in 'Parse', 'TryParse' -and $k.Expression -is [TypeExpressionAst] -and $k.Expression.TypeName.FullName.ToLowerInvariant() -in $script:Zahltypen -and
            "$($k.Arguments -join ' ')" -notmatch 'NumberStyles|\$\w*(?:stil|style|art)\w*' -and @($k.Arguments).Count -lt $(if ($was -eq 'Parse') { 3 } else { 4 })) {
            & $melde $k.Extent 'PWSH12' "$($k.Expression)::$was ohne Stil liest `"3,5`" als 35; $rat"
        }
    }
    foreach ($k in $baum.FindAll({ param($k) $k -is [ConvertExpressionAst] }, $true)) {
        $typ = $k.Type.TypeName.FullName.ToLowerInvariant()
        if ($typ -notin ($script:Zahltypen + $script:Ganzzahlen)) { continue }
        $rahmen = Get-Funktion $k
        if (-not $rahmen) { $rahmen = $baum }
        # [int]$zahl = Read-Host … wandelt beim Zuweisen um
        $wert = if ($k.Parent -is [AssignmentStatementAst] -and $k.Parent.Left -eq $k) { $k.Parent.Right } else { $k.Child }
        $text = Get-Textquelle $wert $rahmen
        if (-not $text -or (Test-Geprueft $text $rahmen)) { continue }
        $satz = if ($typ -in $script:Zahltypen) { "macht aus `"3,5`" 35 und aus `"`" 0; $rat" } else { "macht aus `"`" 0, aus `"2.5`" 2 und aus `"2,5`" 25; nimm [$typ]::TryParse(`$text, [ref]`$zahl)" }
        & $melde $k.Extent 'PWSH12' "$(if ($wert -eq $k.Child) { $k } else { $k.Parent }) $satz"
    }
    foreach ($b in $befehle) {
        $eigene = $funktionen[("$($b.GetCommandName())" -replace '^(?:script|global|local|private):', '').ToLowerInvariant()]
        if (-not $eigene -or $eigene.offen) { continue }
        $rahmen = Get-Funktion $b
        if (-not $rahmen) { $rahmen = $baum }
        foreach ($w in Get-Werte $b $eigene) {
            $typ = "$($w.schalter.typ)".ToLowerInvariant()
            $ganz = $typ -in 'int', 'long', 'system.int32', 'system.int64'
            if (-not $ganz -and $typ -notin $script:Zahltypen) { continue }
            $text = Get-Textquelle $w.wert $rahmen
            if (-not $text -or (Test-Geprueft $text $rahmen)) { continue }
            $satz = if ($ganz) { "aus `"`" 0, aus `"2.5`" 2 und aus `"2,5`" 25; prüf den Text vorher mit [int]::TryParse(`$text, [ref]`$zahl)" } else { "aus `"3,5`" 35 und aus `"`" 0; prüf den Text vorher: $rat" }
            & $melde $w.wert.Extent 'PWSH12' "$($eigene.name) nimmt -$($w.schalter.name) als Zahl, und $text ist Text: PowerShell macht daraus ohne Fehler $satz"
        }
    }

    # --- PWSH22: Text, den ein Vergleich als Muster liest
    foreach ($k in $baum.FindAll({ param($k) $k -is [BinaryExpressionAst] -and "$($k.Operator)" -match '^[IC](?:split|replace|(?:not)?match)$' }, $true)) {
        $rechts = if ($k.Right -is [ArrayLiteralAst]) { $k.Right.Elements[0] } else { $k.Right }
        $wort = $k.ErrorPosition.Text
        $fest = Get-Konstante $rechts
        if ($fest -in '.', '|', '*', '+', '?', '$', '^', '(', ')', '[', '\' -and "$($k.Operator)" -match 'split|replace') {
            & $melde $k.Extent 'PWSH22' "$wort liest $rechts als Muster, nicht als das Zeichen: schreib $wort '\$fest'$(if ($wort -match 'split') { " oder `$text.Split('$fest')" })"
            continue
        }
        $rahmen = Get-Funktion $k
        if (-not $rahmen) { $rahmen = $baum }
        $teile = if ($rechts -is [ExpandableStringExpressionAst]) { @($rechts.NestedExpressions) } else { @($rechts) }
        foreach ($t in $teile) {
            $text = if ("$t" -notmatch '(?i)muster|regex|pattern|ausdruck') { Get-Textquelle $t $rahmen }
            if (-not $text) { continue }
            & $melde $k.Extent 'PWSH22' "$wort liest $text als Muster: Ein Punkt, ein + oder eine Klammer im Text heißt dort etwas anderes; schreib [regex]::Escape($text)$(if ($wort -match 'match') { ' oder $…' + ".Contains($text)" })"
            break
        }
    }

    # --- PWSH13: Werte, die ungewollt in der Rückgabe landen
    foreach ($k in $baum.FindAll({ param($k) $k -is [InvokeMemberExpressionAst] -and -not $k.Static }, $true)) {
        $f = Get-Funktion $k
        $was = Get-Konstante $k.Member
        if (-not $f -or -not $was -or $k.Parent -isnot [CommandExpressionAst] -or -not (Test-Rueckgabe $k.Parent.Parent)) { continue }
        # Einen Wert, den eine Methode erst baut ($text.Trim().ToUpper()), gibt die Funktion mit Absicht zurück
        $basis = $k.Expression
        while ($basis -is [MemberExpressionAst] -and $basis -isnot [InvokeMemberExpressionAst]) { $basis = $basis.Expression }
        if ($basis -isnot [VariableExpressionAst]) { continue }
        $typ = Get-Ausdruckstyp $k.Expression $f $raeume
        if (-not $typ) { continue }
        $zahl = @($k.Arguments | Where-Object { $_ }).Count
        $passend = @($typ.GetMethods() | Where-Object { $_.Name -eq $was -and $_.GetParameters().Count -eq $zahl })
        if ($passend.Count -and -not @($passend | Where-Object { $_.ReturnType -eq [void] }).Count) {
            & $melde $k.Extent 'PWSH13' "$k gibt einen Wert zurück, und der landet in der Rückgabe von $($f.Name): schreib `$null = $k"
        }
    }
    foreach ($b in $befehle | Where-Object { $_.GetCommandName() -in 'New-Item', 'mkdir', 'md' }) {
        $f = Get-Funktion $b
        if (-not $f -or -not (Test-Rueckgabe $b.Parent)) { continue }
        # Eine Funktion, die nur das tut, gibt den Ordner mit Absicht zurück
        if ($b.Parent.Parent -is [NamedBlockAst] -and $b.Parent.Parent.Statements.Count -eq 1) { continue }
        & $melde $b.Extent 'PWSH13' "$($b.GetCommandName()) gibt den Ordner oder die Datei zurück, und das landet in der Rückgabe von $($f.Name): schreib `$null = New-Item …"
    }

    # --- PWSH21: Anführungszeichen wie im Druck beenden den Text, und wo nichts dazwischenkommt, verschwinden sie still
    $gemeldet = [System.Collections.Generic.HashSet[int]]::new()
    foreach ($k in $baum.FindAll({ param($k) $k -is [StringConstantExpressionAst] -or $k -is [ExpandableStringExpressionAst] }, $true)) {
        if ("$k" -match "^[$script:Typografisch]|[$script:Typografisch]$" -and "$k" -notmatch '^@' -and $gemeldet.Add($k.Extent.StartLineNumber)) {
            & $melde $k.Extent 'PWSH21' "Anführungszeichen wie im Druck (`u{201e} `u{201c} `u{201d} `u{201a} `u{2018} `u{2019}) beenden in PowerShell den Text und verschwinden: schreib `` davor"
        }
    }

    # --- PWSH24: Ein Tag trägt keine Uhrzeit, sonst liegt heute schon zurück
    $jetzt = '^[(\s]*(?:Get-Date|\[(?:System\.)?DateTime\]::Now)[)\s]*$'
    $tage = [System.Collections.Generic.List[object]]::new()
    foreach ($k in $baum.FindAll({ param($k) $k -is [ParameterAst] -or $k -is [AssignmentStatementAst] }, $true)) {
        if ($k -is [ParameterAst]) { $tage.Add(@($k.Name.VariablePath.UserPath, $k.DefaultValue)) }
        else {
            $links = $k.Left -is [ConvertExpressionAst] ? $k.Left.Child : $k.Left
            if ($links -is [VariableExpressionAst]) { $tage.Add(@($links.VariablePath.UserPath, $k.Right)) }
        }
    }
    foreach ($b in $befehle) {
        for ($i = 1; $i -lt $b.CommandElements.Count - 1; $i++) {
            $k = $b.CommandElements[$i]
            if ($k -is [CommandParameterAst] -and -not $k.Argument) { $tage.Add(@($k.ParameterName, $b.CommandElements[$i + 1])) }
        }
    }
    foreach ($t in $tage) {
        if ($t[0] -match '(?:Heute|Tag|Datum)$' -and $t[1] -and "$($t[1])" -match $jetzt) {
            & $melde $t[1].Extent 'PWSH24' "$($t[0]) trägt so auch die Uhrzeit, und ein Tag von heute liegt schon zurück: schreib (Get-Date).Date; brauchst du die Uhrzeit, nenn es Jetzt"
        }
    }

    # --- PWSH25: Den Doppelpunkt hinter der Frage setzt Read-Host selbst
    foreach ($b in $befehle | Where-Object { $_.GetCommandName() -eq 'Read-Host' }) {
        foreach ($k in $b.CommandElements | Select-Object -Skip 1) {
            if (($k -is [StringConstantExpressionAst] -or $k -is [ExpandableStringExpressionAst]) -and $k.Value -match ':\s*$') {
                & $melde $k.Extent 'PWSH25' 'Read-Host setzt den Doppelpunkt hinter die Frage selbst, sonst stehen zwei da: schreib die Frage ohne ihn'
            }
        }
    }

    # --- PWSH14: ein Fragezeichen im Namen; PWSH15: Laden; PWSH16: der Kopf
    foreach ($k in $baum.FindAll({ param($k) $k -is [VariableExpressionAst] -and $k.VariablePath.UserPath -match '^\w+\?$' -and "$k" -notmatch '^\$\{' }, $true)) {
        $kurz = $k.VariablePath.UserPath.TrimEnd('?')
        & $melde $k.Extent 'PWSH14' "PowerShell liest `$$kurz`? als Variable mit Fragezeichen, und die ist leer: schreib `${$kurz}?"
    }
    foreach ($b in $befehle | Where-Object { "$($_.InvocationOperator)" -eq 'Dot' }) {
        if ("$b" -notmatch '\$PSScriptRoot' -and "$b" -match '\.ps1') {
            & $melde $b.Extent 'PWSH15' "$b lädt ab dem Ordner, in dem der Mensch gerade steht: schreib . `"`$PSScriptRoot/…`""
        }
    }
    $streng = @($befehle | Where-Object { $_.GetCommandName() -eq 'Set-StrictMode' }).Count
    $stopp = $Auftrag.text -match '(?im)^\s*\$ErrorActionPreference\s*=\s*[''"]Stop[''"]'
    if ($Auftrag['kopf'] -and -not ($streng -and $stopp)) {
        $befunde.Add(@{ zeile = 1; spalte = 1; regel = 'PWSH16'; meldung = "oben fehlt Set-StrictMode -Version Latest und `$ErrorActionPreference = 'Stop'" })
    }
    return @{ syntax = $syntax; befunde = @($befunde | Sort-Object { $_.zeile }, { $_.spalte }, { $_.regel }) }
}

function Get-Antwort($Auftrag) {
    if ($Auftrag.art -eq 'befehle') {
        return @{ befehle = @(Get-Command -CommandType Cmdlet, Function, Alias -Module Microsoft.PowerShell.* | ForEach-Object Name | Sort-Object -Unique) }
    }
    if ($Auftrag.art -eq 'fremdes') { return Get-Fremdes $Auftrag }
    return Get-Bericht $Auftrag
}

trap {
    [Console]::Error.WriteLine("$($_.Exception.Message) bei $($_.ScriptStackTrace -replace '\s+', ' ')")
    exit 1
}
$ein = [System.IO.StreamReader]::new([Console]::OpenStandardInput(), [System.Text.UTF8Encoding]::new($false))
$auftrag = ConvertFrom-Json -InputObject $ein.ReadToEnd() -AsHashtable -NoEnumerate
$antwort = if ($auftrag -is [array]) { , @($auftrag | ForEach-Object { Get-Antwort $_ }) } else { Get-Antwort $auftrag }
$aus = [System.IO.StreamWriter]::new([Console]::OpenStandardOutput(), [System.Text.UTF8Encoding]::new($false))
$aus.Write((ConvertTo-Json -InputObject $antwort -Depth 6 -Compress))
$aus.Flush()
