# Bahn: pwsh | Gegenstueck: architekt.sh
<#
  architekt.ps1 — der Architekt über sein Programm (Kit-BL-354, Welle S4).
  Drei Verben, je ein Lauf des Programms, das TEAM_WEG_ARCHITEKT nennt:
    plan <auftrag>        Plan und Abnahmetests aus dem Auftrag schreiben
                          (TEAM_PROGRAMM_PLAN mit {auftrag}); der Auftrag
                          liegt unter plans/team-kaskade-<N>-<name>/auftrag.md.
    aushaertung <plan>    den Plan prüfen, fehlende Abnahmetests und die
                          Startsequenz schreiben (TEAM_PROGRAMM_AUSHAERTUNG
                          mit {plan}).
    abschluss [<plan>]    das Abschluss-Doc schreiben, ohne Plan den aktiven
                          aus .ralph-plan (TEAM_PROGRAMM_ABSCHLUSS mit {plan}).

  Der Weg: TEAM_WEG_ARCHITEKT=entfernt (Vorgabe) ist Claude in deiner
  Sitzung — dort planst du wie im Briefing, und dieser Einstieg lehnt ab
  (Exit 2). lokal fährt das Programm mit dem lokalen Modell, openrouter
  dasselbe Programm über OpenRouter (braucht OPENROUTER_API_KEY). Kein Weg
  wechselt von selbst; ein Programm-Weg ohne Programm ist Exit 2.

  Die Programme committen nicht: Was sie schreiben, liest Claude oder der
  Mensch gegen und committet es. Jeden Lauf bucht der Einstieg sofort unter
  Kaskade N als Architektenzeile (lokal 0 USD; über OpenRouter api, Betrag
  unbekannt) — nicht committet, die Buchung der Sitzung nimmt sie mit. Frist
  und Protokoll wie bei den Rollen. Logs unter .team-logs/architekt/.
  Exit: 0 = geschrieben, gebucht · 46 = offen, an den Menschen (Exit 7 des
        Programms) · 47 = nicht quittiert (committet, außerhalb seiner Zone
        geschrieben, eine Abnahmequelle oder den Plan geändert, kein Plan,
        lokal bestellt und über OpenRouter gelaufen) · 42 = das Modell war
        nicht erreichbar · 1 = ohne Ergebnis · 2 = abgelehnt (Bedienung, Weg
        entfernt, kein Programm, vorab) · 130 = abgebrochen
  Aufruf: .\architekt.cmd plan <auftrag> | aushaertung <plan> | abschluss [<plan>]
          [--lokal | --openrouter | --entfernt]
          Der Zuruf ersetzt TEAM_WEG_ARCHITEKT für diesen Lauf; --hilfe zeigt
          diesen Kopf. Ausführlich in architekt.sh.
#>
$ErrorActionPreference = 'Stop'
# BL-122: Exit-Codes nativer Befehle sind Werte, keine Abbrueche (siehe axel.ps1).
$PSNativeCommandUseErrorActionPreference = $false
Set-Location $PSScriptRoot
Import-Module ./team/lib.psm1 -Force -DisableNameChecking

$aufruf = ("Aufruf: .\architekt.cmd plan <auftrag> | aushaertung <plan> | abschluss [<plan>] " +
           "[--lokal | --openrouter | --entfernt] — '--hilfe' zeigt den Dateikopf.")
$liste = @($args | Where-Object { $null -ne $_ -and "$_" -ne '' } | ForEach-Object { "$_" })
if ($liste | Where-Object { $_ -in @('--hilfe', '--help', '-h') }) {
    Team-HilfeKopf $PSCommandPath
    exit 0
}
$verb = ''
$ziel = ''
foreach ($a in $liste) {
    $zuruf = team_zuruf_lesen $a $PSCommandPath
    if ($zuruf -eq 0) { continue }
    if ($zuruf -eq 2) { exit 2 }
    if ($a.StartsWith('-')) {
        Team-Fehler "architekt.ps1: unbekannte Option '$a' — erlaubt sind --lokal, --openrouter und --entfernt (Kit-BL-354). $aufruf"
        exit 2
    }
    if (-not $verb) {
        $verb = $a
    } elseif (-not $ziel) {
        $ziel = $a
    } else {
        Team-Fehler "architekt.ps1: unbekanntes Argument '$a' — ein Verb und ein Ziel. $aufruf"
        exit 2
    }
}
if (-not $verb) {
    Team-Fehler "architekt.ps1: $aufruf"
    exit 2
}
if (@('plan', 'aushaertung', 'abschluss') -cnotcontains $verb) {
    Team-Fehler "architekt.ps1: unbekanntes Verb '$verb' — bekannt sind plan, aushaertung und abschluss. $aufruf"
    exit 2
}
if (-not $ziel -and $verb -eq 'plan') {
    Team-Fehler "architekt.ps1: plan braucht den Auftrag (plans/team-kaskade-<N>-<name>/auftrag.md). $aufruf"
    exit 2
}
if (-not $ziel -and $verb -eq 'aushaertung') {
    Team-Fehler "architekt.ps1: aushaertung braucht den Plan (plans/team-kaskade-<N>-<name>.md). $aufruf"
    exit 2
}

team_weg_zurufen
if (-not (team_weg_pruefen 'architekt')) { exit 2 }
$weg = team_weg_der_rolle 'architekt'
$herkunft = team_weg_quelle_text 'architekt'
if (-not (team_weg_ist_programm 'architekt')) {
    Team-Fehler ("[architekt] TEAM_WEG_ARCHITEKT='$weg' ($herkunft): Der Architekt ist Claude in " +
                 "deiner Sitzung — dort planst, härtest aus und schließt ab, wie im Briefing. " +
                 "Dieser Einstieg fährt nur sein Programm: für einen Lauf --lokal oder " +
                 "--openrouter zurufen, oder TEAM_WEG_ARCHITEKT in team.config.ps1 setzen " +
                 "(Kit-BL-354). Kein Lauf gestartet.")
    exit 2
}
$befehl = team_programm_des_architekten $verb
if (-not $befehl) {
    $platz = if ($verb -eq 'plan') { '{auftrag}' } else { '{plan}' }
    Team-Fehler ("[architekt] TEAM_WEG_ARCHITEKT='$weg' ($herkunft), aber TEAM_PROGRAMM_" +
                 "$($verb.ToUpper()) ist leer — der Architekt wüsste nicht, welches Programm " +
                 "er ruft (Kit-BL-354). Eintragen in team.config.ps1, mit $platz darin; kein " +
                 "Weg wechselt von selbst. Kein Lauf gestartet.")
    exit 2
}
if (-not $ziel) {
    # abschluss ohne Plan: der aktive.
    if (Test-Path -LiteralPath '.ralph-plan' -PathType Leaf) {
        $ziel = "$(@(Get-Content -LiteralPath '.ralph-plan' -Encoding UTF8 -TotalCount 1))".Trim()
    }
    if (-not $ziel) {
        Team-Fehler ("architekt.ps1: abschluss ohne Plan nimmt den aktiven aus .ralph-plan — der " +
                     "fehlt oder ist leer. Den Plan nennen: .\architekt.cmd abschluss " +
                     "plans/team-kaskade-<N>-<name>.md")
        exit 2
    }
}

if (-not (team_lock 'architekt')) { exit 1 }
$logDir = Join-Path '.team-logs' 'architekt'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$out = team_log_frei (Join-Path $logDir "architekt-$verb-$weg-$(Get-Date -Format 'yyyyMMdd-HHmmss').json")
$wegWort = team_weg_wort $weg
[Console]::Out.WriteLine("=== Architekt: $verb $ziel $wegWort ($herkunft; Programm: $befehl) ===")
$rc = team_programmarchitekt $verb $out $ziel
switch ($rc) {
    46 {
        Team-Fehler "[architekt] $verb ist offen — an den Menschen (Exit 46). Die Meldung des Programms steht darüber; das Log: $out"
    }
    47 {
        Team-Fehler ("[architekt] $verb $wegWort NICHT quittiert — Exit 47 (Kit-BL-354). Nichts " +
                     "zurückgerollt, der Mensch entscheidet; der Bericht steht darüber und im " +
                     "Log: $out (die ganze Ausgabe daneben, .ausgabe).")
    }
    42 {
        Team-Fehler "[architekt] Das Programm erreichte sein Modell nicht ($wegWort) — nichts zurückgerollt (Kit-BL-354)."
    }
    1 {
        Team-Fehler ("[architekt] $verb $wegWort ohne Ergebnis (Exit 1). Die Antwort des Programms " +
                     "steht im Log: $out (die ganze Ausgabe daneben, .ausgabe).")
    }
}
exit [int]$rc
