# Bahn: pwsh | Gegenstueck: keines (gehoert zu Programmen in PowerShell, auf beiden Bahnen)
# Die Hälfte der Brücke in PowerShell (vom T.E.A.M.-Kit, Kit-BL-387, Welle S110); die andere ist pwshbruecke.py. Nicht
# von Hand ändern: Ein Update des Kits legt sie neu ab.
#
# Aufruf: pwsh -NoProfile -NonInteractive -File pwshbruecke.ps1 <Port>, ein Wort auf der Standardeingabe. Sie verbindet
# sich mit dem Testlauf auf diesem Rechner, nennt das Wort und nimmt je Zeile einen Auftrag (JSON), bis er die Verbindung
# schließt. Jeder Auftrag läuft in einem eigenen Runspace: Nichts bleibt von einem zum nächsten.
param([int]$Port)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

# Was im Runspace des Auftrags anders ist als im Terminal: Read-Host nimmt die nächste Antwort des Tests, was im Fenster
# stünde, geht nach [Console]::Out und von dort zum Test, Start-Sleep wartet nicht, Clear-Host löscht nichts.
$script:Vorspann = @'
function global:Read-Host {
    param([Parameter(Position = 0, ValueFromRemainingArguments)][object[]]$Prompt, [switch]$AsSecureString, [switch]$MaskInput)
    $frage = "$($Prompt -join ' ')"
    if ($frage) { [Console]::Out.Write("${frage}: ") }
    if (-not $global:__Bruecke.eingabe.Count) {
        if ($global:__Bruecke.leer) { exit }  # Ein Menü, das den Fehler fing und weiterfragt, liefe sonst ewig
        $global:__Bruecke.leer = "Der Code fragt noch einmal ($(if ($frage) { $frage } else { 'ohne Text' })), aber eingabe hat keine Antwort mehr."
        $global:__Bruecke.schluss = $global:__Bruecke.aus.ToString().Length  # was der Code danach mit dem Fehler tut, sieht kein Mensch
        throw [System.InvalidOperationException]::new($global:__Bruecke.leer)
    }
    $antwort = $global:__Bruecke.eingabe.Dequeue()
    $global:__Bruecke.stellen.Add($global:__Bruecke.aus.ToString().Length)
    [Console]::Out.WriteLine($antwort)
    if ($AsSecureString) { return ConvertTo-SecureString $antwort -AsPlainText -Force }
    return $antwort
}
function global:Write-Host {
    param([Parameter(Position = 0, ValueFromPipeline, ValueFromRemainingArguments)][Alias('Msg', 'Message')][object]$Object,
        [switch]$NoNewline, [object]$Separator = ' ', $ForegroundColor, $BackgroundColor)
    process {
        $text = if ($Object -is [System.Collections.IEnumerable] -and $Object -isnot [string]) { @($Object | ForEach-Object { "$_" }) -join $Separator } else { "$Object" }
        [Console]::Out.Write($text)
        if (-not $NoNewline) { [Console]::Out.WriteLine() }
        if ($null -ne $ForegroundColor) { $global:__Bruecke.farben.Add(@("$ForegroundColor", "$text$(if (-not $NoNewline) { "`n" })")) }
    }
}
function global:Write-Warning { param([Parameter(Position = 0, ValueFromPipeline)][string]$Message) process { [Console]::Out.WriteLine("WARNING: $Message") } }
function global:Out-Host { param([Parameter(ValueFromPipeline)]$InputObject, [switch]$Paging) begin { $a = [System.Collections.Generic.List[object]]::new() } process { $a.Add($InputObject) } end { [Console]::Out.Write(($a | Out-String)) } }
function global:Clear-Host { }
function global:Start-Sleep { param([Parameter(Position = 0)][double]$Seconds, [int]$Milliseconds, [timespan]$Duration) }
'@
# Der Auftrag selbst: laden, rufen, die Werte sammeln. fertig fehlt, wenn ein exit den Lauf beendet, und in fehlt steht,
# welche Funktionen die Datei hat, wenn die gerufene nicht darunter ist. Ohne eine Funktion läuft die Datei selbst, wie der
# Mensch sie startet; was sie zurückgibt, steht dann im Fenster.
$script:Aufruf = @'
if (-not $global:__Bruecke.funktion) {
    $global:__Bruecke.schritt = 'rufen'
    $__werte = $global:__Bruecke.werte
    $__schalter = $global:__Bruecke.schalter
    & $global:__Bruecke.datei @__werte @__schalter | Out-String -Stream -Width 200 | ForEach-Object { [Console]::Out.WriteLine($_) }
    $global:__Bruecke.code = [int](Get-Variable -Name LASTEXITCODE -Scope Global -ValueOnly -ErrorAction Ignore)
    $global:__Bruecke.fertig = $true
    return
}
$global:__Bruecke.laden = @(. $global:__Bruecke.datei)
if (-not (Get-Command -Name $global:__Bruecke.funktion -CommandType Function, Filter -ErrorAction Ignore)) {
    $global:__Bruecke.fehlt = @(Get-ChildItem -Path function: | Where-Object { $_.ScriptBlock.File -eq $global:__Bruecke.datei } | ForEach-Object Name)
    return
}
$global:__Bruecke.schritt = 'rufen'
$__werte = $global:__Bruecke.werte
$__schalter = $global:__Bruecke.schalter
if ($null -ne $global:__Bruecke.rohr) { $global:__Bruecke.wert = @($global:__Bruecke.rohr | & $global:__Bruecke.funktion @__werte @__schalter) } else { $global:__Bruecke.wert = @(& $global:__Bruecke.funktion @__werte @__schalter) }
$global:__Bruecke.fertig = $true
'@

function ConvertFrom-Auftrag($Wert) {
    # Ein Wert aus JSON für PowerShell: {"$zahl": "NaN"}, {"$datum": …}, {"$text": […]} und {"$objekt": {…}} aufgelöst,
    # Listen als Array
    if ($Wert -is [System.Collections.IDictionary]) {
        if ($Wert.Count -eq 1 -and $Wert.Contains('$zahl')) {
            return @{ NaN = [double]::NaN; INF = [double]::PositiveInfinity; '-INF' = [double]::NegativeInfinity }[$Wert['$zahl']]
        }
        if ($Wert.Count -eq 1 -and $Wert.Contains('$datum')) { return [datetime]$Wert['$datum'] }
        if ($Wert.Count -eq 1 -and $Wert.Contains('$text')) { return -join $Wert['$text'] }
        if ($Wert.Count -eq 1 -and $Wert.Contains('$objekt')) {
            $felder = [ordered]@{}
            foreach ($k in $Wert['$objekt'].Keys) { $felder[$k] = ConvertFrom-Auftrag $Wert['$objekt'][$k] }
            return [pscustomobject]$felder
        }
        $neu = @{}
        foreach ($k in $Wert.Keys) { $neu[$k] = ConvertFrom-Auftrag $Wert[$k] }
        return $neu
    }
    if ($Wert -is [System.Collections.IList]) {
        $neu = [object[]]::new($Wert.Count)
        for ($i = 0; $i -lt $Wert.Count; $i++) { $neu[$i] = ConvertFrom-Auftrag $Wert[$i] }
        return , $neu
    }
    if ($Wert -is [long] -and $Wert -ge [int]::MinValue -and $Wert -le [int]::MaxValue) { return [int]$Wert }
    return $Wert
}

function ConvertTo-Antwort($Wert, [int]$Tiefe = 0) {
    # Ein Wert aus dem Code des Projekts für JSON (siehe pwshbruecke.py)
    if ($null -eq $Wert) { return $null }
    if ($Tiefe -gt 40) { throw [System.NotSupportedException]::new('Das Ergebnis ist zu tief verschachtelt oder enthält sich selbst.') }
    $roh = $Wert  # nicht mit if als Ausdruck: Der packte eine Liste mit einem Eintrag aus
    if ($Wert -is [psobject]) { $roh = $Wert.PSObject.BaseObject }
    if ($roh -is [string] -or $roh -is [bool] -or $roh -is [int] -or $roh -is [long] -or $roh -is [decimal]) { return $roh }
    if ($roh -is [double] -or $roh -is [single]) {
        if ([double]::IsNaN($roh)) { return @{ '$zahl' = 'NaN' } }
        if ([double]::IsInfinity($roh)) { return @{ '$zahl' = $(if ($roh -gt 0) { 'INF' } else { '-INF' }) } }
        return [double]$roh
    }
    if ($roh -is [enum]) { return "$roh" }
    if ($roh -is [char] -or $roh -is [guid] -or $roh -is [version] -or $roh -is [timespan] -or $roh -is [uri]) { return "$roh" }
    if ($roh -is [datetime]) { return $roh.ToString('yyyy-MM-ddTHH:mm:ss', [cultureinfo]::InvariantCulture) }
    if ($roh -is [System.DateOnly]) { return $roh.ToString('yyyy-MM-dd', [cultureinfo]::InvariantCulture) }
    if ($roh -is [System.TimeOnly]) { return $roh.ToString('HH:mm:ss', [cultureinfo]::InvariantCulture) }
    if ($roh -is [System.Management.Automation.SwitchParameter]) { return [bool]$roh }
    if ($roh -is [bigint]) { return @{ '$ganz' = "$roh" } }
    if ($roh -is [System.ValueType] -and $roh.GetType().IsPrimitive) { return [long]$roh }
    if ($roh -is [scriptblock]) { return '<skriptblock>' }
    if ($roh -is [System.IO.FileSystemInfo]) { return $roh.FullName }
    if ($roh -is [System.Collections.IDictionary]) {
        $neu = [ordered]@{}
        foreach ($k in $roh.Keys) { $neu["$k"] = ConvertTo-Antwort $roh[$k] ($Tiefe + 1) }
        return $neu
    }
    if ($roh -is [System.Collections.IEnumerable]) {
        $neu = [System.Collections.Generic.List[object]]::new()
        foreach ($w in $roh) { $neu.Add((ConvertTo-Antwort $w ($Tiefe + 1))) }
        return , $neu.ToArray()
    }
    $felder = [ordered]@{}
    foreach ($p in $Wert.PSObject.Properties) {
        if ($p.MemberType -notin 'NoteProperty', 'Property', 'ScriptProperty', 'AliasProperty') { continue }
        $felder[$p.Name] = ConvertTo-Antwort $p.Value ($Tiefe + 1)
    }
    return $felder
}

function Get-Fehler($Satz, [string]$Wurzel) {
    # klasse, meldung, datei und zeile eines Fehlers; die Hülle, in der .NET-Methoden ihn liefern, fällt weg
    $e = if ($Satz -is [System.Management.Automation.ErrorRecord]) { $Satz.Exception } else { $Satz }
    $stelle = if ($Satz -is [System.Management.Automation.ErrorRecord]) { $Satz } elseif ($e.PSObject.Properties['ErrorRecord']) { $e.ErrorRecord } else { $null }
    while ($true) {
        if ($e -is [System.Management.Automation.ActionPreferenceStopException] -and $e.ErrorRecord) { $e = $e.ErrorRecord.Exception; continue }
        # Die Hüllen von PowerShell um eine Ausnahme von .NET: eine Methode, ein Cmdlet, ein throw im Code
        if ($e -is [System.Management.Automation.RuntimeException] -and $e -isnot [System.Management.Automation.ParseException] -and
            $e.InnerException -and $e.InnerException.GetType().Name -ne 'ParentContainsErrorRecordException') { $e = $e.InnerException; continue }
        break
    }
    $datei = ''
    $zeile = 0
    $meldung = $e.Message
    $stellen = @()
    if ($e -is [System.Management.Automation.ParseException] -and $e.Errors) {
        $datei = "$($e.Errors[0].Extent.File)"
        $zeile = $e.Errors[0].Extent.StartLineNumber
        $meldung = $e.Errors[0].Message
    } elseif ($stelle) {
        if ($stelle.InvocationInfo) {
            $datei = "$($stelle.InvocationInfo.ScriptName)"
            $zeile = $stelle.InvocationInfo.ScriptLineNumber
        }
        $stellen = @(@(foreach ($z in "$($stelle.ScriptStackTrace)" -split "`r?`n") {
                if ($z -match '^at .*?, (?<datei>.+): line (?<zeile>\d+)$' -and $Matches.datei.StartsWith($Wurzel, 'OrdinalIgnoreCase')) {
                    "$([System.IO.Path]::GetRelativePath($Wurzel, $Matches.datei).Replace('\', '/')):$($Matches.zeile)"
                }
            }) | Select-Object -First 12)
    }
    return @{ klasse = $e.GetType().Name; meldung = $meldung; datei = $datei; zeile = $zeile; stellen = $stellen }
}

function Set-Umgebung($Soll) {
    # Die Umgebungsvariablen des Tests, in diesem Prozess
    $ist = [System.Environment]::GetEnvironmentVariables()
    foreach ($n in @($ist.Keys)) {
        if (-not $Soll.Contains($n) -and $n -notin 'NO_COLOR', 'POWERSHELL_TELEMETRY_OPTOUT', 'POWERSHELL_UPDATECHECK', 'PSModulePath') { [System.Environment]::SetEnvironmentVariable($n, [NullString]::Value) }  # $null legte sie leer an
    }
    foreach ($n in $Soll.Keys) {
        $wert = if ($Soll[$n] -is [string]) { $Soll[$n] } else { ConvertFrom-Auftrag $Soll[$n] }
        if ("$($ist[$n])" -cne $wert -and $n -ne 'PSModulePath') { [System.Environment]::SetEnvironmentVariable($n, $wert) }
    }
}

function Invoke-Auftrag($Auftrag) {
    $stand = @{
        datei = $Auftrag.datei; funktion = $Auftrag.funktion; werte = @(); schalter = @{}; rohr = $null; laden = @(); wert = @()
        fertig = $false; schritt = 'laden'; leer = ''; schluss = 0; code = 0; fehlt = $null; eingabe = [System.Collections.Generic.Queue[string]]::new([string[]](ConvertFrom-Auftrag $Auftrag.eingabe))
        farben = [System.Collections.Generic.List[object]]::new(); stellen = [System.Collections.Generic.List[int]]::new()
    }
    $werte = ConvertFrom-Auftrag $Auftrag.werte
    if ($null -ne $werte) { $stand.werte = $werte }
    foreach ($n in $Auftrag.schalter.Keys) { $stand.schalter[$n] = ConvertFrom-Auftrag $Auftrag.schalter[$n] }
    if ($null -ne $Auftrag.rohr) { $stand.rohr = ConvertFrom-Auftrag $Auftrag.rohr }
    Set-Umgebung $Auftrag.umgebung
    [System.Environment]::CurrentDirectory = $Auftrag.ordner
    $aus = [System.IO.StringWriter]::new()
    $aus.NewLine = "`n"
    $stand.aus = $aus
    $alt = [Console]::Out, [Console]::Error, [Console]::In
    [Console]::SetOut($aus)
    [Console]::SetError($aus)
    [Console]::SetIn([System.IO.TextReader]::Null)
    [cultureinfo]::CurrentCulture = $script:Deutsch  # der Runspace übernimmt sie
    $raum = [runspacefactory]::CreateRunspace([initialsessionstate]::CreateDefault2())
    $lauf = [powershell]::Create()
    $fehler = $null
    try {
        $raum.Open()
        $null = $raum.SessionStateProxy.Path.SetLocation($Auftrag.ordner)
        $raum.SessionStateProxy.SetVariable('__Bruecke', $stand)
        $lauf.Runspace = $raum
        # Ein Skript, nicht zwei mit AddStatement: Sonst käme eine Ausnahme nur als Meldung an, ohne ihre Art
        $null = $lauf.AddScript("$script:Vorspann`n$script:Aufruf", $false)
        try { $null = $lauf.Invoke() } catch { $fehler = Get-Fehler $_.Exception.InnerException $Auftrag.wurzel }
        if (-not $fehler -and $lauf.Streams.Error.Count) { $fehler = Get-Fehler $lauf.Streams.Error[0] $Auftrag.wurzel }
        $text = if ($stand.leer) { $aus.ToString().Substring(0, $stand.schluss) } else { $aus.ToString() }
        $ab = @(0) + $stand.stellen.ToArray() + @($text.Length)
        $antwort = @{
            ausgabe = $text; offen = @($stand.eingabe.ToArray()); farben = $stand.farben.ToArray(); code = $stand.code
            teile = @(for ($i = 1; $i -lt $ab.Count; $i++) { $text.Substring($ab[$i - 1], $ab[$i] - $ab[$i - 1]) })
        }
        # Auch wenn der Code den Fehler fing: Er fragte öfter, als eingabe Antworten hat
        if ($stand.leer) {
            if (-not $fehler) { $fehler = @{ datei = ''; zeile = 0; stellen = @() } }
            $fehler.klasse = 'InvalidOperationException'
            $fehler.meldung = $stand.leer
        }
        if ($fehler) {
            if ($stand.schritt -eq 'laden' -and $fehler.klasse -eq 'CommandNotFoundException') { $fehler.meldung = "beim Laden: $($fehler.meldung)" }
            $antwort.fehler = $fehler
        } elseif ($null -ne $stand.fehlt) {
            $rel = [System.IO.Path]::GetRelativePath($Auftrag.wurzel, $Auftrag.datei).Replace('\', '/')
            $antwort.fehler = @{ klasse = 'FunktionFehlt'; meldung = "$rel hat keine Funktion $($Auftrag.funktion); es gibt dort: $(if ($stand.fehlt.Count) { $stand.fehlt -join ', ' } else { 'keine' })" }
        } elseif (-not $stand.fertig) {
            $wo = if ($stand.schritt -eq 'laden') { 'beim Laden der Datei' } else { "in $($Auftrag.funktion)" }
            $antwort.fehler = @{ klasse = 'Exit'; meldung = "exit beendete den Lauf $wo; wirf eine Ausnahme, exit steht nur im Wächter des Programms" }
        } elseif (@($stand.laden).Count) {
            $antwort.fehler = @{ klasse = 'AusgabeBeimLaden'; meldung = "Die Datei gibt beim Laden etwas aus ($(@($stand.laden)[0])); was ein Programm tut, steht im Wächter if (`$MyInvocation.InvocationName -ne '.') {" }
        } else {
            $antwort.wert = @(foreach ($w in $stand.wert) { , (ConvertTo-Antwort $w) })
        }
        return $antwort
    } catch [System.NotSupportedException] {
        return @{ fehler = @{ klasse = 'Ergebnis'; meldung = $_.Exception.Message } }
    } finally {
        $lauf.Dispose()
        $raum.Dispose()
        [Console]::SetOut($alt[0])
        [Console]::SetError($alt[1])
        [Console]::SetIn($alt[2])
    }
}

function Start-Programm($Auftrag) {
    # Das ganze Programm als eigener Prozess an der Konsole dieser Brücke (ohne Fenster). Sie steht auf UTF-8: Sonst käme
    # unter Windows ein „ oder ∧, das der Mensch im Terminal richtig sieht, im Rohr als ? an
    $start = [System.Diagnostics.ProcessStartInfo]::new($Auftrag.pwsh)
    foreach ($a in @('-NoLogo', '-NoProfile', '-File', $Auftrag.datei) + (ConvertFrom-Auftrag $Auftrag.werte)) { $start.ArgumentList.Add("$a") }
    Set-Umgebung $Auftrag.umgebung
    $start.WorkingDirectory = $Auftrag.ordner
    $start.RedirectStandardInput = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $start.StandardInputEncoding = $script:OhneBom
    $start.StandardOutputEncoding = $script:OhneBom
    $start.StandardErrorEncoding = $script:OhneBom
    $lauf = [System.Diagnostics.Process]::Start($start)
    try {
        $aus = $lauf.StandardOutput.ReadToEndAsync()
        $fehler = $lauf.StandardError.ReadToEndAsync()
        try {
            $lauf.StandardInput.Write([string](ConvertFrom-Auftrag $Auftrag.eingabe))
            $lauf.StandardInput.Close()
        } catch [System.IO.IOException] {
            $null = $lauf.WaitForExit(1000)  # Das Programm endete, bevor es alles las; sein Code sagt mehr
        }
        if (-not $lauf.WaitForExit([int]$Auftrag.frist * 1000)) {
            $lauf.Kill($true)
            return @{ frist = $true }
        }
        $lauf.WaitForExit()  # wartet, bis auch die Ausgaben ganz da sind
        return @{ code = $lauf.ExitCode; ausgabe = $aus.GetAwaiter().GetResult(); fehlerausgabe = $fehler.GetAwaiter().GetResult() }
    } finally {
        $lauf.Dispose()
    }
}

$wort = [Console]::In.ReadLine()
$script:OhneBom = [System.Text.UTF8Encoding]::new($false)
try {
    [Console]::OutputEncoding = $script:OhneBom
    [Console]::InputEncoding = $script:OhneBom
} catch [System.IO.IOException] {
    $null = $_  # keine Konsole da: Dann nimmt das Programm, was sein System vorgibt
}
$script:Deutsch = [cultureinfo]::GetCultureInfo('de-DE')
$verbindung = [System.Net.Sockets.TcpClient]::new('127.0.0.1', $Port)
$verbindung.NoDelay = $true
$strom = $verbindung.GetStream()
$leser = [System.IO.StreamReader]::new($strom, $script:OhneBom)
$schreiber = [System.IO.StreamWriter]::new($strom, $script:OhneBom)
$schreiber.AutoFlush = $true
$schreiber.NewLine = "`n"
$schreiber.WriteLine($wort)
while ($null -ne ($zeile = $leser.ReadLine())) {
    $antwort = try {
        $auftrag = ConvertFrom-Json -InputObject $zeile -AsHashtable
        if ($auftrag.Contains('pwsh')) { Start-Programm $auftrag } else { Invoke-Auftrag $auftrag }
    } catch { @{ bruecke = "$($_.Exception.Message) ($($_.ScriptStackTrace -replace '\s+', ' '))" } }
    $schreiber.WriteLine((ConvertTo-Json -InputObject $antwort -Depth 100 -Compress))
}
