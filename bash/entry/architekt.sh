#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: architekt.ps1
# architekt.sh — der Architekt über sein Programm (Kit-BL-354, Welle S4).
# Drei Verben, je ein Lauf des Programms, das TEAM_WEG_ARCHITEKT nennt:
#   plan <auftrag>        Plan und Abnahmetests aus dem Auftrag schreiben
#                         (TEAM_PROGRAMM_PLAN mit {auftrag}); der Auftrag
#                         liegt unter plans/team-kaskade-<N>-<name>/auftrag.md.
#   aushaertung <plan>    den Plan prüfen, fehlende Abnahmetests und die
#                         Startsequenz schreiben (TEAM_PROGRAMM_AUSHAERTUNG
#                         mit {plan}).
#   abschluss [<plan>]    das Abschluss-Doc schreiben, ohne Plan den aktiven
#                         aus .ralph-plan (TEAM_PROGRAMM_ABSCHLUSS mit {plan}).
#
# Der Weg: TEAM_WEG_ARCHITEKT=entfernt (Vorgabe) ist Claude in deiner Sitzung
# — dort planst du wie im Briefing, und dieser Einstieg lehnt ab (Exit 2).
# lokal fährt das Programm mit dem lokalen Modell, openrouter dasselbe
# Programm über OpenRouter (braucht OPENROUTER_API_KEY). Kein Weg wechselt
# von selbst; ein Programm-Weg ohne Programm ist Exit 2.
#
# Die Programme committen nicht: Was sie schreiben, liest Claude oder der
# Mensch gegen und committet es. Jeden Lauf bucht der Einstieg sofort unter
# Kaskade N als Architektenzeile (lokal 0 USD; über OpenRouter `api`, Betrag
# unbekannt) — nicht committet, die Buchung der Sitzung nimmt sie mit. Frist
# und Protokoll wie bei den Rollen (TEAM_PROGRAMM_ROLLEN_FRIST,
# TEAM_PROGRAMM_PROTOKOLL). Logs unter .team-logs/architekt/.
# Exit: 0 = geschrieben, gebucht · 46 = offen, an den Menschen (Exit 7 des
#       Programms: der Plan, die Aushärtung — bis S5 etwa der Plan-Ordner in
#       TEAM_PLAN_ORDNER_BESTAND — oder die Fragen des Abschlusses) ·
#       47 = nicht quittiert (committet, außerhalb seiner Zone geschrieben,
#       eine Abnahmequelle oder den Plan geändert, kein Plan, lokal bestellt
#       und über OpenRouter gelaufen) · 42 = das Modell war nicht erreichbar ·
#       1 = ohne Ergebnis · 2 = abgelehnt (Bedienung, Weg entfernt, kein
#       Programm, vorab) · 130 = abgebrochen
# Aufruf: ./architekt.sh plan <auftrag> | aushaertung <plan> | abschluss [<plan>]
#         [--lokal | --openrouter | --entfernt]
#         Der Zuruf ersetzt TEAM_WEG_ARCHITEKT für diesen Lauf; --hilfe zeigt
#         diesen Kopf.
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh

AUFRUF="Aufruf: ./architekt.sh plan <auftrag> | aushaertung <plan> | abschluss [<plan>] [--lokal | --openrouter | --entfernt] — '--hilfe' zeigt den Dateikopf."
for arg in "$@"; do
    case "$arg" in
        --hilfe|--help|-h) team_hilfe_kopf; exit 0 ;;
    esac
done
VERB=""
ZIEL=""
for arg in "$@"; do
    team_zuruf_lesen "$arg" && continue
    case "$arg" in
        -*)
            echo "architekt.sh: unbekannte Option '$arg' — erlaubt sind --lokal, --openrouter und --entfernt (Kit-BL-354). $AUFRUF" >&2
            exit 2 ;;
    esac
    if [ -z "$VERB" ]; then
        VERB="$arg"
    elif [ -z "$ZIEL" ]; then
        ZIEL="$arg"
    else
        echo "architekt.sh: unbekanntes Argument '$arg' — ein Verb und ein Ziel. $AUFRUF" >&2
        exit 2
    fi
done
case "$VERB" in
    "")
        echo "architekt.sh: $AUFRUF" >&2
        exit 2 ;;
    plan|aushaertung|abschluss) ;;
    *)
        echo "architekt.sh: unbekanntes Verb '$VERB' — bekannt sind plan, aushaertung und abschluss. $AUFRUF" >&2
        exit 2 ;;
esac
if [ -z "$ZIEL" ]; then
    case "$VERB" in
        plan)
            echo "architekt.sh: plan braucht den Auftrag (plans/team-kaskade-<N>-<name>/auftrag.md). $AUFRUF" >&2
            exit 2 ;;
        aushaertung)
            echo "architekt.sh: aushaertung braucht den Plan (plans/team-kaskade-<N>-<name>.md). $AUFRUF" >&2
            exit 2 ;;
    esac
fi

team_weg_zurufen
team_weg_pruefen architekt || exit 2
WEG="$(team_weg_der_rolle architekt)"
if ! team_weg_ist_programm architekt; then
    echo "[architekt] TEAM_WEG_ARCHITEKT='$WEG' ($(team_weg_quelle_text architekt)): Der Architekt ist Claude in deiner Sitzung — dort planst, härtest aus und schließt ab, wie im Briefing. Dieser Einstieg fährt nur sein Programm: für einen Lauf --lokal oder --openrouter zurufen, oder TEAM_WEG_ARCHITEKT in team.config.sh setzen (Kit-BL-354). Kein Lauf gestartet." >&2
    exit 2
fi
BEFEHL_VAR="TEAM_PROGRAMM_$(printf '%s' "$VERB" | tr '[:lower:]' '[:upper:]')"
if [ -z "${!BEFEHL_VAR:-}" ]; then
    PLATZ="{plan}"
    [ "$VERB" = "plan" ] && PLATZ="{auftrag}"
    echo "[architekt] TEAM_WEG_ARCHITEKT='$WEG' ($(team_weg_quelle_text architekt)), aber $BEFEHL_VAR ist leer — der Architekt wüsste nicht, welches Programm er ruft (Kit-BL-354). Eintragen in team.config.sh, mit $PLATZ darin; kein Weg wechselt von selbst. Kein Lauf gestartet." >&2
    exit 2
fi
if [ -z "$ZIEL" ]; then
    # abschluss ohne Plan: der aktive.
    [ -f .ralph-plan ] && ZIEL="$(head -n 1 .ralph-plan | tr -d '\r')"
    ZIEL="${ZIEL#"${ZIEL%%[![:space:]]*}"}"
    ZIEL="${ZIEL%"${ZIEL##*[![:space:]]}"}"
    if [ -z "$ZIEL" ]; then
        echo "architekt.sh: abschluss ohne Plan nimmt den aktiven aus .ralph-plan — der fehlt oder ist leer. Den Plan nennen: ./architekt.sh abschluss plans/team-kaskade-<N>-<name>.md" >&2
        exit 2
    fi
fi

team_lock architekt || exit 1
LOG_DIR=".team-logs/architekt"; mkdir -p "$LOG_DIR"
OUT="$(team_log_frei "$LOG_DIR/architekt-${VERB}-${WEG}-$(date +%Y%m%d-%H%M%S).json")"
WEG_WORT="$(team_weg_wort "$WEG")"
echo "=== Architekt: $VERB $ZIEL $WEG_WORT ($(team_weg_quelle_text architekt); Programm: ${!BEFEHL_VAR}) ==="
OPTION="--plan"
[ "$VERB" = "plan" ] && OPTION="--auftrag"
RC=0
team_programmarchitekt "$VERB" "$OUT" "$OPTION" "$ZIEL" || RC=$?
case "$RC" in
    0) exit 0 ;;
    46)
        echo "[architekt] $VERB ist offen — an den Menschen (Exit 46). Die Meldung des Programms steht darüber; das Log: $OUT" >&2
        exit 46 ;;
    47)
        echo "[architekt] $VERB $WEG_WORT NICHT quittiert — Exit 47 (Kit-BL-354). Nichts zurückgerollt, der Mensch entscheidet; der Bericht steht darüber und im Log: $OUT (die ganze Ausgabe daneben, .ausgabe)." >&2
        exit 47 ;;
    42)
        echo "[architekt] Das Programm erreichte sein Modell nicht ($WEG_WORT) — nichts zurückgerollt (Kit-BL-354)." >&2
        exit 42 ;;
    1)
        echo "[architekt] $VERB $WEG_WORT ohne Ergebnis (Exit 1). Die Antwort des Programms steht im Log: $OUT (die ganze Ausgabe daneben, .ausgabe)." >&2
        exit 1 ;;
    *) exit "$RC" ;;
esac
