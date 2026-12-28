#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: redteam.ps1
# redteam.sh — gemeinsame Sweep-Logik für Harry & Marv (Read-Only Red Team).
# Wird NICHT direkt aufgerufen, sondern von harry.sh / marv.sh gesourct,
# nachdem diese ROLLE und AUFTRAG gesetzt haben.
#
# Eiserne Regel (siehe CLAUDE.md): kein Produktivcode. Schreibrechte nur auf
# tests/ und plans/ — dreifach abgesichert (Prompt, --allowedTools, Post-Guard).
# Der Angreifer committet NICHT selbst; dieses Skript committet die
# Beutebuch-/Test-Änderungen deterministisch als docs(beute): …
#
# State: .<rolle>-state = zuletzt geprüfter Commit-Hash. Angriff nur auf
# STABILEN Code (neue Commits seit State) — idealerweise am Kaskaden-Übergang.
# Exit: 0 = gearbeitet · 3 = nichts Neues zu prüfen · 1 = Fehler/Guard-Bruch
#       42 = Session-Limit oder Abo-Anmeldung abgelaufen — Sweep pausiert (kein Fehler, State steht);
#            lokal: das Programm erreichte das Modell nicht
#       2 = unbekanntes Argument, zwei verschiedene Zurufe oder ein
#           unbekannter Weg — kein Lauf
#       Über das Programm (TEAM_WEG_<ROLLE>=lokal oder openrouter, BL-354)
#       dazu: 2 = vorab abgelehnt, das Programm lief nicht oder lehnte ab,
#       bevor es das Modell fragte · 47 = nicht quittiert (ausserhalb der
#       Zone committet, Baum schmutzig, Abnahmetests angefasst, Frist
#       gerissen, lokal bestellt und über OpenRouter gelaufen) — nichts
#       zurückgerollt, der Mensch entscheidet
# Aufruf über harry.sh / marv.sh, mit einem Zuruf für diesen Lauf (Welle
#       S3): --lokal, --openrouter oder --entfernt ersetzt TEAM_WEG_<ROLLE>;
#       --hilfe zeigt den Kopf
set -euo pipefail
cd "$(dirname "$0")"
# shellcheck source=team/lib.sh
source ./team/lib.sh
# BL-223: Gilt fuer harry.sh und marv.sh gemeinsam — sie sourcen diese
# Datei, $0 bleibt dabei ihr eigener Name, und `team_hilfe_kopf` liest
# damit den Kopf des AUFRUFENDEN Wrappers statt diesen hier. Seit Welle S3
# (BL-354) nehmen sie den Zuruf eines Wegs, sonst nichts.
team_zuruf_pruefen "$@"
team_weg_pruefen "$ROLLE" || exit 2
team_lock "$ROLLE" || exit 1

STATE_FILE=".${ROLLE}-state"
LOG_DIR=".team-logs"; mkdir -p "$LOG_DIR"
WHITELIST="$TEAM_WHITELIST_REDTEAM"

HEAD_HASH="$(git rev-parse HEAD)"
LAST="$( [ -f "$STATE_FILE" ] && cat "$STATE_FILE" || echo "" )"

# BL-354, Welle S2: Ist die Rolle auf `lokal` gestellt, sweept das Programm aus
# TEAM_PROGRAMM_<ROLLE> statt der CLI (Skizze H; in `Feld H` die Verben harry
# und marv der Werkbank). Seinen Fokus nimmt es aus dem fokus-Zaun des Plans,
# nicht aus TEAM_REDTEAM_FOCUS (Entscheid des Owners 2026-12-06). Den Stand
# fuehrt das Kit: `{von}` aus $STATE_FILE, und nach Ausgang 0 setzt das
# Werkzeug ihn selbst. Den Fundblock, den Auftrag fuer Frank und ihre Commits
# schreibt das Programm; das Werkzeug prueft danach Zone, Baum und
# Abnahmetests und bildet den Ausgang ab — ohne Rollback (Exit 47 haelt an).
if team_weg_ist_programm "$ROLLE"; then
    WEG_WORT="$(team_weg_wort "$(team_weg_der_rolle "$ROLLE")")"
    # Am Satzanfang gross — ohne ${…^}: das haengt fuer "ü" an der Locale.
    case "$WEG_WORT" in lokal) WEG_GROSS="Lokal" ;; *) WEG_GROSS="Über OpenRouter" ;; esac
    if [ -n "${TEAM_REDTEAM_ZWEITER_DURCHGANG:-}" ]; then
        echo "[$ROLLE] Lokal gibt es keinen zweiten Durchgang mit eigenem Fokus — der Fokus des Programms ist der fokus-Zaun des Plans, und den hat der erste Durchgang geprüft (Kit-BL-296, Kit-BL-354). Nichts zu tun."
        exit 3
    fi
    if [ "$LAST" = "$HEAD_HASH" ]; then
        echo "[$ROLLE] Kein neuer Commit seit letztem Sweep ($HEAD_HASH) — nichts zu tun."
        exit 3
    fi
    PLAN_JETZT="$(cat .ralph-plan 2>/dev/null | tr -d '\r' | sed -n 1p || true)"
    printf '%s\n%s\n%s\n' "fokus-Zaun des Plans (lokal, Kit-BL-354)" "${PLAN_JETZT:--}" "" \
        > "$LOG_DIR/fokus-${ROLLE}.txt"
    PROGRAMM_VAR="TEAM_PROGRAMM_${ROLLE^^}"
    echo "=== $ROLLE: Sweep $WEG_WORT ($(team_weg_quelle_text "$ROLLE"); Programm: ${!PROGRAMM_VAR:-}) ==="
    OUT="$(team_log_frei "$LOG_DIR/${ROLLE}-$(date +%Y%m%d-%H%M%S).json")"
    NEXT_ID="$($TEAM_BEUTEBUCH_TOOL next-id 2>/dev/null || echo HM-0)"
    team_raw_begin
    STASH_VORHER="$(team_stash_anzahl)"
    RC=0
    team_programmrolle "$ROLLE" "$OUT" --plan "${PLAN_JETZT:-}" --stand-datei "$STATE_FILE" || RC=$?
    team_raw_pruefen "$ROLLE" || true
    team_stash_pruefen "$ROLLE" "$STASH_VORHER"
    case "$RC" in
        0)
            NEXT_ID_NACHHER="$($TEAM_BEUTEBUCH_TOOL next-id 2>/dev/null || echo "$NEXT_ID")"
            NEUE_FUNDE=$(( ${NEXT_ID_NACHHER#HM-} - ${NEXT_ID#HM-} ))
            [ "$NEUE_FUNDE" -lt 0 ] && NEUE_FUNDE=0
            if [ "$NEUE_FUNDE" -gt 0 ]; then
                echo "[$ROLLE] $WEG_GROSS geprüft: $NEUE_FUNDE neue(r) Fund(e), vom Programm committet. Übergabe an Frank."
            else
                echo "[$ROLLE] $WEG_GROSS geprüft, KEINE neuen Funde."
            fi
            exit 0 ;;
        42)
            echo "[$ROLLE] Das Programm erreichte sein Modell nicht ($WEG_WORT) — Sweep pausiert. Kein Fehler, $STATE_FILE bleibt; was das Programm schon committet hat, bleibt (Kit-BL-354)." >&2
            exit 42 ;;
        47)
            echo "[$ROLLE] $WEG_GROSS NICHT quittiert — Exit 47 (Kit-BL-354). $STATE_FILE bleibt; nichts zurückgerollt, kein Rückfall auf die CLI." >&2
            echo "  Der Bericht steht darüber und im Log: $OUT (die ganze Ausgabe daneben, .ausgabe)." >&2
            exit 47 ;;
        2|130) exit "$RC" ;;
        *) exit 1 ;;
    esac
fi

# BL-296: Die Pruefdichte liess sich nicht ans Bauvolumen koppeln — ein Sweep
# je Lauf, ob 1 000 oder 4 000 Zeilen gebaut wurden, und ein zweiter ueber
# denselben Stand ist gesperrt (richtig gegen Doppelzahlung, BL-30). Die
# Vollautomatik setzt TEAM_REDTEAM_ZWEITER_DURCHGANG nur, wenn ein ZWEITER
# FOKUS bestellt ist (TEAM_REDTEAM_FOCUS_2); der Wert ist der Stand VOR dem
# ersten Durchgang, damit beide denselben Bereich pruefen. Die Sperre wird
# damit bewusst und benannt uebersteuert, nie still.
if [ -n "${TEAM_REDTEAM_ZWEITER_DURCHGANG:-}" ]; then
    LAST="${TEAM_REDTEAM_ZWEITER_DURCHGANG#-}"
    echo "[$ROLLE] Zweiter Durchgang über denselben Bau, auf Ansage mit eigenem Fokus — die Sperre gegen Doppelzahlung ist bewusst übersteuert (Kit-BL-296)."
elif [ "$LAST" = "$HEAD_HASH" ]; then
    echo "[$ROLLE] Kein neuer Commit seit letztem Sweep ($HEAD_HASH) — nichts zu tun."
    exit 3
fi

RANGE_DESC="$( [ -n "$LAST" ] && echo "Commits $LAST..$HEAD_HASH" || echo "gesamte bisherige Historie" )"
echo "=== $ROLLE: Sweep über $RANGE_DESC ==="
OUT="$LOG_DIR/${ROLLE}-$(date +%Y%m%d-%H%M%S).json"
NEXT_ID="$($TEAM_BEUTEBUCH_TOOL next-id)"

# BL-52: Der Prüfumfang endete bis 2.6.0 an TEAM_PRODUKTIVCODE — einem
# EINZELNEN Ordner. In einer gewachsenen Codebasis liegen Einstiegspunkt und
# Build-Skripte daneben; genau der Code, der als erstes läuft, wurde nie
# angegriffen, und ein sauberer Sweep las sich trotzdem wie ein sauberes
# Projekt. TEAM_WEITERER_CODE holt sie in den Auftrag zurück (leer im
# Neuprojekt, dann ändert sich am Wortlaut nichts).
PRUEFUMFANG="${TEAM_PRODUKTIVCODE}"
TABU="${TEAM_PRODUKTIVCODE}**"
if [ -n "${TEAM_WEITERER_CODE:-}" ]; then
    PRUEFUMFANG="${TEAM_PRODUKTIVCODE} sowie ${TEAM_WEITERER_CODE}"
    TABU="${TEAM_PRODUKTIVCODE}** und ${TEAM_WEITERER_CODE}"
fi

# BL-31: TEAM_REDTEAM_FOCUS ist eine Umgebungsvariable ohne Verfallsdatum. Im
# Feld lief der erste Sweep der Kaskade 11 mit dem Fokus aus Kaskade 10 und
# prüfte pflichtgemäß Leveldesign, während der Commit-Bereich etwas ganz
# anderes enthielt; beide Funde betrafen alte Level, keiner den tatsächlichen
# Bau. Die Kaskade war formal abgehakt und inhaltlich ungeprüft. Die Gegenprobe
# im selben Closeout: ein Fokus, der die fünf Flächen des Laufs benannte, fand
# an zwei davon je einen Fund — für 3,11 USD gegen 7,62 des fehlgeleiteten
# Durchgangs.
#
# Der Fokus wird deshalb an den LAUF gebunden statt an die Prozessumgebung:
# .team-focus-<rolle> hält fest, für welchen HEAD er gesetzt wurde. Steht beim
# nächsten Sweep ein anderer HEAD an, gilt er als verfallen — er wird NICHT
# still weiterverwendet. Kein Abbruch: Der Lauf fällt auf den Grundauftrag
# zurück und sagt laut, dass er das tut.
FOCUS_STATE=".team-focus-${ROLLE}"
# BL-250: Was mit dem Fokus geschah, steht nachher im ABSCHLUSSBERICHT — die
# Logzeile hier lag im Feld tausend Zeilen und zwei Phasen davor, in einem
# Lauf, den per Definition niemand beobachtet; beide Sweeps liefen ohne ihren
# Auftrag und sahen aus wie gegluekte. BL-284 (3): Dazu der Plan, zu dem der
# Fokus zuletzt gehoerte — ein in der Shell stehengebliebener Fokus der VORIGEN
# Kaskade ist wortgleich und gilt sonst als frisch gesetzt.
FOKUS_PROTOKOLL="$LOG_DIR/fokus-${ROLLE}.txt"
PLAN_JETZT="$(cat .ralph-plan 2>/dev/null || echo -)"
FOKUS_LAGE="keiner — Grundauftrag"
if [ -n "${TEAM_REDTEAM_FOCUS:-}" ]; then
    printf '%s\n' "$HEAD_HASH" > "$FOCUS_STATE"
    printf '%s\n' "$TEAM_REDTEAM_FOCUS" >> "$FOCUS_STATE"
    FOKUS_LAGE="gesetzt"
    if [ -f "$FOKUS_PROTOKOLL" ]; then
        ALT_PLAN="$(sed -n 2p "$FOKUS_PROTOKOLL")"
        ALT_FOKUS="$(tail -n +3 "$FOKUS_PROTOKOLL")"
        if [ "$ALT_FOKUS" = "$TEAM_REDTEAM_FOCUS" ] && [ "$ALT_PLAN" != "$PLAN_JETZT" ]; then
            echo "[$ROLLE] ACHTUNG: Der gesetzte Fokus ist wortgleich der Fokus zu $ALT_PLAN — vermutlich aus der vorigen Kaskade stehengeblieben (Kit-BL-284). Gilt er wirklich für $PLAN_JETZT, ist nichts zu tun; sonst TEAM_REDTEAM_FOCUS neu setzen." >&2
            FOKUS_LAGE="gesetzt, aber wortgleich zu $ALT_PLAN — stehengeblieben?"
        fi
    fi
elif [ -f "$FOCUS_STATE" ]; then
    FOCUS_HEAD="$(head -1 "$FOCUS_STATE")"
    if [ "$FOCUS_HEAD" = "$HEAD_HASH" ]; then
        TEAM_REDTEAM_FOCUS="$(tail -n +2 "$FOCUS_STATE")"
        FOKUS_LAGE="übernommen (für diesen Stand gesetzt)"
    else
        echo "[$ROLLE] Der zuletzt gesetzte Fokus gehört zu einem anderen Stand ($FOCUS_HEAD) — VERFALLEN (Kit-BL-31)." >&2
        echo "  Dieser Sweep läuft mit dem Grundauftrag. Für eine gezielte Prüfung TEAM_REDTEAM_FOCUS neu setzen." >&2
        rm -f "$FOCUS_STATE"
        FOKUS_LAGE="VERFALLEN — Grundauftrag"
    fi
fi
printf '%s\n%s\n%s\n' "$FOKUS_LAGE" "$PLAN_JETZT" "${TEAM_REDTEAM_FOCUS:-}" > "$FOKUS_PROTOKOLL"

# BL-172: Der Fokus steuert ZWEI Dinge, und sie fallen auseinander.
#
#   SCOPE_LINE  — WO geprueft wird. Hier ist ERSETZEN richtig: Ein Fokus
#                 schneidet den Umfang bewusst zu, das ist seine Aufgabe.
#   AUFTRAG     — WORAUF geachtet wird. Hier war Ersetzen falsch. Der
#                 Grundauftrag traegt, was sich NICHT pro Kaskade aendert;
#                 der Fokus das, was DIESE Kaskade beruehrt. Weil die Regel
#                 einen Fokus bei JEDER Kaskade verlangt, griff der
#                 Grundauftrag sonst nie — er war strukturell tot.
#
# Die beiden stehen absichtlich nebeneinander: Wer die eine Stelle aendert,
# sieht die andere und ihre Begruendung.
if [ -n "${TEAM_REDTEAM_FOCUS:-}" ]; then
    SCOPE_LINE="Prüfe den STABILEN Code im folgenden Fokus-Bereich ($RANGE_DESC): $TEAM_REDTEAM_FOCUS"
else
    SCOPE_LINE="Prüfe den STABILEN Code der App unter ${PRUEFUMFANG} ($RANGE_DESC)."
fi
AUFTRAG="$(team_redteam_auftrag "$AUFTRAG" "")"

# BL-39: Zwei Fragen, die im Feld getragen hätten und in keinem Auftrag standen.
# (a) Ein Sweep, der "macht die neue Methode dasselbe?" fragt, vergleicht Rumpf
# gegen Rumpf — er sieht nicht, dass aus einem `return` ein `break` wurde: Beide
# beenden die Schleife, nur `return` beendet auch die Methode und übersprang
# eine Nachprüfung. (b) Zwei Funde derselben Kaskade waren derselbe Fehler an
# zwei Stellen: Ein bestehender Guard wurde für eine neue Bedeutung mitbenutzt,
# ohne zu prüfen, was sonst an ihm hängt. Die Kopplung war im Bestand unsichtbar,
# weil sie vorher keine zweite Bedeutung hatte.
KONTROLLFLUSS_ZEILE="Zwei Fragen, die zum Auftrag gehören und die ein Verhaltensvergleich NICHT beantwortet:
- Welche Zeilen LIEFEN vorher und laufen jetzt nicht mehr? Vergleiche den
  Kontrollfluss, nicht nur die Rümpfe — ein 'return', das zu einem 'break'
  wurde, sieht Zeile für Zeile harmlos aus und überspringt trotzdem alles, was
  nach der Schleife stand.
- Was hängt SONST NOCH an einer Bedingung, die dieser Lauf mitbenutzt? Zähle
  die Nutzer eines mitbenutzten Guards durch, statt es dir vorzunehmen: Eine
  Kopplung, die vorher nur eine Bedeutung hatte, ist im Bestand unsichtbar."

# BL-51: Test- und Plan-Ordner sind die einzigen Pfade, die diese Rolle
# schreiben darf — zog das Team in eine gewachsene Codebasis ein, liegt dort
# fremdes Eigentum, auf das der Guard NICHT anschlägt. Der Prompt ist die
# einzige Stelle, an der die Grenze überhaupt gezogen werden kann.
# BL-352 (3): Baut ein Programm (TEAM_WEG_RALPH=lokal), liegen im Plan-Ordner
# auch die Abnahmetests jeder Stufe — die Liste kommt dann aus
# TEAM_PLAN_ORDNER_FREMD (lib.sh: TEAM_PLAN_ORDNER_BESTAND plus */stufe-*/*),
# und der Satz darunter sagt, was sie sind.
ABNAHME_SATZ=""
# Welle S3: Was im Plan-Ordner fremd ist, sagt die abgeleitete Liste — baut
# ein Programm (lokal oder ueber OpenRouter), stehen die Abnahmetests darin.
if case " ${TEAM_PLAN_ORDNER_FREMD:-} " in *" */stufe-*/* "*) true ;; *) false ;; esac; then
    ABNAHME_SATZ="
Dazu gehören die Abnahmetests jeder Stufe (*/stufe-*/*): Gegen sie quittiert der
Loop eine lokal gebaute Stufe (Kit-BL-352)."
fi
BESTAND_ZEILE=""
if [ -n "${TEAM_PLAN_ORDNER_FREMD:-}${TEAM_TEST_ORDNER_BESTAND:-}" ]; then
    BESTAND_ZEILE="
BESTAND — NICHT DEIN EIGENTUM: In deinen Schreibordnern liegen fremde
Dateien${TEAM_PLAN_ORDNER_FREMD:+ (${TEAM_PLAN_ORDNER}: ${TEAM_PLAN_ORDNER_FREMD})}${TEAM_TEST_ORDNER_BESTAND:+ (${TEAM_TEST_ORDNER}: ${TEAM_TEST_ORDNER_BESTAND})}.${ABNAHME_SATZ}
Du legst dort NUR NEUE Dateien an. Du änderst und löschst nichts, was du nicht
selbst angelegt hast — auch nicht, was in dieser Aufzählung fehlt. Der Guard
lässt dich hier gewähren; die Grenze hältst du selbst.
"
fi

# BL-319: Den Smoke-Test gibt die Allowlist nur woertlich frei. Im Feld
# startete Harry ihn mit -x, 2>&1 und nachgeschaltetem tail — abgelehnt, und er
# wiederholte ihn nicht in der freigegebenen Form; seine Abdeckungszeile nannte
# als Grund, Bash habe den Smoke-Test abgelehnt.
SMOKE_FORM_ZEILE=""
if [ -n "${TEAM_SMOKE_TEST:-}" ]; then
    SMOKE_FORM_ZEILE="
Den Smoke-Test lässt die CLI nur wörtlich so zu: ${TEAM_SMOKE_TEST}${TEAM_SMOKE_TEST_SCHNELL:+ oder ${TEAM_SMOKE_TEST_SCHNELL}} —
ohne weitere Schalter, ohne Umleitung und ohne nachgeschaltetes tail oder grep."
fi

PROMPT="$(team_briefing "$ROLLE")

Auftrag: $AUFTRAG
$SCOPE_LINE

$KONTROLLFLUSS_ZEILE

EISERNE REGEL: Du änderst NIEMALS Produktivcode (${TABU}). Schreiben darfst du
nur unter ${TEAM_TEST_ORDNER} (Reproducer, als erwartet rot markiert: in pytest xfail
mit strict=True) und ${TEAM_PLAN_ORDNER}. Du committest nicht.
${BESTAND_ZEILE}

Ausführen kannst du hier nur den Smoke-Test, git diff, git log, git show und das
Beutebuch-Werkzeug. Einen Reproducer oder Wegwerf-Test startest du nicht, und du
fragst auch nicht danach: Reproschritte stehen als Text im Fund, und was du nicht
ausgeführt hast, steht dort als Erwartung, nie als Beobachtung (Kit-BL-289).

Jeder Fund kommt ins Beutebuch ${TEAM_BEUTEBUCH} — hänge unter '## Funde' einen
Block ans Ende (nächste freie Nummer beginnt bei $NEXT_ID):
### HM-<Nr> — <Kurztitel>
- **Angreifer**: ${ROLLE^}
- **Schweregrad**: kritisch|hoch|mittel|klein
- **Status**: an Frank übergeben
- **Reproschritte**: 1. … 2. …
- **Erwartung**: …
- **Realität**: …
- **Reproducer-Test**: <Pfad in Backticks — Pflicht, ohne ihn nimmt Frank den Fund nicht an>

Drei Arten von Funden gehen nicht an Frank. Dort steht der Status auf offen, und
eine Zeile '- **Stand**: <JJJJ-MM-TT> — <was fehlt>' sagt, warum:
- Die Reproduktion ist selbst eine Messreihe (viele Läufe, minutenlanges Warten).
- Die Erwartung stellt einen Wert aus den Verträgen des Plans um (Kit-BL-351).
- Der Fix braucht einen Entscheid oder einen Lauf, den nur der Mensch liefern
  kann (Kit-BL-372).

In ${TEAM_TEST_ORDNER} legst du nur Reproducer an, jeden nach seinem Fund benannt
(test_hm<Nr>_<stichwort>). Hilfs- und Sondenskripte legst du nicht an
(Kit-BL-47): Du kannst sie hier weder ausführen noch löschen, und eine namenlose
Datei im Test-Ordner liest niemand wieder.

Findest du nichts, ändere keine Datei.
Lehnt die CLI ein Edit oder Write im Beutebuch oder im Test-Ordner ab, weiche
nicht auf Bash aus: Schreibe jeden Fundblock vollständig, samt
Reproducer-Zeile, in deine Abschlussantwort — dort holt ihn der Mensch ab
(Kit-BL-292).
Lehnt die CLI einen LESEbefehl ab, gib die Stelle nicht auf: Wiederhole ihn in
der freigegebenen Form — git diff, git log und git show ohne -C und ohne
vorangestelltes cd —, sonst mit Read, Grep oder Glob (Kit-BL-319). Wechsle nie
das Verzeichnis, weder mit cd noch mit Set-Location, auch nicht vor cat oder
grep: Die Shell steht in der Wurzel und bliebe danach für alle folgenden
Befehle im anderen Ordner.${SMOKE_FORM_ZEILE}
Nennt dein Auftrag nummerierte Fokus-Punkte, schließe die Abschlussantwort
mit EINER Abdeckungszeile je Punkt, in genau dieser Form:
ABDECKUNG <Nr>: Fund HM-<Nr> | geprüft, ohne Befund | teilweise geprüft — ungelesen: <Dateien> | nicht geprüft — <Grund>
Ein Punkt ohne Fund hinterlässt sonst keine Spur, und „nichts gefunden“ ist
von „zu vage gefragt“ nicht zu unterscheiden (Kit-BL-299). Was du nicht lesen
konntest, nennt die Zeile als ungelesen — nie „geprüft, ohne Befund“ für eine
Stelle, die du nicht gelesen hast. Das ist keine Datei —
die Read-Only-Grenze bleibt, wie sie ist.
Beende IMMER mit exakt: <promise>REDTEAM_SWEEP_COMPLETE</promise> — AUCH WENN
du einen Fund ins Beutebuch geschrieben hast; das Promise ist die
Sweep-Quittung, nicht der Fund-Beleg."

ALLOWED_TOOLS="$(team_allowed_tools redteam)"
team_guard_begin
RC=0
team_claude "$ROLLE" "$TEAM_MODEL_LOOP" "$OUT" "$PROMPT" \
    --permission-mode default \
    --allowedTools "$ALLOWED_TOOLS" \
    || RC=$?

# Linie 3: harte Durchsetzung der Read-Only-Grenze (chirurgisch). Läuft AUF
# JEDEM Pfad — auch 42-Pause und generischer Fehler (HM-18): team_claude ist
# kein atomarer Vorgang, Teil-Session-Seiteneffekte können bereits VOR einem
# Abbruch im Arbeitsverzeichnis liegen und müssen auch dann zurückgesetzt werden.
# BL-16 Ebene 2: Der Übergriff wird hier NICHT mehr sofort in einen Fehlschlag
# übersetzt — das Urteil fällt unten, wenn die Sweep-Quittung geprüft ist.
# Zurückgerollt und gemeldet hat team_guard_verify bereits.
GUARD_UEBERGRIFF=0
if ! team_guard_verify "$ROLLE" "$WHITELIST"; then
    GUARD_UEBERGRIFF=1
fi

if [ "$RC" -eq 42 ]; then
    # HM-27: der Guard oben resettet nur Pfade AUSSERHALB der Whitelist — ein
    # bereits geschriebener Beutebuch-Eintrag/Reproducer INNERHALB tests/|plans/
    # bliebe sonst als impliziter, nie verifizierter Fortschritt liegen. Analog
    # zum Exit-42-Pfad in frank.sh vor dem exit 42 verwerfen. (Der Zeiger
    # stand bis BL-114 als "frank.sh (Zeile 68)" hier und zeigte längst ins
    # Leere — BL-50-Bauart: Ein Name altert nicht, eine Zeilennummer schon.)
    echo "[$ROLLE] $(team_pause_grund) — Sweep pausiert. Kein Fehler, $STATE_FILE bleibt unverändert; halbfertige ${TEAM_TEST_ORDNER}/${TEAM_PLAN_ORDNER}-Seiteneffekte werden verworfen." >&2
    # BL-114: wie in axel.sh — der `git clean` war eingeschränkt, das
    # `git reset --hard` daneben nicht. Jetzt derselbe chirurgische Weg.
    team_rollback_rolle "$ROLLE" "$HEAD_HASH" - || true
    exit 42
elif [ "$RC" -ne 0 ]; then
    echo "[$ROLLE] Aufruf fehlgeschlagen." >&2
    exit 1
fi

# Budget: Harry/Marv sind read-only (nichts Bezahltes geht durch einen Abbruch
# verloren) → sofortiger Hard-Cap beim zentralen Soft-Cap-Wert, KEIN Soft-Fenster
# (team_budget_check ohne hard-limit; Stakeholder-Entscheid 2026-07-12, HM-32).
# Vor diesem Fix hatte redteam.sh GAR KEINEN Budget-Check — die Sweep-Kosten
# wurden nur angezeigt, nie gedeckelt.
ROLLE_BUDGET_USD="${ROLE_BUDGET_USD:-${TEAM_ROLE_BUDGET_USD}}"
BUDGET_RC=0
team_budget_check "$TEAM_LAST_COST" "$ROLLE_BUDGET_USD" "${ROLLE^} Sweep" || BUDGET_RC=$?
# BL-30: Der Deckel vernichtete die QUITTUNG, nicht die Arbeit — und liess
# damit genau das Einzige fallen, was er beschaedigen kann. Die Begruendung
# "read-only, es geht nichts Bezahltes verloren" stimmt fuer die FUNDE (die
# liegen uncommittet im Baum), nicht fuer den Zustandszeiger: Im Feld meldete
# Marvs Sweep is_error=false, subtype=success, Promise gesetzt und zwei sauber
# formatierte Funde — und wurde wegen 6,52 >= 5,00 als "ECHTER Fehler"
# abgebrochen. $STATE_FILE blieb stehen, ein Neustart haette dieselben 22
# Commits ein zweites Mal geprueft und ein zweites Mal bezahlt.
#
# Ein nachweislich ERFOLGREICHER Aufruf behaelt deshalb seinen Fortschritt: Der
# Lauf laeuft unten regulaer zu Ende (Zeiger, Commit, Bericht), die
# Ueberschreitung wird als Warnung ausgewiesen. Der Deckel bleibt voll
# wirksam — er verhindert den NAECHSTEN Aufruf, denn vollautomatik.sh liest den
# Kontostand vor jeder Runde. Das ist ausdruecklich KEIN Aufweichen des
# Read-Only-Guards und keine Soft-Cap-Ausweitung auf Harry/Marv.
BUDGET_UEBERSCHRITTEN=0
if [ "$BUDGET_RC" -ge 2 ]; then
    if team_result_meldet_erfolg "$TEAM_LAST_OUT" \
       && team_promise_in "$TEAM_LAST_OUT" "REDTEAM_SWEEP_COMPLETE"; then
        BUDGET_UEBERSCHRITTEN=1
        echo "[$ROLLE] Budget-Cap überschritten ($TEAM_LAST_COST USD ≥ $ROLLE_BUDGET_USD USD) — der Aufruf war aber nachweislich erfolgreich (Promise + sauberes Log)." >&2
        echo "  Der Fortschritt wird gebucht; der Deckel verhindert den NÄCHSTEN Aufruf, nicht diesen (Kit-BL-30)." >&2
    else
        echo "[$ROLLE] Budget-Hard-Cap überschritten — Abbruch (kein vollständiges Ergebnis; $STATE_FILE bleibt unverändert)." >&2
        exit 1
    fi
fi

if ! team_promise_in "$TEAM_LAST_OUT" "REDTEAM_SWEEP_COMPLETE"; then
    # Defensiv (Stufe 23, BL-16): Der Aufruf ist an dieser Stelle garantiert
    # NICHT is_error (team_claude hätte sonst schon oben abgebrochen), und ein
    # etwaiger Übergriff ausserhalb tests/|plans/ ist bereits zurückgerollt
    # (über sein Urteil entscheidet team_guard_urteil unten). Fehlt trotzdem das
    # Promise, zählt ein sauberer NEUER Beutebuch-Eintrag als erfolgreicher
    # Sweep — der Dreisatz (Fund im Beutebuch) ist die eigentliche Quittung, das
    # Promise nur eine (hier fehlende) Zusatzbestätigung.
    NEUER_FUND=0
    [ -n "$(git status --porcelain -- "$TEAM_BEUTEBUCH")" ] && NEUER_FUND=1
    [ "$($TEAM_BEUTEBUCH_TOOL next-id)" != "$NEXT_ID" ] && NEUER_FUND=1

    if [ "$NEUER_FUND" -eq 0 ]; then
        echo "[$ROLLE] Kein Sweep-Promise und kein neuer Fund — Log prüfen: $TEAM_LAST_OUT" >&2
        exit 1
    fi
    echo "[$ROLLE] WARNUNG: Sweep ohne Promise, aber sauberer Fund übergeben — als Erfolg gewertet; Prompt-Härtung siehe Stufe 23. Log: $TEAM_LAST_OUT" >&2
fi

# BL-16 Ebene 2: Das Ergebnis des Sweeps ist die Quittung — Promise oder (oben
# ersatzweise anerkannt) ein sauberer neuer Fund. Wer hier ankommt, hat sie
# geliefert; ein Guard-Übergriff kassiert dann den Übergriff, nicht den Sweep.
if ! team_guard_urteil "$ROLLE" "$GUARD_UEBERGRIFF" 1; then
    exit 1
fi

# BL-47 (Feld K29, 2026-08-10): Das ERGEBNIS zählen, nicht die Absicht
# behaupten. Ein Marv-Sweep über 9 Minuten und 3,14 USD committete eine einzige
# Sondendatei und keine Beutebuch-Zeile — Commit-Botschaft trotzdem „neue
# Funde/Reproducer", Protokollzeile „Funde committet. Übergabe an Frank."
# Damit ist „geprüft, nichts gefunden" von „nie fertig geworden" nicht mehr zu
# unterscheiden: Beides kostet gleich viel und sieht identisch aus. Die Zahl
# liegt vor — NEXT_ID vor dem Sweep gegen next-id danach —, sie wurde nur nie
# ausgewertet. Bei einer read-only-Rolle gibt es weder State-Wechsel noch
# Produktivdiff, an dem der Unterschied sonst auffiele.
NEXT_ID_NACHHER="$($TEAM_BEUTEBUCH_TOOL next-id)"
# BL-292: Abgelehnte Schreibversuche IM erlaubten Bereich heissen: Die Rolle
# DURFTE schreiben und KONNTE nicht. Im Feld standen danach vier Funde nur im
# `result`, und der Sweep meldete "Geprueft, keine neuen Funde". Ein solcher
# Sweep ist nicht sauber: Der Zeiger bleibt stehen (der Bereich gilt als
# ungeprueft), was geschrieben wurde, wird committet, und der Lauf endet laut.
# Gelesen wird das Log, das zaehlt (TEAM_LAST_OUT, HM-20): Nach einem
# API-Fallback oder 429-Neuversuch steht in $OUT nur der gescheiterte Aufruf.
VERWEIGERT="$($TEAM_KOSTEN_TOOL verweigert "$TEAM_LAST_OUT" \
    --ordner "$TEAM_PLAN_ORDNER" "$TEAM_TEST_ORDNER" 2>/dev/null || true)"
NEUE_FUNDE=$(( ${NEXT_ID_NACHHER#HM-} - ${NEXT_ID#HM-} ))
[ "$NEUE_FUNDE" -lt 0 ] && NEUE_FUNDE=0
if [ "$NEUE_FUNDE" -eq 1 ]; then
    FUND_TEXT="1 neuer Fund"
elif [ "$NEUE_FUNDE" -gt 1 ]; then
    FUND_TEXT="$NEUE_FUNDE neue Funde"
else
    FUND_TEXT="keine neuen Funde"
fi

# Whitelist-Änderungen deterministisch committen (der Angreifer selbst darf nicht).
[ -z "$VERWEIGERT" ] && echo "$HEAD_HASH" > "$STATE_FILE"
# BL-206 (Feld B): NAMENTLICH stagen statt den Ordner blanko. `git add
# <testordner>` nimmt jede untracked Datei darin mit — auch eine fremde, die
# schon vor dem Rollenstart dalag. Sie landete dann unter der Sweep-Botschaft,
# also unter einer Urheberschaft, die nicht stimmt. team_eigene_pfade schickt
# dieselbe Liste durch team_fremd_ausfiltern, den der Guard und der Rollback
# ohnehin benutzen; diese Stelle war die dritte mit derselben Zustaendigkeit
# und die einzige ohne den Filter.
EIGENE_PFADE="$(team_eigene_pfade "$TEAM_BEUTEBUCH" "$TEAM_TEST_ORDNER")"
if [ -n "$EIGENE_PFADE" ]; then
    ADD_PFADE=()
    while IFS= read -r PFAD; do
        [ -n "$PFAD" ] && ADD_PFADE+=("$PFAD")
    done <<< "$EIGENE_PFADE"
    # EIN Aufruf statt einer Schleife: Nimmt git einen der Pfade nicht an
    # (`git status --porcelain` zitiert Namen mit Sonderzeichen), soll gar
    # nichts gestaged sein statt die Haelfte — und der Lauf soll daran nicht
    # sterben, denn die Arbeit der Rolle ist zu diesem Zeitpunkt fertig.
    if ! git add -- "${ADD_PFADE[@]}"; then
        echo "[$ROLLE] WARNUNG: git add hat die eigenen Pfade nicht angenommen — nichts committet. Pfade:" >&2
        echo "$EIGENE_PFADE" >&2
    fi
    git commit -q -m "docs(beute): ${ROLLE^}-Sweep über $RANGE_DESC — $FUND_TEXT" || true
    if [ "$NEUE_FUNDE" -eq 0 ]; then
        # Der benannte Fall: geprüft, nichts gefunden — committet sind nur
        # Testdateien. Nicht "Funde committet", das war die Lüge im Feld.
        echo "[$ROLLE] Geprüft, KEINE neuen Funde ($TEAM_LAST_COST USD) — committet sind nur ${TEAM_TEST_ORDNER}-Dateien. Keine Übergabe an Frank."
    else
        echo "[$ROLLE] $FUND_TEXT committet ($TEAM_LAST_COST USD). Übergabe an Frank."
    fi
else
    echo "[$ROLLE] Geprüft, keine neuen Funde ($TEAM_LAST_COST USD). Sauber, nichts zu committen."
fi
# BL-30: Die Überschreitung bleibt die letzte Zeile des Laufs — sie soll im
# Protokoll stehen, auch wenn der Fortschritt gebucht wurde. Wer sie überliest,
# merkt es spätestens beim nächsten Aufruf: Der Kontostand deckelt ihn.
if [ "$BUDGET_UEBERSCHRITTEN" -eq 1 ]; then
    echo "[$ROLLE] ERINNERUNG: Dieser Sweep lag über dem Cap ($TEAM_LAST_COST USD ≥ $ROLLE_BUDGET_USD USD). Fortschritt ist gebucht, der nächste Aufruf ist gedeckelt." >&2
fi
# BL-319: Abgelehnte LESEbefehle machen den Sweep nicht unsauber — welche
# Stelle sie betreffen, steht nirgends. Aber eine Abdeckungszeile "geprueft,
# ohne Befund" daneben ist gegenzulesen: Im Feld meldete eine Rolle genau so
# einen Punkt, dessen Dateien sie nie gelesen hatte.
LESEN_ABGELEHNT="$($TEAM_KOSTEN_TOOL lesen-verweigert "$TEAM_LAST_OUT" 2>/dev/null || true)"
if [ -n "$LESEN_ABGELEHNT" ]; then
    echo "[$ROLLE] $(printf '%s\n' "$LESEN_ABGELEHNT" | wc -l | tr -d ' ') Lesebefehl(e) abgelehnt (Kit-BL-319) — was die Rolle dadurch nicht lesen konnte, steht womöglich nur im result. Abdeckungszeilen 'geprüft, ohne Befund' dort gegenlesen: $TEAM_LAST_OUT" >&2
    printf '%s\n' "$LESEN_ABGELEHNT" | head -5 | sed 's/^/  /' >&2
fi
if [ -n "$VERWEIGERT" ]; then
    echo "[$ROLLE] SWEEP NICHT SAUBER — die CLI hat Schreibversuche IM erlaubten Bereich abgelehnt (Kit-BL-292):" >&2
    printf '%s\n' "$VERWEIGERT" | sed 's/^/  /' >&2
    echo "  Funde stehen womöglich NUR im result des Logs: $TEAM_LAST_OUT" >&2
    echo "  Dort lesen und ins Beutebuch übertragen. $STATE_FILE bleibt stehen — der Bereich gilt als ungeprüft." >&2
    exit 1
fi
exit 0
