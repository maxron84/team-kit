# Bahn: pwsh | Gegenstueck: vollautomatik.sh
<#
  vollautomatik.ps1 — der Vollautomatik-Orchestrator: faehrt eine komplette
  Kaskade durch. Ralph baut -> Red Team greift an -> Frank fixt -> Axel knackt
  die harten Faelle -> Abschlussbericht.

  Aufruf:  .\vollautomatik.cmd            (nimmt einen abgebrochenen Lauf bei
                                         der abgebrochenen PHASE wieder auf,
                                         BL-217)
           .\vollautomatik.cmd --von-vorn (verwirft den Phasen-Zeiger und
                                         beginnt bei Phase 1)
           .\vollautomatik.cmd --pruefen  (die Startpruefung allein, ohne zu
                                         starten: kein Lauf-Log, kein Vermerk
                                         an einem Stub aus BL-326; Exit 0
                                         nichts zu melden, 3 Warnungen, 2 ein
                                         Start hielte an, 1 nicht geprueft.
                                         Mit derselben Umgebung wie der Start
                                         rufen — sonst fehlt ihr der Fokus)
           .\vollautomatik.cmd --lokal | --openrouter | --entfernt
                                         (der Zuruf: der Weg fuer DIESEN
                                         Lauf, fuer jede Rolle statt
                                         TEAM_WEG_<ROLLE> — BL-354, Welle S3;
                                         mit --von-vorn und --pruefen
                                         kombinierbar. Ohne Programm endet
                                         ein Zuruf mit 2; ausfuehrlich in
                                         vollautomatik.sh)
           .\vollautomatik.cmd --hilfe    (diesen Kopf ausgeben; auch --help, -h)
  Env:     TEAM_MAX_RUNDEN   Fix-Runden Frank/Axel (Default 12).
           TEAM_REDTEAM_FOCUS    der Auftrag der Sweeps — Pflicht, sobald
                                        Phase 2 oder 3 ansteht (BL-336); ein
                                        unterbrochener Lauf nimmt seinen Fokus
                                        aus dem Phasen-Zeiger wieder auf.
           TEAM_REDTEAM_OHNE_FOKUS=1  startet die Sweeps bewusst ohne Fokus,
                                        mit dem Grundauftrag (BL-336).
           TEAM_REDTEAM_FOCUS_2  bestellt einen ZWEITEN Sweep-Durchgang je
                                        Angreifer mit eigenem Fokus ueber
                                        denselben Bau (BL-296) — fuer eine
                                        grosse Kaskade; ohne ihn ein Durchgang.
           TEAM_VOLLAUTOMATIK_AB_PHASE  1 wirkt wie --von-vorn (BL-217);
                                        2, 3 oder 4 startet dort (4 = nur die
                                        Fix-Phase, wie fixphase); alles andere
                                        bricht ab (BL-241).
           TEAM_FIX_MAX_STAGNATION  Auslauf-Bremse (Default =
                             TEAM_FRANK_MAX_VERSUCHE, sonst 3): bricht Phase 4
                             ab, sobald so viele Runden IN FOLGE weder einen
                             Frank-Fix noch eine neue Axel-Akte noch eine
                             Beutebuch-Statusaenderung gebracht haben.
                             Muss >= TEAM_FRANK_MAX_VERSUCHE bleiben, sonst
                             greift die Bremse VOR Franks eigener Eskalation
                             an Axel.
           TEAM_BUDGET_USD   Deckel fuer DIESEN Lauf (Default 50, BL-304) — die harte
                             Durchsetzung misst nur die Kosten dieses einen
                             Laufs (A), nicht den lebenslangen Kontostand.
  Exit:    0 = Lauf durch · 1 = echter Fehler (inkl. Stagnation)
           2 = kein Lauf gestartet, nichts gekostet: falsche Option oder Phase
               (BL-241) oder ein Befund der Startpruefung — Plan nicht im Git
               (BL-333), kein Red-Team-Fokus (BL-336); die Meldung nennt den
               Weiterweg
           44 = Lauf durch, aber das Gate ist rot (BL-256): die Suite ist rot
           43 = Stufe/Fix fertig, Quittung fehlt (BL-41, von ralph.ps1 und —
                seit BL-214 — von frank.ps1 durchgereicht): kein Neubau, kein
                Neustart — pruefen und von Hand quittieren
           42 = Session-Limit oder Abo-Anmeldung abgelaufen — Lauf pausiert (kein Fehler, State steht).
                Ebenso, bevor eine Rolle startet, wenn ein abgebrochener
                Rollenaufruf Arbeit liegen gelassen hat (BL-326): sichten
                (committen oder verwerfen), dann erneut starten.
           45 = Stufe/Fix fertig, aber Steuerzeichen im Ergebnis (BL-327, von
                ralph.ps1 und frank.ps1 durchgereicht): kein Neubau — die
                genannten Stellen reparieren, committen, erneut starten
           47 = lokale Stufe nicht quittiert (BL-352, von ralph.ps1
                durchgereicht, wenn TEAM_WEG_RALPH=lokal): Das Programm hat die
                Stufe nicht gebaut oder die Abnahmetests veraendert. Kein
                Gate, kein Rueckfall — der Mensch entscheidet nach dem
                Bericht des Programms im Log. Ebenso eine Pruefrolle, die
                lokal laeuft (BL-354): ausserhalb ihrer Zone committet, Baum
                schmutzig, Abnahmetests angefasst, Frist gerissen
           Ein lokaler Sweep, Frank oder Axel, der vorab abgelehnt ist, endet
           wie Ralph mit 2 (BL-354).
           Kein eigener Exit: Meldet frank.ps1 oder axel.ps1 46 (an den
           Menschen eskaliert, BL-372, BL-354), nimmt die Fix-Phase den
           naechsten Fund; der Abschlussbericht nennt jeden Fund, der auf den
           Menschen wartet.

  Sequenziell und sperrgesichert. Haelt die Sperre ueber den ganzen Lauf und
  gibt sie an die Kind-Skripte weiter (TEAM_LOCK_HELD=1), damit die sich nicht
  selbst aussperren.
#>
# Bewusst KEIN 'Stop': Ein Rollen-Exit 3 ("nichts zu tun") ist der Normalfall
# und darf den Orchestrator nicht wegreissen — das Gegenstueck zu `set -uo
# pipefail` OHNE -e in der Bash-Fassung.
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

if (-not (team_lock 'vollautomatik')) { exit 1 }

# HM-32: Warn-Guard im EIGENEN Prozess seeden, BEVOR die erste Rolle startet —
# die Rollen laufen als GESCHWISTER-Prozesse, ein im Kind gesetzter Guard
# erreicht sie nie (analog team_lock/TEAM_LOCK_HELD). Nur im Abo-Modus
# relevant; im reinen api-Modus ist der Key legitim.
if ((team_auth_mode_effektiv 'abo') -eq 'abo') { team_warnung_abo_key | Out-Null }

$vonVorn = $false
$pruefen = $false
foreach ($arg in $args) {
    if ($arg -eq '--von-vorn') { $vonVorn = $true }
    elseif ($arg -eq '--pruefen') { $pruefen = $true }
    elseif ($arg -in @('--hilfe', '--help', '-h')) {   # BL-223
        Team-HilfeKopf $PSCommandPath
        exit 0
    }
    else {
        # BL-354, Welle S3: der Zuruf eines Wegs
        $zurufRc = team_zuruf_lesen "$arg" $PSCommandPath
        if ($zurufRc -eq 0) { continue }
        if ($zurufRc -eq 2) { exit 2 }
        [Console]::Error.WriteLine("Unbekannte Option: $arg — erlaubt: --von-vorn, --pruefen, --hilfe und der Zuruf eines Wegs: --lokal, --openrouter, --entfernt")
        exit 2
    }
}
# BL-354, Welle S3: Der Zuruf gilt fuer jede Rolle dieses Laufs; die Kinder
# bekommen ihn als Argument (Rolle-Starten), und ein Neustart nennt ihn mit.
team_weg_zurufen
$zuruf = team_zuruf_option
$zurufArgs = @($zuruf | Where-Object { $_ })
$neustart = if ($zuruf) { ".\vollautomatik.cmd $zuruf" } else { '.\vollautomatik.cmd' }
$zurufText = if ($zuruf) { " $zuruf" } else { '' }

function Herkunft-Klammer {
    # Welle S3: ' (Zuruf --lokal)' — leer bei der Konfiguration (BL-14).
    param([string]$Rolle)
    $quelle = team_weg_quelle_text $Rolle
    if ($quelle -eq 'Konfiguration') { return '' }
    return " ($quelle)"
}

function Herkunft-Komma {
    # Welle S3: ', Zuruf --lokal' — leer bei der Konfiguration (BL-14).
    param([string]$Rolle)
    $quelle = team_weg_quelle_text $Rolle
    if ($quelle -eq 'Konfiguration') { return '' }
    return ", $quelle"
}
# BL-241: Der Name verspricht "ab Phase N" — bis hierher galt nur '1', und
# '4' wurde STILL ignoriert: Der naheliegende Griff fuer "nur fixen" fuehrte
# lautlos zum teuersten Ergebnis, einem vollen Lauf samt zwei Sweeps. Jetzt
# gelten 1 bis 4 (4 = nur die Fix-Phase, so startet fixphase.ps1), und ein
# unbekannter Wert bricht ab, statt bei Phase 1 zu beginnen.
$abPhaseAnsage = 0
switch ("$env:TEAM_VOLLAUTOMATIK_AB_PHASE") {
    '' { break }
    '1' { $vonVorn = $true; break }
    { $_ -in @('2', '3', '4') } { $abPhaseAnsage = [int]$_; break }
    default {
        [Console]::Error.WriteLine("TEAM_VOLLAUTOMATIK_AB_PHASE='$env:TEAM_VOLLAUTOMATIK_AB_PHASE' — erlaubt sind 1 bis 4 (1 = von vorn, 4 = nur die Fix-Phase, wie .\fixphase.cmd). Kein Lauf gestartet (Kit-BL-241).")
        exit 2
    }
}

$maxRunden = if ($env:TEAM_MAX_RUNDEN) { [int]$env:TEAM_MAX_RUNDEN } else { 12 }
# HM-31: Default an TEAM_FRANK_MAX_VERSUCHE koppeln (statt fest 2), sonst
# bricht die Bremse regelmaessig VOR Franks eigener Eskalation an Axel ab.
$stagnationMax = if ($env:TEAM_FIX_MAX_STAGNATION) { [int]$env:TEAM_FIX_MAX_STAGNATION }
                 elseif ($env:TEAM_FRANK_MAX_VERSUCHE) { [int]$env:TEAM_FRANK_MAX_VERSUCHE }
                 else { 3 }
$budgetUserGesetzt = if ($env:TEAM_BUDGET_USD) { '1' } else { '0' }
$budgetUsd = if ($env:TEAM_BUDGET_USD) { $env:TEAM_BUDGET_USD } else { '50' }
$logDir = '.team-logs'
# --pruefen ist kein Lauf und schreibt keins: team-status hielte das juengste
# Log sonst fuer den letzten Lauf.
if (-not $pruefen) { New-Item -ItemType Directory -Force -Path $logDir | Out-Null }
$laufLog = Join-Path $logDir "vollautomatik-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"
# Startzeitpunkt dieses Laufs — die Pro-Lauf-Durchsetzung zaehlt nur Logs, die
# seither entstanden sind (BL-18). 1 s Puffer gegen Sekunden-Rundung.
$laufStart = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - 1
# BL-369: Der Stand vor dem Lauf — der Abschlussbericht prueft die
# CHANGELOG-Eintraege aller Rollen dieses Laufs gegen ihn.
$laufStartHead = "$(& git rev-parse HEAD 2>$null)".Trim()

function Log {
    # Alles doppelt: Konsole + Lauf-Log (team-status liest die letzten Zeilen).
    # In Bash macht das ein `exec > >(tee …)`; PowerShell kennt keine
    # Prozess-Substitution, also schreibt der Helfer selbst zweimal.
    param([string]$Text)
    $zeile = "[$(Get-Date -Format 'HH:mm:ss')] $Text"
    [Console]::Out.WriteLine($zeile)
    if (-not $pruefen) { Add-Content -LiteralPath $laufLog -Value $zeile -Encoding utf8 }
}

function Rolle-Starten {
    <#
      Startet ein Rollen-Skript in einem EIGENEN PROZESS und spiegelt seine
      Ausgabe ins Lauf-Log. Gibt den Exit-Code zurueck.

      WARUM EIN EIGENER PROZESS UND NICHT `& ./ralph.ps1`:
      Zwei Gruende, und der zweite ist der zwingende.

      1. Es ist die treue Uebersetzung. In Bash ist `./ralph.sh` ein
         Subprozess; TEAM_LOCK_HELD wird ueber die Umgebung vererbt, und genau
         darauf beruht, dass die Rollen sich unter der Vollautomatik nicht
         selbst aussperren.
      2. Die Rollen schreiben ihre Meldungen mit [Console]::Out.WriteLine —
         das muss so sein, weil eine Bibliotheksfunktion sonst ihre Diagnose in
         den eigenen Rueckgabewert schreibt. Diese Ausgabe geht am
         PowerShell-Ausgabestrom VORBEI, direkt auf den Prozess-Stdout, und ist
         mit `&` und `2>&1` NICHT einzufangen. Das Lauf-Log haette dann nur die
         Zeilen des Orchestrators enthalten — und team-status.ps1 zeigt genau
         dessen letzte drei Zeilen an. Bei einem externen Prozess faengt
         PowerShell den Stdout dagegen vollstaendig.
    #>
    param([string]$Skript, [string[]]$Argumente = @())
    # BL-181: STREAMEN statt SAMMELN — und das ist keine Feinheit.
    #
    # Die Fassung davor lautete `$ausgabe = & pwsh … 2>&1` mit einer
    # foreach-Schleife danach. Die Zuweisung sammelt den KOMPLETTEN
    # Kindprozess ein, bevor die erste Zeile herauskommt; Konsole UND Lauf-Log
    # hingen in derselben Schleife und blieben deshalb beide stumm.
    #
    # Gemessen im Feld (`Feld B`, 66-Minuten-Lauf, Takt 15 s gegen die Spuren
    # auf der Platte): Das Lauf-Log stand 26 Minuten lang bei 53 Bytes — der
    # einen Zeile, die der Orchestrator VOR dem ersten Kindprozess geschrieben
    # hat — waehrend .ralph-state von 10 auf 16 lief, sieben Stufen gebaut,
    # verifiziert und committet wurden. Dann sprang es auf 1672 Bytes: 31
    # Zeilen auf einen Schlag. Jeder Sprung lag exakt auf einem Rollenende.
    #
    # Die Puffergrenze ist also der KINDPROZESS. Die Bau-Rolle ist ein Aufruf
    # fuer alle Stufen und belegte 40 der 66 Laufminuten — 61 % des Laufs in
    # einem einzigen stummen Block. Ein Lauf ohne Lebenszeichen ist von einem
    # haengenden nicht zu unterscheiden, und die naheliegende Reaktion darauf
    # ist die teuerste: Der Abbruch wirft bezahlte Stufen weg. Dieselbe Lehre
    # wie BL-176/BL-179, hier an der Stelle, die am laengsten schweigt.
    #
    # Die zweite Haelfte des Schadens war team-status.ps1: Es zeigt "die
    # letzten 3 Zeilen" des Lauf-Logs — waehrend des Laufs gab es sie nicht.
    # Das Monitoring-Werkzeug war genau in dem Zeitraum blind, fuer den man es
    # aufruft, und zeigte dabei keinen Fehler, sondern eine stundenalte Zeile,
    # die aussah wie die aktuelle.
    #
    # BL-248: Auf das KIND warten, nicht auf die Leitung. Die Fassung davor
    # streamte ueber eine Pipeline — und eine Pipeline endet erst bei EOF, also
    # wenn JEDER Prozess das geerbte Schreibende losgelassen hat, auch Enkel.
    # Im Feld hinterliess eine Bau-Rolle ein electron.exe mit modalem
    # Fehlerdialog: Ralph loggte "Feierabend", danach stand der Orchestrator
    # NEUN STUNDEN ohne einen einzigen Kindprozess, hielt die Sperre, und
    # team-status zeigte "Feierabend" — die Anzeige log in Richtung "laeuft".
    # Der Zustand hatte als einziger keinen Ausgang.
    #
    # Jetzt liest diese Funktion beide Stroeme zeilenweise und asynchron mit
    # (gestreamt wie seit BL-181) und misst, was gesucht ist: ob das KIND
    # fertig ist. Liefert die Leitung nach dem Ende des Kindes drei Sekunden
    # lang nichts mehr und ist doch nicht zu, haelt ein Nachfahre sie offen —
    # dann wird das gemeldet und NICHT weiter gewartet.
    $psi = [System.Diagnostics.ProcessStartInfo]::new([System.Environment]::ProcessPath)
    foreach ($a in @('-NoProfile', '-File', $Skript) + @($Argumente)) {
        $psi.ArgumentList.Add([string]$a)
    }
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $utf8 = [System.Text.UTF8Encoding]::new($false)
    $psi.StandardOutputEncoding = $utf8
    $psi.StandardErrorEncoding = $utf8
    $psi.WorkingDirectory = (Get-Location).ProviderPath
    $kind = [System.Diagnostics.Process]::Start($psi)
    $leser = @($kind.StandardOutput, $kind.StandardError)
    $offen = @($leser[0].ReadLineAsync(), $leser[1].ReadLineAsync())
    $kindEnde = $null
    $leitungHaengt = $false
    while ($offen[0] -or $offen[1]) {
        $etwas = $false
        for ($k = 0; $k -lt 2; $k++) {
            $aufgabe = $offen[$k]
            if ($aufgabe -and ($aufgabe.IsFaulted -or $aufgabe.IsCanceled)) {
                $offen[$k] = $null      # Leitung abgerissen: wie EOF behandeln
                $etwas = $true
                continue
            }
            if ($aufgabe -and $aufgabe.IsCompleted) {
                $text = $aufgabe.Result
                if ($null -eq $text) {
                    $offen[$k] = $null
                } else {
                    [Console]::Out.WriteLine($text)
                    Add-Content -LiteralPath $laufLog -Value $text -Encoding utf8
                    $offen[$k] = $leser[$k].ReadLineAsync()
                }
                $etwas = $true
            }
        }
        if ($etwas) { continue }
        if ($kind.HasExited) {
            if (-not $kindEnde) { $kindEnde = [DateTime]::UtcNow }
            elseif (([DateTime]::UtcNow - $kindEnde).TotalSeconds -ge 3) {
                $leitungHaengt = $true
                break
            }
        }
        Start-Sleep -Milliseconds 50
    }
    $kind.WaitForExit()
    $code = $kind.ExitCode
    if ($leitungHaengt) {
        $text = "[vollautomatik] $(Split-Path -Leaf $Skript) ist beendet (Exit $code), aber ein Prozess, den die Rolle gestartet hat, haelt ihre Ausgabe noch offen — etwa ein Fenster mit Fehlerdialog. Der Lauf wartet NICHT darauf (Kit-BL-248); den Prozess bitte von Hand pruefen."
        [Console]::Out.WriteLine($text)
        Add-Content -LiteralPath $laufLog -Value $text -Encoding utf8
    }
    return $code
}

# --- Zwei bewusst getrennte Kennzahlen (BL-18) --------------------------------
# A) Lauf-Kosten — NUR DIESER Lauf. Das ist die operative Grenze, gegen die der
#    Pro-Lauf-Deckel durchgesetzt wird. Vorher (BL-17) mass die Durchsetzung
#    faelschlich den lebenslangen Kontostand — dadurch stoppte die Automatik,
#    sobald die Lebenssumme die Empfehlung ueberstieg, noch bevor der aktuelle
#    Lauf ueberhaupt etwas gekostet hatte.
# B) Kontostand — lebenslange Summe. Reine ANZEIGE, NIE Durchsetzung.
#
# Die Archiv-Unterordner zaehlen bei A BEWUSST mit: Eine Abschluss-Stufe
# INNERHALB des Laufs kann die Logs nach archiv/ wegraeumen. Ohne die
# Archivpfade fiele das bereits ausgegebene Geld mitten im Lauf aus der Messung
# — real erlebt (Kaskade 22): nach Stufe 93 sank der gemessene Lauf von 26.42
# auf 6.16 USD, also GENAU bevor die offene Fix-Phase startete.
function Lauf-Kosten {
    team_kosten_seit $laufStart @('.ralph-logs', '.team-logs', '.ralph-logs/archiv', '.team-logs/archiv')
}
function Kontostand-Gesamt { team_kontostand_gesamt }

# --- Deckel-Governance: Empfehlung nur ANHEBEN, nie senken --------------------
# Eine explizite TEAM_BUDGET_USD-Uebersteuerung durch den Menschen hat immer
# Vorrang. team_resolve_budget_cap kapselt die Regel isoliert testbar.
$empfehlung = team_budget_empfehlung
$neuerDeckel = team_resolve_budget_cap $budgetUsd $budgetUserGesetzt $empfehlung
if ($neuerDeckel -ne $budgetUsd) {
    Log "Deckel-Anhebung: Architekten-Empfehlung $empfehlung USD > bisheriger Deckel $budgetUsd USD — automatisch übernommen. Gesamt-Kontostand $(Kontostand-Gesamt) USD -> neuer Lauf-Deckel $neuerDeckel USD."
    $budgetUsd = $neuerDeckel
}
# BL-185: Die Gegenrichtung. Die Entscheidung selbst liegt in
# team_budget_cap_hinweis (team/lib.psm1) — isoliert testbar, aus demselben
# Grund wie team_resolve_budget_cap daneben.
else {
    foreach ($zeile in @(team_budget_cap_hinweis $budgetUsd $budgetUserGesetzt $empfehlung)) {
        if ($zeile) { Log $zeile }
    }
}

# BL-23: Das KULANZBAND der Fixphase. Der Deckel greift NACH dem bereits
# bezahlten Aufruf und kennt die Restarbeit nicht — er kann eine Fixphase
# mitten zwischen "Fund an Frank uebergeben" und "Fix liegt vor" kappen. Genau
# das ist im Feld eingetreten: Lauf bei 19,96 von 19 USD gestoppt, ein Fund vom
# Schweregrad HOCH offen zurueckgelassen. Die fehlende Restarbeit kostete
# 1,52 USD; dagegen standen Handstart, zweiter Kontextaufbau,
# Architekten-Nachfrage und ein ueber zwei Sitzungen zerfallener Closeout. Der
# Stopp hat weniger gespart, als sein eigenes Aufraeumen kostete.
$kulanzProzent = if ($env:TEAM_BUDGET_KULANZ_PROZENT) { [double]$env:TEAM_BUDGET_KULANZ_PROZENT } else { 15.0 }
$script:KulanzGewaehrt = 0

function Budget-Ok {
    param([switch]$Kulanz)
    $jetzt = [double](Lauf-Kosten)
    $deckel = [double]::Parse($budgetUsd, [cultureinfo]::InvariantCulture)
    if ($jetzt -lt $deckel) { return $true }

    if ($Kulanz -and $script:KulanzGewaehrt -eq 0) {
        Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', 'an Frank übergeben') 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            $deckelKulant = $deckel * (1 + $kulanzProzent / 100)
            if ($jetzt -lt $deckelKulant) {
                $script:KulanzGewaehrt = 1
                Log "LAUF-BUDGET erreicht ($jetzt USD >= $budgetUsd USD), aber ein Fund ist in Bearbeitung — die angefangene Runde laeuft im Kulanzband bis $deckelKulant USD zu Ende (+$kulanzProzent %, Kit-BL-23). DANACH harter Stopp."
                return $true
            }
        }
    }
    Log "LAUF-BUDGET erreicht: dieser Lauf $jetzt USD >= Deckel $budgetUsd USD — harter Stopp (Gesamt-Kontostand $(Kontostand-Gesamt) USD, nur Anzeige)."
    return $false
}

# --- Phasen-Zeiger (BL-217) ---------------------------------------------------
# Wortgleiche Bauart wie in der bash-Fassung; die Begruendung steht dort
# ausfuehrlich. Kurz: Das Skript war phasen-ZUSTANDSLOS, ein in Phase 4
# abgebrochener Lauf begann beim Fortsetzen wieder bei Phase 1 und kaufte zwei
# Red-Team-Sweeps ueber Franks eigene Fix-Commits (im Feld 2,2653 USD, null
# Funde, 27 % der Fixphasen-Kosten) — waehrend der Abbruchbericht woertlich das
# Gegenteil versprach. Der Zeiger gilt nur, solange Plan-Zeiger UND Ralphs
# Stufenstand unveraendert sind, und faellt sonst auf Phase 1 zurueck: Ein
# veralteter Zeiger darf niemals einen Bau ueberspringen.
$phasenState = '.vollautomatik-state'
$abPhase = 1
# BL-336: Der Fokus des Laufs steht ab der dritten Zeile im Zeiger — nach
# einer Pause bekam Marv sonst keinen (Begruendung in vollautomatik.sh).
$script:laufFokus = ''

function Phasen-Lage {
    # .Trim() ist Pflicht, nicht Kosmetik: `-Raw` liefert den abschliessenden
    # Zeilenumbruch mit, und der wuerde die Lage in Zeile 2 sprengen — sie
    # stuende dann ueber zwei Zeilen und passte nie wieder.
    $plan = if (Test-Path -LiteralPath '.ralph-plan') {
        (Get-Content -LiteralPath '.ralph-plan' -Raw).Trim() } else { '-' }
    $stand = if (Test-Path -LiteralPath '.ralph-state') {
        (Get-Content -LiteralPath '.ralph-state' -Raw).Trim() } else { '-' }
    return "$plan|$stand"
}

function Phasen-Name {
    param([int]$Nr)
    switch ($Nr) {
        1 { 'Phase 1 (Ralph)' }
        2 { 'Phase Red Team (harry)' }
        3 { 'Phase Red Team (marv)' }
        4 { 'Phase 4 (Fix-Runden)' }
        default { "Phase $Nr" }
    }
}

function Phasen-Naechste {
    param([int]$Nr)
    Set-Content -LiteralPath $phasenState -Encoding UTF8 `
        -Value @("$Nr", (Phasen-Lage), "$env:TEAM_REDTEAM_FOCUS")
}

function Phasen-Faellig {
    param([int]$Nr)
    return ($Nr -ge $script:abPhase)
}

# --pruefen liest den Zeiger, wie der Start ihn laese, aber verwirft nichts
# und erzaehlt nichts davon; die Startphase nennt seine Schlusszeile.
function Zeiger-Log {
    param([string]$Text)
    if (-not $pruefen) { Log $Text }
}

function Zeiger-Weg {
    if (-not $pruefen) { Remove-Item -LiteralPath $phasenState -Force -ErrorAction SilentlyContinue }
}

function Phasen-Zeiger-Lesen {
    if ($abPhaseAnsage -gt 0) {
        $script:abPhase = $abPhaseAnsage
        Zeiger-Log ("Start bei " + (Phasen-Name $script:abPhase) + " auf Ansage (TEAM_VOLLAUTOMATIK_AB_PHASE=$abPhaseAnsage, Kit-BL-241) — die Phasen davor laufen NICHT.")
        return
    }
    if (-not (Test-Path -LiteralPath $phasenState)) { return }
    if ($vonVorn) {
        Zeiger-Log 'Phasen-Zeiger verworfen (--von-vorn) — der Lauf beginnt bei Phase 1.'
        Zeiger-Weg
        return
    }
    $zeilen = @(Get-Content -LiteralPath $phasenState -ErrorAction SilentlyContinue)
    $vermerkt = if ($zeilen.Count -ge 1) { $zeilen[0] } else { '' }
    $lage = if ($zeilen.Count -ge 2) { $zeilen[1] } else { '' }
    if ($vermerkt -notin @('2', '3', '4')) {
        Zeiger-Weg
        return
    }
    if ($lage -ne (Phasen-Lage)) {
        Zeiger-Log 'Phasen-Zeiger verworfen: Plan oder Stufenstand haben sich seither geaendert — der Lauf beginnt bei Phase 1.'
        Zeiger-Weg
        return
    }
    $script:abPhase = [int]$vermerkt
    $script:laufFokus = ((@($zeilen) | Select-Object -Skip 2) -join "`n").Trim()
    Zeiger-Log ("Faden aufgenommen bei " + (Phasen-Name $script:abPhase) + " — die Phasen davor werden uebersprungen (Kit-BL-217). .\vollautomatik.cmd --von-vorn beginnt stattdessen bei Phase 1.")
}

# BL-23 (3): Ein Abbruch endet nie ohne Weiterweg. Der Bericht kostet nichts,
# loest die Kostenfrage nicht — aber die Reibung, und er hilft bei JEDEM
# Abbruchgrund, nicht nur beim Deckel.
# BL-212: Die Kaskadennummer wird EINGESETZT statt als "<N>" gedruckt — der
# Bericht war der Absender genau der Zahl, die der Mensch danach abtippt, und
# BL-220 ist der Fund darueber, was ein Vertippen kostet. Findet sich nichts,
# bleibt der Platzhalter stehen statt zu raten.
function Kaskaden-Nummer {
    if (-not (Test-Path -LiteralPath '.ralph-plan')) { return '<N>' }
    $m = [regex]::Match((Get-Content -LiteralPath '.ralph-plan' -Raw), 'kaskade-(\d+)-')
    if ($m.Success) { return $m.Groups[1].Value }
    return '<N>'
}

# BL-259 (3): Ein Fund auf `offen` ist fuer die Fix-Phase unsichtbar — sie
# fragt nach 'an Frank übergeben'. Im Feld trug Frank regelkonform einen
# Beifang ein (Finder ≠ Fixer), der Lauf endete mit "nichts zu tun", und der
# Bericht meldete fertig. Am Ablauf aendert das nichts; die Luecke wird
# sichtbar, wo der Mensch hinsieht.
function Offene-Funde-Melden {
    $n = @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list') 2>$null |
           Where-Object { ($_ -split "`t", 2)[1] -match '^offen' }).Count
    if ($n -gt 0) {
        Log "⚠ $n Fund(e) stehen auf 'offen' und sind NIEMANDEM übergeben — die Fix-Phase sieht sie nicht (Kit-BL-259). Sichten, dann übergeben: $TEAM_BEUTEBUCH_TOOL set <HM-Nr> 'an Frank übergeben'"
    }
}

# BL-254 (3): Nach jedem Rollenlauf, der das Beutebuch anfassen durfte, wird
# es geprueft — OHNE Abbruch, der Befund landet im Abschlussbericht. Ein
# Anhang, der einen fremden Fundblock zerschneidet, ist fuer keinen Guard
# sichtbar (er urteilt ueber Schreibzonen, nicht ueber Struktur).
$script:lintBefunde = @()
function Beutebuch-Lint-Nach {
    param([string]$Rolle)
    $aus = @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('lint') 2>&1 | ForEach-Object { [string]$_ })
    if ($LASTEXITCODE -ne 3) { return }
    $erste = @($aus | Where-Object { $_ -match '^\[HM-' } | Select-Object -First 1)
    $text = if ($erste.Count) { $erste[0] } else { 'siehe beutebuch.py lint' }
    Log "⚠ Beutebuch nach ${Rolle}: Mängel gefunden (Kit-BL-254) — $text"
    $script:lintBefunde += "nach ${Rolle}: $text"
}

# BL-232 (2): Die volle Suite am Phasenende — verbindlich, sobald die Stufen
# mit dem schnellen Befehl (TEAM_SMOKE_TEST_SCHNELL) verifiziert haben. Rot
# setzt sie das Gate (BL-256), und der Lauf endet mit Exit 44.
# BL-341: Wann die Fix-Phase begann — ueber Abbrueche hinweg, in .team-logs/
# (gitignoriert). Frisch gesetzt, wenn dieser Lauf die Phasen davor selbst
# gefahren hat oder es keine gibt. Ausfuehrlich in der bash-Fassung.
$fixStartDatei = Join-Path $logDir 'fixphase-start'
function Fix-Start-Merken {
    $alt = "$(Get-Content -LiteralPath $fixStartDatei -TotalCount 1 -ErrorAction SilentlyContinue)".Trim()
    if ($abPhase -lt 4 -or -not $alt) {
        Set-Content -LiteralPath $fixStartDatei -Value "$(& git rev-parse HEAD 2>$null)".Trim() -Encoding ascii
    }
}
function Fix-Phase-Hat-Committet {
    $start = "$(Get-Content -LiteralPath $fixStartDatei -TotalCount 1 -ErrorAction SilentlyContinue)".Trim()
    if (-not $start) { return $false }
    return ($start -ne "$(& git rev-parse HEAD 2>$null)".Trim())
}
# BL-360 (4): Die eigene Messung dieses Laufs, fuer den Abschlussbericht.
$script:suiteDauer = ''
$script:suiteDauerQuelle = ''

function Voller-Smoke-Am-Phasenende {
    # BL-232 (2) und BL-341 (Entscheid des Owners: eng geschnitten, die
    # Bauphase nicht): Am Ende der FIX-Phase laeuft die volle Suite auch ohne
    # den schnellen Befehl, sobald die Fix-Phase committet hat; BL-464: am
    # Ende der Bauphase auch, wenn die Werkbank gebaut hat. Ausfuehrlich in
    # der bash-Fassung.
    param([string]$Phase)
    if (-not $TEAM_SMOKE_TEST) { return }
    if ($TEAM_SMOKE_TEST_SCHNELL) {
        $grund = "die Stufen liefen mit $TEAM_SMOKE_TEST_SCHNELL, Kit-BL-232"
    } elseif ($Phase -eq 'Bauphase' -and (team_weg_ist_programm 'ralph')) {
        $grund = "die Werkbank prüfte jede Stufe nur mit den Tests der Änderung, Kit-BL-464"
    } elseif ($Phase -eq 'Fix-Phase' -and (Fix-Phase-Hat-Committet)) {
        $kurz = "$(Get-Content -LiteralPath $fixStartDatei -TotalCount 1)".Trim()
        if ($kurz.Length -gt 8) { $kurz = $kurz.Substring(0, 8) }
        $grund = "die Fix-Phase hat seit $kurz committet — nach Franks letztem Commit misst sonst niemand, Kit-BL-341"
        # BL-341 mit BL-315: Laeuft noch ein Verifikationslauf, keinen
        # zweiten daneben stellen (BL-207) — warten wie die Selbstpruefung.
        # Nur in diesem Zweig; ausfuehrlich in der bash-Fassung.
        if (team_smoke_parallel_lauf) {
            $frist = [int](team_selbstpruefung_wartefrist)
            $w0 = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
            Log "Es läuft noch ein Verifikationslauf ($TEAM_SMOKE_PARALLEL_ZEILE) — die volle Suite wartet bis zu $frist s auf sein Ende (Kit-BL-341, Kit-BL-315) …"
            while ((team_smoke_parallel_lauf) -and (([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - $w0) -lt $frist)) {
                Start-Sleep -Seconds 2
            }
            if (team_smoke_parallel_lauf) {
                Log "⚠ Volle Suite am Ende der $Phase NICHT gemessen — nach $frist s läuft noch ein Verifikationslauf. Ergebnis unbekannt, nicht rot (Kit-BL-207); von Hand nachmessen: $TEAM_SMOKE_TEST"
                return
            }
        }
    } else {
        return
    }
    $ausgabe = Join-Path $logDir "volle-suite-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"
    Log "Volle Suite am Ende der ${Phase}: $TEAM_SMOKE_TEST ($grund) …"
    $t0 = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
    Team-Werkzeug $TEAM_SMOKE_TEST @() *> $ausgabe
    if ($LASTEXITCODE -eq 0) {
        $script:suiteDauer = "$([DateTimeOffset]::UtcNow.ToUnixTimeSeconds() - $t0)"
        $script:suiteDauerQuelle = "volle Suite am Ende der $Phase"
        Log "✓ Volle Suite grün ($($script:suiteDauer) s)."
    } else {
        Log "✗ Volle Suite ROT am Ende der $Phase — das Gate wird gesetzt (Kit-BL-232, Kit-BL-256). Ausgabe: $ausgabe"
        Add-Content -LiteralPath $TEAM_GATE_DATEI -Encoding utf8 -Value ("$(Get-Date -Format 'yyyy-MM-ddTHH:mm:ss') | vollautomatik | volle Suite rot am Ende der $Phase ($TEAM_SMOKE_TEST)")
        # BL-320: siehe vollautomatik.sh — ungeprueft ist nicht gruen, aber
        # die Ursache liegt dann an der Umgebung, und der Bericht sagt das.
        $befund = @(team_smoke_umgebung_befund $TEAM_SMOKE_TEST)
        if ($befund.Count) {
            Log '  Ursache ist die Umgebung, nicht der Code (Kit-BL-320):'
            foreach ($zeile in $befund) { Log "  $zeile" }
        }
    }
}

function Konsolenprobe-Am-Ende {
    # BL-353 (Entscheid des Owners: der Satz UND das Werkzeug, die
    # Vollautomatik ruft es am Ende): Im Feld war die Suite in jedem
    # Rollenlauf gruen und im Terminal des Menschen rot — die Rolle erbte eine
    # Konsole mit abgeschaltetem Strg+C, und eine Lebenspruefung schickte mit
    # os.kill(pid, 0) ein Strg+C. Die Probe faehrt den Smoke-Test einmal in
    # einer EIGENEN Konsole mit eingeschaltetem Strg+C. Rot setzt das Gate:
    # Rot im Terminal des Menschen ist rot. Nur unter Windows, und nur hier —
    # die bash-Bahn liefe dort durch Git Bash, das Strg+C selbst abschaltet.
    if (-not $TEAM_SMOKE_TEST -or -not $IsWindows) { return }
    # Im Trockenlauf faehrt keine Rolle den Smoke-Test — die Probe auch nicht
    # (kit-test.ps1, Schritt 9/9: dort zeigt er auf eine Datei, die es nicht gibt).
    if ($env:TEAM_DRY_RUN -eq '1') {
        Log 'Konsolenprobe übersprungen — Trockenlauf (TEAM_DRY_RUN=1, Kit-BL-353).'
        return
    }
    if (team_gate_rot_seit) {
        Log 'Konsolenprobe übersprungen — das Gate ist schon rot, sie sagte nichts Neues (Kit-BL-353).'
        return
    }
    $ausgabe = Team-Pfad (Join-Path $logDir "konsolenprobe-$(Get-Date -Format 'yyyyMMdd-HHmmss').log")
    Log "Konsolenprobe: $TEAM_SMOKE_TEST in einer eigenen Konsole mit eingeschaltetem Strg+C, wie im Terminal des Menschen (Kit-BL-353) …"
    $erg = team_konsolenprobe $ausgabe
    switch ($erg.Rc) {
        0 { Log "✓ Konsolenprobe: $($erg.Text)" }
        3 {
            Log "✗ Konsolenprobe ROT — das Gate wird gesetzt: $($erg.Text) Ausgabe: $ausgabe"
            Add-Content -LiteralPath $TEAM_GATE_DATEI -Encoding utf8 -Value ("$(Get-Date -Format 'yyyy-MM-ddTHH:mm:ss') | vollautomatik | Konsolenprobe rot ($TEAM_SMOKE_TEST, Kit-BL-353)")
        }
        default { Log "Konsolenprobe lief nicht (Exit $($erg.Rc)) — NICHT geprüft (Kit-BL-353). $($erg.Text)" }
    }
}

function Zielstand-Am-Ende {
    # BL-300: Am Ende des Laufs, vor jeder Handpruefung: Ist das, woran der
    # Mensch gleich prueft, der Stand, der eben gebaut wurde? Ein Befund, kein
    # Gate — rot heisst nicht "der Code ist falsch", sondern "das Ziel ist alt".
    if (-not $TEAM_ZIELSTAND_PRUEFUNG) { return }
    $ausgabe = Join-Path $logDir "zielstand-$(Get-Date -Format 'yyyyMMdd-HHmmss').log"
    Team-Werkzeug $TEAM_ZIELSTAND_PRUEFUNG @() *> $ausgabe
    if ($LASTEXITCODE -eq 0) {
        Log '✓ Zielstand: Das Geprüfte ist das Gebaute (Kit-BL-300).'
    } else {
        Log "✗ Zielstand ROT — vor der Handprüfung den gebauten Stand aufs Ziel bringen (Kit-BL-300). Ausgabe: $ausgabe"
    }
}

function Abbruch-Bericht {
    param([string]$Grund)
    $nr = Kaskaden-Nummer
    Log "--- WIE ES WEITERGEHT ($Grund) ---"
    $offen = @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list') 2>$null |
               Where-Object { $_ -and $_ -notmatch 'erledigt|überholt' })
    # BL-212: Der Satz richtet sich am PHASENSTAND aus, nicht am Beutebuch.
    # Ein leeres Beutebuch heisst "keine Funde", nicht "geprueft" — faellt der
    # Deckel zwischen Ralphs Feierabend und der Red-Team-Phase, ist es leer,
    # WEIL niemand gesucht hat. Der alte Satz schlug in genau diesem Zustand
    # den Closeout einer UNGEPRUEFTEN Kaskade vor. Der Irrtum zeigt in Richtung
    # `fertig`, und das ist die teure Richtung. Fehlt der Zeiger ganz, ist auch
    # Phase 1 nicht durch — der Default 1 ist die sichere Seite.
    $stand = 1
    if (Test-Path -LiteralPath $phasenState) {
        $roh = @(Get-Content -LiteralPath $phasenState)[0]
        if ($roh -match '^\d+$') { $stand = [int]$roh }
    }
    if ($stand -lt 4) {
        Log 'ACHTUNG: Die Phase Red Team wurde NICHT erreicht — diese Kaskade ist UNGEPRUEFT.'
        Log "  Ein leeres Beutebuch heisst hier 'niemand hat gesucht', nicht 'nichts gefunden'."
        Log ("  Kein Closeout, bevor der Sweep gelaufen ist:  $neustart (setzt bei " +
             (Phasen-Name $stand) + " fort)")
    } elseif ($offen.Count) {
        Log 'Offene Funde:'
        foreach ($z in $offen) { Log "    $z" }
        Log "Fixphase fortsetzen:  .\fixphase.cmd$zurufText   (Frank und Axel, mit Deckel und Bremse — Kit-BL-204)"
        Log "Danach der Closeout:  .\team-status.cmd --rollen-abschluss $nr <domaene>"
    } else {
        Log 'Keine offenen Funde — nur der Closeout fehlt:'
        Log "  .\team-status.cmd --rollen-abschluss $nr <domaene>"
    }
    # BL-217: phasengenau statt pauschal. Die alte Zeile versprach eine
    # Semantik, die das Skript nicht hatte.
    if (Test-Path -LiteralPath $phasenState) {
        $vermerkt = @(Get-Content -LiteralPath $phasenState)[0]
        Log ("Ganzen Lauf fortsetzen: $neustart (setzt bei " +
             (Phasen-Name ([int]$vermerkt)) + " fort; --von-vorn beginnt bei Phase 1)")
    } else {
        Log "Ganzen Lauf fortsetzen: $neustart (beginnt bei Phase 1)"
    }
}

# BL-330, BL-333, BL-336: die gemeinsame Startpruefung — Begruendung in
# vollautomatik.sh. Die Logik steht in team/tools/startpruefung.py, fuer beide
# Bahnen gleich; hier wird geloggt und abgebildet: 2 = Abbruch, kein Lauf
# gestartet, nichts gekostet; 3 = Warnungen, die der Abschlussbericht
# wiederholt. Der Fokus eines unterbrochenen Laufs gilt weiter, wenn keiner
# gesetzt ist — ausdruecklich, die letzte Zeile der Pruefung sagt es.
function Startpruefung-Fahren {
    $spArgumente = @('vollautomatik', '--ab-phase', "$($script:abPhase)")
    if (-not $env:TEAM_REDTEAM_FOCUS -and $script:laufFokus) {
        $env:TEAM_REDTEAM_FOCUS = $script:laufFokus
        $spArgumente += '--fokus-uebernommen'
    }
    $script:spAus = @(team_startpruefung $spArgumente)
    $script:spRc = $LASTEXITCODE
    foreach ($z in $script:spAus) { if ("$z") { Log "$z" } }
}

# --pruefen: dieselbe Pruefung wie beim Start, ohne zu starten (Entscheid des
# Owners, 2026-12-04) — Begruendung in vollautomatik.sh. Der Wiederanlauf
# liest nur; Exit wie startpruefung.py.
function Nur-Pruefen {
    $waRc = team_wiederanlauf_pruefen -NurLesen
    if ($waRc -eq 42) {
        Log 'Prüfung ohne Start (--pruefen): Ein Start hielte vor der ersten Rolle an (Kit-BL-326, Einzelheiten darüber) — erst sichten.'
        exit 2
    }
    Startpruefung-Fahren
    $rc = $script:spRc
    if ($rc -eq 0 -and $waRc -eq 3) { $rc = 3 }
    elseif ($rc -notin @(0, 2, 3)) {
        Log "Startprüfung lief nicht (Exit $rc) — NICHT geprüft (Kit-BL-330)."
        exit 1
    }
    $phase = Phasen-Name $script:abPhase
    $weg = Bau-Weg-Zusatz
    switch ($rc) {
        0 { Log "Prüfung ohne Start (--pruefen): nichts zu melden — ein Start begänne bei $phase$weg." }
        3 { Log "Prüfung ohne Start (--pruefen): Warnungen, siehe oben — ein Start liefe trotzdem, ab $phase$weg, und wiederholte sie im Abschlussbericht." }
        2 { Log 'Prüfung ohne Start (--pruefen): Ein Start hielte an, Grund oben.' }
    }
    exit $rc
}

function Bau-Weg-Zusatz {
    # BL-352, BL-354 Ebene 1: Welcher Weg baut, wenn Phase 1 ansteht — fuer die
    # Pruefung ohne Start. Leer, wenn der Lauf erst spaeter beginnt. Dazu die
    # Pruefrollen, die lokal laufen (BL-354, Welle S2).
    # Welle S3: mit `openrouter` und der Herkunft.
    $zusatz = ''
    if ($script:abPhase -le 1) {
        if (team_weg_ist_programm 'ralph') {
            $zusatz = "; der Bau $(team_weg_wort (team_weg_der_rolle 'ralph'))$(Herkunft-Klammer 'ralph'), je Stufe: $TEAM_PROGRAMM_BAU (Kit-BL-352)"
        }
        else { $zusatz = "; der Bau entfernt, über die Agenten-CLI$(Herkunft-Klammer 'ralph')" }
    }
    return $zusatz + (Rollen-Weg-Zusatz)
}

function Rollen-Weg-Zusatz {
    # BL-354, Welle S2: Welche Pruefrollen lokal laufen — leer, wenn keine (der
    # Normalfall sagt nichts Neues, BL-14). Ausfuehrlich in der bash-Fassung.
    $lokal = @()
    $fern = @()
    foreach ($paar in @(@('harry', 2), @('marv', 3), @('frank', 4), @('axel', 4))) {
        if ($script:abPhase -gt $paar[1]) { continue }
        $name = $paar[0].Substring(0, 1).ToUpper() + $paar[0].Substring(1)
        switch (team_weg_der_rolle $paar[0]) {
            'lokal' { $lokal += $name }
            'openrouter' { $fern += $name }
        }
    }
    $zurufKlammer = if ($TEAM_WEG_ZURUF) { "Zuruf --$TEAM_WEG_ZURUF, " } else { '' }
    $text = ''
    if ($lokal.Count) { $text += "; lokal über ihr Programm: $($lokal -join ', ') (${zurufKlammer}Kit-BL-354)" }
    if ($fern.Count) { $text += "; über OpenRouter: $($fern -join ', ') (${zurufKlammer}Kit-BL-354, Welle S3)" }
    return $text
}

Phasen-Zeiger-Lesen
if ($pruefen) { Nur-Pruefen }

# BL-326: Wiederanlauf nach einem abgebrochenen Rollenaufruf — VOR der ersten
# Rolle. Das ist der erste Haken der gemeinsamen Startpruefung (BL-330,
# BL-333, BL-336); deren Pruefungen kommen hier dahinter, nicht an eine
# zweite Stelle. Er kommt zuerst, weil halbe Arbeit sonst als geaenderter
# Plan oder schmutziger Baum fehlgedeutet wird. Die Einzelheiten schreibt der
# Helfer nach stderr; ins Lauf-Log geht die Zeile darunter.
if ((team_wiederanlauf_pruefen) -eq 42) {
    Log "⏸ Lauf angehalten, bevor eine Rolle startet — ein abgebrochener Rollenaufruf hat Änderungen liegen lassen (Kit-BL-326, Einzelheiten darüber). Sichten (committen oder verwerfen), dann $neustart erneut starten. Kein Fehler, State steht."
    exit 42
}

Startpruefung-Fahren
$spAus = $script:spAus
$spRc = $script:spRc
$script:startBefunde = @()
if ($spRc -eq 2) { exit 2 }
if ($spRc -eq 3) {
    $script:startBefunde = @($spAus | Where-Object { "$_" -and "$_" -notmatch '^(Red-Team-Fokus|Wege) beim Start:' })
} elseif ($spRc -ne 0) {
    Log "Startprüfung lief nicht (Exit $spRc) — NICHT geprüft (Kit-BL-330)."
}

# --- Phase 1: Ralph baut die Kaskade ------------------------------------------
if (Phasen-Faellig 1) {
if (team_weg_ist_programm 'ralph') {
    Log "=== PHASE 1: Ralph (Bau der Kaskade, $(team_weg_wort (team_weg_der_rolle 'ralph'))$(Herkunft-Komma 'ralph'): $TEAM_PROGRAMM_BAU) ==="
} elseif (Herkunft-Komma 'ralph') {
    Log "=== PHASE 1: Ralph (Bau der Kaskade, über die Agenten-CLI$(Herkunft-Komma 'ralph')) ==="
} else {
    Log '=== PHASE 1: Ralph (Bau der Kaskade) ==='
}
$rc = Rolle-Starten './ralph.ps1' $zurufArgs
if ($rc -eq 42) {
    Log "⏸ Lauf pausiert (Ralph) — Session-Limit oder abgelaufene Abo-Anmeldung; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316). Danach $neustart erneut starten. Kein Fehler, kein Datenverlust (State steht)."
    exit 42
}
if ($rc -eq 2) {
    # BL-333: Ralph hat nicht begonnen — der Plan liegt nicht im Git oder
    # weicht vom HEAD ab. Kein "Fehler (1)": Gekostet hat das nichts. BL-352:
    # ebenso eine Programm-Stufe, die vorab abgelehnt ist — womoeglich nach
    # schon gebauten Stufen, deshalb "die Stufe".
    Log 'Ralph hat die Stufe nicht begonnen (Exit 2, Grund darüber) — kein Aufruf, nichts gekostet (Kit-BL-333, Kit-BL-352).'
    exit 2
}
if ($rc -eq 47) {
    # BL-352: Eigener Ausgang, kein "Fehler" — ausfuehrlich in
    # vollautomatik.sh. Kein Gate, kein Rueckfall auf die CLI.
    $stufeArt = if ((team_weg_der_rolle 'ralph') -eq 'openrouter') { 'Stufe über OpenRouter' } else { 'Lokale Stufe' }
    Log "⚠ $stufeArt nicht quittiert (Kit-BL-352) — Lauf gestoppt, der Mensch entscheidet: Bericht des Programms im Log von Ralph (darüber). Nichts zurückgerollt, kein Rückfall."
    exit 47
}
if ($rc -eq 43) {
    # BL-41: Eigener Ausgang neben 0/1/42 — Ralphs Meldung nennt bereits den
    # Pruefweg. Hier NICHT als "Fehler" protokollieren: Der Lauf stoppt, aber
    # die bezahlte Arbeit ist mit hoher Wahrscheinlichkeit fertig, und ein
    # generisches "endete mit Fehler" hat im Feld viermal zum Neubau statt zum
    # Nachsehen gefuehrt (19,47 USD).
    Log '⚠ Stufe fertig, Quittung fehlt (Kit-BL-41) — Lauf gestoppt. NICHT neu bauen, bevor die von Ralph genannten zwei Prüfungen gelaufen sind.'
    exit 43
}
if ($rc -eq 45) {
    # BL-327: Die Stufe ist gebaut und quittiert, ihr Commit traegt ein
    # Steuerzeichen. Kein "Fehler" im Log, aus demselben Grund wie bei 43:
    # Ein Neubau zahlte die fertige Stufe ein zweites Mal.
    Log "⚠ Stufe gebaut, aber Steuerzeichen im Ergebnis (Kit-BL-327) — Lauf gestoppt. NICHT neu bauen: die von Ralph genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann $neustart erneut starten."
    exit 45
}
if ($rc -ne 0) {
    Log "Ralph endete mit Fehler ($rc) — Vollautomatik stoppt, Mensch gefragt."
    exit 1
}
# Erst JETZT ist Phase 1 durch — der Zeiger nennt immer die naechste Phase,
# nie die laufende. Ein Abbruch mittendrin faellt damit auf Phase 1 zurueck.
Phasen-Naechste 2
Voller-Smoke-Am-Phasenende 'Bauphase'
if (-not (Budget-Ok)) { Abbruch-Bericht 'Budget-Deckel'; exit 1 }
} else {
    Log '=== PHASE 1: Ralph — uebersprungen (Faden aufgenommen, Kit-BL-217) ==='
}

# --- Phase 2+3: Red-Team-Sweeps -----------------------------------------------
# BL-296: Der Stand VOR dem ersten Durchgang — ein zweiter Durchgang mit
# eigenem Fokus prueft denselben Bereich (siehe unten).
$vorherStand = @{}
foreach ($rolle in @('harry', 'marv')) {
    $vorherStand[$rolle] = if (Test-Path ".$rolle-state") { ((Get-Content -Raw ".$rolle-state") -replace '\s', '') } else { '-' }
    if (-not $vorherStand[$rolle]) { $vorherStand[$rolle] = '-' }
}
$phaseNr = 1
foreach ($rolle in @('harry', 'marv')) {
    $phaseNr++
    if (-not (Phasen-Faellig $phaseNr)) {
        Log "=== PHASE Red Team: $rolle — uebersprungen (Faden aufgenommen, Kit-BL-217) ==="
        continue
    }
    if (team_weg_ist_programm $rolle) {
        Log "=== PHASE Red Team: $rolle ($(team_weg_wort (team_weg_der_rolle $rolle))$(Herkunft-Komma $rolle), Fokus aus dem fokus-Zaun des Plans) ==="
    } elseif (Herkunft-Komma $rolle) {
        Log "=== PHASE Red Team: $rolle (über die Agenten-CLI$(Herkunft-Komma $rolle)) ==="
    } else {
        Log "=== PHASE Red Team: $rolle ==="
    }
    $rc = Rolle-Starten "./$rolle.ps1" $zurufArgs
    switch ($rc) {
        0 { Log "$rolle hat einen Sweep abgeschlossen."; Beutebuch-Lint-Nach $rolle }
        3 { Log "${rolle}: nichts Neues zu prüfen." }
        42 {
            Log "⏸ Lauf pausiert ($rolle) — Session-Limit, abgelaufene Abo-Anmeldung oder (über das Programm) ein Modell, das nicht erreichbar war; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316, Kit-BL-354). Danach $neustart erneut starten. Kein Fehler, kein Datenverlust (State steht)."
            exit 42
        }
        # BL-354: Der lokale Sweep hat nicht begonnen, oder er ist nicht
        # quittiert — ausfuehrlich in der bash-Fassung.
        2 {
            Log "$rolle hat den Sweep nicht begonnen (Exit 2, Grund darüber) — nichts gekostet (Kit-BL-354)."
            exit 2
        }
        47 {
            Log "⚠ $rolle über das Programm nicht quittiert (Kit-BL-354) — Lauf gestoppt, der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt, kein Rückfall."
            exit 47
        }
        default {
            Log "$rolle endete mit ECHTEM Fehler (${rc}: is_error/Guard-Verletzung/Aufruf-Fehlschlag — ein bloß fehlendes Promise bei sauberem Fund liefert bereits 0) — Vollautomatik stoppt."
            exit 1
        }
    }
    Phasen-Naechste ($phaseNr + 1)
    if (-not (Budget-Ok)) { Abbruch-Bericht 'Budget-Deckel'; exit 1 }
}

# BL-296: Die Pruefdichte an das Bauvolumen koppeln. Ein zweiter Durchgang je
# Angreifer, mit EIGENEM Fokus (TEAM_REDTEAM_FOCUS_2) ueber denselben Bereich
# — nur auf Ansage, und nur wenn die Sweeps in DIESEM Lauf gelaufen sind.
if ($env:TEAM_REDTEAM_FOCUS_2 -and (Phasen-Faellig 3)) {
    $fokusErst = $env:TEAM_REDTEAM_FOCUS
    foreach ($rolle in @('harry', 'marv')) {
        Log "=== PHASE Red Team: $rolle — zweiter Durchgang (eigener Fokus, Kit-BL-296) ==="
        $env:TEAM_REDTEAM_FOCUS = $env:TEAM_REDTEAM_FOCUS_2
        $env:TEAM_REDTEAM_ZWEITER_DURCHGANG = $vorherStand[$rolle]
        try {
            $rc = Rolle-Starten "./$rolle.ps1" $zurufArgs
        } finally {
            $env:TEAM_REDTEAM_FOCUS = $fokusErst
            Remove-Item Env:TEAM_REDTEAM_ZWEITER_DURCHGANG -ErrorAction SilentlyContinue
        }
        switch ($rc) {
            0 { Log "$rolle hat den zweiten Durchgang abgeschlossen."; Beutebuch-Lint-Nach "$rolle (2. Durchgang)" }
            3 { Log "${rolle}: im zweiten Durchgang nichts zu prüfen." }
            42 {
                Log "⏸ Lauf pausiert ($rolle, 2. Durchgang) — Session-Limit oder abgelaufene Abo-Anmeldung; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316). Danach $neustart erneut starten."
                # BL-706: Der Zeiger steht schon auf den Fix-Runden; der
                # bestellte zweite Durchgang fiel nach dem Neustart still weg.
                Log '  Der Neustart beginnt bei den Fix-Runden, der zweite Durchgang entfällt dann. Willst du ihn noch, vorher:'
                foreach ($offen in @('harry', 'marv')) {
                    if ($rolle -eq 'marv' -and $offen -eq 'harry') { continue }
                    $fokus2 = $env:TEAM_REDTEAM_FOCUS_2 -replace "'", "''"
                    Log ("    `$env:TEAM_REDTEAM_FOCUS = '$fokus2'; " +
                         "`$env:TEAM_REDTEAM_ZWEITER_DURCHGANG = '$($vorherStand[$offen])'; .\$offen.cmd")
                }
                exit 42
            }
            # BL-687: dieselben Ausgaenge wie im ersten Durchgang (BL-354).
            2 {
                Log ("$rolle hat den zweiten Durchgang nicht begonnen (Exit 2, Grund darüber) — " +
                     'nichts gekostet (Kit-BL-354).')
                exit 2
            }
            47 {
                Log ("⚠ $rolle über das Programm nicht quittiert (2. Durchgang, Kit-BL-354) — Lauf gestoppt, " +
                     'der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt, kein Rückfall.')
                exit 47
            }
            default {
                Log "$rolle endete im zweiten Durchgang mit ECHTEM Fehler ($rc) — Vollautomatik stoppt."
                exit 1
            }
        }
        if (-not (Budget-Ok)) { Abbruch-Bericht 'Budget-Deckel'; exit 1 }
    }
}
Phasen-Naechste 4

# --- Phase 4: Fix-Runden (Frank <-> Axel) -------------------------------------
# Auslauf-Bremse: Ein Fund kann ueber viele Runden hinweg IMMER WIEDER einen
# Fehlversuch produzieren (getan=1, aber kein echter Fortschritt) —
# TEAM_MAX_RUNDEN allein deckelt das nur grob (bis zu 12 teure Runden).
# STAGNATION zaehlt Runden OHNE Fortschritt und bricht frueh und benannt ab.
$fixLokal = ''
if (team_weg_ist_programm 'frank') { $fixLokal += "; Frank $(team_weg_wort (team_weg_der_rolle 'frank'))$(Herkunft-Klammer 'frank')" }
if (team_weg_ist_programm 'axel') { $fixLokal += "; Axel $(team_weg_wort (team_weg_der_rolle 'axel'))$(Herkunft-Klammer 'axel')" }
Log "=== PHASE 4: Fix-Runden (max $maxRunden, Auslauf-Bremse ab $stagnationMax Leerlauf-Runden in Folge$fixLokal) ==="
Fix-Start-Merken
$runde = 0
$stagnation = 0
# BL-376: Merker fuer "nichts mehr zu tun" — die Rundenlimit-Warnung kam auch
# nach einem regulaeren Ende in der letzten erlaubten Runde.
$leergelaufen = 0
while ($runde -lt $maxRunden) {
    $runde++
    $getan = 0
    $fortschritt = 0
    $vorher = (@(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list')) -join "`n")

    $rc = Rolle-Starten './frank.ps1' $zurufArgs
    switch ($rc) {
        0 { $getan = 1; $fortschritt = 1; Log "Runde ${runde}: Frank hat einen Fund gefixt." }
        3 { }
        # BL-210: Ein unbrauchbarer Auftrag ist NICHT dasselbe wie "nichts zu
        # tun". Er zaehlt wie ein Fehlversuch (kein break) und laeuft in die
        # Stagnations-Bremse, statt die Fix-Phase stumm zu beenden.
        5 {
            $getan = 1
            Log "Runde ${runde}: Frank hat den Fund am Kopf der Warteschlange abgelehnt, der Grund steht darüber (Kit-BL-210) — meist ist sein Auftrag unbrauchbar, dann gehoert der Fundblock nachgebessert. Dahinter liegende Funde bleiben ungesehen, solange er dort steht."
        }
        42 {
            Log "⏸ Lauf pausiert (Frank) — Session-Limit oder abgelaufene Abo-Anmeldung; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316). Danach $neustart erneut starten. Kein Fehler, kein Datenverlust (State steht)."
            exit 42
        }
        # BL-214: derselbe vierte Ausgang wie bei Ralph, dieselbe Behandlung.
        43 {
            Log '⚠ Fix fertig, Quittung fehlt (Kit-BL-41/Kit-BL-214) — Lauf gestoppt. NICHT neu starten, bevor die von Frank genannten Prüfungen gelaufen sind.'
            exit 43
        }
        # BL-327: Fix fertig, Fund erledigt, aber das Ergebnis traegt ein
        # Steuerzeichen. Als Fehlversuch (default) liefe die Fix-Phase weiter
        # bis "beendet" — genau der Ausgang aus BL-341.
        45 {
            Log "⚠ Fix fertig, aber Steuerzeichen im Ergebnis (Kit-BL-327) — Lauf gestoppt. Der Fund bleibt erledigt; die von Frank genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann $neustart erneut starten."
            exit 45
        }
        # BL-372: Der Fund braucht den Menschen — ein Ausgang, kein Halt. Der
        # Status hat sich bewegt (Fortschritt), die naechste Runde nimmt den
        # naechsten Fund, der Bericht nennt diesen. Ausfuehrlich in der
        # bash-Fassung.
        46 { $getan = 1; $fortschritt = 1; Log "Runde ${runde}: Frank hat einen Fund an den Menschen eskaliert (Kit-BL-372) — weiter mit dem nächsten; der Abschlussbericht nennt ihn." }
        # BL-354: Frank lokal hat nicht begonnen oder ist nicht quittiert —
        # beides trifft jeden weiteren Fund genauso.
        2 {
            Log 'Frank hat nicht begonnen (Exit 2, Grund darüber) — Lauf gestoppt, nichts gekostet (Kit-BL-354).'
            exit 2
        }
        47 {
            Log '⚠ Frank über das Programm nicht quittiert (Kit-BL-354) — Lauf gestoppt, der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt.'
            exit 47
        }
        default { $getan = 1; Log "Runde ${runde}: Frank-Fehlversuch (ggf. Eskalation an Axel)." }
    }
    if ($getan -eq 1) { Beutebuch-Lint-Nach "Frank (Runde $runde)" }
    if (-not (Budget-Ok -Kulanz)) { Abbruch-Bericht 'Budget-Deckel'; exit 1 }

    # Axel nur rufen, wenn ein Fall auf ihn wartet.
    Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', 'an Axel übergeben') 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        $rc = Rolle-Starten './axel.ps1' $zurufArgs
        switch ($rc) {
            0 { $getan = 1; $fortschritt = 1; Log "Runde ${runde}: Axel hat eine Ermittlungsakte geliefert." }
            3 { }
            42 {
                Log "⏸ Lauf pausiert (Axel) — Session-Limit, abgelaufene Abo-Anmeldung oder (über das Programm) ein Modell, das nicht erreichbar war; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316, Kit-BL-354). Danach $neustart erneut starten. Kein Fehler, kein Datenverlust (State steht)."
                exit 42
            }
            # BL-354: Axel lokal gibt einen Fall an den Menschen — ein Ausgang
            # wie Franks 46, kein Fehler. Ausfuehrlich in der bash-Fassung.
            46 { $getan = 1; $fortschritt = 1; Log "Runde ${runde}: Axel hat einen Fund an den Menschen gegeben (Kit-BL-372, Kit-BL-354) — weiter mit dem nächsten; der Abschlussbericht nennt ihn." }
            2 {
                Log 'Axel hat nicht begonnen (Exit 2, Grund darüber) — Lauf gestoppt, nichts gekostet (Kit-BL-354).'
                exit 2
            }
            47 {
                Log '⚠ Axel über das Programm nicht quittiert (Kit-BL-354) — Lauf gestoppt, der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt.'
                exit 47
            }
            default { $getan = 1; Log "Runde ${runde}: Axel-Fehler ($rc) — Fall bleibt offen." }
        }
        Beutebuch-Lint-Nach "Axel (Runde $runde)"
        if (-not (Budget-Ok -Kulanz)) { Abbruch-Bericht 'Budget-Deckel'; exit 1 }
    }

    if ($getan -eq 0) {
        Log "Runde ${runde}: nichts mehr zu tun — Fix-Phase beendet."
        Offene-Funde-Melden
        $leergelaufen = 1
        break
    }

    $nachher = (@(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list')) -join "`n")
    if ($fortschritt -eq 0 -and $vorher -eq $nachher) {
        $stagnation++
        Log "Runde ${runde}: kein Fix/keine neue Akte/kein Statuswechsel — Stagnation $stagnation/$stagnationMax."
    } else {
        $stagnation = 0
    }

    if ($stagnation -ge $stagnationMax) {
        $stuck = '?'
        foreach ($status in @('an Frank übergeben', 'Fix-Plan liegt vor', 'an Axel übergeben')) {
            $kandidat = Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', $status) 2>$null
            if ($LASTEXITCODE -eq 0 -and $kandidat) { $stuck = ([string]$kandidat).Trim(); break }
        }
        Log "⛔ Fix-Phase stagniert: $stuck macht seit $stagnation Runden keinen Fortschritt — Mensch prüfen. Lauf gestoppt, um Leerlaufkosten zu vermeiden."
        Abbruch-Bericht 'Stagnation'
        exit 1
    }
}
if ($runde -ge $maxRunden -and -not $leergelaufen) {
    Log "WARNUNG: Rundenlimit ($maxRunden) erreicht — evtl. offene Funde, Mensch prüfen."
}

# --- Abschluss ----------------------------------------------------------------
# Der Zeiger ueberlebt genau die Abbrueche: Hier, am regulaeren Ende, faellt er
# weg, damit der naechste Aufruf wieder eine ganze Kaskadenrunde faehrt.
# BL-210 (3): Der Bericht wird ehrlich. Endet die Fix-Phase mit Funden, die
# weiter auf Frank warten, ist das eine ANDERE Aussage als "nichts mehr zu
# tun" — im Feld hat sich der Lauf genau deshalb wie ein sauberer Abschluss
# gelesen.
$frankRest = @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list') 2>$null |
               Where-Object { $_ -match 'an Frank übergeben|Fix-Plan liegt vor' }).Count
if ($frankRest -gt 0) {
    Log "WARNUNG: $frankRest Fund(e) warten weiter auf Frank — die Fix-Phase ist NICHT leergelaufen."
    Log '  Steht ein unbrauchbarer Fundblock am Kopf der Warteschlange, bleibt alles dahinter ungesehen (Kit-BL-210).'
    Log '  Naechster Schritt:  .\frank.cmd   (nennt den Block, der nachgebessert gehoert)'
}

Voller-Smoke-Am-Phasenende 'Fix-Phase'
Zielstand-Am-Ende
Konsolenprobe-Am-Ende
Remove-Item -LiteralPath $phasenState -Force -ErrorAction SilentlyContinue
Remove-Item -LiteralPath $fixStartDatei -Force -ErrorAction SilentlyContinue
Log '=== ABSCHLUSSBERICHT ==='
# BL-338: Der Bericht erfaehrt, welches Lauf-Log das eigene ist — sonst
# zitierte er die Zeilen, die Rolle-Starten gerade aus ihm ins Log schreibt,
# als "letzte 3 Zeilen". Nur fuer diesen einen Aufruf: Die Rollen erben die
# Variable nicht, und in einer Sitzung, die dieses Skript direkt startet
# (fixphase.ps1 tut das mit `&`), bliebe sie sonst stehen — der naechste
# Bericht von Hand liesse den Abschnitt weg (dieselbe Falle wie Kit-BL-284).
$env:TEAM_LAUF_LOG = Team-Pfad $laufLog
try {
    # BL-354, Welle S3: Der Bericht nennt die Wege DIESES Laufs — mit seinem Zuruf.
    Rolle-Starten './team-status.ps1' $zurufArgs | Out-Null
} finally {
    Remove-Item Env:TEAM_LAUF_LOG -ErrorAction SilentlyContinue
}
# BL-240: Betrag und Aufzaehlung darunter beschreiben jetzt DIESELBE Menge —
# alle Rollen dieses Laufs. Vorher stand ueber einer Liste aus dem Ralph-
# Ordner (egal aus welchem Lauf) ein Betrag ueber alle Rollen dieses Laufs; im
# Feld 18,86 USD ueber Logs, die 15,40 ergaben, waehrend die Kaskade 21,91
# gekostet hatte. Wer die falsche Zahl nahm, buchte falsch.
Log "Dieser Lauf: $(Lauf-Kosten) USD — alle Rollen DIESES Laufs (Deckel $budgetUsd). Gesamt-Kontostand: $(Kontostand-Gesamt) USD."
# BL-37: Das Turn-Profil ist die Diagnose des Stufenschnitts und steht bereits
# in jedem Log — viele kurze Turns heissen Nacharbeit (Planfehler), wenige lange
# Urteilsarbeit (richtig geschnitten). Im Feld lief eine als "einfacher"
# angesetzte Stufe mit 87 Turns in 13 Minuten auf das Doppelte ihres Ansatzes,
# waehrend die teureren Nachbarstufen 47/57 Turns ueber 17 Minuten brauchten.
foreach ($z in @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('turns', '.ralph-logs', '.team-logs', '.ralph-logs/archiv', '.team-logs/archiv', '--since', "$laufStart") 2>$null)) {
    if ($z) { Log "  $z" }
}
# BL-240 (c): Eine Kaskade kann ueber ZWEI Laeufe gebaut sein (vierter
# Ausgang, Deckel) — dann ist keine der Zahlen oben die ganze Kaskade.
if (Test-Path .ralph-plan) {
    $planPfad = ((Get-Content -Raw .ralph-plan) -replace '\s+$', '')
    $beginn = @(& git log --diff-filter=A --format=%ct -- $planPfad 2>$null | Where-Object { $_ }) | Select-Object -Last 1
    if ($beginn) {
        $bisher = team_kosten_seit $beginn @('.ralph-logs', '.team-logs', '.ralph-logs/archiv', '.team-logs/archiv')
        Log "Kaskade $(Kaskaden-Nummer) bisher: $bisher USD — alle Rohlogs seit ihrem Beginn, über alle Läufe (Kit-BL-240)."
    }
}
# BL-250: Mit welchem Auftrag die Sweeps liefen. Ein verfallener Fokus war bis
# hierher eine Logzeile mitten im Lauf — und ein Sweep ohne Auftrag sieht aus
# wie ein gegluekter.
foreach ($rolle in @('harry', 'marv')) {
    $datei = ".team-logs/fokus-$rolle.txt"
    if (-not (Test-Path $datei)) { continue }
    $mtime = [DateTimeOffset]::new((Get-Item $datei).LastWriteTimeUtc).ToUnixTimeSeconds()
    if ($mtime -lt $laufStart) { continue }
    Log "Red Team: $rolle — Fokus $(@(Get-Content $datei)[0])"
}
# BL-299: Die Abdeckungszeilen der Sweeps — was geprueft wurde, auch ohne Fund.
$abdeckung = @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('abdeckung', '.team-logs', '--since', "$laufStart") 2>$null | Where-Object { $_ })
if ($abdeckung.Count) {
    Log 'Red Team — Abdeckung je Fokus-Punkt (Kit-BL-299):'
    foreach ($z in $abdeckung) { Log "  $z" }
}
# BL-316: Was ueber die API lief, steht danach unter `api` — mit Grund, sonst
# verrutscht die Kostenachse still.
# BL-360 (4): Die Dauer der Suite steht im Bericht — die eigene Messung am
# Phasenende, sonst der juengste Zwei-Schritt-Lauf, sonst "unbekannt".
# Ausfuehrlich in der bash-Fassung.
if ($TEAM_SMOKE_TEST) {
    $dauer = $script:suiteDauer
    $dauerQuelle = $script:suiteDauerQuelle
    if (-not $dauer) {
        $dauer = team_smoke_letzte_dauer
        $dauerQuelle = 'jüngster Lauf über den Zwei-Schritt-Weg'
    }
    $frist = 600
    if ("$TEAM_SMOKE_TEST_TIMEOUT" -match '^\d+$') { $frist = [int]"$TEAM_SMOKE_TEST_TIMEOUT" }
    if (-not $dauer) {
        Log 'Suite-Dauer: unbekannt — Läufe im Vordergrund hinterlassen keine Dauer (Kit-BL-360).'
    } else {
        Log "Suite-Dauer: zuletzt $dauer s ($dauerQuelle), Frist TEAM_SMOKE_TEST_TIMEOUT $frist s (Kit-BL-360)."
        if ($frist -gt 0 -and ([int]$dauer * 100) -ge ($frist * 75)) {
            Log '⚠ Die Suite braucht mehr als 75 % der Frist — wächst sie weiter, reißt sie sie (Kit-BL-232, Kit-BL-360). Jetzt planen: TEAM_SMOKE_TEST_SCHNELL für die Stufen oder die Frist anheben.'
        }
    }
}
$fallbacks = @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('fallbacks', '.ralph-logs', '.team-logs', '.ralph-logs/archiv', '.team-logs/archiv', '--since', "$laufStart") 2>$null | Where-Object { $_ })
if ($fallbacks.Count) {
    Log 'API-Fallbacks dieses Laufs — echt abgerechnet, nicht im Abo (Kit-BL-316):'
    foreach ($z in $fallbacks) { Log "  $z" }
}
# BL-330: Was die Startpruefung gewarnt hat, steht hier noch einmal — die
# Zeile vor Phase 1 liegt sonst Stunden zurueck (dieselbe Lehre wie BL-250).
if ($script:startBefunde.Count) {
    Log 'Die Startprüfung hat gewarnt (Kit-BL-330, Kit-BL-333, Kit-BL-336):'
    foreach ($z in $script:startBefunde) { Log "  $z" }
}
if ($script:lintBefunde.Count) {
    Log "Beutebuch-Lint meldete im Lauf Mängel (Kit-BL-254) — vor dem Closeout ansehen: $TEAM_BEUTEBUCH_TOOL lint"
    foreach ($z in $script:lintBefunde) { Log "  $z" }
}
Offene-Funde-Melden
# BL-372: Was auf den Menschen wartet, und was fehlt — ein Fund auf 'an Mensch
# eskaliert' stand im Feld still im Beutebuch, und der Lauf las sich fertig.
$menschFunde = @(@(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list', '--stand') 2>$null) |
                 Where-Object { $_ -and (($_ -split "`t")[1] -like 'an Mensch eskaliert*') })
if ($menschFunde.Count) {
    Log "$($menschFunde.Count) Fund(e) warten auf den Menschen (Kit-BL-372) — die Fix-Phase hat sie übergangen, nicht gelöst:"
    foreach ($z in $menschFunde) {
        $sp = $z -split "`t"
        $stand = if ($sp.Count -ge 3 -and $sp[2]) { $sp[2] } else { '(keine Stand-Zeile; was fehlt, steht in Franks Log)' }
        Log "  $($sp[0]) — $stand"
    }
}
# BL-369: Die CHANGELOG-Eintraege aller Rollen dieses Laufs, gesammelt — ein
# Hinweis, kein Gate. Ausfuehrlich in der bash-Fassung.
if ($laufStartHead) {
    foreach ($z in @(team_changelog_pruefen -Zurueck 'vollautomatik' $laufStartHead)) { Log $z }
}
# BL-255 (c): Eine planmaessig ausgelassene Stufe wird GETRENNT gezaehlt.
# "4 genommen, 1 planmaessig uebersprungen" ist eine andere Aussage als
# "5 genommen" - und ohne diese Zeile stuende nirgends, dass eine Stufe
# ueberhaupt ausgelassen wurde.
if (Test-Path '.ralph-uebersprungen') {
    $ausgelassen = @(Get-Content '.ralph-uebersprungen' |
                     Where-Object { $_ -match '^\d+$' } |
                     ForEach-Object { [int]$_ } | Sort-Object -Unique)
    if ($ausgelassen.Count) {
        Log ("Planmäßig übersprungen: Stufe $($ausgelassen -join ', ') (Kit-BL-255) — " +
             "Abbruchbedingung des Plans, jeweils committet. Der vierte Ausgang " +
             "wurde dafür NICHT gemeldet.")
    }
}

# BL-256: Der Lauf darf sich nicht als fertig melden, solange das Gate aus ist.
#
# Im Feld hat jede beteiligte Rolle sich regelkonform verhalten - der Fix
# scheiterte nicht an fremdem Flackern (BL-205), der Beifang wurde als eigener
# Fund erfasst (Finder != Fixer), die Fixphase fragte nach 'an Frank
# uebergeben' und fand nichts. Der Abschlussbericht meldete den Lauf als
# fertig, waehrend der Baum seit einer Stunde rot war.
#
# Die Regel bleibt unangetastet; was fehlte, ist ihre GEGENRICHTUNG. Gelesen
# wird hier, geschrieben haben es die Rollen (BL-256 im Prompt-Baustein).
$gateZeile = team_gate_rot_seit
if ($gateZeile) {
    Log '=== LAUF BEENDET — GATE ROT ==='
    Log "  Erste Meldung: $gateZeile"
    foreach ($z in @(Get-Content $TEAM_GATE_DATEI | Where-Object { $_.Trim() })) {
        Log "    $z"
    }
    Log '  Der Bau ist gelaufen, aber die Suite war es nicht — ein Lauf, der'
    Log '  sich hier als fertig meldete, hätte ein rotes Gate überdeckt (Kit-BL-256).'
    Log '  Nächster Schritt: den roten Baum reparieren. Ist er grün, gehört'
    Log "  $TEAM_GATE_DATEI gelöscht — dann meldet sich der nächste Lauf wieder normal."
    Log 'Vollautomatik beendet — Gate ROT.'
    exit 44
}

Log 'Vollautomatik beendet.'
