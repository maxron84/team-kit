# Bahn: pwsh | Gegenstueck: redteam.sh
<#
  redteam.ps1 — gemeinsame Sweep-Logik fuer Harry & Marv (Read-Only Red Team).
  Gegenstueck zu team/redteam.sh. Wird NICHT direkt aufgerufen, sondern von
  harry.ps1 / marv.ps1 mit -Rolle und -Auftrag.

  Eiserne Regel (siehe CLAUDE.md): kein Produktivcode. Schreibrechte nur auf
  Test- und Plan-Ordner — dreifach abgesichert (Prompt, --allowedTools,
  Post-Guard). Der Angreifer committet NICHT selbst; dieses Skript committet
  die Beutebuch-/Test-Aenderungen deterministisch als docs(beute): …

  State: .<rolle>-state = zuletzt gepruefter Commit-Hash. Angriff nur auf
  STABILEN Code (neue Commits seit State).

  Exit: 0 = gearbeitet · 3 = nichts Neues zu pruefen · 1 = Fehler/Guard-Bruch
        42 = Session-Limit oder Abo-Anmeldung abgelaufen — Sweep pausiert (kein Fehler, State steht);
             lokal: das Programm erreichte das Modell nicht
        2 = ein unbekannter Weg oder ein falscher Zuruf — kein Lauf
        Ueber das Programm (TEAM_WEG_<ROLLE>=lokal oder openrouter, BL-354)
        dazu: 2 = vorab abgelehnt · 47 = nicht quittiert, nichts
        zurueckgerollt (siehe redteam.sh)

  -Zuruf '--lokal' | '--openrouter' | '--entfernt' (oder leer): der Zuruf,
  den harry.ps1 / marv.ps1 angenommen haben (Welle S3). Er kommt als
  Parameter, weil dieses Skript das Modul neu laedt — ein im Wrapper
  angewendeter Zuruf ginge dabei verloren.

  WARUM -Rolle/-Auftrag STATT DOT-SOURCING: In Bash sourcen harry.sh/marv.sh
  diese Datei, nachdem sie ROLLE und AUFTRAG als Umgebungsvariablen gesetzt
  haben. Das ginge hier auch, ist aber die schlechtere Uebersetzung: Ein
  Aufrufparameter ist eine geprueft vorhandene Zusicherung, eine geerbte
  Variable nur eine Hoffnung — und ein Tippfehler im Namen faellt erst im
  Prompt auf, also nachdem er Geld gekostet hat.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$Rolle,
    [Parameter(Mandatory = $true)][string]$Auftrag,
    [string]$Zuruf = ''
)

$ErrorActionPreference = 'Stop'
# BL-122: Seit PowerShell 7.4 ist $PSNativeCommandUseErrorActionPreference
# standardmaessig $true — ein Exit-Code != 0 aus einem NATIVEN Befehl ist damit
# ein TERMINIERENDER Fehler und nicht mehr nur ein Wert in $LASTEXITCODE. Diese
# Bahn ist durchgehend fuer den klassischen Vertrag geschrieben: aufrufen,
# $LASTEXITCODE lesen, entscheiden. Ohne diese Zeile ist jede dieser
# Entscheidungen unerreichbar — der Abbruch kommt vorher.
$PSNativeCommandUseErrorActionPreference = $false
Set-Location $PSScriptRoot/..
Import-Module ./team/lib.psm1 -Force -DisableNameChecking

function Gross($s) { if (-not $s) { return $s }; return $s.Substring(0,1).ToUpper() + $s.Substring(1) }

# BL-354, Welle S3: der Zuruf des Wrappers, im frisch geladenen Modul.
if ($Zuruf) {
    if ((team_zuruf_lesen $Zuruf $PSCommandPath) -ne 0) { exit 2 }
    team_weg_zurufen
}
if (-not (team_weg_pruefen $Rolle)) { exit 2 }
if (-not (team_lock $Rolle)) { exit 1 }

$stateFile = ".$Rolle-state"
$logDir = '.team-logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$whitelist = $TEAM_WHITELIST_REDTEAM

$headHash = (& git rev-parse HEAD).Trim()
$last = ''
if (Test-Path $stateFile) { $last = ((Get-Content -Raw $stateFile) -replace '\s', '') }

# BL-354, Welle S2: Ist die Rolle auf `lokal` gestellt, sweept das Programm aus
# TEAM_PROGRAMM_<ROLLE> statt der CLI — ausfuehrlich in redteam.sh. Fokus aus
# dem fokus-Zaun des Plans, den Stand fuehrt das Kit, das Werkzeug prueft und
# bildet den Ausgang ab; ohne Rollback (Exit 47 haelt an).
if (team_weg_ist_programm $Rolle) {
    $wegWort = team_weg_wort (team_weg_der_rolle $Rolle)
    $wegGross = if ($wegWort -eq 'lokal') { 'Lokal' } else { 'Über OpenRouter' }
    if ($env:TEAM_REDTEAM_ZWEITER_DURCHGANG) {
        [Console]::Out.WriteLine("[$Rolle] Lokal gibt es keinen zweiten Durchgang mit eigenem Fokus — der Fokus des Programms ist der fokus-Zaun des Plans, und den hat der erste Durchgang geprüft (Kit-BL-296, Kit-BL-354). Nichts zu tun.")
        exit 3
    }
    if ($last -eq $headHash) {
        [Console]::Out.WriteLine("[$Rolle] Kein neuer Commit seit letztem Sweep ($headHash) — nichts zu tun.")
        exit 3
    }
    $planLokal = ''
    if (Test-Path .ralph-plan) { $planLokal = (@(Get-Content .ralph-plan) | Select-Object -First 1) -replace '\s+$', '' }
    $planAnzeige = if ($planLokal) { $planLokal } else { '-' }
    Set-Content -Path (Join-Path $logDir "fokus-$Rolle.txt") -Value "fokus-Zaun des Plans (lokal, Kit-BL-354)`n$planAnzeige`n" -Encoding utf8
    $programmLokal = Get-Variable -Name ("TEAM_PROGRAMM_" + $Rolle.ToUpper()) -ValueOnly -ErrorAction SilentlyContinue
    [Console]::Out.WriteLine("=== ${Rolle}: Sweep $wegWort ($(team_weg_quelle_text $Rolle); Programm: $programmLokal) ===")
    $outLokal = team_log_frei (Join-Path $logDir "$Rolle-$(Get-Date -Format 'yyyyMMdd-HHmmss').json")
    $nextIdLokal = "$(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('next-id'))".Trim()
    team_raw_begin
    $stashVorher = team_stash_anzahl
    $rcLokal = team_programmrolle $Rolle $outLokal @('--plan', $planLokal, '--stand-datei', $stateFile)
    team_raw_pruefen $Rolle | Out-Null
    team_stash_pruefen $Rolle $stashVorher
    if ($rcLokal -eq 0) {
        $nachherLokal = "$(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('next-id'))".Trim()
        $neu = 0
        if ($nextIdLokal -match '^HM-(\d+)$') {
            $vorherNr = [int]$Matches[1]
            if ($nachherLokal -match '^HM-(\d+)$') { $neu = [Math]::Max(0, [int]$Matches[1] - $vorherNr) }
        }
        if ($neu -gt 0) {
            [Console]::Out.WriteLine("[$Rolle] $wegGross geprüft: $neu neue(r) Fund(e), vom Programm committet. Übergabe an Frank.")
        } else {
            [Console]::Out.WriteLine("[$Rolle] $wegGross geprüft, KEINE neuen Funde.")
        }
        exit 0
    } elseif ($rcLokal -eq 42) {
        Team-Fehler "[$Rolle] Das Programm erreichte sein Modell nicht ($wegWort) — Sweep pausiert. Kein Fehler, $stateFile bleibt; was das Programm schon committet hat, bleibt (Kit-BL-354)."
        exit 42
    } elseif ($rcLokal -eq 47) {
        Team-Fehler "[$Rolle] $wegGross NICHT quittiert — Exit 47 (Kit-BL-354). $stateFile bleibt; nichts zurückgerollt, kein Rückfall auf die CLI."
        Team-Fehler "  Der Bericht steht darüber und im Log: $outLokal (die ganze Ausgabe daneben, .ausgabe)."
        exit 47
    } elseif ($rcLokal -eq 2 -or $rcLokal -eq 130) {
        exit $rcLokal
    }
    exit 1
}
# BL-296: Die Pruefdichte liess sich nicht ans Bauvolumen koppeln — ein Sweep
# je Lauf, und ein zweiter ueber denselben Stand ist gesperrt (richtig gegen
# Doppelzahlung, BL-30). Die Vollautomatik setzt TEAM_REDTEAM_ZWEITER_DURCHGANG
# nur, wenn ein ZWEITER FOKUS bestellt ist (TEAM_REDTEAM_FOCUS_2); der Wert ist
# der Stand VOR dem ersten Durchgang, damit beide denselben Bereich pruefen.
if ($env:TEAM_REDTEAM_ZWEITER_DURCHGANG) {
    $last = $env:TEAM_REDTEAM_ZWEITER_DURCHGANG -replace '^-$', ''
    [Console]::Out.WriteLine("[$Rolle] Zweiter Durchgang über denselben Bau, auf Ansage mit eigenem Fokus — die Sperre gegen Doppelzahlung ist bewusst übersteuert (Kit-BL-296).")
} elseif ($last -eq $headHash) {
    [Console]::Out.WriteLine("[$Rolle] Kein neuer Commit seit letztem Sweep ($headHash) — nichts zu tun.")
    exit 3
}

$rangeDesc = if ($last) { "Commits $last..$headHash" } else { 'gesamte bisherige Historie' }
[Console]::Out.WriteLine("=== ${Rolle}: Sweep über $rangeDesc ===")
$out = Join-Path $logDir "$Rolle-$(Get-Date -Format 'yyyyMMdd-HHmmss').json"
$nextId = (Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('next-id')).Trim()

# BL-52: Der Pruefumfang endete bis 2.6.0 an TEAM_PRODUKTIVCODE — einem
# EINZELNEN Ordner. In einer gewachsenen Codebasis liegen Einstiegspunkt und
# Build-Skripte daneben; genau der Code, der als erstes laeuft, wurde nie
# angegriffen, und ein sauberer Sweep las sich trotzdem wie ein sauberes
# Projekt.
$pruefumfang = $TEAM_PRODUKTIVCODE
$tabu = "$TEAM_PRODUKTIVCODE**"
if ($TEAM_WEITERER_CODE) {
    $pruefumfang = "$TEAM_PRODUKTIVCODE sowie $TEAM_WEITERER_CODE"
    $tabu = "$TEAM_PRODUKTIVCODE** und $TEAM_WEITERER_CODE"
}

# BL-31: TEAM_REDTEAM_FOCUS ist eine Umgebungsvariable ohne Verfallsdatum. Im
# Feld lief der erste Sweep der Kaskade 11 mit dem Fokus aus Kaskade 10 und
# pruefte pflichtgemaess Leveldesign, waehrend der Commit-Bereich etwas ganz
# anderes enthielt; beide Funde betrafen alte Level, keiner den tatsaechlichen
# Bau. Die Kaskade war formal abgehakt und inhaltlich ungeprueft.
#
# Der Fokus wird deshalb an den LAUF gebunden statt an die Prozessumgebung.
$focusState = ".team-focus-$Rolle"
# BL-250: Was mit dem Fokus geschah, steht nachher im ABSCHLUSSBERICHT — die
# Logzeile hier lag im Feld tausend Zeilen und zwei Phasen davor. BL-284 (3):
# Dazu der Plan, zu dem der Fokus zuletzt gehoerte — ein in der pwsh-Sitzung
# stehengebliebener Fokus der VORIGEN Kaskade galt sonst als frisch gesetzt.
$fokusProtokoll = Join-Path $logDir "fokus-$Rolle.txt"
$planJetzt = if (Test-Path .ralph-plan) { ((Get-Content -Raw .ralph-plan) -replace '\s+$', '') } else { '-' }
$fokusLage = 'keiner — Grundauftrag'
$fokus = $env:TEAM_REDTEAM_FOCUS
if ($fokus) {
    Set-Content -Path $focusState -Value "$headHash`n$fokus" -NoNewline -Encoding utf8
    $fokusLage = 'gesetzt'
    if (Test-Path $fokusProtokoll) {
        $alt = @(Get-Content $fokusProtokoll)
        $altPlan = if ($alt.Count -ge 2) { $alt[1] } else { '' }
        $altFokus = ($alt | Select-Object -Skip 2) -join "`n"
        if ($altFokus -eq $fokus -and $altPlan -ne $planJetzt) {
            Team-Fehler "[$Rolle] ACHTUNG: Der gesetzte Fokus ist wortgleich der Fokus zu $altPlan — vermutlich aus der vorigen Kaskade stehengeblieben (Kit-BL-284). Gilt er wirklich für $planJetzt, ist nichts zu tun; sonst TEAM_REDTEAM_FOCUS neu setzen."
            $fokusLage = "gesetzt, aber wortgleich zu $altPlan — stehengeblieben?"
        }
    }
} elseif (Test-Path $focusState) {
    $zeilen = @(Get-Content $focusState)
    if ($zeilen.Count -ge 1 -and $zeilen[0] -eq $headHash) {
        $fokus = ($zeilen | Select-Object -Skip 1) -join "`n"
        $fokusLage = 'übernommen (für diesen Stand gesetzt)'
    } else {
        Team-Fehler "[$Rolle] Der zuletzt gesetzte Fokus gehört zu einem anderen Stand ($($zeilen[0])) — VERFALLEN (Kit-BL-31)."
        Team-Fehler "  Dieser Sweep läuft mit dem Grundauftrag. Für eine gezielte Prüfung TEAM_REDTEAM_FOCUS neu setzen."
        Remove-Item -Force $focusState -ErrorAction SilentlyContinue
        $fokusLage = 'VERFALLEN — Grundauftrag'
    }
}
Set-Content -Path $fokusProtokoll -Value "$fokusLage`n$planJetzt`n$fokus" -Encoding utf8

# BL-172: Der Fokus steuert ZWEI Dinge, und sie fallen auseinander.
#
#   $scopeLine — WO geprueft wird. Hier ist ERSETZEN richtig: Ein Fokus
#                schneidet den Umfang bewusst zu, das ist seine Aufgabe.
#   $Auftrag   — WORAUF geachtet wird. Hier war Ersetzen falsch. Der
#                Grundauftrag traegt, was sich NICHT pro Kaskade aendert; der
#                Fokus das, was DIESE Kaskade beruehrt. Weil die Regel einen
#                Fokus bei JEDER Kaskade verlangt, griff der Grundauftrag
#                sonst nie — er war strukturell tot.
#
# Die beiden stehen absichtlich nebeneinander: Wer die eine Stelle aendert,
# sieht die andere und ihre Begruendung.
if ($fokus) {
    $scopeLine = "Prüfe den STABILEN Code im folgenden Fokus-Bereich ($rangeDesc): $fokus"
} else {
    $scopeLine = "Prüfe den STABILEN Code der App unter $pruefumfang ($rangeDesc)."
}
$Auftrag = team_redteam_auftrag $Auftrag ''

# BL-39: Zwei Fragen, die im Feld getragen haetten und in keinem Auftrag standen.
$kontrollflussZeile = @"
Zwei Fragen, die zum Auftrag gehören und die ein Verhaltensvergleich NICHT beantwortet:
- Welche Zeilen LIEFEN vorher und laufen jetzt nicht mehr? Vergleiche den
  Kontrollfluss, nicht nur die Rümpfe — ein 'return', das zu einem 'break'
  wurde, sieht Zeile für Zeile harmlos aus und überspringt trotzdem alles, was
  nach der Schleife stand.
- Was hängt SONST NOCH an einer Bedingung, die dieser Lauf mitbenutzt? Zähle
  die Nutzer eines mitbenutzten Guards durch, statt es dir vorzunehmen: Eine
  Kopplung, die vorher nur eine Bedeutung hatte, ist im Bestand unsichtbar.
"@.TrimEnd()

# BL-51: Test- und Plan-Ordner sind die einzigen Pfade, die diese Rolle
# schreiben darf — zog das Team in eine gewachsene Codebasis ein, liegt dort
# fremdes Eigentum, auf das der Guard NICHT anschlaegt. Der Prompt ist die
# einzige Stelle, an der die Grenze ueberhaupt gezogen werden kann.
# BL-352 (3): Baut ein Programm (TEAM_WEG_RALPH=lokal), liegen im Plan-Ordner
# auch die Abnahmetests jeder Stufe — siehe redteam.sh. Die Liste kommt aus
# TEAM_PLAN_ORDNER_FREMD (lib.psm1: TEAM_PLAN_ORDNER_BESTAND plus */stufe-*/*).
$abnahmeSatz = ''
# Welle S3: Was im Plan-Ordner fremd ist, sagt die abgeleitete Liste — baut
# ein Programm (lokal oder ueber OpenRouter), stehen die Abnahmetests darin.
if (@("$TEAM_PLAN_ORDNER_FREMD" -split ' ') -contains '*/stufe-*/*') {
    $abnahmeSatz = @"

Dazu gehören die Abnahmetests jeder Stufe (*/stufe-*/*): Gegen sie quittiert der
Loop eine lokal gebaute Stufe (Kit-BL-352).
"@
}
$bestandZeile = ''
if ($TEAM_PLAN_ORDNER_FREMD -or $TEAM_TEST_ORDNER_BESTAND) {
    $planTeil = if ($TEAM_PLAN_ORDNER_FREMD) { " (${TEAM_PLAN_ORDNER}: $TEAM_PLAN_ORDNER_FREMD)" } else { '' }
    $testTeil = if ($TEAM_TEST_ORDNER_BESTAND) { " (${TEAM_TEST_ORDNER}: $TEAM_TEST_ORDNER_BESTAND)" } else { '' }
    $bestandZeile = @"

BESTAND — NICHT DEIN EIGENTUM: In deinen Schreibordnern liegen fremde
Dateien$planTeil$testTeil.$abnahmeSatz
Du legst dort NUR NEUE Dateien an. Du änderst und löschst nichts, was du nicht
selbst angelegt hast — auch nicht, was in dieser Aufzählung fehlt. Der Guard
lässt dich hier gewähren; die Grenze hältst du selbst.

"@
}

# BL-319: siehe redteam.sh — die Allowlist gibt den Smoke-Test nur woertlich
# frei, und im Feld lief er deshalb in keinem Sweep eines Laufs.
$smokeFormZeile = ''
if ($TEAM_SMOKE_TEST) {
    $schnellForm = if ($TEAM_SMOKE_TEST_SCHNELL) { " oder $TEAM_SMOKE_TEST_SCHNELL" } else { '' }
    $smokeFormZeile = @"

Den Smoke-Test lässt die CLI nur wörtlich so zu: $TEAM_SMOKE_TEST$schnellForm —
ohne weitere Schalter, ohne Umleitung und ohne nachgeschaltetes tail oder grep.
"@
}

$prompt = @"
$(team_briefing $Rolle)

Auftrag: $Auftrag
$scopeLine

$kontrollflussZeile

EISERNE REGEL: Du änderst NIEMALS Produktivcode ($tabu). Schreiben darfst du
nur unter $TEAM_TEST_ORDNER (Reproducer, als erwartet rot markiert: in pytest xfail
mit strict=True) und $TEAM_PLAN_ORDNER. Du committest nicht.
$bestandZeile

Ausführen kannst du hier nur den Smoke-Test, git diff, git log, git show und das
Beutebuch-Werkzeug. Einen Reproducer oder Wegwerf-Test startest du nicht, und du
fragst auch nicht danach: Reproschritte stehen als Text im Fund, und was du nicht
ausgeführt hast, steht dort als Erwartung, nie als Beobachtung (Kit-BL-289).

Jeder Fund kommt ins Beutebuch $TEAM_BEUTEBUCH — hänge unter '## Funde' einen
Block ans Ende (nächste freie Nummer beginnt bei $nextId):
### HM-<Nr> — <Kurztitel>
- **Angreifer**: $(Gross $Rolle)
- **Schweregrad**: kritisch|hoch|mittel|klein
- **Status**: an Frank übergeben
- **Reproschritte**: 1. … 2. …
- **Erwartung**: …
- **Realität**: …
- **Reproducer-Test**: <Pfad in Backticks — Pflicht, ohne ihn nimmt Frank den Fund nicht an>

Drei Arten von Funden gehen nicht an Frank. Dort steht der Status auf offen, und
eine Zeile '- **Stand**: <JJJJ-MM-TT> — <was fehlt>' sagt, warum:
- Die Reproduktion ist selbst eine Messreihe (viele Läufe, minutenlanges Warten).
- Die Erwartung stellt einen Wert aus den Verträgen des Plans um (Kit-BL-351).
- Der Fix braucht einen Entscheid oder einen Lauf, den nur der Mensch liefern
  kann (Kit-BL-372).

In $TEAM_TEST_ORDNER legst du nur Reproducer an, jeden nach seinem Fund benannt
(test_hm<Nr>_<stichwort>). Hilfs- und Sondenskripte legst du nicht an
(Kit-BL-47): Du kannst sie hier weder ausführen noch löschen, und eine namenlose
Datei im Test-Ordner liest niemand wieder.

Findest du nichts, ändere keine Datei.
Lehnt die CLI ein Edit oder Write im Beutebuch oder im Test-Ordner ab, weiche
nicht auf Bash aus: Schreibe jeden Fundblock vollständig, samt
Reproducer-Zeile, in deine Abschlussantwort — dort holt ihn der Mensch ab
(Kit-BL-292).
Lehnt die CLI einen LESEbefehl ab, gib die Stelle nicht auf: Wiederhole ihn in
der freigegebenen Form — git diff, git log und git show ohne -C und ohne
vorangestelltes cd —, sonst mit Read, Grep oder Glob (Kit-BL-319). Wechsle nie
das Verzeichnis, weder mit cd noch mit Set-Location, auch nicht vor cat oder
grep: Die Shell steht in der Wurzel und bliebe danach für alle folgenden
Befehle im anderen Ordner.$smokeFormZeile
Nennt dein Auftrag nummerierte Fokus-Punkte, schließe die Abschlussantwort
mit EINER Abdeckungszeile je Punkt, in genau dieser Form:
ABDECKUNG <Nr>: Fund HM-<Nr> | geprüft, ohne Befund | teilweise geprüft — ungelesen: <Dateien> | nicht geprüft — <Grund>
Ein Punkt ohne Fund hinterlässt sonst keine Spur, und „nichts gefunden“ ist
von „zu vage gefragt“ nicht zu unterscheiden (Kit-BL-299). Was du nicht lesen
konntest, nennt die Zeile als ungelesen — nie „geprüft, ohne Befund“ für eine
Stelle, die du nicht gelesen hast. Das ist keine Datei —
die Read-Only-Grenze bleibt, wie sie ist.
Beende IMMER mit exakt: <promise>REDTEAM_SWEEP_COMPLETE</promise> — AUCH WENN
du einen Fund ins Beutebuch geschrieben hast; das Promise ist die
Sweep-Quittung, nicht der Fund-Beleg.
"@.TrimEnd()

$allowedTools = team_allowed_tools 'redteam'
team_guard_begin | Out-Null
$rc = team_claude $Rolle $TEAM_MODEL_LOOP $out $prompt `
        '--permission-mode' 'default' '--allowedTools' $allowedTools

# Linie 3: harte Durchsetzung der Read-Only-Grenze (chirurgisch). Laeuft AUF
# JEDEM Pfad — auch 42-Pause und generischer Fehler (HM-18): team_claude ist
# kein atomarer Vorgang, Teil-Session-Seiteneffekte koennen bereits VOR einem
# Abbruch im Arbeitsverzeichnis liegen. BL-16 Ebene 2: Das Urteil faellt unten.
$guardUebergriff = 0
if (-not (team_guard_verify $Rolle $whitelist)) { $guardUebergriff = 1 }

if ($rc -eq 42) {
    # HM-27: Der Guard oben resettet nur Pfade AUSSERHALB der Whitelist — ein
    # bereits geschriebener Beutebuch-Eintrag INNERHALB der Schreibzone bliebe
    # sonst als impliziter, nie verifizierter Fortschritt liegen.
    Team-Fehler "[$Rolle] $(team_pause_grund) — Sweep pausiert. Kein Fehler, $stateFile bleibt unverändert; halbfertige $TEAM_TEST_ORDNER/$TEAM_PLAN_ORDNER-Seiteneffekte werden verworfen."
    # BL-114: wie in axel.ps1 — der `git clean` war eingeschraenkt, das
    # `git reset --hard` daneben nicht. Jetzt derselbe chirurgische Weg.
    team_rollback_rolle $Rolle $headHash '-' | Out-Null
    exit 42
} elseif ($rc -ne 0) {
    Team-Fehler "[$Rolle] Aufruf fehlgeschlagen."
    exit 1
}

# Budget: Harry/Marv sind read-only → sofortiger Hard-Cap beim zentralen
# Soft-Cap-Wert, KEIN Soft-Fenster (team_budget_check ohne hard-limit, HM-32).
$rolleBudget = if ($env:ROLE_BUDGET_USD) { $env:ROLE_BUDGET_USD } else { $TEAM_ROLE_BUDGET_USD }
$budgetRc = team_budget_check $TEAM_LAST_COST $rolleBudget "$(Gross $Rolle) Sweep"

# BL-30: Der Deckel vernichtete die QUITTUNG, nicht die Arbeit — und liess damit
# genau das Einzige fallen, was er beschaedigen kann. "read-only, es geht nichts
# Bezahltes verloren" stimmt fuer die FUNDE (die liegen uncommittet im Baum),
# nicht fuer den Zustandszeiger: Im Feld meldete Marvs Sweep is_error=false,
# Promise gesetzt und zwei sauber formatierte Funde — und wurde wegen
# 6,52 >= 5,00 abgebrochen. Der State blieb stehen, ein Neustart haette dieselben
# 22 Commits ein zweites Mal geprueft und ein zweites Mal bezahlt.
$budgetUeberschritten = 0
if ($budgetRc -ge 2) {
    if ((team_result_meldet_erfolg $TEAM_LAST_OUT) -and
        (team_promise_in $TEAM_LAST_OUT 'REDTEAM_SWEEP_COMPLETE')) {
        $budgetUeberschritten = 1
        Team-Fehler "[$Rolle] Budget-Cap überschritten ($TEAM_LAST_COST USD ≥ $rolleBudget USD) — der Aufruf war aber nachweislich erfolgreich (Promise + sauberes Log)."
        Team-Fehler "  Der Fortschritt wird gebucht; der Deckel verhindert den NÄCHSTEN Aufruf, nicht diesen (Kit-BL-30)."
    } else {
        Team-Fehler "[$Rolle] Budget-Hard-Cap überschritten — Abbruch (kein vollständiges Ergebnis; $stateFile bleibt unverändert)."
        exit 1
    }
}

if (-not (team_promise_in $TEAM_LAST_OUT 'REDTEAM_SWEEP_COMPLETE')) {
    # Defensiv (BL-16): Fehlt das Promise, zaehlt ein sauberer NEUER
    # Beutebuch-Eintrag als erfolgreicher Sweep — der Dreisatz (Fund im
    # Beutebuch) ist die eigentliche Quittung, das Promise nur eine
    # (hier fehlende) Zusatzbestaetigung.
    $neuerFund = 0
    if (@(& git status --porcelain -- $TEAM_BEUTEBUCH | Where-Object { $_ }).Count) { $neuerFund = 1 }
    if ((Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('next-id')).Trim() -ne $nextId) { $neuerFund = 1 }
    if ($neuerFund -eq 0) {
        Team-Fehler "[$Rolle] Kein Sweep-Promise und kein neuer Fund — Log prüfen: $TEAM_LAST_OUT"
        exit 1
    }
    Team-Fehler "[$Rolle] WARNUNG: Sweep ohne Promise, aber sauberer Fund übergeben — als Erfolg gewertet. Log: $TEAM_LAST_OUT"
}

# BL-16 Ebene 2: Das Ergebnis des Sweeps ist die Quittung. Wer hier ankommt, hat
# sie geliefert; ein Guard-Uebergriff kassiert dann den Uebergriff, nicht den Sweep.
if (-not (team_guard_urteil $Rolle $guardUebergriff 1)) { exit 1 }

# BL-47 (Feld K29): Das ERGEBNIS zaehlen, nicht die Absicht behaupten. Ein
# Marv-Sweep ueber 9 Minuten und 3,14 USD committete eine einzige Sondendatei
# und keine Beutebuch-Zeile — Commit-Botschaft trotzdem "neue Funde/Reproducer".
# Damit ist "geprueft, nichts gefunden" von "nie fertig geworden" nicht mehr zu
# unterscheiden: Beides kostet gleich viel und sieht identisch aus.
$nextIdNachher = (Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('next-id')).Trim()
# BL-292: Abgelehnte Schreibversuche IM erlaubten Bereich heissen: Die Rolle
# DURFTE schreiben und KONNTE nicht. Im Feld standen danach vier Funde nur im
# `result`, und der Sweep meldete "Geprueft, keine neuen Funde". Ein solcher
# Sweep ist nicht sauber: Der Zeiger bleibt stehen (der Bereich gilt als
# ungeprueft), was geschrieben wurde, wird committet, und der Lauf endet laut.
# Gelesen wird das Log, das zaehlt (TEAM_LAST_OUT, HM-20): Nach einem
# API-Fallback oder 429-Neuversuch steht in $out nur der gescheiterte Aufruf.
$verweigert = @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('verweigert', $TEAM_LAST_OUT, '--ordner', $TEAM_PLAN_ORDNER, $TEAM_TEST_ORDNER) 2>$null | Where-Object { $_ })
$neueFunde = [int]($nextIdNachher -replace '^HM-') - [int]($nextId -replace '^HM-')
if ($neueFunde -lt 0) { $neueFunde = 0 }
$fundText = if ($neueFunde -eq 1) { '1 neuer Fund' }
            elseif ($neueFunde -gt 1) { "$neueFunde neue Funde" }
            else { 'keine neuen Funde' }

# Whitelist-Aenderungen deterministisch committen (der Angreifer darf nicht).
if (-not $verweigert.Count) { Set-Content -Path $stateFile -Value $headHash -Encoding ascii }
# BL-206 (Feld B): NAMENTLICH stagen statt den Ordner blanko. `git add
# <Testordner>` nimmt jede untracked Datei darin mit — auch eine fremde, die
# schon vor dem Rollenstart dalag. Sie landete dann unter der Sweep-Botschaft,
# also unter einer Urheberschaft, die nicht stimmt. team_eigene_pfade schickt
# dieselbe Liste durch team_fremd_ausfiltern, den der Guard und der Rollback
# ohnehin benutzen; diese Stelle war die dritte mit derselben Zustaendigkeit
# und die einzige ohne den Filter.
$eigenePfade = @(team_eigene_pfade $TEAM_BEUTEBUCH $TEAM_TEST_ORDNER)
if ($eigenePfade.Count) {
    # EIN Aufruf statt einer Schleife: Nimmt git einen der Pfade nicht an
    # (`git status --porcelain` zitiert Namen mit Sonderzeichen), soll gar
    # nichts gestaged sein statt die Haelfte.
    & git add -- @eigenePfade 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        Team-Fehler "[$Rolle] WARNUNG: git add hat die eigenen Pfade nicht angenommen — nichts committet. Pfade:"
        foreach ($pfad in $eigenePfade) { Team-Fehler "  $pfad" }
    }
    & git commit -q -m "docs(beute): $(Gross $Rolle)-Sweep über $rangeDesc — $fundText" 2>&1 | Out-Null
    if ($neueFunde -eq 0) {
        # Der benannte Fall: geprueft, nichts gefunden — committet sind nur
        # Testdateien. Nicht "Funde committet", das war die Luege im Feld.
        [Console]::Out.WriteLine("[$Rolle] Geprüft, KEINE neuen Funde ($TEAM_LAST_COST USD) — committet sind nur $TEAM_TEST_ORDNER-Dateien. Keine Übergabe an Frank.")
    } else {
        [Console]::Out.WriteLine("[$Rolle] $fundText committet ($TEAM_LAST_COST USD). Übergabe an Frank.")
    }
} else {
    [Console]::Out.WriteLine("[$Rolle] Geprüft, keine neuen Funde ($TEAM_LAST_COST USD). Sauber, nichts zu committen.")
}
# BL-30: Die Ueberschreitung bleibt die letzte Zeile des Laufs.
if ($budgetUeberschritten -eq 1) {
    Team-Fehler "[$Rolle] ERINNERUNG: Dieser Sweep lag über dem Cap ($TEAM_LAST_COST USD ≥ $rolleBudget USD). Fortschritt ist gebucht, der nächste Aufruf ist gedeckelt."
}
# BL-319: siehe redteam.sh — abgelehnte LESEbefehle machen den Sweep nicht
# unsauber, aber "geprueft, ohne Befund" daneben ist gegenzulesen.
$lesenAbgelehnt = @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('lesen-verweigert', $TEAM_LAST_OUT) 2>$null | Where-Object { $_ })
if ($lesenAbgelehnt.Count) {
    Team-Fehler "[$Rolle] $($lesenAbgelehnt.Count) Lesebefehl(e) abgelehnt (Kit-BL-319) — was die Rolle dadurch nicht lesen konnte, steht womöglich nur im result. Abdeckungszeilen 'geprüft, ohne Befund' dort gegenlesen: $TEAM_LAST_OUT"
    foreach ($z in @($lesenAbgelehnt | Select-Object -First 5)) { Team-Fehler "  $z" }
}
if ($verweigert.Count) {
    Team-Fehler "[$Rolle] SWEEP NICHT SAUBER — die CLI hat Schreibversuche IM erlaubten Bereich abgelehnt (Kit-BL-292):"
    foreach ($z in $verweigert) { Team-Fehler "  $z" }
    Team-Fehler "  Funde stehen womöglich NUR im result des Logs: $TEAM_LAST_OUT"
    Team-Fehler "  Dort lesen und ins Beutebuch übertragen. $stateFile bleibt stehen — der Bereich gilt als ungeprüft."
    exit 1
}
exit 0
