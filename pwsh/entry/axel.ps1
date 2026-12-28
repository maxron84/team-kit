# Bahn: pwsh | Gegenstueck: axel.sh
<#
  axel.ps1 — Axel Foley, Read-Only Forensiker, automatisch gerufen.
  Nimmt EINEN Fall mit Status 'an Axel übergeben', erstellt eine
  Ermittlungsakte (Root-Cause + Fix-Plan) und gibt an Frank zurueck
  (Status -> 'Fix-Plan liegt vor'). Ein Fall pro Aufruf.

  Read-Only wie das Red Team: darf NUR den Plan-Ordner schreiben (Guard
  Linie 3). Axel denkt, Frank tippt. Startet NIE von selbst im Dauer-Loop.

  Modell: TEAM_MODEL_STRONG (Default opus). Auth auch bei Axel Abo-first mit
  API-Fallback.
  Exit: 0 = Akte erstellt · 3 = kein Axel-Fall · 1 = Fehler/Guard-Bruch
        42 = Session-Limit oder Abo-Anmeldung abgelaufen
        Lokal (TEAM_WEG_AXEL=lokal, BL-354) ermittelt das Programm aus
        TEAM_PROGRAMM_AXEL, bei openrouter dasselbe Programm ueber
        OpenRouter (Welle S3); dazu: 46 = der Fund ging an den Menschen ·
        42 = das Modell war nicht erreichbar · 2 = vorab abgelehnt, ein
        unbekanntes Argument oder ein unbekannter Weg · 47 = nicht
        quittiert (auch: lokal bestellt und ueber OpenRouter gelaufen)
  Aufruf: .\axel.cmd [--lokal | --openrouter | --entfernt]
          Der Zuruf ersetzt TEAM_WEG_AXEL fuer diesen Lauf (BL-354, Welle
          S3); --hilfe zeigt diesen Kopf.
#>
$ErrorActionPreference = 'Stop'
# BL-122: Seit PowerShell 7.4 ist $PSNativeCommandUseErrorActionPreference
# standardmaessig $true — ein Exit-Code != 0 aus einem NATIVEN Befehl ist damit
# ein TERMINIERENDER Fehler und nicht mehr nur ein Wert in $LASTEXITCODE. Diese
# Bahn ist durchgehend fuer den klassischen Vertrag geschrieben: aufrufen,
# $LASTEXITCODE lesen, entscheiden. Ohne diese Zeile ist jede dieser
# Entscheidungen unerreichbar — der Abbruch kommt vorher.
$PSNativeCommandUseErrorActionPreference = $false
Set-Location $PSScriptRoot
Import-Module ./team/lib.psm1 -Force -DisableNameChecking
# BL-223: Dieses Skript kannte keine Argumente — bis 2.13.1 hat es sie deshalb
# NIE GELESEN, und `--hilfe` startete einen bezahlten Rollenlauf.
# Seit Welle S3 (BL-354) nimmt es den Zuruf eines Wegs, sonst nichts.
$bedienung = Team-BedienungPruefen $args $PSCommandPath -MitZuruf
if ($bedienung -ge 0) { exit $bedienung }
if (-not (team_weg_pruefen 'axel')) { exit 2 }

if (-not (team_lock 'axel')) { exit 1 }

# Zwei-Schwellen-Modell (HM-32): Axel ist wie Frank ein iterierendes
# "Sorgenkind". Soft-Cap = nur Hinweis (die Akte bleibt gueltig, wenn sie
# bereits bezahlt ist); erst der Hard-Cap bricht ab.
$axelBudget = if ($env:AXEL_BUDGET_USD) { $env:AXEL_BUDGET_USD } else { $TEAM_ROLE_BUDGET_USD }
$axelHardcap = if ($env:AXEL_HARDCAP_USD) { $env:AXEL_HARDCAP_USD } else { $TEAM_ROLE_HARDCAP_USD }
$logDir = '.team-logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$whitelist = $TEAM_WHITELIST_AXEL

$hm = (Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', 'an Axel übergeben') 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $hm) {
    [Console]::Out.WriteLine("[axel] Kein Fall mit Status 'an Axel übergeben' — nichts zu tun.")
    exit 3
}
$hm = ([string]$hm).Trim()

# BL-354, Welle S2: Ist Axel auf `lokal` gestellt, ermittelt das Programm aus
# TEAM_PROGRAMM_AXEL statt der CLI — ausfuehrlich in axel.sh. Akte und Status
# committet das Programm; lokal hat Axel die Zone des Red Teams (Test- und
# Plan-Ordner), weil das Programm einen Test neu schreiben kann, wenn die
# Ursache dort liegt. Exit 7 des Programms heisst: an den Menschen (46).
if (team_weg_ist_programm 'axel') {
    $wegAxel = team_weg_der_rolle 'axel'
    $wegWort = team_weg_wort $wegAxel
    [Console]::Out.WriteLine("=== Axel: Ermittlung zu $hm $wegWort ($(team_weg_quelle_text 'axel'); Programm: $TEAM_PROGRAMM_AXEL) ===")
    $outLokal = team_log_frei (Join-Path $logDir "axel-$hm-$wegAxel-$(Get-Date -Format 'yyyyMMdd-HHmmss').json")
    team_raw_begin
    $stashVorher = team_stash_anzahl
    $rcLokal = team_programmrolle 'axel' $outLokal @('--hm', $hm)
    team_raw_pruefen 'axel' | Out-Null
    team_stash_pruefen 'axel' $stashVorher
    if ($TEAM_LAST_COST -and "$TEAM_LAST_COST" -ne '0') {
        [Console]::Out.WriteLine("Axel: $hm kostete $TEAM_LAST_COST USD (das Programm lief über OpenRouter).")
    }
    $statusLokal = ''
    foreach ($z in @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list'))) {
        $sp = $z -split "`t"
        if ($sp.Count -ge 2 -and $sp[0] -eq $hm) { $statusLokal = $sp[1] }
    }
    if ($rcLokal -eq 0) {
        [Console]::Out.WriteLine("[axel] $hm $wegWort ermittelt — Status: $statusLokal.")
        exit 0
    } elseif ($rcLokal -eq 46) {
        Team-Fehler "[axel] $hm an den Menschen gegeben — Status: $statusLokal (Kit-BL-372, Kit-BL-354). Die Fix-Phase nimmt den nächsten Fund."
        exit 46
    } elseif ($rcLokal -eq 1) {
        Team-Fehler "[axel] $hm ${wegWort}: keine Akte — der Fall bleibt (Status: $statusLokal). Die Antwort des Programms steht im Log: $outLokal"
        exit 1
    } elseif ($rcLokal -eq 42) {
        Team-Fehler "[axel] Das Programm erreichte sein Modell nicht ($wegWort) — Ermittlung pausiert. Der Status bleibt (Kit-BL-354)."
        exit 42
    } elseif ($rcLokal -eq 47) {
        Team-Fehler "[axel] $hm $wegWort NICHT quittiert — Exit 47 (Kit-BL-354). Nichts zurückgerollt, kein Rückfall auf die CLI."
        Team-Fehler "  Der Bericht steht darüber und im Log: $outLokal (die ganze Ausgabe daneben, .ausgabe)."
        exit 47
    }
    exit $rcLokal
}

[Console]::Out.WriteLine("=== Axel: Ermittlung zu $hm (Modell $TEAM_MODEL_STRONG, Budget $axelBudget USD) ===")
$out = Join-Path $logDir "axel-$hm-$(Get-Date -Format 'yyyyMMdd-HHmmss').json"
$axNr = 1
if (Test-Path $TEAM_ERMITTLUNGSAKTEN) {
    $axNr = @(Get-ChildItem -Path $TEAM_ERMITTLUNGSAKTEN -Filter 'AX-*.md' -Recurse -File -ErrorAction SilentlyContinue).Count + 1
}
$startHash = (& git rev-parse HEAD).Trim()

# BL-52: derselbe Pruefumfang wie beim Red Team — was Harry und Marv angreifen
# duerfen, muss Axel lesen duerfen und trotzdem tabu bleiben.
$axelTabu = "$TEAM_PRODUKTIVCODE**"
if ($TEAM_WEITERER_CODE) { $axelTabu = "$TEAM_PRODUKTIVCODE** und $TEAM_WEITERER_CODE" }

# BL-51: Der Plan-Ordner ist Axels EINZIGE Schreibzone; in einer gewachsenen
# Codebasis liegt dort fremdes Eigentum, auf das der Guard nicht anschlaegt.
# BL-352 (3): Die Liste ist TEAM_PLAN_ORDNER_FREMD (lib.psm1) — der
# TEAM_PLAN_ORDNER_BESTAND und, wenn ein Programm baut, die Abnahmetests
# jeder Stufe (*/stufe-*/*).
$axelAbnahme = ''
# Welle S3: Was im Plan-Ordner fremd ist, sagt die abgeleitete Liste.
if (@("$TEAM_PLAN_ORDNER_FREMD" -split ' ') -contains '*/stufe-*/*') {
    $axelAbnahme = @"

Dazu gehören die Abnahmetests jeder Stufe (*/stufe-*/*): Gegen sie quittiert der
Loop eine lokal gebaute Stufe (Kit-BL-352).
"@
}
$axelBestand = ''
if ($TEAM_PLAN_ORDNER_FREMD) {
    $axelBestand = @"

BESTAND — NICHT DEIN EIGENTUM: In $TEAM_PLAN_ORDNER liegen fremde Dateien
($TEAM_PLAN_ORDNER_FREMD).$axelAbnahme Du legst dort NUR NEUE Dateien an
und änderst oder löschst nichts, was du nicht selbst angelegt hast — auch nicht,
was in dieser Aufzählung fehlt. Der Guard lässt dich hier gewähren.

"@
}

$prompt = @"
$(team_briefing 'axel')

Knacke den Fall $hm aus $TEAM_BEUTEBUCH, an dem Frank gescheitert ist.

EISERNE REGEL: Read-only. Du änderst NUR $TEAM_PLAN_ORDNER — NIEMALS $axelTabu. Du fixst NICHTS
und committest NICHT. Du lieferst eine Ermittlungsakte, Frank setzt sie um.
$axelBestand

Lege $TEAM_ERMITTLUNGSAKTEN/AX-$axNr.md an:
# AX-$axNr — <Titel> (Bezug: $hm)
## Root-Cause
<tiefe Ursachenanalyse — warum tritt der Fehler wirklich auf>
## Warum Franks Versuche scheiterten
<konkret — kam der Fall ohne einen Versuch zu dir, steht genau das hier>
## Schrittweiser Fix-Plan
1. … 2. … (so präzise, dass Frank es 1:1 umsetzen kann)

Setze danach den Status zurück an Frank:
$TEAM_BEUTEBUCH_TOOL set $hm 'Fix-Plan liegt vor'

Stehen Akte und Status, beende mit exakt: <promise>AXEL_CASE_COMPLETE</promise>
Sonst gib das Promise nicht aus und beschreibe, was fehlt.
"@.TrimEnd()

$allowedTools = team_allowed_tools 'axel'
team_guard_begin | Out-Null
$rc = team_claude 'axel' $TEAM_MODEL_STRONG $out $prompt `
        '--permission-mode' 'default' '--allowedTools' $allowedTools

# Linie 3: harte Durchsetzung der Read-Only-Grenze (chirurgisch). Laeuft AUF
# JEDEM Pfad — auch 42-Pause und generischer Fehler (HM-18/HM-23). BL-16
# Ebene 2: Das Urteil faellt unten, wenn feststeht, ob die Ermittlung geliefert
# wurde. Zurueckgerollt und gemeldet hat team_guard_verify bereits.
$guardUebergriff = 0
if (-not (team_guard_verify 'axel' $whitelist)) { $guardUebergriff = 1 }

if ($rc -eq 42) {
    # HM-27: Der Guard oben resettet nur Pfade AUSSERHALB der Whitelist — eine
    # bereits geschriebene, nie committete Akte INNERHALB des Plan-Ordners
    # bliebe sonst als impliziter, nie verifizierter Fortschritt liegen.
    Team-Fehler "[axel] $(team_pause_grund) — Ermittlung pausiert. Halbfertige $TEAM_PLAN_ORDNER-Seiteneffekte werden verworfen."
    # BL-114: Der `git clean` war schon auf den Plan-Ordner eingeschraenkt —
    # das `git reset --hard` daneben aber nicht, und es verwirft jede
    # uncommittete Aenderung an getrackten Dateien im ganzen Baum. Beides
    # erledigt jetzt derselbe chirurgische Weg wie im Guard.
    team_rollback_rolle 'axel' $startHash '-' | Out-Null
    exit 42
} elseif ($rc -ne 0) {
    Team-Fehler '[axel] Aufruf fehlgeschlagen.'
    exit 1
}

[Console]::Out.WriteLine("Axel: $hm kostete $TEAM_LAST_COST USD.")
# Zwei-Schwellen-Pruefung: 2 = Soft-Cap (nur Hinweis, die Akte bleibt gueltig
# und wird normal auf ihr Promise geprueft), 3 = Hard-Cap (Abbruch). Der Guard
# lief bereits oben auf JEDEM Pfad (HM-23), daher hier nur die Auswertung.
$budgetRc = team_budget_check $TEAM_LAST_COST $axelBudget "Axel $hm" $axelHardcap
if ($budgetRc -eq 2) {
    Team-Fehler "[axel] Soft-Cap überschritten ($TEAM_LAST_COST USD ≥ $axelBudget USD) — kein Abbruch, Akte wird normal geprüft (Hard-Cap $axelHardcap USD)."
} elseif ($budgetRc -ge 3) {
    Team-Fehler "[axel] HARD-Cap gesprengt ($TEAM_LAST_COST USD ≥ $axelHardcap USD) — Abbruch."
    exit 1
}

if (-not (team_promise_in $TEAM_LAST_OUT 'AXEL_CASE_COMPLETE')) {
    Team-Fehler "[axel] Kein Akten-Promise — Log prüfen: $TEAM_LAST_OUT"
    exit 1
}

# BL-16 Ebene 2: Das Ergebnis der Rolle ist die Akte UND der Statuswechsel.
# Liegen beide vor, zaehlt die Runde auch dann, wenn der Guard einen Uebergriff
# kassieren musste — die Ermittlung ist geleistet.
$akte = Join-Path $TEAM_ERMITTLUNGSAKTEN "AX-$axNr.md"
$statusJetzt = ''
foreach ($z in @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list'))) {
    $sp = $z -split "`t"
    if ($sp.Count -ge 2 -and $sp[0] -eq $hm) { $statusJetzt = $sp[1] }
}
$ergebnis = 0
if ((Test-Path $akte) -and $statusJetzt -eq 'Fix-Plan liegt vor') { $ergebnis = 1 }
$urteil = [bool](team_guard_urteil 'axel' $guardUebergriff $ergebnis)
# BL-303: Das Urteil entscheidet nur ueber einen UEBERGRIFF — ohne einen liess
# es jede Runde zaehlen, auch eine ohne Akte. Dann stand unten "Ermittlungsakte
# erstellt", der Fall blieb bei Axel, und die Schleife rief ihn erneut, bezahlt.
# Exit 0 heisst "Akte erstellt", also wird das hier auch geprueft.
if (-not $urteil -or $ergebnis -eq 0) {
    if ($urteil) { Team-Fehler '[axel] KEINE Ermittlung geliefert — Akte oder Statuswechsel fehlt (Kit-BL-303).' }
    Team-Fehler "[axel] Akte vorhanden: $(if (Test-Path $akte) { 'ja' } else { 'nein' }) · Status ${hm}: $(if ($statusJetzt) { $statusJetzt } else { 'unbekannt' })"
    # BL-292, sinngemaess: Hat die CLI das Schreiben IM erlaubten Bereich
    # abgelehnt, steht die Ermittlung womoeglich vollstaendig im result des Logs
    # — des letzten Aufrufs (TEAM_LAST_OUT), nicht des gescheiterten davor.
    $verweigert = @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('verweigert', $TEAM_LAST_OUT, '--ordner', $TEAM_PLAN_ORDNER) 2>$null | Where-Object { $_ })
    if ($verweigert.Count) {
        Team-Fehler '[axel] Die CLI hat Schreibversuche IM erlaubten Bereich abgelehnt (Kit-BL-292):'
        foreach ($z in $verweigert) { Team-Fehler "  $z" }
        Team-Fehler "  Die Akte steht womöglich NUR im result des Logs: $TEAM_LAST_OUT"
    }
    exit 1
}

# Akte + Status-Update deterministisch committen (Axel selbst darf nicht).
# BL-274: namentlich, was DIESER Lauf angefasst hat — nie den Ordner blanko.
if (team_eigene_stagen $TEAM_PLAN_ORDNER) {
    & git commit -q -m "docs(akte): AX-$axNr zu $hm — Root-Cause + Fix-Plan für Frank" | Out-Null
}
[Console]::Out.WriteLine("[axel] Ermittlungsakte AX-$axNr erstellt, $hm zurück an Frank ('Fix-Plan liegt vor').")
exit 0
