#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: ralph.ps1
# ralph.sh — der headless Bau-Loop (Rolle "Ralph", siehe CLAUDE.md).
# Arbeitet den aktiven Kaskaden-Plan Stufe für Stufe ab, ein Commit pro Stufe.
#
# Aufruf:   ./ralph.sh            (oder über ./vollautomatik.sh als Phase 1)
#           ./ralph.sh --lokal | --openrouter | --entfernt
#                         der Weg für DIESEN Lauf, statt TEAM_WEG_RALPH
#                         (BL-354, Welle S3): lokal und openrouter bauen mit
#                         dem Programm aus TEAM_PROGRAMM_BAU — openrouter
#                         dasselbe Programm über OpenRouter —, entfernt über
#                         die Agenten-CLI. Kein Weg wechselt von selbst
#           ./ralph.sh --hilfe    (diesen Kopf ausgeben; auch --help, -h)
# Env:      RALPH_BUDGET_USD  Budget pro Stufe (Default TEAM_ROLE_BUDGET_USD=20,
#                             sofortiger Hard-Cap — Ralph committet als letzten
#                             Schritt und hat danach ohnehin Feierabend, ein
#                             gesprengtes Budget stoppt VOR dem State-Weiterschalten)
#           TEAM_MODEL_LOOP   Modell (Default sonnet)
#           AUTH_MODE         api|abo (siehe team/lib.sh)
#           TEAM_WEG_RALPH    entfernt (die Agenten-CLI, Default), lokal:
#                             je Stufe das Programm aus TEAM_PROGRAMM_BAU
#                             (BL-352), oder openrouter: dasselbe Programm
#                             über OpenRouter (siehe team.config.sh)
# Exit:     0 = Kaskade fertig/Cap erreicht · 1 = Fehler
#           2 = kein Aufruf: Der aktive Plan liegt nicht im Git oder weicht vom
#               letzten Commit ab (BL-333) — committen, dann erneut starten;
#               ebenso ein unbekanntes Argument, zwei verschiedene Zurufe,
#               ein unbekannter Weg, `lokal` oder `openrouter` ohne Programm
#               oder eine Programm-Stufe, die vorab abgelehnt ist (BL-352)
#           42 = Session-Limit oder Abo-Anmeldung abgelaufen — Stufe pausiert (kein Fehler, State steht),
#                siehe team_claude()/CLAUDE.md „Loop-Mechanik & Auth" — oder ein
#                abgebrochener Rollenaufruf hat Arbeit liegen lassen (BL-326):
#                sichten (committen oder verwerfen), dann erneut starten
#           43 = Stufe fertig, Quittung fehlt (BL-41): Das Log meldet Erfolg,
#                das Promise fehlt. Arbeit meist FERTIG — nicht neu bauen,
#                sondern prüfen und von Hand quittieren (Meldung nennt den Weg)
#           45 = Stufe gebaut und quittiert, aber Steuerzeichen im Ergebnis
#                (BL-327): State steht schon auf der nächsten Stufe — nicht neu
#                bauen, die genannten Stellen reparieren und committen
#           47 = lokale Stufe nicht quittiert (BL-352): Das Programm endete
#                nicht mit Exit 0 und einem Commit, hat die Abnahmetests
#                verändert oder lief lokal bestellt über OpenRouter (Welle
#                S3). State steht, nichts zurückgerollt, kein Rückfall — der
#                Mensch entscheidet nach dem Bericht des Programms (im Log
#                und darüber); für einen Lauf über OpenRouter: --openrouter
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh
# BL-223: Bis 2.13.1 las dieses Skript seine Argumente NIE, und `--hilfe`
# startete einen bezahlten Rollenlauf. Seit Welle S3 (BL-354) nimmt es genau
# eines: den Zuruf eines Wegs fuer diesen Lauf. Alles andere endet mit 2.
team_zuruf_pruefen "$@"
team_lock ralph

# PLAN_DATEI: der aktive, ausgehärtete Kaskaden-Plan. Zeigt der Stakeholder
# per Zeiger-Datei .ralph-plan (eine Zeile, Pfad) auf den jeweils freigegebenen
# Plan — Umschalten auf die nächste Kaskade ist damit ein Einzeiler:
#   echo plans/team-kaskade-N-….md > .ralph-plan
PLAN_ZEIGER=".ralph-plan"
# Starterkit-Fix: `head` auf eine fehlende Datei liefert RC!=0 und riss unter
# `set -e -o pipefail` den ganzen Loop weg, BEVOR die Fehlermeldung unten kam —
# ein blanker Exit 1 ohne jeden Hinweis. Im Feldprojekt existierte .ralph-plan
# seit Kaskade 1, deshalb fiel das nie auf; in einem frischen Projekt ist die
# fehlende Datei der NORMALFALL beim allerersten Start.
PLAN_DATEI="$( { head -n1 "$PLAN_ZEIGER" 2>/dev/null || true; } | tr -d '[:space:]')"
if [ -z "$PLAN_DATEI" ] || [ ! -f "$PLAN_DATEI" ]; then
    echo "FEHLER: Kein aktiver Plan gesetzt: echo ${TEAM_PLAN_ORDNER}… > $PLAN_ZEIGER" >&2
    exit 1
fi

# RALPH_CAP: höchste freigegebene Stufe. Steht als 'RALPH_CAP=<zahl>'-Zeile im
# Kopf des aktiven Plans (Setzt DER ARCHITEKT bei der Aushärtung der jeweils
# nächsten Kaskade) — einzige Quelle, keine Doppelpflege in diesem Skript.
#
# BL-151: Hier stand die Zeile ein zweites Mal, als eigene grep|head|cut-Kette.
# Die Doppelpflege war der eigentliche Fehler: team_ralph_cap hatte mit BL-111
# die Schutzform `{ … || true; }` bekommen, die Kopie hier nicht — und ohne sie
# riss ein leerer grep (Plan OHNE RALPH_CAP-Zeile, der Normalfall beim ersten
# Aushärten) unter `set -euo pipefail` den Loop weg, BEVOR die Fehlermeldung
# darunter lief. Der Mensch sah nur "Ralph endete mit Fehler (1)"; die
# Diagnose, die dieses Skript kennt, wurde nie ausgegeben. ralph.ps1 hat den
# Fehler nie gehabt — die pwsh-Bahn ruft die Lib-Funktion auf. Ab jetzt beide.
RALPH_CAP="$(team_ralph_cap "$PLAN_DATEI")"
if [ -z "$RALPH_CAP" ] || ! [ "$RALPH_CAP" -eq "$RALPH_CAP" ] 2>/dev/null; then
    echo "FEHLER: Keine gültige RALPH_CAP=-Zeile in $PLAN_DATEI." >&2
    exit 1
fi

# BL-326: Hat ein abgebrochener Rollenaufruf Arbeit liegen lassen, haelt der
# Lauf hier an, statt dass diese Stufe sie ungeprueft uebernimmt. Fuer den
# Einzel- und den Halbautomatik-Start; unter der Vollautomatik hat deren
# Startpruefung den Stub schon gesichtet. Bewusst nur dieser eine Aufruf: Die
# gemeinsame Startpruefung (BL-330, BL-333, BL-336) setzt ihre Ralph-Anteile
# dahinter.
team_wiederanlauf_pruefen || exit 42

# BL-333: Der Plan muss im Git liegen und dem HEAD gleichen, BEVOR gebaut
# wird. Im Feld baute Ralph acht Stufen auf einem ungetrackten Plan; der
# Beginn einer Kaskade ist der Add-Commit ihres Plans (kaskade_beginn), und
# ein erst im Closeout committeter Plan liess jedes Log des Laufs aelter als
# die Kaskade aussehen — nach dem Lauf nicht mehr heilbar. Das Werkzeug ist
# dasselbe wie in der Startpruefung der Vollautomatik.
RC_PLAN=0
team_startpruefung plan >&2 || RC_PLAN=$?
[ "$RC_PLAN" -eq 2 ] && exit 2

# BL-333 (2): einmal vor der Stufenschleife, was ausser Ralphs Arbeit im Baum
# liegt — Ralph hat keinen Guard, und die Warnung kam im Feld erst bei Harry.
team_guard_warnung "$(team_schmutzige_pfade)"

# Sofortiger Hard-Cap beim zentralen Soft-Cap-Wert (kein Soft-Fenster für Ralph):
# team_budget_check wird OHNE hard-limit aufgerufen, ein überschrittenes Limit
# liefert RC 2 und stoppt den Lauf VOR dem State-Weiterschalten (kein Rollback,
# der Commit der Stufe bleibt — der Mensch schaltet manuell weiter).
RALPH_BUDGET_USD="${RALPH_BUDGET_USD:-${TEAM_ROLE_BUDGET_USD}}"
STATE_FILE=".ralph-state"
# BL-255 (c): Welche Stufen planmaessig ausgelassen wurden. Eine Zeile je
# Stufe, angehaengt — der Abschlussbericht liest sie, und ohne sie koennte er
# den Unterschied zwischen "4 gebaut" und "4 gebaut, 1 ausgelassen" nicht
# kennen.
UEBERSPRUNGEN_DATEI=".ralph-uebersprungen"

# team_uebersprungen_zusatz: der Zusatz fuer die Feierabend-Zeile, oder leer.
# Doppelte Nummern faellt heraus — ein wiederholter Lauf derselben Stufe soll
# sie nicht zweimal zaehlen.
team_uebersprungen_zusatz() {
    [ -s "$UEBERSPRUNGEN_DATEI" ] || return 0
    local nummern
    nummern="$(sort -n -u "$UEBERSPRUNGEN_DATEI" | tr '\n' ' ' | sed 's/ $//; s/ /, /g')"
    [ -n "$nummern" ] || return 0
    printf ' Planmäßig übersprungen: Stufe %s (Kit-BL-255) — der vierte Ausgang wurde dafür NICHT gemeldet.' "$nummern"
}

# BL-327: stufe_steuerzeichen_halt <stufe> <naechste> — gerufen, NACHDEM der
# Zustand weitergeschaltet ist. Traegt der Commit der Stufe ein Steuerzeichen
# (ein Backslash-Escape, das auf dem Weg in die Datei zum Byte wurde), haelt
# der Loop mit Exit 45 an.
#
# Warum ERST weiterschalten: Die Stufe ist gebaut, committet und quittiert;
# repariert wird mit zwei Bytes. Ein stehengebliebener Zustand liesse den
# Neustart dieselbe Stufe ein zweites Mal bauen und bezahlen — der teure Weg,
# vor dem BL-41 und BL-61 warnen. Warum ANHALTEN statt nur melden: Die
# naechste Stufe baute auf einer Zusicherung, die nie rot werden kann, und
# der Lauf meldete sich am Ende als fertig (BL-341). Ein eigener Ausgang
# statt Exit 1, weil "endete mit Fehler" im Feld zum Neubau statt zum
# Nachsehen gefuehrt hat (BL-41).
stufe_steuerzeichen_halt() {
    # BL-369: Steht der Eintrag der Stufe im [Unreleased]-Block? Ein Hinweis,
    # kein Halt — vor der Steuerzeichen-Pruefung, damit ein Exit 45 ihn nicht
    # verschluckt. Entscheid des Owners: je Stufe ein Eintrag.
    team_changelog_pruefen ralph "$HEAD_VORHER" --verlangt
    team_steuerzeichen_pruefen ralph "$HEAD_VORHER" && return 0
    echo "Ralph: Stufe $1 ist gebaut und quittiert ($STATE_FILE steht auf $2), aber ihr Ergebnis trägt Steuerzeichen (siehe oben) — Exit 45 (Kit-BL-327)." >&2
    echo "  NICHT neu bauen: die genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann erneut starten." >&2
    exit 45
}
LOG_DIR=".ralph-logs"
mkdir -p "$LOG_DIR"

while true; do
    # BL-151: Schutzform wie oben bei PLAN_ZEIGER. `head` auf ein fehlendes
    # .ralph-state liefert RC!=0 und riss den Loop unter `set -e -o pipefail`
    # weg — die Klartextmeldung darunter war damit toter Text, obwohl die
    # fehlende Datei beim allerersten Start der NORMALFALL ist.
    STUFE="$( { head -n1 "$STATE_FILE" 2>/dev/null || true; } | tr -d '[:space:]')"
    if [ -z "$STUFE" ] || ! [ "$STUFE" -eq "$STUFE" ] 2>/dev/null; then
        echo "FEHLER: $STATE_FILE enthält keine gültige Stufennummer." >&2
        exit 1
    fi
    if [ "$STUFE" -gt "$RALPH_CAP" ]; then
        # BL-255 (c): Getrennt zaehlen. Ein Lauf, der eine Stufe planmaessig
        # ausgelassen hat, ist etwas anderes als einer, der alle gebaut hat —
        # und das gehoert in den Abschluss, nicht nur ins Log der Stufe.
        echo "Ralph: Stufe $STUFE liegt über RALPH_CAP=$RALPH_CAP — Feierabend.$(team_uebersprungen_zusatz)"
        exit 0
    fi

    # BL-301: Steht die Stufe gar nicht im Plan, ist das VOR dem ersten Token
    # klar — kein Aufruf, keine Kosten, und vor allem kein Rat, eine nie
    # gebaute Stufe zu quittieren. Ein Plan ohne `## Stufe N`-Bloecke wird
    # nicht beurteilt (team_plan_stufen liefert dann nichts).
    PLAN_STUFEN="$(team_plan_stufen "$PLAN_DATEI")"
    if [ -n "$PLAN_STUFEN" ] && ! printf '%s\n' "$PLAN_STUFEN" | grep -qx "$STUFE"; then
        echo "Ralph: Stufe $STUFE steht nicht in $PLAN_DATEI — der Plan definiert die Stufen $(printf '%s\n' "$PLAN_STUFEN" | head -n1)–$(printf '%s\n' "$PLAN_STUFEN" | tail -n1) (Kit-BL-301)." >&2
        echo "  Kein Aufruf, keine Kosten. Meist zeigt $STATE_FILE nach einem Closeout oder Planwechsel auf eine alte Nummer — oder $PLAN_ZEIGER auf den falschen Plan." >&2
        echo "  NICHT einfach eins weiterzählen: $STATE_FILE auf die erste noch nicht gebaute Stufe DIESES Plans setzen." >&2
        exit 1
    fi

    # BL-283: In der ersten Kaskade traegt Stufe 1 den Smoke-Test in
    # team.config.sh ein — die Bibliothek ist aber nur einmal geladen. Ohne
    # das Auffrischen bauten die Stufen 2…N ohne Sicherheitsnetz.
    team_smoke_auffrischen

    # Welle S3: Die Kopfzeile nennt den Weg und woher er kommt, sobald er
    # nicht der gewohnte ist (die CLI aus der Konfiguration, BL-14).
    WEG_HERKUNFT="$(team_weg_quelle_text ralph)"
    if team_weg_ist_programm ralph; then
        echo "=== Ralph: Stufe $STUFE $(team_weg_wort "$TEAM_WEG_RALPH") ($WEG_HERKUNFT; Plan: $PLAN_DATEI, Programm: $TEAM_PROGRAMM_BAU) ==="
    elif [ "$WEG_HERKUNFT" != "Konfiguration" ]; then
        echo "=== Ralph: Stufe $STUFE über die Agenten-CLI ($WEG_HERKUNFT; Plan: $PLAN_DATEI, Budget: $RALPH_BUDGET_USD USD) ==="
    else
        echo "=== Ralph: Stufe $STUFE (Plan: $PLAN_DATEI, Budget: $RALPH_BUDGET_USD USD) ==="
    fi
    # BL-274: Der Startschnappschuss der Stufe — der Auffangpfad unten staged
    # nur, was sich seither geaendert hat, nicht was schon schmutzig war.
    team_stufen_schnappschuss
    OUT="$LOG_DIR/stufe-$STUFE-$(date +%Y%m%d-%H%M%S).json"

    # BL-352, BL-354 Ebene 1: Ist der Bau auf `lokal` gestellt, baut je Stufe
    # das Programm aus TEAM_PROGRAMM_BAU statt der CLI (Skizze H). Exit 0 und
    # ein neuer Commit sind die Quittung, ein Promise gibt es nicht; ob das
    # Programm die Abnahmetests des Architekten unveraendert liess, prueft das
    # Werkzeug am Diff. Jeder andere Ausgang haelt an (47) — ohne Rueckfall
    # auf die CLI und ohne Rollback: Die Werkbank setzt ihren Baum nach einem
    # Fehlschlag selbst zurueck, und was sie committet hat, ist zu sichten,
    # nicht wegzuwerfen. Das Budget prueft nur ein entfernter Lauf des
    # Programms (lokal 0 USD), mit derselben Regel wie unten. Welle S3:
    # `openrouter` ist dasselbe Programm ueber OpenRouter — sein Betrag
    # zaehlt gegen den Deckel der Stufe.
    if team_weg_ist_programm ralph; then
        HEAD_VORHER="$(git rev-parse HEAD 2>/dev/null || echo '')"
        team_raw_begin
        STASH_VORHER="$(team_stash_anzahl)"
        RC=0
        team_programmstufe "$PLAN_DATEI" "$STUFE" "$OUT" || RC=$?
        team_raw_pruefen ralph || true
        team_stash_pruefen ralph "$STASH_VORHER"
        case "$RC" in
            0) ;;
            47)
                echo "Ralph: Stufe $STUFE ist $(team_weg_wort "$TEAM_WEG_RALPH") NICHT quittiert — Exit 47 (Kit-BL-352). $STATE_FILE bleibt auf $STUFE; nichts zurückgerollt, kein Rückfall." >&2
                echo "  Der Bericht des Programms steht darüber und im Log: $OUT (die ganze Ausgabe daneben, .ausgabe)." >&2
                # Welle S3 (Entscheid des Owners 2026-12-06): Der Ausweg ist
                # OpenRouter, ausdruecklich zugerufen — nicht die CLI.
                if grep -q '"exit": 4, "frist_s"' "$OUT" 2>/dev/null; then
                    # Kit-BL-697: Das Modell war nicht zu erreichen; an der Stufe liegt es nicht.
                    echo "  Weiter: Das Modell war nicht zu erreichen, an der Stufe liegt es nicht. LM Studio prüfen (über OpenRouter: die Verbindung), dann denselben Befehl noch einmal starten (Kit-BL-697)." >&2
                elif [ "$TEAM_WEG_RALPH" = "openrouter" ]; then
                    echo "  Weiter: den Bericht lesen, dann die Stufe von Hand bauen, lokal erneut starten (./ralph.sh --lokal) oder nach einer Planänderung erneut starten." >&2
                else
                    echo "  Weiter: den Bericht lesen, dann die Stufe von Hand bauen, für einen Lauf über OpenRouter bauen lassen (./ralph.sh --openrouter) oder nach einer Planänderung erneut starten." >&2
                fi
                exit 47 ;;
            2|130) exit "$RC" ;;
            *) exit 1 ;;
        esac
        if [ "$TEAM_LAST_COST" != "0" ]; then
            echo "Ralph: Stufe $STUFE hat $TEAM_LAST_COST USD gekostet (das Programm baute über OpenRouter)."
            RC=0
            team_budget_check "$TEAM_LAST_COST" "$RALPH_BUDGET_USD" "Ralph Stufe $STUFE" || RC=$?
            # Gesprengter Cap: Stopp VOR dem Weiterschalten, der Commit bleibt.
            if [ "$RC" -ge 2 ]; then
                exit 1
            fi
        fi
        NEXT=$((STUFE + 1))
        echo "$NEXT" > "$STATE_FILE"
        team_programm_changelog ralph "$OUT"
        stufe_steuerzeichen_halt "$STUFE" "$NEXT"
        echo "Ralph: Stufe $STUFE $(team_weg_wort "$TEAM_WEG_RALPH") gebaut und quittiert — weiter mit $NEXT."
        continue
    fi

    PROMPT="$(team_briefing ralph)

Aufgabe: Setze AUSSCHLIESSLICH Stufe $STUFE aus $PLAN_DATEI um.

Regeln:
1. Lies vor Beginn den [Unreleased]-Block in ${TEAM_CHANGELOG} — dort gelistete
   Fixes NICHT erneut bauen. Trage deine Stufe dort unter '### Added' ein
   (Was+Warum), im Commit der Stufe — nie unter einer Versionsnummer; fehlt
   '### Added' im Block, lege sie DORT an (Kit-BL-369).
2. Keine Features aus späteren Stufen vorwegnehmen.
3. ${SMOKE_ZEILE}
4. Genau EIN Commit: '${TEAM_FEAT_PRAEFIX}(stufe$STUFE): <kurzbeschreibung>'.
   Stage dabei namentlich, was du selbst angefasst hast — nie 'git add -A' und
   keinen Ordner blanko (Kit-BL-274). Kein 'git stash': Er nimmt fremde Arbeit
   im selben Arbeitsbaum mit (Kit-BL-333).
5. NUR wenn Umsetzung + Verifikation der Stufe vollständig erfüllt sind,
   beende deine Antwort mit exakt: <promise>STUFE_${STUFE}_COMPLETE</promise>
   Andernfalls beschreibe, was fehlt, und gib das Promise NICHT aus.
6. Schreibt der Plan für DIESE Stufe eine Abbruchbedingung aus und trifft sie
   zu, ist das KEIN Fehlschlag: Trage den Befund in den [Unreleased]-Block ein,
   committe ihn mit Begründung und beende deine Antwort mit exakt
   <promise>STUFE_${STUFE}_UEBERSPRUNGEN</promise> (Kit-BL-255). Ohne Commit und
   ohne die Abbruchbedingung im Plan gilt diese Form NICHT."

    # BL-255, Riegel (b): Die zweite Quittungsform verlangt einen COMMIT mit
    # Begruendung. Gemessen wird er am Stand VOR der Stufe -- danach ist nicht
    # mehr zu unterscheiden, ob die Stufe committet hat oder jemand anders.
    HEAD_VORHER="$(git rev-parse HEAD 2>/dev/null || echo '')"
    # BL-263: Ralph hat keinen Guard — die Rohmaterial-Zone des Stakeholders
    # bekommt ihren Schnappschuss hier ausdruecklich. Der Abgleich steht VOR den
    # Ausstiegen unten, damit auch eine abgebrochene Stufe gemeldet wird.
    team_raw_begin
    STASH_VORHER="$(team_stash_anzahl)"
    RC=0
    team_claude ralph "$TEAM_MODEL_LOOP" "$OUT" "$PROMPT" \
        --permission-mode bypassPermissions || RC=$?
    team_raw_pruefen ralph || true
    team_stash_pruefen ralph "$STASH_VORHER"
    if [ "$RC" -eq 42 ]; then
        echo "Ralph: $(team_pause_grund) — Stufe $STUFE pausiert. Kein Fehler, $STATE_FILE bleibt auf $STUFE. Danach erneut starten." >&2
        exit 42
    elif [ "$RC" -ne 0 ]; then
        exit 1
    fi

    echo "Ralph: Stufe $STUFE hat $TEAM_LAST_COST USD gekostet."
    RC=0
    # Ralph: OHNE hard-limit aufrufen → sofortiger Hard-Cap. RC>=2 (Soft-Cap
    # überschritten) ist für Ralph der harte Fall: Stopp VOR dem State-
    # Weiterschalten (Commit der Stufe bleibt, kein Rollback; Mensch schaltet
    # manuell weiter, ggf. mit erhöhtem RALPH_BUDGET_USD).
    #
    # BL-60: Der EFFEKT des Caps bleibt unverändert — die MELDUNG kommt erst
    # nach der Quittungsprüfung. Vorher stieg der Cap mit `exit 1` aus, bevor
    # die BL-41-Erkennung überhaupt lief; eine Stufe, die beides tut (Cap
    # sprengen UND ohne Quittung enden), meldete sich als generischer „Fehler
    # (1)". Das ist kein Randfall: Eine lange Stufe ist teurer UND wartet eher
    # auf einen Hintergrund-Smoke-Test — die Verdeckung trifft bevorzugt die
    # teuren Stufen, bei denen ein unnötiger Neubau am meisten kostet. Im Feld
    # (K35) trat BL-41 dreimal in einer Kaskade auf; zweimal griff die
    # Erkennung vorbildlich, beim dritten Mal (11,09 USD) verdeckte sie der Cap.
    team_budget_check "$TEAM_LAST_COST" "$RALPH_BUDGET_USD" "Ralph Stufe $STUFE" || RC=$?
    CAP_GESPRENGT=0
    [ "$RC" -ge 2 ] && CAP_GESPRENGT=1
    # RC=1 (Warnschwelle): weitermachen ist erlaubt, die Meldung steht im Log.

    if team_promise_in "$TEAM_LAST_OUT" "STUFE_${STUFE}_COMPLETE"; then
        # Quittung liegt vor: Beim gesprengten Cap bleibt es beim heutigen
        # Verhalten — Stopp OHNE Weiterschalten, der Commit der Stufe bleibt.
        if [ "$CAP_GESPRENGT" -eq 1 ]; then
            exit 1
        fi
        NEXT=$((STUFE + 1))
        echo "$NEXT" > "$STATE_FILE"
        stufe_steuerzeichen_halt "$STUFE" "$NEXT"
        echo "Ralph: Promise erhalten — Stufe $STUFE abgeschlossen, weiter mit $NEXT."
    elif team_promise_in "$TEAM_LAST_OUT" "STUFE_${STUFE}_UEBERSPRUNGEN"; then
        # BL-255: Die zweite Quittungsform. Sie schaltet den Zustand weiter wie
        # die erste, druckt aber einen eigenen, RUHIGEN Abschlusstext statt
        # Pruefkatalog und Warnung — eine planmaessig abgebrochene Stufe ist
        # ein geordneter Ausgang und darf nicht aussehen wie der vierte.
        #
        # Damit sie kein Schlupfloch wird, gelten beide Riegel:
        #   (a) der Plan schreibt die Abbruchbedingung fuer DIESE Stufe aus,
        #   (b) die Stufe hat committet und laesst nichts Uncommittetes liegen.
        # Faellt einer davon, bleibt es beim alten Weg — der Mensch entscheidet.
        if [ "$CAP_GESPRENGT" -eq 1 ]; then
            exit 1
        fi
        HEAD_NACHHER="$(git rev-parse HEAD 2>/dev/null || echo '')"
        if ! team_plan_erlaubt_uebersprung "$STUFE"; then
            echo "Ralph: Stufe $STUFE meldet <promise>STUFE_${STUFE}_UEBERSPRUNGEN</promise>, aber $PLAN_DATEI schreibt für diese Stufe KEINE Abbruchbedingung aus (Kit-BL-255)." >&2
            echo "  Die zweite Quittungsform gilt nur dort, wo der Plan sie vorsieht — sonst wäre sie ein Weg, eine Stufe ohne Arbeit abzuhaken." >&2
            echo "  Weiterweg: Plan prüfen. Gehört die Bedingung hinein, trägt der Architekt sie nach; sonst ist die Stufe zu bauen." >&2
            exit 1
        fi
        # BL-269: Laufzeitartefakte zaehlen nicht als liegengelassene Arbeit —
        # sonst blockierte die erste `.ralph-uebersprungen` den ZWEITEN
        # Uebersprung desselben Laufs, in jedem Projekt, dessen .gitignore die
        # Datei nicht kennt (das Update fasst die Projektdatei nicht an).
        if [ -n "$(git status --porcelain | cut -c4- | grep -Ev "$TEAM_GUARD_LAUFZEIT" | grep -Ev "$TEAM_GUARD_IGNORIERT" || true)" ]; then
            echo "Ralph: Stufe $STUFE meldet sich als planmäßig übersprungen, lässt aber Uncommittetes liegen (Kit-BL-255)." >&2
            echo "  Ein Übersprung verlangt einen Commit mit Begründung — sonst ist nicht festgehalten, WARUM die Stufe nicht gebaut wurde." >&2
            echo "  Weiterweg: git status ansehen, von Hand committen, dann \`echo $((STUFE + 1)) > $STATE_FILE\`." >&2
            exit 1
        fi
        if [ "$HEAD_VORHER" = "$HEAD_NACHHER" ]; then
            echo "Ralph: Stufe $STUFE meldet sich als planmäßig übersprungen, hat aber nichts committet (Kit-BL-255)." >&2
            echo "  Der Befund gehört in den [Unreleased]-Block und in einen Commit — ein Übersprung ohne Spur ist von 'nicht gelaufen' nicht zu unterscheiden." >&2
            exit 1
        fi
        echo "$STUFE" >> "$UEBERSPRUNGEN_DATEI"
        NEXT=$((STUFE + 1))
        echo "$NEXT" > "$STATE_FILE"
        stufe_steuerzeichen_halt "$STUFE" "$NEXT"
        echo "Ralph: Stufe $STUFE planmäßig übersprungen (Abbruchbedingung des Plans, committet) — weiter mit $NEXT."
    else
        # BL-41: Erst prüfen, ob der BENANNTE vierte Ausgang vorliegt (Sitzung
        # beendet, Log meldet Erfolg, Quittung fehlt) — sonst führt die
        # generische Meldung den Menschen in den Plan statt in den Fehlermodus.
        CAP_ZEILE="(Soft-Cap eingehalten.)"
        [ "$CAP_GESPRENGT" -eq 1 ] && CAP_ZEILE="ACHTUNG: Soft-Cap ebenfalls überschritten ($TEAM_LAST_COST USD ≥ $RALPH_BUDGET_USD USD) — beim Neustart RALPH_BUDGET_USD anheben, sonst stoppt die nächste Stufe genauso."
        # BL-61: Der dritte Ausgang. „Sonst neu bauen" warf zwei sehr
        # verschiedene Lagen zusammen — und im Feld hätte der Neubau 330 Zeilen
        # fertigen, korrekten Produktivcode weggeworfen (7,46 USD), weil die
        # von der Stufe SELBST geschriebenen Tests drei Aufbaufehler hatten.
        # Gleiches Modell, gleicher Prompt, gleiche Stufe: Der Neubau hätte sie
        # mit hoher Wahrscheinlichkeit erneut erzeugt.
        #
        # Vor der Meldung an den Menschen: die Prüfliste SELBST fahren
        # (team_quittung_selbstpruefung). Sie ist neunmal im Feld mit demselben
        # Ergebnis ausgegangen; besteht sie, quittiert der Loop selbst und
        # läuft weiter, statt die Vollautomatik mitten in der Kaskade
        # anzuhalten. Der gesprengte Cap schließt das aus — dort gilt
        # unverändert "Stopp VOR dem Weiterschalten", die Automatik darf eine
        # Budget-Entscheidung des Menschen nicht überschreiben.
        TEAM_SELBSTPRUEFUNG_LEER=0
        if [ "$CAP_GESPRENGT" -eq 0 ] \
            && team_result_meldet_erfolg "$TEAM_LAST_OUT" \
            && team_quittung_selbstpruefung ralph "$STUFE"; then
            # Committen, falls die Stufe ihre Arbeit uncommittet liegen ließ:
            # Ohne Commit liefe die nächste Stufe auf einem schmutzigen Baum,
            # und der Read-Only-Guard der Sweep-Phase sähe fremde Änderungen.
            # BL-274: namentlich, was seit dem Stufenstart geaendert wurde —
            # minus dem, was beim Start schon schmutzig war. `git add -A` nahm
            # die Handarbeit eines Menschen im selben Baum mit.
            if [ -n "$(git status --porcelain)" ] && team_eigene_stagen .; then
                git commit -q -m "${TEAM_FEAT_PRAEFIX:-feat}(stufe$STUFE): Arbeit der Stufe $STUFE, automatisch gesichert

Die Sitzung endete als subtype=success ohne <promise> (Kit-BL-41, vierter
Ausgang) und ohne eigenen Commit. Die Selbstpruefung des Loops hat
Arbeit, Zusicherung (Kit-BL-135) und gruenen Smoke-Test bestaetigt und
quittiert die Stufe deshalb selbst. Betreff bewusst generisch: Der
Loop kennt den Inhalt der Stufe nicht - der Plan tut es."
                echo "Ralph: Stufe $STUFE war uncommittet — automatisch gesichert."
            fi
            NEXT=$((STUFE + 1))
            echo "$NEXT" > "$STATE_FILE"
            stufe_steuerzeichen_halt "$STUFE" "$NEXT"
            echo "Ralph: Quittung fehlte (Kit-BL-41), Selbstprüfung bestanden — Stufe $STUFE abgeschlossen, weiter mit $NEXT."
            continue
        fi
        # BL-301 (Befund 2): Hat die Sitzung NICHTS hinterlassen, ist das nicht
        # der vierte Ausgang, und sein Handlungsplan waere falsch — der einzige
        # konkrete Befehl darin quittiert eine nie gebaute Stufe. Stattdessen:
        # das, was die Rolle selbst als Grund nennt.
        if [ "${TEAM_SELBSTPRUEFUNG_LEER:-0}" -eq 1 ]; then
            echo "Ralph: Stufe $STUFE hat NICHTS hinterlassen — kein Commit, keine Änderung, kein Promise (Kit-BL-301)." >&2
            echo "  Das ist NICHT der vierte Ausgang: Die Stufe ist nicht gebaut. NICHT von Hand quittieren." >&2
            echo "  Warum, sagt die Rolle meist selbst — Anfang des result-Feldes ($TEAM_LAST_OUT):" >&2
            team_result_auszug "$TEAM_LAST_OUT" | fold -s -w 76 | sed 's/^/    /' >&2
            echo >&2
            exit 1
        fi
        if team_quittung_fehlt_melden ralph "$TEAM_LAST_OUT" \
            "Stufe $STUFE hat kein <promise>STUFE_${STUFE}_COMPLETE</promise> gegeben." \
            "git log -1 && git status — hat Ralph committet?" \
            "${TEAM_SMOKE_TEST:-(kein Smoke-Test konfiguriert)} — ist der Baum grün?" \
            "$(if [ $((STUFE + 1)) -gt "$RALPH_CAP" ]; then printf 'Beides ja: Stufe %s WAR die letzte (RALPH_CAP=%s) — von Hand quittieren (`echo %s > %s`) beendet den Lauf, ein Neustart hat dann nichts mehr zu tun (Kit-BL-255).' "$STUFE" "$RALPH_CAP" "$((STUFE + 1))" "$STATE_FILE"; else printf 'Beides ja: von Hand quittieren — `echo %s > %s`, dann erneut starten.' "$((STUFE + 1))" "$STATE_FILE"; fi)" \
            "Baum ROT? Erst prüfen, WO: Sind ausschließlich die von DIESER Stufe neu angelegten Testdateien rot (\`git status\` zeigt sie als '??'), ist der Testaufbau der wahrscheinlichere Schuldige als der Produktivcode — dann den Aufbau von Hand reparieren, OHNE eine Zusicherung abzuschwächen, statt die Stufe neu zu bauen." \
            "Ist BESTEHENDER Testbestand rot, hat die Stufe etwas gebrochen: dann neu bauen." \
            "$CAP_ZEILE"; then
            # BL-327: Wer hier von Hand quittiert, quittierte ein
            # Steuerzeichen in den Commits der Stufe mit — gemeldet wird es,
            # der Ausgang bleibt 43.
            team_steuerzeichen_pruefen ralph "$HEAD_VORHER" || true
            exit 43
        fi
        echo "Ralph: KEIN Promise für Stufe $STUFE — Loop stoppt. Log prüfen: $TEAM_LAST_OUT" >&2
        exit 1
    fi
done
