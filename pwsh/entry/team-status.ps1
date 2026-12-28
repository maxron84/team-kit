# Bahn: pwsh | Gegenstueck: team-status.sh
<#
  team-status.ps1 — Monitoring-Dashboard der T.E.A.M.-Vollautomatik.
  Zeigt Kaskaden-Stand, Beutebuch-Zaehlung, Kosten, Sperr-Status und letzte
  Aktivitaet. Einmalig oder als Live-Ansicht.

  Aufruf:  .\team-status.cmd            einmalige Momentaufnahme
           .\team-status.cmd --watch    Live (Refresh alle 5 s)
           .\team-status.cmd --lokal | --openrouter | --entfernt [--watch]
                                        Die Momentaufnahme mit den Wegen, die
                                        ein Lauf mit diesem Zuruf naehme
                                        (BL-354, Welle S3) — so ruft der
                                        Abschlussbericht einer Vollautomatik
                                        mit Zuruf. Nicht mit einem buchenden
                                        Verb (Exit 2).
           .\team-status.cmd --budget   Kumulierter Kontostand (Ledger + Logs)
           .\team-status.cmd --architekt-abschluss <USD> <domaene> ["<notiz>"]
           .\team-status.cmd --akteur-abschluss <rolle> <auth> <USD> <domaene> ["<notiz>"]
                                        <auth>: abo, api oder lokal (nur mit
                                        0 USD: ein lokal gebauter Lauf ohne
                                        Rohlog, nachgetragen — BL-380)
           .\team-status.cmd --rollen-abschluss <kaskade-nr, NICHT stufe> <domaene> ["<notiz-rollen>"] ["<notiz-bau>"] [--addieren|--ersetzen] [--trotzdem] [--auch-aeltere] [--auch-neuere] [--notiz-datei <pfad>] [--bau-notiz-datei <pfad>]
           .\team-status.cmd --ledger-pruefen [--kaskade N]
                                        mit --kaskade N die Vollstaendigkeit
                                        nur dieser Kaskade (BL-380)
           .\team-status.cmd --altlast [N]
           .\team-status.cmd --beutebuch-archivieren [--dry-run]
           .\team-status.cmd --hilfe    Diesen Kopf ausgeben (auch --help, -h)

  Jede NICHT erkannte Option endet mit Exit 2 und einer Meldung auf stderr
  (BL-222) — ein vertipptes Buchungsverb darf nicht wie ein erfolgreicher
  Statusaufruf aussehen. Ohne Argument bleibt es bei der Momentaufnahme.
#>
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

$ralphCapWert = team_ralph_cap

function Rest-Ohne-Erstes {
    <#
      Gibt $Liste ohne ihr erstes Element zurueck — IMMER als Array.

      BL-142: Hier stand dreimal `$rest = if ($rest.Count -gt 1) {
      @($rest[1..($rest.Count - 1)]) } else { @() }`. Der `@(...)`-Ausdruck
      erzeugt zwar ein Array, aber die Rueckgabe aus einem if-BLOCK laeuft
      durch die Ausgabepipeline, und die entpackt ein EINELEMENTIGES Array zu
      seinem Element. Bei genau zwei Notizen wurde $rest damit zum String.

      Der Fehlermodus ist keiner, den man beim Lesen sieht: Ein String HAT eine
      Count-Property (Wert 1), die Bedingung `$rest.Count` traegt also weiter —
      erst `$rest[0]` liefert dann einen [Char] statt einer Zeichenkette, und
      `.StartsWith()` gibt es dort nicht. Die Meldung im Feld lautete
      "[System.Char] does not contain a method named 'StartsWith'", gefolgt von
      "Unbekannter Modus 'K'" — dem ersten Zeichen der zweiten Notiz.

      Das unaere Komma ist der Grund, warum diese Funktion ueberhaupt existiert:
      `return ,$neu` legt das Array in ein einelementiges Array, die Pipeline
      entpackt genau diese eine Schicht, und beim Aufrufer kommt das Array
      unversehrt an. Ohne das Komma haette die Funktion denselben Fehler wie
      die drei Zeilen, die sie ersetzt.
    #>
    param([object]$Liste)
    $n = @($Liste).Count
    if ($n -le 1) { return ,@() }
    $neu = @($Liste)[1..($n - 1)]
    return ,@($neu)
}

function Status-ArchitektZeile {
    <#
      "beschriftung<TAB>USD" der Architekt-Kennzahl — EINE Quelle fuer BEIDE
      Ansichten (Momentaufnahme und --budget).

      BL-18 (Feld A, Closeout K3): Der Zusatz "nicht im Gesamt
      enthalten" stand in --budget UNBEDINGT — er gilt aber nur fuer den Modus
      "geschaetzt". Im Modus "echt" stammt der Wert aus einer Ledger-Zeile
      DIESER Kaskade, und die summiert der Kontostand mit. Der Modus schaltet
      ausgerechnet beim Kaskaden-Abschluss um, also genau dann, wenn die Zahl
      abgelesen und weitergegeben wird: Im Feld haette der beim Wort genommene
      Kontostand 81.27 statt 71.57 USD ergeben, 13 % zu viel.

      Zweiter Teil desselben Befunds: Der Wert ist KASKADENSCHARF, waehrend die
      Zeilen daneben lebenslang kumulieren. Die Beschriftung nennt den
      Bezugsrahmen deshalb ausdruecklich ("K3").
    #>
    $teile = (team_architekt_stand) -split "`t"
    $usd = $teile[0]
    $status = if ($teile.Count -ge 2) { $teile[1] } else { 'geschätzt' }
    $kaskade = team_architekt_kaskade
    $bezug = if ($status -eq 'echt') { 'im Gesamt enthalten' } else { 'nicht im Gesamt enthalten' }
    $rahmen = if ($kaskade) { "K$kaskade " } else { '' }
    Write-Output "Architekt $rahmen($status, $bezug)`t$usd"
}

function Status-Einmal {
    [Console]::Out.WriteLine('════════════════════════════════════════════════════════')
    [Console]::Out.WriteLine("  T.E.A.M.-Status — $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
    [Console]::Out.WriteLine('════════════════════════════════════════════════════════')

    # Kaskade
    $stufe = '?'
    if (Test-Path '.ralph-state') { $stufe = ((Get-Content -TotalCount 1 '.ralph-state') -replace '\s', '') }
    $capAnzeige = if ($ralphCapWert) { $ralphCapWert } else { '?' }
    [Console]::Out.WriteLine("  Kaskade : nächste Stufe $stufe / Cap $capAnzeige")
    if ($ralphCapWert -match '^\d+$' -and [int]$ralphCapWert -ne 0 -and
        $stufe -match '^\d+$' -and [int]$stufe -gt [int]$ralphCapWert) {
        [Console]::Out.WriteLine('            → Bau abgeschlossen (Ralph hat Feierabend).')
    }

    # Sperre — hier zeigt sich die pwsh-Bahn von ihrer besseren Seite: Der
    # Oeffnungsversuch mit FileShare::None ist eine echte Probe, waehrend die
    # Bash-Fassung auf ein kooperatives flock angewiesen ist.
    # BL-199: Die Frage geht an team_pipeline_laeuft, weil es seit BL-190 ZWEI
    # Sperrartefakte gibt und die Antwort DREI Zustaende hat. Hier stand die
    # Dateiprobe ausgeschrieben — und meldete `idle` auf eine Sperre der
    # bash-Bahn, die sie nicht kennt. Ein Bericht, der eine laufende Pipeline
    # als idle ausweist, ist schlimmer als gar keiner.
    # BL-338: Haelt der AUFRUFER die Sperre (TEAM_LOCK_HELD=1, gesetzt von
    # team_lock und an Kindprozesse vererbt), waere "laeuft gerade" eine
    # Aussage ueber den Bericht selbst — so stand es am Ende jedes Laufs im
    # Abschlussbericht. Die Halbautomatik setzt die Variable ebenfalls; in
    # ihrem Status-Menue ist "dieser Lauf" die Sitzung, die das Menue zeigt.
    # Ohne die Variable fragt der Bericht wie bisher die gemeinsame Funktion.
    if ($env:TEAM_LOCK_HELD -eq '1') {
        [Console]::Out.WriteLine('  Pipeline: 🟢 dieser Lauf (Sperre gehalten vom Aufrufer)')
    } else {
        switch (team_pipeline_laeuft) {
            0 { [Console]::Out.WriteLine('  Pipeline: 🟢 läuft gerade (Sperre gehalten)') }
            2 {
                [Console]::Out.WriteLine("  Pipeline: 🟡 unbekannt — es liegt eine Sperre der anderen Bahn ($TEAM_LOCK_ORDNER),")
                [Console]::Out.WriteLine('            deren Prozess von hier aus nicht prüfbar ist (Kit-BL-199). Vor einem')
                [Console]::Out.WriteLine('            Start selbst nachsehen; ist der Lauf durch, den Ordner entfernen.')
            }
            default { [Console]::Out.WriteLine('  Pipeline: ⚪ idle') }
        }
    }
    # BL-362: siehe team-status.sh — eine Zeile, kein Abbruch.
    if ($env:CLAUDECODE) {
        [Console]::Out.WriteLine('  Sitzung : ⚠ aus einer Claude-Code-Sitzung gestartet (CLAUDECODE ist gesetzt) — die Rollenaufrufe lassen deren Sitzungsvariablen weg (Kit-BL-362); einen langen Lauf startest du besser in einem eigenen Terminal.')
    }

    # Beutebuch
    [Console]::Out.WriteLine('  ──────── Beutebuch ────────')
    $counts = @(Team-Werkzeug $TEAM_BEUTEBUCH_TOOL @('count') 2>$null | Where-Object { $_ })
    # ACHTUNG, POWERSHELL-FALLE (gilt fuer jeden -f-Ausdruck in dieser Datei):
    # Der Formatausdruck braucht EIGENE Klammern. In
    # [Console]::Out.WriteLine(...) ist das Komma der Argumenttrenner der
    # METHODE, nicht der Array-Operator — `WriteLine('{0} {1}' -f $a, $b)` wird
    # zu `WriteLine(('{0} {1}' -f $a), $b)`, und -f bekommt ein Argument fuer
    # zwei Platzhalter. Das faellt erst zur Laufzeit auf, mitten in einem
    # Bericht, und sieht aus wie ein Datenfehler statt wie ein Syntaxproblem.
    if ($counts.Count) {
        foreach ($z in $counts) {
            $sp = $z -split "`t"
            $n = if ($sp.Count -ge 2) { $sp[1] } else { '' }
            [Console]::Out.WriteLine(('    {0,-32} {1}' -f $sp[0], $n))
        }
    } else {
        [Console]::Out.WriteLine('    (keine Funde)')
    }

    # Kosten — LEBENSLANG kumuliert, NICHT "dieser Lauf" (BL-24). Die
    # Aufschluesselung summiert alle *nicht archivierten* Logs; die
    # verlaessliche Gesamtzahl ist die Ledger-gestuetzte "Gesamt"-Zeile. Die
    # Pro-Lauf-Kosten stehen separat in der Vollautomatik-Schlusszeile.
    [Console]::Out.WriteLine('  ──────── Kosten (lebenslang kumuliert) ────────')
    $kRalph = team_kosten_summe @('.ralph-logs')
    $kTeam = team_kosten_summe @('.team-logs')
    $kGesamt = team_kontostand_gesamt
    $az = (Status-ArchitektZeile) -split "`t"
    [Console]::Out.WriteLine('    Ralph-Logs (Bau, o. Archiv)   : {0,9} USD' -f $kRalph)
    [Console]::Out.WriteLine('    Team-Logs (Fixe, o. Archiv)   : {0,9} USD' -f $kTeam)
    [Console]::Out.WriteLine(('    {0,-30}: {1,9} USD' -f $az[0], $az[1]))
    [Console]::Out.WriteLine('    Gesamt-Kontostand (inkl. Ledger): {0,9} USD' -f $kGesamt)

    # BL-264: Welches Modell die Rollen fuhren, stand bis hierher NUR in den
    # Rohlogs — im Feld liefen 126 Rollenlaeufe auf einer aelteren
    # Sonnet-Version, weil die CLI im PATH aelter war als die der IDE. Nur
    # `--version`, kein Modellaufruf. Ausfall des Werkzeugs bricht den Status
    # nicht ab.
    # BL-354, Welle S3: Wer auf welchem Weg laeuft und woher der Weg kommt —
    # Konfiguration, Umgebung oder der Zuruf dieses Aufrufs (die
    # Vollautomatik reicht ihren fuer den Abschlussbericht weiter).
    [Console]::Out.WriteLine('  ──────── Wege (Kit-BL-354) ────────')
    $cliGerufen = $false
    foreach ($r in $TEAM_WEG_ROLLEN) {
        $wegName = if ($r -eq 'ralph') { 'Bau (Ralph)' } else { $r.Substring(0, 1).ToUpper() + $r.Substring(1) }
        $weg = team_weg_der_rolle $r
        [Console]::Out.WriteLine("    ${wegName}: $(team_weg_wort $weg) ($(team_weg_quelle_text $r))")
        if ($weg -eq 'entfernt') { $cliGerufen = $true }
    }
    # BL-384: der Architekt dazu. Kein Orchestrator startet ihn, darum steht er
    # nicht in TEAM_WEG_ROLLEN; ohne Programm ist er Claude in einer Sitzung.
    $weg = team_weg_der_rolle 'architekt'
    $wegName = if ($weg -eq 'entfernt') { 'Claude in deiner Sitzung' } else { team_weg_wort $weg }
    [Console]::Out.WriteLine("    Architekt: $wegName ($(team_weg_quelle_text 'architekt'))")
    [Console]::Out.WriteLine('  ──────── Modell & CLI ────────')
    # BL-381: Die Version der Agenten-CLI nur, wenn ein Weg sie ruft.
    $cliBefehl = if ($TEAM_CLAUDE_BIN) { $TEAM_CLAUDE_BIN } else { 'claude' }
    $modellArgs = @('modelle', '.ralph-logs', '.team-logs')
    if ($cliGerufen) { $modellArgs += @('--cli', $cliBefehl) }
    try {
        foreach ($z in @(Team-Werkzeug $TEAM_KOSTEN_TOOL $modellArgs 2>$null)) {
            [Console]::Out.WriteLine("    $z")
        }
    } catch { }
    if (-not $cliGerufen) {
        [Console]::Out.WriteLine('    Agenten-CLI: von keinem Weg gerufen — Bau und Prüfrollen laufen über ihr Programm (Kit-BL-381).')
    }

    # BL-237: siehe team-status.sh. Leere Werte werden gar nicht erst
    # uebergeben — eine aeltere pwsh liesse ein leeres Argument fallen, und
    # der naechste Schalter wuerde zum Wert.
    $pyZone = @(($TEAM_KOSTEN_TOOL -split '\s+') | Where-Object { $_ })[0]
    $zoneArgs = @('pruefen', '--plan-ordner', $TEAM_PLAN_ORDNER)
    # BL-352 (3): die abgeleitete Liste aus lib.psm1 — baut ein Programm,
    # gehoeren die Abnahmetests jeder Stufe dazu und sind kein Fund.
    if ($TEAM_PLAN_ORDNER_FREMD) { $zoneArgs += @('--bestand', "$TEAM_PLAN_ORDNER_FREMD") }
    if ($TEAM_WEITERER_CODE) { $zoneArgs += @('--weiterer', "$TEAM_WEITERER_CODE") }
    try {
        $zone = @(Team-Werkzeug "$pyZone team/tools/schreibzone.py" $zoneArgs 2>$null)
        if ($zone.Count) {
            [Console]::Out.WriteLine('  ──────── Schreibzone ────────')
            foreach ($z in $zone) { [Console]::Out.WriteLine($z) }
        }
    } catch { }
    # Skizze H, Welle S6 — der Rueckkanal als Pflicht (Gegenstueck zu
    # team-status.sh): abweichende Kit-Dateien mit dem Weg ueber kit-melden.
    try {
        $kitStand = @(Team-Werkzeug "$pyZone team/tools/kit_stand.py" @('abweichend', '--ziel', '.') 2>$null)
        if ($kitStand.Count) {
            [Console]::Out.WriteLine('  ──────── Kit-Stand (Welle S6) ────────')
            foreach ($z in ($kitStand | Select-Object -First 10)) { [Console]::Out.WriteLine("    $z") }
            [Console]::Out.WriteLine('    → Eine Aenderung am Kit gehoert ans Kit: .\kit-melden.cmd neu --titel "…"')
        }
    } catch { }

    # Letzte Aktivitaet
    [Console]::Out.WriteLine('  ──────── Letzte Commits ────────')
    $log = @(& git log --oneline -5 2>$null)
    if ($log.Count) { foreach ($z in $log) { [Console]::Out.WriteLine("    $z") } }
    else { [Console]::Out.WriteLine('    (kein Git-Log)') }
    # Neue Laeufe schreiben vollautomatik-*.log; aeltere (vor der Umbenennung
    # pock/wache -> halbautomatik/vollautomatik, BL-19) heissen noch wache-*.log.
    $letzte = @(Get-ChildItem -Path '.team-logs' -Filter '*.log' -File -ErrorAction SilentlyContinue |
                Where-Object { $_.Name -like 'vollautomatik-*' -or $_.Name -like 'wache-*' } |
                Sort-Object LastWriteTime -Descending | Select-Object -First 1)
    # BL-338: Ruft die Vollautomatik diesen Bericht, ist das juengste Lauf-Log
    # ihr EIGENES — Rolle-Starten haengt jede Zeile dieses Berichts sofort
    # daran an. Die "letzten 3 Zeilen" waren dann Zeilen dieses Berichts. Die
    # Vollautomatik nennt ihr Log in TEAM_LAUF_LOG; ist es das juengste,
    # entfaellt der Abschnitt. TEAM_LOCK_HELD reicht dafuer nicht: Die
    # Halbautomatik setzt es auch, und in ihrem Menue ist das juengste Log das
    # eines frueheren Laufs. Verglichen werden volle Pfade — relativ zur
    # PowerShell-Position (Team-Pfad), dann normalisiert.
    if ($letzte.Count -and $env:TEAM_LAUF_LOG) {
        $eigenes = [System.IO.Path]::GetFullPath((Team-Pfad $env:TEAM_LAUF_LOG))
        if ([System.IO.Path]::GetFullPath($letzte[0].FullName) -eq $eigenes) {
            $letzte = @()
        }
    }
    if ($letzte.Count) {
        [Console]::Out.WriteLine("  ──────── Vollautomatik (letzte 3 Zeilen: $($letzte[0].Name)) ────────")
        foreach ($z in @(Get-Content -Tail 3 $letzte[0].FullName)) { [Console]::Out.WriteLine("    $z") }
    }
    [Console]::Out.WriteLine('════════════════════════════════════════════════════════')
}

function Status-Budget {
    # Kumulierter Kontostand = historische Ledger-Basis plus aktuelle lokale
    # Logs, Abo/API getrennt ausgewiesen. Mit leeren Log-Ordnern ist die
    # Ausgabe exakt die Ledger-Basissumme.
    $split = (team_kosten_split @('.ralph-logs', '.team-logs')) -split "`t"
    $abo = if ($split.Count -ge 1 -and $split[0]) { [double]$split[0] } else { 0.0 }
    $api = if ($split.Count -ge 2 -and $split[1]) { [double]$split[1] } else { 0.0 }
    $lsplit = (team_ledger_split) -split "`t"
    $ledgerAbo = if ($lsplit.Count -ge 1 -and $lsplit[0]) { [double]$lsplit[0] } else { 0.0 }
    $ledgerApi = if ($lsplit.Count -ge 2 -and $lsplit[1]) { [double]$lsplit[1] } else { 0.0 }
    $ledgerGemischt = if ($lsplit.Count -ge 3 -and $lsplit[2]) { $lsplit[2] } else { '0.0000' }
    $gesamt = team_kontostand_gesamt
    $az = (Status-ArchitektZeile) -split "`t"

    # Der Ledger-Anteil wird zu den Live-Logs addiert, damit die beiden
    # Kopfzeilen nach einer Archivierung nicht mehr nur den Live-Teil zeigen.
    # "gemischt" bleibt eine eigene, ehrliche dritte Zeile statt geraten
    # aufgeteilt zu werden.
    $apiGesamt = ($api + $ledgerApi).ToString('F4', [cultureinfo]::InvariantCulture)
    $aboGesamt = ($abo + $ledgerAbo).ToString('F4', [cultureinfo]::InvariantCulture)

    [Console]::Out.WriteLine('════════════════════════════════════════════════════════')
    [Console]::Out.WriteLine("  T.E.A.M.-Kontostand — $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
    [Console]::Out.WriteLine('════════════════════════════════════════════════════════')
    [Console]::Out.WriteLine("  real via API abgerechnet           : $apiGesamt USD")
    [Console]::Out.WriteLine("  Abo-Gegenwert (nicht abgerechnet)  : $aboGesamt USD")
    [Console]::Out.WriteLine("  gemischt (Ledger, nicht aufteilbar): $ledgerGemischt USD")
    [Console]::Out.WriteLine(('  {0,-35}: {1} USD' -f $az[0], $az[1]))
    [Console]::Out.WriteLine("  Gesamt (Basis + laufend), lebenslang: $gesamt USD")

    # Domaenengetrennte Ledger-Aufstellung (BL-29). Nur die committete Ledger
    # traegt eine Domaene je Zeile — Altzeilen davor zaehlen als
    # "unzugeordnet", NIE stillschweigend einer Domaene zugeschlagen.
    #
    # BL-9: Der Block erscheint nur, wenn dieses Projekt WIRKLICH mehrere
    # Domaenen fuehrt. Bei genau einer wiederholt er nur die Gesamtsumme. Eine
    # Zeile, die immer null zeigt, erzieht dazu, den ganzen Block zu ueberlesen.
    $ledgerGesamt = [double](team_ledger_summe)
    $domaenen = @(($TEAM_DOMAENEN -replace ',', ' ') -split '\s+' | Where-Object { $_ })
    if ($domaenen.Count -gt 1) {
        [Console]::Out.WriteLine('  ──────── Domänen (Ledger-Basis) ────────')
        $summeDomaenen = 0.0
        foreach ($d in $domaenen) {
            $wert = team_ledger_domaene $d
            [Console]::Out.WriteLine(('    📦 {0,-30}: {1} USD' -f $d, $wert))
            $summeDomaenen += [double]$wert
        }
        $unzugeordnet = ($ledgerGesamt - $summeDomaenen).ToString('F4', [cultureinfo]::InvariantCulture)
        [Console]::Out.WriteLine(('    ⚪ {0,-30}: {1} USD' -f 'unzugeordnet', $unzugeordnet))
    }

    # BL-23: KEIN B/A-Prozent. Der Gesamt-Kontostand (lebenslang) und der
    # Pro-Lauf-Deckel sind strikt getrennte Kennzahlen — sie gegeneinander zu
    # prozentuieren suggeriert faelschlich ein "gesprengtes Budget" (real 205 %
    # ausgeschoepft), obwohl die Pro-Lauf-Durchsetzung davon voellig unberuehrt
    # ist. Die Empfehlung wird nur informativ ausgewiesen.
    $empfehlung = team_budget_empfehlung
    if ($empfehlung) {
        $d = 0.0
        # Kultur fest: Ein deutsches Windows laese "40.00" sonst als 4000.
        [double]::TryParse($empfehlung, [System.Globalization.NumberStyles]::Float,
                           [cultureinfo]::InvariantCulture, [ref]$d) | Out-Null
        [Console]::Out.WriteLine("  Empf. Pro-Lauf-Deckel (naechster Lauf): $($d.ToString('F2',[cultureinfo]::InvariantCulture)) USD")
        [Console]::Out.WriteLine('  Hinweis: Pro-Lauf-Deckel gilt gegen die Kosten EINES Laufs,')
        [Console]::Out.WriteLine('           nicht gegen den kumulierten Gesamt-Kontostand oben.')
    }

    # Skizze D: Der Kontostand prueft ungefragt seine eigene Vollstaendigkeit
    # mit — und zwar gegen die archivierten Rohlogs, also gegen eine ANDERE
    # Quelle als die Zahlen darueber. Genau das fehlte bei BL-1/BL-4/BL-5: Alle
    # drei Berichte zogen ihre Kennzahl aus derselben Quelle wie der Fehler und
    # bestaetigten ihn deshalb, statt ihn zu zeigen. Bewusst nur ANZEIGE.
    $befunde = @(Team-Werkzeug $TEAM_KOSTEN_TOOL @('ledger-pruefen') 2>$null)
    $warnungen = @($befunde | Where-Object { $_ -like '`[WARNUNG`]*' })
    if ($warnungen.Count) {
        [Console]::Out.WriteLine('  ──────── Ledger-Konsistenz ────────')
        foreach ($z in $warnungen) { [Console]::Out.WriteLine("    $z") }
        [Console]::Out.WriteLine('    → Details: .\team-status.cmd --ledger-pruefen')
    }
    [Console]::Out.WriteLine('════════════════════════════════════════════════════════')
}

function Status-Buchen {
    <#
      BL-349: Faehrt eine Buchung, gibt ihre Ausgabe AUF DEN BILDSCHIRM und
      liefert nur den Exit-Code zurueck.

      Der Verteiler endet mit `exit (Status-…Abschluss $rest)`, und `exit (…)`
      nimmt alles, was die Funktion in den Ausgabestrom schreibt, als ihren
      Rueckgabewert — auch die Zeilen von kosten.py. Die Erfolgsmeldung mit
      der gebuchten Achse (BL-143) und der Hinweis aus BL-252 erschienen
      deshalb nie, und ein Werkzeug, das auf stdout schrieb und rot endete,
      endete hier mit Exit 0. Dieselbe Bauart wie Status-Hilfe und
      Status-Altlast: [Console]::Out, nicht Out-Host — das schreibt an einer
      Umleitung vorbei, und wer die Ausgabe liest, saehe nichts. stderr laeuft
      unveraendert durch; der Fehlerweg kam schon immer an.

      $Aufruf ist ein Skriptblock und sieht die Variablen des Aufrufers.
      $LASTEXITCODE wird DIREKT danach gesichert, bevor ein anderer Aufruf ihn
      ueberschreibt.
    #>
    param([scriptblock]$Aufruf)
    $ausgabe = @(& $Aufruf)
    $rc = $LASTEXITCODE
    foreach ($z in $ausgabe) { [Console]::Out.WriteLine("$z") }
    return [int]$rc
}

function Status-ArchitektAbschluss {
    <#
      A1-Ersetzung (BL-28): haengt die echte Architekt-Ledger-Zeile an und
      ersetzt dabei eine vorhandene Zeile derselben Kaskade (Idempotenz).

      BL-143: Dieser Wrapper las ausschliesslich die ersten DREI Argumente —
      genau der Fehler, den BL-26 fuer --akteur-abschluss abgetragen hat, hier
      nur nie nachgezogen. Das Architekten-Briefing sagt woertlich "Schalter
      des Werkzeugs — --kaskade, --addieren, --ersetzen — haenge ich hinten an;
      der Wrapper reicht sie durch", und fuer DIESEN Wrapper stimmte das nicht.
      Aufgefallen ist es erst, als --auth ueberhaupt etwas zu uebergeben hatte.
    #>
    param([string[]]$Argumente)
    $usd = if ($Argumente.Count -ge 1) { $Argumente[0] } else { '' }
    $domaene = if ($Argumente.Count -ge 2) { $Argumente[1] } else { '' }
    if (-not $usd -or -not $domaene) {
        Team-Fehler 'Nutzung: team-status --architekt-abschluss <USD> <domaene> ["<notiz>"] [weitere kosten.py-Schalter]'
        return 1
    }
    $rest = @()
    if ($Argumente.Count -gt 2) { $rest = @($Argumente[2..($Argumente.Count - 1)]) }
    # Ein Argument, das mit -- beginnt, ist NIE die Notiz (Lehre BL-26).
    $notiz = ''
    if ($rest.Count -and $rest[0] -and -not $rest[0].StartsWith('--')) {
        $notiz = $rest[0]
        $rest = Rest-Ohne-Erstes $rest      # BL-142
    }
    $a = @('architekt-abschluss', '--usd', $usd, '--domaene', $domaene)
    if ($notiz) { $a += @('--notiz', $notiz) }
    if ($rest.Count) { $a += $rest }
    return (Status-Buchen { Team-Werkzeug $TEAM_KOSTEN_TOOL $a })   # BL-349
}

function Status-AkteurAbschluss {
    <#
      Rollen-agnostische A1-Ersetzung (BL-33). BL-26: Der Wrapper las
      ausschliesslich die ersten fuenf Argumente — jedes weitere fiel
      kommentarlos weg. `--kaskade vor-23` erreichte das Werkzeug damit nie,
      das leitete die Nummer aus .ralph-plan ab und ersetzte im Feld eine
      fremde, abgeschlossene Zeile ueber 8,4678 USD. Verschaerfend: Ein
      veralteter .ralph-plan-Zeiger ist nach jedem Closeout der NORMALZUSTAND,
      die Fehlbuchung trifft also systematisch die zuletzt abgeschlossene
      Kaskade.

      Ein Argument, das mit -- beginnt, ist NIE die Notiz — sonst waere
      `… <domaene> --kaskade 22` als Notiztext "--kaskade" gebucht worden.
    #>
    param([string[]]$Argumente)
    if ($Argumente.Count -lt 4 -or -not $Argumente[0] -or -not $Argumente[1] -or
        -not $Argumente[2] -or -not $Argumente[3]) {
        Team-Fehler 'Nutzung: team-status --akteur-abschluss <rolle> <auth:abo|api|lokal> <USD> <domaene> ["<notiz>"] [weitere kosten.py-Schalter]'
        return 1
    }
    $rolle, $auth, $usd, $domaene = $Argumente[0..3]
    $rest = @()
    if ($Argumente.Count -gt 4) { $rest = @($Argumente[4..($Argumente.Count - 1)]) }
    $notiz = ''
    if ($rest.Count -and $rest[0] -and -not $rest[0].StartsWith('--')) {
        $notiz = $rest[0]
        $rest = Rest-Ohne-Erstes $rest
    }
    return (Status-Buchen {   # BL-349
        team_akteur_abschluss $rolle $auth $usd $domaene $notiz '.budget-ledger' '.' @rest
    })
}

function Status-RollenAbschluss {
    <#
      Kaskadenscharfer Abschluss BEIDER Kostenquellen (BL-4): .team-logs
      (Harry/Marv/Frank/Axel -> rolle=roles) UND .ralph-logs (Bau ->
      rolle=ralph). Zwei getrennte Ledger-Zeilen, EINE Bedienhandlung: Ralphs
      Baukosten fielen im Feld nur deshalb aus dem committeten Ledger, weil sie
      einen zweiten, nirgends vorgeschriebenen Befehl gebraucht haetten.

      Beide Verben laufen unabhaengig: Bricht einer ab (z. B. BL-5-Bestand),
      wird der andere trotzdem versucht und der Fehler am Ende gemeldet.

      BL-34: Die beiden Zeilen bekommen GETRENNTE Notizen. Fehlt die Bau-Notiz,
      wird sie aus dem Plannamen ABGELEITET — der Text des Menschen wird nicht
      mehr auf eine Zeile kopiert, die er nicht beschreibt.

      BL-220/BL-221/BL-266: kosten.py kennt drei weitere Schalter
      (--trotzdem, --auch-aeltere, --auch-neuere). Sie werden hier
      DURCHGEREICHT statt weggeworfen — die Lehre aus BL-143, wo genau das
      einem Wrapper passiert ist.
    #>
    param([string[]]$Argumente)
    $kaskade = if ($Argumente.Count -ge 1) { $Argumente[0] } else { '' }
    $domaene = if ($Argumente.Count -ge 2) { $Argumente[1] } else { '' }
    if (-not $kaskade -or -not $domaene) {
        Team-Fehler 'Nutzung: team-status --rollen-abschluss <kaskade-nr, NICHT stufe> <domaene> ["<notiz-rollen>"] ["<notiz-bau>"] [--addieren|--ersetzen] [--trotzdem] [--auch-aeltere] [--auch-neuere] [--notiz-datei <pfad>] [--bau-notiz-datei <pfad>]'
        return 1
    }
    $rest = @()
    if ($Argumente.Count -gt 2) { $rest = @($Argumente[2..($Argumente.Count - 1)]) }
    $notiz = ''
    $bauNotiz = ''
    if ($rest.Count -and $rest[0] -and -not $rest[0].StartsWith('--')) {
        $notiz = $rest[0]; $rest = Rest-Ohne-Erstes $rest
    }
    if ($rest.Count -and $rest[0] -and -not $rest[0].StartsWith('--')) {
        $bauNotiz = $rest[0]; $rest = Rest-Ohne-Erstes $rest
    }
    $erlaubt = @('--addieren', '--ersetzen', '--trotzdem', '--auch-aeltere',
                 '--auch-neuere')
    $schalter = @()
    $notizDatei = ''
    $bauNotizDatei = ''
    $liste = @($rest)
    for ($i = 0; $i -lt $liste.Count; $i++) {
        $s = $liste[$i]
        if (-not $s) { continue }
        # BL-249/BL-245: Der Text kommt aus einer Datei und muss durch keine
        # Shell — weder an die 8191-Zeichen-Grenze von cmd.exe noch durch eine
        # zweite Zerlegung an einem Anfuehrungszeichen.
        if ($s -in @('--notiz-datei', '--bau-notiz-datei')) {
            if ($i + 1 -ge $liste.Count -or -not $liste[$i + 1]) {
                Team-Fehler "$s braucht einen Pfad"
                return 1
            }
            if ($s -eq '--notiz-datei') { $notizDatei = $liste[$i + 1] } else { $bauNotizDatei = $liste[$i + 1] }
            $i++
            continue
        }
        if ($s -notin $erlaubt) {
            Team-Fehler "Unbekannter Schalter '$s' — erlaubt: $($erlaubt -join ', '), --notiz-datei <pfad>, --bau-notiz-datei <pfad>"
            Team-Fehler '  Stammt das Wort aus einer Notiz? Ein Anführungszeichen IM Notiztext zerlegt sie unterwegs in Einzelteile — die Notiz dann in eine Datei schreiben und mit --notiz-datei <pfad> übergeben (Kit-BL-245).'
            return 1
        }
        $schalter += $s
    }
    # Nur ableiten, wenn der Mensch nichts eigenes gesagt hat. Bleibt die
    # Ableitung leer, schreibt kosten.py seinen eigenen Vorspann — ehrlich
    # unbeschriftet ist besser als falsch beschriftet.
    if (-not $bauNotiz -and -not $bauNotizDatei) { $bauNotiz = team_bau_notiz }

    # BL-34: je Zielrolle der EIGENE Text, nie derselbe zweimal.
    $verbArgumente = {
        param([string]$Verb)
        $a = @($Verb, '--kaskade', $kaskade, '--domaene', $domaene)
        $datei = if ($Verb -eq 'ralph-abschluss') { $bauNotizDatei } else { $notizDatei }
        $text = if ($Verb -eq 'ralph-abschluss') { $bauNotiz } else { $notiz }
        if ($datei) { $a += @('--notiz-datei', $datei) }
        elseif ($text) { $a += @('--notiz', $text) }
        $a += '--archivieren'
        if ($schalter.Count) { $a += $schalter }
        return , $a
    }

    # BL-239: ERST beide Haelften pruefen, DANN buchen. Bis hierher liefen die
    # Verben unabhaengig: Hielt der BL-221-Riegel die eine Haelfte an, war die
    # andere schon gebucht und archiviert — und die Meldung sagte "NICHTS
    # gebucht, NICHTS archiviert". Der korrigierende Zweitaufruf traf dann
    # einen leeren Ordner (BL-244). Die Vorpruefung faehrt jeden Riegel des
    # Werkzeugs (`--nur-pruefen`) und schreibt nichts.
    foreach ($verb in @('rollen-abschluss', 'ralph-abschluss')) {
        $a = (& $verbArgumente $verb) + @('--nur-pruefen')
        $pruefAus = @(Team-Werkzeug $TEAM_KOSTEN_TOOL $a 2>&1)
        $pruefRc = $LASTEXITCODE
        if ($pruefRc -ne 0) {
            foreach ($z in $pruefAus) { Team-Fehler "$z" }
            Team-Fehler 'Es wurde NICHTS gebucht und NICHTS archiviert — auch nicht die andere Hälfte: Beide werden vor dem Buchen geprüft (Kit-BL-239).'
            return $pruefRc
        }
    }
    # BL-349: Scheitert die zweite Haelfte nach der Vorpruefung, steht die
    # erste Buchung schon auf dem Bildschirm — der Exit-Code muss trotzdem rot
    # sein. Vorher endete der Wrapper hier mit 0.
    $rc = 0
    foreach ($verb in @('rollen-abschluss', 'ralph-abschluss')) {
        $verbRc = Status-Buchen { Team-Werkzeug $TEAM_KOSTEN_TOOL (& $verbArgumente $verb) }
        if ($verbRc -ne 0) { $rc = $verbRc }
    }
    return $rc
}

function Status-Altlast {
    <#
      Produktivdateien, die seit N Kaskaden (Default 5) in KEINEM Diff lagen.

      BL-40: Das Red Team prueft entlang des Diffs. Nie beruehrter Code ist
      damit der am schlechtesten gepruefte, und niemand weist darauf hin. Im
      Feld lagen BEIDE Funde einer Kaskade in Code, den sie nicht geschrieben
      hatte; dieselbe Datei lieferte in DREI aufeinanderfolgenden Kaskaden
      Funde — immer dann, wenn sie angefasst wurde. Gruendlichkeit korreliert
      also mit Aenderungshaeufigkeit, nicht mit Risiko.

      Bewusst nur eine KENNZAHL und kein automatischer Sweep: Die Kosten
      skalieren mit der Flaeche, und die Diff-Bindung ist der Grund, warum die
      Sweeps ueberhaupt bezahlbar sind.
    #>
    param([string[]]$Argumente)
    $n = if ($Argumente.Count -ge 1 -and $Argumente[0]) { [int]$Argumente[0] } else { 5 }
    # Als Zeitmarke dient der Add-Commit der N-letzten Kaskaden-Plandatei: Die
    # entsteht bei jeder Scharfschaltung genau einmal und ist damit die einzige
    # maschinell lesbare Kaskadengrenze im Repo.
    # BL-209/BL-202: BEIDE Praefixe, siehe die bash-Fassung.
    $marken = @(& git log --diff-filter=A --format='%H %ct' --reverse -- "${TEAM_PLAN_ORDNER}ralph-kaskade-*.md" "${TEAM_PLAN_ORDNER}team-kaskade-*.md" 2>$null |
                Where-Object { $_ })
    if ($marken.Count -lt $n) {
        [Console]::Out.WriteLine("Altlast-Kennzahl: weniger als $n Kaskaden im Repo — noch keine Aussage moeglich.")
        return 0
    }
    $seit = [long](($marken[-$n] -split '\s+')[1])
    [Console]::Out.WriteLine("Produktivdateien ohne Diff seit den letzten $n Kaskaden:")
    $pfade = @($TEAM_PRODUKTIVCODE)
    if ($TEAM_WEITERER_CODE) { $pfade += @($TEAM_WEITERER_CODE -split '\s+' | Where-Object { $_ }) }
    $gefunden = 0
    foreach ($datei in @(& git ls-files -- @pfade 2>$null | Where-Object { $_ })) {
        $letzte = & git log -1 --format=%ct -- $datei 2>$null
        if (-not $letzte) { continue }
        if ([long]$letzte -lt $seit) {
            $datum = [DateTimeOffset]::FromUnixTimeSeconds([long]$letzte).LocalDateTime.ToString('yyyy-MM-dd')
            [Console]::Out.WriteLine("  $datei (zuletzt $datum)")
            $gefunden++
        }
    }
    if ($gefunden -eq 0) {
        [Console]::Out.WriteLine('  (keine — jede Produktivdatei war zuletzt im Diff)')
    } else {
        [Console]::Out.WriteLine("  $gefunden Datei(en). Kandidaten fuer einen Altlast-Sweep:")
        [Console]::Out.WriteLine('  $env:TEAM_REDTEAM_FOCUS = "Altlast-Sweep: <Datei(en) aus dieser Liste>"; .\harry.cmd')
    }
    return 0
}

function Status-Hilfe {
    <#
      Der Hilfetext IST der Dateikopf, keine zweite Fassung daneben — dieselbe
      Bauart wie `install.ps1 -Hilfe` (BL-154/BL-156). Gelesen wird der Block
      zwischen den Kommentarmarken am Dateianfang; waechst der Kopf, waechst
      die Hilfe mit.

      BL-350: Das schliessende Zeichen des Blocks steht hier nirgends im
      Text, auch nicht in Backticks — die maskieren in einem Kommentar nichts.
      Es beendete den Block mitten im Satz, und der Rest der Zeilen lief als
      Befehl („The term 'am' is not recognized …").
    #>
    $zeilen = Get-Content -LiteralPath $PSCommandPath -Encoding UTF8
    $drin = $false
    foreach ($z in $zeilen) {
        if (-not $drin) {
            if ($z.TrimStart().StartsWith('<#')) { $drin = $true }
            continue
        }
        if ($z.TrimStart().StartsWith('#>')) { break }
        [Console]::Out.WriteLine(($z -replace '^  ', ''))
    }
    return 0
}

# --- Argument-Verteilung ------------------------------------------------------
# BL-222: Der `default`-Zweig fing bis 2.13.1 JEDES unbekannte Argument ab und
# meldete mit `exit 0` Erfolg. Alle schreibenden Verben dieses Skripts sind
# Kostenbuchungen mit langen, leicht zu verfehlenden Namen — ein Tippfehler
# buchte nichts, druckte eine plausible Statusausgabe und sah aus wie ein
# gelungener Schritt. Der Exit-Code ist wichtiger als der Text: Er ist das,
# was ein aufrufendes Skript auswerten kann. Der ARGUMENTLOSE Aufruf bleibt
# die Momentaufnahme.
# BL-354, Welle S3: der Zuruf eines Wegs — nur fuer die Momentaufnahme und
# --watch. Die uebrigen Argumente gehen unveraendert an den Verteiler.
$statusArgs = @()
foreach ($a in $args) {
    $zurufRc = team_zuruf_lesen "$a" $PSCommandPath
    if ($zurufRc -eq 0) { continue }
    if ($zurufRc -eq 2) { exit 2 }
    $statusArgs += $a
}
if ($TEAM_WEG_ZURUF) {
    $erstes = if ($statusArgs.Count) { [string]$statusArgs[0] } else { '' }
    if ($erstes -and $erstes -ne '--watch') {
        Team-Fehler "Der Zuruf eines Wegs (--$TEAM_WEG_ZURUF) gilt nur für die Momentaufnahme und --watch, nicht für '$erstes' (Kit-BL-354)."
        exit 2
    }
    team_weg_zurufen
}
$rest = @()
if ($statusArgs.Count -gt 1) { $rest = @($statusArgs[1..($statusArgs.Count - 1)]) }

# Der argumentlose Fall steht VOR dem switch statt als leerer Zweig darin: Ein
# `''`-Case neben einem `default`-Case ist die Sorte Feinheit, die auf der
# falschen Bahn geschrieben und nie gefahren wird (BL-117). Eine ausdrueckliche
# Bedingung ist hier billiger als eine Zusicherung ueber PowerShell-Semantik.
$verb = if ($statusArgs.Count) { [string]$statusArgs[0] } else { '' }
if ($verb -eq '') { Status-Einmal; exit 0 }

switch ($verb) {
    { $_ -in @('--hilfe', '--help', '-h') } { exit (Status-Hilfe) }
    '--budget' { Status-Budget; exit 0 }
    '--architekt-abschluss' { exit (Status-ArchitektAbschluss $rest) }
    '--akteur-abschluss'    { exit (Status-AkteurAbschluss $rest) }
    '--rollen-abschluss'    { exit (Status-RollenAbschluss $rest) }
    '--ledger-pruefen' {
        # Reicht durch (Skizze D). Exit 4 = Warnbefunde, 0 = sauber.
        Team-Werkzeug $TEAM_KOSTEN_TOOL (@('ledger-pruefen') + $rest)
        exit $LASTEXITCODE
    }
    '--altlast' { exit (Status-Altlast $rest) }
    '--beutebuch-archivieren' {
        # Bewusst NICHT in der Vollautomatik verdrahtet — ein laufender Sweep
        # darf nie unter seinen eigenen Funden rotieren. Rein manuelles
        # Abschluss-Werkzeug wie --rollen-abschluss.
        Team-Werkzeug $TEAM_BEUTEBUCH_TOOL (@('archiviere') + $rest)
        exit $LASTEXITCODE
    }
    '--watch' {
        while ($true) {
            Clear-Host
            Status-Einmal
            [Console]::Out.WriteLine('  (--watch: Refresh 5 s · Strg+C beendet)')
            Start-Sleep -Seconds 5
        }
    }
    default {
        Team-Fehler ("Unbekannte Option '$verb' — erlaubt: --budget, " +
                     '--architekt-abschluss, --akteur-abschluss, ' +
                     '--rollen-abschluss, --ledger-pruefen, --altlast, ' +
                     '--beutebuch-archivieren, --watch, --hilfe')
        exit 2
    }
}
