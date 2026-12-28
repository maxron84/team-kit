#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: halbautomatik.ps1
# halbautomatik.sh — die T.E.A.M.-HALBAUTOMATIK.
# Wie die Vollautomatik (vollautomatik.sh), aber der Stakeholder entscheidet
# zwischen JEDEM Schritt selbst. Nutzt dieselben Rollen-Skripte
# (Ralph/Harry/Marv/Frank/Axel), hält das Lock über die Sitzung und reicht es an
# die Kinder weiter.
#
# Zwei Betriebsarten:
#   ./halbautomatik.sh              interaktiv: zeigt Status + empfohlenen nächsten
#                                   Schritt, wartet auf deine Taste, führt EINEN
#                                   Schritt aus, fragt wieder — Schritt für Schritt.
#   ./halbautomatik.sh <schritt>    Einzelschritt ohne Menü (für Skripte/Tests):
#                                   ralph | harry | marv | frank | axel | status | next
#
# Der Zuruf eines Wegs (BL-354, Welle S3) gilt in beiden Betriebsarten für
# jeden Schritt, den die Sitzung startet — statt TEAM_WEG_<ROLLE>:
#   ./halbautomatik.sh --lokal [schritt]       das Programm der Rolle, lokal
#   ./halbautomatik.sh --openrouter [schritt]  dasselbe Programm über OpenRouter
#   ./halbautomatik.sh --entfernt [schritt]    die Agenten-CLI
# Kein Weg wechselt von selbst. Fehlt im Menü einer Rolle das Programm, endet
# der Start mit 2; ein Einzelschritt meldet es selbst. --hilfe zeigt den Kopf.
#
# Env wie bei der Vollautomatik (TEAM_MODEL_*, AUTH_MODE, Budgets). Kein
# Gesamt-Deckel-Zwang: bei der Halbautomatik siehst du die Kosten nach jedem
# Schritt selbst.
set -uo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh

# HM-32: Warn-Guard im EIGENEN Prozess seeden, BEVOR die erste Rolle geforkt wird
# — die Rollen laufen als SIBLING-Subprozesse, ein in einem Kind gesetzter
# Env-Guard erreicht die Geschwister nie (analog team_lock/TEAM_LOCK_HELD). Nur
# im Abo-Modus relevant; im reinen api-Modus ist der Key legitim → keine Warnung.
if [ "$(team_auth_mode_effektiv abo)" = "abo" ]; then
    team_warnung_abo_key
fi

RALPH_CAP_VALUE="$(team_ralph_cap)"

# --- empfohlener nächster Schritt aus dem aktuellen Zustand -------------------
naechster_schritt() {
    local stufe head
    stufe="$( [ -f .ralph-state ] && tr -d '[:space:]' < .ralph-state || echo 1 )"
    if [ "${RALPH_CAP_VALUE:-0}" != "0" ] && [ "$stufe" -le "${RALPH_CAP_VALUE:-0}" ] 2>/dev/null; then
        echo ralph; return
    fi
    head="$(git rev-parse HEAD)"
    if [ "$(cat .harry-state 2>/dev/null || echo x)" != "$head" ]; then echo harry; return; fi
    if [ "$(cat .marv-state 2>/dev/null || echo x)" != "$head" ]; then echo marv; return; fi
    if $TEAM_BEUTEBUCH_TOOL first "Fix-Plan liegt vor" >/dev/null \
       || $TEAM_BEUTEBUCH_TOOL first "an Frank übergeben" >/dev/null; then
        echo frank; return
    fi
    if $TEAM_BEUTEBUCH_TOOL first "an Axel übergeben" >/dev/null; then echo axel; return; fi
    echo fertig
}

# --- einen Schritt ausführen (gibt dessen Exit-Code weiter) ------------------
# BL-354, Welle S3: Der Zuruf der Sitzung geht als Option an jeden Schritt.
# shellcheck disable=SC2086 # $ZURUF ist leer oder genau ein Wort
schritt_ausfuehren() {
    case "$1" in
        ralph) ./ralph.sh $ZURUF ;;
        harry) ./harry.sh $ZURUF ;;
        marv)  ./marv.sh $ZURUF ;;
        frank) ./frank.sh $ZURUF ;;
        axel)  ./axel.sh $ZURUF ;;
        *) echo "Unbekannter Schritt: $1" >&2; return 2 ;;
    esac
}

deute_exit() {  # $1=schritt $2=rc — menschliche Einordnung
    case "$2" in
        0) echo "  → $1 hat gearbeitet (Exit 0)." ;;
        3) echo "  → $1: nichts zu tun (Exit 3)." ;;
        # BL-333: kein Aufruf, nichts gekostet — der Plan liegt nicht im Git
        # oder weicht vom letzten Commit ab. Der Weiterweg ist ein Commit.
        2) echo "  → $1 hat nicht begonnen (Exit 2) — Grund und Weiterweg stehen darüber (Kit-BL-333, Kit-BL-352)." ;;
        # BL-687: Eine Pause ist kein Fehler (TEAM.md, Exit-Codes) — hier
        # stand sie als "endete mit Fehler … Logs prüfen".
        42) echo "  → $1 pausiert (Exit 42) — kein Fehler, der Stand bleibt. Der Grund steht darüber:" \
                 "Session-Limit, abgelaufene Anmeldung, Modell nicht erreichbar oder erst Änderungen" \
                 "sichten. Danach denselben Schritt noch einmal." ;;
        5) echo "  → $1: Fund am Kopf der Warteschlange als Auftrag unbrauchbar (Exit 5, Kit-BL-210) —" \
                "kein Aufruf, nichts gekostet. Was am Fundblock fehlt, steht darüber." ;;
        # BL-352: Eine lokale Stufe ist nicht quittiert — kein Fehler im
        # gewohnten Sinn: Der Mensch entscheidet nach dem Bericht des Programms.
        # BL-354: dasselbe fuer eine Pruefrolle, die lokal laeuft.
        47) echo "  → $1: lokal nicht quittiert (Exit 47, Kit-BL-352, Kit-BL-354) — nichts zurückgerollt, kein Rückfall auf die CLI; den Bericht des Programms darüber lesen, dann entscheiden." ;;
        # BL-372, BL-354: Frank oder Axel hat den Fund an den Menschen gegeben.
        46) echo "  → $1: Fund an den Menschen eskaliert (Exit 46, Kit-BL-372) — der Stand steht im Beutebuch; der nächste Fund wartet." ;;
        # BL-41: kein Fehler im gewohnten Sinn — die Arbeit ist meist fertig,
        # nur unquittiert. Die Rolle hat den Prüfweg bereits gedruckt.
        43) echo "  → $1: Stufe fertig, Quittung fehlt (Exit 43, Kit-BL-41) — NICHT neu bauen, erst die oben genannten zwei Prüfungen fahren." ;;
        # BL-327: Die Arbeit ist fertig und quittiert, ihr Ergebnis traegt
        # ein Steuerzeichen — reparieren, nicht neu bauen.
        45) echo "  → $1: Arbeit fertig, aber Steuerzeichen im Ergebnis (Exit 45, Kit-BL-327) — NICHT neu bauen, die oben genannten Stellen reparieren und committen." ;;
        *) echo "  → $1 endete mit Fehler (Exit $2) — Logs prüfen (.team-logs/, .ralph-logs/)." ;;
    esac
}

# --- Deckel-Dialog vor dem Ralph-Schritt (interaktiv, Stufe 19) --------------
# Nur beim ralph-Schritt relevant (Bau kostet am meisten) — Read-Only-Rollen
# brauchen keinen Dialog. Der Nicht-Interaktiv-Modus (./halbautomatik.sh ralph) ruft
# diese Funktion NICHT auf (siehe Einzelschritt-Modus unten) und bleibt damit
# ohne Dialog lauffähig.
deckel_dialog_ralph() {
    local empfehlung eingabe
    echo "  ── Deckel-Check vor dem Bau-Schritt ──"
    ./team-status.sh --budget | sed 's/^/  /'
    empfehlung="$(team_budget_empfehlung)"
    if [ -n "$empfehlung" ]; then
        printf "  Architekten-Empfehlung: %s USD. [Enter]=übernehmen, oder Zahl eingeben > " "$empfehlung"
    else
        empfehlung=50
        printf "  Keine Architekten-Empfehlung im aktiven Plan — Default %s USD. [Enter]=übernehmen, oder Zahl eingeben > " "$empfehlung"
    fi
    read -r eingabe || eingabe=""
    TEAM_BUDGET_USD="${eingabe:-$empfehlung}"
    export TEAM_BUDGET_USD
    echo "  → Deckel für diesen Lauf: $TEAM_BUDGET_USD USD."
}

# --- Optionen: ein Schritt und der Zuruf eines Wegs (BL-354, Welle S3) -------
AUFRUF="Aufruf: ./halbautomatik.sh [--lokal|--openrouter|--entfernt] [ralph|harry|marv|frank|axel|status|next|--hilfe]"
SCHRITT=""
for arg in "$@"; do
    case "$arg" in
        --hilfe|--help|-h) team_hilfe_kopf; exit 0 ;;   # BL-223
    esac
done
for arg in "$@"; do
    team_zuruf_lesen "$arg" && continue
    if [ -n "$SCHRITT" ] || [ "${arg#-}" != "$arg" ]; then
        echo "$AUFRUF" >&2
        exit 2
    fi
    SCHRITT="$arg"
done
team_weg_zurufen
ZURUF="$(team_zuruf_option)"

# zuruf_programme_pruefen — ruft die Sitzung einen Programm-Weg zu, braucht
# jede Rolle ihr Programm: Das Menue kann jede Rolle starten. Ohne Programm
# endet der Start mit 2, bevor ein Schritt etwas kostet.
zuruf_programme_pruefen() {
    case "${TEAM_WEG_ZURUF:-}" in lokal|openrouter) ;; *) return 0 ;; esac
    local fehlt="" rolle var
    for rolle in $TEAM_WEG_ROLLEN; do
        if [ "$rolle" = ralph ]; then var=TEAM_PROGRAMM_BAU; else var="TEAM_PROGRAMM_${rolle^^}"; fi
        [ -n "${!var:-}" ] || fehlt="${fehlt:+$fehlt, }$var"
    done
    [ -z "$fehlt" ] && return 0
    echo "Zuruf --$TEAM_WEG_ZURUF für die ganze Sitzung, aber ohne Programm: $fehlt ist leer (Kit-BL-354, Welle S3). Kein Schritt gestartet." >&2
    echo "  Eintragen in team.config.* — oder nur einen Schritt starten: ./halbautomatik.sh --$TEAM_WEG_ZURUF <rolle>." >&2
    exit 2
}

# --- Einzelschritt-Modus (nicht-interaktiv) ----------------------------------
if [ -n "$SCHRITT" ]; then
    case "$SCHRITT" in
        # shellcheck disable=SC2086 # $ZURUF ist leer oder genau ein Wort
        status) ./team-status.sh $ZURUF; exit 0 ;;
        next)   naechster_schritt; exit 0 ;;
        ralph|harry|marv|frank|axel)
            team_lock halbautomatik || exit 1
            schritt_ausfuehren "$SCHRITT"; rc=$?
            deute_exit "$SCHRITT" "$rc"
            exit "$rc" ;;
        *) echo "$AUFRUF" >&2; exit 2 ;;
    esac
fi

# --- Interaktiver Modus ------------------------------------------------------
if [ ! -t 0 ]; then
    echo "halbautomatik.sh ohne Terminal aufgerufen — hier ist der empfohlene nächste Schritt:"
    echo "  $(naechster_schritt)"
    echo "Für einen konkreten Schritt: ./halbautomatik.sh ${ZURUF:+$ZURUF }<ralph|harry|marv|frank|axel>"
    exit 0
fi

zuruf_programme_pruefen
team_lock halbautomatik || exit 1
echo "═══ T.E.A.M. Halbautomatik — Schritt für Schritt ═══"
echo "Du entscheidest jeden Schritt. [Enter]=Empfehlung · [q]=Schluss · [?]=Hilfe"
[ -n "$ZURUF" ] && echo "Zuruf für diese Sitzung: $ZURUF — jeder Schritt läuft $(team_weg_wort "$TEAM_WEG_ZURUF") (Kit-BL-354, Welle S3)."

while true; do
    empfohlen="$(naechster_schritt)"
    echo
    echo "──────────────────────────────────────────────"
    echo "  Empfohlener nächster Schritt: ${empfohlen}"
    if [ "$empfohlen" = "fertig" ]; then
        echo "  (Kaskade gebaut, Red Team durch, Beutebuch abgearbeitet.)"
    fi
    printf "  [Enter]=%s  [r]alph [h]arry [m]arv [f]rank [a]xel  [s]tatus  [q]uit > " "$empfohlen"
    read -r taste || { echo; break; }

    case "$taste" in
        "")  [ "$empfohlen" = "fertig" ] && { echo "  Nichts zu tun — nutze [q] zum Beenden."; continue; }
             [ "$empfohlen" = "ralph" ] && deckel_dialog_ralph
             schritt_ausfuehren "$empfohlen"; deute_exit "$empfohlen" "$?" ;;
        r|ralph) deckel_dialog_ralph; schritt_ausfuehren ralph; deute_exit ralph "$?" ;;
        h|harry) schritt_ausfuehren harry; deute_exit harry "$?" ;;
        m|marv)  schritt_ausfuehren marv;  deute_exit marv  "$?" ;;
        f|frank) schritt_ausfuehren frank; deute_exit frank "$?" ;;
        a|axel)  schritt_ausfuehren axel;  deute_exit axel  "$?" ;;
        # shellcheck disable=SC2086
        s|status) ./team-status.sh $ZURUF ;;
        q|quit|exit) echo "  Halbautomatik beendet. Der Rest wartet geduldig."; break ;;
        \?|h\?|help)
            echo "  Enter=empfohlenen Schritt · r/h/m/f/a=bestimmte Rolle erzwingen"
            echo "  s=Status-Dashboard · q=beenden. Ein Tastendruck = ein Schritt." ;;
        *) echo "  Unbekannt: '$taste' — [?] für Hilfe." ;;
    esac
done
