#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: axel.ps1
# axel.sh — Axel Foley, Read-Only Forensiker, automatisch gerufen.
# Nimmt EINEN Fall mit Status 'an Axel übergeben', erstellt eine Ermittlungsakte
# unter plans/ermittlungsakten/ (Root-Cause + Fix-Plan) und gibt an Frank zurück
# (Status → 'Fix-Plan liegt vor'). Ein Fall pro Aufruf.
#
# Read-Only wie das Red Team: darf NUR plans/ schreiben (Guard Linie 3).
# Axel denkt, Frank tippt. Startet NIE von selbst im Dauer-Loop — nur ein Fall.
#
# Modell: TEAM_MODEL_STRONG (Default opus; 'fable'/'claude-fable-5-2' möglich).
# Stakeholder-Entscheid 2026-07-10: Auth auch bei Axel Abo-first + API-Fallback.
# Exit: 0 = Akte erstellt · 3 = kein Axel-Fall · 1 = Fehler/Guard-Bruch
#       Lokal (TEAM_WEG_AXEL=lokal, BL-354) ermittelt das Programm aus
#       TEAM_PROGRAMM_AXEL, bei openrouter dasselbe Programm über OpenRouter
#       (Welle S3); dazu: 46 = der Fund ging an den Menschen (Status
#       'an Mensch eskaliert', auch bei Exit 7 des Programms) · 42 = das
#       Modell war nicht erreichbar · 2 = vorab abgelehnt, ein unbekanntes
#       Argument oder ein unbekannter Weg · 47 = nicht quittiert (ausserhalb
#       der Zone committet, Abnahmetests angefasst, lokal bestellt und über
#       OpenRouter gelaufen)
# Aufruf: ./axel.sh [--lokal | --openrouter | --entfernt]
#         Der Zuruf ersetzt TEAM_WEG_AXEL für diesen Lauf (BL-354, Welle S3);
#         --hilfe zeigt diesen Kopf.
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh
# BL-223: Bis 2.13.1 las dieses Skript seine Argumente NIE, und `--hilfe`
# startete einen bezahlten Rollenlauf. Seit Welle S3 (BL-354) nimmt es den
# Zuruf eines Wegs, sonst nichts.
team_zuruf_pruefen "$@"
team_weg_pruefen axel || exit 2
team_lock axel || exit 1

# Zwei-Schwellen-Modell (Stakeholder-Entscheid 2026-07-12, HM-32): Axel ist
# wie Frank ein iterierendes "Sorgenkind". Soft-Cap = nur Hinweis (die Akte bleibt
# gültig, wenn sie bereits bezahlt ist); erst der Hard-Cap bricht ab.
AXEL_BUDGET_USD="${AXEL_BUDGET_USD:-${TEAM_ROLE_BUDGET_USD}}"
AXEL_HARDCAP_USD="${AXEL_HARDCAP_USD:-${TEAM_ROLE_HARDCAP_USD}}"
LOG_DIR=".team-logs"; mkdir -p "$LOG_DIR"
WHITELIST="$TEAM_WHITELIST_AXEL"

HM="$($TEAM_BEUTEBUCH_TOOL first "an Axel übergeben")" || {
    echo "[axel] Kein Fall mit Status 'an Axel übergeben' — nichts zu tun."
    exit 3
}

# BL-354, Welle S2: Ist Axel auf `lokal` gestellt, ermittelt das Programm aus
# TEAM_PROGRAMM_AXEL statt der CLI (in `Feld H` das Verb axel der Werkbank).
# Es schreibt die Akte und den Status und committet beides selbst; liegt die
# Ursache in einem Test, schreibt es ihn neu und prueft ihn an Franks
# Versuchen — deshalb hat Axel lokal die Zone des Red Teams (Test- und
# Plan-Ordner) statt nur des Plan-Ordners. Ein Commit ausserhalb haelt an
# (47), ohne Rollback. Exit 7 des Programms heisst: an den Menschen (46).
if team_weg_ist_programm axel; then
    WEG_WORT="$(team_weg_wort "$TEAM_WEG_AXEL")"
    echo "=== Axel: Ermittlung zu $HM $WEG_WORT ($(team_weg_quelle_text axel); Programm: $TEAM_PROGRAMM_AXEL) ==="
    OUT="$(team_log_frei "$LOG_DIR/axel-${HM}-${TEAM_WEG_AXEL}-$(date +%Y%m%d-%H%M%S).json")"
    team_raw_begin
    STASH_VORHER="$(team_stash_anzahl)"
    RC=0
    team_programmrolle axel "$OUT" --hm "$HM" || RC=$?
    team_raw_pruefen axel || true
    team_stash_pruefen axel "$STASH_VORHER"
    [ "$TEAM_LAST_COST" != "0" ] && echo "Axel: $HM kostete $TEAM_LAST_COST USD (das Programm lief über OpenRouter)."
    STATUS_JETZT="$($TEAM_BEUTEBUCH_TOOL list | awk -F'\t' -v h="$HM" '$1==h{print $2}')"
    case "$RC" in
        0)
            echo "[axel] $HM $WEG_WORT ermittelt — Status: ${STATUS_JETZT:-unbekannt}."
            exit 0 ;;
        46)
            echo "[axel] $HM an den Menschen gegeben — Status: ${STATUS_JETZT:-unbekannt} (Kit-BL-372, Kit-BL-354). Die Fix-Phase nimmt den nächsten Fund." >&2
            exit 46 ;;
        1)
            echo "[axel] $HM $WEG_WORT: keine Akte — der Fall bleibt (Status: ${STATUS_JETZT:-unbekannt}). Die Antwort des Programms steht im Log: $OUT" >&2
            exit 1 ;;
        42)
            echo "[axel] Das Programm erreichte sein Modell nicht ($WEG_WORT) — Ermittlung pausiert. Der Status bleibt (Kit-BL-354)." >&2
            exit 42 ;;
        47)
            echo "[axel] $HM $WEG_WORT NICHT quittiert — Exit 47 (Kit-BL-354). Nichts zurückgerollt, kein Rückfall auf die CLI." >&2
            echo "  Der Bericht steht darüber und im Log: $OUT (die ganze Ausgabe daneben, .ausgabe)." >&2
            exit 47 ;;
        *) exit "$RC" ;;
    esac
fi

echo "=== Axel: Ermittlung zu $HM (Modell $TEAM_MODEL_STRONG, Budget $AXEL_BUDGET_USD USD) ==="
OUT="$LOG_DIR/axel-${HM}-$(date +%Y%m%d-%H%M%S).json"
# BL-303: Ohne Akten-Ordner endet `find` mit 1, und unter `pipefail` + `-e`
# starb das Skript an dieser Zuweisung — ohne ein Wort, mit Exit 1.
AX_NR="$( { find "$TEAM_ERMITTLUNGSAKTEN" -name 'AX-*.md' 2>/dev/null || true; } | wc -l | awk '{print $1+1}')"
START_HASH="$(git rev-parse HEAD)"

# BL-52: derselbe Prüfumfang wie beim Red Team — was Harry und Marv angreifen
# dürfen, muss Axel lesen dürfen und trotzdem tabu bleiben.
AXEL_TABU="${TEAM_PRODUKTIVCODE}**"
[ -n "${TEAM_WEITERER_CODE:-}" ] && AXEL_TABU="${TEAM_PRODUKTIVCODE}** und ${TEAM_WEITERER_CODE}"

# BL-51: Der Plan-Ordner ist Axels EINZIGE Schreibzone; in einer gewachsenen
# Codebasis liegt dort fremdes Eigentum, auf das der Guard nicht anschlägt.
# BL-352 (3): Die Liste ist TEAM_PLAN_ORDNER_FREMD (lib.sh) — der
# TEAM_PLAN_ORDNER_BESTAND und, wenn ein Programm baut, die Abnahmetests
# jeder Stufe (*/stufe-*/*).
AXEL_ABNAHME=""
# Welle S3: Was im Plan-Ordner fremd ist, sagt die abgeleitete Liste — baut
# ein Programm (lokal oder ueber OpenRouter), stehen die Abnahmetests darin.
if case " ${TEAM_PLAN_ORDNER_FREMD:-} " in *" */stufe-*/* "*) true ;; *) false ;; esac; then
    AXEL_ABNAHME="
Dazu gehören die Abnahmetests jeder Stufe (*/stufe-*/*): Gegen sie quittiert der
Loop eine lokal gebaute Stufe (Kit-BL-352)."
fi
AXEL_BESTAND=""
if [ -n "${TEAM_PLAN_ORDNER_FREMD:-}" ]; then
    AXEL_BESTAND="
BESTAND — NICHT DEIN EIGENTUM: In ${TEAM_PLAN_ORDNER} liegen fremde Dateien
(${TEAM_PLAN_ORDNER_FREMD}).${AXEL_ABNAHME} Du legst dort NUR NEUE Dateien an
und änderst oder löschst nichts, was du nicht selbst angelegt hast — auch nicht,
was in dieser Aufzählung fehlt. Der Guard lässt dich hier gewähren.
"
fi

PROMPT="$(team_briefing axel)

Knacke den Fall $HM aus ${TEAM_BEUTEBUCH}, an dem Frank gescheitert ist.

EISERNE REGEL: Read-only. Du änderst NUR ${TEAM_PLAN_ORDNER} — NIEMALS ${AXEL_TABU}. Du fixst NICHTS
und committest NICHT. Du lieferst eine Ermittlungsakte, Frank setzt sie um.
${AXEL_BESTAND}

Lege ${TEAM_ERMITTLUNGSAKTEN}/AX-${AX_NR}.md an:
# AX-${AX_NR} — <Titel> (Bezug: $HM)
## Root-Cause
<tiefe Ursachenanalyse — warum tritt der Fehler wirklich auf>
## Warum Franks Versuche scheiterten
<konkret — kam der Fall ohne einen Versuch zu dir, steht genau das hier>
## Schrittweiser Fix-Plan
1. … 2. … (so präzise, dass Frank es 1:1 umsetzen kann)

Setze danach den Status zurück an Frank:
$TEAM_BEUTEBUCH_TOOL set $HM 'Fix-Plan liegt vor'

Stehen Akte und Status, beende mit exakt: <promise>AXEL_CASE_COMPLETE</promise>
Sonst gib das Promise nicht aus und beschreibe, was fehlt."

ALLOWED_TOOLS="$(team_allowed_tools axel)"
team_guard_begin
RC=0
team_claude axel "$TEAM_MODEL_STRONG" "$OUT" "$PROMPT" \
    --permission-mode default \
    --allowedTools "$ALLOWED_TOOLS" \
    || RC=$?

# Linie 3: harte Durchsetzung der Read-Only-Grenze (chirurgisch). Läuft AUF
# JEDEM Pfad — auch 42-Pause und generischer Fehler (HM-18/HM-23): team_claude
# ist kein atomarer Vorgang, Teil-Session-Seiteneffekte können bereits VOR
# einem Abbruch im Arbeitsverzeichnis liegen und müssen auch dann zurückgesetzt werden.
# BL-16 Ebene 2: Der Übergriff wird hier NICHT mehr sofort in einen Fehlschlag
# übersetzt — das Urteil fällt unten, wenn feststeht, ob die Ermittlung geliefert
# wurde. Zurückgerollt und gemeldet hat team_guard_verify bereits.
GUARD_UEBERGRIFF=0
if ! team_guard_verify axel "$WHITELIST"; then
    GUARD_UEBERGRIFF=1
fi

if [ "$RC" -eq 42 ]; then
    # HM-27: der Guard oben resettet nur Pfade AUSSERHALB der Whitelist — eine
    # bereits geschriebene, aber nie committete Ermittlungsakte/ein bereits
    # ausgeführter Statuswechsel INNERHALB plans/ blieben sonst als impliziter,
    # nie verifizierter Fortschritt liegen. Analog zum Exit-42-Pfad in
    # frank.sh vor dem exit 42 verwerfen. (Der Zeiger stand bis BL-114 als
    # "frank.sh (Zeile 68)" hier und zeigte längst ins Leere — eine
    # Zeilennummer in einem Kommentar altert bei jeder Einfügung darüber,
    # ein Name nicht. Dieselbe Bauart wie BL-50.)
    echo "[axel] $(team_pause_grund) — Ermittlung pausiert. Halbfertige ${TEAM_PLAN_ORDNER}-Seiteneffekte werden verworfen." >&2
    # BL-114: Der `git clean` war schon auf den Plan-Ordner eingeschränkt —
    # das `git reset --hard` daneben aber nicht, und es verwirft jede
    # uncommittete Änderung an getrackten Dateien im ganzen Baum. Beides
    # erledigt jetzt derselbe chirurgische Weg wie im Guard.
    team_rollback_rolle axel "$START_HASH" - || true
    exit 42
elif [ "$RC" -ne 0 ]; then
    echo "[axel] Aufruf fehlgeschlagen." >&2
    exit 1
fi

echo "Axel: $HM kostete $TEAM_LAST_COST USD."
# Zwei-Schwellen-Prüfung (mit hard-limit): RC 2 = Soft-Cap überschritten (nur
# Hinweis, die Akte bleibt gültig und wird normal auf ihr Promise geprüft),
# RC 3 = Hard-Cap überschritten (echter Ausreißer → Abbruch). Der Guard (Linie 3)
# lief bereits oben auf JEDEM Pfad (HM-23), daher hier nur die RC-Auswertung.
BUDGET_RC=0
team_budget_check "$TEAM_LAST_COST" "$AXEL_BUDGET_USD" "Axel $HM" "$AXEL_HARDCAP_USD" || BUDGET_RC=$?
if [ "$BUDGET_RC" -eq 2 ]; then
    echo "[axel] Soft-Cap überschritten ($TEAM_LAST_COST USD ≥ $AXEL_BUDGET_USD USD) — kein Abbruch, Akte wird normal geprüft (Hard-Cap $AXEL_HARDCAP_USD USD)." >&2
elif [ "$BUDGET_RC" -ge 3 ]; then
    echo "[axel] HARD-Cap gesprengt ($TEAM_LAST_COST USD ≥ $AXEL_HARDCAP_USD USD) — Abbruch." >&2
    exit 1
fi

if ! team_promise_in "$TEAM_LAST_OUT" "AXEL_CASE_COMPLETE"; then
    echo "[axel] Kein Akten-Promise — Log prüfen: $TEAM_LAST_OUT" >&2
    exit 1
fi

# BL-16 Ebene 2: Das Ergebnis der Rolle ist die Akte UND der Statuswechsel.
# Liegen beide vor, zählt die Runde auch dann, wenn der Guard einen Übergriff
# kassieren musste — die Ermittlung ist geleistet.
AKTE="${TEAM_ERMITTLUNGSAKTEN}/AX-${AX_NR}.md"
STATUS_JETZT="$($TEAM_BEUTEBUCH_TOOL list | awk -F'\t' -v h="$HM" '$1==h{print $2}')"
ERGEBNIS=0
if [ -f "$AKTE" ] && [ "$STATUS_JETZT" = "Fix-Plan liegt vor" ]; then
    ERGEBNIS=1
fi
URTEIL=0
team_guard_urteil axel "$GUARD_UEBERGRIFF" "$ERGEBNIS" || URTEIL=1
# BL-303: Das Urteil entscheidet nur ueber einen UEBERGRIFF — ohne einen liess
# es jede Runde zaehlen, auch eine ohne Akte. Dann stand unten "Ermittlungsakte
# erstellt", der Fall blieb bei Axel, und die Schleife rief ihn erneut, bezahlt.
# Exit 0 heisst "Akte erstellt", also wird das hier auch geprueft.
if [ "$URTEIL" -ne 0 ] || [ "$ERGEBNIS" -eq 0 ]; then
    [ "$URTEIL" -eq 0 ] && echo "[axel] KEINE Ermittlung geliefert — Akte oder Statuswechsel fehlt (Kit-BL-303)." >&2
    echo "[axel] Akte vorhanden: $([ -f "$AKTE" ] && echo ja || echo nein) · Status $HM: ${STATUS_JETZT:-unbekannt}" >&2
    # BL-292, sinngemaess: Hat die CLI das Schreiben IM erlaubten Bereich
    # abgelehnt, steht die Ermittlung womoeglich vollstaendig im result des Logs
    # — des letzten Aufrufs (TEAM_LAST_OUT), nicht des gescheiterten davor.
    VERWEIGERT="$($TEAM_KOSTEN_TOOL verweigert "$TEAM_LAST_OUT" --ordner "$TEAM_PLAN_ORDNER" 2>/dev/null || true)"
    if [ -n "$VERWEIGERT" ]; then
        echo "[axel] Die CLI hat Schreibversuche IM erlaubten Bereich abgelehnt (Kit-BL-292):" >&2
        printf '%s\n' "$VERWEIGERT" | sed 's/^/  /' >&2
        echo "  Die Akte steht womöglich NUR im result des Logs: $TEAM_LAST_OUT" >&2
    fi
    exit 1
fi

# Akte + Status-Update deterministisch committen (Axel selbst darf nicht).
# BL-274: namentlich, was DIESER Lauf angefasst hat — nie den Ordner blanko.
if team_eigene_stagen "$TEAM_PLAN_ORDNER"; then
    git commit -q -m "docs(akte): AX-${AX_NR} zu $HM — Root-Cause + Fix-Plan für Frank"
fi
echo "[axel] Ermittlungsakte AX-${AX_NR} erstellt, $HM zurück an Frank ('Fix-Plan liegt vor')."
exit 0
