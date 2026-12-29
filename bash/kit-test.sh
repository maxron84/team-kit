#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: kit-test.ps1
# kit-test.sh — Selbstverifikation des Kits (BL-6).
#
# Aufruf:  ./kit-test.sh [--behalten] [weitere pytest-Argumente]
#
#   --behalten   Das Wegwerf-Repo nach dem Lauf NICHT löschen (Fehlersuche).
#
# WARUM ES DIESES SKRIPT GIBT
#
# Die Regressionstests unter team/tests/ (Stand 2026-08-21: 590 Fälle in 84 Dateien)
# setzen die INSTALLIERTE Ablage voraus: Entrypoints in der Repo-Wurzel,
# CLAUDE.md und team.config.sh mit gefüllten Platzhaltern. Im Kit-Repo liegen
# sie unter bash/entry/, pwsh/entry/ und bootstrap/ — `pytest geteilt/tests`
# schlägt hier deshalb fehl (Stand 2026-08-21: 21 Fehler, 490 grün, 79 über-
# sprungen — dieselben 21 wie vor dem Bahn-Umzug), ohne dass
# irgendetwas kaputt wäre. Ergebnis: Ein im Kit committeter Fix war bis zur
# nächsten Feldinstallation ungeprüft. Genau so ging BL-1 (tote Fixphase) durch
# drei Releases.
#
# Statt die Tests layout-agnostisch zu machen, prüft dieses Skript dort, wo die
# Tests gelten: in einer echten Installation. Das prüft den Installer gleich mit.
#
# Die Suite läuft dabei in VIER Konfigurationen: im Auslieferungszustand
# (Schritt 4), mit angepasster Konfiguration (5), mit verdrehten Sprachmarken
# (5b) und als gealtertes Bestandsprojekt nach einem Update (5c); dazu die Suite
# der Werkbank mit --lokal (5d). Der zweite Lauf ist die Lehre aus BL-58 — eine
# frische Installation trägt dieselben Werte wie die Bibliothek, dort fällt eine
# falsch gesetzte Messstelle nie auf.
#
# Mit pytest-xdist (Debian: python3-pytest-xdist) laufen die Tests auf mehrere
# Prozesse verteilt, wie beim Installer (Kit-BL-685): rund zehn Minuten statt
# gut einer halben Stunde.
#
# Schritt 9 prüft die Stufe DAVOR: die Einrichtungsroutine (kit-einrichten.sh,
# scripts/, .gitattributes). Sie liegt vor install.sh — wer sie kaputt
# ausliefert, blockiert den Einstieg, bevor die Schritte 1–8 überhaupt zum
# Tragen kommen. Geprüft wird mit --nur-pruefen; das fasst nichts an.
#
# Das Zielrepo ist ein frisches mktemp-Verzeichnis — ein Wegwerf-Repo im Sinne
# der README-Regel "Guard-Tests nie im echten Projekt". Es wird am Ende
# gelöscht (außer bei --behalten). Dieses Skript ruft KEINE Agenten-CLI auf und
# kostet daher nichts.
set -euo pipefail

# suite_mitschnitt: Faehrt die Suite eines Wegwerf-Repos und zeigt sie
# GLEICHZEITIG auf dem Bildschirm und im Log (BL-179, Bauart aus BL-176).
#
# Vorher ging alles nur ins Log. Stufe 8 ist mit rund 55 Minuten die schwerste
# des Selbsttests, und zwei ihrer Suite-Laeufe standen darin still — wer
# zusieht, sieht minutenlang nichts und kann einen laufenden Selbsttest nicht
# von einem haengenden unterscheiden. Genau die Frage hat BL-176 ausgeloest.
#
# PYTHONUNBUFFERED, weil Python in eine Pipe blockweise puffert; das Log bleibt
# ROH, damit die grep-Auswertungen der Aufrufer unveraendert lesen; und der
# Exit-Code ueberlebt die Pipe ueber das oben gesetzte `set -o pipefail`.
suite_mitschnitt() {
    local log="$1"; shift
    PYTHONUNBUFFERED=1 PYTHONPATH="$PLUGIN" "$@" -m pytest team/tests -q "${VERTEILT[@]}" 2>&1 \
        | tee "$log" | sed 's/^/      /'
}
# Kit-BL-524 (Welle S54): dasselbe fuer die Suite der Werkbank in der Installation;
# sie lief bis dahin vollstaendig ins Log (BL-179 sah nur team/tests und geteilt/tests).
werkbank_mitschnitt() {  # werkbank_mitschnitt <logpfad> <python> <testdateien oder schalter…>
    local log="$1" python="$2"; shift 2
    PYTHONUNBUFFERED=1 PYTHONPATH="$PLUGIN" "$python" -m pytest -q -p no:cacheprovider "${VERTEILT[@]}" "$@" 2>&1 \
        | tee "$log" | sed 's/^/      /'
}
team_test() {  # die Suite ueber den Einstieg, den auch der Anwender faehrt
    PYTHONPATH="$PLUGIN" ./team-test.sh "${VERTEILT[@]}" "${PYTEST_ARGS[@]}"
}
# Seit der Bahn-Trennung liegt dieses Skript unter bash/. Gearbeitet wird
# weiterhin von der KIT-WURZEL aus — alle Pruefungen unten nennen ihre
# Pfade bahnweise (bash/, pwsh/, geteilt/), und genau das ist der Punkt:
# Laege eines Tages ein .ps1 unter bash/, fiele es hier sofort auf.
cd "$(dirname "$0")/.."
KIT="$(pwd)"

BEHALTEN=0
PYTEST_ARGS=()
# BL-223: --hilfe abfangen, den Rest an pytest durchreichen.
#
# Warum hier eine EIGENE Fassung statt team_hilfe_kopf aus der Bibliothek:
# Diese Datei sourct team/lib.sh bewusst nicht. Sie ist der Testlaeufer und
# muss auch dann noch laufen, wenn die Bibliothek oder die Konfiguration
# kaputt ist — genau dann will man sie fahren. Sechs Zeilen Doppelung sind
# hier billiger als die Kopplung.
#
# Abgefangen wird NUR `--hilfe`: --help und -h gehoeren pytest, das dafuer
# eine eigene, bessere Hilfe hat. Ein Riegel gegen unbekannte Argumente waere
# hier falsch — er faenge genau die Argumente, wegen derer es die Durchreiche
# gibt.
if [ "${1:-}" = "--hilfe" ]; then
    # Erst der Pfad, wie er dasteht, dann der Basename: kit-test.sh liest
    # seine Argumente VOR dem `cd`, team-test.sh danach. Eine der beiden
    # Formen trifft immer, und die Probe kostet nichts.
    _selbst="${BASH_SOURCE[0]}"
    [ -f "$_selbst" ] || _selbst="$(basename "$_selbst")"
    sed -n '3,${
        /^#/!q
        s/^# \{0,1\}//
        p
    }' "$_selbst"
    exit 0
fi

for arg in "$@"; do
    case "$arg" in
        --behalten) BEHALTEN=1 ;;
        *)          PYTEST_ARGS+=("$arg") ;;
    esac
done

rot()  { printf '\033[31m%s\033[0m\n' "$*"; }
gruen(){ printf '\033[32m%s\033[0m\n' "$*"; }
# gelb wurde in Schritt 6 aufgerufen, ohne je definiert zu sein. Der Aufruf
# steht im Fehlerzweig der Abgleich-Pfad-Erkennung — bei `set -e` hätte dort
# statt der Meldung ein "command not found" mit Exit 127 gestanden, also
# ausgerechnet dann, wenn das Skript etwas erklären wollte.
gelb() { printf '\033[33m%s\033[0m\n' "$*"; }
kopf() { printf '\n\033[1m%s\033[0m\n' "$*"; }

# wegwerf_repo <pfad> — legt ein Wegwerf-Repo an und gibt ihm SOFORT eine
# lokale Identität. Beides gehört zusammen, und genau deshalb ist es eine
# Funktion und keine Konvention: Die Absicht stand als Kommentar in Schritt 1
# ("damit der Lauf auch ohne globale Git-Config committen kann") und wurde an
# drei von sechs Stellen nicht befolgt (BL-157). Ein Repo ohne Identität ist
# stumm, bis jemand committet — dann stirbt der Lauf mit Exit 128, VOR der
# ersten Prüfung, mit einer git-Meldung, die wie ein kaputtes Kit aussieht.
# Getroffen wird davon bevorzugt eine frisch aufgesetzte Maschine, also der
# Erstlauf. Ein `git init` von Hand ist in dieser Datei ab jetzt ein Fehler.
wegwerf_repo() {
    mkdir -p "$1"
    git -C "$1" init -q
    git -C "$1" config user.email "kit-test@localhost"
    git -C "$1" config user.name  "Kit-Selbsttest"
}

# Und der Waechter dazu, denn ein Satz im Kommentar ist genau das, woran
# BL-157 gescheitert ist: Die Absicht stand da, durchgesetzt hat sie niemand.
# Geprueft wird die GATTUNG — jede Zeile, die ein Repo anlegt —, nicht eine
# Liste der bekannten Stellen; eine Liste veraltet mit der naechsten dazu
# geschriebenen. Erlaubt ist genau eine solche Zeile: die im Helfer oben.
#
# Das Muster verlangt `init` als UNTERBEFEHL, direkt hinter dem optionalen
# `-C <pfad>`. Die lockere Fassung (`git -C .+ init`) schlug an
# `git -C "$E_ZIEL" commit -q --allow-empty -m init` an — an einer
# Commit-NACHRICHT also, und damit an einer voellig korrekten Zeile. Ein
# Waechter mit Fehlalarmen wird abgeschaltet statt befolgt (BL-143).
EIGENE_INITS="$(grep -cE '^[[:space:]]*git( +-C +[^ ]+)? +init([[:space:]]|$)' "${BASH_SOURCE[0]}" || true)"
if [ "$EIGENE_INITS" -ne 1 ]; then
    rot "FEHLER im Selbsttest selbst: $EIGENE_INITS Stellen legen ein Repo an."
    echo "  Erlaubt ist nur wegwerf_repo() — ein Repo ohne lokale Identitaet" >&2
    echo "  toetet den Lauf mit Exit 128, sobald jemand darin committet (BL-157)." >&2
    exit 2
fi

# KIT_PYTHON: der Name, unter dem Python auf DIESER Maschine antwortet.
#
# BL-137. BL-131 hat den festen `python3` aus lib.sh, der Konfigurationsvorlage
# und install.sh geholt, BL-133 aus den Entrypoints. Die WERKZEUGE DES KITS
# SELBST — dieses Skript und kit-einrichten.sh — standen auf keiner der beiden
# Listen, und zwar mit derselben Begruendung wie damals: "die faehrt ja nur
# unter Linux".
#
# Sie faehrt hier nicht unter Linux. Unter Git for Windows ist `python3` der
# App-Execution-Alias aus dem Microsoft Store: Er startet, meldet "Python was
# not found" und endet mit 49. Die Wirkung ist dieselbe wie ueberall sonst in
# dieser Reihe — nur an der teuersten Stelle: Die Selbstverifikation des Kits
# war auf einer Windows-Maschine ueberhaupt nicht fahrbar. Wer dort etwas am
# Kit aendert, hat gar keine Moeglichkeit, es zu pruefen; "ungeprueft" ist der
# Zustand, aus dem im Feld die teuren Fehler kommen.
#
# Reihenfolge und Probe sind zeichengleich mit finde_python() in install.sh und
# Finde-Python in install.ps1: Unter Windows `python` VOR `python3`, sonst
# umgekehrt, und geprueft wird START UND VERSION — `command -v` allein findet
# auch den Store-Alias (Lehre BL-122).
kit_python() {
    local kandidaten="python3 python py"
    case "$(uname -s 2>/dev/null)" in
        MINGW*|MSYS*|CYGWIN*|Windows*) kandidaten="python python3 py" ;;
    esac
    local py
    for py in $kandidaten; do
        command -v "$py" >/dev/null 2>&1 || continue
        if "$py" -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 11) else 1)' \
                >/dev/null 2>&1; then
            printf '%s' "$py"; return 0
        fi
    done
    return 1
}

if ! KIT_PYTHON="$(kit_python)"; then
    rot "FEHLER: Kein lauffaehiges Python 3.11+ gefunden."
    echo '  Geprueft wurde START UND VERSION, nicht blosse Anwesenheit: Unter' >&2
    echo '  Windows ist "python3" der App-Execution-Alias aus dem Microsoft' >&2
    echo '  Store. Er beantwortet "command -v", ohne einen Interpreter zu' >&2
    echo '  starten (Lehre BL-122).' >&2
    exit 2
fi

# BL-137, zweite Haelfte: pytest wird AUFGELOEST, nicht vorausgesetzt.
#
# Hier stand `command -v pytest`. Das ist genau das Anti-Muster, gegen das
# BL-124 steht: `pip install --user pytest` legt die ausfuehrbare Datei in
# ein Scripts-/bin-Verzeichnis, das oft NICHT im PATH steht — pip warnt beim
# Installieren sogar davor. Das Modul ist dann installiert, `command -v`
# findet trotzdem nichts, und dieses Skript empfahl daraufhin genau die
# Installation, die den Zustand erzeugt hatte. Auf der Windows-Maschine war
# das der ZWEITE Grund, warum die Selbstverifikation der Bash-Bahn dort nicht
# fahrbar war — noch vor der ersten Pruefung.
#
# Der Weg ueber den Interpreter findet es in beiden Faellen und benutzt
# garantiert DASSELBE Python wie die uebrigen Kit-Werkzeuge.
if ! "$KIT_PYTHON" -m pytest --version >/dev/null 2>&1; then
    rot "pytest nicht gefunden — die Selbstverifikation braucht es."
    echo "  Gesucht wurde als MODUL: $KIT_PYTHON -m pytest" >&2
    echo "  Installation: $KIT_PYTHON -m pip install --user pytest" >&2
    exit 2
fi

# Kit-BL-685 (Welle S99): verteilt mit demselben Plugin wie der Installer. Wer
# PYTEST_ADDOPTS selbst setzt, verteilt selbst; ohne xdist bleibt es beim alten.
PLUGIN="" VERTEILT=()
if [ -z "${PYTEST_ADDOPTS:-}" ] && PROZESSE="$("$KIT_PYTHON" -c \
        'import os, xdist; print(min(8, (os.cpu_count() or 1) // 2))' 2>/dev/null)" && [ "$PROZESSE" -ge 2 ]; then
    PLUGIN="$KIT/geteilt/werkbank/pytest_plugin"
    VERTEILT=(-p kit_verteilt -n "$PROZESSE" --dist loadfile -o tmp_path_retention_policy=failed)
fi

ZIEL="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-selbsttest.XXXXXX")"
BESTAND=""   # Schritt 5c (BL-307): die gealterte Kopie
LOKAL_ZIEL="" # Schritt 5d (Skizze H, Welle S5a): die Installation mit --lokal
aufraeumen() {
    if [ "$BEHALTEN" -eq 1 ]; then
        printf '\nWegwerf-Repo behalten: %s\n' "$ZIEL"
        if [ -n "$BESTAND" ]; then
            printf 'Bestandsprojekt behalten: %s\n' "$BESTAND"
        fi
        if [ -n "$LOKAL_ZIEL" ]; then
            printf 'Installation mit --lokal behalten: %s\n' "$LOKAL_ZIEL"
        fi
    else
        rm -rf "$ZIEL"
        if [ -n "$BESTAND" ]; then
            rm -rf "$BESTAND" "$BESTAND.log"
        fi
        if [ -n "$LOKAL_ZIEL" ]; then
            rm -rf "$LOKAL_ZIEL" "$LOKAL_ZIEL.log"
        fi
    fi
}
trap aufraeumen EXIT

kopf "1/11 — Wegwerf-Repo anlegen"
wegwerf_repo "$ZIEL"
gruen "  ✓ $ZIEL"

# BL-195: Die Installer- und Update-Aufrufe unten laufen mit
# --ohne-selbsttest — bis auf den ERSTEN in Schritt 2. Dort haengt BL-127:
# Der Selbsttest des INSTALLERS muss seine Regressionstests wirklich fahren,
# und diese Zusicherung darf ein Laufzeit-Schalter nicht aushebeln. Die zweite
# Ausnahme ist Schritt 5c (BL-307): Dort IST der Selbsttest des Updates die
# Pruefung — er laeuft in einem Bestandsprojekt, das keine andere Stufe kennt.
#
# Alle weiteren wiederholen ihn nur. Bei rund 19 Minuten je Durchgang war das
# der groesste einzelne Posten in der Laufzeit dieses Skripts.
kopf "2/11 — Kit installieren (nicht-interaktiv)"
# Ohne TEAM_INIT_*-Vorgaben: genau die Defaults, die ein Anwender bekäme.
if ! bash "$KIT/bash/install.sh" "$ZIEL" --nicht-interaktiv > "$ZIEL/.install.log" 2>&1; then
    rot "  ✗ install.sh schlug fehl:"
    tail -20 "$ZIEL/.install.log" >&2
    exit 1
fi
gruen "  ✓ $(grep -oE 'Fertig — [0-9]+ Dateien geschrieben' "$ZIEL/.install.log" | head -1)"

# BL-127: Der Selbsttest des Installers MUSS seine Regressionstests gefahren
# haben. Er meldete "pytest nicht gefunden — übersprungen", weil team_pytest()
# innerhalb des --update-Blocks definiert war und auf dem Erstinstallations-
# Pfad nie zur Ausfuehrung kam. Eine uebersprungene Pruefung sieht in gelb
# fast aus wie eine bestandene; gemerkt hat es niemand, weil kein Schritt
# nachsah. Jetzt sieht einer nach.
#
# BL-348: Gelesen werden die DREI Zeilen des Installers, nicht nur die
# gruene. Vorher hiess jede andere Lage "NICHT gefahren" — auch ein Lauf, der
# gefahren war und rot endete ("nicht vollständig grün — Log: …"). Wer der
# Meldung folgte, suchte am Installer statt in der Suite, und ein einziger
# roter Test beendete den Selbsttest hier. Rot bleibt rot, heisst aber
# "gefahren, aber rot", nennt die roten Faelle, und der Lauf faehrt weiter wie
# kit-test.ps1 (Entscheid des Owners, 2026-12-04): Die uebrigen Schritte
# liefern unabhaengige Befunde. Die rote Zeile wird ZUERST gefragt — im Log
# eines roten Laufs kann der Text der gruenen in einem Traceback stehen.
SELBSTTEST_ROT=0
INSTALL_LOG_TEXT="$(sed 's/\x1b\[[0-9;]*m//g' "$ZIEL/.install.log")"
if grep -q 'Regressionstests nicht vollständig grün' <<<"$INSTALL_LOG_TEXT"; then
    rot "  ✗ Der Selbsttest des Installers hat seine Regressionstests gefahren, aber rot"
    grep -E '^[[:space:]]*(FAILED|ERROR) ' <<<"$INSTALL_LOG_TEXT" \
        | sed 's/^[[:space:]]*/      /' | head -20 || true
    echo "      Weiter mit den übrigen Schritten; das Ergebnis bleibt rot (BL-348)."
    SELBSTTEST_ROT=1
elif grep -q 'Regressionstests grün' <<<"$INSTALL_LOG_TEXT"; then
    gruen "  ✓ und der Selbsttest hat seine Regressionstests wirklich gefahren"
else
    rot "  ✗ Der Installer hat seine Regressionstests NICHT gefahren"
    grep -iE 'pytest|Regressionstests' <<<"$INSTALL_LOG_TEXT" | head -3 || true
    exit 1
fi

# Die Zahl steht auch in der Doku — und stand dort jahrelang falsch (75 statt
# 117). Eine Zahl, die niemand nachrechnet, veraltet lautlos und liest sich
# trotzdem wie eine Zusicherung. Jetzt rechnet der Installer sie vor und der
# README muss mitziehen.
# Inline statt ueber pruefe(): Die Helfer sind hier noch nicht definiert.
GESCHRIEBEN_IST="$(grep -oE 'Fertig — [0-9]+ Dateien' "$ZIEL/.install.log" \
                   | head -1 | grep -oE '[0-9]+')"
README_NENNT="$(grep -c "$GESCHRIEBEN_IST Dateien" "$KIT/README.md" || true)"
if [ "$README_NENNT" = "2" ]; then
    gruen "  ✓ README nennt dieselbe Dateizahl ($GESCHRIEBEN_IST) an beiden Stellen"
else
    rot "  ✗ README nennt nicht $GESCHRIEBEN_IST Dateien (gefunden: $README_NENNT von 2)"
    echo "      Der Installer schreibt $GESCHRIEBEN_IST Dateien. Eine Zahl, die"
    echo "      niemand nachrechnet, veraltet lautlos und liest sich trotzdem"
    echo "      wie eine Zusicherung — sie stand jahrelang auf 75."
    exit 1
fi

# BL-121: Der Produktivcode-Ordner muss NACH der Installation existieren.
# Vorher wurde sein Name nur eingesetzt — in die Guard-Grenze, in den
# Pruefumfang, in die Briefings der drei Read-Only-Rollen —, aber nie geprueft
# und nie angelegt. Das Red Team prueft dann einen leeren Suchraum und der
# erste Bericht meldet "sauber" ueber nichts.
#
# Drei Zusicherungen, und die dritte ist die, die im Feld gebrochen waere:
# Ein LEERER Ordner ist fuer Git nicht vorhanden. Der Schritt direkt nach der
# Installation heisst "Committen, VOR dem ersten Guard-Lauf" — ohne
# Platzhalterdatei waere der Ordner nach dem naechsten Klon wieder weg.
if [ ! -d "$ZIEL/src" ]; then
    rot "  ✗ Produktivcode-Ordner src/ fehlt nach der Installation (BL-121)"
    exit 1
fi
if [ ! -f "$ZIEL/src/.gitkeep" ]; then
    rot "  ✗ src/ ist leer und ohne .gitkeep — der Ordner faellt beim ersten Commit weg"
    exit 1
fi
gruen "  ✓ Produktivcode-Ordner src/ angelegt, mit .gitkeep"

# Und dasselbe mit einem NICHT vorgegebenen Namen: An src/ ist nichts
# besonderes, der Fehler traf jeden eingegebenen Ordner. Eigenes Wegwerf-Repo,
# damit die Hauptinstallation unberuehrt bleibt.
ZIEL2="$(mktemp -d -t team-kit-bl121.XXXXXX)"
wegwerf_repo "$ZIEL2"
if ! TEAM_INIT_PRODUKTIVCODE="quelle/" bash "$KIT/bash/install.sh" "$ZIEL2" --ohne-selbsttest \
        --nicht-interaktiv > "$ZIEL2/.install.log" 2>&1; then
    rot "  ✗ install.sh mit TEAM_INIT_PRODUKTIVCODE schlug fehl:"
    tail -20 "$ZIEL2/.install.log" >&2
    exit 1
fi
if [ ! -d "$ZIEL2/quelle" ]; then
    rot "  ✗ Eigener Produktivcode-Ordner 'quelle/' wurde nicht angelegt (BL-121)"
    exit 1
fi
if ! grep -q 'ohne Rueckfrage, aber nicht ohne Ansage' "$ZIEL2/.install.log"; then
    rot "  ✗ Der Installer legt 'quelle/' still an — nicht-interaktiv darf er das,"
    echo "      aber nicht wortlos. Die Ansage fehlt im Log."
    exit 1
fi
# Die Commit-Probe gehoert hierher und nicht ins Haupt-Repo: Ein Commit dort
# wuerde den Git-Stand veraendern, gegen den die spaeteren Stufen pruefen.
git -C "$ZIEL2" add -A >/dev/null 2>&1
git -C "$ZIEL2" commit -q -m "test: Installationsstand" >/dev/null 2>&1
if ! git -C "$ZIEL2" ls-files --error-unmatch quelle/.gitkeep >/dev/null 2>&1; then
    rot "  ✗ 'quelle/' hat den Commit nicht ueberlebt — genau der Fall, den"
    echo "      .gitkeep verhindern soll (BL-121)."
    exit 1
fi
rm -rf "$ZIEL2"
gruen "  ✓ Eigener Ordnername wird ebenso angelegt, angesagt und ueberlebt den Commit"

kopf "3/11 — Ungefüllte Platzhalter suchen"
# Ein übrig gebliebenes {{...}} heißt: Der Installer kennt die Datei nicht oder
# der Platzhalter wurde umbenannt. Beides fällt sonst erst im Feld auf, wo die
# Briefings die Pfade des Ursprungsprojekts nennen würden — falsche Guard-Grenze.
# __pycache__ ausgenommen: Dort liegt kompilierter Bytecode, den der Testlauf
# eine Zeile weiter unten selbst erzeugt — kein ausgeliefertes Dokument, in dem
# ein Platzhalter je gefuellt wuerde. Und er ist eine Falschmeldungsquelle: Der
# Compiler faltet benachbarte String-Literale zu einer Konstanten zusammen, so
# dass ein Test, der die Marke bewusst ZERLEGT schreibt, im .pyc trotzdem
# wieder als Fund erscheint (aufgefallen an test_bl131). Die Zusicherung
# betrifft den Quelltext; dort greift sie unveraendert.
RESTE="$(grep -rlE '\{\{[A-Z_]+\}\}' "$ZIEL" \
           --exclude-dir=.git --exclude-dir=__pycache__ \
           --exclude=.install.log 2>/dev/null || true)"
if [ -n "$RESTE" ]; then
    rot "  ✗ Ungefüllte Platzhalter in:"
    echo "$RESTE" | sed 's|^|      |' >&2
    exit 1
fi
gruen "  ✓ keine"

kopf "4/11 — Regressionstests in der Installation, mitten in einer Kaskade"
# Vor dem Testlauf committen — dieselbe Reihenfolge, die TEAM.md dem Anwender
# vorschreibt. Ein Test, der den Git-Zustand liest, sieht damit den echten.
git -C "$ZIEL" add -A
git -C "$ZIEL" commit -q -m "chore: T.E.A.M. eingerichtet"

cd "$ZIEL"
# BL-226: gegen ein Projekt MIT LAUFENDER KASKADE. Das ist die Luecke, durch
# die BL-220 ins Feld gekommen ist:
#
# In Schritt 2 lief die Suite schon einmal, in einer FRISCHEN Installation (seit
# Welle S99 steht sie hier deshalb nicht noch einmal ohne Kaskade).
# Dort gibt es keine `.ralph-plan`, keinen `.ralph-state`, kein gewachsenes
# Ledger — also genau die Zustaende nicht, in denen ein Feldprojekt jeden Tag
# steht. Ein Fix, der Projektzustand liest, ist hier deshalb strukturell
# ungeprueft: BL-220 hielt die uebergebene Kaskadennummer gegen `.ralph-plan`,
# war in der Wegwerf-Installation gruen, und legte beim ersten `--update` in
# einem echten Projekt 25 Testfaelle um.
#
# Der Zustand wird MINIMAL gesetzt und wieder weggeraeumt: Was ein
# Feldprojekt hat, ist der Zeiger, nicht ein ganzer Verlauf. Die Plandatei
# wird mit angelegt, damit der Zeiger nicht ins Leere zeigt.
mkdir -p plans
: > "plans/ralph-kaskade-13-selbsttest.md"
echo "plans/ralph-kaskade-13-selbsttest.md" > .ralph-plan
echo "13" > .ralph-state
# BL-59: `RC=$?` IM then-Zweig eines `if ! cmd` liest immer 0 — das `!` hat den
# Status schon umgedreht. Das Gate schrieb also "FEHLGESCHLAGEN (Exit 0)" und
# beendete sich mit genau diesem Exit 0: rot auf dem Bildschirm, grün für jeden
# Aufrufer. Gefunden bei der Gegenprobe zu Schritt 5, wo dieselbe Zeile stand.
RC=0
team_test || RC=$?
rm -f .ralph-plan .ralph-state "plans/ralph-kaskade-13-selbsttest.md"
if [ "$RC" -ne 0 ]; then
    rot "
✗ Kit-Selbstverifikation FEHLGESCHLAGEN (Exit $RC)."
    echo "  War Schritt 2 gruen, liest ein Fix den Zustand des Projekts: Bis BL-226" >&2
    echo "  war das hier strukturell ungeprueft, genau so kam BL-220 ins Feld." >&2
    [ "$BEHALTEN" -eq 0 ] && echo "  Mit --behalten erneut laufen lassen, um im Repo nachzusehen." >&2
    exit "$RC"
fi
gruen "  ✓ Suite gruen, auch mit gesetztem .ralph-plan und .ralph-state"

# Die beiden Zahlen, die im README stehen — nachgerechnet statt geglaubt.
# "62 Testdateien" und "369 Tests" standen dort, waehrend es 65 und 476 waren.
# Eine Zahl, die niemand nachrechnet, veraltet lautlos und liest sich trotzdem
# wie eine Zusicherung (dieselbe Klasse wie die 75 Dateien in Schritt 2).
#
# Bewusst NICHT aus der Ausgabe von team-test.sh gezogen: Deren Exit-Code
# traegt das Ergebnis des ganzen Schritts, und eine Pipeline davor hat schon
# einmal genau diesen Code verschluckt (BL-59). Ein eigener collect-only-Lauf
# kostet eine Sekunde und fasst nichts an.
T_DATEIEN="$(ls "$ZIEL"/team/tests/test_*.py | wc -l | tr -d ' ')"
T_FAELLE="$("$KIT_PYTHON" -m pytest "$ZIEL/team/tests" --collect-only -q 2>/dev/null \
            | tail -1 | grep -oE '^[0-9]+' || true)"
# Geprueft wird die GATTUNG, nicht die Abschrift: JEDE Zahl im README, die
# eine Testzahl behauptet, und JEDER Pfad, den es nennt. Der Vorlaeufer hier
# kannte zwei feste Formulierungen — und uebersah deshalb wochenlang ein
# drittes "369 Regressionstests" in freier Prosa, also genau die Zahl, vor der
# der Kommentar oben warnt. Dieselbe Klasse beim Pfad: Der alte Waechter
# verbot NAMENTLICH den Autorenmaschinen-Pfad und konnte einen neuen falschen
# (`bash scripts/team-auth-setup.sh`) nicht sehen. Jetzt wird positiv geprueft.
if ! "$KIT_PYTHON" "$KIT/geteilt/kit-readme-pruefen.py" \
        --faelle "$T_FAELLE" --testdateien "$T_DATEIEN" --dateien "$GESCHRIEBEN_IST"; then
    rot "  ✗ Das README steht gegen die frische Installation."
    echo "      Gemessen wurde an einer FRISCHEN Installation, nicht am Repo." >&2
    echo "      Die genannten Stellen im README nachziehen." >&2
    exit 1
fi
gruen "  ✓ README: Zahlen gemessen ($T_DATEIEN Dateien, $T_FAELLE Fälle), Pfade existieren"

# Gegenprobe: Ein Waechter, der nie rot wird, sichert nichts ab — er
# beschreibt nur, was ohnehin gilt (Bauart BL-14). Beide Gattungen einzeln
# zurueckgedreht, an einer KOPIE; das Repo wird dabei nicht angefasst.
GEGEN="$ZIEL/.readme-gegenprobe.md"
sed "s/$T_FAELLE Regressionstests/1 Regressionstests/" "$KIT/README.md" > "$GEGEN"
if "$KIT_PYTHON" "$KIT/geteilt/kit-readme-pruefen.py" --readme "$GEGEN" \
        --faelle "$T_FAELLE" --testdateien "$T_DATEIEN" --dateien "$GESCHRIEBEN_IST" \
        >/dev/null 2>&1; then
    rot "  ✗ Gegenprobe: eine verfaelschte Testzahl blieb unbemerkt."
    exit 1
fi
sed 's#bash/scripts/team-auth-setup.sh#scripts/team-auth-setup.sh#' "$KIT/README.md" > "$GEGEN"
if "$KIT_PYTHON" "$KIT/geteilt/kit-readme-pruefen.py" --readme "$GEGEN" \
        --faelle "$T_FAELLE" --testdateien "$T_DATEIEN" --dateien "$GESCHRIEBEN_IST" \
        >/dev/null 2>&1; then
    rot "  ✗ Gegenprobe: ein toter Pfad im README blieb unbemerkt."
    exit 1
fi
rm -f "$GEGEN"
gruen "  ✓ Gegenprobe: verfaelschte Zahl und toter Pfad werden beide rot"

# BL-58: Schritt 4 prüft die Installation im AUSLIEFERUNGSZUSTAND — dort trägt
# team.config.sh genau die Werte, die auch in team/lib.sh als Default stehen.
# Ein Test, der eine Kit-Zusicherung am AUFGELÖSTEN Wert misst statt an der
# Bibliothek, ist deshalb hier grün, obwohl er die falsche Stelle misst. Rot
# wird er erst in einem Feldprojekt, das seine Werte angepasst hat — also an dem
# einen Ort, an dem niemand mehr auf einen Kit-Test schaut.
#
# Genau so ging BL-58 durch: `test_zentrale_defaults` las den Soft-Cap per
# `source team/lib.sh` — und lib.sh sourct in ihren ersten Zeilen selbst die
# team.config.sh des Projekts. Der Test las damit den Projektwert und behauptete,
# den Bibliotheks-Default zu prüfen. Im Kit und in jeder frischen Installation
# grün, im Feld rot, sobald dort ein Cap regelkonform angehoben wurde.
#
# Dieser Schritt ist die fehlende Messstelle: dieselbe Suite ein zweites Mal,
# gegen eine Installation, in der die zum Verstellen GEDACHTEN Werte verstellt
# SIND. Verstellt wird nur, wozu team.config.sh an Ort und Stelle einlädt —
# Caps ("lieber großzügig ansetzen"), Commit-Präfixe, mehrere Domänen. Pfade
# und Ordner bleiben unangetastet: Die sind die Ablage, gegen die die Tests
# gelten dürfen, nicht der Regler, an dem ein Projekt dreht.
#
# BL-262: Verstellt werden BEIDE Konfigurationen, mit denselben Paaren wie
# kit-test.ps1 Schritt 6. Bis dahin verstellte diese Stufe nur team.config.sh —
# ein Rest aus der Zeit mit einer Bahn. Seit dem Gleichstandstest aus BL-117
# (2026-08-26) vergleicht die Suite die Prompts BEIDER Bahnen am Lauf: Wo pwsh
# liegt, stand dann `fix(qa)` gegen `fix(uat)`, der Fall wurde rot, und der
# Selbsttest brach hier ab, bevor die Stufen 6–11 liefen. Auf einem Wirt ohne
# pwsh ueberspringt sich der Fall — die Luecke war genau dort unsichtbar, wo
# sie nicht zuschlug. Die pwsh-Fassung hatte sie am selben Tag geschlossen.
kopf "5/11 — Regressionstests unter angepasster Konfiguration (BL-58)"
KONFIG_PAARE=(
    "TEAM_ROLE_BUDGET_USD=10"
    "TEAM_ROLE_HARDCAP_USD=20"
    "TEAM_FIX_PRAEFIX=fix(qa)"
    "TEAM_FEAT_PRAEFIX=feature"
    "TEAM_DOMAENEN=backend frontend"
    # Kit-BL-391: alle Wege lokal, wie in `Feld J` — ein Test, der die
    # Konfiguration des Projekts kopiert und den Weg ueber die Agenten-CLI
    # erwartet, faellt hier auf statt erst im Update eines Feldprojekts.
    "TEAM_WEG_RALPH=lokal"
    "TEAM_WEG_HARRY=lokal"
    "TEAM_WEG_MARV=lokal"
    "TEAM_WEG_FRANK=lokal"
    "TEAM_WEG_AXEL=lokal"
    "TEAM_WEG_ARCHITEKT=lokal"
)
for paar in "${KONFIG_PAARE[@]}"; do
    name="${paar%%=*}"; neu="${paar#*=}"
    sed -i -e "s|^${name}=.*|${name}=\"\${${name}:-${neu}}\"|" "$ZIEL/team.config.sh"
    sed -i -e "s|^\\\$${name}[[:space:]]*=.*|\$${name} = Team-Wert '${name}' '${neu}'|" \
        "$ZIEL/team.config.ps1"
done
# Ein `sed`, das nichts trifft, meldet sich nicht — die Suite liefe dann gegen
# die unveränderte Config und wäre grün, ohne irgendetwas geprüft zu haben.
# Das wäre dieselbe Bauart wie der Fund selbst, nur eine Etage höher.
for paar in "${KONFIG_PAARE[@]}"; do
    name="${paar%%=*}"; neu="${paar#*=}"
    if ! grep -qF -- "${name}:-${neu}" "$ZIEL/team.config.sh"; then
        rot "  ✗ '${name}:-${neu}' steht nicht in team.config.sh — die Anpassung hat nicht gegriffen."
        echo "      Variable umbenannt oder Zeile umgebaut? Dann prüft dieser Schritt nichts mehr." >&2
        exit 1
    fi
    if ! grep -qF -- "\$${name} = Team-Wert '${name}' '${neu}'" "$ZIEL/team.config.ps1"; then
        rot "  ✗ '${name}' ist in team.config.ps1 nicht auf '${neu}' gesetzt — die Anpassung hat nicht gegriffen (BL-262)."
        echo "      Variable umbenannt oder Zeile umgebaut? Dann prüft dieser Schritt nichts mehr." >&2
        exit 1
    fi
done
gruen "  ✓ Caps 10/20, Präfixe fix(qa)/feature, zwei Domänen, alle Wege lokal — in BEIDEN Konfigurationen"

# BL-194: Die dritte Konfiguration — verdrehte SPRACHMARKEN. Eine
# Kit-Zusicherung, die stillschweigend `.py` oder `strict=True` voraussetzt,
# ist in jeder Installation mit Python gruen und erst in einem
# Nicht-Python-Projekt rot (BL-171: im Feld ein Sockel von sechs bis sieben
# dauerhaft roten Faellen). Verdreht werden die Marken, nicht der
# Interpreter — die billige Bauform aus dem Eintrag, und sie faengt die
# Gattung "Literal statt Konfigurationswert". Seit Welle S99 im selben Lauf
# wie die Werte: Sie liefen danach ohnehin in derselben Installation, mit
# denselben Werten, die Suite also zweimal.
"$KIT_PYTHON" "$KIT/geteilt/kit-marken-verdrehen.py" "$ZIEL" || exit 1
RC=0
team_test || RC=$?
if [ "$RC" -ne 0 ]; then
    rot "
✗ Die Suite ist grün im Auslieferungszustand und rot mit angepasster Config und
  verdrehten Marken (Exit $RC)."
    echo "  Das ist der BL-58-Fall: Der fehlgeschlagene Test misst den PROJEKTWERT," >&2
    echo "  behauptet aber, eine Zusicherung des KITS zu prüfen. Die Zusicherung ist" >&2
    echo "  meist richtig, die Messstelle falsch — Vorbild für den Umbau ist" >&2
    echo "  _lib_default() in team/tests/test_hm32_budget_zwei_schwellen.py: Es liest" >&2
    echo "  die Zeile NAME=\"\${NAME:-wert}\" statisch aus team/lib.sh, statt zu sourcen." >&2
    echo "  Gilt die Zusicherung dagegen wirklich für den aufgelösten Wert (Beispiel:" >&2
    echo "  hard > soft), gehört sie ausdrücklich als solche geschrieben." >&2
    echo "  Oder es ist der BL-171-Fall: Eine Zusicherung des Kits setzt die Sprache des" >&2
    echo "  Projekts voraus — eine Endung, eine Marker-Schreibweise, einen Testbefehl." >&2
    echo "  Gepruefte Eigenschaft statt Literal: den ORDNER pruefen statt der Endung," >&2
    echo "  den BEGRIFF statt der Schreibweise (Vorbild: test_bl15, test_bl28)." >&2
    exit "$RC"
fi

# BL-307: Die vierte Konfiguration — ein BESTANDSPROJEKT. Alle Laeufe oben
# fahren die Suite in einer FRISCHEN Installation: keine Kaskade, kein Ledger,
# jede Projektdatei die aktuelle Vorlage. Der erste Update-Selbsttest eines
# echten Bestandsprojekts (`Feld F`, 2026-10-04) war rot, weil ein Werkzeug die
# Plandateien des PROJEKTS las und ein Test eine neue Regel in dessen
# CLAUDE.md suchte — in einer Sandbox mit Vorgeschichte waren es 43 Faelle,
# in einer frischen keiner. Gefahren wird hier, was der Anwender faehrt: das
# Update eines gealterten Projekts, MIT Selbsttest. Auf einer Kopie, damit die
# Schritte unten ihre Ausgangslage behalten; das Log liegt neben der Kopie,
# nicht darin — eine fremde Datei im Arbeitsbaum ist selbst ein Befund.
kopf "5c/11 — Update eines Bestandsprojekts, mit Selbsttest (BL-307)"
BESTAND="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-bestand.XXXXXX")"
cp -a "$ZIEL/." "$BESTAND/"
"$KIT_PYTHON" "$KIT/geteilt/kit-projekt-altern.py" "$BESTAND" || exit 1
RC=0
bash "$KIT/bash/install.sh" "$BESTAND" --update > "$BESTAND.log" 2>&1 || RC=$?
if ! grep -q 'Regressionstests grün' "$BESTAND.log"; then
    rot "
✗ Das Update eines Bestandsprojekts endet ohne grünen Selbsttest (Exit $RC)."
    echo "  Das ist der BL-307-Fall: Ein Test liest den Zustand des PROJEKTS statt" >&2
    echo "  seiner Fixture (Kaskaden, Ledger, Logs) — oder sucht eine Regel des Kits" >&2
    echo "  in einer Projektdatei, die das Update nicht anfasst. Werkzeuge nehmen den" >&2
    echo "  Plan aus dem Projekt des LEDGERS (kosten.py, plan_repo); Regeltexte" >&2
    echo "  prueft die Vorlage im Kit (conftest.quelle)." >&2
    tail -15 "$BESTAND.log" >&2
    exit 1
fi
gruen "  ✓ $(grep -oE 'Regressionstests grün \([0-9]+ passed' "$BESTAND.log" | head -1))"
# Auch dieses Update legt eine Kit-Fassung zum Abgleich ab (BL-196) — weg
# damit, sonst bleibt je Selbsttest ein Verzeichnis in /tmp liegen.
ABGLEICH_BESTAND="$(grep -oE 'diff [^"]*-u "[^"]+"' "$BESTAND.log" | head -1 \
                    | sed -E 's/^diff [^"]*-u "([^"]+)"/\1/' || true)"
case "$ABGLEICH_BESTAND" in
    */team-kit-abgleich-*/*) rm -rf "$(dirname "$ABGLEICH_BESTAND")" ;;
    *) gelb "  (kein Abgleich-Verzeichnis erkannt — nichts aufgeraeumt)" ;;
esac

# Skizze H, Welle S5a: die Werkbank des local kit. Entscheid des Owners vor S5:
# Sie kommt nur mit --lokal in ein Projekt, und ihre Tests laufen im Kit immer —
# hier, in einer frischen Installation mit --lokal. Fuer sich, nicht im Lauf der
# Team-Tests: Die holen ihre Helfer mit `from conftest import …`, und zwei
# conftest.py in einem Lauf lieferten ihnen die falsche.
kopf "5d/11 — Die Werkbank des local kit (install --lokal, Skizze H Welle S5a)"
LOKAL_ZIEL="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-lokal.XXXXXX")"
wegwerf_repo "$LOKAL_ZIEL"
if ! bash "$KIT/bash/install.sh" "$LOKAL_ZIEL" --nicht-interaktiv --ohne-selbsttest --lokal \
        > "$LOKAL_ZIEL.log" 2>&1; then
    rot "  ✗ install.sh --lokal schlug fehl:"
    tail -20 "$LOKAL_ZIEL.log" >&2
    exit 1
fi
for f in team/werkbank/werkbank.py team/werkbank/bau.py team/werkbank/kitpfade.py \
         team/werkbank/tests/conftest.py werkbank.toml \
         team/werkbank/messstand/messstand.py team/werkbank/messstand/ergebnisse/stichprobe-k5.json; do
    if [ ! -f "$LOKAL_ZIEL/$f" ]; then
        rot "  ✗ --lokal: $f fehlt in der Installation."
        exit 1
    fi
done
if ! grep -qxF 'TEAM_PROGRAMM_BAU="$TEAM_PYTHON team/werkbank/werkbank.py bau {plan} {stufe}"' \
        "$LOKAL_ZIEL/team.config.sh"; then
    rot "  ✗ --lokal: TEAM_PROGRAMM_BAU zeigt in team.config.sh nicht auf die Werkbank."
    exit 1
fi
if ! grep -qxF '/notizen/' "$LOKAL_ZIEL/.gitignore"; then
    rot "  ✗ --lokal: /notizen/ fehlt in der .gitignore — bau lehnte den Notizordner ab."
    exit 1
fi
gruen "  ✓ --lokal: team/werkbank/ samt Messstand (S5d), werkbank.toml, TEAM_PROGRAMM_BAU, /notizen/"
# Kit-BL-702 (Welle S99): erst wie in einem Projekt in Python auf einer Maschine
# ohne Flutter, Node und PHP. 25 Tests brauchten eines davon und sagten es
# nicht; der Selbsttest des Installers waere dort rot gewesen, und hier fiel es
# nie auf, weil alles da ist. Danach die Dateien, in denen sich etwas aussetzte,
# mit allem, was diese Maschine hat: Zusammen ist es jeder Test, die langen
# mit einer echten App nur einmal.
werkbank_rot() {
    rot "  ✗ Die Suite der Werkbank ist in der Installation rot ($1) — Log: $LOKAL_ZIEL.werkbank.log"
    tail -20 "$LOKAL_ZIEL.werkbank.log" >&2
    exit 1
}
(cd "$LOKAL_ZIEL" && WERKBANK_TESTS_SPRACHE=python \
    werkbank_mitschnitt "$LOKAL_ZIEL.werkbank.log" "$KIT_PYTHON" -rs team/werkbank/tests) \
    || werkbank_rot "ohne Flutter, Node und PHP"
WERKBANK_ZAHL="$(grep -oE '[0-9]+ passed' "$LOKAL_ZIEL.werkbank.log" | tail -1)"
WERKBANK_REST=()
while IFS= read -r f; do WERKBANK_REST+=("$f"); done < <(
    sed -nE 's/^SKIPPED \[[0-9]+\] ([^: ]+\.py):.*/\1/p' "$LOKAL_ZIEL.werkbank.log" | sort -u)
if [ "${#WERKBANK_REST[@]}" -gt 0 ]; then
    (cd "$LOKAL_ZIEL" && werkbank_mitschnitt "$LOKAL_ZIEL.werkbank.log" "$KIT_PYTHON" "${WERKBANK_REST[@]}") \
        || werkbank_rot "mit allem, was diese Maschine hat"
fi
gruen "  ✓ Suite der Werkbank in der Installation grün ($WERKBANK_ZAHL ohne Flutter, Node und PHP)"
gruen "    und ${#WERKBANK_REST[@]} ihrer Dateien noch einmal mit allem, was diese Maschine hat" \
      "($(grep -oE '[0-9]+ passed' "$LOKAL_ZIEL.werkbank.log" | tail -1))"
rm -f "$LOKAL_ZIEL.werkbank.log"
# Kit-BL-423 (Welle S15b): Seit S15a legt --lokal statt der CLAUDE.md eine
# AGENTS.md an. Damit sind die Team-Tests dieser Installation keine
# Wiederholung von Schritt 2 mehr (BL-195): Ein Test, der die CLAUDE.md
# verlangte, brach im Feld den Selbsttest des Installers schon beim Sammeln
# ab, und kein Schritt hier hatte die Suite in dieser Installation gefahren.
# Sichtbar wie jeder Lauf von team/tests (BL-179): roh ins Log, eingerueckt
# auf den Bildschirm.
if ! (cd "$LOKAL_ZIEL" && suite_mitschnitt "$LOKAL_ZIEL.team.log" "$KIT_PYTHON"); then
    rot "  ✗ Die Regressionstests sind in der Installation mit --lokal rot — Log: $LOKAL_ZIEL.team.log"
    exit 1
fi
gruen "  ✓ Regressionstests in der Installation mit --lokal grün ($(grep -oE '[0-9]+ passed' "$LOKAL_ZIEL.team.log" | head -1))"
rm -f "$LOKAL_ZIEL.team.log"

# BL-8: --update ist der einzige sichere Weg, ein gelebtes Projekt auf eine
# neue Kit-Version zu heben. Der Beweis dafuer gehoert ins Gate, nicht in ein
# einmaliges Handprotokoll: Wir tun so, als sei das Projekt in Betrieb
# (Ledger, Kaskadenstand, Beutebuch-Fund, eigener Smoke-Test), fahren das
# Update und pruefen, dass davon NICHTS angefasst wurde.
kopf "6/11 — Update-Pfad schuetzt Projektdaten"
echo '2026-08-01 | 1 | 9.4204 | abo | produkt | roles | Lauf' >> "$ZIEL/.budget-ledger"
echo '### HM-1 — echter Fund' >> "$ZIEL/plans/beutebuch.md"
echo '5' > "$ZIEL/.ralph-state"
sed -i 's|^TEAM_SMOKE_TEST=.*|TEAM_SMOKE_TEST="${TEAM_SMOKE_TEST:-./smoke.sh}"|' \
    "$ZIEL/team.config.sh"
# Ein Test, den das Kit nicht kennt — wie ihn ein Projekt schreibt, das eine
# Luecke im Team selbst schliesst, bevor der Fund im Kit ankommt.
printf 'def test_projekteigener_fund():\n    assert True\n' \
    > "$ZIEL/team/tests/test_projekteigener_fund.py"
# Eine lokal veraenderte Infrastruktur-Datei — der Fall, in dem ein noch nicht
# zurueckgemeldeter Fix vom Update ueberschrieben wird.
printf '\n# lokaler Fix, noch nicht ans Kit gemeldet\n' >> "$ZIEL/team/tools/beutebuch.py"
# BL-109: Ein .gitignore auf dem Fragmentstand eines aelteren Kits — genau die
# Lage jedes Projekts, das frueh installiert und seither nur --update gefahren
# hat. Der Block ist vorhanden, zwei seither dazugekommene Zeilen fehlen. Der
# Installer hat das bisher als "enthaelt den Block bereits" abgehakt.
sed -i '/^\.team-focus-harry$/d; /^\.team-focus-marv$/d' "$ZIEL/.gitignore"
# BL-136 hat dieselbe Bauart fuer die .gitattributes gebaut, aber nur die
# pwsh-Bahn hat sie nachgewiesen. Dieselbe Lage hier: Block vorhanden, zwei
# Zeilen der Vorlage fehlen. Ohne diesen Griff faehrt der Melde-Zweig von
# gitattributes_abgleich() in der bash-Bahn ueberhaupt nie.
sed -i '/^\*\.psm1[[:space:]]/d; /^\*\.bat[[:space:]]/d' "$ZIEL/.gitattributes"
# Kit-BL-311: Das Projekt sieht aus wie mit einer aelteren Kit-Fassung
# installiert — drei Dinge fehlen in der Basis UND im Projekt, und an der
# CLAUDE.md hat das Projekt die Stelle daneben selbst geaendert (ein Konflikt).
# Das Update traegt .gitignore-Zeile und Konfigurationswert nach; die
# CLAUDE.md bleibt, wie sie ist, mit einem Vorschlag daneben. Die Gegenprobe
# unten loest den Konflikt auf.
"$KIT_PYTHON" "$KIT/geteilt/kit-basis-zurueckdrehen.py" "$ZIEL" --konflikt || exit 1

if ! bash "$KIT/bash/install.sh" "$ZIEL" --update --ohne-selbsttest > "$ZIEL/.update.log" 2>&1; then
    rot "  ✗ install.sh --update schlug fehl:"
    tail -20 "$ZIEL/.update.log" >&2
    exit 1
fi

UPDATE_FEHLER=0
pruefe() {  # pruefe <beschreibung> <ist> <soll>
    if [ "$2" = "$3" ]; then
        gruen "  ✓ $1"
    else
        rot "  ✗ $1 — erwartet '$3', ist '$2'"
        UPDATE_FEHLER=1
    fi
}
pruefe "Ledger unangetastet"      "$(grep -c 'Lauf$' "$ZIEL/.budget-ledger")" "1"
pruefe "Kaskadenstand unangetastet" "$(cat "$ZIEL/.ralph-state")"             "5"
pruefe "Beutebuch-Fund erhalten"  "$(grep -c 'HM-1' "$ZIEL/plans/beutebuch.md")" "1"
pruefe "Smoke-Test in der Config erhalten" \
       "$(grep -c 'smoke.sh' "$ZIEL/team.config.sh")" "1"
# Der konkrete BL-58-Wert: Genau diese Anhebung hat im Feld ein `--update`
# nicht ueberlebt — allerdings in der Testdatei, nicht in der Config. Dass die
# Config sie traegt, ist die andere Haelfte des Versprechens.
pruefe "angehobener Hard-Cap ueberlebt das Update" \
       "$(grep -c 'TEAM_ROLE_HARDCAP_USD:-20' "$ZIEL/team.config.sh")" "1"
# BL-12: NICHT loeschen. Ein Testfile, das das Kit nicht kennt, kann ein
# projekteigener Infrastruktur-Test sein — im Feld hat ein pauschales rm genau
# so einen geloescht. Es bleibt liegen und wird gemeldet.
pruefe "projekteigener Test in team/tests bleibt erhalten" \
       "$([ -f "$ZIEL/team/tests/test_projekteigener_fund.py" ] && echo da || echo weg)" "da"
# Gezaehlt wird die Zeile der Meldung, nicht jede Nennung: Seit BL-318 nennt
# die Commit-Empfehlung am Ende dieselbe (ungetrackte) Datei noch einmal unter
# "Nicht im Commit" — das ist richtig und kein zweiter Befund.
pruefe "und wird als unbekannt gemeldet" \
       "$(grep -c '· .*test_projekteigener_fund\.py' "$ZIEL/.update.log")" "1"
# BL-270: Mit Pruefsummenliste (die Erstinstallation schreibt sie) meldet das
# Update eine seit dem letzten Lauf geaenderte Kit-Datei unter eigener
# Ueberschrift — und sichert sie, bevor es sie ersetzt.
pruefe "lokal abweichende Infrastruktur wird gemeldet" \
       "$(grep -c 'Im Projekt geaendert' "$ZIEL/.update.log")" "1"
pruefe "und vor dem Ersetzen gesichert" \
       "$(grep -l 'lokaler Fix, noch nicht ans Kit gemeldet' \
            "$ZIEL"/backups/update-*/team/tools/beutebuch.py 2>/dev/null \
          | wc -l | tr -d ' ')" "1"
pruefe "keine offenen Platzhalter in den Briefings" \
       "$(grep -rlE '\{\{[A-Z_]+\}\}' "$ZIEL/team/prompts/" | wc -l)" "0"
# Der Abgleich-Hinweis muss AUSFUEHRBAR sein, nicht nur gut gemeint. Vorher
# stand dort `diff <(…)` — ein Platzhalter, den niemand kopieren kann, fuer
# genau die Arbeit, die der Hinweis abnehmen wollte (Bauart BL-44).
pruefe "Abgleich-Hinweis nennt keinen Platzhalter mehr" \
       "$(grep -c 'diff <(…)' "$ZIEL/.update.log")" "0"
# BL-137: `diff [^"]*-u` statt `diff -u` — der Befehl traegt seit dem Fix
# --strip-trailing-cr zwischen Kommando und Flagge. Ein Muster, das den
# Befehl bis aufs Zeichen festnagelt, prueft nicht den Hinweis, sondern
# seine Schreibweise, und macht jede Verbesserung daran zum Testfehler.
# `|| true`: Findet grep nichts, soll die Pruefung darunter das sagen — nicht
# `set -e` den Lauf stumm beenden.
ABGLEICH_BEFEHL="$(grep -oE 'diff [^"]*-u "[^"]+" "[^"]+"' "$ZIEL/.update.log" | head -1 || true)"
pruefe "Abgleich-Hinweis nennt einen diff-Befehl" \
       "$([ -n "$ABGLEICH_BEFEHL" ] && echo ja || echo nein)" "ja"
# Die genannte gerenderte Vorlage muss existieren UND gefuellt sein — ein Pfad
# auf eine geloeschte Datei waere derselbe Fehler in gruen.
ABGLEICH_QUELLE="$(printf '%s' "$ABGLEICH_BEFEHL" | sed -E 's/^diff [^"]*-u "([^"]+)".*/\1/')"
pruefe "die genannte Kit-Fassung liegt wirklich da" \
       "$([ -f "$ABGLEICH_QUELLE" ] && echo da || echo weg)" "da"
# `grep -c` gibt bei null Treffern "0" aus UND Exit 1 zurueck — ein `|| echo 99`
# haengt seinen Wert deshalb an die 0 an, statt sie zu ersetzen. `|| true`
# schluckt nur den Exit; fehlt die Datei, bleibt die Ausgabe leer und die
# Pruefung schlaegt korrekt fehl.
pruefe "und traegt die Projektwerte statt Platzhalter" \
       "$(grep -cE '\{\{[A-Z_]+\}\}' "$ABGLEICH_QUELLE" 2>/dev/null || true)" "0"
pruefe "der Befehl laeuft und zeigt Unterschiede" \
       "$(eval "$ABGLEICH_BEFEHL" >/dev/null 2>&1; echo $?)" "1"
# Nicht im Projekt ablegen: Eine uncommittete Datei ausserhalb der Whitelist
# sieht fuer den Read-Only-Guard aus wie ein Regelbruch.
pruefe "die Kit-Fassung liegt NICHT im Projekt" \
       "$(case "$ABGLEICH_QUELLE" in "$ZIEL"/*) echo drin ;; *) echo draussen ;; esac)" "draussen"
# Kit-BL-311: Nachgetragen wird, was die Basis nicht kannte; was sie kannte und
# dem Projekt fehlt (die zwei .team-focus-Zeilen unten), bleibt draussen. Bei
# der CLAUDE.md haben Kit und Projekt dieselbe Stelle geaendert: nichts
# uebernehmen, nichts raten — aber einen Vorschlag bereitlegen, und die Basis
# NICHT vorruecken, sonst boete das naechste Update die Regel nie wieder an.
pruefe "neue .gitignore-Zeile nachgetragen (Kit-BL-311)" \
       "$(grep -cx '\.team-protokolle/' "$ZIEL/.gitignore" || true)" "1"
pruefe "neuer Konfigurationswert nachgetragen" \
       "$(grep -c '^TEAM_ZIELSTAND_PRUEFUNG=' "$ZIEL/team.config.sh" || true)" "1"
pruefe "auch in der pwsh-Konfiguration" \
       "$(grep -c '^\$TEAM_ZIELSTAND_PRUEFUNG = ' "$ZIEL/team.config.ps1" || true)" "1"
pruefe "CLAUDE.md mit Konflikt bleibt unangetastet" \
       "$(grep -c 'eigene Fassung des Projekts' "$ZIEL/CLAUDE.md" || true)" "1"
pruefe "und der Konflikt wird benannt" \
       "$(grep -c 'uebernommen wird nichts (Kit-BL-311)' "$ZIEL/.update.log" || true)" "1"
VORSCHLAG="$(grep -oE '[^ "]*team-kit-abgleich-[^ "/]*/CLAUDE\.md\.vorschlag' \
               "$ZIEL/.update.log" | head -1 || true)"
pruefe "der Vorschlag liegt bereit, mit Konfliktmarken" \
       "$(grep -c '^<<<<<<< Projekt' "$VORSCHLAG" 2>/dev/null || true)" "1"
pruefe "die Basis rueckt bei einem Konflikt NICHT vor" \
       "$(grep -c '^## 0\. F' "$ZIEL/team/.kit-basis/CLAUDE.md" || true)" "0"
# Aufraeumen NUR bei einem plausiblen Pfad. Ohne diese Schranke waere
# ABGLEICH_QUELLE bei einem fehlgeschlagenen Match leer, `dirname ""` ergaebe
# "." — und `rm -rf .` raeumte das Arbeitsverzeichnis ab.
case "$ABGLEICH_QUELLE" in
    */team-kit-abgleich-*/*) rm -rf "$(dirname "$ABGLEICH_QUELLE")" ;;
    *) gelb "  (kein Abgleich-Verzeichnis erkannt — nichts aufgeraeumt)" ;;
esac

# BL-109: Der zurueckgebliebene .gitignore-Block wird GEMELDET, nicht als
# "enthaelt den Block bereits" abgehakt — und beide fehlenden Zeilen werden
# namentlich genannt, sonst weiss niemand, was nachzutragen ist. Der stille
# Fall ist der teure: Das Update meldete bisher Erfolg und liess das Projekt
# trotzdem auf dem Fragmentstand seines Installationstages zurueck.
pruefe "veraltetes .gitignore wird gemeldet" \
       "$(grep -c '\.gitignore liegt .* hinter der Vorlage' "$ZIEL/.update.log")" "1"
pruefe "mit der richtigen Zeilenzahl" \
       "$(grep -c '\.gitignore liegt 2 Zeile(n) hinter der Vorlage' "$ZIEL/.update.log")" "1"
# Je zweimal: einmal in der Aufzaehlung, einmal im nachtragbaren Befehl.
pruefe "erste fehlende Zeile namentlich genannt" \
       "$(grep -c '\.team-focus-harry' "$ZIEL/.update.log")" "2"
pruefe "zweite fehlende Zeile namentlich genannt" \
       "$(grep -c '\.team-focus-marv' "$ZIEL/.update.log")" "2"
# Nicht eigenmaechtig ergaenzen: Eine fehlende Zeile kann eine bewusst
# entfernte sein. Die Meldung ist die risikofreie Haelfte.
pruefe ".gitignore wird NICHT von selbst ergaenzt" \
       "$(grep -c 'team-focus' "$ZIEL/.gitignore")" "0"

# BL-136, dieselben vier Zusicherungen fuer die .gitattributes. Sie fehlten:
# Der Fix ist am 2026-08-21 nur gegen kit-test.ps1 (6 Schritte) nachgewiesen
# worden, und die bash-Bahn hat die Datei seither ueberhaupt nicht angefasst.
# Genau die Luecke, an der der Fehlbetrag bis zum naechsten Feldlauf sitzt.
pruefe "veraltete .gitattributes wird gemeldet" \
       "$(grep -c '\.gitattributes liegt .* hinter der Vorlage' "$ZIEL/.update.log")" "1"
pruefe "mit der richtigen Zeilenzahl" \
       "$(grep -c '\.gitattributes liegt 2 Zeile(n) hinter der Vorlage' "$ZIEL/.update.log")" "1"
# Je zweimal wie oben: Aufzaehlung und nachtragbarer Befehl.
pruefe "fehlende LF-Zeile namentlich genannt" \
       "$(grep -c '\*\.psm1' "$ZIEL/.update.log")" "2"
pruefe "fehlende CRLF-Zeile namentlich genannt" \
       "$(grep -c '\*\.bat' "$ZIEL/.update.log")" "2"
# Der zweite Schritt gehoert zur Meldung: Ohne `add --renormalize` wirkt der
# Nachtrag erst beim naechsten Klon — genau der Abstand zwischen Ursache und
# Wirkung, den BL-136 schliessen wollte.
pruefe "und der Renormalisierungs-Schritt dazu" \
       "$(grep -c 'add --renormalize' "$ZIEL/.update.log")" "1"
pruefe ".gitattributes wird NICHT von selbst ergaenzt" \
       "$(grep -c '^\*\.psm1' "$ZIEL/.gitattributes")" "0"
# Gegenprobe: Eine Meldung, die immer erscheint, ist keine (Bauart BL-14).
# Mit vollstaendigem Fragment muss derselbe Lauf schweigen.
printf '.team-focus-harry\n.team-focus-marv\n' >> "$ZIEL/.gitignore"
printf '*.psm1  text eol=lf\n*.bat   text eol=crlf\n' >> "$ZIEL/.gitattributes"
# Kit-BL-311, die zweite Haelfte: Der Konflikt ist aufgeloest — jetzt arbeitet
# das Update den Abschnitt ein, sichert die alte Fassung und rueckt die Basis vor.
"$KIT_PYTHON" "$KIT/geteilt/kit-basis-zurueckdrehen.py" "$ZIEL" --aufloesen || exit 1
if ! bash "$KIT/bash/install.sh" "$ZIEL" --update --ohne-selbsttest > "$ZIEL/.update2.log" 2>&1; then
    rot "  ✗ zweiter install.sh --update (Gegenprobe) schlug fehl:"
    tail -20 "$ZIEL/.update2.log" >&2
    exit 1
fi
pruefe "vollstaendiges .gitignore wird nicht angemahnt" \
       "$(grep -c '\.gitignore liegt .* hinter der Vorlage' "$ZIEL/.update2.log")" "0"
pruefe "und ausdruecklich als vollstaendig quittiert" \
       "$(grep -c '\.gitignore enthält den Block vollständig' "$ZIEL/.update2.log")" "1"
pruefe "vollstaendige .gitattributes wird nicht angemahnt" \
       "$(grep -c '\.gitattributes liegt .* hinter der Vorlage' "$ZIEL/.update2.log")" "0"
pruefe "und ausdruecklich als vollstaendig quittiert" \
       "$(grep -c '\.gitattributes enthält den Block vollständig' "$ZIEL/.update2.log")" "1"
pruefe "nach dem Aufloesen: Abschnitt 0 eingearbeitet (Kit-BL-311)" \
       "$(grep -c '^## 0\. F' "$ZIEL/CLAUDE.md" || true)" "1"
pruefe "und die alte Fassung gesichert" \
       "$(ls "$ZIEL"/backups/update-*/CLAUDE.md 2>/dev/null | wc -l | tr -d ' ')" "1"
pruefe "die Basis rueckt auf die aufgenommene Fassung vor" \
       "$(grep -c '^## 0\. F' "$ZIEL/team/.kit-basis/CLAUDE.md" || true)" "1"
# Auch dieser Lauf legt eine Kit-Fassung zum Abgleich ab — mit aufraeumen,
# sonst bleibt je Selbsttest ein Verzeichnis in /tmp liegen. Seit Kit-BL-311
# kann er auch OHNE Ablage enden (alles eingearbeitet); dann findet grep
# nichts, und ohne `|| true` beendete `set -e` den Selbsttest an dieser Zeile —
# nach lauter gruenen Pruefungen, mit Exit 1 und ohne ein Wort.
ABGLEICH2="$(grep -oE 'diff [^"]*-u "[^"]+"' "$ZIEL/.update2.log" | head -1 \
             | sed -E 's/^diff [^"]*-u "([^"]+)"/\1/' || true)"
case "$ABGLEICH2" in
    */team-kit-abgleich-*/*) rm -rf "$(dirname "$ABGLEICH2")" ;;
esac

[ "$UPDATE_FEHLER" -eq 0 ] || exit 1

# BL-51/BL-52: Die beiden Bestandsprojekt-Befunde. Der Installer ist die einzige
# Stelle, an der sie auffallen koennen — in der Installation liegt er nicht mehr,
# also gehoert der Nachweis hierher und nicht in team/tests/.
kopf "7/11 — Einzug in eine gewachsene Codebasis (BL-51, BL-52)"
BESTAND_REPO="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-bestand.XXXXXX")"
bestand_aufraeumen() { [ "$BEHALTEN" -eq 1 ] || rm -rf "$BESTAND_REPO"; }
trap 'aufraeumen; bestand_aufraeumen' EXIT
wegwerf_repo "$BESTAND_REPO"
# Die Lage aus Feld C: belegtes plans/, gewachsene Testsuite,
# Einstiegspunkt in der Wurzel.
mkdir -p "$BESTAND_REPO/plans" "$BESTAND_REPO/tests" "$BESTAND_REPO/src"
echo '# Architektur' > "$BESTAND_REPO/plans/bestand-architektur.md"
echo '# Refactoring' > "$BESTAND_REPO/plans/bestand-refactoring-plan.md"
echo 'def test_alt(): pass' > "$BESTAND_REPO/tests/test_scanner.py"
echo 'print("start")' > "$BESTAND_REPO/main.py"
git -C "$BESTAND_REPO" add -A
git -C "$BESTAND_REPO" commit -q -m "Bestand vor dem Einzug"

# tests/ im Pruefumfang ist die Falle aus dem Feld: Der Ordner steht dann
# zugleich als "tabu" und als Schreibziel im selben Rollen-Prompt.
if ! TEAM_INIT_WEITERER_CODE="tests/" bash "$KIT/bash/install.sh" "$BESTAND_REPO" --nicht-interaktiv --ohne-selbsttest \
        > "$BESTAND_REPO/.install.log" 2>&1; then
    rot "  ✗ install.sh schlug im Bestandsprojekt fehl:"
    tail -20 "$BESTAND_REPO/.install.log" >&2
    exit 1
fi

BESTAND_FEHLER=0
b_pruefe() {  # b_pruefe <beschreibung> <ist> <soll>
    if [ "$2" = "$3" ]; then
        gruen "  ✓ $1"
    else
        rot "  ✗ $1 — erwartet '$3', ist '$2'"
        BESTAND_FEHLER=1
    fi
}
b_pruefe "belegter Plan-Ordner wird gemeldet" \
    "$(grep -c "Plan-Ordner 'plans/' ist nicht leer" "$BESTAND_REPO/.install.log")" "1"
b_pruefe "die Folge wird benannt (Waechter greift dort nicht)" \
    "$(grep -c 'greift in diesem Ordner NICHT' "$BESTAND_REPO/.install.log")" "2"
b_pruefe "belegter Test-Ordner wird gemeldet" \
    "$(grep -c "Test-Ordner 'tests/' ist nicht leer" "$BESTAND_REPO/.install.log")" "1"
b_pruefe "Bestandsdokument namentlich genannt" \
    "$(grep -c 'bestand-architektur.md' "$BESTAND_REPO/.install.log")" "1"
# Der Vermerk ist der Traeger: Aus ihm holen die Rollen-Prompts den Bestand.
b_pruefe "Plan-Bestand steht in team.config.sh" \
    "$(grep -c 'TEAM_PLAN_ORDNER_BESTAND:-.*bestand-refactoring-plan.md' \
        "$BESTAND_REPO/team.config.sh")" "1"
b_pruefe "Test-Bestand steht in team.config.sh" \
    "$(grep -c 'TEAM_TEST_ORDNER_BESTAND:-.*test_scanner.py' \
        "$BESTAND_REPO/team.config.sh")" "1"
b_pruefe "keine offenen Platzhalter" \
    "$(grep -rlE '\{\{[A-Z_]+\}\}' "$BESTAND_REPO" --exclude-dir=.git \
        --exclude=.install.log 2>/dev/null | wc -l)" "0"
# Kollision Pruefumfang/Schreibzone: Ein Schreibordner im Pruefumfang machte den
# Rollen-Prompt widerspruechlich ("tabu" und "schreib hierhin" in EINEM Absatz).
b_pruefe "Schreibordner wird aus dem Pruefumfang genommen" \
    "$(grep -c 'Wieder aus dem Prüfumfang genommen: tests/' "$BESTAND_REPO/.install.log")" "1"
b_pruefe "und landet nicht in team.config.sh" \
    "$(grep -c 'TEAM_WEITERER_CODE:-tests' "$BESTAND_REPO/team.config.sh")" "0"
# Gegenprobe: Im leeren Repo aus Schritt 2 darf nichts davon erschienen sein —
# eine Warnung, die immer kommt, erzieht zum Wegsehen (BL-14).
b_pruefe "im leeren Repo schweigt die Pruefung" \
    "$(grep -c 'ist nicht leer' "$ZIEL/.install.log")" "0"
b_pruefe "und meldet die leere Schreibzone ausdruecklich" \
    "$(grep -c 'nichts fremdes in der Schreibzone' "$ZIEL/.install.log")" "1"
# BL-52: Der Hinweis auf ungeprueften Wurzel-Code kommt beim Update, weil
# team.config.sh dort nicht angefasst wird.
if ! bash "$KIT/bash/install.sh" "$BESTAND_REPO" --update --ohne-selbsttest \
        > "$BESTAND_REPO/.update.log" 2>&1; then
    rot "  ✗ install.sh --update schlug im Bestandsprojekt fehl:"
    tail -20 "$BESTAND_REPO/.update.log" >&2
    exit 1
fi
b_pruefe "Update meldet ungeprueften Code in der Wurzel" \
    "$(grep -c 'Ungeprueft in der Wurzel: main.py' "$BESTAND_REPO/.update.log")" "1"
b_pruefe "Update erinnert an den Bestand in der Schreibzone" \
    "$(grep -c 'Bestand in der Schreibzone' "$BESTAND_REPO/.update.log")" "1"
b_pruefe "im leeren Repo schweigt auch das Update" \
    "$(grep -c 'Ungeprueft in der Wurzel' "$ZIEL/.update.log")" "0"

# BL-155: Dieselbe Zusicherung auf der pwsh-Bahn. Dort FEHLTE der Hinweis bis
# 2026-08-24 ganz — keine ungepruefte Haelfte, sondern eine ungebaute. Der Lauf
# steht hier und nicht in einer eigenen Stufe, weil das Bestandsprojekt schon
# fertig danebenliegt: main.py und build.ps1 in der Wurzel, die Konfiguration
# ohne TEAM_WEITERER_CODE. Ein eigenes Wegwerf-Repo waere ein weiterer
# Installer-Lauf fuer denselben Befund — auf Windows sind das ~15 Minuten.
if command -v pwsh >/dev/null 2>&1; then
    if ! pwsh -NoProfile -File "$KIT/pwsh/install.ps1" "$BESTAND_REPO" -Update -OhneSelbsttest \
            > "$BESTAND_REPO/.update-pwsh.log" 2>&1; then
        rot "  ✗ install.ps1 -Update schlug im Bestandsprojekt fehl:"
        tail -20 "$BESTAND_REPO/.update-pwsh.log" >&2
        exit 1
    fi
    b_pruefe "pwsh-Update meldet ungeprueften Code in der Wurzel (BL-155)" \
        "$(grep -c 'Ungeprueft in der Wurzel:.*main\.py' "$BESTAND_REPO/.update-pwsh.log")" "1"
    # Die teure Haelfte von BL-154, jetzt auf der pwsh-Bahn geprueft: Die
    # Entrypoints des Kits liegen in DIESEM Repo in der Wurzel. Taucht einer
    # von ihnen in der Meldung auf, ist die Ausnahmeliste wieder eine
    # Abschrift — und die Warnung erscheint ab da in jedem gruenen Projekt,
    # neben dem echten Fund, den man dann mit uebersieht (BL-14).
    #
    # Geprueft wird, was die Meldung WIRKLICH aufzaehlt, gegen das, was das
    # Kit ausliefert. Hier eine Liste der bekannten Entrypoint-Namen
    # hinzuschreiben waere derselbe Fehler eine Ebene hoeher: ein Waechter,
    # der eine Abschrift prueft, veraltet mit ihr.
    GEMELDET="$(sed -n 's/.*Ungeprueft in der Wurzel: //p' \
                "$BESTAND_REPO/.update-pwsh.log")"
    #
    # Die if-Form ist Absicht, nicht Geschmack: `[ … ] || [ … ] && zaehl` ist
    # EIN Kommando, das bei Nicht-Treffer mit 1 endet — unter `set -e` reisst
    # das den Lauf mitten in der Schleife ab (BL-111, dieselbe Gattung).
    FREMD=0; PUNKT=0
    for n in $GEMELDET; do
        if [ -e "$KIT/bash/entry/$n" ] || [ -e "$KIT/pwsh/entry/$n" ]; then
            FREMD=$((FREMD + 1))
        fi
        case "$n" in .*) PUNKT=$((PUNKT + 1)) ;; esac
    done
    b_pruefe "und nennt keinen Entrypoint des Kits (BL-154)" "$FREMD" "0"
    # Dieselbe Erwaegung eine Ebene tiefer: Der Installer legt .ralph-state,
    # .budget-ledger und .gitignore in die Wurzel. In der bash-Fassung fallen
    # sie durch das Glob (`"$ZIEL"/*` fasst keine Punktdateien an) — in pwsh
    # tut Get-ChildItem das sehr wohl, denn eine Punktdatei traegt unter
    # Windows kein Hidden-Attribut. Ohne ausdruecklichen Ausschluss meldete
    # das Update den eigenen Zustand des Teams als Projektcode.
    b_pruefe "und keine Punktdatei des Teams" "$PUNKT" "0"
else
    gelb "  ! pwsh fehlt — die Wurzel-Code-Pruefung der pwsh-Bahn ist hier"
    echo  "      UNGEPRUEFT (BL-155). Nachholen auf einer Maschine mit"
    echo  "      PowerShell 7:  bash bash/kit-test.sh"
fi

[ "$BESTAND_FEHLER" -eq 0 ] || exit 1

kopf "8/11 — Abwahl einer Bahn, ihr Bestand und ihr Rueckweg (BL-119/BL-147)"
# Der Schalter --nur-bash/--nur-pwsh ist eine ausdrueckliche Abwahl durch den
# Anwender. Zwei Zusicherungen haengen daran, und sie ziehen in verschiedene
# Richtungen:
#
#   BESTAND (BL-147): Ein --update ohne Schalter HAELT die Bahn. Der Installer
#   erkennt die einbahnige Ablage an den Dateien, die das Kit ausliefert, und
#   legt nichts der anderen Bahn dazu. Bis BL-147 machte das Update das
#   Projekt "wieder vollstaendig" — im Feld (Feld A, 2026-08-22) waren das 21
#   ungebetene pwsh-Dateien in einem reinen Bash-Projekt.
#
#   RUECKWEG (BL-119): --beide-bahnen macht das Projekt vollstaendig. Ohne ihn
#   waere die Abwahl eine Einbahnstrasse. Beim ersten Bau ist genau hier der
#   Haken gesessen: Die Entrypoints kamen zurueck, die KONFIGURATION nicht —
#   ein Update fasst team.config.* grundsaetzlich nicht an. Richtig, solange
#   sie da ist; fehlt sie, ist "nicht anfassen" kein Schutz, sondern eine
#   halbe Bahn.
#
# Beide stehen hier und nicht in der Doku: Sie brauchen echte Installationen.
A_REPO="$(mktemp -d)/projekt"
wegwerf_repo "$A_REPO"
git -C "$A_REPO" commit -q --allow-empty -m "init"

bash "$KIT/bash/install.sh" "$A_REPO" --nicht-interaktiv --nur-bash --ohne-selbsttest \
     > "$A_REPO/.abwahl.log" 2>&1 || { rot "  ✗ Installation mit --nur-bash schlug fehl"; exit 1; }

a_pruefe() {
    if [ "$2" = "$3" ]; then gruen "  ✓ $1"
    else rot "  ✗ $1 — erwartet: $3, ist: $2"; exit 1; fi
}
a_pruefe "keine .ps1/.cmd im Projekt"  "$(ls "$A_REPO" | grep -cE '\.ps1$|\.cmd$')" "0"
# BL-154: Hier stand eine 10 — abgeschrieben aus dem Ordnerinhalt zur Zeit
# der Niederschrift. Mit dem elften Entrypoint (kit-melden.sh) war sie falsch,
# und die Meldung "die Bash-Bahn ist vollstaendig" behauptete das Gegenteil
# dessen, was sie gefunden hatte. Gemessen wird gegen die QUELLE: so viele
# Entrypoints, wie das Kit auf dieser Bahn ausliefert.
a_pruefe "die Bash-Bahn ist vollstaendig" "$(ls "$A_REPO"/*.sh | wc -l)" \
    "$(ls "$KIT"/bash/entry/*.sh | wc -l)"
a_pruefe "kein PowerShell-Kern in team/" \
    "$(ls "$A_REPO/team" | grep -cE '\.psm1$|\.ps1$')" "0"
a_pruefe "und die Abwahl steht im Protokoll" \
    "$(grep -c 'Nur die bash-Bahn installiert' "$A_REPO/.abwahl.log")" "1"

# Die Tests des Projekts duerfen in einer einbahnigen Ablage nicht ROT sein.
# Eine abgewaehlte Bahn ist kein Defekt — aber der Uebersprung muss SICHTBAR
# sein, sonst liest er sich am Ende wie ein bestandener Nachweis.
( cd "$A_REPO" && suite_mitschnitt .einbahnig.log "$KIT_PYTHON" )
a_pruefe "Tests bleiben gruen (kein Fehlschlag durch die fehlende Bahn)" \
    "$(grep -cE '^[0-9]+ (failed|error)' "$A_REPO/.einbahnig.log")" "0"
a_pruefe "und die Einbahnigkeit steht in der Zusammenfassung" \
    "$(grep -c 'einbahnige Ablage' "$A_REPO/.einbahnig.log")" "1"

# --- Der Bestand (BL-147): Das Routine-Update haelt die Bahn
git -C "$A_REPO" add -A >/dev/null 2>&1
git -C "$A_REPO" commit -q -m "einbahnig installiert"
bash "$KIT/bash/install.sh" "$A_REPO" --update --ohne-selbsttest > "$A_REPO/.bestand.log" 2>&1 \
    || { rot "  ✗ --update auf einem einbahnigen Projekt schlug fehl"; \
         sed 's/\x1b\[[0-9;]*m//g' "$A_REPO/.bestand.log" | tail -20; exit 1; }
a_pruefe "--update laesst die einbahnige Ablage einbahnig (BL-147)" \
    "$(ls "$A_REPO" | grep -cE '\.ps1$|\.cmd$')" "0"
a_pruefe "auch team/ bleibt frei von der anderen Bahn" \
    "$(ls "$A_REPO/team" | grep -cE '\.psm1$|\.ps1$')" "0"
a_pruefe "und die Erkennung steht im Protokoll" \
    "$(grep -c 'Einbahnige Ablage erkannt: nur die bash-Bahn' "$A_REPO/.bestand.log")" "1"

# --- Der Rueckweg, jetzt ausdruecklich (BL-119 + BL-147)
git -C "$A_REPO" add -A >/dev/null 2>&1
git -C "$A_REPO" commit -q -m "einbahnig geblieben"
bash "$KIT/bash/install.sh" "$A_REPO" --update --beide-bahnen --ohne-selbsttest > "$A_REPO/.rueckweg.log" 2>&1 \
    || { rot "  ✗ --update --beide-bahnen auf einem einbahnigen Projekt schlug fehl"; \
         sed 's/\x1b\[[0-9;]*m//g' "$A_REPO/.rueckweg.log" | tail -20; exit 1; }
# BL-154: gemessen gegen die Quelle statt gegen eine abgeschriebene Zahl —
# siehe die Begruendung bei "die Bash-Bahn ist vollstaendig".
a_pruefe "--beide-bahnen holt die pwsh-Bahn zurueck" \
    "$(ls "$A_REPO" | grep -cE '\.ps1$|\.cmd$')" \
    "$(ls "$KIT"/pwsh/entry/*.ps1 "$KIT"/pwsh/entry/*.cmd | wc -l)"
a_pruefe "auch den PowerShell-Kern" \
    "$(ls "$A_REPO/team" | grep -cE '\.psm1$|\.ps1$')" "2"
a_pruefe "team.config.ps1 ist wieder da" \
    "$([ -f "$A_REPO/team.config.ps1" ] && echo ja || echo nein)" "ja"
# Der eigentliche Fund: Die Datei war da und trotzdem halb fertig.
a_pruefe "und VOLLSTAENDIG gefuellt (kein Platzhalter uebrig)" \
    "$(grep -c '{{' "$A_REPO/team.config.ps1")" "0"
a_pruefe "mit den Werten des Projekts, nicht den Auslieferungswerten" \
    "$(grep -c "TEAM_PROJEKT' 'projekt'" "$A_REPO/team.config.ps1")" "1"
a_pruefe "und das Nachziehen ist gemeldet worden" \
    "$(grep -c 'team.config.ps1 fehlte und ist neu erzeugt worden' "$A_REPO/.rueckweg.log")" "1"
rm -rf "$(dirname "$A_REPO")"

# --- Dieselbe Zusicherung in der ANDEREN Richtung (BL-126)
# Bis hierher stand oben nur --nur-bash. Das ist die Richtung, die zufaellig
# funktionierte: Der Update-Pfad las seine Projektwerte aus team.config.sh und
# nahm ihr Vorhandensein zugleich als Merkmal "ist eine Installation". In einem
# mit --nur-pwsh installierten Projekt gibt es diese Datei nicht — der
# Installer erklaerte es fuer keine Installation und stieg mit Exit 2 aus,
# BEVOR er die fehlende Bahn nachziehen konnte. Die Abwahl war in dieser
# Richtung genau die Einbahnstrasse, die sie nicht sein darf.
#
# Im Feld getroffen hat es einen Windows-Anwender, also den Normalfall, fuer
# den die pwsh-Bahn ueberhaupt gebaut ist.
B_REPO="$(mktemp -d)/projekt"
wegwerf_repo "$B_REPO"
git -C "$B_REPO" commit -q --allow-empty -m "init"

TEAM_INIT_PRODUKTIVCODE="quellcode/" TEAM_INIT_PROJEKT="einbahnig-pwsh" \
    bash "$KIT/bash/install.sh" "$B_REPO" --nicht-interaktiv --nur-pwsh --ohne-selbsttest \
    > "$B_REPO/.abwahl.log" 2>&1 \
    || { rot "  ✗ Installation mit --nur-pwsh schlug fehl"; \
         sed 's/\x1b\[[0-9;]*m//g' "$B_REPO/.abwahl.log" | tail -10; exit 1; }
a_pruefe "keine .sh im Projekt" "$(ls "$B_REPO" | grep -cE '\.sh$')" "0"
# BL-128: In dieser Ablage findet der Glob des Selbsttests nichts. Reicht bash
# das Muster durch, meldet der Installer "Syntaxfehler: *.sh" und Exit 1 —
# eine gelungene Installation, die sich selbst fuer kaputt erklaert.
a_pruefe "und der Selbsttest meldet KEINEN Syntaxfehler ueber das Glob-Muster" \
    "$(grep -c 'Syntaxfehler: \*.sh' "$B_REPO/.abwahl.log")" "0"

# BL-129, abgetragen 2026-08-21: Hier stand jahrelang "BEWUSST NICHT geprueft
# — sie sind es nicht (109 rot)". Das war ehrlich und es war eine Luecke: Die
# Zusicherung "Tests bleiben gruen in einbahniger Ablage" galt nur in der
# Richtung, die oben geprueft wird (--nur-bash). Die andere blieb offen, weil
# ein Test, der EINE Bahn FAEHRT, keinen Uebersprung fuer IHR Fehlen hatte —
# er lief los und scheiterte an einer Datei, die es dort nicht gibt.
#
# Aufgeloest haben es BL-130 und BL-133 nebenbei: Seit die Tests ihre Umgebung
# ueber basis_umgebung() beziehen und der Harnisch Module mit bash-Abhaengigkeit
# beim Einsammeln ueberspringt, ist die Ablage gruen. Nachgemessen statt
# angenommen: 198 gruen, 371 uebersprungen, NULL rot.
#
# Der Uebersprung MUSS sichtbar sein. Ein stiller Uebersprung von 371 Faellen
# liest sich am Ende wie ein bestandener Nachweis, und das waere schlimmer als
# das rote Bild, das er ersetzt — deshalb steht die Quotenzeile mit unter Test
# und nicht nur die Farbe.
( cd "$B_REPO" && suite_mitschnitt .einbahnig.log "$KIT_PYTHON" ) \
    || { rot "  ✗ Tests in einer nur-pwsh-Ablage sind ROT (BL-129)"; \
         tail -25 "$B_REPO/.einbahnig.log" >&2; exit 1; }
a_pruefe "Tests bleiben gruen (kein Fehlschlag durch die fehlende Bahn)" \
    "$(grep -cE '^[0-9]+ (failed|error)' "$B_REPO/.einbahnig.log")" "0"
a_pruefe "und die Einbahnigkeit steht in der Zusammenfassung" \
    "$(grep -c 'einbahnige Ablage' "$B_REPO/.einbahnig.log")" "1"
# Der eigentliche Inhalt von BL-129: Die uebersprungene Bahn wird BENANNT und
# GEZAEHLT. Ohne die Zahl bliebe unsichtbar, wie viel der Nachweis ausgelassen
# hat.
a_pruefe "die abgewaehlte bash-Bahn ist als Uebersprung ausgewiesen" \
    "$(grep -c 'bash-Bahn uebersprungen' "$B_REPO/.einbahnig.log")" "1"
a_pruefe "und der Grund nennt die ABWAHL, nicht einen Defekt" \
    "$(grep -c 'in dieser Ablage abgewaehlt (--nur-pwsh)' "$B_REPO/.einbahnig.log")" "1"
# Hier stand eine 2 — die Zahl der Zeilen, die die abgewaehlte Bahn nannten,
# als die Pruefung entstand. Seit BL-328 ueberspringt ein Test, der EINE Bahn
# faehrt, ihr Fehlen ueber ueberspringe_ohne_bahn(), und die Zusammenfassung
# nennt es in einer eigenen Zeile ("bash-Bahn nicht installiert") — mit
# demselben Rueckweg. Die feste 2 machte diesen Schritt seither rot, ohne dass
# etwas fehlte. Zugesichert wird jetzt, was gemeint war: JEDE Zeile, die die
# abgewaehlte Bahn nennt, traegt den Rueckweg (dieselbe Lehre wie BL-154:
# gegen die Quelle zaehlen, nicht gegen eine abgeschriebene Zahl).
NENNUNGEN="$(grep -cE 'bash-Bahn (uebersprungen|nicht installiert)|einbahnige Ablage' \
             "$B_REPO/.einbahnig.log")"
a_pruefe "samt Rueckweg, an jeder Zeile, die die abgewaehlte Bahn nennt" \
    "$(grep -cE 'pdate (--beide-bahnen|-BeideBahnen) holt sie zurueck' "$B_REPO/.einbahnig.log")" "$NENNUNGEN"

git -C "$B_REPO" add -A >/dev/null 2>&1
git -C "$B_REPO" commit -q -m "einbahnig pwsh installiert"
# Bestand zuerst, spiegelbildlich zu oben: Ein Windows-Projekt bekommt von
# einem Routine-Update keine .sh dazu (BL-147). Die Richtung wiegt hier
# schwerer — ein Windows-Projekt OHNE bash ist der Normalfall der pwsh-Bahn.
bash "$KIT/bash/install.sh" "$B_REPO" --update --ohne-selbsttest > "$B_REPO/.bestand.log" 2>&1 \
    || { rot "  ✗ --update auf einem NUR-PWSH-Projekt schlug fehl (BL-126)"; \
         sed 's/\x1b\[[0-9;]*m//g' "$B_REPO/.bestand.log" | tail -20; exit 1; }
a_pruefe "--update laesst die nur-pwsh-Ablage einbahnig (BL-147)" \
    "$(ls "$B_REPO" | grep -cE '\.sh$')" "0"
a_pruefe "und die Erkennung nennt die pwsh-Bahn" \
    "$(grep -c 'Einbahnige Ablage erkannt: nur die pwsh-Bahn' "$B_REPO/.bestand.log")" "1"

git -C "$B_REPO" add -A >/dev/null 2>&1
git -C "$B_REPO" commit -q -m "einbahnig pwsh geblieben"
bash "$KIT/bash/install.sh" "$B_REPO" --update --beide-bahnen --ohne-selbsttest > "$B_REPO/.rueckweg.log" 2>&1 \
    || { rot "  ✗ --update --beide-bahnen auf einem NUR-PWSH-Projekt schlug fehl (BL-126)"; \
         sed 's/\x1b\[[0-9;]*m//g' "$B_REPO/.rueckweg.log" | tail -20; exit 1; }
a_pruefe "--beide-bahnen holt die Bash-Bahn zurueck" \
    "$(ls "$B_REPO" | grep -cE '\.sh$')" "$(ls "$KIT"/bash/entry/*.sh | wc -l)"
a_pruefe "team.config.sh ist wieder da" \
    "$([ -f "$B_REPO/team.config.sh" ] && echo ja || echo nein)" "ja"
a_pruefe "und VOLLSTAENDIG gefuellt (kein Platzhalter uebrig)" \
    "$(grep -c '{{' "$B_REPO/team.config.sh")" "0"
# Der Kern: Die Werte muessen aus der VORHANDENEN Konfiguration stammen. Faellt
# der Installer auf die Auslieferungswerte zurueck, bekommt die zurueckgeholte
# Bahn eine andere Guard-Grenze als die, die schon laeuft — und der Guard
# schuetzt dann den falschen Ordner.
a_pruefe "mit den Werten des Projekts, aus team.config.ps1 gelesen" \
    "$(grep -c 'TEAM_PRODUKTIVCODE:-quellcode/' "$B_REPO/team.config.sh")" "1"
a_pruefe "und die Quelle steht im Protokoll" \
    "$(grep -c 'Projektwerte aus team.config.ps1 gelesen' "$B_REPO/.rueckweg.log")" "1"
a_pruefe "das Nachziehen ist gemeldet worden" \
    "$(grep -c 'team.config.sh fehlte und ist neu erzeugt worden' "$B_REPO/.rueckweg.log")" "1"
rm -rf "$(dirname "$B_REPO")"

kopf "9/11 — Regel-Inventar gegen die Regeldatei (A.10, BL-56)"
# Der Sicherheitsgurt vor dem Umbau der Regeldatei: Jedes NORM-Zitat muss
# woertlich in bootstrap/CLAUDE.md.vorlage stehen, jeder Abschnitt im Inventar
# vertreten sein. Prueft die VORLAGE, nicht die Installation — ein Feldprojekt
# darf seine CLAUDE.md umformulieren (so haelt es test_bl55 ausdruecklich
# fest), die Vorlage darf es nicht unbemerkt.
if ! "$KIT_PYTHON" "$KIT/geteilt/kit-regelinventar.py"; then
    rot "  ✗ Regel-Inventar und Regeldatei stehen auseinander."
    exit 1
fi

kopf "10/11 — Einrichtungsroutine (Klon → Maschine → Installer)"
# kit-einrichten.sh steht VOR install.sh: Wer es kaputt ausliefert, blockiert
# den Einstieg, noch bevor die Stufen 1–8 ueberhaupt zum Tragen kommen. Der
# Weg wird deshalb hier durchgespielt — ohne Agenten-CLI und ohne Schreiben
# ausserhalb des Wegwerf-Repos (--nur-pruefen fasst nichts an).
E_FEHLER=0
e_pruefe() {  # e_pruefe <beschreibung> <ist> <soll>
    if [ "$2" = "$3" ]; then gruen "  ✓ $1"
    else rot "  ✗ $1 — erwartet '$3', ist '$2'"; E_FEHLER=1; fi
}

for f in "$KIT/bash/kit-einrichten.sh" "$KIT"/bash/scripts/*.sh; do
    if bash -n "$f" 2>/dev/null; then gruen "  ✓ Syntax: $(basename "$f")"
    else rot "  ✗ Syntaxfehler: $(basename "$f")"; E_FEHLER=1; fi
done

# a) Die Maschine, auf der dieser Test laeuft, muss die Pruefung bestehen —
#    sonst behauptet das Kit Lauffaehigkeit, die es gerade widerlegt.
E_LOG="$ZIEL/.einrichten.log"
E_EXIT=0
bash "$KIT/bash/kit-einrichten.sh" --nur-pruefen --nicht-interaktiv >"$E_LOG" 2>&1 || E_EXIT=$?
e_pruefe "--nur-pruefen laeuft durch (Exit 0)" "$E_EXIT" "0"
e_pruefe "und fasst nichts an (keine Verknuepfung angelegt)" \
    "$(grep -c 'uebersprungen wegen --nur-pruefen\|übersprungen wegen --nur-pruefen' "$E_LOG")" "1"
# BL-137: 'Python' statt 'python3'. kit-einrichten.sh nennt seit dieser
# Fassung den GEFUNDENEN Namen ('Python 3.13 (als python)') statt eines
# festen — die Beschriftung hier muss mitziehen, sonst prueft dieser Schritt
# auf eine Zeile, die es nicht mehr gibt, und meldet die Einrichtungsroutine
# als kaputt, obwohl sie richtig geworden ist.
# BL-159: Das Muster nimmt jetzt auch das Warnzeichen. Gefragt ist "WURDE das
# Bordmittel geprueft?", nicht "hat es bestanden?" — und seit BL-159 kann die
# Antwort auf einem Windows-Wirt eine Warnung sein (flock fehlt dort, und Git
# for Windows liefert keines nach). Die alte Fassung kannte nur ✓ und ✗ und
# meldete deshalb "flock ungeprueft", obwohl es in derselben Zeile steht.
for pflicht in git Python flock bash; do
    e_pruefe "Bordmittel geprueft: $pflicht" \
        "$(grep -cE "✓ $pflicht|✗ $pflicht|! $pflicht" "$E_LOG")" "1"
done
e_pruefe "Exec-Bit wird PROBIERT, nicht vorausgesetzt" \
    "$(grep -c 'chmod +x wirkt' "$E_LOG")" "1"
# BL-159: Fehlt flock als Werkzeug, gibt es hier nichts zu proben — der Befund
# steht dann schon in 2/5, und kit-einrichten.sh gibt ihn bewusst KEIN zweites
# Mal aus: Zwei Meldungen fuer EINE Ursache lesen sich wie zwei Probleme.
# Geprueft wird deshalb die Gattung: Entweder die Probe lief, ODER das Fehlen
# ist benannt. Was ausdruecklich NICHT durchgeht, ist Schweigen — die
# Zusicherung "wird PROBIERT, nicht vorausgesetzt" bleibt damit unangetastet.
e_pruefe "Dateisperre wird PROBIERT (oder ihr Fehlen benannt)" \
    "$(grep -c 'flock) funktionieren hier\|flock greift in diesem Ordner nicht\|flock fehlt' "$E_LOG")" "1"
e_pruefe "keine Probendatei zurueckgelassen" \
    "$(find "$KIT" -maxdepth 1 -name '.einrichten-probe.*' | wc -l)" "0"

# b) Ein Zielpfad ohne Git ist ein harter Fehler — sonst laeuft der Installer
#    in genau die Bedingung, die er selbst als erstes ablehnt (A.1).
#    Das Verzeichnis muss AUSSERHALB des Wegwerf-Repos liegen: Ein Unterordner
#    von $ZIEL liegt im dortigen Arbeitsbaum, `rev-parse --is-inside-work-tree`
#    sagt dann korrekt "ja" — und der Test haette geprueft, dass eine Ablehnung
#    ausbleibt, die gar nicht ausbleiben darf. (Genau so beim ersten Lauf
#    dieses Schritts passiert.)
E_OHNE_GIT="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-ohne-git.XXXXXX")"
E_EXIT=0
bash "$KIT/bash/kit-einrichten.sh" "$E_OHNE_GIT" --nur-pruefen --nicht-interaktiv >"$E_LOG" 2>&1 || E_EXIT=$?
rm -rf "$E_OHNE_GIT"
e_pruefe "Zielpfad ohne Git wird abgelehnt (Exit 1)" "$E_EXIT" "1"
e_pruefe "und der Ausweg steht dabei" "$(grep -c 'git -C .* init' "$E_LOG")" "1"

# BL-160: Kann dieser Wirt ueberhaupt Symlinks? PROBIERT, nicht vorausgesetzt —
# genau wie kit-einrichten.sh es mit chmod und flock haelt.
#
# Der Anlass ist gemessen: Unter MSYS/Git-Bash legt `ln -s` ohne Symlink-Recht
# eine KOPIE an. Der Fall unten pruefte dann nicht, was sein Name sagt — und er
# war trotzdem GRUEN, weil die Kopie am fremden Ort das Kit nicht findet und
# mit ihrem EIGENEN Fehler ebenfalls 2 zurueckgibt. Ein gruener Haken aus dem
# falschen Grund ist schlimmer als ein roter: Erst die Folgezusicherung
# ("es ist der Installer, der sich meldet") hat es aufgedeckt.
E_SYMLINK=0
ln -sfn "$KIT/bash/scripts/team-init.sh" "$ZIEL/.symlink-probe" 2>/dev/null || true
if [ -L "$ZIEL/.symlink-probe" ]; then E_SYMLINK=1; fi
rm -f "$ZIEL/.symlink-probe"

# c) Der Launcher findet das Kit ueber den Symlink — genau so liegt er nach
#    --verknuepfen unter ~/.claude/scripts/. Ohne Zielpfad muss er den
#    Installer erreichen und dessen Aufruffehler (Exit 2) durchreichen.
if [ "$E_SYMLINK" -eq 1 ]; then
    ln -sfn "$KIT/bash/scripts/team-init.sh" "$ZIEL/team-init-link.sh"
    E_EXIT=0
    bash "$ZIEL/team-init-link.sh" >"$E_LOG" 2>&1 || E_EXIT=$?
    e_pruefe "Launcher erreicht den Installer ueber einen Symlink (Exit 2)" "$E_EXIT" "2"
    e_pruefe "und es ist der Installer, der sich meldet" \
        "$(grep -c 'Kein Zielpfad angegeben' "$E_LOG")" "1"
else
    # KEIN Fehler, aber auch kein Schweigen — dieselbe Bauart wie beim
    # fehlenden pwsh in Stufe 11. Ein uebersprungener Nachweis, den niemand
    # sieht, liest sich am Ende wie ein bestandener.
    gelb "  ! 'ln -s' legt auf diesem Wirt eine KOPIE an (MSYS ohne Symlink-Recht)."
    echo  "      Der Symlink-Fall des Launchers ist hier UNGEPRUEFT, nicht gruen."
    echo  "      Nachholen: Entwicklermodus einschalten, dann"
    echo  "        MSYS=winsymlinks:nativestrict bash bash/kit-test.sh"
fi

# c2) Der Launcher als KOPIE — der Fall, der im Feld weh getan hat.
#     ~/.claude/scripts/team-init.sh ist das einzige Stueck des Kits, von dem
#     eine Kopie ausserhalb des Repos liegen kann. Sie wird nicht mitgezogen,
#     wenn sich im Kit etwas verschiebt: Der Umzug auf bash/ hat jede aeltere
#     Kopie stillgelegt, weil sie <kit>/install.sh suchte. Der Anwender sah
#     keinen Fehler des Kits, sondern einen Launcher, der behauptete, das Kit
#     sei nicht da.
#
#     Der Launcher kennt deshalb ALLE Ablagen, an denen ein Installer je lag.
#     Geprueft wird das an einer Kopie an einem FREMDEN Ort — der Symlink-Fall
#     oben wuerde es nicht zeigen, weil er ueber den aufgeloesten Pfad laeuft.
E_KOPIE="$(mktemp -d)"
cp "$KIT/bash/scripts/team-init.sh" "$E_KOPIE/team-init.sh"
E_EXIT=0
TEAM_KIT_PFAD="$KIT" bash "$E_KOPIE/team-init.sh" >"$E_LOG" 2>&1 || E_EXIT=$?
e_pruefe "Kopie an fremdem Ort erreicht den Installer (Exit 2)" "$E_EXIT" "2"

#     Und derselbe Launcher in der ALTEN Ablage (<kit>/scripts/ statt
#     <kit>/bash/scripts/): Eine Kopie von damals liegt eine Ebene hoeher.
E_ALT="$(mktemp -d)"
mkdir -p "$E_ALT/scripts" "$E_ALT/bash"
cp "$KIT/bash/scripts/team-init.sh" "$E_ALT/scripts/"
cp "$KIT/bash/install.sh"           "$E_ALT/bash/"
E_EXIT=0
bash "$E_ALT/scripts/team-init.sh" >"$E_LOG" 2>&1 || E_EXIT=$?
e_pruefe "Kopie in der ALTEN Ablage findet den Installer trotzdem" "$E_EXIT" "2"
rm -rf "$E_KOPIE" "$E_ALT"

# c3) Und der Installer muss eine veraltete Kopie MELDEN — bei jedem Lauf,
#     weil das der Moment ist, in dem sich die Kit-Fassung aendert. Geprueft
#     mit einem eigenen HOME, damit die Probe das echte nicht anfasst.
E_HOME="$(mktemp -d)"
mkdir -p "$E_HOME/.claude/scripts"
printf '#!/usr/bin/env bash\n# alte Kopie\nexec bash "$HOME/Source/team-kit/install.sh" "$@"\n' \
    > "$E_HOME/.claude/scripts/team-init.sh"
E_ZIEL="$(mktemp -d)/projekt"
wegwerf_repo "$E_ZIEL"
git -C "$E_ZIEL" commit -q --allow-empty -m init
HOME="$E_HOME" bash "$KIT/bash/install.sh" "$E_ZIEL" --nicht-interaktiv --ohne-selbsttest >"$E_LOG" 2>&1 || true
e_pruefe "Installer meldet eine veraltete Launcher-Kopie" \
    "$(grep -c 'ist eine KOPIE aus einer' "$E_LOG")" "1"

#     Die Gegenprobe, ohne die die Meldung wertlos waere: Der AKTUELLE
#     Launcher darf sie NICHT ausloesen, sonst warnt der Installer immer und
#     niemand liest die Warnung noch.
cp "$KIT/bash/scripts/team-init.sh" "$E_HOME/.claude/scripts/team-init.sh"
HOME="$E_HOME" bash "$KIT/bash/install.sh" "$E_ZIEL" --update --ohne-selbsttest >"$E_LOG" 2>&1 || true
e_pruefe "und schweigt beim aktuellen Launcher" \
    "$(grep -c 'ist eine KOPIE aus einer' "$E_LOG")" "0"
rm -rf "$E_HOME" "$(dirname "$E_ZIEL")"

# c4) Und die Reparatur selbst: --verknuepfen muss eine Kit-Kopie ERSETZEN
#     (bis 2.10 hat es sie nur gemeldet und liegen gelassen — vorsichtig
#     gedacht, im Ergebnis wirkungslos), eine FREMDE Datei aber nicht.
#     Die zweite Haelfte ist die wichtigere: Eine Erkennung, die zu breit
#     greift, raeumt jemandem sein eigenes Skript weg.
E_HOME="$(mktemp -d)"
mkdir -p "$E_HOME/.claude/scripts"
# Eine ALTE Kit-Kopie: traegt die Kopfzeile der Kit-Datei, sonst nichts von heute.
{ echo '#!/usr/bin/env bash'
  grep -m1 '^# team-init.sh —' "$KIT/bash/scripts/team-init.sh"
  echo 'exec bash "$HOME/Source/team-kit/install.sh" "$@"'
} > "$E_HOME/.claude/scripts/team-init.sh"
# Eine FREMDE Datei unter dem Namen des Auth-Skripts.
printf '#!/bin/bash\n# mein eigenes Auth-Skript\necho hallo\n' \
    > "$E_HOME/.claude/scripts/team-auth-setup.sh"

HOME="$E_HOME" bash "$KIT/bash/kit-einrichten.sh" --verknuepfen --nicht-interaktiv \
    >"$E_LOG" 2>&1 || true
# BL-160: Auf einem Wirt ohne Symlink-Recht wird hier nicht uebersprungen,
# sondern die ANDERE Zusicherung geprueft — und die ist die wichtigere. Bis
# 2026-08-24 meldete --verknuepfen dort "✓ Verknuepft: … → …", mit Pfeil, und
# hatte eine regulaere Kopie hingelegt. Ausgerechnet die REPARATUR erzeugte
# damit die veraltete Launcher-Kopie, gegen die sie gebaut ist, und der Satz
# daneben ("Eine Verknuepfung kann nicht veralten") war eine Falschaussage.
#
# Ein Skip waere hier also zu wenig: Nicht die Verknuepfung ist das Pruefbare,
# sondern die Ehrlichkeit der Meldung.
if [ "$E_SYMLINK" -eq 1 ]; then
    e_pruefe "--verknuepfen ersetzt die Kit-Kopie durch eine Verknuepfung" \
        "$([ -L "$E_HOME/.claude/scripts/team-init.sh" ] && echo ja || echo nein)" "ja"
else
    e_pruefe "--verknuepfen behauptet keine Verknuepfung, die es nicht gibt (BL-160)" \
        "$([ -L "$E_HOME/.claude/scripts/team-init.sh" ] && echo ja || echo nein)" "nein"
    e_pruefe "und benennt die Kopie samt Folge" \
        "$(grep -c 'Kopie statt Verknüpfung' "$E_LOG")" "1"
    e_pruefe "und behauptet nirgends Erfolg" \
        "$(grep -c '✓ Verknüpft\|✓ Ersetzt' "$E_LOG")" "0"
fi
e_pruefe "und legt die alte Fassung als Sicherung daneben" \
    "$([ -f "$E_HOME/.claude/scripts/team-init.sh.vor-verknuepfung" ] && echo ja || echo nein)" "ja"
e_pruefe "die FREMDE Datei bleibt unangetastet" \
    "$([ -L "$E_HOME/.claude/scripts/team-auth-setup.sh" ] && echo ja || echo nein)" "nein"
e_pruefe "und ihr Inhalt ist unveraendert" \
    "$(grep -c 'mein eigenes Auth-Skript' "$E_HOME/.claude/scripts/team-auth-setup.sh")" "1"
e_pruefe "und das wird gemeldet statt verschwiegen" \
    "$(grep -c 'stammt nicht erkennbar vom Kit' "$E_LOG")" "1"
rm -rf "$E_HOME"

# d) Der CRLF-Riegel: .gitattributes muss LF erzwingen, sonst haengt der
#    Windows-Weg wieder an der Git-Konfiguration der fremden Maschine.
e_pruefe ".gitattributes erzwingt LF" \
    "$(grep -c '^\* text=auto eol=lf' "$KIT/.gitattributes")" "1"

# e) Die Anleitung darf nicht auf Dateien zeigen, die es nur auf der
#    Autorenmaschine gibt — genau daran scheiterte der erste fremde Klon.
for datei in bash/scripts/team-auth-setup.sh bash/scripts/team-init.sh \
             doku/einrichtung.md bash/kit-einrichten.sh; do
    e_pruefe "ausgeliefert: $datei" "$([ -f "$KIT/$datei" ] && echo ja || echo nein)" "ja"
done
e_pruefe "README verweist nicht mehr auf den Pfad der Autorenmaschine" \
    "$(grep -c 'claude/scripts/team-auth-setup.sh' "$KIT/README.md")" "0"

# f) Der dritte Weg muss in der Anleitung stehen. Eine Bahn, die die Doku nicht
#    nennt, existiert fuer den Anwender nicht — und der native Weg ist genau
#    fuer die Maschinen da, auf denen der WSL-Weg ausfaellt.
e_pruefe "einrichtung.md nennt den nativen Windows-Weg" \
    "$(grep -c '^## Der kurze Weg — Windows nativ' "$KIT/doku/einrichtung.md")" "1"
# Geprueft wird, DASS der native Weg im Belegstand gefuehrt wird — nicht, WIE
# er dort beurteilt ist. Der Vorlaeufer verlangte woertlich "gebaut und
# gefahren" und wurde damit rot, als der Weg auf einer echten Windows-Maschine
# lief: Er haette bei jedem Zugewinn an Beleg nachgezogen werden muessen. Ein
# Waechter, der ein URTEIL festschreibt, ist die stille Behauptung, das Urteil
# duerfe sich nicht aendern — dieselbe Klasse wie der Test, der `auth == "api"`
# festschrieb (BL-143). Was sich aendern darf, ist der Befund; was nicht fehlen
# darf, ist der Eintrag.
e_pruefe "einrichtung.md fuehrt ihn im Belegstand" \
    "$(grep -c '^- \*\*Windows nativ (PowerShell):' "$KIT/doku/einrichtung.md")" "1"

[ "$E_FEHLER" -eq 0 ] || exit 1

kopf "11/11 — pwsh-Bahn: Gleichstand der beiden Installer"
# Die Zusicherung, auf der die ganze pwsh-Bahn ruht: install.sh und
# install.ps1 erzeugen aus DENSELBEN Antworten DASSELBE Projekt. Nicht
# "aehnlich", nicht "funktional gleichwertig" — Byte fuer Byte dasselbe.
#
# Warum das hier steht und nicht in team/tests/: Die Installer liegen nicht in
# der Installation. Dieselbe Ueberlegung wie bei BL-109.
#
# Warum ein Vergleich und keine Liste von Einzelpruefungen: Eine Liste prueft,
# woran jemand gedacht hat. Der Vergleich prueft auch, woran niemand gedacht
# hat — er faellt bei jeder Datei, die nur einer der beiden schreibt.
W_FEHLER=0
w_pruefe() {  # w_pruefe <beschreibung> <ist> <soll>
    if [ "$2" = "$3" ]; then gruen "  ✓ $1"
    else rot "  ✗ $1 — erwartet '$3', ist '$2'"; W_FEHLER=1; fi
}

# a) CRLF fuer Batch-Dateien. Ohne diese Regel verhalten sich .cmd-Dateien
#    sporadisch falsch — ein Fehlerbild, das nach einem Logikfehler aussieht.
# Seit der Bahn-Trennung haengt die Regel am PFAD: Eine .cmd kann nur unter
# pwsh/ liegen. Geprueft wird deshalb die Pfadregel — und gleich mit, dass
# git sie auf einer echten Datei auch anwendet (check-attr statt nur grep:
# eine Regel, die dasteht und nicht greift, sieht im grep bestanden aus).
w_pruefe ".gitattributes erzwingt CRLF fuer pwsh/**/*.cmd" \
    "$(grep -c '^pwsh/\*\*/\*\.cmd text eol=crlf' "$KIT/.gitattributes")" "1"
w_pruefe "und git wendet sie auf eine echte .cmd an" \
    "$(cd "$KIT" && git check-attr eol -- pwsh/entry/ralph.cmd | sed 's/.*: //')" "crlf"

# a2) BL-113 — das BOM vor PowerShell-Quelltext. Kein Schoenheitspunkt: Ohne
#     BOM liest Windows PowerShell 5.1 die Datei in der ANSI-Codepage, jeder
#     Geviertstrich endet auf U+201D, PowerShell haelt das fuer eine
#     Stringgrenze, und die Datei stirbt beim Parsen — noch bevor die
#     Versionspruefung sagen kann, dass hier pwsh 7 hingehoert.
#
#     Warum eine Pruefung und kein Kommentar: Unter pwsh 7 ist der Fehler
#     UNSICHTBAR. Die ganze pwsh-Bahn ist gegen pwsh 7 gebaut worden und
#     blieb gruen, waehrend keine einzige Datei auf der Zielmaschine startete.
OHNE_BOM=""
for f in $(cd "$KIT" && ls pwsh/*.ps1 pwsh/*.psm1 pwsh/entry/*.ps1 pwsh/scripts/*.ps1 2>/dev/null); do
    [ "$(head -c 3 "$KIT/$f" | od -An -tx1 | tr -d ' ')" = "efbbbf" ] || OHNE_BOM="$OHNE_BOM $f"
done
w_pruefe "alle .ps1/.psm1 tragen ein UTF-8-BOM" "${OHNE_BOM:-keine}" "keine"

# a3) Die Kehrseite derselben Regel. Ein BOM vor einer Shebang-Zeile macht aus
#     ihr Zeichensalat, und json.load bricht darueber ab — kosten.py hat eine so
#     verdorbene Datei stillschweigend als 0.0000 gezaehlt.
MIT_BOM=""
for f in $(cd "$KIT" && ls bash/*.sh bash/entry/*.sh bash/scripts/*.sh geteilt/*.py geteilt/tools/*.py 2>/dev/null); do
    [ "$(head -c 3 "$KIT/$f" | od -An -tx1 | tr -d ' ')" = "efbbbf" ] && MIT_BOM="$MIT_BOM $f"
done
w_pruefe "kein .sh/.py traegt ein BOM" "${MIT_BOM:-keine}" "keine"

# a4) .cmd wird vom Kommandozeileninterpreter in der OEM-Codepage gelesen
#     (850/437), nicht in 1252 und erst recht nicht in UTF-8. Dort ist reines
#     ASCII das einzige, was auf jeder Maschine dasselbe bedeutet.
NICHT_ASCII=""
for f in $(cd "$KIT" && ls pwsh/entry/*.cmd 2>/dev/null); do
    LC_ALL=C grep -q $'[^ -~\t\r]' "$KIT/$f" && NICHT_ASCII="$NICHT_ASCII $f"
done
w_pruefe "alle .cmd sind reines ASCII" "${NICHT_ASCII:-keine}" "keine"

# b) Ausgeliefert werden muss der ganze Bootstrap, nicht die Haelfte.
for datei in pwsh/install.ps1 pwsh/kit-einrichten.ps1 pwsh/kit-test.ps1 \
             pwsh/entry/team.config.ps1 pwsh/scripts/team-auth-setup.ps1 \
             pwsh/scripts/team-init.ps1 pwsh/pruefe-windows.ps1 \
             pwsh/lib.psm1 pwsh/redteam.ps1; do
    w_pruefe "ausgeliefert: $datei" "$([ -f "$KIT/$datei" ] && echo ja || echo nein)" "ja"
done

if ! command -v pwsh >/dev/null 2>&1; then
    # KEIN Fehler, aber auch kein Schweigen: Der Gleichstand ist auf dieser
    # Maschine UNGEPRUEFT, und das gehoert in die Ausgabe. Ein uebersprungener
    # Nachweis, den niemand sieht, liest sich am Ende wie ein bestandener.
    gelb "  ! pwsh fehlt — der Gleichstand der Installer ist hier UNGEPRUEFT."
    echo  "      Das ist die halbe Zusicherung der pwsh-Bahn. Nachholen auf"
    echo  "      einer Maschine mit PowerShell 7:  bash bash/kit-test.sh"
else
    gruen "  ✓ pwsh $(pwsh -NoProfile -Command '$PSVersionTable.PSVersion.ToString()' 2>/dev/null)"
    # BL-161: Ein Pfad, der von bash nach pwsh gereicht wird, muss die
    # Schreibweise des ZIELS tragen. Als ARGUMENT erledigt das die MSYS-Schicht
    # von Git-Bash selbst — deshalb laufen die `-File`-Aufrufe weiter unten
    # unveraendert. INNERHALB eines `-Command`-Strings ist der Pfad aber blosser
    # TEXT, und den fasst sie nicht an: PowerShell las `/c/Users/...` als
    # `C:\c\Users\...` und meldete "Cannot find path". Auf Linux faellt das nie
    # auf, weil dort beide Seiten dieselbe Schreibweise haben — der Fehler war
    # erst im ersten Windows-Lauf zu sehen (BL-146).
    pwsh_pfad() {  # pwsh_pfad <pfad> — in der Schreibweise, die pwsh liest
        if command -v cygpath >/dev/null 2>&1; then cygpath -w "$1"; else printf '%s' "$1"; fi
    }
    # c) Syntax aller PowerShell-Dateien — das Gegenstueck zu `bash -n`.
    W_SYNTAX="$(pwsh -NoProfile -Command "
        \$schlecht = @()
        foreach (\$f in (Get-ChildItem -Path '$(pwsh_pfad "$KIT")' -Filter *.ps1 -Recurse -File)) {
            \$e = \$null
            [System.Management.Automation.Language.Parser]::ParseFile(\$f.FullName, [ref]\$null, [ref]\$e) | Out-Null
            if (\$e) { \$schlecht += \$f.Name }
        }
        \$schlecht -join ' '" 2>&1)"
    w_pruefe "Syntax aller *.ps1" "${W_SYNTAX:-sauber}" "sauber"

    # d) Der Gleichstand selbst.
    W_A="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-gleich-a-XXXXXX")"
    W_B="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-gleich-b-XXXXXX")"
    # Gleicher Basename in beiden Baeumen: Der Projektname leitet sich aus dem
    # Ordner ab und wuerde sonst als Unterschied durchschlagen, der keiner ist.
    for d in "$W_A/projekt" "$W_B/projekt"; do
        wegwerf_repo "$d"
    done
    bash "$KIT/bash/install.sh" "$W_A/projekt" --nicht-interaktiv --ohne-selbsttest >/dev/null 2>&1 || true
    pwsh -NoProfile -File "$KIT/pwsh/install.ps1" "$W_B/projekt" -NichtInteraktiv -OhneSelbsttest \
        >/dev/null 2>&1 || true
    # __pycache__ ist ein Artefakt der Testlaeufe beider Installer, kein Erzeugnis.
    # BL-163: .pytest_cache gehoert aus demselben Grund dazu — es schreibt
    # `lastfailed` nur, WENN etwas fehlschlug, und `nodeids` haengt am Stand
    # der Testdateien im Moment des Laufs. Beides beschreibt den Testlauf, nicht
    # das, was der Installer erzeugt hat.
    find "$W_A/projekt" "$W_B/projekt" \( -name __pycache__ -o -name .pytest_cache \) \
         -type d -exec rm -rf {} + 2>/dev/null || true
    # BL-162: `diff` endet mit 1, WENN es Unterschiede gibt — also genau in dem
    # Fall, fuer den diese Pruefung existiert. Unter `set -euo pipefail` riss
    # das den Lauf ab, still und ohne Meldung: Der Selbsttest starb an seinem
    # eigenen Befund, statt ihn auszugeben. Dieselbe Gattung wie BL-111.
    #
    # Sichtbar wurde es erst hier, weil die Baeume auf Linux immer gleich waren
    # und `diff` dort 0 lieferte. Ein Pruefer, der nur ueberlebt, solange er
    # nichts findet, ist keiner.
    #
    # `|| true` faengt beide Sorten: den Unterschied (1) und den echten Fehler
    # (2). Unterscheiden muss die Pruefung sie nicht — sie vergleicht die
    # AUSGABE gegen "identisch", und in beiden Faellen steht dort etwas.
    W_DIFF="$(diff -r --exclude=.git "$W_A/projekt" "$W_B/projekt" 2>&1 | head -20 || true)"
    w_pruefe "install.sh und install.ps1 erzeugen denselben Baum" "${W_DIFF:-identisch}" "identisch"
    w_pruefe "beide schreiben team.config.sh UND team.config.ps1" \
        "$([ -f "$W_B/projekt/team.config.sh" ] && [ -f "$W_A/projekt/team.config.ps1" ] && echo ja || echo nein)" "ja"
    rm -rf "$W_A" "$W_B"
fi

[ "$W_FEHLER" -eq 0 ] || exit 1

# BL-348: Ein roter Selbsttest des Installers haelt Schritt 2 nicht mehr an —
# er darf deshalb hier nicht verloren gehen.
if [ "$SELBSTTEST_ROT" -eq 1 ]; then
    rot "
✗ Kit-Selbstverifikation NICHT grün: Der Selbsttest des Installers war rot (Schritt 2, BL-348)."
    exit 1
fi

gruen "
✓ Kit-Selbstverifikation grün."
