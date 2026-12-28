# Bahn: pwsh | Gegenstueck: halbautomatik.sh
<#
  halbautomatik.ps1 — die T.E.A.M.-HALBAUTOMATIK.
  Wie die Vollautomatik, aber der Stakeholder entscheidet zwischen JEDEM
  Schritt selbst. Nutzt dieselben Rollen-Skripte, haelt die Sperre ueber die
  Sitzung und reicht sie an die Kinder weiter.

  Zwei Betriebsarten:
    .\halbautomatik.cmd            interaktiv: zeigt den empfohlenen naechsten
                                   Schritt, wartet auf deine Taste, fuehrt EINEN
                                   Schritt aus, fragt wieder.
    .\halbautomatik.cmd <schritt>  Einzelschritt ohne Menue (fuer Skripte/Tests):
                                   ralph | harry | marv | frank | axel | status | next

  Der Zuruf eines Wegs (BL-354, Welle S3) gilt in beiden Betriebsarten fuer
  jeden Schritt, den die Sitzung startet — statt TEAM_WEG_<ROLLE>:
    .\halbautomatik.cmd --lokal [schritt]       das Programm der Rolle, lokal
    .\halbautomatik.cmd --openrouter [schritt]  dasselbe Programm ueber OpenRouter
    .\halbautomatik.cmd --entfernt [schritt]    die Agenten-CLI
  Kein Weg wechselt von selbst. Fehlt im Menue einer Rolle das Programm,
  endet der Start mit 2; ein Einzelschritt meldet es selbst. --hilfe zeigt
  den Kopf.

  Env wie bei der Vollautomatik. Kein Gesamt-Deckel-Zwang: Hier siehst du die
  Kosten nach jedem Schritt selbst.
#>
# Bewusst kein 'Stop': Rollen-Exit 3 ist der Normalfall.
$ErrorActionPreference = 'Continue'
# BL-122: Seit PowerShell 7.4 ist $PSNativeCommandUseErrorActionPreference
# standardmaessig $true — ein Exit-Code != 0 aus einem NATIVEN Befehl ist damit
# ein TERMINIERENDER Fehler und nicht mehr nur ein Wert in $LASTEXITCODE. Diese
# Bahn ist durchgehend fuer den klassischen Vertrag geschrieben: aufrufen,
# $LASTEXITCODE lesen, entscheiden. Ohne diese Zeile ist jede dieser
# Entscheidungen unerreichbar — der Abbruch kommt vorher.
$PSNativeCommandUseErrorActionPreference = $false
Set-Location $PSScriptRoot
Import-Module ./team/lib.psm1 -Force -DisableNameChecking

# HM-32: Warn-Guard im EIGENEN Prozess seeden, BEVOR die erste Rolle startet —
# die Rollen laufen als GESCHWISTER-Prozesse, ein im Kind gesetzter Guard
# erreicht sie nie. Nur im Abo-Modus relevant.
if ((team_auth_mode_effektiv 'abo') -eq 'abo') { team_warnung_abo_key | Out-Null }

$ralphCapWert = team_ralph_cap

function Naechster-Schritt {
    $stufe = 1
    if (Test-Path '.ralph-state') {
        $roh = (Get-Content -TotalCount 1 '.ralph-state') -replace '\s', ''
        if ($roh -match '^\d+$') { $stufe = [int]$roh }
    }
    if ($ralphCapWert -match '^\d+$' -and [int]$ralphCapWert -ne 0 -and $stufe -le [int]$ralphCapWert) {
        return 'ralph'
    }
    $head = (& git rev-parse HEAD).Trim()
    foreach ($paar in @(@('.harry-state', 'harry'), @('.marv-state', 'marv'))) {
        $stand = 'x'
        if (Test-Path $paar[0]) { $stand = ((Get-Content -Raw $paar[0]) -replace '\s', '') }
        if ($stand -ne $head) { return $paar[1] }
    }
    foreach ($status in @('Fix-Plan liegt vor', 'an Frank übergeben')) {
        Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', $status) 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) { return 'frank' }
    }
    Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', 'an Axel übergeben') 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { return 'axel' }
    return 'fertig'
}

function Schritt-Ausfuehren {
    # Eigener Prozess je Rolle — dieselbe Begruendung wie in
    # vollautomatik.ps1 (Rolle-Starten): treue Uebersetzung des Bash-Subprozesses,
    # und TEAM_LOCK_HELD wird ueber die Umgebung vererbt.
    param([string]$Schritt)
    if ($Schritt -notin @('ralph', 'harry', 'marv', 'frank', 'axel')) {
        Team-Fehler "Unbekannter Schritt: $Schritt"
        return 2
    }
    # Das Kind erbt die Konsole, und gewartet wird auf das KIND — wie bei
    # `./ralph.sh` in bash. Ein blanker `& pwsh` schriebe jede Zeile der Rolle
    # in den Rueckgabewert: Der Mensch saehe nichts, und `exit` machte aus den
    # Zeilen samt Exit-Code eine 0. Eine Pipeline zeigte die Zeilen, wartete
    # aber auch auf Enkel, die die Leitung offen halten (Kit-BL-248).
    $psi = [System.Diagnostics.ProcessStartInfo]::new([System.Environment]::ProcessPath)
    # BL-354, Welle S3: Der Zuruf der Sitzung geht als Argument an jeden Schritt.
    foreach ($a in @('-NoProfile', '-File', "./$Schritt.ps1") + @($script:zurufArgs)) {
        $psi.ArgumentList.Add([string]$a)
    }
    $psi.UseShellExecute = $false
    $psi.WorkingDirectory = (Get-Location).ProviderPath
    $kind = [System.Diagnostics.Process]::Start($psi)
    # In kurzen Stuecken warten, damit Strg+C ankommt.
    while (-not $kind.WaitForExit(200)) { }
    return $kind.ExitCode
}

function Deute-Exit {
    param([string]$Schritt, [int]$Rc)
    switch ($Rc) {
        0 { [Console]::Out.WriteLine("  → $Schritt hat gearbeitet (Exit 0).") }
        3 { [Console]::Out.WriteLine("  → ${Schritt}: nichts zu tun (Exit 3).") }
        # BL-333: kein Aufruf, nichts gekostet — der Plan liegt nicht im Git
        # oder weicht vom letzten Commit ab. Der Weiterweg ist ein Commit.
        2 { [Console]::Out.WriteLine("  → $Schritt hat nicht begonnen (Exit 2) — Grund und Weiterweg stehen darüber (Kit-BL-333, Kit-BL-352).") }
        # BL-687: Eine Pause ist kein Fehler (TEAM.md, Exit-Codes) — hier
        # stand sie als "endete mit Fehler … Logs pruefen".
        42 {
            [Console]::Out.WriteLine("  → $Schritt pausiert (Exit 42) — kein Fehler, der Stand bleibt. " +
                'Der Grund steht darüber: Session-Limit, abgelaufene Anmeldung, Modell nicht erreichbar ' +
                'oder erst Änderungen sichten. Danach denselben Schritt noch einmal.')
        }
        5 {
            [Console]::Out.WriteLine("  → ${Schritt}: Fund am Kopf der Warteschlange als Auftrag " +
                'unbrauchbar (Exit 5, Kit-BL-210) — kein Aufruf, nichts gekostet. ' +
                'Was am Fundblock fehlt, steht darüber.')
        }
        # BL-352: Eine lokale Stufe ist nicht quittiert — kein Fehler im
        # gewohnten Sinn: Der Mensch entscheidet nach dem Bericht des Programms.
        # BL-354: dasselbe fuer eine Pruefrolle, die lokal laeuft.
        47 { [Console]::Out.WriteLine("  → ${Schritt}: lokal nicht quittiert (Exit 47, Kit-BL-352, Kit-BL-354) — nichts zurückgerollt, kein Rückfall auf die CLI; den Bericht des Programms darüber lesen, dann entscheiden.") }
        # BL-372, BL-354: Frank oder Axel hat den Fund an den Menschen gegeben.
        46 { [Console]::Out.WriteLine("  → ${Schritt}: Fund an den Menschen eskaliert (Exit 46, Kit-BL-372) — der Stand steht im Beutebuch; der nächste Fund wartet.") }
        # BL-41: kein Fehler im gewohnten Sinn — die Arbeit ist meist fertig,
        # nur unquittiert. Die Rolle hat den Pruefweg bereits gedruckt.
        43 { [Console]::Out.WriteLine("  → ${Schritt}: Stufe fertig, Quittung fehlt (Exit 43, Kit-BL-41) — NICHT neu bauen, erst die oben genannten zwei Prüfungen fahren.") }
        # BL-327: Die Arbeit ist fertig und quittiert, ihr Ergebnis traegt ein
        # Steuerzeichen — reparieren, nicht neu bauen.
        45 { [Console]::Out.WriteLine("  → ${Schritt}: Arbeit fertig, aber Steuerzeichen im Ergebnis (Exit 45, Kit-BL-327) — NICHT neu bauen, die oben genannten Stellen reparieren und committen.") }
        default { [Console]::Out.WriteLine("  → $Schritt endete mit Fehler (Exit $Rc) — Logs prüfen (.team-logs\, .ralph-logs\).") }
    }
}

function Deckel-Dialog-Ralph {
    # Nur beim ralph-Schritt relevant (Bau kostet am meisten) — Read-Only-Rollen
    # brauchen keinen Dialog. Der Einzelschritt-Modus ruft ihn NICHT auf und
    # bleibt damit ohne Dialog lauffaehig.
    [Console]::Out.WriteLine('  ── Deckel-Check vor dem Bau-Schritt ──')
    foreach ($z in @(& pwsh -NoProfile -File ./team-status.ps1 --budget)) { [Console]::Out.WriteLine("  $z") }
    $empfehlung = team_budget_empfehlung
    if ($empfehlung) {
        $eingabe = Read-Host "  Architekten-Empfehlung: $empfehlung USD. [Enter]=übernehmen, oder Zahl eingeben"
    } else {
        $empfehlung = '50'
        $eingabe = Read-Host "  Keine Architekten-Empfehlung im aktiven Plan — Default $empfehlung USD. [Enter]=übernehmen, oder Zahl eingeben"
    }
    $env:TEAM_BUDGET_USD = if ($eingabe) { $eingabe } else { $empfehlung }
    [Console]::Out.WriteLine("  → Deckel für diesen Lauf: $($env:TEAM_BUDGET_USD) USD.")
}

# --- Optionen: ein Schritt und der Zuruf eines Wegs (BL-354, Welle S3) -------
$aufruf = 'Aufruf: .\halbautomatik.cmd [--lokal|--openrouter|--entfernt] [ralph|harry|marv|frank|axel|status|next|--hilfe]'
$liste = @($args | Where-Object { $null -ne $_ -and "$_" -ne '' } | ForEach-Object { "$_" })
if ($liste | Where-Object { $_ -in @('--hilfe', '--help', '-h') }) {   # BL-223
    Team-HilfeKopf $PSCommandPath; exit 0
}
$schritt = ''
foreach ($a in $liste) {
    $zurufRc = team_zuruf_lesen $a $PSCommandPath
    if ($zurufRc -eq 0) { continue }
    if ($zurufRc -eq 2) { exit 2 }
    if ($schritt -or $a.StartsWith('-')) { Team-Fehler $aufruf; exit 2 }
    $schritt = $a
}
team_weg_zurufen
$zuruf = team_zuruf_option
$zurufArgs = @($zuruf | Where-Object { $_ })

function Zuruf-Programme-Pruefen {
    # Ruft die Sitzung einen Programm-Weg zu, braucht jede Rolle ihr
    # Programm: Das Menue kann jede Rolle starten. Ausfuehrlich in der
    # bash-Fassung. Rueckgabe $true, sonst die Meldung auf stderr und $false.
    if (@('lokal', 'openrouter') -notcontains "$TEAM_WEG_ZURUF") { return $true }
    $fehlt = @()
    foreach ($r in $TEAM_WEG_ROLLEN) {
        $name = if ($r -eq 'ralph') { 'TEAM_PROGRAMM_BAU' } else { "TEAM_PROGRAMM_$($r.ToUpper())" }
        $wert = Get-Variable -Name $name -ValueOnly -ErrorAction SilentlyContinue
        if (-not $wert) { $fehlt += $name }
    }
    if ($fehlt.Count -eq 0) { return $true }
    Team-Fehler "Zuruf --$TEAM_WEG_ZURUF für die ganze Sitzung, aber ohne Programm: $($fehlt -join ', ') ist leer (Kit-BL-354, Welle S3). Kein Schritt gestartet."
    Team-Fehler "  Eintragen in team.config.ps1 — oder nur einen Schritt starten: .\halbautomatik.cmd --$TEAM_WEG_ZURUF <rolle>."
    return $false
}

# --- Einzelschritt-Modus (nicht-interaktiv) -----------------------------------
if ($schritt) {
    switch ($schritt) {
        'status' { & pwsh -NoProfile -File ./team-status.ps1 @zurufArgs; exit $LASTEXITCODE }
        'next'   { [Console]::Out.WriteLine((Naechster-Schritt)); exit 0 }
        { $_ -in @('ralph', 'harry', 'marv', 'frank', 'axel') } {
            if (-not (team_lock 'halbautomatik')) { exit 1 }
            $rc = Schritt-Ausfuehren $schritt
            Deute-Exit $schritt $rc
            exit $rc
        }
        default {
            Team-Fehler $aufruf
            exit 2
        }
    }
}

# --- Interaktiver Modus -------------------------------------------------------
if ([Console]::IsInputRedirected) {
    [Console]::Out.WriteLine('halbautomatik.ps1 ohne Terminal aufgerufen — hier ist der empfohlene nächste Schritt:')
    [Console]::Out.WriteLine("  $(Naechster-Schritt)")
    $mitZuruf = if ($zuruf) { "$zuruf " } else { '' }
    [Console]::Out.WriteLine("Für einen konkreten Schritt: .\halbautomatik.cmd $mitZuruf<ralph|harry|marv|frank|axel>")
    exit 0
}

if (-not (Zuruf-Programme-Pruefen)) { exit 2 }
if (-not (team_lock 'halbautomatik')) { exit 1 }
[Console]::Out.WriteLine('═══ T.E.A.M. Halbautomatik — Schritt für Schritt ═══')
[Console]::Out.WriteLine('Du entscheidest jeden Schritt. [Enter]=Empfehlung · [q]=Schluss · [?]=Hilfe')
if ($zuruf) {
    [Console]::Out.WriteLine("Zuruf für diese Sitzung: $zuruf — jeder Schritt läuft $(team_weg_wort $TEAM_WEG_ZURUF) (Kit-BL-354, Welle S3).")
}

while ($true) {
    $empfohlen = Naechster-Schritt
    [Console]::Out.WriteLine('')
    [Console]::Out.WriteLine('──────────────────────────────────────────────')
    [Console]::Out.WriteLine("  Empfohlener nächster Schritt: $empfohlen")
    if ($empfohlen -eq 'fertig') {
        [Console]::Out.WriteLine('  (Kaskade gebaut, Red Team durch, Beutebuch abgearbeitet.)')
    }
    $taste = Read-Host "  [Enter]=$empfohlen  [r]alph [h]arry [m]arv [f]rank [a]xel  [s]tatus  [q]uit"

    switch -Regex ($taste) {
        '^$' {
            if ($empfohlen -eq 'fertig') {
                [Console]::Out.WriteLine('  Nichts zu tun — nutze [q] zum Beenden.')
                break
            }
            if ($empfohlen -eq 'ralph') { Deckel-Dialog-Ralph }
            $rc = Schritt-Ausfuehren $empfohlen; Deute-Exit $empfohlen $rc
            break
        }
        '^(r|ralph)$' { Deckel-Dialog-Ralph; $rc = Schritt-Ausfuehren 'ralph'; Deute-Exit 'ralph' $rc; break }
        '^(h|harry)$' { $rc = Schritt-Ausfuehren 'harry'; Deute-Exit 'harry' $rc; break }
        '^(m|marv)$'  { $rc = Schritt-Ausfuehren 'marv';  Deute-Exit 'marv'  $rc; break }
        '^(f|frank)$' { $rc = Schritt-Ausfuehren 'frank'; Deute-Exit 'frank' $rc; break }
        '^(a|axel)$'  { $rc = Schritt-Ausfuehren 'axel';  Deute-Exit 'axel'  $rc; break }
        '^(s|status)$' { & pwsh -NoProfile -File ./team-status.ps1 @zurufArgs; break }
        '^(q|quit|exit)$' {
            [Console]::Out.WriteLine('  Halbautomatik beendet. Der Rest wartet geduldig.')
            return
        }
        '^(\?|help)$' {
            [Console]::Out.WriteLine('  Enter=empfohlenen Schritt · r/h/m/f/a=bestimmte Rolle erzwingen')
            [Console]::Out.WriteLine('  s=Status-Dashboard · q=beenden. Ein Tastendruck = ein Schritt.')
            break
        }
        default { [Console]::Out.WriteLine("  Unbekannt: '$taste' — [?] für Hilfe."); break }
    }
}
