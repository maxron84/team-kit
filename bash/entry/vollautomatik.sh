#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: vollautomatik.ps1
# vollautomatik.sh — der Vollautomatik-Orchestrator: fährt eine komplette
# Kaskade vollautomatisch durch. Ralph baut → Red Team greift an → Frank fixt →
# Axel knackt die harten Fälle → Abschlussbericht.
#
# Aufruf:  ./vollautomatik.sh            (nimmt einen abgebrochenen Lauf bei der
#                                        abgebrochenen PHASE wieder auf, BL-217)
#          ./vollautomatik.sh --von-vorn (verwirft den Phasen-Zeiger und
#                                        beginnt bei Phase 1)
#          ./vollautomatik.sh --pruefen  (die Startpruefung allein, ohne zu
#                                        starten: kein Lauf-Log, kein Vermerk
#                                        an einem Stub aus BL-326; Exit 0
#                                        nichts zu melden, 3 Warnungen, 2 ein
#                                        Start hielte an, 1 nicht geprueft.
#                                        Mit derselben Umgebung wie der Start
#                                        rufen — sonst fehlt ihr der Fokus)
#          ./vollautomatik.sh --lokal | --openrouter | --entfernt
#                                       (der Zuruf: der Weg für DIESEN Lauf,
#                                       für jede Rolle statt TEAM_WEG_<ROLLE>
#                                       — BL-354, Welle S3. lokal und
#                                       openrouter fahren das Programm der
#                                       Rolle, openrouter dasselbe über
#                                       OpenRouter; entfernt die Agenten-CLI.
#                                       Mit --von-vorn und --pruefen
#                                       kombinierbar; die Startpruefung nennt
#                                       die Wege mit ihrer Herkunft. Kein Weg
#                                       wechselt von selbst: Ohne Programm
#                                       endet ein Zuruf mit 2)
#          ./vollautomatik.sh --hilfe    (diesen Kopf ausgeben; auch --help, -h)
# Env:     TEAM_MAX_RUNDEN   Fix-Runden Frank/Axel (Default 12) — grobe Obergrenze.
#          TEAM_FIX_MAX_STAGNATION  Auslauf-Bremse (Default = TEAM_FRANK_MAX_VERSUCHE,
#                            sonst 3; HM-31-Fix): bricht Phase 4 ab, sobald so viele
#                            Runden IN FOLGE weder einen Frank-Fix noch eine neue
#                            Axel-Akte noch eine Beutebuch-Statusänderung gebracht
#                            haben — statt teuer bis TEAM_MAX_RUNDEN leerzudrehen.
#                            Muss >= TEAM_FRANK_MAX_VERSUCHE (Default 3) bleiben, sonst
#                            greift die Bremse VOR Franks eigener Auto-Eskalation an
#                            Axel (frank.sh Zeile ~19/95–101) — jeder Fehlversuch, der
#                            den Beutebuch-Status noch nicht ändert, zählt hier wie dort
#                            identisch mit; erst der eskalierende Versuch ändert den
#                            Status und setzt die Stagnation zurück. Daher Default hier
#                            an TEAM_FRANK_MAX_VERSUCHE gekoppelt statt unabhängig fest 2.
#          TEAM_BUDGET_USD   Deckel für DIESEN Lauf (Default 50, BL-304) — die harte
#                            Durchsetzung misst nur die Kosten dieses einen
#                            Laufs (A), nicht den lebenslangen Kontostand (BL-18).
#          TEAM_MODEL_LOOP / TEAM_MODEL_STRONG / AUTH_MODE  (siehe team/lib.sh)
#          TEAM_REDTEAM_FOCUS    der Auftrag der Sweeps — Pflicht, sobald
#                                       Phase 2 oder 3 ansteht (BL-336); ein
#                                       unterbrochener Lauf nimmt seinen Fokus
#                                       aus dem Phasen-Zeiger wieder auf.
#          TEAM_REDTEAM_OHNE_FOKUS=1  startet die Sweeps bewusst ohne Fokus,
#                                       mit dem Grundauftrag (BL-336).
#          TEAM_REDTEAM_FOCUS_2  bestellt einen ZWEITEN Sweep-Durchgang je
#                                       Angreifer mit eigenem Fokus ueber
#                                       denselben Bau (BL-296) — fuer eine
#                                       grosse Kaskade; ohne ihn ein Durchgang.
#          TEAM_BENACHRICHTIGUNG  0 unterdrueckt die Desktop-Meldung am Ende
#                                 des Laufs (BL-312); Default 1. Der
#                                 Testharnisch setzt 0 — sonst meldet jede
#                                 Testkaskade dem Menschen einen fertigen Lauf.
#          TEAM_VOLLAUTOMATIK_AB_PHASE  1 wirkt wie --von-vorn (BL-217);
#                                       2, 3 oder 4 startet dort (4 = nur die
#                                       Fix-Phase, wie fixphase); alles andere
#                                       bricht ab (BL-241).
# Exit:    0 = Lauf durch · 1 = echter Fehler (Mensch gefragt; inkl. Stagnation)
#          2 = kein Lauf gestartet, nichts gekostet: falsche Option oder Phase
#              (BL-241) oder ein Befund der Startpruefung — Plan nicht im Git
#              (BL-333), kein Red-Team-Fokus (BL-336); die Meldung nennt den
#              Weiterweg
#          44 = Lauf durch, aber das Gate ist rot (BL-256): die Suite ist rot
#          43 = Stufe/Fix fertig, Quittung fehlt (BL-41, durchgereicht von
#               ralph.sh und — seit BL-214 — von frank.sh): kein Neubau,
#               kein Neustart — prüfen und von Hand quittieren
#          42 = Session-Limit oder Abo-Anmeldung abgelaufen — Lauf pausiert (kein Fehler, kein
#               Datenverlust, State steht; siehe Kaskade 9/Stufe 31,
#               CLAUDE.md „Loop-Mechanik & Auth") — greift in Phase 4 jetzt auch
#               bei einem Exit 42 von frank.sh/axel.sh (Kaskade 11/Stufe 38).
#               Ebenso, bevor eine Rolle startet, wenn ein abgebrochener
#               Rollenaufruf Arbeit liegen gelassen hat (BL-326): sichten
#               (committen oder verwerfen), dann erneut starten.
#          45 = Stufe/Fix fertig, aber Steuerzeichen im Ergebnis (BL-327,
#               durchgereicht von ralph.sh und frank.sh): kein Neubau — die
#               genannten Stellen reparieren, committen, erneut starten
#          47 = lokale Stufe nicht quittiert (BL-352, durchgereicht von
#               ralph.sh, wenn TEAM_WEG_RALPH=lokal): Das Programm hat die
#               Stufe nicht gebaut oder die Abnahmetests verändert. Kein
#               Gate, kein Rückfall — der Mensch entscheidet nach dem
#               Bericht des Programms im Log. Ebenso eine Pruefrolle, die
#               lokal laeuft (BL-354): ausserhalb ihrer Zone committet, Baum
#               schmutzig, Abnahmetests angefasst, Frist gerissen
#          Ein lokaler Sweep, Frank oder Axel, der vorab abgelehnt ist,
#          endet wie Ralph mit 2 (BL-354).
#          Kein eigener Exit: Meldet frank.sh oder axel.sh 46 (an den
#          Menschen eskaliert, BL-372, BL-354), nimmt die Fix-Phase den
#          naechsten Fund; der Abschlussbericht nennt jeden Fund, der auf
#          den Menschen wartet.
#
# Sequenziell + flock-gesichert. Hält das Lock über den ganzen Lauf und gibt es
# an die Kind-Skripte weiter (TEAM_LOCK_HELD=1), damit die sich nicht selbst
# aussperren.
set -uo pipefail   # kein -e: Rollen-Exit 3 (nichts zu tun) ist normal
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh
team_lock vollautomatik || exit 1

# HM-32: Warn-Guard im EIGENEN Prozess seeden, BEVOR die erste Rolle geforkt wird
# — die Rollen laufen als SIBLING-Subprozesse, ein in einem Kind gesetzter
# Env-Guard erreicht die Geschwister nie (analog team_lock/TEAM_LOCK_HELD). Nur
# im Abo-Modus relevant; im reinen api-Modus ist der Key legitim → keine Warnung.
if [ "$(team_auth_mode_effektiv abo)" = "abo" ]; then
    team_warnung_abo_key
fi

VON_VORN=0
PRUEFEN=0
for arg in "$@"; do
    case "$arg" in
        --von-vorn) VON_VORN=1 ;;
        --pruefen) PRUEFEN=1 ;;
        --hilfe|--help|-h) team_hilfe_kopf; exit 0 ;;   # BL-223
        *) team_zuruf_lesen "$arg" && continue          # BL-354, Welle S3
           echo "Unbekannte Option: $arg — erlaubt: --von-vorn, --pruefen, --hilfe und der Zuruf eines Wegs: --lokal, --openrouter, --entfernt" >&2; exit 2 ;;
    esac
done
# BL-354, Welle S3: Der Zuruf gilt fuer jede Rolle dieses Laufs. Die Kinder
# bekommen ihn als Option, nicht ueber die Umgebung — so steht er in jeder
# Kommandozeile, und ein Neustart nennt ihn mit (NEUSTART).
team_weg_zurufen
ZURUF="$(team_zuruf_option)"
NEUSTART="./vollautomatik.sh${ZURUF:+ $ZURUF}"
# BL-241: Der Name verspricht "ab Phase N" — bis hierher galt nur `1`, und
# `=4` wurde STILL ignoriert: Der naheliegende Griff fuer "nur fixen" fuehrte
# lautlos zum teuersten Ergebnis, einem vollen Lauf samt zwei Sweeps. Jetzt
# gelten 1 bis 4 (4 = nur die Fix-Phase, so startet ./fixphase.sh), und ein
# unbekannter Wert bricht ab, statt bei Phase 1 zu beginnen.
AB_PHASE_ANSAGE=""
case "${TEAM_VOLLAUTOMATIK_AB_PHASE:-}" in
    "") ;;
    1) VON_VORN=1 ;;
    2|3|4) AB_PHASE_ANSAGE="$TEAM_VOLLAUTOMATIK_AB_PHASE" ;;
    *) echo "TEAM_VOLLAUTOMATIK_AB_PHASE='$TEAM_VOLLAUTOMATIK_AB_PHASE' — erlaubt sind 1 bis 4 (1 = von vorn, 4 = nur die Fix-Phase, wie ./fixphase.sh). Kein Lauf gestartet (Kit-BL-241)." >&2
       exit 2 ;;
esac

MAX_RUNDEN="${TEAM_MAX_RUNDEN:-12}"
# HM-31: Default an TEAM_FRANK_MAX_VERSUCHE koppeln (statt fest 2), sonst
# bricht die Bremse regelmäßig VOR Franks eigener Auto-Eskalation an Axel ab.
STAGNATION_MAX="${TEAM_FIX_MAX_STAGNATION:-${TEAM_FRANK_MAX_VERSUCHE:-3}}"
TEAM_BUDGET_USD_USER_GESETZT=0
[ -n "${TEAM_BUDGET_USD:-}" ] && TEAM_BUDGET_USD_USER_GESETZT=1
TEAM_BUDGET_USD="${TEAM_BUDGET_USD:-50}"
LOG_DIR=".team-logs"
LAUF_LOG="$LOG_DIR/vollautomatik-$(date +%Y%m%d-%H%M%S).log"
# Startzeitpunkt dieses Laufs — die Pro-Lauf-Deckel-Durchsetzung (budget_ok)
# zählt nur Logs, die seither entstanden sind (BL-18). -1 s Puffer gegen
# Sekunden-Rundung zwischen date und den ersten Rollen-Logs.
LAUF_START=$(( $(date +%s) - 1 ))
# BL-369: Der Stand vor dem Lauf — der Abschlussbericht prueft die
# CHANGELOG-Eintraege aller Rollen dieses Laufs gegen ihn.
LAUF_START_HEAD="$(git rev-parse HEAD 2>/dev/null || true)"

# Alles doppelt: Konsole + Lauf-Log (team-status liest die letzten Zeilen).
# --pruefen ist kein Lauf und schreibt keins: team-status hielte das juengste
# Log sonst fuer den letzten Lauf.
if [ "$PRUEFEN" -eq 0 ]; then
    mkdir -p "$LOG_DIR"
    exec > >(tee -a "$LAUF_LOG") 2>&1
fi

trap 'echo "[vollautomatik] abgebrochen (Signal) — Lock wird freigegeben."; exit 130' INT TERM

log() { echo "[$(date +%H:%M:%S)] $*"; }

# --- Zwei bewusst getrennte Kennzahlen (BL-18, Stakeholder-Entscheid) ------
# A) lauf_kosten  — Kosten NUR DIESES Laufs (Logs seit LAUF_START). Das ist die
#    operative Grenze, gegen die budget_ok() den Pro-Lauf-Deckel durchsetzt:
#    „Pro-Lauf-Deckel = operative Grenze" (CLAUDE.md/BL-13). Vorher (BL-17) maß
#    die Durchsetzung fälschlich den lebenslangen Kontostand B — dadurch stoppte
#    die Vollautomatik, sobald die Lebenssumme die Plan-Empfehlung überstieg (dauerhaft),
#    noch bevor der aktuelle Lauf überhaupt etwas kostete.
# B) kontostand_gesamt — lebenslange Summe (Ledger-Basis + alle laufenden Logs),
#    identisch zu `team-status.sh --budget`. Reine ANZEIGE (Abschlussbericht,
#    Notify, Deckel-Anhebungs-Meldung), NIE Durchsetzung.
#    Die Archiv-Unterordner zaehlen bei A BEWUSST mit: eine Abschluss-Stufe
#    INNERHALB des Laufs kann .ralph-logs/.team-logs nach <dir>/archiv/
#    wegraeumen (team_logs_archivieren, BL-17-Pflicht). Ohne die Archivpfade
#    faellt das bereits ausgegebene Geld mitten im Lauf aus der Messung — real
#    erlebt in Kaskade 22 (2026-08-01): nach Stufe 93 sank der gemessene Lauf
#    von 26.42 auf 6.16 USD, also GENAU bevor die offene Fix-Phase (bis zu 12
#    Frank/Axel-Runden) startete. Der mtime-Filter >= LAUF_START haelt die
#    historischen Archiv-Logs frueherer Kaskaden zuverlaessig draussen; `mv`
#    innerhalb desselben Dateisystems laesst die mtime unveraendert (BL-55).
lauf_kosten()       { team_kosten_seit "$LAUF_START" .ralph-logs .team-logs .ralph-logs/archiv .team-logs/archiv; }
kontostand_gesamt() { team_kontostand_gesamt; }

# --- Deckel-Governance: Architekten-Empfehlung nur ANHEBEN, nie senken ------
# (Stakeholder-Entscheid 2, Kaskade 6 Stufe 19). Eine explizite
# TEAM_BUDGET_USD-Übersteuerung durch den User hat immer Vorrang und wird
# nicht überschrieben — team_resolve_budget_cap kapselt die Regel isoliert
# testbar (siehe team/lib.sh).
BUDGET_EMPFEHLUNG="$(team_budget_empfehlung)"
NEUER_DECKEL="$(team_resolve_budget_cap "$TEAM_BUDGET_USD" "$TEAM_BUDGET_USD_USER_GESETZT" "$BUDGET_EMPFEHLUNG")"
if [ "$NEUER_DECKEL" != "$TEAM_BUDGET_USD" ]; then
    log "Deckel-Anhebung: Architekten-Empfehlung $BUDGET_EMPFEHLUNG USD > bisheriger Deckel $TEAM_BUDGET_USD USD — automatisch übernommen. Gesamt-Kontostand $(kontostand_gesamt) USD -> neuer Lauf-Deckel $NEUER_DECKEL USD."
    TEAM_BUDGET_USD="$NEUER_DECKEL"
# BL-185: Die Gegenrichtung. Die Entscheidung selbst liegt in
# team_budget_cap_hinweis (team/lib.sh) — isoliert testbar, aus demselben
# Grund wie team_resolve_budget_cap daneben.
else
    while IFS= read -r zeile; do
        [ -n "$zeile" ] && log "$zeile"
    done <<EOF
$(team_budget_cap_hinweis "$TEAM_BUDGET_USD" "$TEAM_BUDGET_USD_USER_GESETZT" "$BUDGET_EMPFEHLUNG")
EOF
fi

# BL-23: Das KULANZBAND der Fixphase. Der Deckel greift nach dem bereits
# bezahlten Aufruf und kennt die Restarbeit nicht — er kann eine Fixphase
# mitten zwischen "Fund an Frank uebergeben" und "Fix liegt vor" kappen. Genau
# das ist im Feld eingetreten: Lauf bei 19,96 von 19 USD gestoppt, ein Fund vom
# Schweregrad HOCH im Status "an Frank uebergeben" zurueckgelassen. Die
# fehlende Restarbeit kostete 1,52 USD; dagegen standen Handstart, zweiter
# Kontextaufbau, Architekten-Nachfrage und ein ueber zwei Sitzungen zerfallener
# Closeout. Der Stopp hat weniger gespart, als sein eigenes Aufraeumen kostete.
#
# Die angefangene Runde laeuft deshalb zu Ende, solange der Lauf unter
# Deckel + TEAM_BUDGET_KULANZ_PROZENT liegt UND ein Fund tatsaechlich in
# Bearbeitung ist. Die Obergrenze bleibt eine BENANNTE Zahl statt eines
# Gefuehls, und sie gilt nur in Phase 4 — die Bauphase hat keinen halbfertigen
# Zwischenzustand, den ein Stopp beschaedigen koennte.
TEAM_BUDGET_KULANZ_PROZENT="${TEAM_BUDGET_KULANZ_PROZENT:-15}"
KULANZ_GEWAEHRT=0

budget_ok() {
    local kulanz="${1:-nein}" jetzt deckel_kulant
    jetzt="$(lauf_kosten)"
    if ! "$TEAM_PYTHON" -c "import sys; sys.exit(0 if float('$jetzt') >= float('$TEAM_BUDGET_USD') else 1)"; then
        return 0
    fi
    if [ "$kulanz" = "kulanz" ] && [ "$KULANZ_GEWAEHRT" -eq 0 ] \
       && $TEAM_BEUTEBUCH_TOOL first 'an Frank übergeben' >/dev/null 2>&1; then
        deckel_kulant="$("$TEAM_PYTHON" -c "print(float('$TEAM_BUDGET_USD') * (1 + $TEAM_BUDGET_KULANZ_PROZENT / 100))")"
        if "$TEAM_PYTHON" -c "import sys; sys.exit(0 if float('$jetzt') < float('$deckel_kulant') else 1)"; then
            KULANZ_GEWAEHRT=1
            log "LAUF-BUDGET erreicht ($jetzt USD >= $TEAM_BUDGET_USD USD), aber ein Fund ist in Bearbeitung — die angefangene Runde laeuft im Kulanzband bis $deckel_kulant USD zu Ende (+$TEAM_BUDGET_KULANZ_PROZENT %, Kit-BL-23). DANACH harter Stopp."
            return 0
        fi
    fi
    log "LAUF-BUDGET erreicht: dieser Lauf $jetzt USD >= Deckel $TEAM_BUDGET_USD USD — harter Stopp (Gesamt-Kontostand $(kontostand_gesamt) USD, nur Anzeige)."
    return 1
}

# --- Phasen-Zeiger (BL-217) --------------------------------------------------
# Das Skript war phasen-ZUSTANDSLOS: Es gibt .ralph-state, .harry-state und
# .marv-state, aber keinen Zustand fuer den Orchestrator selbst. Ein in Phase 4
# am Deckel abgebrochener Lauf begann beim Fortsetzen wieder bei Phase 1 — und
# der Abbruchbericht versprach woertlich das Gegenteil ("nimmt den Faden am
# Zeigerstand auf"; einen Zeiger gab es nur fuer Ralph).
#
# Gemessen im Feld: Der Fortsetzungslauf kaufte ZWEI volle Red-Team-Sweeps ueber
# Franks eigene Fix-Commits — 2,2653 USD, null Funde, 27 % der gesamten
# Fixphasen-Kosten dieser Kaskade. Seit dem letzten Sweep lagen neue Commits
# vor, also hatten Harry und Marv "etwas zu tun". Verschaerfend: Der
# Fortsetzungslauf setzt LAUF_START neu (fuer sich richtig, BL-18) — das ganze
# frische Budget kann in einen Sweep laufen, den niemand bestellt hat.
#
# DER ZEIGER FAELLT IMMER ZUR SICHEREN SEITE AUS: Er gilt nur, solange
# Plan-Zeiger UND Ralphs Stufenstand unveraendert sind. Passt eines nicht mehr
# (neue Kaskade, umgelegter Plan, von Hand gefahrener Ralph), wird er
# verworfen und bei Phase 1 begonnen — ein veralteter Zeiger darf niemals
# einen Bau ueberspringen.
#
# Geschrieben wird er erst, wenn eine Phase DURCH ist (er nennt also die
# NAECHSTE), und beim regulaeren Ende geloescht. Er ueberlebt damit genau die
# Abbrueche: Deckel, Stagnation, Session-Pause 42.
#
# Der Einwand, den das Feld selbst geprueft hat: Beim Ueberspringen von 2/3
# bleiben Franks Fix-Commits ungesweept. Das ist kein Verlust, sondern
# Aufschub — die Sweep-Marke ist commit-basiert, der naechste regulaere Sweep
# beginnt hinter .harry-state/.marv-state und nimmt sie mit. Der alte Zustand
# hatte umgekehrt einen zweiten, stilleren Nachteil: Der ungeplante Sweep
# verschiebt die Marke auf HEAD und verbraucht den Pruefdurchgang ueber die
# Fix-Commits zu einem Zeitpunkt, zu dem der Fokus-String noch der der
# Bauphase ist.
PHASEN_STATE=".vollautomatik-state"
AB_PHASE=1
# BL-336: Der Fokus des Laufs steht ab der dritten Zeile im Zeiger. Nach einer
# Pause uebernahm Harry sonst seinen alten Fokus nur, solange HEAD stand, und
# Marv bekam keinen — sein Sweep lief mit dem Grundauftrag (VERFALLEN).
LAUF_FOKUS=""

phasen_lage() {
    # Die Lage, gegen die ein Zeiger gilt. Beide Dateien sind gitignoriert und
    # aendern sich genau dann, wenn ein Ueberspringen falsch waere.
    printf '%s|%s' "$(cat .ralph-plan 2>/dev/null || echo -)" \
                   "$(cat .ralph-state 2>/dev/null || echo -)"
}

phasen_name() {
    case "$1" in
        1) echo "Phase 1 (Ralph)" ;;
        2) echo "Phase Red Team (harry)" ;;
        3) echo "Phase Red Team (marv)" ;;
        4) echo "Phase 4 (Fix-Runden)" ;;
        *) echo "Phase $1" ;;
    esac
}

phasen_naechste() {
    printf '%s\n%s\n%s\n' "$1" "$(phasen_lage)" "${TEAM_REDTEAM_FOCUS:-}" > "$PHASEN_STATE"
}

phasen_faellig() { [ "$1" -ge "$AB_PHASE" ]; }

# --pruefen liest den Zeiger, wie der Start ihn laese, aber verwirft nichts und
# erzaehlt nichts davon; die Startphase nennt seine Schlusszeile.
zeiger_log() { [ "$PRUEFEN" -eq 1 ] || log "$@"; }
zeiger_weg() { [ "$PRUEFEN" -eq 1 ] || rm -f "$PHASEN_STATE"; }

phasen_zeiger_lesen() {
    if [ -n "$AB_PHASE_ANSAGE" ]; then
        AB_PHASE="$AB_PHASE_ANSAGE"
        zeiger_log "Start bei $(phasen_name "$AB_PHASE") auf Ansage (TEAM_VOLLAUTOMATIK_AB_PHASE=$AB_PHASE, Kit-BL-241) — die Phasen davor laufen NICHT."
        return 0
    fi
    [ -f "$PHASEN_STATE" ] || return 0
    if [ "$VON_VORN" -eq 1 ]; then
        zeiger_log "Phasen-Zeiger verworfen (--von-vorn) — der Lauf beginnt bei Phase 1."
        zeiger_weg
        return 0
    fi
    local vermerkt lage
    vermerkt="$(sed -n 1p "$PHASEN_STATE" 2>/dev/null)"
    lage="$(sed -n 2p "$PHASEN_STATE" 2>/dev/null)"
    case "$vermerkt" in
        2|3|4) ;;
        *) zeiger_weg; return 0 ;;
    esac
    if [ "$lage" != "$(phasen_lage)" ]; then
        zeiger_log "Phasen-Zeiger verworfen: Plan oder Stufenstand haben sich seither geaendert — der Lauf beginnt bei Phase 1."
        zeiger_weg
        return 0
    fi
    AB_PHASE="$vermerkt"
    LAUF_FOKUS="$(tail -n +3 "$PHASEN_STATE" 2>/dev/null)"
    zeiger_log "Faden aufgenommen bei $(phasen_name "$AB_PHASE") — die Phasen davor werden uebersprungen (Kit-BL-217). ./vollautomatik.sh --von-vorn beginnt stattdessen bei Phase 1."
}

# BL-23 (3): Ein Abbruch endet nie ohne Weiterweg. Der Bericht kostet nichts,
# loest die Kostenfrage nicht — aber die Reibung, und er hilft bei JEDEM
# Abbruchgrund, nicht nur beim Deckel.
# BL-212: Die Kaskadennummer wird EINGESETZT statt als "<N>" gedruckt. Der
# Bericht war damit der Absender genau der Zahl, die der Mensch danach von
# Hand abtippt — und BL-220 ist der Fund darueber, was passiert, wenn er sich
# dabei vertut. `.ralph-plan` traegt sie; findet sich dort nichts, bleibt der
# Platzhalter stehen statt zu raten.
kaskaden_nummer() {
    local n=""
    [ -f .ralph-plan ] && n="$(sed -n 's/.*kaskade-\([0-9][0-9]*\)-.*/\1/p' .ralph-plan | head -1)"
    printf '%s' "${n:-<N>}"
}

# BL-254 (3): Nach jedem Rollenlauf, der das Beutebuch anfassen durfte, wird
# es geprueft — OHNE Abbruch, der Befund landet im Abschlussbericht. Ein
# Anhang, der einen fremden Fundblock zerschneidet, ist fuer keinen Guard
# sichtbar (er urteilt ueber Schreibzonen, nicht ueber Struktur), und ein
# zerschnittener Block bricht spaeter Franks Substanz-Anker.
# BL-259 (3): Ein Fund auf `offen` ist fuer die Fix-Phase unsichtbar — sie
# fragt nach 'an Frank übergeben'. Im Feld trug Frank regelkonform einen
# Beifang ein (Finder ≠ Fixer), der Lauf endete mit "nichts zu tun", und der
# Bericht meldete fertig. Am Ablauf aendert das nichts; die Luecke wird
# sichtbar, wo der Mensch hinsieht.
offene_funde_melden() {
    local n
    n="$($TEAM_BEUTEBUCH_TOOL list 2>/dev/null | awk -F'\t' '$2 ~ /^offen/' | wc -l | tr -d ' ')"
    [ "${n:-0}" -gt 0 ] || return 0
    log "⚠ $n Fund(e) stehen auf 'offen' und sind NIEMANDEM übergeben — die Fix-Phase sieht sie nicht (Kit-BL-259). Sichten, dann übergeben: $TEAM_BEUTEBUCH_TOOL set <HM-Nr> 'an Frank übergeben'"
}

LINT_BEFUNDE=""
beutebuch_lint_nach() {
    local rolle="$1" aus rc=0
    aus="$($TEAM_BEUTEBUCH_TOOL lint 2>&1)" || rc=$?
    [ "$rc" -eq 3 ] || return 0
    local erste; erste="$(printf '%s\n' "$aus" | grep -m1 '^\[HM-' || true)"
    log "⚠ Beutebuch nach $rolle: Mängel gefunden (Kit-BL-254) — ${erste:-siehe beutebuch.py lint}"
    LINT_BEFUNDE="${LINT_BEFUNDE}nach $rolle: ${erste:-Mängel}"$'\n'
}

# BL-341: Wann die Fix-Phase begann — ueber Abbrueche hinweg. Im Feld fuhr
# nach Franks letztem Commit niemand mehr die volle Suite: Sein Docs-Commit
# trug ein BEL, die Suite am HEAD war rot, und die Vollautomatik meldete
# "beendet". Die Marke liegt in .team-logs/ (gitignoriert, ueberlebt den
# Abbruch): Ein wiederaufgenommener Lauf (BL-217) misst auch die Commits des
# abgebrochenen. Frisch gesetzt wird sie, wenn dieser Lauf die Phasen davor
# selbst gefahren hat — oder wenn es keine gibt.
FIX_START_DATEI=".team-logs/fixphase-start"
fix_start_merken() {
    if [ "$AB_PHASE" -lt 4 ] || [ ! -s "$FIX_START_DATEI" ]; then
        git rev-parse HEAD > "$FIX_START_DATEI" 2>/dev/null || true
    fi
}
fix_phase_hat_committet() {
    local start
    start="$(cat "$FIX_START_DATEI" 2>/dev/null || true)"
    [ -n "$start" ] && [ "$start" != "$(git rev-parse HEAD 2>/dev/null)" ]
}

# BL-360 (4): Die eigene Messung dieses Laufs, fuer den Abschlussbericht.
SUITE_DAUER=""
SUITE_DAUER_QUELLE=""

# BL-232 (2): Die volle Suite am Phasenende — verbindlich, sobald die Stufen
# mit dem schnellen Befehl (TEAM_SMOKE_TEST_SCHNELL) verifiziert haben. Ohne
# diese Regel fehlte jede Antwort auf die Frage, WANN der volle Lauf faellig
# ist; rot setzt sie das Gate (BL-256), und der Lauf endet mit Exit 44.
# BL-341 (Entscheid des Owners: eng geschnitten, die Bauphase nicht): Am Ende
# der FIX-Phase laeuft sie auch ohne den schnellen Befehl, sobald die
# Fix-Phase committet hat — sonst misst nach Franks letztem Commit niemand.
# Ohne Commit kein Lauf: Dann gilt, was die Rollen gemessen haben.
# BL-464 (Welle S35, `Feld K`): Am Ende der BAUphase auch, wenn die Werkbank
# gebaut hat (Ralph ueber ein Programm): Sie prueft jede Stufe nur mit den
# Tests der Aenderung, und nach der letzten Stufe mass sonst niemand die
# volle Suite; dem Abschluss fehlte ihre Zahl.
voller_smoke_am_phasenende() {
    local phase="$1" ausgabe grund t0
    [ -n "${TEAM_SMOKE_TEST:-}" ] || return 0
    if [ -n "${TEAM_SMOKE_TEST_SCHNELL:-}" ]; then
        grund="die Stufen liefen mit $TEAM_SMOKE_TEST_SCHNELL, Kit-BL-232"
    elif [ "$phase" = "Bauphase" ] && team_weg_ist_programm ralph; then
        grund="die Werkbank prüfte jede Stufe nur mit den Tests der Änderung, Kit-BL-464"
    elif [ "$phase" = "Fix-Phase" ] && fix_phase_hat_committet; then
        grund="die Fix-Phase hat seit $(cut -c1-8 "$FIX_START_DATEI") committet — nach Franks letztem Commit misst sonst niemand, Kit-BL-341"
        # BL-341 mit BL-315: Laeuft noch ein Verifikationslauf (der Franks,
        # der ihn nicht abgewartet hat), stellt dieser Lauf keinen zweiten
        # daneben — zwei Suiten kollidieren und melden Rot fuer einen gruenen
        # Baum (BL-207). Gewartet wird wie in der Selbstpruefung, bis zur
        # Frist. Nur in diesem Zweig: Ohne schnellen Befehl sucht der Schutz
        # allein den vollen, und genau den traegt Franks Lauf. Mit
        # TEAM_SMOKE_TEST_SCHNELL suchte er auch dessen Text — im Harnisch
        # "true", und das steht in fremden Kommandozeilen.
        if team_smoke_parallel_lauf; then
            local frist w0
            frist="$(team_selbstpruefung_wartefrist)"
            w0=$(date +%s)
            log "Es läuft noch ein Verifikationslauf ($TEAM_SMOKE_PARALLEL_ZEILE) — die volle Suite wartet bis zu ${frist} s auf sein Ende (Kit-BL-341, Kit-BL-315) …"
            while team_smoke_parallel_lauf && [ $(( $(date +%s) - w0 )) -lt "$frist" ]; do
                sleep 2
            done
            if team_smoke_parallel_lauf; then
                log "⚠ Volle Suite am Ende der $phase NICHT gemessen — nach ${frist} s läuft noch ein Verifikationslauf. Ergebnis unbekannt, nicht rot (Kit-BL-207); von Hand nachmessen: $TEAM_SMOKE_TEST"
                return 0
            fi
        fi
    else
        return 0
    fi
    ausgabe=".team-logs/volle-suite-$(date +%Y%m%d-%H%M%S).log"
    log "Volle Suite am Ende der $phase: $TEAM_SMOKE_TEST ($grund) …"
    t0=$(date +%s)
    if team_smoke_fahren "$TEAM_SMOKE_TEST" "$ausgabe"; then
        SUITE_DAUER=$(( $(date +%s) - t0 ))
        SUITE_DAUER_QUELLE="volle Suite am Ende der $phase"
        log "✓ Volle Suite grün (${SUITE_DAUER} s)."
    else
        log "✗ Volle Suite ROT am Ende der $phase — das Gate wird gesetzt (Kit-BL-232, Kit-BL-256). Ausgabe: $ausgabe"
        printf '%s | vollautomatik | volle Suite rot am Ende der %s (%s)\n' \
            "$(date +%Y-%m-%dT%H:%M:%S)" "$phase" "$TEAM_SMOKE_TEST" >> "$TEAM_GATE_DATEI"
        # BL-320: Lief der Befehl in dieser Umgebung gar nicht erst an, ist
        # das Gate trotzdem zu (ungeprueft ist nicht gruen) — aber die Ursache
        # liegt an der Umgebung, und der Bericht muss das sagen.
        local befund
        befund="$(team_smoke_umgebung_befund "$TEAM_SMOKE_TEST")"
        if [ -n "$befund" ]; then
            log "  Ursache ist die Umgebung, nicht der Code (Kit-BL-320):"
            printf '%s\n' "$befund" | while IFS= read -r zeile; do log "  $zeile"; done
        fi
    fi
}

# BL-300: Am Ende des Laufs, vor jeder Handpruefung: Ist das, woran der Mensch
# gleich prueft, der Stand, der eben gebaut wurde? Ein Befund, kein Gate —
# rot heisst nicht "der Code ist falsch", sondern "das Ziel ist alt".
zielstand_am_ende() {
    [ -n "${TEAM_ZIELSTAND_PRUEFUNG:-}" ] || return 0
    local ausgabe
    ausgabe=".team-logs/zielstand-$(date +%Y%m%d-%H%M%S).log"
    if team_smoke_fahren "$TEAM_ZIELSTAND_PRUEFUNG" "$ausgabe"; then
        log "✓ Zielstand: Das Geprüfte ist das Gebaute (Kit-BL-300)."
    else
        log "✗ Zielstand ROT — vor der Handprüfung den gebauten Stand aufs Ziel bringen (Kit-BL-300). Ausgabe: $ausgabe"
    fi
}

abbruch_bericht() {
    local grund="$1" offen nr
    nr="$(kaskaden_nummer)"
    log "--- WIE ES WEITERGEHT ($grund) ---"
    offen="$($TEAM_BEUTEBUCH_TOOL list 2>/dev/null \
             | grep -Ev 'erledigt|überholt' || true)"
    # BL-212: Der Satz richtet sich am PHASENSTAND aus, nicht am Beutebuch.
    # Ein leeres Beutebuch heisst "keine Funde", nicht "geprueft" — faellt der
    # Deckel zwischen Ralphs Feierabend und der Red-Team-Phase, ist das
    # Beutebuch leer, WEIL niemand gesucht hat. Der alte Satz schlug in
    # genau diesem Zustand den Closeout einer UNGEPRUEFTEN Kaskade vor.
    # Der Irrtum zeigt in Richtung `fertig`, und das ist die teure Richtung:
    # Ein Werkzeug, das falsch "noch nicht fertig" meldet, kostet eine
    # Rueckfrage; eines, das falsch "fertig" meldet, beendet den Vorgang.
    # Fehlt der Zeiger ganz, ist Phase 1 nicht einmal durchgelaufen — auch
    # das ist "ungeprueft". Der Default 1 ist hier die sichere Seite.
    local stand=1
    if [ -f "$PHASEN_STATE" ]; then
        stand="$(sed -n 1p "$PHASEN_STATE")"
        case "$stand" in ''|*[!0-9]*) stand=1 ;; esac
    fi
    if [ "$stand" -lt 4 ]; then
        log "ACHTUNG: Die Phase Red Team wurde NICHT erreicht — diese Kaskade ist UNGEPRUEFT."
        log "  Ein leeres Beutebuch heisst hier 'niemand hat gesucht', nicht 'nichts gefunden'."
        log "  Kein Closeout, bevor der Sweep gelaufen ist:  $NEUSTART (setzt bei $(phasen_name "$stand") fort)"
    elif [ -n "$offen" ]; then
        log "Offene Funde:"
        printf '%s\n' "$offen" | sed 's/^/    /'
        log "Fixphase fortsetzen:  ./fixphase.sh${ZURUF:+ $ZURUF}   (Frank und Axel, mit Deckel und Bremse — Kit-BL-204)"
        log "Danach der Closeout:  ./team-status.sh --rollen-abschluss $nr <domaene>"
    else
        log "Keine offenen Funde — nur der Closeout fehlt:"
        log "  ./team-status.sh --rollen-abschluss $nr <domaene>"
    fi
    # BL-217: phasengenau statt pauschal. Die alte Zeile versprach eine
    # Semantik, die das Skript nicht hatte — und der Mensch handelt nach der
    # Zusage, nicht nach dem Code.
    if [ -f "$PHASEN_STATE" ]; then
        log "Ganzen Lauf fortsetzen: $NEUSTART (setzt bei $(phasen_name "$(sed -n 1p "$PHASEN_STATE")") fort; --von-vorn beginnt bei Phase 1)"
    else
        log "Ganzen Lauf fortsetzen: $NEUSTART (beginnt bei Phase 1)"
    fi
}

# BL-330, BL-333, BL-336: die gemeinsame Startpruefung. Die Logik steht in
# team/tools/startpruefung.py, fuer beide Bahnen gleich; hier wird geloggt und
# abgebildet. Erst sammelt sie alle Befunde, dann entscheidet sie — ein
# Neustart genuegt: 2 = Abbruch (Plan nicht im Git, kein Fokus), kein Lauf
# gestartet, nichts gekostet; 3 = Warnungen (schmutziger Baum, ungebuchte
# Aushaertung, wortgleicher Fokus), die der Abschlussbericht wiederholt.
#
# Der Fokus eines unterbrochenen Laufs gilt weiter, wenn keiner gesetzt ist —
# ausdruecklich, und die Pruefung sagt es in ihrer letzten Zeile. Die steht
# im Lauf-Log: Danach ist festgehalten, wie gestartet wurde.
startpruefung_fahren() {
    local flag="" zeile
    if [ -z "${TEAM_REDTEAM_FOCUS:-}" ] && [ -n "$LAUF_FOKUS" ]; then
        export TEAM_REDTEAM_FOCUS="$LAUF_FOKUS"
        flag="--fokus-uebernommen"
    fi
    SP_RC=0
    SP_AUS="$(team_startpruefung vollautomatik --ab-phase "$AB_PHASE" $flag 2>&1)" || SP_RC=$?
    while IFS= read -r zeile; do
        [ -n "$zeile" ] && log "$zeile"
    done <<< "$SP_AUS"
}

# --pruefen: dieselbe Pruefung wie beim Start, ohne zu starten (Entscheid des
# Owners, 2026-12-04) — der Konsistenz-Check der Scharfschalt-Sequenz. Der
# Wiederanlauf liest nur: Vermerkte er den Stub, liesse der echte Start die
# halbe Arbeit danach durch. Exit wie startpruefung.py.
nur_pruefen() {
    local wa_rc=0
    team_wiederanlauf_pruefen --nur-lesen || wa_rc=$?
    if [ "$wa_rc" -eq 42 ]; then
        log "Prüfung ohne Start (--pruefen): Ein Start hielte vor der ersten Rolle an (Kit-BL-326, Einzelheiten darüber) — erst sichten."
        exit 2
    fi
    startpruefung_fahren
    case "$SP_RC" in
        0) [ "$wa_rc" -eq 3 ] && SP_RC=3 ;;
        2|3) ;;
        *) log "Startprüfung lief nicht (Exit $SP_RC) — NICHT geprüft (Kit-BL-330)."; exit 1 ;;
    esac
    case "$SP_RC" in
        0) log "Prüfung ohne Start (--pruefen): nichts zu melden — ein Start begänne bei $(phasen_name "$AB_PHASE")$(bau_weg_zusatz)." ;;
        3) log "Prüfung ohne Start (--pruefen): Warnungen, siehe oben — ein Start liefe trotzdem, ab $(phasen_name "$AB_PHASE")$(bau_weg_zusatz), und wiederholte sie im Abschlussbericht." ;;
        2) log "Prüfung ohne Start (--pruefen): Ein Start hielte an, Grund oben." ;;
    esac
    exit "$SP_RC"
}

# Welle S3: woher ein Weg kommt, wenn nicht aus der Konfiguration — fuer die
# Kopfzeilen. herkunft_klammer gibt " (Zuruf --lokal)", herkunft_komma
# ", Zuruf --lokal"; beide sind leer bei der Konfiguration (BL-14).
herkunft_klammer() {
    local quelle; quelle="$(team_weg_quelle_text "$1")"
    [ "$quelle" = "Konfiguration" ] || printf ' (%s)' "$quelle"
}
herkunft_komma() {
    local quelle; quelle="$(team_weg_quelle_text "$1")"
    [ "$quelle" = "Konfiguration" ] || printf ', %s' "$quelle"
}

# BL-352, BL-354 Ebene 1: Welcher Weg baut, wenn Phase 1 ansteht — fuer die
# Pruefung ohne Start und die Kopfzeile von Phase 1. Leer, wenn der Lauf erst
# spaeter beginnt. Welle S3: mit `openrouter` und der Herkunft.
bau_weg_zusatz() {
    if [ "${AB_PHASE:-1}" -le 1 ]; then
        if team_weg_ist_programm ralph; then
            printf '; der Bau %s%s, je Stufe: %s (Kit-BL-352)' \
                "$(team_weg_wort "$TEAM_WEG_RALPH")" "$(herkunft_klammer ralph)" "$TEAM_PROGRAMM_BAU"
        else
            printf '; der Bau entfernt, über die Agenten-CLI%s' "$(herkunft_klammer ralph)"
        fi
    fi
    rollen_weg_zusatz
}

# BL-354, Welle S2: Welche Pruefrollen lokal laufen — fuer dieselbe Zeile und
# die Kopfzeile von Phase 4. Leer, wenn keine (der Normalfall sagt nichts
# Neues, BL-14).
rollen_weg_zusatz() {
    local rolle lokal="" fern="" zuruf=""
    for rolle in harry marv frank axel; do
        case "$rolle" in
            harry) [ "${AB_PHASE:-1}" -le 2 ] || continue ;;
            marv) [ "${AB_PHASE:-1}" -le 3 ] || continue ;;
        esac
        case "$(team_weg_der_rolle "$rolle")" in
            lokal) lokal="${lokal:+$lokal, }${rolle^}" ;;
            openrouter) fern="${fern:+$fern, }${rolle^}" ;;
        esac
    done
    [ -n "$TEAM_WEG_ZURUF" ] && zuruf="Zuruf --$TEAM_WEG_ZURUF, "
    [ -n "$lokal" ] && printf '; lokal über ihr Programm: %s (%sKit-BL-354)' "$lokal" "$zuruf"
    [ -n "$fern" ] && printf '; über OpenRouter: %s (%sKit-BL-354, Welle S3)' "$fern" "$zuruf"
    return 0
}

phasen_zeiger_lesen
[ "$PRUEFEN" -eq 1 ] && nur_pruefen

# BL-326: Wiederanlauf nach einem abgebrochenen Rollenaufruf — VOR der ersten
# Rolle. Das ist der erste Haken der gemeinsamen Startpruefung (BL-330,
# BL-333, BL-336); deren Pruefungen kommen hier dahinter, nicht an eine
# zweite Stelle. Er kommt zuerst, weil halbe Arbeit sonst als geaenderter
# Plan oder schmutziger Baum fehlgedeutet wird.
if ! team_wiederanlauf_pruefen; then
    log "⏸ Lauf angehalten, bevor eine Rolle startet — ein abgebrochener Rollenaufruf hat Änderungen liegen lassen (Kit-BL-326, Einzelheiten darüber). Sichten (committen oder verwerfen), dann '$NEUSTART' erneut starten. Kein Fehler, State steht."
    exit 42
fi

STARTPRUEFUNG_BEFUNDE=""
startpruefung_fahren
case "$SP_RC" in
    0) ;;
    2) exit 2 ;;
    3) STARTPRUEFUNG_BEFUNDE="$(printf '%s\n' "$SP_AUS" | grep -v -e '^Red-Team-Fokus beim Start:' -e '^Wege beim Start:' || true)" ;;
    *) log "Startprüfung lief nicht (Exit $SP_RC) — NICHT geprüft (Kit-BL-330)." ;;
esac

# --- Phase 1: Ralph baut die Kaskade -----------------------------------------
if phasen_faellig 1; then
if team_weg_ist_programm ralph; then
    log "=== PHASE 1: Ralph (Bau der Kaskade, $(team_weg_wort "$TEAM_WEG_RALPH")$(herkunft_komma ralph): $TEAM_PROGRAMM_BAU) ==="
elif [ -n "$(herkunft_komma ralph)" ]; then
    log "=== PHASE 1: Ralph (Bau der Kaskade, über die Agenten-CLI$(herkunft_komma ralph)) ==="
else
    log "=== PHASE 1: Ralph (Bau der Kaskade) ==="
fi
# shellcheck disable=SC2086 # $ZURUF ist leer oder genau ein Wort
./ralph.sh $ZURUF; rc=$?
if [ "$rc" -eq 42 ]; then
    log "⏸ Lauf pausiert (Ralph) — Session-Limit oder abgelaufene Abo-Anmeldung; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316). Danach '$NEUSTART' erneut starten. Kein Fehler, kein Datenverlust (State steht)."
    exit 42
fi
if [ "$rc" -eq 2 ]; then
    # BL-333: Ralph hat nicht begonnen — der Plan liegt nicht im Git oder
    # weicht vom HEAD ab. Kein "Fehler (1)": Gekostet hat das nichts, und der
    # Weiterweg ist ein Commit. BL-352: ebenso eine Programm-Stufe, die vorab
    # abgelehnt ist (keine Abnahmequelle, schmutziger Baum) — womoeglich nach
    # schon gebauten Stufen, deshalb "die Stufe".
    log "Ralph hat die Stufe nicht begonnen (Exit 2, Grund darüber) — kein Aufruf, nichts gekostet (Kit-BL-333, Kit-BL-352)."
    exit 2
fi
if [ "$rc" -eq 47 ]; then
    # BL-352: Eigener Ausgang, kein "Fehler": Das Programm hat die Stufe nicht
    # gebaut oder die Abnahmetests veraendert. Kein Gate (die Suite ist nicht
    # gemessen), kein Rueckfall auf die CLI — der Mensch entscheidet.
    if [ "$TEAM_WEG_RALPH" = "openrouter" ]; then STUFE_ART="Stufe über OpenRouter"; else STUFE_ART="Lokale Stufe"; fi
    log "⚠ $STUFE_ART nicht quittiert (Kit-BL-352) — Lauf gestoppt, der Mensch entscheidet: Bericht des Programms im Log von Ralph (darüber). Nichts zurückgerollt, kein Rückfall."
    exit 47
fi
if [ "$rc" -eq 43 ]; then
    # BL-41: Eigener Ausgang neben 0/1/42 — Ralphs Meldung nennt bereits den
    # Prüfweg. Hier NICHT als "Fehler" protokollieren: Der Lauf stoppt, aber
    # die bezahlte Arbeit ist mit hoher Wahrscheinlichkeit fertig, und ein
    # generisches "endete mit Fehler" hat im Feld viermal zum Neubau statt zum
    # Nachsehen geführt (19,47 USD).
    log "⚠ Stufe fertig, Quittung fehlt (Kit-BL-41) — Lauf gestoppt. NICHT neu bauen, bevor die von Ralph genannten zwei Prüfungen gelaufen sind."
    exit 43
fi
if [ "$rc" -eq 45 ]; then
    # BL-327: Die Stufe ist gebaut und quittiert, ihr Commit traegt ein
    # Steuerzeichen. Kein "Fehler" im Log, aus demselben Grund wie bei 43:
    # Ein Neubau zahlte die fertige Stufe ein zweites Mal.
    log "⚠ Stufe gebaut, aber Steuerzeichen im Ergebnis (Kit-BL-327) — Lauf gestoppt. NICHT neu bauen: die von Ralph genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann '$NEUSTART' erneut starten."
    exit 45
fi
if [ "$rc" -ne 0 ]; then
    log "Ralph endete mit Fehler ($rc) — Vollautomatik stoppt, Mensch gefragt."
    exit 1
fi
# Erst JETZT ist Phase 1 durch — der Zeiger nennt immer die naechste Phase,
# nie die laufende. Ein Abbruch mittendrin faellt damit auf Phase 1 zurueck.
phasen_naechste 2
voller_smoke_am_phasenende "Bauphase"
budget_ok || { abbruch_bericht "Budget-Deckel"; exit 1; }
else
    log "=== PHASE 1: Ralph — uebersprungen (Faden aufgenommen, Kit-BL-217) ==="
fi

# --- Phase 2+3: Red-Team-Sweeps ----------------------------------------------
# BL-296: Der Stand VOR dem ersten Durchgang — ein zweiter Durchgang mit
# eigenem Fokus prueft denselben Bereich (siehe unten).
VORHER_harry="$(cat .harry-state 2>/dev/null || echo -)"
VORHER_marv="$(cat .marv-state 2>/dev/null || echo -)"
phase_nr=1
for rolle in harry marv; do
    phase_nr=$((phase_nr + 1))
    phasen_faellig "$phase_nr" || { log "=== PHASE Red Team: $rolle — uebersprungen (Faden aufgenommen, Kit-BL-217) ==="; continue; }
    if team_weg_ist_programm "$rolle"; then
        log "=== PHASE Red Team: $rolle ($(team_weg_wort "$(team_weg_der_rolle "$rolle")")$(herkunft_komma "$rolle"), Fokus aus dem fokus-Zaun des Plans) ==="
    elif [ -n "$(herkunft_komma "$rolle")" ]; then
        log "=== PHASE Red Team: $rolle (über die Agenten-CLI$(herkunft_komma "$rolle")) ==="
    else
        log "=== PHASE Red Team: $rolle ==="
    fi
    # shellcheck disable=SC2086
    ./"$rolle".sh $ZURUF; rc=$?
    case "$rc" in
        0) log "$rolle hat einen Sweep abgeschlossen."; beutebuch_lint_nach "$rolle" ;;
        3) log "$rolle: nichts Neues zu prüfen." ;;
        42) log "⏸ Lauf pausiert ($rolle) — Session-Limit, abgelaufene Abo-Anmeldung oder (über das Programm) ein Modell, das nicht erreichbar war; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316, Kit-BL-354). Danach '$NEUSTART' erneut starten. Kein Fehler, kein Datenverlust (State steht)."; exit 42 ;;
        # BL-354: Der lokale Sweep hat nicht begonnen (Platzhalter, feste
        # Pfade, schmutziger Baum) oder das Programm lehnte ab, bevor es das
        # Modell fragte — kein Fehler der Rolle, der Weiterweg steht darueber.
        2) log "$rolle hat den Sweep nicht begonnen (Exit 2, Grund darüber) — nichts gekostet (Kit-BL-354)."; exit 2 ;;
        47) log "⚠ $rolle über das Programm nicht quittiert (Kit-BL-354) — Lauf gestoppt, der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt, kein Rückfall."; exit 47 ;;
        *) log "$rolle endete mit ECHTEM Fehler ($rc: is_error/Guard-Verletzung/Aufruf-Fehlschlag — ein bloß fehlendes Promise bei sauberem Fund liefert bereits 0) — Vollautomatik stoppt."; exit 1 ;;
    esac
    phasen_naechste $((phase_nr + 1))
    budget_ok || { abbruch_bericht "Budget-Deckel"; exit 1; }
done

# BL-296: Die Pruefdichte an das Bauvolumen koppeln. Ein zweiter Durchgang je
# Angreifer, mit EIGENEM Fokus (TEAM_REDTEAM_FOCUS_2) ueber denselben Bereich
# — nur auf Ansage, und nur wenn die Sweeps in DIESEM Lauf gelaufen sind.
if [ -n "${TEAM_REDTEAM_FOCUS_2:-}" ] && phasen_faellig 3; then
    for rolle in harry marv; do
        log "=== PHASE Red Team: $rolle — zweiter Durchgang (eigener Fokus, Kit-BL-296) ==="
        vorher_var="VORHER_${rolle}"
        # shellcheck disable=SC2086
        TEAM_REDTEAM_FOCUS="$TEAM_REDTEAM_FOCUS_2" \
            TEAM_REDTEAM_ZWEITER_DURCHGANG="${!vorher_var}" ./"$rolle".sh $ZURUF; rc=$?
        case "$rc" in
            0) log "$rolle hat den zweiten Durchgang abgeschlossen."; beutebuch_lint_nach "$rolle (2. Durchgang)" ;;
            3) log "$rolle: im zweiten Durchgang nichts zu prüfen." ;;
            42) log "⏸ Lauf pausiert ($rolle, 2. Durchgang) — Session-Limit oder abgelaufene Abo-Anmeldung; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316). Danach '$NEUSTART' erneut starten."
                # BL-706: Der Zeiger steht schon auf den Fix-Runden; der
                # bestellte zweite Durchgang fiel nach dem Neustart still weg.
                log "  Der Neustart beginnt bei den Fix-Runden, der zweite Durchgang entfällt dann. Willst du ihn noch, vorher:"
                for offen in harry marv; do
                    [ "$rolle" = marv ] && [ "$offen" = harry ] && continue
                    vorher_var="VORHER_${offen}"
                    log "    TEAM_REDTEAM_FOCUS=$(printf '%q' "$TEAM_REDTEAM_FOCUS_2") TEAM_REDTEAM_ZWEITER_DURCHGANG=${!vorher_var} ./$offen.sh"
                done
                exit 42 ;;
            # BL-687: dieselben Ausgaenge wie im ersten Durchgang (BL-354).
            2) log "$rolle hat den zweiten Durchgang nicht begonnen (Exit 2, Grund darüber) — nichts gekostet" \
                   "(Kit-BL-354)."; exit 2 ;;
            47) log "⚠ $rolle über das Programm nicht quittiert (2. Durchgang, Kit-BL-354) — Lauf gestoppt, der" \
                    "Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt, kein Rückfall."
                exit 47 ;;
            *) log "$rolle endete im zweiten Durchgang mit ECHTEM Fehler ($rc) — Vollautomatik stoppt."; exit 1 ;;
        esac
        budget_ok || { abbruch_bericht "Budget-Deckel"; exit 1; }
    done
fi

# --- Phase 4: Fix-Runden (Frank ↔ Axel) --------------------------------------
phasen_naechste 4
# Auslauf-Bremse (Kaskade 11/Stufe 38, Architekt-Beobachtung 2026-07-11): Ein
# Fund kann über viele Runden hinweg IMMER WIEDER einen Fehlversuch/Fehler
# produzieren (getan=1, aber kein echter Fortschritt) — TEAM_MAX_RUNDEN allein
# deckelt das nur grob (bis zu 12 teure Runden). STAGNATION zählt Runden OHNE
# Fortschritt (kein Frank-Fix, keine neue Axel-Akte, kein Beutebuch-Statuswechsel)
# und bricht früh und benannt ab, statt leerzudrehen.
log "=== PHASE 4: Fix-Runden (max $MAX_RUNDEN, Auslauf-Bremse ab $STAGNATION_MAX Leerlauf-Runden in Folge$( team_weg_ist_programm frank && printf '; Frank %s%s' "$(team_weg_wort "$TEAM_WEG_FRANK")" "$(herkunft_klammer frank)"; team_weg_ist_programm axel && printf '; Axel %s%s' "$(team_weg_wort "$TEAM_WEG_AXEL")" "$(herkunft_klammer axel)"; true)) ==="
fix_start_merken
runde=0
stagnation=0
# BL-376: Merker fuer "nichts mehr zu tun". Endete die Schleife in der
# letzten erlaubten Runde regulaer, warnte der Lauf trotzdem vor dem
# Rundenlimit — im Feld nach einem sauberen Ende, und der Mensch suchte
# offene Funde, die es nicht gab.
leergelaufen=0
while [ "$runde" -lt "$MAX_RUNDEN" ]; do
    runde=$((runde + 1))
    getan=0
    fortschritt=0
    VORHER="$($TEAM_BEUTEBUCH_TOOL list)"

    # shellcheck disable=SC2086
    ./frank.sh $ZURUF; rc=$?
    case "$rc" in
        0) getan=1; fortschritt=1; log "Runde $runde: Frank hat einen Fund gefixt." ;;
        3) : ;;  # kein Frank-Fund
        # BL-210: Ein unbrauchbarer Auftrag ist NICHT dasselbe wie "nichts zu
        # tun". Bis 2.13.1 trug Exit 3 beide Bedeutungen, die Schleife brach
        # ab, und die Funde HINTER dem defekten Kopf wurden nie betrachtet.
        # Jetzt zaehlt er wie ein Fehlversuch (kein break) und laeuft in die
        # Stagnations-Bremse: Der Lauf dreht hoechstens STAGNATION_MAX Runden
        # leer und meldet den Fund benannt, statt ihn zu verschweigen.
        5) getan=1
           log "Runde $runde: Frank hat den Fund am Kopf der Warteschlange abgelehnt, der Grund steht darüber (Kit-BL-210) — meist ist sein Auftrag unbrauchbar, dann gehoert der Fundblock nachgebessert. Dahinter liegende Funde bleiben ungesehen, solange er dort steht." ;;
        42) log "⏸ Lauf pausiert (Frank) — Session-Limit oder abgelaufene Abo-Anmeldung; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316). Danach '$NEUSTART' erneut starten. Kein Fehler, kein Datenverlust (State steht)."; exit 42 ;;
        # BL-214: derselbe vierte Ausgang wie bei Ralph, dieselbe Behandlung —
        # NICHT als Fehlversuch zaehlen und den Lauf stoppen, statt bezahlte,
        # wahrscheinlich fertige Arbeit wegzuwerfen.
        43) log "⚠ Fix fertig, Quittung fehlt (Kit-BL-41/Kit-BL-214) — Lauf gestoppt. NICHT neu starten, bevor die von Frank genannten Pruefungen gelaufen sind."; exit 43 ;;
        # BL-327: Fix fertig, Fund erledigt, aber das Ergebnis traegt ein
        # Steuerzeichen. Als Fehlversuch (`*`) liefe die Fix-Phase weiter bis
        # "beendet" — genau der Ausgang aus BL-341.
        45) log "⚠ Fix fertig, aber Steuerzeichen im Ergebnis (Kit-BL-327) — Lauf gestoppt. Der Fund bleibt erledigt; die von Frank genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann '$NEUSTART' erneut starten."; exit 45 ;;
        # BL-372: Der Fund braucht den Menschen. Bis hierher endete das in
        # drei Rollbacks und einer Ermittlung — oder als vierter Ausgang
        # (43) mit stehendem Lauf, waehrend weitere Funde warteten. Ein
        # Ausgang, kein Halt: Der Status hat sich bewegt (Fortschritt), die
        # naechste Runde nimmt den naechsten Fund, der Bericht nennt diesen.
        46) getan=1; fortschritt=1; log "Runde $runde: Frank hat einen Fund an den Menschen eskaliert (Kit-BL-372) — weiter mit dem nächsten; der Abschlussbericht nennt ihn." ;;
        # BL-354: Frank lokal hat nicht begonnen (feste Pfade, Baum) oder ist
        # nicht quittiert — beides trifft jeden weiteren Fund genauso.
        2) log "Frank hat nicht begonnen (Exit 2, Grund darüber) — Lauf gestoppt, nichts gekostet (Kit-BL-354)."; exit 2 ;;
        47) log "⚠ Frank über das Programm nicht quittiert (Kit-BL-354) — Lauf gestoppt, der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt."; exit 47 ;;
        *) getan=1; log "Runde $runde: Frank-Fehlversuch (ggf. Eskalation an Axel)." ;;
    esac
    [ "$getan" -eq 1 ] && beutebuch_lint_nach "Frank (Runde $runde)"
    budget_ok kulanz || { abbruch_bericht "Budget-Deckel"; exit 1; }

    # Axel nur rufen, wenn ein Fall auf ihn wartet.
    if $TEAM_BEUTEBUCH_TOOL first "an Axel übergeben" >/dev/null; then
        # shellcheck disable=SC2086
        ./axel.sh $ZURUF; rc=$?
        case "$rc" in
            0) getan=1; fortschritt=1; log "Runde $runde: Axel hat eine Ermittlungsakte geliefert." ;;
            3) : ;;
            42) log "⏸ Lauf pausiert (Axel) — Session-Limit, abgelaufene Abo-Anmeldung oder (über das Programm) ein Modell, das nicht erreichbar war; der Grund steht in der Zeile der Rolle darüber (Kit-BL-316, Kit-BL-354). Danach '$NEUSTART' erneut starten. Kein Fehler, kein Datenverlust (State steht)."; exit 42 ;;
            # BL-354: Axel lokal gibt einen Fall an den Menschen (die Ursache
            # liegt im Fund, oder die Antwort blieb ohne Form) — ein Ausgang
            # wie Franks 46, kein Fehler.
            46) getan=1; fortschritt=1; log "Runde $runde: Axel hat einen Fund an den Menschen gegeben (Kit-BL-372, Kit-BL-354) — weiter mit dem nächsten; der Abschlussbericht nennt ihn." ;;
            2) log "Axel hat nicht begonnen (Exit 2, Grund darüber) — Lauf gestoppt, nichts gekostet (Kit-BL-354)."; exit 2 ;;
            47) log "⚠ Axel über das Programm nicht quittiert (Kit-BL-354) — Lauf gestoppt, der Mensch entscheidet: Bericht im Log der Rolle (darüber). Nichts zurückgerollt."; exit 47 ;;
            *) getan=1; log "Runde $runde: Axel-Fehler ($rc) — Fall bleibt offen." ;;
        esac
        beutebuch_lint_nach "Axel (Runde $runde)"
        budget_ok kulanz || { abbruch_bericht "Budget-Deckel"; exit 1; }
    fi

    if [ "$getan" -eq 0 ]; then
        log "Runde $runde: nichts mehr zu tun — Fix-Phase beendet."
        offene_funde_melden
        leergelaufen=1
        break
    fi

    NACHHER="$($TEAM_BEUTEBUCH_TOOL list)"
    if [ "$fortschritt" -eq 0 ] && [ "$VORHER" = "$NACHHER" ]; then
        stagnation=$((stagnation + 1))
        log "Runde $runde: kein Fix/keine neue Akte/kein Statuswechsel — Stagnation $stagnation/$STAGNATION_MAX."
    else
        stagnation=0
    fi

    if [ "$stagnation" -ge "$STAGNATION_MAX" ]; then
        STUCK="$($TEAM_BEUTEBUCH_TOOL first 'an Frank übergeben' 2>/dev/null \
            || $TEAM_BEUTEBUCH_TOOL first 'Fix-Plan liegt vor' 2>/dev/null \
            || $TEAM_BEUTEBUCH_TOOL first 'an Axel übergeben' 2>/dev/null \
            || echo '?')"
        log "⛔ Fix-Phase stagniert: $STUCK macht seit $stagnation Runden keinen Fortschritt — Mensch prüfen. Lauf gestoppt, um Leerlaufkosten zu vermeiden."
        abbruch_bericht "Stagnation"
        exit 1
    fi
done
[ "$runde" -ge "$MAX_RUNDEN" ] && [ "$leergelaufen" -eq 0 ] && log "WARNUNG: Rundenlimit ($MAX_RUNDEN) erreicht — evtl. offene Funde, Mensch prüfen."

# BL-210 (3): Der Bericht wird ehrlich. Endet die Fix-Phase mit Funden, die
# weiter auf Frank warten, ist das eine ANDERE Aussage als "nichts mehr zu
# tun" — und im Feld hat sich der Lauf genau deshalb wie ein sauberer
# Abschluss gelesen. Gezaehlt wird der Zustand NACH der Schleife, unabhaengig
# davon, warum sie endete.
FRANK_REST="$($TEAM_BEUTEBUCH_TOOL list 2>/dev/null \
              | grep -cE 'an Frank übergeben|Fix-Plan liegt vor' || true)"
if [ "${FRANK_REST:-0}" -gt 0 ]; then
    log "WARNUNG: $FRANK_REST Fund(e) warten weiter auf Frank — die Fix-Phase ist NICHT leergelaufen."
    log "  Steht ein unbrauchbarer Fundblock am Kopf der Warteschlange, bleibt alles dahinter ungesehen (Kit-BL-210)."
    log "  Naechster Schritt:  ./frank.sh   (nennt den Block, der nachgebessert gehoert)"
fi

# --- Abschluss ---------------------------------------------------------------
# Der Zeiger ueberlebt genau die Abbrueche: Hier, am regulaeren Ende, faellt er
# weg, damit der naechste Aufruf wieder eine ganze Kaskadenrunde faehrt.
voller_smoke_am_phasenende "Fix-Phase"
zielstand_am_ende
# BL-353: Die Konsolenprobe (team/tools/konsolenprobe.py) ruft nur die
# pwsh-Bahn. Unter Windows liefe der Smoke-Test hier durch Git Bash — und
# genau Git Bash schaltet Strg+C ab; die Probe maesse eine Welt, die der
# Mensch in seinem pwsh-Terminal nicht hat. Unter Linux gibt es die Lage nicht.
rm -f "$PHASEN_STATE" "$FIX_START_DATEI"
log "=== ABSCHLUSSBERICHT ==="
# BL-338: Der Bericht erfaehrt, welches Lauf-Log das eigene ist — sonst
# zitierte er die Zeilen, die er gerade selbst hineinschreibt, als "letzte 3
# Zeilen". Nur fuer diesen einen Aufruf: Die Rollen erben die Variable nicht,
# und ein Bericht von Hand nach dem Lauf zeigt die Zeilen wie bisher.
# BL-354, Welle S3: Der Bericht nennt die Wege DIESES Laufs — mit seinem Zuruf.
# shellcheck disable=SC2086
TEAM_LAUF_LOG="$LAUF_LOG" ./team-status.sh $ZURUF || true
# BL-240: Betrag und Aufzaehlung darunter beschreiben jetzt DIESELBE Menge —
# alle Rollen dieses Laufs. Vorher stand ueber einer Liste aus dem Ralph-
# Ordner (egal aus welchem Lauf) ein Betrag ueber alle Rollen dieses Laufs; im
# Feld 18,86 USD ueber Logs, die 15,40 ergaben, waehrend die Kaskade 21,91
# gekostet hatte. Wer die falsche Zahl nahm, buchte falsch.
log "Dieser Lauf: $(lauf_kosten) USD — alle Rollen DIESES Laufs (Deckel $TEAM_BUDGET_USD). Gesamt-Kontostand: $(kontostand_gesamt) USD."
# BL-37: Das Turn-Profil ist die Diagnose des Stufenschnitts und steht bereits
# in jedem Log — viele kurze Turns heissen Nacharbeit (Planfehler), wenige
# lange Urteilsarbeit (richtig geschnitten). Im Feld lief eine als "einfacher"
# angesetzte Stufe mit 87 Turns in 13 Minuten auf das Doppelte ihres Ansatzes,
# waehrend die teureren Nachbarstufen 47/57 Turns ueber 17 Minuten brauchten.
$TEAM_KOSTEN_TOOL turns .ralph-logs .team-logs .ralph-logs/archiv .team-logs/archiv \
    --since "$LAUF_START" 2>/dev/null | sed 's/^/  /' || true
# BL-240 (c): Eine Kaskade kann ueber ZWEI Laeufe gebaut sein (vierter
# Ausgang, Deckel) — dann ist keine der Zahlen oben die ganze Kaskade.
KASKADE_BEGINN="$(git log --diff-filter=A --format=%ct -- "$(cat .ralph-plan 2>/dev/null || echo /dev/null)" 2>/dev/null | tail -1)"
if [ -n "$KASKADE_BEGINN" ]; then
    log "Kaskade $(kaskaden_nummer) bisher: $(team_kosten_seit "$KASKADE_BEGINN" .ralph-logs .team-logs .ralph-logs/archiv .team-logs/archiv) USD — alle Rohlogs seit ihrem Beginn, über alle Läufe (Kit-BL-240)."
fi
# BL-250: Mit welchem Auftrag die Sweeps liefen. Ein verfallener Fokus war
# bis hierher eine Logzeile mitten im Lauf — und ein Sweep ohne Auftrag sieht
# aus wie ein gegluekter.
for rolle in harry marv; do
    datei=".team-logs/fokus-$rolle.txt"
    [ -f "$datei" ] || continue
    [ "$(date -r "$datei" +%s 2>/dev/null || echo 0)" -ge "$LAUF_START" ] || continue
    log "Red Team: $rolle — Fokus $(sed -n 1p "$datei")"
done
# BL-299: Die Abdeckungszeilen der Sweeps — was geprueft wurde, auch ohne Fund.
ABDECKUNG="$($TEAM_KOSTEN_TOOL abdeckung .team-logs --since "$LAUF_START" 2>/dev/null || true)"
if [ -n "$ABDECKUNG" ]; then
    log "Red Team — Abdeckung je Fokus-Punkt (Kit-BL-299):"
    printf '%s\n' "$ABDECKUNG" | sed 's/^/  /'
fi
# BL-316: Was ueber die API lief, steht danach unter `api` — mit Grund, sonst
# verrutscht die Kostenachse still.
# BL-360 (4): Die Dauer der Suite steht im Bericht, nicht nur im Prompt. Im
# Feld lief sie viermal zehn Minuten im Vordergrund, und die 75-%-Warnung aus
# BL-232 kam nie: Sie steht in der Selbstpruefung, die ein Lauf mit Promise
# nie erreicht. Quelle: die eigene Messung am Phasenende, sonst der juengste
# Lauf ueber den Zwei-Schritt-Weg (smoke_warten.py dauer). Laeufe im
# Vordergrund hinterlassen keine Dauer — dann "unbekannt", kein Schaetzwert.
if [ -n "${TEAM_SMOKE_TEST:-}" ]; then
    DAUER="$SUITE_DAUER"; DAUER_QUELLE="$SUITE_DAUER_QUELLE"
    if [ -z "$DAUER" ]; then
        DAUER="$(team_smoke_letzte_dauer "$TEAM_PYTHON")"
        DAUER_QUELLE="jüngster Lauf über den Zwei-Schritt-Weg"
    fi
    FRIST="${TEAM_SMOKE_TEST_TIMEOUT:-600}"
    if [ -z "$DAUER" ]; then
        log "Suite-Dauer: unbekannt — Läufe im Vordergrund hinterlassen keine Dauer (Kit-BL-360)."
    else
        log "Suite-Dauer: zuletzt ${DAUER} s ($DAUER_QUELLE), Frist TEAM_SMOKE_TEST_TIMEOUT ${FRIST} s (Kit-BL-360)."
        if [ "$FRIST" -gt 0 ] 2>/dev/null && [ $((DAUER * 100)) -ge $((FRIST * 75)) ]; then
            log "⚠ Die Suite braucht mehr als 75 % der Frist — wächst sie weiter, reißt sie sie (Kit-BL-232, Kit-BL-360). Jetzt planen: TEAM_SMOKE_TEST_SCHNELL für die Stufen oder die Frist anheben."
        fi
    fi
fi
FALLBACKS="$($TEAM_KOSTEN_TOOL fallbacks .ralph-logs .team-logs .ralph-logs/archiv .team-logs/archiv --since "$LAUF_START" 2>/dev/null || true)"
if [ -n "$FALLBACKS" ]; then
    log "API-Fallbacks dieses Laufs — echt abgerechnet, nicht im Abo (Kit-BL-316):"
    printf '%s\n' "$FALLBACKS" | sed 's/^/  /'
fi
# BL-330: Was die Startpruefung gewarnt hat, steht hier noch einmal — die
# Zeile vor Phase 1 liegt sonst Stunden zurueck, in einem Lauf, den niemand
# beobachtet (dieselbe Lehre wie BL-250).
if [ -n "$STARTPRUEFUNG_BEFUNDE" ]; then
    log "Die Startprüfung hat gewarnt (Kit-BL-330, Kit-BL-333, Kit-BL-336):"
    printf '%s\n' "$STARTPRUEFUNG_BEFUNDE" | sed 's/^/  /'
fi
if [ -n "$LINT_BEFUNDE" ]; then
    log "Beutebuch-Lint meldete im Lauf Mängel (Kit-BL-254) — vor dem Closeout ansehen: $TEAM_BEUTEBUCH_TOOL lint"
    printf '%s' "$LINT_BEFUNDE" | sed 's/^/  /'
fi
offene_funde_melden
# BL-372: Was auf den Menschen wartet, und was fehlt — ein Fund auf 'an Mensch
# eskaliert' stand im Feld still im Beutebuch, und der Lauf las sich fertig.
MENSCH_FUNDE="$($TEAM_BEUTEBUCH_TOOL list --stand 2>/dev/null | awk -F'\t' '$2 ~ /^an Mensch eskaliert/' || true)"
MENSCH_ZAHL=0
if [ -n "$MENSCH_FUNDE" ]; then
    MENSCH_ZAHL="$(printf '%s\n' "$MENSCH_FUNDE" | wc -l | tr -d ' ')"
    log "$MENSCH_ZAHL Fund(e) warten auf den Menschen (Kit-BL-372) — die Fix-Phase hat sie übergangen, nicht gelöst:"
    while IFS=$'\t' read -r hm _ stand; do
        log "  $hm — ${stand:-(keine Stand-Zeile; was fehlt, steht in Franks Log)}"
    done <<< "$MENSCH_FUNDE"
fi
# BL-369: Die CHANGELOG-Eintraege aller Rollen dieses Laufs, gesammelt —
# Frank und Ralph melden sie je Lauf, hier stehen sie dort, wo der Mensch
# hinsieht. Ein Hinweis, kein Gate.
if [ -n "$LAUF_START_HEAD" ]; then
    CL_HINWEISE="$(team_changelog_pruefen vollautomatik "$LAUF_START_HEAD" 2>&1)"
    if [ -n "$CL_HINWEISE" ]; then
        while IFS= read -r zeile; do log "$zeile"; done <<< "$CL_HINWEISE"
    fi
fi
# BL-255 (c): Eine planmaessig ausgelassene Stufe wird GETRENNT gezaehlt.
# "4 genommen, 1 planmaessig uebersprungen" ist eine andere Aussage als
# "5 genommen" — und ohne diese Zeile stuende nirgends, dass eine Stufe
# ueberhaupt ausgelassen wurde.
if [ -s .ralph-uebersprungen ]; then
    log "Planmäßig übersprungen: Stufe $(sort -n -u .ralph-uebersprungen | tr '\n' ' ' | sed 's/ $//; s/ /, /g') (Kit-BL-255) — Abbruchbedingung des Plans, jeweils committet. Der vierte Ausgang wurde dafür NICHT gemeldet."
fi

# Kit-BL-312: Die Meldung gilt dem Menschen am Schreibtisch — und NUR ihm.
# Die Kaskadentests starten diesen Entrypoint mit der ECHTEN Umgebung des
# Wirts (`env=dict(os.environ, …)`), also samt PATH und D-Bus; fuer den
# Desktop ist ein Testlauf deshalb ein fertiger Lauf. Gemessen auf Debian:
# EIN Suitenlauf setzte 20 Benachrichtigungen ab (19 davon ueber 0.0000 USD),
# und `kit-test.sh` faehrt die Suite fuenfmal. Der Schalter steht auf 1, damit
# ein echter Lauf weiter meldet; der Testharnisch setzt ihn auf 0 (conftest.py).
# Die pwsh-Bahn kennt keine Benachrichtigung und braucht deshalb kein
# Gegenstueck.
benachrichtige() {
    [ "${TEAM_BENACHRICHTIGUNG:-1}" != "0" ] || return 0
    command -v notify-send >/dev/null || return 0
    notify-send "$1" "$2" 2>/dev/null || true
}

# Kit-BL-313: Die Meldung wird ERST ABGESETZT, wenn der Ausgang feststeht.
# Sie stand hier vor der Gate-Pruefung und sagte dem Menschen "Kaskade durch",
# waehrend derselbe Lauf zwei Bloecke weiter mit Exit 44 und "LAUF BEENDET —
# GATE ROT" endete. Die Benachrichtigung ist fuer den Abwesenden gebaut: Sie
# erreicht genau den, der den Bericht NICHT liest, weil er nicht am Schirm
# sass — ihm die eine Lage zu verschweigen, die seine Aufmerksamkeit braucht,
# dreht BL-256 an der Stelle wieder zu, an der es am leisesten auffaellt.

# BL-256: Der Lauf darf sich nicht als fertig melden, solange das Gate aus ist.
#
# Im Feld hat jede beteiligte Rolle sich regelkonform verhalten — der Fix
# scheiterte nicht an fremdem Flackern (BL-205), der Beifang wurde als eigener
# Fund erfasst (Finder != Fixer), die Fixphase fragte nach 'an Frank
# uebergeben' und fand nichts. Der Abschlussbericht meldete den Lauf als
# fertig, waehrend der Baum seit einer Stunde rot war.
#
# Die Regel bleibt unangetastet; was fehlte, ist ihre GEGENRICHTUNG. Gelesen
# wird hier, geschrieben haben es die Rollen (BL-256 im Prompt-Baustein).
if GATE_ZEILE="$(team_gate_rot_seit)"; then
    log "=== LAUF BEENDET — GATE ROT ==="
    log "  Erste Meldung: $GATE_ZEILE"
    while IFS= read -r zeile; do
        [ -n "$zeile" ] && log "    $zeile"
    done < "$TEAM_GATE_DATEI"
    log "  Der Bau ist gelaufen, aber die Suite war es nicht — ein Lauf, der"
    log "  sich hier als fertig meldete, hätte ein rotes Gate überdeckt (Kit-BL-256)."
    log "  Nächster Schritt: den roten Baum reparieren. Ist er grün, gehört"
    log "  $TEAM_GATE_DATEI gelöscht — dann meldet sich der nächste Lauf wieder normal."
    log "Vollautomatik beendet — Gate ROT."
    benachrichtige "T.E.A.M. Vollautomatik — GATE ROT" \
        "Lauf beendet, die Suite ist rot. Erste Meldung: ${GATE_ZEILE}. Dieser Lauf: $(lauf_kosten) USD · Gesamt: $(kontostand_gesamt) USD"
    exit 44
fi

MENSCH_SATZ=""
[ "$MENSCH_ZAHL" -gt 0 ] && MENSCH_SATZ=" $MENSCH_ZAHL Fund(e) warten auf den Menschen (Kit-BL-372)."
benachrichtige "T.E.A.M. Vollautomatik fertig" \
    "Kaskade durch.$MENSCH_SATZ Dieser Lauf: $(lauf_kosten) USD · Gesamt: $(kontostand_gesamt) USD"
log "Vollautomatik beendet."
