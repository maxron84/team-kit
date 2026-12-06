#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: frank.ps1
# frank.sh — Frank der Fixer als Event-Loop am Beutebuch.
# Greift EINEN Fund mit Status 'an Frank übergeben', fixt ihn nach Franks
# Dreisatz (Commit fix(uat) → CHANGELOG → Beutebuch-Status). Ein Fund pro Aufruf.
#
# Frank DARF Produktivcode ändern (kein Read-Only-Guard) — statt dessen
# Dreisatz-Verifikation nach dem Aufruf.
#
# Ein Netzfehler VOR dem ersten Token (0 Turns, 0.0000 USD) endet mit 1 — aber
# OHNE Zähler und ohne Eskalation an Axel (BL-228).
# Versuchszähler .frank-attempts (transient): ab TEAM_FRANK_MAX_VERSUCHE (3)
# Fehlversuchen wird der Fund auf 'an Axel übergeben' gesetzt.
# Exit: 0 = gefixt · 3 = kein offener Fund für Frank · 1 = Fehlversuch
#       43 = Fix fertig, Quittung fehlt (BL-41/BL-214) — der vierte
#            Ausgang, den ralph.* seit langem kennt: kein Rollback,
#            kein Fehlversuch, keine Eskalation an Axel
#       5 = Auftrag am Kopf der Warteschlange unbrauchbar (BL-210) —
#           kein Aufruf, kein Fehlversuch, aber auch NICHT dasselbe wie
#           "nichts zu tun": Dahinter koennen brauchbare Funde liegen.
#       45 = Fix fertig, aber Steuerzeichen im Ergebnis (BL-327) — kein
#            Rollback, kein Fehlversuch, der Fund bleibt erledigt; die
#            genannten Stellen reparieren und committen, dann weiter
#       46 = an den Menschen eskaliert (BL-372): Frank hat den Fund auf
#            'an Mensch eskaliert' gesetzt, weil sein Fix einen Entscheid
#            oder einen Lauf braucht, den nur der Mensch liefern kann — oder
#            weil der Test schon ohne Fix gruen war (BL-351). Kein Rollback
#            der Commits, kein Fehlversuch, keine Eskalation an Axel; die
#            Fix-Phase nimmt den naechsten Fund
#       Lokal (TEAM_WEG_FRANK=lokal, BL-354) fixt das Programm aus
#       TEAM_PROGRAMM_FRANK, bei openrouter dasselbe Programm über
#       OpenRouter (Welle S3); die Ausgaenge bleiben, dazu: 46 auch bei Exit
#       7 des Programms · 1 = nicht behoben, das Programm hat den Fund selbst
#       weitergegeben (kein Zaehler, kein Rollback) · 42 = das Modell war
#       nicht erreichbar · 2 = vorab abgelehnt, ein unbekanntes Argument oder
#       ein unbekannter Weg · 47 = nicht quittiert (auch: lokal bestellt und
#       über OpenRouter gelaufen)
# Aufruf: ./frank.sh [--lokal | --openrouter | --entfernt]
#         Der Zuruf ersetzt TEAM_WEG_FRANK für diesen Lauf (BL-354, Welle S3);
#         --hilfe zeigt diesen Kopf.
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh
# BL-223: Bis 2.13.1 las dieses Skript seine Argumente NIE, und `--hilfe`
# startete einen bezahlten Rollenlauf. Seit Welle S3 (BL-354) nimmt es den
# Zuruf eines Wegs, sonst nichts.
team_zuruf_pruefen "$@"
team_weg_pruefen frank || exit 2
team_lock frank || exit 1

# Zwei-Schwellen-Modell (Stakeholder-Entscheid 2026-07-12, HM-32): Frank ist
# ein iterierendes "Sorgenkind" — ein Soft-Cap-Überlauf ist bei einem normalen
# Fix NICHT ungewöhnlich und darf NICHT die bereits bezahlte Arbeit per Rollback
# wegwerfen (der alte 1-USD-Cap tat genau das und war ökonomisch absurd). Erst
# der HARD-Cap (Ausreißer) bricht mit Rollback+Cleanup ab.
FRANK_BUDGET_USD="${ROLE_BUDGET_USD:-${TEAM_ROLE_BUDGET_USD}}"
FRANK_HARDCAP_USD="${ROLE_HARDCAP_USD:-${TEAM_ROLE_HARDCAP_USD}}"
MAX_VERSUCHE="${TEAM_FRANK_MAX_VERSUCHE:-3}"
LOG_DIR=".team-logs"; mkdir -p "$LOG_DIR"
ATTEMPTS_FILE=".frank-attempts"

# Frank arbeitet Funde ab, die entweder frisch an ihn gingen ODER von Axel mit
# Fix-Plan zurückkamen. 'Fix-Plan liegt vor' hat Vorrang (Axel hat vorgedacht).
HM="$($TEAM_BEUTEBUCH_TOOL first 'Fix-Plan liegt vor' \
      || $TEAM_BEUTEBUCH_TOOL first 'an Frank übergeben')" || {
    echo "[frank] Kein Fund mit Status 'an Frank übergeben' / 'Fix-Plan liegt vor' — nichts zu tun."
    exit 3
}

# BL-29: Der Fundblock wird geprüft, BEVOR er Geld kostet. Er ist ein
# maschinenlesbares Dokument, wird aber wie Prosa geschrieben — im Feld nannte
# ein Block die Fundstelle als `pfad::testname`, der Substanz-Anker erkannte
# keine Datei, und Franks inhaltlich KORREKTER Fix wurde zurückgesetzt und als
# Fehlversuch gezählt. Kostenpunkt: ein vollständiger Frank-Lauf, für einen
# Formfehler im Auftrag. Prüfungen vor dem bezahlten Aufruf sind die einzigen,
# die den Aufruf noch sparen können (dieselbe Kostenlogik wie BL-23).
#
# Exit 5 statt 1: Das ist kein Fehlversuch der ROLLE. Der Zähler bleibt
# unangetastet, der Fund behält seinen Status, und die Meldung sagt, was am
# Block fehlt — zu reparieren ist er von dem, der ihn geschrieben hat.
#
# BL-210: Und Exit 5 statt 3, weil 3 ZWEI Bedeutungen trug — "nichts zu tun"
# (oben) und "Auftrag unbrauchbar" (hier). Die Schleife der Vollautomatik
# konnte sie nicht trennen, weil sie denselben Code sah: Ein unbrauchbarer
# Fund am KOPF der Warteschlange beendete damit die ganze Fix-Phase, und die
# Funde dahinter wurden nie betrachtet — dauerhaft, denn `first` liefert bei
# jedem weiteren Lauf wieder denselben Kopf. Im Feld blieb ein formal
# einwandfreier zweiter Fund unangesehen liegen, und der Lauf las sich wie ein
# sauberer Abschluss ("nichts mehr zu tun"). Waere der blockierte Fund
# kritisch gewesen, haette der Lauf ihn stillschweigend uebersprungen.
if ! $TEAM_BEUTEBUCH_TOOL lint "$HM"; then
    echo "[frank] $HM ist als Auftrag unbrauchbar (siehe oben) — KEIN Aufruf, kein Fehlversuch." >&2
    echo "  Der Fundblock gehört nachgebessert (Harry/Marv/Architekt), dann erneut starten." >&2
    exit 5
fi

# BL-354, Welle S2: Ist Frank auf `lokal` gestellt, fixt das Programm aus
# TEAM_PROGRAMM_FRANK den Fund statt der CLI (in `Feld H` das Verb frank der
# Werkbank, je Fund — Entscheid des Owners 2026-12-06). Das Programm schreibt
# Reproducer und Fix, committet und traegt CHANGELOG und Status selbst ein.
# Danach prueft das Kit wie heute: Dreisatz, Steuerzeichen, Gegenprobe,
# CHANGELOG. Kein Versuchszaehler und kein Rollback — scheitert der Fix, gibt
# das Programm den Fund selbst weiter (an Axel, nach einem Fix-Plan an den
# Menschen), und das Werkzeug bildet den Ausgang danach ab.
if team_weg_ist_programm frank; then
    WEG_WORT="$(team_weg_wort "$TEAM_WEG_FRANK")"
    echo "=== Frank: $HM $WEG_WORT ($(team_weg_quelle_text frank); Programm: $TEAM_PROGRAMM_FRANK) ==="
    OUT="$(team_log_frei "$LOG_DIR/frank-${HM}-${TEAM_WEG_FRANK}-$(date +%Y%m%d-%H%M%S).json")"
    START_HASH="$(git rev-parse HEAD)"
    team_raw_begin
    STASH_VORHER="$(team_stash_anzahl)"
    RC=0
    team_programmrolle frank "$OUT" --hm "$HM" || RC=$?
    team_raw_pruefen frank || true
    team_stash_pruefen frank "$STASH_VORHER"
    [ "$TEAM_LAST_COST" != "0" ] && echo "Frank: $HM kostete $TEAM_LAST_COST USD (das Programm lief über OpenRouter)."
    STATUS_JETZT="$($TEAM_BEUTEBUCH_TOOL list | awk -v h="$HM" -F'\t' '$1==h{print $2}')"
    case "$RC" in
        0) ;;
        46)
            team_changelog_pruefen frank "$START_HASH" --fund "$HM"
            echo "[frank] $HM an den Menschen eskaliert — Stand: $($TEAM_BEUTEBUCH_TOOL list --stand | awk -v h="$HM" -F'\t' '$1==h{print $3}')" >&2
            echo "  Über das Programm: kein Rollback, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-372, Kit-BL-354)." >&2
            exit 46 ;;
        1)
            echo "[frank] $HM $WEG_WORT nicht behoben — das Programm hat den Fund selbst weitergegeben (Status: ${STATUS_JETZT:-unbekannt}). Kein Rollback, kein Versuchszähler (Kit-BL-354)." >&2
            exit 1 ;;
        42)
            echo "[frank] Das Programm erreichte sein Modell nicht ($WEG_WORT) — Fix pausiert. Kein Fehlversuch, der Status bleibt (Kit-BL-354)." >&2
            exit 42 ;;
        47)
            echo "[frank] $HM $WEG_WORT NICHT quittiert — Exit 47 (Kit-BL-354). Nichts zurückgerollt, kein Rückfall auf die CLI." >&2
            echo "  Der Bericht steht darüber und im Log: $OUT (die ganze Ausgabe daneben, .ausgabe)." >&2
            exit 47 ;;
        *) exit "$RC" ;;
    esac
    # Exit 0: Der Dreisatz wie bei der CLI — nur ohne Promise, denn das
    # Programm quittiert mit seinem Exit und seinen Commits.
    if git log "$START_HASH..HEAD" --pretty=%s | grep -qF "$TEAM_FIX_PRAEFIX" \
       && printf '%s' "$STATUS_JETZT" | grep -q "erledigt" \
       && team_diff_beruehrt_fund "$HM" "$START_HASH" \
       && team_reproducer_liegt_vor "$HM"; then
        if ! team_steuerzeichen_pruefen frank "$START_HASH"; then
            echo "[frank] $HM: Fix und Dreisatz stehen, aber das Ergebnis trägt Steuerzeichen (siehe oben) — Exit 45 (Kit-BL-327)." >&2
            echo "  Kein Rollback, kein Fehlversuch: Der Fund bleibt erledigt. Die genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann weiter." >&2
            exit 45
        fi
        if ! team_reproducer_gegenprobe frank "$HM" "$START_HASH"; then
            $TEAM_BEUTEBUCH_TOOL set "$HM" 'an Mensch eskaliert' --stand "$TEAM_GEGENPROBE_STAND" >/dev/null
            team_eskalation_sichern frank "$HM"
            team_changelog_pruefen frank "$START_HASH" --fund "$HM"
            echo "[frank] $HM an den Menschen eskaliert — Stand: $TEAM_GEGENPROBE_STAND" >&2
            echo "  Die Commits des Programms bleiben, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-351, der Ausgang aus Kit-BL-372)." >&2
            exit 46
        fi
        team_changelog_pruefen frank "$START_HASH" --fund "$HM"
        team_auswerteregel_pruefen frank "$START_HASH"
        echo "[frank] $HM $WEG_WORT erledigt (Dreisatz verifiziert)."
        exit 0
    fi
    if ! team_reproducer_liegt_vor "$HM"; then
        echo "[frank] $HM: die im Fundblock reservierte Reproducer-Datei existiert nach dem Fix NICHT (Kit-BL-28)." >&2
    fi
    team_steuerzeichen_pruefen frank "$START_HASH" || true
    echo "[frank] $HM: Das Programm endete mit Exit 0, aber der Dreisatz ist nicht vollständig — ein Commit '$TEAM_FIX_PRAEFIX', der Status 'erledigt', die Fundstelle im Diff und der Reproducer gehören dazu. Exit 43 (Kit-BL-41, Kit-BL-354)." >&2
    echo "  Kein Rollback, kein Fehlversuch. Status $HM: ${STATUS_JETZT:-unbekannt}. Nachsehen: git log $START_HASH..HEAD — NICHT neu starten, bevor das geklärt ist." >&2
    exit 43
fi

# Versuchszähler für genau diesen Fund führen (Format: "HM-N COUNT").
gelesen_hm="" ; gelesen_n=0
if [ -f "$ATTEMPTS_FILE" ]; then read -r gelesen_hm gelesen_n < "$ATTEMPTS_FILE" || true; fi
if [ "$gelesen_hm" = "$HM" ]; then VERSUCH=$((gelesen_n + 1)); else VERSUCH=1; fi

echo "=== Frank: $HM (Versuch $VERSUCH/$MAX_VERSUCHE, Budget $FRANK_BUDGET_USD USD) ==="
OUT="$LOG_DIR/frank-${HM}-v${VERSUCH}-$(date +%Y%m%d-%H%M%S).json"
START_HASH="$(git rev-parse HEAD)"
# BL-114: Frank ist eine SCHREIBENDE Rolle und hatte deshalb keinen Guard —
# damit aber auch keinen Ausgangszustand des Arbeitsbaums, an dem sich fremde
# uncommittete Arbeit von seiner eigenen unterscheiden liesse. Genau daran hing
# der blanke Rollback: Wer nicht weiss, was ihm gehoert, wirft alles weg.
# team_guard_begin schreibt nur den Schnappschuss und warnt bei unsauberem Baum
# — es verifiziert nichts und schraenkt Franks Schreibrecht nicht ein.
team_guard_begin

# Fokus-Zeile (HM-29): analog zu Harry/Marv (TEAM_REDTEAM_FOCUS, BL-15) fest
# "Code-Fix unter site/" vorzuschreiben ist für Infra-Kaskaden (Team-Skripte
# statt site/) sachlich falsch — der Prompt widersprach bislang der Realität
# der laufenden Kaskade. Ist TEAM_REDTEAM_FOCUS gesetzt (Stakeholder-Schalter
# derselben Kaskade), übernimmt Frank denselben Fokus statt der site/-Fixierung.
# BL-52: Findet das Red Team etwas ausserhalb des Produktivcode-Ordners (Ein-
# stiegspunkt, Build-Skript), muss Franks Auftrag den Ort auch nennen duerfen —
# sonst repariert er den Fund am falschen Platz oder gar nicht.
FIX_ORTE="${TEAM_PRODUKTIVCODE}"
[ -n "${TEAM_WEITERER_CODE:-}" ] && FIX_ORTE="${TEAM_PRODUKTIVCODE} (oder, wenn der Fund dort liegt: ${TEAM_WEITERER_CODE})"
# BL-324: Die Fokus-Fassung knuepft den Smoke-Test an eine Bedingung — und die
# nannte nur den Produktivcode. Die Vollautomatik setzt den Fokus fuer den
# ganzen Lauf, die Fokus-Fassung ist also der NORMALFALL der Fixphase: Ein Fix
# unter TEAM_WEITERER_CODE lief dort ohne Suite (im Feld ein Fehlalarm, den
# die volle Suite als Doppelfund gezeigt haette). Beide Fassungen nennen jetzt
# dieselben Orte.
SMOKE_ORTE="${TEAM_PRODUKTIVCODE}"
[ -n "${TEAM_WEITERER_CODE:-}" ] && SMOKE_ORTE="${TEAM_PRODUKTIVCODE} (oder ${TEAM_WEITERER_CODE})"
SCHRITT1="Code-Fix unter ${FIX_ORTE} umsetzen.${SMOKE_SUFFIX}"
if [ -n "${TEAM_REDTEAM_FOCUS:-}" ]; then
    SCHRITT1="Code-Fix im Fokus-Bereich dieser Kaskade umsetzen (${TEAM_REDTEAM_FOCUS}). Betrifft der Fix ${SMOKE_ORTE}, zusätzlich:${SMOKE_SUFFIX}"
fi

PROMPT="$(team_briefing frank)

Behebe GENAU den Fund $HM aus ${TEAM_BEUTEBUCH} (lies dessen Reproschritte).
Falls zu $HM eine Ermittlungsakte unter ${TEAM_ERMITTLUNGSAKTEN}/ existiert (Axel
hat einen Fix-Plan hinterlegt), folge diesem Plan.

Franks Dreisatz — alle Schritte sind PFLICHT:
0. Reproducer scharfstellen: Die 'Reproducer-Test'-Zeile von $HM nennt eine
   Datei. Fehlt sie, lege sie an; trägt sie einen xfail/Skip-Marker, nimm ihn
   heraus. Gegenprobe: OHNE deinen Fix muss dieser Test ROT sein — fahre ihn
   einmal in diesem Zustand. Ein Fund ohne wirksamen Regressionstest gilt
   nicht als erledigt (Kit-BL-22/Kit-BL-28).
   Ist er OHNE deinen Fix schon GRÜN, fixe NICHT: Die Prämisse des Funds trägt
   nicht, und darüber entscheidet der Mensch (Kit-BL-351) — weiter wie unten
   bei BRAUCHT DER FIX DEN MENSCHEN, im Stand: was ohne Fix schon grün ist.
1. $SCHRITT1
2. Genau EIN Commit: '${TEAM_FIX_PRAEFIX}: <was+warum> ($HM)'.
   Stage dabei namentlich, was du selbst angefasst hast — nie 'git add -A' und
   keinen Ordner blanko (Kit-BL-274). Stellt dein Fix einen Wert um, den der
   Plan festlegt (sein Abschnitt '## Verträge'), nennt der Commit-Text die
   Planstelle (Kit-BL-351).
3. ${TEAM_CHANGELOG} im Block '## [Unreleased]' unter '### Fixes' den Fix eintragen
   (Was+Warum) — nie unter einer Versionsnummer; fehlt '### Fixes' im Block,
   lege sie DORT an (Kit-BL-369). UND den Beutebuch-Status setzen, mit Stand:
   $TEAM_BEUTEBUCH_TOOL set $HM 'erledigt (Frank-Fix, <commit-kurzhash>)' --stand '<was gebaut ist; was offen bleibt>'
   Bleibt bewusst etwas offen, wird es ein NEUER Fund mit Status 'offen' (Kit-BL-374).
   (Den CHANGELOG-/Status-Edit im selben oder einem Folge-Commit 'docs: … ($HM)' sichern —
   die Fundnummer gehört in JEDE deiner Commit-Nachrichten, Kit-BL-236.)


Drei Dinge, die keine Rückfrage wert sind — hier steht die Antwort (Kit-BL-205):
* WAR DIE SUITE SCHON VOR DIR ROT, brichst du nicht ab. Du misst beide Stände
  (deinen Ausgangs-Commit und dein Ergebnis) und belegst, dass durch DEINEN Fix
  kein NEUER Fehlschlag entstanden ist; die vorbestehenden nennst du im
  Commit-Text. Eine absolute Auflage misst sonst eine Eigenschaft der MASCHINE
  statt eine deines Fixes — und trifft ausgerechnet den Lauf, in dem du richtig
  gearbeitet hast.
* FINDEST DU UNTERWEGS EINEN ZWEITEN, echten Fehler, der nicht zu $HM gehört,
  legst du dafür einen NEUEN Fundblock mit Status 'offen' in ${TEAM_BEUTEBUCH}
  an und fixt ihn NICHT. Das bestätigt 'Finder ist nicht Fixer', statt es zu
  verletzen. Ein Beifang, der nur im Log steht, ist verloren — im Feld wurde
  genau so einer nur gerettet, weil ein Mensch später das Log öffnete.
* BRAUCHT DER FIX DEN MENSCHEN — einen Entscheid des Stakeholders, einen Lauf
  an einem Zielsystem, das du nicht erreichst —, rätst du nicht: Committe, was
  ohne ihn trägt (mit $HM in der Nachricht), dann
  $TEAM_BEUTEBUCH_TOOL set $HM 'an Mensch eskaliert' --stand '<was fehlt>'
  und den Status committen ('docs: … ($HM)'); Uncommittetes verwirft die
  Fix-Phase. Ohne Promise beenden — das ist ein eigener Ausgang, kein
  Fehlversuch: Die Fix-Phase nimmt den nächsten Fund, der Bericht nennt diesen
  (Kit-BL-372).

Es liest niemand mit: Diese Sitzung ist headless. Stelle KEINE Rückfragen —
entscheide belegbar und schreibe auf, was du entschieden hast.

Schaffst du einen sauberen Fix inkl. Dreisatz, beende mit exakt:
<promise>FRANK_FIX_COMPLETE</promise>
Sonst gib das Promise NICHT aus und beschreibe das Hindernis."

RC_CLAUDE=0
team_claude frank "$TEAM_MODEL_LOOP" "$OUT" "$PROMPT" \
    --permission-mode bypassPermissions || RC_CLAUDE=$?
# BL-263: Frank hat keinen Guard-Abgleich, nur den Schnappschuss aus
# team_guard_begin — die Rohmaterial-Zone wird deshalb hier geprueft. Gemeldet,
# nicht gewertet: Das Urteil ueber den Fix bleibt beim Dreisatz.
team_raw_pruefen frank || true

echo "Frank: $HM Versuch $VERSUCH kostete $TEAM_LAST_COST USD."

# Session-Pause (Exit 42, HM-24): kein inhaltlicher Fehlversuch — Frank kam nie
# zum Zug, also weder Rollback noch Versuchszähler noch Axel-Eskalation. Die
# Pause wird unverändert an vollautomatik.sh durchgereicht.
if [ "$RC_CLAUDE" -eq 42 ]; then
    echo "[frank] $(team_pause_grund) — Fix pausiert. Kein Fehlversuch, Zähler unverändert." >&2
    team_rollback_rolle frank "$START_HASH" "$HM" || true
    exit 42
fi

# Zwei-Schwellen-Prüfung (mit hard-limit): RC 0/1 = ok/Warnschwelle,
# RC 2 = SOFT-Cap überschritten (nur Hinweis, Fix bleibt gültig und wird normal
# geprüft — KEIN Rollback, KEIN Fehlversuch), RC 3 = HARD-Cap überschritten
# (echter Ausreißer → Rollback+Cleanup+Zähler wie beim gescheiterten Dreisatz,
# das ist das HM-30-Verhalten, aber jetzt NUR beim Hard-Cap).
RC=0
team_budget_check "$TEAM_LAST_COST" "$FRANK_BUDGET_USD" "Frank $HM" "$FRANK_HARDCAP_USD" || RC=$?
BUDGET_GESPRENGT=0
if [ "$RC" -eq 2 ]; then
    echo "[frank] Soft-Cap überschritten ($TEAM_LAST_COST USD ≥ $FRANK_BUDGET_USD USD) — kein Abbruch, Fix wird normal geprüft (Hard-Cap $FRANK_HARDCAP_USD USD)." >&2
elif [ "$RC" -ge 3 ]; then
    echo "[frank] HARD-Cap gesprengt ($TEAM_LAST_COST USD ≥ $FRANK_HARDCAP_USD USD) — Abbruch mit Rollback." >&2
    BUDGET_GESPRENGT=1
fi

# Erfolg = Promise + IRGENDEIN neuer fix(uat)-Commit im Bereich + Status erledigt.
# (Frank darf den CHANGELOG-/Status-Edit laut Prompt in einen 'docs:'-Folgecommit
#  legen — deshalb NICHT verlangen, dass HEAD selbst fix(uat) ist, sondern nur,
#  dass START_HASH..HEAD einen fix(uat)-Commit enthält.)
# Ein gesprengtes Budget (HM-30) prüfen wir gar nicht erst auf Erfolg — inhaltlich
# ist das immer ein Fehlversuch und fällt direkt in denselben Rollback+Zähler-Pfad
# wie ein gescheiterter Dreisatz, statt (wie zuvor) über 'exit 1' daran vorbei zu
# laufen und dabei weder aufzuräumen noch den Versuchszähler fortzuschreiben.
if [ "$BUDGET_GESPRENGT" -eq 0 ]; then
    NEUER_STATUS="$($TEAM_BEUTEBUCH_TOOL list | awk -v h="$HM" -F'\t' '$1==h{print $2}')"
    # BL-372: Ein Fund, der den Menschen braucht, hatte im Loop keinen
    # Ausgang. Im Feld setzte Frank 'an Mensch eskaliert' — einmal ohne
    # Commit, einmal nach einem Teilfix — und gab regelkonform kein Promise:
    # Das erste endete in drei Rollbacks und einer Ermittlung ueber 9,61 USD,
    # das zweite als vierter Ausgang (Exit 43) mit stehendem Lauf. Entscheid
    # des Owners: Der Status IST der Ausgang — kein neues Promise, kein
    # Axel-Ausgang. Die Commits bleiben (bezahlte Arbeit, BL-214), der Zaehler
    # faellt weg, und die Fix-Phase nimmt den naechsten Fund.
    case "$NEUER_STATUS" in
        "an Mensch eskaliert"*)
            team_eskalation_sichern frank "$HM"
            rm -f "$ATTEMPTS_FILE"
            team_steuerzeichen_pruefen frank "$START_HASH" || true
            team_changelog_pruefen frank "$START_HASH" --fund "$HM"
            echo "[frank] $HM an den Menschen eskaliert — Stand: $($TEAM_BEUTEBUCH_TOOL list --stand | awk -v h="$HM" -F'\t' '$1==h{print $3}')" >&2
            echo "  Kein Rollback der Commits, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-372)." >&2
            exit 46 ;;
    esac
    if team_promise_in "$TEAM_LAST_OUT" "FRANK_FIX_COMPLETE" \
       && [ "$(git rev-parse HEAD)" != "$START_HASH" ] \
       && git log "$START_HASH..HEAD" --pretty=%s | grep -qF "$TEAM_FIX_PRAEFIX" \
       && printf '%s' "$NEUER_STATUS" | grep -q "erledigt" \
       && team_diff_beruehrt_fund "$HM" "$START_HASH" \
       && team_reproducer_liegt_vor "$HM"; then
        rm -f "$ATTEMPTS_FILE"
        # BL-327: Ein Backslash-Escape, das auf dem Weg in die Datei zum
        # Steuerzeichen wurde, besteht den Dreisatz — eine Zusicherung mit
        # 0x08 statt `\b` kann nie rot werden, ein BEL im CHANGELOG stoert
        # keinen Test. Im Feld meldete frank.* "Dreisatz verifiziert" ueber
        # einem solchen Docs-Commit, und die Vollautomatik "beendet" auf einem
        # roten HEAD (BL-341). Geprueft wird deshalb HIER, ueber
        # START_HASH..HEAD — dort, wo der Fix bewertet wird.
        #
        # WARUM EIN EIGENER AUSGANG UND KEIN FEHLVERSUCH: Ein Fehlversuch
        # rollt zurueck, zaehlt und eskaliert nach drei Versuchen an Axel.
        # Hier ist der Fix gelandet und richtig, und der Fehler ist mit zwei
        # Bytes repariert — ein Rollback wuerfe bezahlte Arbeit weg (BL-214),
        # und Axel kann nichts beitragen. Exit 0 waere aber die blosse Warnung,
        # an der die Vollautomatik vorbeilaeuft. 45 haelt den Lauf an wie 43,
        # mit eigenem Namen: Ein Code mit zwei Bedeutungen ist die Bauart aus
        # BL-210.
        if ! team_steuerzeichen_pruefen frank "$START_HASH"; then
            echo "[frank] $HM: Fix und Dreisatz stehen, aber das Ergebnis trägt Steuerzeichen (siehe oben) — Exit 45 (Kit-BL-327)." >&2
            echo "  Kein Rollback, kein Fehlversuch: Der Fund bleibt erledigt. Die genannten Stellen reparieren (Escape statt Steuerzeichen) und committen, dann weiter." >&2
            exit 45
        fi
        # BL-351: Franks Gegenprobe als Mechanik — mit dem Fix gruen, ohne
        # ihn rot. Ist der Reproducer schon OHNE den Fix gruen, prueft er
        # nichts, was der Fix geaendert hat, und die Praemisse des Funds traegt
        # nicht: Der Fund geht an den Menschen, ueber den Ausgang aus BL-372
        # (Exit 46). Franks Commits bleiben — ob der Fix bleibt, entscheidet
        # der Mensch. Erst nach der Steuerzeichen-Pruefung: Ein Ergebnis mit
        # Steuerzeichen haelt den Lauf an (45), ein eskalierter Fund nicht.
        if ! team_reproducer_gegenprobe frank "$HM" "$START_HASH"; then
            $TEAM_BEUTEBUCH_TOOL set "$HM" 'an Mensch eskaliert' --stand "$TEAM_GEGENPROBE_STAND" >/dev/null
            team_eskalation_sichern frank "$HM"
            team_changelog_pruefen frank "$START_HASH" --fund "$HM"
            echo "[frank] $HM an den Menschen eskaliert — Stand: $TEAM_GEGENPROBE_STAND" >&2
            echo "  Franks Commits bleiben, kein Fehlversuch, keine Eskalation an Axel — Exit 46 (Kit-BL-351, der Ausgang aus Kit-BL-372)." >&2
            exit 46
        fi
        # BL-369: Steht der Eintrag im [Unreleased]-Block? Ein Hinweis, der
        # nichts sperrt — der Abschlussbericht sammelt ihn noch einmal.
        team_changelog_pruefen frank "$START_HASH" --fund "$HM"
        # BL-375: Hat der Fix eine Logzeile geaendert und die Auswerteregel
        # nicht? Ein Hinweis, der nichts sperrt.
        team_auswerteregel_pruefen frank "$START_HASH"
        echo "[frank] $HM erledigt (Dreisatz verifiziert)."
        exit 0
    fi
    # BL-28: Der Substanz-Anker allein besteht schon, wenn die Produktivdatei
    # im Diff liegt — die reservierte Testdatei muss dafür nie entstehen. Genau
    # so ging im Feld ein Fix ohne seinen Reproducer als "erledigt" durch.
    # Die Meldung nennt den Fall getrennt, sonst liest er sich wie ein
    # beliebiger Dreisatz-Fehler.
    if ! team_reproducer_liegt_vor "$HM"; then
        echo "[frank] $HM: die im Fundblock reservierte Reproducer-Datei existiert nach dem Fix NICHT." >&2
        echo "  Ein quittierter Fund ohne wirksamen Regressionstest ist kein erledigter Fund (Kit-BL-28)." >&2
    fi

# BL-214: Der VIERTE AUSGANG, jetzt auch bei Frank. `ralph.*` faengt ihn seit
# BL-41 mit einem eigenen Exit 43 ab; Frank hatte fuer denselben Ausgang KEINEN
# Pfad — sein einziger Fehlerzweig ist generisch. Dieselbe Klasse wurde damit
# bei der einen Rolle als eigener Ausgang behandelt und bei der anderen als
# INHALTLICHER Fehlversuch gezaehlt und zurueckgerollt.
#
# Der Schaden ist doppelt und beide Haelften sind gemessen: die verworfene
# bezahlte Arbeit UND ein Schritt Richtung Axel — nach drei solchen Versuchen
# steht der Fund auf 'an Axel uebergeben', also die teuerste Rolle des Teams
# fuer ein Problem, das die Rolle inhaltlich nie hatte. Dritter Beleg derselben
# Bauform in EINEM Projekt: 2,5873 + 1,8437 + 1,4315 = 5,86 USD reiner
# Werkzeugverlust.
#
# Die Abgrenzung ist scharf und muss es sein: Das Log meldet sich selbst als
# Erfolg, UND das Promise fehlt. Liegt das Promise vor und der Dreisatz ist
# trotzdem unvollstaendig, ist das ein echter inhaltlicher Fehlversuch und
# bleibt einer. Ein sprengter Hard-Cap ebenso — der ist ein echter Ausreisser.
#
# Kein Rollback, kein Zaehler, keine Eskalation: Die Arbeit ist in diesem Fall
# meist FERTIG, und ein Rollback wirft genau sie weg.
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
    if ! team_promise_in "$TEAM_LAST_OUT" "FRANK_FIX_COMPLETE" \
       && [ "$(git rev-parse HEAD)" != "$START_HASH" ] \
       && git log "$START_HASH..HEAD" --pretty=%s | grep -qF "$TEAM_FIX_PRAEFIX" \
       && team_quittung_fehlt_melden frank "$TEAM_LAST_OUT" \
            "$HM hat kein <promise>FRANK_FIX_COMPLETE</promise> gegeben." \
            "git log $START_HASH..HEAD — liegt ein ${TEAM_FIX_PRAEFIX}-Commit vor?" \
            "${TEAM_SMOKE_TEST:-(kein Smoke-Test konfiguriert)} — ist der Baum grün?" \
            "Beides ja: den Fund von Hand auf 'erledigt (Frank-Fix, <commit>)' setzen, dann weiter." \
            "Nur eines davon: KEIN Neustart — erst nachsehen, was fehlt, sonst zahlst du den Lauf zweimal."; then
        # BL-327: Auch hier bleibt die Arbeit stehen, und wer von Hand
        # quittiert, quittierte ein Steuerzeichen mit. Gemeldet wird es; der
        # Ausgang bleibt 43, denn der haelt ohnehin an.
        team_steuerzeichen_pruefen frank "$START_HASH" || true
        exit 43
    fi
fi

# Fehlversuch: aufräumen, zählen, ggf. an Axel eskalieren. Aufgeräumt wird
# CHIRURGISCH (BL-114) — jeder Pfad, den DIESER Lauf angefasst hat, einzeln;
# fremde uncommittete Arbeit im selben Baum überlebt. Die Reichweite von HM-29
# bleibt erhalten: Frank läuft mit bypassPermissions und legt auch AUSSERHALB
# des Produktivordners neue Dateien an, und `git status --porcelain` meldet
# jede nicht ignorierte davon — nur eben namentlich statt pauschal. Ein auf
# "-- site/" verengter Cleanup ließ solche Altlasten früher einen gescheiterten
# Versuch überleben.
# BL-228, die VIERTE Klasse von Ausgängen, die die Rolle nicht zu verantworten
# hat: Der Aufruf scheiterte, bevor ein Modell den Auftrag sah — 0 Turns,
# 0.0000 USD, ein Netz- oder Proxyfehler. Rollback ja (der Baum soll sauber
# sein), Zähler nein: Er misst sonst eine Rollenleistung, die es nicht gab, und
# schiebt den Fund nach drei Netzaussetzern auf die teuerste Rolle des Teams.
# Der Exit bleibt 1, damit die Stagnations-Bremse der Vollautomatik den
# ergebnislosen Lauf weiter sieht — sonst dreht sich die Fix-Phase bei totem
# Netz endlos.
if [ "${TEAM_LAST_KEIN_ZUG:-0}" = "1" ]; then
    echo "[frank] $HM — kein Modell kam zum Zug (0 Turns, 0.0000 USD): Netz/Proxy. Rollback, aber KEIN Fehlversuch — Zähler bleibt bei $((VERSUCH - 1)), keine Eskalation an Axel." >&2
    team_rollback_rolle frank "$START_HASH" "$HM" || true
    exit 1
fi

echo "[frank] $HM Versuch $VERSUCH gescheitert (Budget/Promise/Commit/Dreisatz/Substanzbezug unvollständig) — Rollback." >&2
team_rollback_rolle frank "$START_HASH" "$HM" || true
printf '%s %s\n' "$HM" "$VERSUCH" > "$ATTEMPTS_FILE"

if [ "$VERSUCH" -ge "$MAX_VERSUCHE" ]; then
    $TEAM_BEUTEBUCH_TOOL set "$HM" "an Axel übergeben"
    team_eigene_stagen "$TEAM_BEUTEBUCH" || true   # BL-274
    git commit -q -m "docs(beute): $HM nach $VERSUCH Frank-Versuchen an Axel übergeben"
    rm -f "$ATTEMPTS_FILE"
    echo "[frank] $HM nach $MAX_VERSUCHE Versuchen an Axel eskaliert."
fi
exit 1
