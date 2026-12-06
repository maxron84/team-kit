# Bahn: pwsh | Gegenstueck: frank.sh
<#
  frank.ps1 — Frank der Fixer als Event-Loop am Beutebuch.
  Greift EINEN Fund mit Status 'an Frank übergeben', fixt ihn nach Franks
  Dreisatz (Commit fix(uat) -> CHANGELOG -> Beutebuch-Status). Ein Fund pro
  Aufruf.

  Frank DARF Produktivcode aendern (kein Read-Only-Guard) — stattdessen
  Dreisatz-Verifikation nach dem Aufruf.

  Versuchszaehler .frank-attempts (transient): ab TEAM_FRANK_MAX_VERSUCHE (3)
  Fehlversuchen wird der Fund auf 'an Axel übergeben' gesetzt.
  Exit: 0 = gefixt · 3 = kein offener Fund fuer Frank · 1 = Fehlversuch
        5 = Auftrag am Kopf der Warteschlange unbrauchbar (BL-210)
        43 = Fix fertig, Quittung fehlt (BL-41/BL-214) — kein Rollback,
             kein Fehlversuch, keine Eskalation an Axel
        42 = Session-Limit oder Abo-Anmeldung abgelaufen (kein Fehlversuch)
        45 = Fix fertig, aber Steuerzeichen im Ergebnis (BL-327) — kein
             Rollback, kein Fehlversuch, der Fund bleibt erledigt; die
             genannten Stellen reparieren und committen, dann weiter
        46 = an den Menschen eskaliert (BL-372): Frank hat den Fund auf
             'an Mensch eskaliert' gesetzt (Entscheid oder Lauf des Menschen
             noetig, oder der Test war ohne Fix schon gruen, BL-351) — kein
             Rollback der Commits, kein Fehlversuch, keine Eskalation an
             Axel; die Fix-Phase nimmt den naechsten Fund
  Ein Netzfehler VOR dem ersten Token (0 Turns, 0.0000 USD) endet mit 1 —
  aber OHNE Zaehler und ohne Eskalation an Axel (BL-228).
  Lokal (TEAM_WEG_FRANK=lokal, BL-354) fixt das Programm aus
  TEAM_PROGRAMM_FRANK, bei openrouter dasselbe Programm ueber OpenRouter
  (Welle S3); dazu: 46 auch bei Exit 7 des Programms · 1 = nicht behoben,
  das Programm hat den Fund selbst weitergegeben · 42 = das Modell war nicht
  erreichbar · 2 = vorab abgelehnt, ein unbekanntes Argument oder ein
  unbekannter Weg · 47 = nicht quittiert (auch: lokal bestellt und ueber
  OpenRouter gelaufen)
  Aufruf: .\frank.cmd [--lokal | --openrouter | --entfernt]
          Der Zuruf ersetzt TEAM_WEG_FRANK fuer diesen Lauf (BL-354, Welle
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
if (-not (team_weg_pruefen 'frank')) { exit 2 }

if (-not (team_lock 'frank')) { exit 1 }

# Zwei-Schwellen-Modell (HM-32): Frank ist ein iterierendes "Sorgenkind" — ein
# Soft-Cap-Ueberlauf ist bei einem normalen Fix NICHT ungewoehnlich und darf
# NICHT die bereits bezahlte Arbeit per Rollback wegwerfen (der alte 1-USD-Cap
# tat genau das und war oekonomisch absurd). Erst der HARD-Cap bricht ab.
$frankBudget = if ($env:ROLE_BUDGET_USD) { $env:ROLE_BUDGET_USD } else { $TEAM_ROLE_BUDGET_USD }
$frankHardcap = if ($env:ROLE_HARDCAP_USD) { $env:ROLE_HARDCAP_USD } else { $TEAM_ROLE_HARDCAP_USD }
$maxVersuche = if ($env:TEAM_FRANK_MAX_VERSUCHE) { [int]$env:TEAM_FRANK_MAX_VERSUCHE } else { 3 }
$logDir = '.team-logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$attemptsFile = '.frank-attempts'

# Frank arbeitet Funde ab, die entweder frisch an ihn gingen ODER von Axel mit
# Fix-Plan zurueckkamen. 'Fix-Plan liegt vor' hat Vorrang (Axel hat vorgedacht).
$hm = (Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', 'Fix-Plan liegt vor') 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $hm) {
    $hm = (Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('first', 'an Frank übergeben') 2>$null)
}
if ($LASTEXITCODE -ne 0 -or -not $hm) {
    [Console]::Out.WriteLine("[frank] Kein Fund mit Status 'an Frank übergeben' / 'Fix-Plan liegt vor' — nichts zu tun.")
    exit 3
}
$hm = ([string]$hm).Trim()

# BL-29: Der Fundblock wird geprueft, BEVOR er Geld kostet. Er ist ein
# maschinenlesbares Dokument, wird aber wie Prosa geschrieben — im Feld nannte
# ein Block die Fundstelle als `pfad::testname`, der Substanz-Anker erkannte
# keine Datei, und Franks inhaltlich KORREKTER Fix wurde zurueckgesetzt und als
# Fehlversuch gezaehlt. Kostenpunkt: ein vollstaendiger Frank-Lauf, fuer einen
# Formfehler im Auftrag. Pruefungen VOR dem bezahlten Aufruf sind die einzigen,
# die den Aufruf noch sparen koennen.
#
# Exit 5 statt 1: Das ist kein Fehlversuch der ROLLE. Der Zaehler bleibt
# unangetastet, der Fund behaelt seinen Status.
#
# BL-210: Und Exit 5 statt 3, weil 3 ZWEI Bedeutungen trug — "nichts zu tun"
# und "Auftrag unbrauchbar". Die Schleife der Vollautomatik konnte sie nicht
# trennen: Ein unbrauchbarer Fund am KOPF der Warteschlange beendete die ganze
# Fix-Phase, und die Funde dahinter blieben ungesehen. Begruendung
# ausfuehrlich in der bash-Fassung.
Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('lint', $hm)
if ($LASTEXITCODE -ne 0) {
    Team-Fehler "[frank] $hm ist als Auftrag unbrauchbar (siehe oben) — KEIN Aufruf, kein Fehlversuch."
    Team-Fehler '  Der Fundblock gehört nachgebessert (Harry/Marv/Architekt), dann erneut starten.'
    exit 5
}

# BL-354, Welle S2: Ist Frank auf `lokal` gestellt, fixt das Programm aus
# TEAM_PROGRAMM_FRANK den Fund statt der CLI — ausfuehrlich in frank.sh. Das
# Programm committet Fix, CHANGELOG und Status selbst; danach prueft das Kit
# wie heute (Dreisatz, Steuerzeichen, Gegenprobe, CHANGELOG). Kein
# Versuchszaehler, kein Rollback.
if (team_weg_ist_programm 'frank') {
    $wegFrank = team_weg_der_rolle 'frank'
    $wegWort = team_weg_wort $wegFrank
    [Console]::Out.WriteLine("=== Frank: $hm $wegWort ($(team_weg_quelle_text 'frank'); Programm: $TEAM_PROGRAMM_FRANK) ===")
    $outLokal = team_log_frei (Join-Path $logDir "frank-$hm-$wegFrank-$(Get-Date -Format 'yyyyMMdd-HHmmss').json")
    $startLokal = (& git rev-parse HEAD).Trim()
    team_raw_begin
    $stashVorher = team_stash_anzahl
    $rcLokal = team_programmrolle 'frank' $outLokal @('--hm', $hm)
    team_raw_pruefen 'frank' | Out-Null
    team_stash_pruefen 'frank' $stashVorher
    if ($TEAM_LAST_COST -and "$TEAM_LAST_COST" -ne '0') {
        [Console]::Out.WriteLine("Frank: $hm kostete $TEAM_LAST_COST USD (das Programm lief über OpenRouter).")
    }
    $statusLokal = ''
    foreach ($z in @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list'))) {
        $sp = $z -split "`t"
        if ($sp.Count -ge 2 -and $sp[0] -eq $hm) { $statusLokal = $sp[1] }
    }
    if ($rcLokal -eq 46) {
        team_changelog_pruefen 'frank' $startLokal '--fund' $hm
        $stand = ''
        foreach ($z in @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list', '--stand'))) {
            $sp = $z -split "`t"
            if ($sp.Count -ge 3 -and $sp[0] -eq $hm) { $stand = $sp[2] }
        }
        Team-Fehler "[frank] $hm an den Menschen eskaliert — Stand: $stand"
        Team-Fehler '  Über das Programm: kein Rollback, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-372, Kit-BL-354).'
        exit 46
    } elseif ($rcLokal -eq 1) {
        Team-Fehler "[frank] $hm $wegWort nicht behoben — das Programm hat den Fund selbst weitergegeben (Status: $statusLokal). Kein Rollback, kein Versuchszähler (Kit-BL-354)."
        exit 1
    } elseif ($rcLokal -eq 42) {
        Team-Fehler "[frank] Das Programm erreichte sein Modell nicht ($wegWort) — Fix pausiert. Kein Fehlversuch, der Status bleibt (Kit-BL-354)."
        exit 42
    } elseif ($rcLokal -eq 47) {
        Team-Fehler "[frank] $hm $wegWort NICHT quittiert — Exit 47 (Kit-BL-354). Nichts zurückgerollt, kein Rückfall auf die CLI."
        Team-Fehler "  Der Bericht steht darüber und im Log: $outLokal (die ganze Ausgabe daneben, .ausgabe)."
        exit 47
    } elseif ($rcLokal -ne 0) {
        exit $rcLokal
    }
    # Exit 0: Der Dreisatz wie bei der CLI — nur ohne Promise.
    $betreffeLokal = @(& git log "$startLokal..HEAD" --pretty=%s 2>$null)
    $fixLokal = @($betreffeLokal | Where-Object { $_ -and $_.Contains($TEAM_FIX_PRAEFIX) }).Count -gt 0
    if ($fixLokal -and $statusLokal -like '*erledigt*' -and
        (team_diff_beruehrt_fund $hm $startLokal) -and
        (team_reproducer_liegt_vor $hm)) {
        if (-not (team_steuerzeichen_pruefen 'frank' $startLokal)) {
            Team-Fehler "[frank] ${hm}: Fix und Dreisatz stehen, aber das Ergebnis trägt Steuerzeichen (siehe oben) — Exit 45 (Kit-BL-327)."
            Team-Fehler '  Kein Rollback, kein Fehlversuch: Der Fund bleibt erledigt. Die genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann weiter.'
            exit 45
        }
        $gegenStand = team_reproducer_gegenprobe 'frank' $hm $startLokal
        if ($gegenStand) {
            Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('set', $hm, 'an Mensch eskaliert', '--stand', $gegenStand) | Out-Null
            team_eskalation_sichern 'frank' $hm
            team_changelog_pruefen 'frank' $startLokal '--fund' $hm
            Team-Fehler "[frank] $hm an den Menschen eskaliert — Stand: $gegenStand"
            Team-Fehler '  Die Commits des Programms bleiben, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-351, der Ausgang aus Kit-BL-372).'
            exit 46
        }
        team_changelog_pruefen 'frank' $startLokal '--fund' $hm
        team_auswerteregel_pruefen 'frank' $startLokal
        [Console]::Out.WriteLine("[frank] $hm $wegWort erledigt (Dreisatz verifiziert).")
        exit 0
    }
    if (-not (team_reproducer_liegt_vor $hm)) {
        Team-Fehler "[frank] ${hm}: die im Fundblock reservierte Reproducer-Datei existiert nach dem Fix NICHT (Kit-BL-28)."
    }
    team_steuerzeichen_pruefen 'frank' $startLokal | Out-Null
    Team-Fehler "[frank] ${hm}: Das Programm endete mit Exit 0, aber der Dreisatz ist nicht vollständig — ein Commit '$TEAM_FIX_PRAEFIX', der Status 'erledigt', die Fundstelle im Diff und der Reproducer gehören dazu. Exit 43 (Kit-BL-41, Kit-BL-354)."
    Team-Fehler "  Kein Rollback, kein Fehlversuch. Status ${hm}: $statusLokal. Nachsehen: git log $startLokal..HEAD — NICHT neu starten, bevor das geklärt ist."
    exit 43
}

# Versuchszaehler fuer genau diesen Fund fuehren (Format: "HM-N COUNT").
$versuch = 1
if (Test-Path $attemptsFile) {
    $teile = @((Get-Content -TotalCount 1 $attemptsFile) -split '\s+' | Where-Object { $_ })
    if ($teile.Count -ge 2 -and $teile[0] -eq $hm) { $versuch = [int]$teile[1] + 1 }
}

[Console]::Out.WriteLine("=== Frank: $hm (Versuch $versuch/$maxVersuche, Budget $frankBudget USD) ===")
$out = Join-Path $logDir "frank-$hm-v$versuch-$(Get-Date -Format 'yyyyMMdd-HHmmss').json"
$startHash = (& git rev-parse HEAD).Trim()
# BL-114: Frank ist eine SCHREIBENDE Rolle und hatte deshalb keinen Guard —
# damit aber auch keinen Ausgangszustand des Arbeitsbaums, an dem sich fremde
# uncommittete Arbeit von seiner eigenen unterscheiden liesse. Genau daran hing
# der blanke Rollback: Wer nicht weiss, was ihm gehoert, wirft alles weg.
# team_guard_begin schreibt nur den Schnappschuss und warnt bei unsauberem Baum
# — es verifiziert nichts und schraenkt Franks Schreibrecht nicht ein.
team_guard_begin | Out-Null

# HM-29/BL-52: Fest "Code-Fix unter site/" vorzuschreiben ist fuer
# Infra-Kaskaden sachlich falsch. Findet das Red Team etwas ausserhalb des
# Produktivcode-Ordners, muss Franks Auftrag den Ort auch nennen duerfen —
# sonst repariert er den Fund am falschen Platz oder gar nicht.
$fixOrte = $TEAM_PRODUKTIVCODE
if ($TEAM_WEITERER_CODE) {
    $fixOrte = "$TEAM_PRODUKTIVCODE (oder, wenn der Fund dort liegt: $TEAM_WEITERER_CODE)"
}
# BL-324: siehe frank.sh — die Fokus-Fassung ist der Normalfall der Fixphase,
# und ihre Bedingung fuer den Smoke-Test nannte nur den Produktivcode.
$smokeOrte = $TEAM_PRODUKTIVCODE
if ($TEAM_WEITERER_CODE) {
    $smokeOrte = "$TEAM_PRODUKTIVCODE (oder $TEAM_WEITERER_CODE)"
}
$schritt1 = "Code-Fix unter $fixOrte umsetzen.$SMOKE_SUFFIX"
if ($env:TEAM_REDTEAM_FOCUS) {
    $schritt1 = "Code-Fix im Fokus-Bereich dieser Kaskade umsetzen ($($env:TEAM_REDTEAM_FOCUS)). Betrifft der Fix $smokeOrte, zusätzlich:$SMOKE_SUFFIX"
}

$prompt = @"
$(team_briefing 'frank')

Behebe GENAU den Fund $hm aus $TEAM_BEUTEBUCH (lies dessen Reproschritte).
Falls zu $hm eine Ermittlungsakte unter $TEAM_ERMITTLUNGSAKTEN/ existiert (Axel
hat einen Fix-Plan hinterlegt), folge diesem Plan.

Franks Dreisatz — alle Schritte sind PFLICHT:
0. Reproducer scharfstellen: Die 'Reproducer-Test'-Zeile von $hm nennt eine
   Datei. Fehlt sie, lege sie an; trägt sie einen xfail/Skip-Marker, nimm ihn
   heraus. Gegenprobe: OHNE deinen Fix muss dieser Test ROT sein — fahre ihn
   einmal in diesem Zustand. Ein Fund ohne wirksamen Regressionstest gilt
   nicht als erledigt (Kit-BL-22/Kit-BL-28).
   Ist er OHNE deinen Fix schon GRÜN, fixe NICHT: Die Prämisse des Funds trägt
   nicht, und darüber entscheidet der Mensch (Kit-BL-351) — weiter wie unten
   bei BRAUCHT DER FIX DEN MENSCHEN, im Stand: was ohne Fix schon grün ist.
1. $schritt1
2. Genau EIN Commit: '${TEAM_FIX_PRAEFIX}: <was+warum> ($hm)'.
   Stage dabei namentlich, was du selbst angefasst hast — nie 'git add -A' und
   keinen Ordner blanko (Kit-BL-274). Stellt dein Fix einen Wert um, den der
   Plan festlegt (sein Abschnitt '## Verträge'), nennt der Commit-Text die
   Planstelle (Kit-BL-351).
3. $TEAM_CHANGELOG im Block '## [Unreleased]' unter '### Fixes' den Fix eintragen
   (Was+Warum) — nie unter einer Versionsnummer; fehlt '### Fixes' im Block,
   lege sie DORT an (Kit-BL-369). UND den Beutebuch-Status setzen, mit Stand:
   $TEAM_BEUTEBUCH_TOOL set $hm 'erledigt (Frank-Fix, <commit-kurzhash>)' --stand '<was gebaut ist; was offen bleibt>'
   Bleibt bewusst etwas offen, wird es ein NEUER Fund mit Status 'offen' (Kit-BL-374).
   (Den CHANGELOG-/Status-Edit im selben oder einem Folge-Commit 'docs: … ($hm)' sichern —
   die Fundnummer gehört in JEDE deiner Commit-Nachrichten, Kit-BL-236.)


Drei Dinge, die keine Rückfrage wert sind — hier steht die Antwort (Kit-BL-205):
* WAR DIE SUITE SCHON VOR DIR ROT, brichst du nicht ab. Du misst beide Stände
  (deinen Ausgangs-Commit und dein Ergebnis) und belegst, dass durch DEINEN Fix
  kein NEUER Fehlschlag entstanden ist; die vorbestehenden nennst du im
  Commit-Text. Eine absolute Auflage misst sonst eine Eigenschaft der MASCHINE
  statt eine deines Fixes — und trifft ausgerechnet den Lauf, in dem du richtig
  gearbeitet hast.
* FINDEST DU UNTERWEGS EINEN ZWEITEN, echten Fehler, der nicht zu $hm gehört,
  legst du dafür einen NEUEN Fundblock mit Status 'offen' in $TEAM_BEUTEBUCH
  an und fixt ihn NICHT. Das bestätigt 'Finder ist nicht Fixer', statt es zu
  verletzen. Ein Beifang, der nur im Log steht, ist verloren — im Feld wurde
  genau so einer nur gerettet, weil ein Mensch später das Log öffnete.
* BRAUCHT DER FIX DEN MENSCHEN — einen Entscheid des Stakeholders, einen Lauf
  an einem Zielsystem, das du nicht erreichst —, rätst du nicht: Committe, was
  ohne ihn trägt (mit $hm in der Nachricht), dann
  $TEAM_BEUTEBUCH_TOOL set $hm 'an Mensch eskaliert' --stand '<was fehlt>'
  und den Status committen ('docs: … ($hm)'); Uncommittetes verwirft die
  Fix-Phase. Ohne Promise beenden — das ist ein eigener Ausgang, kein
  Fehlversuch: Die Fix-Phase nimmt den nächsten Fund, der Bericht nennt diesen
  (Kit-BL-372).

Es liest niemand mit: Diese Sitzung ist headless. Stelle KEINE Rückfragen —
entscheide belegbar und schreibe auf, was du entschieden hast.

Schaffst du einen sauberen Fix inkl. Dreisatz, beende mit exakt:
<promise>FRANK_FIX_COMPLETE</promise>
Sonst gib das Promise NICHT aus und beschreibe das Hindernis.
"@.TrimEnd()

$rcClaude = team_claude 'frank' $TEAM_MODEL_LOOP $out $prompt '--permission-mode' 'bypassPermissions'
# BL-263: Frank hat keinen Guard-Abgleich, nur den Schnappschuss aus
# team_guard_begin — die Rohmaterial-Zone wird deshalb hier geprueft. Gemeldet,
# nicht gewertet: Das Urteil ueber den Fix bleibt beim Dreisatz.
team_raw_pruefen 'frank' | Out-Null

[Console]::Out.WriteLine("Frank: $hm Versuch $versuch kostete $TEAM_LAST_COST USD.")

# Session-Pause (HM-24): kein inhaltlicher Fehlversuch — Frank kam nie zum Zug,
# also weder Rollback noch Versuchszaehler noch Axel-Eskalation.
if ($rcClaude -eq 42) {
    Team-Fehler "[frank] $(team_pause_grund) — Fix pausiert. Kein Fehlversuch, Zähler unverändert."
    team_rollback_rolle 'frank' $startHash $hm | Out-Null
    exit 42
}

# Zwei-Schwellen-Pruefung (mit hard-limit): 0/1 = ok/Warnschwelle,
# 2 = SOFT-Cap (nur Hinweis, Fix bleibt gueltig — KEIN Rollback, KEIN
# Fehlversuch), 3 = HARD-Cap (echter Ausreisser -> Rollback+Cleanup+Zaehler).
$budgetRc = team_budget_check $TEAM_LAST_COST $frankBudget "Frank $hm" $frankHardcap
$budgetGesprengt = 0
if ($budgetRc -eq 2) {
    Team-Fehler "[frank] Soft-Cap überschritten ($TEAM_LAST_COST USD ≥ $frankBudget USD) — kein Abbruch, Fix wird normal geprüft (Hard-Cap $frankHardcap USD)."
} elseif ($budgetRc -ge 3) {
    Team-Fehler "[frank] HARD-Cap gesprengt ($TEAM_LAST_COST USD ≥ $frankHardcap USD) — Abbruch mit Rollback."
    $budgetGesprengt = 1
}

# Erfolg = Promise + IRGENDEIN neuer fix-Commit im Bereich + Status erledigt.
# Frank darf den CHANGELOG-/Status-Edit laut Prompt in einen 'docs:'-Folgecommit
# legen — deshalb NICHT verlangen, dass HEAD selbst der Fix-Commit ist.
# Ein gesprengtes Budget (HM-30) pruefen wir gar nicht erst auf Erfolg.
if ($budgetGesprengt -eq 0) {
    $neuerStatus = ''
    foreach ($z in @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list'))) {
        $sp = $z -split "`t"
        if ($sp.Count -ge 2 -and $sp[0] -eq $hm) { $neuerStatus = $sp[1] }
    }
    $headJetzt = (& git rev-parse HEAD).Trim()
    $betreffe = @(& git log "$startHash..HEAD" --pretty=%s 2>$null)
    $hatFixCommit = @($betreffe | Where-Object { $_ -and $_.Contains($TEAM_FIX_PRAEFIX) }).Count -gt 0

    # BL-372: Der Status 'an Mensch eskaliert' IST der Ausgang (Entscheid des
    # Owners) — kein neues Promise, kein Axel-Ausgang. Die Commits bleiben
    # (BL-214), der Zaehler faellt weg, die Fix-Phase nimmt den naechsten
    # Fund. Ausfuehrlich in der bash-Fassung.
    if ($neuerStatus -like 'an Mensch eskaliert*') {
        team_eskalation_sichern 'frank' $hm
        Remove-Item -Force $attemptsFile -ErrorAction SilentlyContinue
        team_steuerzeichen_pruefen 'frank' $startHash | Out-Null
        team_changelog_pruefen 'frank' $startHash '--fund' $hm
        $stand = ''
        foreach ($z in @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('list', '--stand'))) {
            $sp = $z -split "`t"
            if ($sp.Count -ge 3 -and $sp[0] -eq $hm) { $stand = $sp[2] }
        }
        Team-Fehler "[frank] $hm an den Menschen eskaliert — Stand: $stand"
        Team-Fehler '  Kein Rollback der Commits, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-372).'
        exit 46
    }

    if ((team_promise_in $TEAM_LAST_OUT 'FRANK_FIX_COMPLETE') -and
        $headJetzt -ne $startHash -and $hatFixCommit -and
        $neuerStatus -like '*erledigt*' -and
        (team_diff_beruehrt_fund $hm $startHash) -and
        (team_reproducer_liegt_vor $hm)) {
        Remove-Item -Force $attemptsFile -ErrorAction SilentlyContinue
        # BL-327: Ein Backslash-Escape, das auf dem Weg in die Datei zum
        # Steuerzeichen wurde, besteht den Dreisatz. Im Feld meldete frank.ps1
        # "Dreisatz verifiziert" ueber einem Docs-Commit mit BEL, und die
        # Vollautomatik "beendet" auf einem roten HEAD (BL-341). Ein eigener
        # Ausgang statt Fehlversuch: Der Fix ist gelandet und mit zwei Bytes
        # repariert — ein Rollback wuerfe bezahlte Arbeit weg (BL-214), und
        # Exit 0 waere die blosse Warnung. Ausfuehrlich in der bash-Fassung.
        if (-not (team_steuerzeichen_pruefen 'frank' $startHash)) {
            Team-Fehler "[frank] ${hm}: Fix und Dreisatz stehen, aber das Ergebnis trägt Steuerzeichen (siehe oben) — Exit 45 (Kit-BL-327)."
            Team-Fehler '  Kein Rollback, kein Fehlversuch: Der Fund bleibt erledigt. Die genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann weiter.'
            exit 45
        }
        # BL-351: Franks Gegenprobe als Mechanik — mit dem Fix gruen, ohne
        # ihn rot. Gruen ohne Fix geht an den Menschen (Exit 46, der Ausgang
        # aus BL-372); Franks Commits bleiben. Ausfuehrlich in der bash-Fassung.
        $gegenStand = team_reproducer_gegenprobe 'frank' $hm $startHash
        if ($gegenStand) {
            Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('set', $hm, 'an Mensch eskaliert', '--stand', $gegenStand) | Out-Null
            team_eskalation_sichern 'frank' $hm
            team_changelog_pruefen 'frank' $startHash '--fund' $hm
            Team-Fehler "[frank] $hm an den Menschen eskaliert — Stand: $gegenStand"
            Team-Fehler '  Franks Commits bleiben, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-351, der Ausgang aus Kit-BL-372).'
            exit 46
        }
        # BL-369: Steht der Eintrag im [Unreleased]-Block? Ein Hinweis, der
        # nichts sperrt — der Abschlussbericht sammelt ihn noch einmal.
        team_changelog_pruefen 'frank' $startHash '--fund' $hm
        # BL-375: Hat der Fix eine Logzeile geaendert und die Auswerteregel
        # nicht? Ein Hinweis, der nichts sperrt.
        team_auswerteregel_pruefen 'frank' $startHash
        [Console]::Out.WriteLine("[frank] $hm erledigt (Dreisatz verifiziert).")
        exit 0
    }
    # BL-28: Der Substanz-Anker allein besteht schon, wenn die Produktivdatei im
    # Diff liegt — die reservierte Testdatei muss dafuer nie entstehen. Genau so
    # ging im Feld ein Fix ohne seinen Reproducer als "erledigt" durch. Die
    # Meldung nennt den Fall getrennt, sonst liest er sich wie ein beliebiger
    # Dreisatz-Fehler.
    if (-not (team_reproducer_liegt_vor $hm)) {
        Team-Fehler "[frank] ${hm}: die im Fundblock reservierte Reproducer-Datei existiert nach dem Fix NICHT."
        Team-Fehler '  Ein quittierter Fund ohne wirksamen Regressionstest ist kein erledigter Fund (Kit-BL-28).'
    }

    # BL-214: Der VIERTE AUSGANG, jetzt auch bei Frank — genau der Fund, der
    # diesen Eintrag ausgeloest hat. ralph.ps1 faengt ihn seit BL-41 mit Exit 43
    # ab; frank.ps1 hatte fuer denselben Ausgang KEINEN Pfad und zaehlte ihn als
    # inhaltlichen Fehlversuch, mit Rollback und einem Schritt Richtung Axel.
    # Gemessen: dritter Beleg derselben Bauform in EINEM Projekt, zusammen
    # 5,86 USD reiner Werkzeugverlust. Begruendung und Abgrenzung ausfuehrlich
    # in der bash-Fassung.
    $smokeHinweis = if ($TEAM_SMOKE_TEST) { $TEAM_SMOKE_TEST } else { '(kein Smoke-Test konfiguriert)' }
    #
    # DIE ABGRENZUNG WURDE BEIM BAUEN ENGER, UND ZWAR WEIL EIN TEST SIE
    # ERZWUNGEN HAT (test_bl114_rollback_verschont_fremde_arbeit): "Log meldet
    # Erfolg UND Promise fehlt" ist NICHT das Kennzeichen des vierten Ausgangs
    # — es ist das Kennzeichen JEDES inhaltlichen Fehlversuchs. Ein Modell, das
    # den Dreisatz nicht schafft, beendet seine Sitzung ebenfalls mit
    # subtype=success und ohne Promise. Ein Riegel auf dieser Bedingung haette
    # Franks GANZE Fehlerbehandlung stillgelegt: kein Rollback, kein Zaehler,
    # keine Eskalation — nie mehr.
    #
    # Ralph darf sich das leisten, weil er zusaetzlich eine SELBSTPRUEFUNG
    # fahren kann (Commit da, Smoke-Test gruen). Franks Entsprechung ist der
    # Fix-Commit: Liegt einer im Bereich, ist bezahlte Arbeit GELANDET, und
    # genau die wirft ein Rollback weg. Liegt keiner vor, hat die Rolle nichts
    # hinterlassen — dann ist es ein gewoehnlicher Fehlversuch und bleibt einer.
    if (-not (team_promise_in $TEAM_LAST_OUT 'FRANK_FIX_COMPLETE') -and
        $headJetzt -ne $startHash -and $hatFixCommit -and
        (team_quittung_fehlt_melden 'frank' $TEAM_LAST_OUT `
            "$hm hat kein <promise>FRANK_FIX_COMPLETE</promise> gegeben." `
            "git log $startHash..HEAD — liegt ein $TEAM_FIX_PRAEFIX-Commit vor?" `
            "$smokeHinweis — ist der Baum grün?" `
            "Beides ja: den Fund von Hand auf 'erledigt (Frank-Fix, <commit>)' setzen, dann weiter." `
            'Nur eines davon: KEIN Neustart — erst nachsehen, was fehlt, sonst zahlst du den Lauf zweimal.')) {
        # BL-327: Wer hier von Hand quittiert, quittierte ein Steuerzeichen
        # mit — gemeldet wird es, der Ausgang bleibt 43.
        team_steuerzeichen_pruefen 'frank' $startHash | Out-Null
        exit 43
    }
}

# Fehlversuch: aufraeumen, zaehlen, ggf. an Axel eskalieren. Aufgeraeumt wird
# CHIRURGISCH (BL-114) — jeder Pfad, den DIESER Lauf angefasst hat, einzeln;
# fremde uncommittete Arbeit im selben Baum ueberlebt. Die Reichweite von HM-29
# bleibt erhalten: Frank laeuft mit bypassPermissions und legt auch AUSSERHALB
# des Produktivcode-Ordners neue Dateien an, und `git status --porcelain` meldet
# jede nicht ignorierte davon — nur eben namentlich statt pauschal.
# BL-228, die VIERTE Klasse von Ausgaengen, die die Rolle nicht zu verantworten
# hat: Der Aufruf scheiterte, bevor ein Modell den Auftrag sah — 0 Turns,
# 0.0000 USD, ein Netz- oder Proxyfehler. Rollback ja (der Baum soll sauber
# sein), Zaehler nein: Er misst sonst eine Rollenleistung, die es nicht gab,
# und schiebt den Fund nach drei Netzaussetzern auf die teuerste Rolle des
# Teams. Der Exit bleibt 1, damit die Stagnations-Bremse der Vollautomatik den
# ergebnislosen Lauf weiter sieht — sonst dreht sich die Fix-Phase bei totem
# Netz endlos.
if ($TEAM_LAST_KEIN_ZUG -eq 1) {
    Team-Fehler "[frank] $hm — kein Modell kam zum Zug (0 Turns, 0.0000 USD): Netz/Proxy. Rollback, aber KEIN Fehlversuch — Zähler bleibt bei $($versuch - 1), keine Eskalation an Axel."
    team_rollback_rolle 'frank' $startHash $hm | Out-Null
    exit 1
}

Team-Fehler "[frank] $hm Versuch $versuch gescheitert (Budget/Promise/Commit/Dreisatz/Substanzbezug unvollständig) — Rollback."
team_rollback_rolle 'frank' $startHash $hm | Out-Null
Set-Content -Path $attemptsFile -Value "$hm $versuch" -Encoding ascii

if ($versuch -ge $maxVersuche) {
    Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('set', $hm, 'an Axel übergeben') | Out-Null
    team_eigene_stagen $TEAM_BEUTEBUCH | Out-Null   # BL-274
    & git commit -q -m "docs(beute): $hm nach $versuch Frank-Versuchen an Axel übergeben" | Out-Null
    Remove-Item -Force $attemptsFile -ErrorAction SilentlyContinue
    [Console]::Out.WriteLine("[frank] $hm nach $maxVersuche Versuchen an Axel eskaliert.")
}
exit 1
