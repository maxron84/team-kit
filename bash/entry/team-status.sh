#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: team-status.ps1
# team-status.sh — Monitoring-Dashboard der T.E.A.M.-Vollautomatik.
# Zeigt Kaskaden-Stand, Beutebuch-Zählung, Kosten, Lock-Status und letzte
# Aktivität. Einmalig oder als Live-Ansicht.
#
# Aufruf:  ./team-status.sh            einmalige Momentaufnahme
#          ./team-status.sh --watch    Live (Refresh alle 5 s, Strg+C beendet)
#          ./team-status.sh --lokal | --openrouter | --entfernt [--watch]
#                                       Die Momentaufnahme mit den Wegen, die
#                                       ein Lauf mit diesem Zuruf naehme
#                                       (BL-354, Welle S3) — so ruft der
#                                       Abschlussbericht einer Vollautomatik
#                                       mit Zuruf. Nicht mit einem buchenden
#                                       Verb (Exit 2).
#          ./team-status.sh --budget   Kumulierter Kontostand (Ledger + Logs)
#          ./team-status.sh --architekt-abschluss <USD> <domaene> ["<notiz>"]
#                                       A1-Ersetzung: echte Architekt-Zeile
#                                       (Konsolenwert) in .budget-ledger
#                                       eintragen, ersetzt eine vorhandene
#                                       Architekt-Zeile derselben Kaskade
#          ./team-status.sh --akteur-abschluss <rolle> <auth:abo|api|lokal> <USD>
#                            <domaene> ["<notiz>"]
#                                       Rollen-agnostische A1-Ersetzung
#                                       (BL-33, Kaskade 15/Stufe 51): wie
#                                       --architekt-abschluss, aber fuer JEDE
#                                       interaktiv (ausserhalb team_claude)
#                                       arbeitende Rolle, z. B.
#                                       `frank abo 12.34 produkt "…"`.
#                                       `lokal` (nur mit 0 USD) traegt einen
#                                       lokal gebauten Lauf ohne Rohlog nach:
#                                       `ralph lokal 0 produkt --kaskade 3`
#                                       (BL-380)
#          ./team-status.sh --rollen-abschluss <kaskade> <domaene>
#                            ["<notiz>"]
#                                       Kaskadenscharfe Rollenkosten (BL-17-
#                                       Restpunkt/BL-29-"1b", Kaskade 16/
#                                       Stufe 54): ledgert die .team-logs-
#                                       Kosten (Harry/Marv/Frank/Axel) DIESER
#                                       Kaskade als EINE rolle=roles-Zeile und
#                                       archiviert .team-logs DANACH (analog
#                                       dem bestehenden .ralph-logs-Pflicht-
#                                       schritt). Nur manueller Kaskaden-
#                                       Abschluss, laeuft NICHT automatisch in
#                                       vollautomatik.sh.
#          ./team-status.sh --ledger-pruefen [--kaskade N]
#                                       Konsistenzpruefung des Ledgers
#                                       (Skizze D) — mit --kaskade N die
#                                       Vollstaendigkeit nur dieser Kaskade
#                                       (BL-380): fehlende Zeile je Quelle,
#                                       unarchivierte Logs bei bereits
#                                       gebuchter Kaskade, und die Gegenprobe
#                                       gegen die archivierten Rohlogs.
#                                       Exit 4 = Warnbefunde, 0 = sauber oder
#                                       nur Hinweise. Laeuft bei --budget
#                                       ungefragt mit (dort nur Anzeige).
#          ./team-status.sh --altlast [N]   Produktivdateien, die seit N
#                                        Kaskaden in keinem Diff waren
#          ./team-status.sh --beutebuch-archivieren [--dry-run]
#                                       Verschiebt erledigte/ueberholte Funde
#                                       (Kaskade 22/Stufe 91) wortgleich nach
#                                       plans/beutebuch-archiv.md. Manuelles
#                                       Abschluss-Werkzeug, NICHT in
#                                       vollautomatik.sh verdrahtet.
#          ./team-status.sh --hilfe     Diesen Kopf ausgeben und sonst nichts
#                                       tun (auch --help, -h).
#
# Jede NICHT erkannte Option endet mit Exit 2 und einer Meldung auf stderr
# (BL-222) — ein vertipptes Buchungsverb darf nicht wie ein erfolgreicher
# Statusaufruf aussehen. Ohne Argument bleibt es bei der Momentaufnahme.
set -uo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh

# BL-354, Welle S3: der Zuruf eines Wegs — nur fuer die Momentaufnahme und
# --watch. Die uebrigen Argumente gehen unveraendert an den Verteiler unten.
STATUS_ARGS=()
for arg in "$@"; do
    team_zuruf_lesen "$arg" && continue
    STATUS_ARGS+=("$arg")
done
if [ -n "$TEAM_WEG_ZURUF" ]; then
    case "${STATUS_ARGS[0]:-}" in
        ""|--watch) team_weg_zurufen ;;
        *) echo "Der Zuruf eines Wegs (--$TEAM_WEG_ZURUF) gilt nur für die Momentaufnahme und --watch, nicht für '${STATUS_ARGS[0]}' (Kit-BL-354)." >&2
           exit 2 ;;
    esac
fi
set -- ${STATUS_ARGS[@]+"${STATUS_ARGS[@]}"}

RALPH_CAP_VALUE="$(team_ralph_cap)"

# status_architekt_zeile: "beschriftung<TAB>USD" der Architekt-Kennzahl —
# EINE Quelle für BEIDE Ansichten (Momentaufnahme und --budget).
#
# BL-18 (Feld A, Closeout K3): Der Zusatz "nicht im Gesamt enthalten"
# stand in --budget UNBEDINGT — er gilt aber nur für den Modus "geschätzt".
# Im Modus "echt" stammt der Wert aus einer Ledger-Zeile DIESER Kaskade, und
# die summiert team_kontostand_gesamt mit. Der Modus schaltet ausgerechnet
# beim Kaskaden-Abschluss um, also genau dann, wenn die Zahl abgelesen und
# weitergegeben wird: Im Feld hätte der beim Wort genommene Kontostand 81.27
# statt 71.57 USD ergeben, 13 % zu viel, weil der Architekt ein zweites Mal
# addiert worden wäre.
#
# Zweiter Teil desselben Befunds: Der Wert ist KASKADENSCHARF (echt = die
# Zeile dieser Kaskade, geschätzt = Churn seit dem letzten Ledger-Commit),
# während die Zeilen daneben lebenslang kumulieren. Die Beschriftung nennt den
# Bezugsrahmen deshalb ausdrücklich ("K3"), sonst liest man 9.70 als
# Lebenszeit-Summe des Architekten (real: 37.30).
#
# WARUM eine gemeinsame Funktion: Die Momentaufnahme zeigte bis BL-18 die
# reine A2-Schätzung ("Architekt (geschätzt, A2)") direkt über
# "Gesamt-Kontostand (inkl. Ledger)" — nach dem Buchen also eine Schätzung
# neben der Summe, die die echte Zeile bereits enthält, mit derselben
# Einladung zum Doppeladdieren. Zwei Ansichten derselben Kennzahl dürfen
# nicht auseinanderlaufen; deshalb bauen beide dieselbe Beschriftung aus
# derselben Quelle.
status_architekt_zeile() {
    local usd status kaskade bezug
    IFS=$'\t' read -r usd status <<<"$(team_architekt_stand)"
    kaskade="$(team_architekt_kaskade)"
    case "$status" in
        echt) bezug="im Gesamt enthalten" ;;
        *)    bezug="nicht im Gesamt enthalten" ;;
    esac
    printf '%s\t%s\n' "Architekt ${kaskade:+K${kaskade} }($status, $bezug)" \
        "$usd"
}

status_einmal() {
    echo "════════════════════════════════════════════════════════"
    echo "  T.E.A.M.-Status — $(date '+%Y-%m-%d %H:%M:%S')"
    echo "════════════════════════════════════════════════════════"

    # Kaskade
    local stufe; stufe="$( [ -f .ralph-state ] && tr -d '[:space:]' < .ralph-state || echo '?')"
    echo "  Kaskade : nächste Stufe $stufe / Cap ${RALPH_CAP_VALUE:-?}"
    if [ "${RALPH_CAP_VALUE:-0}" != "0" ] && [ "$stufe" != "?" ] \
       && [ "$stufe" -gt "${RALPH_CAP_VALUE:-0}" ] 2>/dev/null; then
        echo "            → Bau abgeschlossen (Ralph hat Feierabend)."
    fi

    # Lock
    # BL-190: Die Frage geht an team_pipeline_laeuft, weil es seit dem Eintrag
    # ZWEI Sperrmechaniken gibt. Hier stand die flock-Abfrage ausgeschrieben —
    # und haette auf einer Maschine ohne flock ab sofort "idle" gemeldet,
    # waehrend der Ersatzweg eine Sperre haelt.
    # BL-199: DREI Antworten, nicht zwei. Ein Sperrartefakt der anderen Bahn,
    # dessen Lebendigkeitsmerkmal hier nicht auswertbar ist, darf weder als
    # "idle" noch als "laeuft" durchgehen — beides waere eine Behauptung, und
    # ein Bericht, der einmal falsch lag, wird nicht mehr gelesen.
    # BL-338: Haelt der AUFRUFER die Sperre (TEAM_LOCK_HELD=1, exportiert von
    # team_lock), waere "laeuft gerade" eine Aussage ueber den Bericht selbst.
    # So stand es am Ende jedes Laufs im Abschlussbericht der Vollautomatik und
    # las sich wie ein haengender Prozess. Die Halbautomatik setzt die
    # Variable ebenfalls, ihr Status-Menue sieht dann denselben Satz — dort
    # ist "dieser Lauf" die Sitzung, die das Menue zeigt. Ohne die Variable
    # fragt der Bericht wie bisher die gemeinsame Funktion.
    if [ "${TEAM_LOCK_HELD:-0}" = "1" ]; then
        echo "  Pipeline: 🟢 dieser Lauf (Sperre gehalten vom Aufrufer)"
    else
        team_pipeline_laeuft; local sperre=$?
        case "$sperre" in
            0) echo "  Pipeline: 🟢 läuft gerade (Lock gehalten)" ;;
            2) echo "  Pipeline: 🟡 unbekannt — es liegt eine Sperre der anderen Bahn ($TEAM_LOCK_ORDNER),"
               echo "            deren Prozess von hier aus nicht prüfbar ist (Kit-BL-199). Vor einem"
               echo "            Start selbst nachsehen; ist der Lauf durch, den Ordner entfernen." ;;
            *) echo "  Pipeline: ⚪ idle" ;;
        esac
    fi
    # BL-362: Laeuft der Status in einer Claude-Code-Sitzung, sagt er es — die
    # Rollen erbten deren CLAUDE*-Variablen, bis team_claude_schreiben sie
    # herausnahm. Eine Zeile, kein Abbruch.
    if [ -n "${CLAUDECODE:-}" ]; then
        echo "  Sitzung : ⚠ aus einer Claude-Code-Sitzung gestartet (CLAUDECODE ist gesetzt) — die Rollenaufrufe lassen deren Sitzungsvariablen weg (Kit-BL-362); einen langen Lauf startest du besser in einem eigenen Terminal."
    fi

    # Beutebuch
    echo "  ──────── Beutebuch ────────"
    local counts; counts="$($TEAM_BEUTEBUCH_TOOL count 2>/dev/null || true)"
    if [ -n "$counts" ]; then
        printf '%s\n' "$counts" | while IFS=$'\t' read -r st n; do
            printf "    %-32s %s\n" "$st" "$n"
        done
    else
        echo "    (keine Funde)"
    fi

    # Kosten — LEBENSLANG kumuliert, NICHT „dieser Lauf" (BL-24). Die
    # Aufschlüsselung Ralph/Team summiert alle *nicht archivierten* Logs der
    # jeweiligen Ordner (das BL-17-Archiv .ralph-logs/archiv/ fällt bewusst aus
    # dem nicht-rekursiven glob() und ist hier daher nicht enthalten — die
    # verlässliche Gesamtzahl ist die Ledger-gestützte „Gesamt"-Zeile). Die
    # Pro-Lauf-Kosten stehen separat in der vollautomatik.sh-Schlusszeile
    # („Dieser Lauf: … USD", Kennzahl A). „Gesamt" hier = Kennzahl B
    # (team_kontostand_gesamt, inkl. .budget-ledger-Basis) — dieselbe Zahl wie
    # `--budget`, damit nie zwei widersprüchliche „Gesamt"-Werte entstehen.
    echo "  ──────── Kosten (lebenslang kumuliert) ────────"
    local k_ralph k_team k_gesamt k_architekt k_architekt_label
    k_ralph="$(team_kosten_summe .ralph-logs)"
    k_team="$(team_kosten_summe .team-logs)"
    k_gesamt="$(team_kontostand_gesamt)"
    # BL-18: dieselbe Beschriftung wie in --budget, aus derselben Quelle —
    # hier stand vorher die reine A2-Schätzung ("geschätzt, A2"), die nach
    # dem Buchen neben einer Summe steht, welche die echte Zeile schon enthält.
    IFS=$'\t' read -r k_architekt_label k_architekt <<<"$(status_architekt_zeile)"
    printf "    Ralph-Logs (Bau, o. Archiv)   : %9s USD\n" "$k_ralph"
    printf "    Team-Logs (Fixe, o. Archiv)   : %9s USD\n" "$k_team"
    printf "    %-30s: %9s USD\n" "$k_architekt_label" "$k_architekt"
    printf "    Gesamt-Kontostand (inkl. Ledger): %9s USD\n" "$k_gesamt"

    # BL-264: Welches Modell die Rollen fuhren, stand bis hierher NUR in den
    # Rohlogs — im Feld liefen 126 Rollenlaeufe auf einer aelteren
    # Sonnet-Version, weil die CLI im PATH aelter war als die der IDE. Nur
    # `--version`, kein Modellaufruf. Ausfall des Werkzeugs bricht den Status
    # nicht ab.
    # BL-354, Welle S3: Wer auf welchem Weg laeuft und woher der Weg kommt —
    # aus der Konfiguration, der Umgebung oder dem Zuruf dieses Aufrufs (die
    # Vollautomatik reicht ihren fuer den Abschlussbericht weiter).
    echo "  ──────── Wege (Kit-BL-354) ────────"
    local rolle weg_name cli_gerufen=0
    for rolle in $TEAM_WEG_ROLLEN; do
        if [ "$rolle" = ralph ]; then weg_name="Bau (Ralph)"; else weg_name="${rolle^}"; fi
        printf '    %s: %s (%s)\n' "$weg_name" \
            "$(team_weg_wort "$(team_weg_der_rolle "$rolle")")" "$(team_weg_quelle_text "$rolle")"
        [ "$(team_weg_der_rolle "$rolle")" = entfernt ] && cli_gerufen=1
    done
    # BL-384: der Architekt dazu. Kein Orchestrator startet ihn, darum steht er
    # nicht in TEAM_WEG_ROLLEN; ohne Programm ist er Claude in einer Sitzung.
    if team_weg_ist_programm architekt; then weg_name="$(team_weg_wort "$(team_weg_der_rolle architekt)")"
    else weg_name="Claude in deiner Sitzung"; fi
    printf '    Architekt: %s (%s)\n' "$weg_name" "$(team_weg_quelle_text architekt)"
    echo "  ──────── Modell & CLI ────────"
    # BL-381: Die Version der Agenten-CLI nur, wenn ein Weg sie ruft — laufen
    # Bau und Pruefrollen ueber ihr Programm, stand hier "Version nicht
    # lesbar" fuer eine CLI, die niemand rief.
    if [ "$cli_gerufen" -eq 1 ]; then
        { $TEAM_KOSTEN_TOOL modelle .ralph-logs .team-logs --cli "$TEAM_CLAUDE_BIN" 2>/dev/null || true; } \
            | sed 's/^/    /'
    else
        { $TEAM_KOSTEN_TOOL modelle .ralph-logs .team-logs 2>/dev/null || true; } \
            | sed 's/^/    /'
        echo "    Agenten-CLI: von keinem Weg gerufen — Bau und Prüfrollen laufen über ihr Programm (Kit-BL-381)."
    fi

    # BL-237: Was im Plan-Ordner liegt, ohne Team-Artefakt oder Bestand zu
    # sein. Der Bestandsvermerk wird beim Einzug erfasst und altert danach
    # still — im Feld lagen nach elf Kaskaden neun fremde Dateien dort, vier
    # davon ausfuehrbar und nie gesweept. Ein Hinweis, kein Abbruch.
    # BL-352 (3): Die Liste ist die abgeleitete aus lib.sh — baut ein
    # Programm, gehoeren die Abnahmetests jeder Stufe dazu und sind kein Fund.
    local py_zone="${TEAM_PYTHON:-${TEAM_KOSTEN_TOOL%% *}}" zone
    zone="$("${py_zone:-python3}" team/tools/schreibzone.py pruefen \
            --plan-ordner "$TEAM_PLAN_ORDNER" \
            --bestand "${TEAM_PLAN_ORDNER_FREMD:-${TEAM_PLAN_ORDNER_BESTAND:-}}" \
            --weiterer "${TEAM_WEITERER_CODE:-}" 2>/dev/null || true)"
    if [ -n "$zone" ]; then
        echo "  ──────── Schreibzone ────────"
        printf '%s\n' "$zone"
    fi
    # Skizze H, Welle S6 — der Rueckkanal als Pflicht: Weicht eine Kit-Datei
    # von team/.kit-stand ab, steht sie hier, mit dem Weg ueber kit-melden. Ein
    # Hinweis, kein Abbruch (Entscheid des Owners vor S6: warnen, nicht
    # anhalten). Ohne Liste (ein Projekt vor Kit-BL-270) bleibt es still.
    local kitstand
    kitstand="$("${py_zone:-python3}" team/tools/kit_stand.py abweichend --ziel . 2>/dev/null || true)"
    if [ -n "$kitstand" ]; then
        echo "  ──────── Kit-Stand (Welle S6) ────────"
        printf '%s\n' "$kitstand" | head -10 | sed 's/^/    /'
        echo "    → Eine Aenderung am Kit gehoert ans Kit: ./kit-melden.sh neu --titel \"…\""
    fi

    # Letzte Aktivität
    echo "  ──────── Letzte Commits ────────"
    git log --oneline -5 2>/dev/null | sed 's/^/    /' || echo "    (kein Git-Log)"
    # Neue Läufe schreiben vollautomatik-*.log; ältere (vor der Umbenennung
    # pock/wache -> halbautomatik/vollautomatik, BL-19) heißen noch wache-*.log —
    # beide Muster berücksichtigen, damit historische Logs weiter gefunden werden.
    local letzte_lauf; letzte_lauf="$(ls -t .team-logs/vollautomatik-*.log .team-logs/wache-*.log 2>/dev/null | head -1 || true)"
    # BL-338: Ruft die Vollautomatik diesen Bericht, ist das juengste Lauf-Log
    # ihr EIGENES — gerade im Wachsen, per tee mit genau dieser Ausgabe
    # gefuellt. Die "letzten 3 Zeilen" waren dann Zeilen dieses Berichts und
    # zuletzt seine eigene Ueberschrift. Die Vollautomatik nennt ihr Log in
    # TEAM_LAUF_LOG; ist es das juengste, entfaellt der Abschnitt.
    # TEAM_LOCK_HELD reicht dafuer nicht: Die Halbautomatik setzt es auch, und
    # in ihrem Menue ist das juengste Log das eines frueheren Laufs — genau
    # das, was man dort sehen will.
    if [ -n "$letzte_lauf" ] && [ -n "${TEAM_LAUF_LOG:-}" ] \
       && [ "$letzte_lauf" -ef "$TEAM_LAUF_LOG" ]; then
        letzte_lauf=""
    fi
    if [ -n "$letzte_lauf" ]; then
        echo "  ──────── Vollautomatik (letzte 3 Zeilen: $(basename "$letzte_lauf")) ────────"
        tail -n 3 "$letzte_lauf" | sed 's/^/    /'
    fi
    echo "════════════════════════════════════════════════════════"
}

# status_budget: kumulierter Kontostand = historische .budget-ledger-Basis
# plus aktuelle lokale Logs (.ralph-logs/ + .team-logs/), Abo/API getrennt
# ausgewiesen (Stakeholder-Entscheid 3, siehe
# plans/ralph-kaskade-6-budget-governance.md, Stufe 18). Mit leeren
# Log-Ordnern ist die Ausgabe exakt die Ledger-Basissumme.
status_budget() {
    local abo api gesamt empfehlung
    local architekt_usd architekt_label
    local ledger_gesamt ledger_unzugeordnet
    local _domaenen_liste _domaenen_anzahl _summe_domaenen _d _wert
    local ledger_abo ledger_api ledger_gemischt api_gesamt abo_gesamt
    IFS=$'\t' read -r abo api <<<"$(team_kosten_split .ralph-logs .team-logs)"
    IFS=$'\t' read -r ledger_abo ledger_api ledger_gemischt <<<"$(team_ledger_split)"
    gesamt="$(team_kontostand_gesamt)"
    # BL-18: Beschriftung und Wert aus status_architekt_zeile — dieselbe
    # Quelle wie in der Momentaufnahme (Begründung dort).
    IFS=$'\t' read -r architekt_label architekt_usd <<<"$(status_architekt_zeile)"

    # Ledger-Anteil (auth-Spalte, BL-17-Restpunkt/BL-29-"1b", Stufe 53) zu den
    # Live-Logs addieren, damit die beiden Kopfzeilen nach einer Archivierung
    # (team_logs_archivieren) nicht mehr nur den Live-Teil zeigen. "gemischt"
    # (v. a. Ledger-Zeilen mit auth="abo/api") bleibt eine eigene, ehrliche
    # dritte Zeile statt geraten aufgeteilt zu werden. Werte defensiv als
    # eigene argv-Elemente an python3 (kein rohes ${…}-Interpolieren — BL-23/
    # HM-17).
    api_gesamt="$("$TEAM_PYTHON" -c "
import sys
a, b = (float(x) for x in sys.argv[1:3])
print(f'{a + b:.4f}')
" "$api" "$ledger_api")"
    abo_gesamt="$("$TEAM_PYTHON" -c "
import sys
a, b = (float(x) for x in sys.argv[1:3])
print(f'{a + b:.4f}')
" "$abo" "$ledger_abo")"

    echo "════════════════════════════════════════════════════════"
    echo "  T.E.A.M.-Kontostand — $(date '+%Y-%m-%d %H:%M:%S')"
    echo "════════════════════════════════════════════════════════"
    printf "  real via API abgerechnet           : %s USD\n" "$api_gesamt"
    printf "  Abo-Gegenwert (nicht abgerechnet)  : %s USD\n" "$abo_gesamt"
    printf "  gemischt (Ledger, nicht aufteilbar): %s USD\n" "$ledger_gemischt"
    printf "  %-35s: %s USD\n" "$architekt_label" "$architekt_usd"
    printf "  Gesamt (Basis + laufend), lebenslang: %s USD\n" "$gesamt"

    # Domänengetrennte Ledger-Aufstellung (BL-29, Kaskade 13/Stufe 44). Nur
    # die committete .budget-ledger trägt bislang eine Domäne je Zeile (ab
    # Kaskade 13) — Altzeilen davor zählen als "unzugeordnet", NIE
    # stillschweigend einer Domäne zugeschlagen (siehe team/tools/kosten.py).
    ledger_gesamt="$(team_ledger_summe)"
    # BL-9: Der Block erscheint nur, wenn dieses Projekt WIRKLICH mehrere
    # Domänen führt. Bei genau einer wiederholt er nur die Gesamtsumme und
    # zeigte zusätzlich eine feste "🔧 T.E.A.M."-Zeile, die in einem
    # Feldprojekt strukturell 0.0000 ist: Am Team wird hier nicht gearbeitet,
    # Funde werden ins Kit-Repo zurückgespielt und dort verbucht. Eine Zeile,
    # die immer null zeigt, erzieht dazu, den ganzen Block zu überlesen.
    _domaenen_liste="$(printf %s "${TEAM_DOMAENEN:-produkt}" | tr "," " ")"
    _domaenen_anzahl="$(printf %s "$_domaenen_liste" | wc -w)"
    if [ "$_domaenen_anzahl" -gt 1 ]; then
        echo "  ──────── Domänen (Ledger-Basis) ────────"
        _summe_domaenen=0
        for _d in $_domaenen_liste; do
            _wert="$(team_ledger_domaene "$_d")"
            printf "    📦 %-30s: %s USD\n" "$_d" "$_wert"
            _summe_domaenen="$("$TEAM_PYTHON" -c "
import sys
print(f'{float(sys.argv[1]) + float(sys.argv[2]):.4f}')
" "$_summe_domaenen" "$_wert")"
        done
        ledger_unzugeordnet="$("$TEAM_PYTHON" -c "
import sys
g, d = (float(x) for x in sys.argv[1:3])
print(f'{g - d:.4f}')
" "$ledger_gesamt" "$_summe_domaenen")"
        printf "    ⚪ %-30s: %s USD\n" "unzugeordnet" "$ledger_unzugeordnet"
    fi

    # BL-23: KEIN B/A-Prozent mehr. Der Gesamt-Kontostand B (lebenslang
    # kumuliert) und der Pro-Lauf-Deckel A (BUDGET_EMPFEHLUNG_USD) sind laut
    # BL-18/CLAUDE.md strikt getrennte Kennzahlen — sie gegeneinander zu
    # prozentuieren suggeriert fälschlich ein „gesprengtes Budget" (real
    # 205 % ausgeschoepft), obwohl die Pro-Lauf-Durchsetzung (vollautomatik.sh
    # budget_ok → team_kosten_seit LAUF_START) davon völlig unberührt ist.
    # Die Empfehlung wird nur informativ ausgewiesen und klar als Pro-Lauf-
    # Deckel gekennzeichnet. Werte defensiv per Argument an python3 übergeben
    # (kein rohes ${…}-Interpolieren → kein SyntaxError bei leerem Wert).
    empfehlung="$(team_budget_empfehlung)"
    if [ -n "$empfehlung" ]; then
        "$TEAM_PYTHON" -c "
import sys
d = float(sys.argv[1]) if sys.argv[1] else 0.0
print(f'  Empf. Pro-Lauf-Deckel (naechster Lauf): {d:.2f} USD')
print('  Hinweis: Pro-Lauf-Deckel gilt gegen die Kosten EINES Laufs,')
print('           nicht gegen den kumulierten Gesamt-Kontostand oben.')
" "$empfehlung"
    fi

    # Skizze D: Der Kontostand prüft ungefragt seine eigene Vollständigkeit
    # mit — und zwar gegen die archivierten Rohlogs, also gegen eine ANDERE
    # Quelle als die Zahlen darüber. Genau das fehlte bei BL-1/BL-4/BL-5:
    # Alle drei Berichte zogen ihre Kennzahl aus derselben Quelle wie der
    # Fehler und bestätigten ihn deshalb, statt ihn zu zeigen. Bewusst nur
    # ANZEIGE: `--budget` bleibt exit 0, auch wenn Befunde vorliegen. Das
    # Detail liefert `--ledger-pruefen` (exit 4).
    local _befunde
    _befunde="$($TEAM_KOSTEN_TOOL ledger-pruefen 2>/dev/null || true)"
    case "$_befunde" in
        *WARNUNG*)
            echo "  ──────── Ledger-Konsistenz ────────"
            printf %s "$_befunde" | grep '^\[WARNUNG\]' | sed 's/^/    /'
            echo "    → Details: ./team-status.sh --ledger-pruefen"
            ;;
    esac
    echo "════════════════════════════════════════════════════════"
}

# status_architekt_abschluss: A1-Ersetzung (BL-28, Stufe 43) — haengt die
# echte Architekt-Ledger-Zeile an (Konsolenwert vom Stakeholder abgelesen)
# und ersetzt dabei eine vorhandene Architekt-Zeile derselben Kaskade
# (Idempotenz). Alle Werte gehen als eigene argv-Elemente an python3 (kein
# python3 -c mit roher String-Interpolation — Lehre aus BL-23/HM-17).
#
# BL-143: Dieser Wrapper las ausschliesslich $1…$3 — genau der Fehler, den
# BL-26 fuer --akteur-abschluss abgetragen hat, hier nur nie nachgezogen. Das
# Architekten-Briefing sagt woertlich "Schalter des Werkzeugs — --kaskade,
# --addieren, --ersetzen — haenge ich hinten an; der Wrapper reicht sie durch",
# und fuer DIESEN Wrapper stimmte das nicht: Sie fielen kommentarlos weg.
# Aufgefallen ist es erst, als --auth ueberhaupt etwas zu uebergeben hatte.
status_architekt_abschluss() {
    local usd="${1:-}" domaene="${2:-}"
    if [ -z "$usd" ] || [ -z "$domaene" ]; then
        echo "Nutzung: $0 --architekt-abschluss <USD> <domaene> [\"<notiz>\"] [weitere kosten.py-Schalter]" >&2
        return 1
    fi
    shift 2
    # Ein Argument, das mit -- beginnt, ist NIE die Notiz (Lehre BL-26).
    local notiz=""
    case "${1:-}" in
        --*|"") ;;
        *)      notiz="$1"; shift ;;
    esac
    if [ -n "$notiz" ]; then
        $TEAM_KOSTEN_TOOL architekt-abschluss --usd "$usd" \
            --domaene "$domaene" --notiz "$notiz" "$@"
    else
        $TEAM_KOSTEN_TOOL architekt-abschluss --usd "$usd" \
            --domaene "$domaene" "$@"
    fi
}

# status_akteur_abschluss: rollen-agnostische A1-Ersetzung (BL-33, Kaskade
# 15/Stufe 51) — wie status_architekt_abschluss, aber mit expliziter
# Rolle/Auth statt der festen architekt/api-Vorbelegung. Reicht alle Werte
# als eigene argv-Elemente an team_akteur_abschluss()/kosten.py weiter (kein
# python3 -c mit roher Interpolation — BL-23/HM-17).
#
# BL-26: Der Wrapper las ausschliesslich $1…$5 — jedes weitere Argument fiel
# kommentarlos weg. `--kaskade vor-23` erreichte das Werkzeug damit nie, das
# leitete die Nummer aus .ralph-plan ab und ersetzte im Feld eine fremde,
# abgeschlossene Zeile ueber 8,4678 USD. Verschaerfend: Ein veralteter
# .ralph-plan-Zeiger ist nach jedem Closeout der NORMALZUSTAND, die
# Fehlbuchung trifft also systematisch die zuletzt abgeschlossene Kaskade.
# Jetzt gilt: Was nach den Pflichtwerten kommt, geht unveraendert an
# kosten.py. Ein Argument, das mit -- beginnt, ist NIE die Notiz — sonst
# waere `… <domaene> --kaskade 22` als Notiztext "--kaskade" gebucht worden.
status_akteur_abschluss() {
    local rolle="${1:-}" auth="${2:-}" usd="${3:-}" domaene="${4:-}"
    if [ -z "$rolle" ] || [ -z "$auth" ] || [ -z "$usd" ] || [ -z "$domaene" ]; then
        echo "Nutzung: $0 --akteur-abschluss <rolle> <auth:abo|api|lokal> <USD> <domaene> [\"<notiz>\"] [weitere kosten.py-Schalter]" >&2
        return 1
    fi
    shift 4
    local notiz=""
    case "${1:-}" in
        --*|"") ;;
        *)      notiz="$1"; shift ;;
    esac
    team_akteur_abschluss "$rolle" "$auth" "$usd" "$domaene" "$notiz" \
        ".budget-ledger" "." "$@"
}

# status_rollen_abschluss: kaskadenscharfer .team-logs-Abschluss (BL-17-
# Restpunkt/BL-29-"1b", Kaskade 16/Stufe 54; Ein-Prozess-Fix HM-39/AX-4,
# Kaskade "ledger-race") — ledgert die .team-logs-Kosten DIESER Kaskade als
# EINE rolle=roles-Zeile UND archiviert .team-logs in EINEM Python-Aufruf
# (kosten.py rollen-abschluss --archivieren), statt Zaehlen (Python) und
# Archivieren (vorher: team_logs_archivieren als eigener Bash-Schritt danach)
# auf zwei getrennte Snapshots zu zwei verschiedenen Zeitpunkten zu verteilen
# — genau das war der Race: ein zwischen den beiden Schritten neu
# entstandenes Log wurde ungezaehlt trotzdem archiviert und war fortan aus
# jeder Kostenrechnung verschwunden. kosten.py archiviert jetzt intern exakt
# die bei der Zaehlung gefasste Dateiliste, NACHDEM die Ledger-Zeile
# erfolgreich geschrieben wurde (bei Fehler wird nicht archiviert — die noch
# ungesicherten .team-logs bleiben liegen). Werte gehen als eigene
# argv-Elemente an python3 (kein python3 -c mit roher Interpolation —
# BL-23/HM-17). team_logs_archivieren() bleibt fuer den .ralph-logs-Abschluss
# unveraendert bestehen (dort kein vergleichbarer Race, da nur der
# sequentielle Ralph-Loop unter Lock schreibt).
#
# BL-5: Steht fuer die Kaskade schon eine roles-Zeile, bricht der Aufruf ab,
# statt sie zu ueberschreiben — die Fehlermeldung nennt Alt-, Neu- und
# Summenwert. --addieren (Nachlauf: eine Rolle lief nach dem Abschluss noch)
# und --ersetzen (Korrektur einer falschen Altzeile) werden als optionaler
# vierter Parameter durchgereicht.
#
# BL-34: Die beiden Zeilen bekommen GETRENNTE Notizen. Der dritte Parameter
# beschriftet die Rollen-Zeile (Harry/Marv/Frank/Axel), der optionale vierte
# die Bau-Zeile. Fehlt der vierte, wird die Bau-Notiz aus dem Plannamen
# ABGELEITET (team_bau_notiz) — der Text des Menschen wird nicht mehr auf
# eine Zeile kopiert, die er nicht beschreibt.
status_rollen_abschluss() {
    local kaskade="${1:-}" domaene="${2:-}"
    if [ -z "$kaskade" ] || [ -z "$domaene" ]; then
        echo "Nutzung: $0 --rollen-abschluss <kaskade-nr, NICHT stufe> <domaene> [\"<notiz-rollen>\"] [\"<notiz-bau>\"] [--addieren|--ersetzen] [--trotzdem] [--auch-aeltere] [--auch-neuere] [--notiz-datei <pfad>] [--bau-notiz-datei <pfad>]" >&2
        return 1
    fi
    shift 2
    local notiz="" bau_notiz=""
    case "${1:-}" in --*|"") ;; *) notiz="$1"; shift ;; esac
    case "${1:-}" in --*|"") ;; *) bau_notiz="$1"; shift ;; esac
    # BL-143 (Lehre): Zusatzschalter werden DURCHGEREICHT, nicht weggeworfen.
    # BL-220/BL-221 haben zwei weitere dazugelegt, BL-266 einen dritten,
    # deshalb steht hier eine Schleife statt eines einzelnen Modus-Wortes —
    # ein --trotzdem, das der Alias erbt, aber der Wrapper wegwirft, waere
    # derselbe Fehler.
    local -a schalter=()
    local notiz_datei="" bau_notiz_datei=""
    while [ "$#" -gt 0 ]; do
        case "$1" in
            --addieren|--ersetzen|--trotzdem|--auch-aeltere|--auch-neuere)
                schalter+=("$1"); shift ;;
            # BL-249/BL-245: Der Text kommt aus einer Datei und muss durch
            # keine Shell — weder an die Laengengrenze von cmd.exe noch durch
            # eine zweite Zerlegung an einem Anfuehrungszeichen.
            --notiz-datei|--bau-notiz-datei)
                if [ "$#" -lt 2 ] || [ -z "$2" ]; then
                    echo "$1 braucht einen Pfad" >&2; return 1
                fi
                if [ "$1" = "--notiz-datei" ]; then notiz_datei="$2"; else bau_notiz_datei="$2"; fi
                shift 2 ;;
            "") shift ;;
            *) echo "Unbekannter Schalter '$1' — erlaubt: --addieren, --ersetzen, --trotzdem, --auch-aeltere, --auch-neuere, --notiz-datei <pfad>, --bau-notiz-datei <pfad>" >&2
               echo "  Stammt das Wort aus einer Notiz? Ein Anführungszeichen IM Notiztext zerlegt sie unterwegs in Einzelteile — die Notiz dann in eine Datei schreiben und mit --notiz-datei <pfad> übergeben (Kit-BL-245)." >&2
               return 1 ;;
        esac
    done
    # Nur ableiten, wenn der Mensch nichts eigenes gesagt hat. Bleibt die
    # Ableitung leer (kein erkennbarer Plannamen), schreibt kosten.py seinen
    # eigenen Vorspann "Bau — abo x / api y" — ehrlich unbeschriftet ist
    # besser als falsch beschriftet.
    [ -n "$bau_notiz" ] || [ -n "$bau_notiz_datei" ] || bau_notiz="$(team_bau_notiz)"

    # BL-4: BEIDE Kostenquellen einer Kaskade abschliessen — .team-logs
    # (Harry/Marv/Frank/Axel -> rolle=roles) UND .ralph-logs (Bau -> rolle=
    # ralph). Zwei getrennte Ledger-Zeilen, EINE Bedienhandlung: Ralphs
    # Baukosten fielen im Feld nur deshalb aus dem committeten Ledger, weil
    # sie einen zweiten, nirgends vorgeschriebenen Befehl gebraucht haetten.
    #
    # BL-239: ERST beide Haelften pruefen, DANN buchen. Bis hierher liefen die
    # Verben unabhaengig: Hielt der BL-221-Riegel die eine Haelfte an, war die
    # andere schon gebucht und archiviert — und die Meldung sagte "NICHTS
    # gebucht, NICHTS archiviert". Der korrigierende Zweitaufruf traf dann
    # einen leeren Ordner (BL-244). Die Vorpruefung faehrt jeden Riegel des
    # Werkzeugs (`--nur-pruefen`) und schreibt nichts.
    local rc=0 einzel_rc verb pruef_aus
    for verb in rollen-abschluss ralph-abschluss; do
        einzel_rc=0
        pruef_aus="$(status_abschluss_verb "$verb" --nur-pruefen 2>&1)" || einzel_rc=$?
        if [ "$einzel_rc" -ne 0 ]; then
            printf '%s\n' "$pruef_aus" >&2
            echo "Es wurde NICHTS gebucht und NICHTS archiviert — auch nicht die andere Hälfte: Beide werden vor dem Buchen geprüft (Kit-BL-239)." >&2
            return "$einzel_rc"
        fi
    done
    for verb in rollen-abschluss ralph-abschluss; do
        einzel_rc=0
        status_abschluss_verb "$verb" || einzel_rc=$?
        [ "$einzel_rc" -eq 0 ] || rc="$einzel_rc"
    done
    return "$rc"
}

# status_abschluss_verb <verb> [zusatz...]: EIN Verb des Rollen-Abschlusses
# mit den Werten aus status_rollen_abschluss (bash-Funktionen sehen die
# lokalen Variablen ihres Aufrufers). BL-34: je Zielrolle der EIGENE Text.
status_abschluss_verb() {
    local verb="$1"; shift
    local -a a=("$verb" --kaskade "$kaskade" --domaene "$domaene")
    if [ "$verb" = "ralph-abschluss" ]; then
        if [ -n "$bau_notiz_datei" ]; then a+=(--notiz-datei "$bau_notiz_datei")
        elif [ -n "$bau_notiz" ]; then a+=(--notiz "$bau_notiz"); fi
    else
        if [ -n "$notiz_datei" ]; then a+=(--notiz-datei "$notiz_datei")
        elif [ -n "$notiz" ]; then a+=(--notiz "$notiz"); fi
    fi
    a+=(--archivieren)
    $TEAM_KOSTEN_TOOL "${a[@]}" ${schalter[@]+"${schalter[@]}"} "$@"
}

# status_altlast [N]: Produktivdateien, die seit N Kaskaden (Default 5) in
# KEINEM Diff lagen — die Auswahlhilfe fuer einen Altlast-Sweep.
#
# BL-40: Das Red Team prueft entlang des Diffs. Nie beruehrter Code ist damit
# der am schlechtesten gepruefte, und niemand weist darauf hin. Im Feld lagen
# BEIDE Funde einer Kaskade in Code, den sie nicht geschrieben hatte; dieselbe
# Datei lieferte in DREI aufeinanderfolgenden Kaskaden Funde — immer dann, wenn
# sie angefasst wurde. Gruendlichkeit korreliert also mit Aenderungshaeufigkeit,
# nicht mit Risiko.
#
# Bewusst nur eine KENNZAHL und kein automatischer Sweep: Die Kosten skalieren
# mit der Flaeche, und die Diff-Bindung ist der Grund, warum die Sweeps
# ueberhaupt bezahlbar sind. Diese Liste belegt die Auswahl, statt sie zu raten
# — den Fokus setzt weiterhin ein Mensch.
status_altlast() {
    local n="${1:-5}" seit datei letzte
    # Als Zeitmarke dient der Add-Commit der N-letzten Kaskaden-Plandatei: Die
    # entsteht bei jeder Scharfschaltung genau einmal und ist damit die einzige
    # maschinell lesbare Kaskadengrenze im Repo (dieselbe Quelle wie BL-45).
    # BL-209/BL-202: BEIDE Praefixe als getrennte Pathspecs — git nimmt
    # mehrere, und eine Umbenennung darf diese Kennzahl nicht stumm
    # abschalten (Bestandsprojekte behalten `ralph-kaskade-`).
    seit="$(git log --diff-filter=A --format='%H %ct' --reverse \
             -- "${TEAM_PLAN_ORDNER}ralph-kaskade-*.md" \
                "${TEAM_PLAN_ORDNER}team-kaskade-*.md" 2>/dev/null \
            | tail -n "$n" | head -1 | awk '{print $2}')"
    if [ -z "$seit" ]; then
        echo "Altlast-Kennzahl: weniger als $n Kaskaden im Repo — noch keine Aussage moeglich."
        return 0
    fi
    echo "Produktivdateien ohne Diff seit den letzten $n Kaskaden:"
    local gefunden=0
    while IFS= read -r datei; do
        [ -z "$datei" ] && continue
        letzte="$(git log -1 --format=%ct -- "$datei" 2>/dev/null)"
        [ -z "$letzte" ] && continue
        if [ "$letzte" -lt "$seit" ]; then
            printf '  %s (zuletzt %s)\n' "$datei" \
                "$(date -d "@$letzte" +%Y-%m-%d 2>/dev/null || echo "$letzte")"
            gefunden=$((gefunden + 1))
        fi
    done <<< "$(git ls-files -- "${TEAM_PRODUKTIVCODE}" ${TEAM_WEITERER_CODE:-})"
    if [ "$gefunden" -eq 0 ]; then
        echo "  (keine — jede Produktivdatei war zuletzt im Diff)"
    else
        echo "  $gefunden Datei(en). Kandidaten fuer einen Altlast-Sweep:"
        echo "  TEAM_REDTEAM_FOCUS=\"Altlast-Sweep: <Datei(en) aus dieser Liste>\" ./harry.sh"
    fi
}

# status_ledger_pruefen: reicht auf kosten.py ledger-pruefen durch (Skizze D).
# Exit 4 = Warnbefunde, 0 = sauber oder nur Hinweise, 1 = Bedienfehler.
status_ledger_pruefen() {
    $TEAM_KOSTEN_TOOL ledger-pruefen "$@"
}

# status_beutebuch_archivieren: reicht auf beutebuch.py archiviere durch
# (Kaskade 22/Stufe 91). Bewusst NICHT in vollautomatik.sh verdrahtet
# (Stakeholder-Entscheid, plans/ralph-kaskade-22-doku-konsolidierung.md) —
# ein laufender Sweep darf nie unter seinen eigenen Funden rotieren. Rein
# manuelles Abschluss-Werkzeug wie --rollen-abschluss.
status_beutebuch_archivieren() {
    $TEAM_BEUTEBUCH_TOOL archiviere "$@"
}

# status_hilfe: der Hilfetext IST der Dateikopf, keine zweite Fassung daneben
# — dieselbe Bauart wie `install.sh --hilfe` (BL-154/BL-156). Gelesen wird ab
# Zeile 3 (Zeile 1 Shebang, Zeile 2 Bahn-Kopfzeile) bis zur ersten Zeile, die
# kein Kommentar mehr ist. Waechst der Kopf, waechst die Hilfe mit.
# Gelesen wird der BASENAME: Das Skript hat oben bereits in sein eigenes
# Verzeichnis gewechselt, ein relativer BASH_SOURCE-Pfad zeigt danach ins
# Leere.
status_hilfe() {
    sed -n '3,${
        /^#/!q
        s/^# \{0,1\}//
        p
    }' "$(basename "${BASH_SOURCE[0]}")"
}

# BL-222: Der Dispatcher endete bis 2.13.1 mit einem blanken `else
# status_einmal`. Gemeint war "ohne Argument zeige den Status"; gefangen hat
# es JEDES unbekannte Argument, auch jedes mit `--`. Alle schreibenden Verben
# dieses Skripts sind Kostenbuchungen mit langen, leicht zu verfehlenden
# Namen — ein fehlendes `s` in `--rollen-abschluss` buchte nichts, druckte
# eine plausible Statusausgabe und endete mit 0. Wer das in einer Sequenz
# ruft, sieht Zeilen vorbeiziehen und hakt den Schritt ab: dasselbe
# Fehlbild wie BL-165, nur meldet das Werkzeug diesmal aktiv Erfolg.
#
# Der Exit-Code ist wichtiger als der Text — er ist das, was ein aufrufendes
# Skript auswerten kann. Das ARGUMENTLOSE status_einmal bleibt unangetastet:
# Davon haengen `./team-status.sh` in der Bedienanleitung und die
# Abschlussausgabe der Vollautomatik ab.
if [ "${1:-}" = "--hilfe" ] || [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
    status_hilfe
elif [ "${1:-}" = "--budget" ]; then
    status_budget
elif [ "${1:-}" = "--architekt-abschluss" ]; then
    shift
    status_architekt_abschluss "$@"
elif [ "${1:-}" = "--akteur-abschluss" ]; then
    shift
    status_akteur_abschluss "$@"
elif [ "${1:-}" = "--rollen-abschluss" ]; then
    shift
    status_rollen_abschluss "$@"
elif [ "${1:-}" = "--ledger-pruefen" ]; then
    shift
    status_ledger_pruefen "$@"
elif [ "${1:-}" = "--altlast" ]; then
    shift
    status_altlast "$@"
elif [ "${1:-}" = "--beutebuch-archivieren" ]; then
    shift
    status_beutebuch_archivieren "$@"
elif [ "${1:-}" = "--watch" ]; then
    trap 'echo; echo "Monitoring beendet."; exit 0' INT
    while true; do
        clear
        status_einmal
        echo "  (--watch: Refresh 5 s · Strg+C beendet)"
        sleep 5
    done
elif [ -n "${1:-}" ]; then
    echo "Unbekannte Option '${1}' — erlaubt: --budget, --architekt-abschluss," \
         "--akteur-abschluss, --rollen-abschluss, --ledger-pruefen, --altlast," \
         "--beutebuch-archivieren, --watch, --hilfe" >&2
    exit 2
else
    status_einmal
fi
