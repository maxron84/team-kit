# Bahn: pwsh | Gegenstueck: ralph.sh
<#
  ralph.ps1 — der headless Bau-Loop (Rolle "Ralph", siehe CLAUDE.md).
  Arbeitet den aktiven Kaskaden-Plan Stufe fuer Stufe ab, ein Commit pro Stufe.

  Aufruf:   .\ralph.cmd   (oder ueber .\vollautomatik.cmd als Phase 1)
            .\ralph.cmd --lokal | --openrouter | --entfernt
                          der Weg fuer DIESEN Lauf, statt TEAM_WEG_RALPH
                          (BL-354, Welle S3): lokal und openrouter bauen mit
                          dem Programm aus TEAM_PROGRAMM_BAU — openrouter
                          dasselbe Programm ueber OpenRouter —, entfernt ueber
                          die Agenten-CLI. Kein Weg wechselt von selbst
            .\ralph.cmd --hilfe    (diesen Kopf ausgeben; auch --help, -h)
  Env:      RALPH_BUDGET_USD  Budget pro Stufe (Default TEAM_ROLE_BUDGET_USD=20,
                              sofortiger Hard-Cap — Ralph committet als letzten
                              Schritt und hat danach ohnehin Feierabend)
            TEAM_MODEL_LOOP   Modell (Default sonnet)
            AUTH_MODE         api|abo (siehe team/lib.psm1)
            TEAM_WEG_RALPH    entfernt (die Agenten-CLI, Default), lokal:
                              je Stufe das Programm aus TEAM_PROGRAMM_BAU
                              (BL-352), oder openrouter: dasselbe Programm
                              ueber OpenRouter (siehe team.config.ps1)
  Exit:     0 = Kaskade fertig/Cap erreicht · 1 = Fehler
            2 = kein Aufruf: Der aktive Plan liegt nicht im Git oder weicht
                vom letzten Commit ab (BL-333) — committen, dann erneut
                starten; ebenso ein unbekanntes Argument, zwei verschiedene
                Zurufe, ein unbekannter Weg, `lokal` oder `openrouter` ohne
                Programm
                oder eine Programm-Stufe, die vorab abgelehnt ist (BL-352)
            42 = Session-Limit oder Abo-Anmeldung abgelaufen — Stufe pausiert (kein Fehler, State steht)
                 — oder ein abgebrochener Rollenaufruf hat Arbeit liegen lassen
                 (BL-326): sichten (committen oder verwerfen), dann erneut starten
            43 = Stufe fertig, Quittung fehlt (BL-41): Das Log meldet Erfolg,
                 das Promise fehlt. Arbeit meist FERTIG — nicht neu bauen,
                 sondern pruefen und von Hand quittieren
            45 = Stufe gebaut und quittiert, aber Steuerzeichen im Ergebnis
                 (BL-327): State steht schon auf der naechsten Stufe — nicht
                 neu bauen, die genannten Stellen reparieren und committen
            47 = lokale Stufe nicht quittiert (BL-352): Das Programm endete
                 nicht mit Exit 0 und einem Commit, oder es hat die
                 Abnahmetests veraendert. State steht, nichts zurueckgerollt,
                 kein Rueckfall auf die CLI — der Mensch entscheidet nach dem
                 Bericht des Programms (im Log und darueber)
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
# Seit Welle S3 (BL-354) nimmt es genau eines: den Zuruf eines Wegs fuer
# diesen Lauf. Alles andere endet mit 2.
$bedienung = Team-BedienungPruefen $args $PSCommandPath -MitZuruf
if ($bedienung -ge 0) { exit $bedienung }

if (-not (team_lock 'ralph')) { exit 1 }

# PLAN_DATEI: der aktive, ausgehaertete Kaskaden-Plan. Zeigt der Stakeholder
# per Zeiger-Datei .ralph-plan auf den jeweils freigegebenen Plan — Umschalten
# auf die naechste Kaskade ist damit ein Einzeiler.
$planZeiger = '.ralph-plan'
$planDatei = ''
if (Test-Path $planZeiger) {
    $planDatei = ((Get-Content -TotalCount 1 $planZeiger) -replace '\s', '')
}
if (-not $planDatei -or -not (Test-Path $planDatei)) {
    Team-Fehler "FEHLER: Kein aktiver Plan gesetzt: `"$TEAM_PLAN_ORDNER…`" > $planZeiger"
    exit 1
}

# RALPH_CAP: hoechste freigegebene Stufe. Steht als 'RALPH_CAP=<zahl>'-Zeile im
# Kopf des aktiven Plans (setzt DER ARCHITEKT bei der Aushaertung) — einzige
# Quelle, keine Doppelpflege in diesem Skript.
$ralphCap = team_ralph_cap $planDatei
if (-not ($ralphCap -match '^\d+$')) {
    Team-Fehler "FEHLER: Keine gültige RALPH_CAP=-Zeile in $planDatei."
    exit 1
}
$ralphCap = [int]$ralphCap

# BL-326: Hat ein abgebrochener Rollenaufruf Arbeit liegen lassen, haelt der
# Lauf hier an, statt dass diese Stufe sie ungeprueft uebernimmt. Fuer den
# Einzel- und den Halbautomatik-Start; unter der Vollautomatik hat deren
# Startpruefung den Stub schon gesichtet. Bewusst nur dieser eine Aufruf: Die
# gemeinsame Startpruefung (BL-330, BL-333, BL-336) setzt ihre Ralph-Anteile
# dahinter.
if ((team_wiederanlauf_pruefen) -eq 42) { exit 42 }

# BL-333: Der Plan muss im Git liegen und dem HEAD gleichen, BEVOR gebaut
# wird — Begruendung in ralph.sh. Dasselbe Werkzeug wie die Startpruefung der
# Vollautomatik; seine Zeilen gehen nach stderr.
foreach ($z in @(team_startpruefung @('plan'))) { Team-Fehler "$z" }
if ($LASTEXITCODE -eq 2) { exit 2 }

# BL-333 (2): einmal vor der Stufenschleife, was ausser Ralphs Arbeit im Baum
# liegt — Ralph hat keinen Guard, und die Warnung kam im Feld erst bei Harry.
team_guard_warnung @(team_schmutzige_pfade)

# Sofortiger Hard-Cap beim zentralen Soft-Cap-Wert (kein Soft-Fenster fuer
# Ralph): team_budget_check wird OHNE hard-limit aufgerufen, ein
# ueberschrittenes Limit liefert 2 und stoppt VOR dem State-Weiterschalten
# (kein Rollback, der Commit der Stufe bleibt — der Mensch schaltet weiter).
$ralphBudget = if ($env:RALPH_BUDGET_USD) { $env:RALPH_BUDGET_USD } else { $TEAM_ROLE_BUDGET_USD }
$stateFile = '.ralph-state'
# BL-255 (c): Welche Stufen planmaessig ausgelassen wurden. Eine Zeile je
# Stufe, angehaengt - der Abschlussbericht liest sie, und ohne sie koennte er
# den Unterschied zwischen "4 gebaut" und "4 gebaut, 1 ausgelassen" nicht
# kennen.
$uebersprungenDatei = '.ralph-uebersprungen'

function Uebersprungen-Zusatz {
    # Der Zusatz fuer die Feierabend-Zeile, oder nichts. Doppelte Nummern
    # fallen heraus - ein wiederholter Lauf derselben Stufe soll sie nicht
    # zweimal zaehlen.
    if (-not (Test-Path $uebersprungenDatei)) { return '' }
    $nummern = @(Get-Content $uebersprungenDatei |
                 Where-Object { $_ -match '^\d+$' } |
                 ForEach-Object { [int]$_ } | Sort-Object -Unique)
    if ($nummern.Count -eq 0) { return '' }
    return (" Planmäßig übersprungen: Stufe $($nummern -join ', ') (Kit-BL-255) — " +
            "der vierte Ausgang wurde dafür NICHT gemeldet.")
}

function Steuerzeichen-Halt {
    # BL-327: gerufen, NACHDEM der Zustand weitergeschaltet ist. Traegt der
    # Commit der Stufe ein Steuerzeichen, haelt der Loop mit Exit 45 an. Erst
    # weiterschalten, weil die Stufe gebaut und quittiert ist — ein
    # stehengebliebener Zustand liesse den Neustart sie ein zweites Mal bauen
    # und bezahlen. Anhalten, weil die naechste Stufe sonst auf einer
    # Zusicherung baute, die nie rot werden kann. Ausfuehrlich in ralph.sh.
    param([int]$Stufe, [int]$Naechste)
    # BL-369: Steht der Eintrag der Stufe im [Unreleased]-Block? Ein Hinweis,
    # kein Halt — vor der Steuerzeichen-Pruefung, damit ein Exit 45 ihn nicht
    # verschluckt. Entscheid des Owners: je Stufe ein Eintrag.
    team_changelog_pruefen 'ralph' $headVorher '--verlangt'
    if (team_steuerzeichen_pruefen 'ralph' $headVorher) { return }
    Team-Fehler "Ralph: Stufe $Stufe ist gebaut und quittiert ($stateFile steht auf $Naechste), aber ihr Ergebnis trägt Steuerzeichen (siehe oben) — Exit 45 (Kit-BL-327)."
    Team-Fehler '  NICHT neu bauen: die genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann erneut starten.'
    exit 45
}
$logDir = '.ralph-logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null

while ($true) {
    $stufe = ''
    if (Test-Path $stateFile) { $stufe = ((Get-Content -TotalCount 1 $stateFile) -replace '\s', '') }
    if (-not ($stufe -match '^\d+$')) {
        Team-Fehler "FEHLER: $stateFile enthält keine gültige Stufennummer."
        exit 1
    }
    $stufe = [int]$stufe
    if ($stufe -gt $ralphCap) {
        # BL-255 (c): Getrennt zaehlen. Ein Lauf, der eine Stufe planmaessig
        # ausgelassen hat, ist etwas anderes als einer, der alle gebaut hat.
        [Console]::Out.WriteLine("Ralph: Stufe $stufe liegt über RALPH_CAP=$ralphCap — Feierabend.$(Uebersprungen-Zusatz)")
        exit 0
    }

    # BL-301: Steht die Stufe gar nicht im Plan, ist das VOR dem ersten Token
    # klar — kein Aufruf, keine Kosten, und vor allem kein Rat, eine nie
    # gebaute Stufe zu quittieren. Ein Plan ohne `## Stufe N`-Bloecke wird
    # nicht beurteilt (team_plan_stufen liefert dann nichts).
    $planStufen = @(team_plan_stufen $planDatei)
    if ($planStufen.Count -and ($planStufen -notcontains $stufe)) {
        Team-Fehler "Ralph: Stufe $stufe steht nicht in $planDatei — der Plan definiert die Stufen $($planStufen[0])–$($planStufen[-1]) (Kit-BL-301)."
        Team-Fehler "  Kein Aufruf, keine Kosten. Meist zeigt $stateFile nach einem Closeout oder Planwechsel auf eine alte Nummer — oder $planZeiger auf den falschen Plan."
        Team-Fehler "  NICHT einfach eins weiterzählen: $stateFile auf die erste noch nicht gebaute Stufe DIESES Plans setzen."
        exit 1
    }

    # BL-283: In der ersten Kaskade traegt Stufe 1 den Smoke-Test in
    # team.config.ps1 ein — das Modul ist aber nur einmal geladen. Ohne das
    # Auffrischen bauten die Stufen 2..N ohne Sicherheitsnetz.
    team_smoke_auffrischen

    # Welle S3: Die Kopfzeile nennt den Weg und woher er kommt, sobald er
    # nicht der gewohnte ist (die CLI aus der Konfiguration, BL-14).
    $wegRalph = team_weg_der_rolle 'ralph'
    $wegHerkunft = team_weg_quelle_text 'ralph'
    if (team_weg_ist_programm 'ralph') {
        [Console]::Out.WriteLine("=== Ralph: Stufe $stufe $(team_weg_wort $wegRalph) ($wegHerkunft; Plan: $planDatei, Programm: $TEAM_PROGRAMM_BAU) ===")
    } elseif ($wegHerkunft -ne 'Konfiguration') {
        [Console]::Out.WriteLine("=== Ralph: Stufe $stufe über die Agenten-CLI ($wegHerkunft; Plan: $planDatei, Budget: $ralphBudget USD) ===")
    } else {
        [Console]::Out.WriteLine("=== Ralph: Stufe $stufe (Plan: $planDatei, Budget: $ralphBudget USD) ===")
    }
    # BL-274: Der Startschnappschuss der Stufe — der Auffangpfad unten staged
    # nur, was sich seither geaendert hat, nicht was schon schmutzig war.
    team_stufen_schnappschuss
    $out = Join-Path $logDir "stufe-$stufe-$(Get-Date -Format 'yyyyMMdd-HHmmss').json"

    # BL-352, BL-354 Ebene 1: Ist der Bau auf `lokal` gestellt, baut je Stufe
    # das Programm aus TEAM_PROGRAMM_BAU statt der CLI — ausfuehrlich in
    # ralph.sh. Exit 0 und ein neuer Commit sind die Quittung; jeder andere
    # Ausgang haelt an (47), ohne Rueckfall und ohne Rollback. Das Budget
    # prueft nur ein entfernter Lauf des Programms, mit derselben Regel.
    if (team_weg_ist_programm 'ralph') {
        $headVorher = (& git rev-parse HEAD 2>$null)
        team_raw_begin
        $stashVorher = team_stash_anzahl
        $rc = team_programmstufe $planDatei "$stufe" $out
        team_raw_pruefen 'ralph' | Out-Null
        team_stash_pruefen 'ralph' $stashVorher
        if ($rc -eq 47) {
            Team-Fehler "Ralph: Stufe $stufe ist $(team_weg_wort $wegRalph) NICHT quittiert — Exit 47 (Kit-BL-352). $stateFile bleibt auf $stufe; nichts zurückgerollt, kein Rückfall."
            Team-Fehler "  Der Bericht des Programms steht darüber und im Log: $out (die ganze Ausgabe daneben, .ausgabe)."
            # Welle S3 (Entscheid des Owners 2026-12-06): Der Ausweg ist
            # OpenRouter, ausdruecklich zugerufen — nicht die CLI.
            if ((Test-Path -LiteralPath $out) -and (Select-String -LiteralPath $out -Pattern '"exit": 4, "frist_s"' -SimpleMatch -Quiet)) {
                # Kit-BL-697: Das Modell war nicht zu erreichen; an der Stufe liegt es nicht.
                Team-Fehler "  Weiter: Das Modell war nicht zu erreichen, an der Stufe liegt es nicht. LM Studio prüfen (über OpenRouter: die Verbindung), dann denselben Befehl noch einmal starten (Kit-BL-697)."
            } elseif ($wegRalph -eq 'openrouter') {
                Team-Fehler "  Weiter: den Bericht lesen, dann die Stufe von Hand bauen, lokal erneut starten (.\ralph.cmd --lokal) oder nach einer Planänderung erneut starten."
            } else {
                Team-Fehler "  Weiter: den Bericht lesen, dann die Stufe von Hand bauen, für einen Lauf über OpenRouter bauen lassen (.\ralph.cmd --openrouter) oder nach einer Planänderung erneut starten."
            }
            exit 47
        } elseif ($rc -eq 2 -or $rc -eq 130) {
            exit $rc
        } elseif ($rc -ne 0) {
            exit 1
        }
        if ($TEAM_LAST_COST -and "$TEAM_LAST_COST" -ne '0') {
            [Console]::Out.WriteLine("Ralph: Stufe $stufe hat $TEAM_LAST_COST USD gekostet (das Programm baute über OpenRouter).")
            # Gesprengter Cap: Stopp VOR dem Weiterschalten, der Commit bleibt.
            $budgetRc = team_budget_check $TEAM_LAST_COST $ralphBudget "Ralph Stufe $stufe"
            if ($budgetRc -ge 2) { exit 1 }
        }
        $next = $stufe + 1
        Set-Content -Path $stateFile -Value $next -Encoding ascii
        team_programm_changelog 'ralph' $out
        Steuerzeichen-Halt $stufe $next
        [Console]::Out.WriteLine("Ralph: Stufe $stufe $(team_weg_wort $wegRalph) gebaut und quittiert — weiter mit $next.")
        continue
    }

    $prompt = @"
$(team_briefing 'ralph')

Aufgabe: Setze AUSSCHLIESSLICH Stufe $stufe aus $planDatei um.

Regeln:
1. Lies vor Beginn den [Unreleased]-Block in $TEAM_CHANGELOG — dort gelistete
   Fixes NICHT erneut bauen. Trage deine Stufe dort unter '### Added' ein
   (Was+Warum), im Commit der Stufe — nie unter einer Versionsnummer; fehlt
   '### Added' im Block, lege sie DORT an (Kit-BL-369).
2. Keine Features aus späteren Stufen vorwegnehmen.
3. $SMOKE_ZEILE
4. Genau EIN Commit: '$TEAM_FEAT_PRAEFIX(stufe$stufe): <kurzbeschreibung>'.
   Stage dabei namentlich, was du selbst angefasst hast — nie 'git add -A' und
   keinen Ordner blanko (Kit-BL-274). Kein 'git stash': Er nimmt fremde Arbeit
   im selben Arbeitsbaum mit (Kit-BL-333).
5. NUR wenn Umsetzung + Verifikation der Stufe vollständig erfüllt sind,
   beende deine Antwort mit exakt: <promise>STUFE_${stufe}_COMPLETE</promise>
   Andernfalls beschreibe, was fehlt, und gib das Promise NICHT aus.
6. Schreibt der Plan für DIESE Stufe eine Abbruchbedingung aus und trifft sie
   zu, ist das KEIN Fehlschlag: Trage den Befund in den [Unreleased]-Block ein,
   committe ihn mit Begründung und beende deine Antwort mit exakt
   <promise>STUFE_${stufe}_UEBERSPRUNGEN</promise> (Kit-BL-255). Ohne Commit und
   ohne die Abbruchbedingung im Plan gilt diese Form NICHT.
"@.TrimEnd()

    # BL-255, Riegel (b): Die zweite Quittungsform verlangt einen COMMIT mit
    # Begruendung. Gemessen wird er am Stand VOR der Stufe - danach ist nicht
    # mehr zu unterscheiden, ob die Stufe committet hat oder jemand anders.
    $headVorher = (& git rev-parse HEAD 2>$null)
    # BL-263: Ralph hat keinen Guard — die Rohmaterial-Zone des Stakeholders
    # bekommt ihren Schnappschuss hier ausdruecklich. Der Abgleich steht VOR den
    # Ausstiegen unten, damit auch eine abgebrochene Stufe gemeldet wird.
    team_raw_begin
    $stashVorher = team_stash_anzahl
    $rc = team_claude 'ralph' $TEAM_MODEL_LOOP $out $prompt '--permission-mode' 'bypassPermissions'
    team_raw_pruefen 'ralph' | Out-Null
    team_stash_pruefen 'ralph' $stashVorher
    if ($rc -eq 42) {
        Team-Fehler "Ralph: $(team_pause_grund) — Stufe $stufe pausiert. Kein Fehler, $stateFile bleibt auf $stufe. Danach erneut starten."
        exit 42
    } elseif ($rc -ne 0) {
        exit 1
    }

    [Console]::Out.WriteLine("Ralph: Stufe $stufe hat $TEAM_LAST_COST USD gekostet.")

    # BL-60: Der EFFEKT des Caps bleibt unveraendert — die MELDUNG kommt erst
    # nach der Quittungspruefung. Vorher stieg der Cap mit Exit 1 aus, BEVOR die
    # BL-41-Erkennung ueberhaupt lief; eine Stufe, die beides tut (Cap sprengen
    # UND ohne Quittung enden), meldete sich als generischer "Fehler". Das ist
    # kein Randfall: Eine lange Stufe ist teurer UND wartet eher auf einen
    # Hintergrund-Smoke-Test — die Verdeckung trifft bevorzugt die teuren
    # Stufen, bei denen ein unnoetiger Neubau am meisten kostet. Im Feld (K35)
    # trat BL-41 dreimal in einer Kaskade auf; beim dritten Mal (11,09 USD)
    # verdeckte der Cap die Erkennung.
    $budgetRc = team_budget_check $TEAM_LAST_COST $ralphBudget "Ralph Stufe $stufe"
    $capGesprengt = if ($budgetRc -ge 2) { 1 } else { 0 }

    if (team_promise_in $TEAM_LAST_OUT "STUFE_${stufe}_COMPLETE") {
        # Quittung liegt vor: Beim gesprengten Cap bleibt es beim heutigen
        # Verhalten — Stopp OHNE Weiterschalten, der Commit der Stufe bleibt.
        if ($capGesprengt -eq 1) { exit 1 }
        $next = $stufe + 1
        Set-Content -Path $stateFile -Value $next -Encoding ascii
        Steuerzeichen-Halt $stufe $next
        [Console]::Out.WriteLine("Ralph: Promise erhalten — Stufe $stufe abgeschlossen, weiter mit $next.")
        continue
    }

    if (team_promise_in $TEAM_LAST_OUT "STUFE_${stufe}_UEBERSPRUNGEN") {
        # BL-255: Die zweite Quittungsform. Sie schaltet den Zustand weiter wie
        # die erste, druckt aber einen eigenen, RUHIGEN Abschlusstext statt
        # Pruefkatalog und Warnung - eine planmaessig abgebrochene Stufe ist
        # ein geordneter Ausgang und darf nicht aussehen wie der vierte.
        #
        # Damit sie kein Schlupfloch wird, gelten beide Riegel:
        #   (a) der Plan schreibt die Abbruchbedingung fuer DIESE Stufe aus,
        #   (b) die Stufe hat committet und laesst nichts Uncommittetes liegen.
        if ($capGesprengt -eq 1) { exit 1 }
        $headNachher = (& git rev-parse HEAD 2>$null)
        if (-not (team_plan_erlaubt_uebersprung $stufe)) {
            Team-Fehler "Ralph: Stufe $stufe meldet <promise>STUFE_${stufe}_UEBERSPRUNGEN</promise>, aber $planDatei schreibt für diese Stufe KEINE Abbruchbedingung aus (Kit-BL-255)."
            Team-Fehler "  Die zweite Quittungsform gilt nur dort, wo der Plan sie vorsieht — sonst wäre sie ein Weg, eine Stufe ohne Arbeit abzuhaken."
            Team-Fehler "  Weiterweg: Plan prüfen. Gehört die Bedingung hinein, trägt der Architekt sie nach; sonst ist die Stufe zu bauen."
            exit 1
        }
        # BL-269: Laufzeitartefakte zaehlen nicht als liegengelassene Arbeit —
        # sonst blockierte die erste .ralph-uebersprungen den ZWEITEN
        # Uebersprung desselben Laufs, in jedem Projekt, dessen .gitignore die
        # Datei nicht kennt (das Update fasst die Projektdatei nicht an).
        $liegt = @(& git status --porcelain | Where-Object { $_ } |
                   ForEach-Object { $_.Substring(3) } |
                   Where-Object { $_ -notmatch $TEAM_GUARD_LAUFZEIT -and
                                  $_ -notmatch $TEAM_GUARD_IGNORIERT })
        if ($liegt.Count) {
            Team-Fehler "Ralph: Stufe $stufe meldet sich als planmäßig übersprungen, lässt aber Uncommittetes liegen (Kit-BL-255)."
            Team-Fehler "  Ein Übersprung verlangt einen Commit mit Begründung — sonst ist nicht festgehalten, WARUM die Stufe nicht gebaut wurde."
            Team-Fehler "  Weiterweg: git status ansehen, von Hand committen, dann `"$($stufe + 1)`" > $stateFile."
            exit 1
        }
        if ($headVorher -eq $headNachher) {
            Team-Fehler "Ralph: Stufe $stufe meldet sich als planmäßig übersprungen, hat aber nichts committet (Kit-BL-255)."
            Team-Fehler "  Der Befund gehört in den [Unreleased]-Block und in einen Commit — ein Übersprung ohne Spur ist von 'nicht gelaufen' nicht zu unterscheiden."
            exit 1
        }
        Add-Content -Path $uebersprungenDatei -Value $stufe -Encoding ascii
        $next = $stufe + 1
        Set-Content -Path $stateFile -Value $next -Encoding ascii
        Steuerzeichen-Halt $stufe $next
        [Console]::Out.WriteLine("Ralph: Stufe $stufe planmäßig übersprungen (Abbruchbedingung des Plans, committet) — weiter mit $next.")
        continue
    }

    # BL-41: Erst pruefen, ob der BENANNTE vierte Ausgang vorliegt (Sitzung
    # beendet, Log meldet Erfolg, Quittung fehlt) — sonst fuehrt die generische
    # Meldung den Menschen in den Plan statt in den Fehlermodus.
    $capZeile = '(Soft-Cap eingehalten.)'
    if ($capGesprengt -eq 1) {
        $capZeile = "ACHTUNG: Soft-Cap ebenfalls überschritten ($TEAM_LAST_COST USD ≥ $ralphBudget USD) — beim Neustart RALPH_BUDGET_USD anheben, sonst stoppt die nächste Stufe genauso."
    }

    # BL-61: Der dritte Ausgang. "Sonst neu bauen" warf zwei sehr verschiedene
    # Lagen zusammen — im Feld haette der Neubau 330 Zeilen fertigen, korrekten
    # Produktivcode weggeworfen (7,46 USD), weil die von der Stufe SELBST
    # geschriebenen Tests drei Aufbaufehler hatten. Gleiches Modell, gleicher
    # Prompt, gleiche Stufe: Der Neubau haette sie erneut erzeugt.
    #
    # Vor der Meldung an den Menschen: die Pruefliste SELBST fahren. Sie ist
    # neunmal im Feld mit demselben Ergebnis ausgegangen. Der gesprengte Cap
    # schliesst das aus — die Automatik darf eine Budget-Entscheidung des
    # Menschen nicht ueberschreiben.
    # TEAM_SELBSTPRUEFUNG_LEER setzt das Modul zu Beginn jeder Pruefung selbst
    # zurueck. Hier NICHT zuweisen: Eine Zuweisung im Skriptbereich legte eine
    # eigene Variable an und verdeckte die exportierte des Moduls.
    if ($capGesprengt -eq 0 -and (team_result_meldet_erfolg $TEAM_LAST_OUT) -and
        (team_quittung_selbstpruefung 'ralph' $stufe)) {
        # Committen, falls die Stufe ihre Arbeit uncommittet liegen liess: Ohne
        # Commit liefe die naechste Stufe auf einem schmutzigen Baum, und der
        # Read-Only-Guard der Sweep-Phase saehe fremde Aenderungen.
        # BL-274: namentlich, was seit dem Stufenstart geaendert wurde — minus
        # dem, was beim Start schon schmutzig war. `git add -A` nahm die
        # Handarbeit eines Menschen im selben Baum mit.
        if (@(& git status --porcelain | Where-Object { $_ }).Count -and (team_eigene_stagen '.')) {
            $botschaft = @"
$TEAM_FEAT_PRAEFIX(stufe$stufe): Arbeit der Stufe $stufe, automatisch gesichert

Die Sitzung endete als subtype=success ohne <promise> (Kit-BL-41, vierter
Ausgang) und ohne eigenen Commit. Die Selbstpruefung des Loops hat
Arbeit, Zusicherung (Kit-BL-135) und gruenen Smoke-Test bestaetigt und
quittiert die Stufe deshalb selbst. Betreff bewusst generisch: Der
Loop kennt den Inhalt der Stufe nicht - der Plan tut es.
"@
            & git commit -q -m $botschaft | Out-Null
            [Console]::Out.WriteLine("Ralph: Stufe $stufe war uncommittet — automatisch gesichert.")
        }
        $next = $stufe + 1
        Set-Content -Path $stateFile -Value $next -Encoding ascii
        Steuerzeichen-Halt $stufe $next
        [Console]::Out.WriteLine("Ralph: Quittung fehlte (Kit-BL-41), Selbstprüfung bestanden — Stufe $stufe abgeschlossen, weiter mit $next.")
        continue
    }

    # BL-301 (Befund 2): Hat die Sitzung NICHTS hinterlassen, ist das nicht
    # der vierte Ausgang, und sein Handlungsplan waere falsch — der einzige
    # konkrete Befehl darin quittiert eine nie gebaute Stufe. Stattdessen:
    # das, was die Rolle selbst als Grund nennt.
    if ($TEAM_SELBSTPRUEFUNG_LEER -eq 1) {
        Team-Fehler "Ralph: Stufe $stufe hat NICHTS hinterlassen — kein Commit, keine Änderung, kein Promise (Kit-BL-301)."
        Team-Fehler "  Das ist NICHT der vierte Ausgang: Die Stufe ist nicht gebaut. NICHT von Hand quittieren."
        Team-Fehler "  Warum, sagt die Rolle meist selbst — Anfang des result-Feldes ($TEAM_LAST_OUT):"
        Team-Fehler "    $(team_result_auszug $TEAM_LAST_OUT)"
        exit 1
    }
    $smokeHinweis = if ($TEAM_SMOKE_TEST) { $TEAM_SMOKE_TEST } else { '(kein Smoke-Test konfiguriert)' }
    if (team_quittung_fehlt_melden 'ralph' $TEAM_LAST_OUT `
            "Stufe $stufe hat kein <promise>STUFE_${stufe}_COMPLETE</promise> gegeben." `
            'git log -1 && git status — hat Ralph committet?' `
            "$smokeHinweis — ist der Baum grün?" `
            $(if (($stufe + 1) -gt $ralphCap) { "Beides ja: Stufe $stufe WAR die letzte (RALPH_CAP=$ralphCap) — von Hand quittieren (`"$($stufe + 1)`" > $stateFile) beendet den Lauf, ein Neustart hat dann nichts mehr zu tun (Kit-BL-255)." } else { "Beides ja: von Hand quittieren — `"$($stufe + 1)`" > $stateFile, dann erneut starten." }) `
            "Baum ROT? Erst prüfen, WO: Sind ausschließlich die von DIESER Stufe neu angelegten Testdateien rot (git status zeigt sie als '??'), ist der Testaufbau der wahrscheinlichere Schuldige als der Produktivcode — dann den Aufbau von Hand reparieren, OHNE eine Zusicherung abzuschwächen, statt die Stufe neu zu bauen." `
            'Ist BESTEHENDER Testbestand rot, hat die Stufe etwas gebrochen: dann neu bauen.' `
            $capZeile) {
        # BL-327: Wer hier von Hand quittiert, quittierte ein Steuerzeichen in
        # den Commits der Stufe mit — gemeldet wird es, der Ausgang bleibt 43.
        team_steuerzeichen_pruefen 'ralph' $headVorher | Out-Null
        exit 43
    }
    Team-Fehler "Ralph: KEIN Promise für Stufe $stufe — Loop stoppt. Log prüfen: $TEAM_LAST_OUT"
    exit 1
}
