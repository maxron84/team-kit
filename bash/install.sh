#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: install.ps1
# install.sh — installiert das T.E.A.M. in ein Zielprojekt.
#
# Aufruf:  bash bash/install.sh <zielpfad> [--nicht-interaktiv] [--force|--update]
#                                          [--nur-bash|--nur-pwsh|--beide-bahnen]
#                                          [--lokal]
#          bash bash/install.sh --hilfe
#
#   <zielpfad>          Das Projekt, in das das Team einziehen soll. Muss ein
#                       Git-Repository sein. Pflichtangabe (außer bei --hilfe).
#   --ohne-selbsttest   Ueberspringt den Regressionslauf am Ende. NUR fuer den
#                       Selbsttest des Kits gedacht (BL-195) — er betaetigt den
#                       Installer neunmal und pruefte sonst neunmal dasselbe.
#   --nicht-interaktiv  Keine Rückfragen; Werte aus den TEAM_INIT_*-Umgebungs-
#                       variablen oder den Defaults. Für Skripte und Tests.
#   --update            Nur die Team-INFRASTRUKTUR aktualisieren (Entrypoints
#                       ausser team.config.sh, team/lib.sh, team/redteam.sh,
#                       team/tools/, team/prompts/, team/tests/ und TEAM.md,
#                       die Bedienungsanleitung). Überschreibt KEINE Projektdaten:
#                       team.config.*, CLAUDE.md (mit --lokal AGENTS.md),
#                       CHANGELOG.md, Ledger, State und plans/ bleiben. In
#                       .gitignore, team.config.* und CLAUDE.md trägt es nur nach,
#                       was das Kit seit dem letzten Update neu hat (Kit-BL-311).
#                       Der richtige Weg, um ein bestehendes Projekt auf
#                       eine neue Kit-Version zu heben.
#   --force             Vorhandene Dateien überschreiben (Standard: überspringen).
#
#   ⚠  --force ist NUR für eine kaputte Erstinstallation gedacht, NIE für ein
#      gelebtes Projekt: Es überschreibt auch .budget-ledger (Kostenhistorie
#      weg), .ralph-state (Kaskadenstand zurück auf 1), das Beutebuch (alle
#      Funde weg), CHANGELOG.md, plans/*.md und team.config.sh (Smoke-Test
#      weg). Empirisch nachgestellt, siehe BL-8. Für Updates: --update.
#
#   --nur-bash          Nur die bash-Bahn ablegen (Entrypoints *.sh,
#                       team/lib.sh, team.config.sh).
#   --nur-pwsh          Nur die pwsh-Bahn ablegen (Entrypoints *.cmd/*.ps1,
#                       team/lib.psm1, team.config.ps1).
#                       Ohne beide Schalter kommen BEIDE Bahnen — die Abwahl
#                       ist ausdrücklich und kommt vom Anwender (BL-119).
#                       Mit --update stellen beide ein bestehendes Projekt
#                       um: Die andere Bahn wird entfernt, soweit sie
#                       unverändert aus dem Kit stammt (Kit-BL-526).
#   --beide-bahnen      Nur mit --update: eine früher abgewählte Bahn wieder
#                       zurückholen. Schließt --nur-bash/--nur-pwsh aus.
#   --lokal             Dazu die Werkbank des local kit (Skizze H, Welle S5a):
#                       team/werkbank/ samt ihren Tests, werkbank.toml in der
#                       Wurzel (nur wenn sie fehlt) und /notizen/ in der
#                       .gitignore. Bei der Erstinstallation steht
#                       TEAM_PROGRAMM_BAU dann auf ihr, und alle sechs Rollen
#                       laufen lokal (Kit-BL-529). Interaktiv fragt das
#                       Interview nur Zweck, Sprache, Technik und Auslieferung,
#                       und der Installer committet selbst (Kit-BL-531). Mit --update holt
#                       es die Werkbank nach; ein Projekt, das sie hat, bekommt
#                       sie bei jedem Update neu.
#   -h, --hilfe, --help Diesen Kopf ausgeben und sonst nichts tun.
#
# Umgebungsvariablen für den nicht-interaktiven Betrieb:
#   TEAM_INIT_PROJEKT TEAM_INIT_PRODUKTIVCODE TEAM_INIT_TEST_ORDNER
#   TEAM_INIT_PLAN_ORDNER TEAM_INIT_SMOKE_TEST TEAM_INIT_TECH_STACK
#   TEAM_INIT_WEITERER_CODE (BL-52) TEAM_INIT_DOMAENEN TEAM_INIT_COMMIT_MODUS
#   Mit --lokal dazu: TEAM_INIT_ZWECK TEAM_INIT_SPRACHE TEAM_INIT_DEPLOY
#
# Der Installer ist idempotent: ein zweiter Lauf überschreibt nichts, sondern
# meldet, was bereits vorhanden ist.
set -euo pipefail

# Zwei Anker seit der Bahn-Trennung: BAHN ist <kit>/bash (hier liegt dieses
# Skript), KIT die Wurzel des Kits. Der Installer liest aus BEIDEN Bahnen —
# er installiert bewusst auch die pwsh-Seite (siehe Begruendung weiter unten).
BAHN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KIT="$(dirname "$BAHN")"
ZIEL=""
INTERAKTIV=1
FORCE=0
LOKAL=0
# BL-195: Der installer-eigene Regressionslauf ist bei einer ERSTINSTALLATION
# die einzige Stelle, an der ein Anwender erfaehrt, dass seine Maschine das Kit
# nicht traegt. Im SELBSTTEST des Kits ist er eine Wiederholung: Dort wird der
# Installer neunmal betaetigt, und sechs dieser Laeufe pruefen, was dieselbe
# Stufe gleich darauf ohnehin explizit prueft. Gemessen 2026-08-26: 19:20 je
# Durchgang, rund zwei Stunden Wiederholung in EINEM Selbsttest.
#
# Ein Nachweis, der einen halben Arbeitstag kostet, wird nicht gefahren — und
# ein Selbsttest, den niemand faehrt, ist genau der Zustand, den BL-145 gerade
# behoben hat. Deshalb ein Schalter, den NUR der Selbsttest setzt. Die
# Voreinstellung bleibt "fahren", und der Uebersprung ist LAUT: Ein stiller
# Uebersprung liest sich hinterher wie ein bestandener Nachweis.
OHNE_SELBSTTEST=0
UPDATE=0
# Welche Bahnen installiert werden. Default ist BEIDE — siehe die ausfuehrliche
# Begruendung am Kopierblock: die zwei Konfigurationen sind zwei Generate EINER
# Quelle, und wer nur eine Bahn bekommt, schreibt die andere irgendwann von
# Hand. Die Abwahl ist deshalb ausdruecklich und kommt vom Anwender, nie vom
# Installer (BL-119).
NUR_BAHN=""
# BL-147: Der Rueckweg aus BL-119 — "ein Update macht das Projekt wieder
# vollstaendig" — war bis hierher der Default und damit ein Automatismus.
# Jetzt ist er ein Schalter. Begruendung am Erkennungsblock im Update-Pfad.
BEIDE_BAHNEN=0

# BL-139: Die Regeltexte nennen Pfade — und in einer einbahnigen Ablage nennen
# sie damit Dateien, die es dort nicht gibt. Im Feld (Feld B, mit
# --nur-pwsh installiert) waren das 14 tote .sh-Pfade in CLAUDE.md und 23 in
# TEAM.md. Am teuersten team.config.sh: Der Regeltext schickte jede Rolle
# dorthin, um TEAM_SMOKE_TEST nachzutragen, waehrend team/lib.psm1
# team.config.ps1 liest — zwei einander widersprechende Anweisungen im selben
# Systemprompt, und der Fehlermodus ist STILL. Wer der Regel folgt, legt eine
# Datei an, die nie gelesen wird: kein Abbruch, keine Meldung, der Wert wirkt
# einfach nicht.
#
# Gebaut als Platzhalter statt als Nachbearbeitung der fertigen Datei: Die
# Vorlage sagt dann selbst, welche Stellen bahnabhaengig sind, und eine neu
# dazugeschriebene Zeile faellt im Test auf, statt still die alte Bahn zu
# nennen. Die Zwei-Bahnen-Tabelle in TEAM.md und der Ablage-Block in
# CLAUDE.md.vorlage bleiben ausdruecklich literal — sie STELLEN die Bahnen
# GEGENUEBER, das ist ihr Zweck.
#
# Vorbelegt ist die bash-Bahn: In einer zweibahnigen Ablage (dem Default) liegt
# beides, und der gerenderte Text bleibt damit Byte fuer Byte der von vorher.
# Nur --nur-pwsh aendert etwas.
bahn_werte() {
    if [ "$NUR_BAHN" = "pwsh" ]; then
        BAHN_RUF='.\'         ; BAHN_ENDUNG='.cmd'
        BAHN_KONFIG='team.config.ps1'
        BAHN_LIB='team/lib.psm1'; BAHN_REDTEAM='team/redteam.ps1'
    else
        BAHN_RUF='./'          ; BAHN_ENDUNG='.sh'
        BAHN_KONFIG='team.config.sh'
        BAHN_LIB='team/lib.sh' ; BAHN_REDTEAM='team/redteam.sh'
    fi
}

# Der Hilfetext IST der Dateikopf, keine zweite Fassung daneben: Eine Abschrift
# laeuft irgendwann auseinander, und dann sagt --hilfe etwas anderes als die
# Datei (dieselbe Lehre wie BL-154). Gelesen wird ab Zeile 3 — Zeile 1 ist die
# Shebang, Zeile 2 die Bahn-Kopfzeile, beides Maschinensache — bis zur ersten
# Zeile, die kein Kommentar mehr ist. Waechst der Kopf, waechst die Hilfe mit.
hilfe() {
    sed -n '3,${
        /^#/!q
        s/^# \{0,1\}//
        p
    }' "${BASH_SOURCE[0]}"
}

for arg in "$@"; do
    case "$arg" in
        -h|--hilfe|--help)  hilfe; exit 0 ;;
        --nicht-interaktiv) INTERAKTIV=0 ;;
        --ohne-selbsttest)  OHNE_SELBSTTEST=1 ;;
        --force)            FORCE=1 ;;
        --update)           UPDATE=1 ;;
        --nur-bash)         NUR_BAHN="bash" ;;
        --nur-pwsh)         NUR_BAHN="pwsh" ;;
        --beide-bahnen)     BEIDE_BAHNEN=1 ;;
        --lokal)            LOKAL=1 ;;
        -*) echo "Unbekannte Option: $arg" >&2; exit 2 ;;
        *)  ZIEL="$arg" ;;
    esac
done

if [ "$BEIDE_BAHNEN" -eq 1 ] && [ -n "$NUR_BAHN" ]; then
    printf '\033[31m%s\033[0m\n' "FEHLER: --beide-bahnen und --nur-$NUR_BAHN schliessen sich aus."
    echo "  --beide-bahnen holt eine fehlende Bahn zurueck, --nur-* waehlt eine ab."
    exit 2
fi

# BL-139: Erst JETZT stehen die Schalter fest — vorher waeren die Werte geraten.
# (Nach der Bahn-Erkennung im Update-Pfad wird erneut gerufen, BL-147.)
bahn_werte

# Kit-BL-420 (Skizze H, Welle S15a): die Datei, die das Projekt beschreibt. Im
# local kit liest niemand eine CLAUDE.md — die Rollen tragen ihre Vorgaben in
# der Werkbank, und Cline laedt nur .clinerules/ und AGENTS.md. Mit --lokal
# kommt deshalb eine kurze AGENTS.md statt der 850 Zeilen fuer Claude Code.
REGELN="CLAUDE.md"
[ "$LOKAL" -eq 1 ] && REGELN="AGENTS.md"

# Gehoert die Datei zu einer abgewaehlten Bahn? Entscheidet ueber die ENDUNG,
# weil das Kit an dieser Stelle Kit-Pfade (bash/entry/…) auf Projekt-Pfade
# (ralph.sh in der Wurzel) abbildet und der Bahn-Ordner damit weg ist.
bahn_abgewaehlt() {
    case "$NUR_BAHN" in
        bash) case "$1" in *.ps1|*.psm1|*.cmd) return 0 ;; esac ;;
        pwsh) case "$1" in *.sh) return 0 ;; esac ;;
    esac
    return 1
}

# BL-147: Liegt diese Bahn im Zielprojekt? Gefragt wird nach den Dateien, die
# das KIT ausliefert — nicht nach der Endung. Ein projekteigenes deploy.ps1
# ist keine pwsh-Bahn, und ein build.sh macht aus einem Windows-Projekt kein
# zweibahniges. Genau daran haette eine Endungs-Heuristik im Feld vorbeigelesen.
bahn_liegt_da() {  # bahn_liegt_da <bash|pwsh> — 0, wenn diese Bahn da ist
    local f
    if [ "$1" = "bash" ]; then
        for f in "$KIT"/bash/entry/*.sh; do
            [ -f "$ZIEL/$(basename "$f")" ] && return 0
        done
        [ -f "$ZIEL/team/lib.sh" ] && return 0
        [ -f "$ZIEL/team/redteam.sh" ] && return 0
    else
        for f in "$KIT"/pwsh/entry/*.ps1 "$KIT"/pwsh/entry/*.cmd; do
            [ -e "$f" ] || continue
            [ -f "$ZIEL/$(basename "$f")" ] && return 0
        done
        [ -f "$ZIEL/team/lib.psm1" ] && return 0
        [ -f "$ZIEL/team/redteam.ps1" ] && return 0
    fi
    return 1
}

# Kit-BL-529 (Welle S56): die Wege der sechs Rollen in einer Konfiguration auf lokal (sh und ps1).
werkbank_wege_lokal() {  # werkbank_wege_lokal <datei>
    "$PYTHON" - "$1" <<'PY'
import re
import sys
p = sys.argv[1]
roh = open(p, "rb").read()
bom = roh.startswith(b"\xef\xbb\xbf")
t = roh.decode("utf-8-sig")
r = "RALPH|HARRY|MARV|FRANK|AXEL|ARCHITEKT"
t = re.sub(r'^(TEAM_WEG_(?:%s)="\$\{TEAM_WEG_(?:%s):-)entfernt(\}")' % (r, r), r"\1lokal\2", t, flags=re.M)
t = re.sub(r"^(\$TEAM_WEG_(?:%s) = Team-Wert 'TEAM_WEG_(?:%s)' ')entfernt(')" % (r, r), r"\1lokal\2", t, flags=re.M)
open(p, "wb").write((b"\xef\xbb\xbf" if bom else b"") + t.encode("utf-8"))
PY
}

# Kit-BL-526 (Welle S55): die Kit-Dateien beider Bahnen, relativ zum Projekt (Entrypoints, Kern unter team/).
bahn_kitdateien() {
    local f
    for f in "$KIT"/bash/entry/*.sh "$KIT"/pwsh/entry/*.ps1 "$KIT"/pwsh/entry/*.cmd; do
        [ -e "$f" ] && basename "$f"
    done
    printf '%s\n' team/lib.sh team/redteam.sh team/lib.psm1 team/redteam.ps1
}

# Kit-BL-525 (Welle S55): Am Ende sagt der Installer, welche Bahnen liegen und wie man umstellt. Im Feld lagen in
# zwei Projekten des local kit unter Linux je 27 Dateien der pwsh-Bahn, und der Owner fragte: „Moment mal, aus
# welchem Grund wurden hier bei beiden Feldprojekten die pwsh Bahn je mitinstalliert?“
bahnen_satz() {
    local da=""
    bahn_liegt_da bash && da="bash"
    bahn_liegt_da pwsh && da="${da:+$da und }pwsh"
    echo "  Bahnen: ${da:-keine}. Umstellen: bash $KIT/bash/install.sh \"$ZIEL\" --update"
    echo "    mit --nur-bash, --nur-pwsh oder --beide-bahnen (Kit-BL-526)"
}

rot()  { printf '\033[31m%s\033[0m\n' "$*"; }
gruen(){ printf '\033[32m%s\033[0m\n' "$*"; }
gelb() { printf '\033[33m%s\033[0m\n' "$*"; }
kopf() { printf '\n\033[1m%s\033[0m\n' "$*"; }

[ -n "$ZIEL" ] || { rot "FEHLER: Kein Zielpfad angegeben."; echo "Aufruf: bash bash/install.sh <zielpfad>"; echo "Alle Optionen: bash bash/install.sh --hilfe"; exit 2; }
[ -d "$ZIEL" ] || { rot "FEHLER: Zielpfad existiert nicht: $ZIEL"; exit 2; }
ZIEL="$(cd "$ZIEL" && pwd)" || exit 2

# BL-109: "Der Block ist da" heisst NICHT "der Block ist vollstaendig". Das
# Fragment waechst mit dem Kit; wer frueh installiert und seither brav --update
# gefahren hat, blieb bisher dauerhaft auf dem Fragmentstand seines
# Installationstages — der Installer meldete dabei sogar Erfolg ("enthaelt den
# Block bereits") und der --update-Pfad sah gar nicht erst hin. Im Feld
# (Feld A) fehlten so .team-focus-harry und
# .team-focus-marv: beide standen nach JEDEM Sweep als untracked im Baum, sahen
# im Closeout wie unfertige Arbeit aus, und ein unachtsames `git add -A` haette
# einen Fokus-String verewigt, der fuer genau einen Lauf galt.
#
# Ergaenzt wird nur bei der ERSTINSTALLATION und nur der ganze Block. Fehlende
# Einzelzeilen werden ausschliesslich GEMELDET: Eine fehlende Zeile kann eine
# bewusst entfernte sein, und --update fasst Projektdateien grundsaetzlich
# nicht an. Der stille Fall ist der teure — die Meldung ist die risikofreie
# Haelfte und loeste den Fall im Feld vollstaendig.
gitignore_abgleich() {  # gitignore_abgleich <ergaenzen|melden>
    local zeile z fehlende="" nachtrag="" fehlzahl=0
    if [ "$1" = "ergaenzen" ] && \
       ! grep -q "T.E.A.M.-Loop-Laufzeitartefakte" "$ZIEL/.gitignore" 2>/dev/null; then
        cat "$KIT/bootstrap/gitignore.fragment" >> "$ZIEL/.gitignore"
        gruen "  ✓ .gitignore ergänzt"
        return 0
    fi
    # BL-233 (2): Eine Datei, die schon im INDEX liegt, ignoriert Git nicht —
    # eine reine Vorlagenaenderung erreicht ein Bestandsprojekt dort nie. Im
    # Feld lag `.vollautomatik-state` getrackt im Projekt, und der Guard
    # forderte bei jedem Rollenstart "bitte committen". Gemeldet, nicht
    # ausgetragen: --update fasst den Index des Projekts nicht an.
    local im_index
    im_index="$(cd "$ZIEL" 2>/dev/null && while IFS= read -r z || [ -n "$z" ]; do
                    case "$z" in ''|'#'*|'!'*) continue ;; esac
                    # Ein fuehrender Schraegstrich verankert in der .gitignore an
                    # der Wurzel — als Pathspec waere er ein absoluter Pfad.
                    git ls-files -- "${z#/}" 2>/dev/null || true
                done < "$KIT/bootstrap/gitignore.fragment" | sort -u)"
    if [ -n "$im_index" ]; then
        gelb "  ! Diese Laufzeitdateien liegen im Git-Index — die .gitignore greift für sie NICHT (Kit-BL-233):"
        printf '%s\n' "$im_index" | while IFS= read -r z; do gelb "      $z"; done
        gelb "    Austragen (die Dateien bleiben liegen):"
        gelb "      git -C \"$ZIEL\" rm --cached -- $(printf '%s ' $im_index)"
    fi
    # Verglichen wird Zeile fuer Zeile, nicht der Block als Ganzes: Der Block
    # kann seit Jahren dastehen und trotzdem die Haelfte der Vorlage vermissen.
    while IFS= read -r zeile || [ -n "$zeile" ]; do
        case "$zeile" in ''|'#'*) continue ;; esac
        if ! grep -Fxq -- "$zeile" "$ZIEL/.gitignore" 2>/dev/null; then
            fehlende="$fehlende$zeile
"
            nachtrag="$nachtrag '$zeile'"
            fehlzahl=$((fehlzahl + 1))
        fi
    done < "$KIT/bootstrap/gitignore.fragment"
    if [ "$fehlzahl" -eq 0 ]; then
        gruen "  ✓ .gitignore enthält den Block vollständig"
        return 0
    fi
    gelb "  ! .gitignore liegt $fehlzahl Zeile(n) hinter der Vorlage — es fehlen:"
    printf '%s' "$fehlende" | while IFS= read -r z; do gelb "      $z"; done
    gelb "    Nicht automatisch ergänzt (eine fehlende Zeile kann eine bewusst"
    gelb "    entfernte sein) — nachtragen mit:"
    gelb "      printf '%s\\n'$nachtrag >> \"$ZIEL/.gitignore\""
}

# gitattributes_abgleich — die Zeilenenden, mit denen das Projekt AUSCHECKT.
#
# BL-136, dieselbe Bauart wie gitignore_abgleich und aus demselben Grund
# geschrieben. Das Kit-Repo haelt diese Regel seit Langem fuer sich selbst; die
# ZIELPROJEKTE bekamen nie eine .gitattributes. Sie schuetzte damit genau dort
# nicht, wo das Kit im Feld laeuft.
#
# Der Fall entsteht NICHT bei der Installation — der Installer schreibt mit LF.
# Er entsteht beim naechsten Klon oder Checkout, unter Git for Windows mit dem
# Auslieferungswert core.autocrlf=true: Dann traegt jede .sh CRLF, an die
# Shebang-Zeile haengt sich ein Wagenruecklauf, und bash sucht einen
# Interpreter, dessen Name auf genau dieses unsichtbare Zeichen endet. Die
# Meldung lautet "bad interpreter" und sieht nach einer kaputten Installation
# aus. Weit weg von der Ursache, auf einer anderen Maschine, oft Wochen
# spaeter.
#
# Ergaenzt wird nur bei der ERSTINSTALLATION, gemeldet beim Update — die Datei
# gehoert dem Projekt (Bauart BL-109).
gitattributes_abgleich() {  # gitattributes_abgleich <ergaenzen|melden>
    local zeile z fehlende="" nachtrag="" fehlzahl=0
    if [ "$1" = "ergaenzen" ] && \
       ! grep -q "T.E.A.M.-Zeilenenden" "$ZIEL/.gitattributes" 2>/dev/null; then
        cat "$KIT/bootstrap/gitattributes.fragment" >> "$ZIEL/.gitattributes"
        gruen "  ✓ .gitattributes ergänzt"
        return 0
    fi
    # Zeile fuer Zeile wie beim .gitignore: Der Block kann dastehen und
    # trotzdem die Haelfte der Vorlage vermissen.
    while IFS= read -r zeile || [ -n "$zeile" ]; do
        case "$zeile" in ''|'#'*) continue ;; esac
        if ! grep -Fxq -- "$zeile" "$ZIEL/.gitattributes" 2>/dev/null; then
            fehlende="$fehlende$zeile
"
            nachtrag="$nachtrag '$zeile'"
            fehlzahl=$((fehlzahl + 1))
        fi
    done < "$KIT/bootstrap/gitattributes.fragment"
    if [ "$fehlzahl" -eq 0 ]; then
        gruen "  ✓ .gitattributes enthält den Block vollständig"
        return 0
    fi
    gelb "  ! .gitattributes liegt $fehlzahl Zeile(n) hinter der Vorlage — es fehlen:"
    printf '%s' "$fehlende" | while IFS= read -r z; do gelb "      $z"; done
    gelb "    Nicht automatisch ergänzt (die Datei gehört dem Projekt) —"
    gelb "    nachtragen mit:"
    gelb "      printf '%s\\n'$nachtrag >> \"$ZIEL/.gitattributes\""
    gelb "    Danach EINMAL neu einlesen, sonst wirkt es erst beim nächsten"
    gelb "    Klon:  git -C \"$ZIEL\" add --renormalize ."
}

# python_abgleich — steht in der Konfiguration ein Interpreter, der ANTWORTET?
#
# BL-133, derselbe Schnitt wie BL-109 bei der .gitignore: "--update fasst
# team.config.* nicht an" ist richtig; "sieht sie gar nicht an" war es nicht.
#
# Ein Projekt, das vor BL-122/BL-131 eingerichtet wurde, traegt in BEIDEN
# Konfigurationen den Namen `python3` — die Vorlagen hatten damals gar keinen
# Platzhalter, es gab nichts zu fuellen. Unter Windows ist dieser Name nicht
# abwesend, sondern BELEGT: der App-Execution-Alias aus dem Microsoft Store.
# Er startet, schreibt "Python was not found" und endet mit 49.
#
# Die Wirkung ist deshalb keine Fehlermeldung, sondern eine LEERE Zahl.
# `team-status --budget` zeigte "real via API abgerechnet:  USD" — nicht null,
# nicht Fehler, leer. Der komplette Kostenpfad war seit dem Installationstag
# tot, und jedes Update meldete Erfolg.
#
# Geprueft wird der START, nicht die Existenz: `command -v` findet den Alias
# (das ist die Lehre aus BL-122). Gemeldet, nicht repariert — die
# Konfiguration traegt Projektdaten; der Nachtrag steht als kopierbare Zeile
# daneben.
python_aus_config() {  # python_aus_config <konfigdatei>
    local name
    name="$(sed -n 's/.*[-:"'"'"'$ ]\([A-Za-z0-9_.]*\) team\/tools\/kosten\.py.*/\1/p' \
            "$1" | head -1)"
    if [ "$name" = "TEAM_PYTHON" ]; then
        # Die Werkzeugzeile zeigt auf die Variable — der Name steht eine Zeile
        # hoeher. `tr -d` davor, weil dieser Ausdruck als einziger am
        # ZEILENENDE ankert: Eine team.config.sh, die unter Windows liegt, hat
        # CRLF, und dann steht zwischen `}"` und dem Anker noch ein
        # Wagenruecklauf. Das sed aus Git for Windows nimmt ihn von sich aus
        # weg, GNU sed unter Linux nicht — der Fall waere also ausgerechnet
        # dort rot, wo diese Bahn zu Hause ist.
        name="$(tr -d '\r' < "$1" \
                | sed -n 's/^TEAM_PYTHON="\${TEAM_PYTHON:-\(.*\)}"$/\1/p' | head -1)"
    fi
    printf '%s' "$name"
}

# --- konfig_abgleich (BL-200) -------------------------------------------------
# Der Grundsatz "--update fasst team.config.* nicht an" ist richtig; die Datei
# traegt Projektwerte. Es gab aber KEINEN Schritt, der die SCHLUESSELMENGE
# abgleicht: Ein Wert, den die Vorlage neu einfuehrt, erreichte eine bestehende
# Installation nie — und wurde auch nicht gemeldet.
#
# Gemessen im Feld (Feld B, 2026-08-27), nicht vermutet: Nach einem Update
# fehlten in team.config.ps1 VIER Werte, die die Vorlage inzwischen setzt.
# TEAM_MELDUNG_TOOL (BL-182) ist dabei HART — `Team-Werkzeug ''` laeuft in
# `& $null` und bricht ab, fuer JEDES Verb des Rueckkanals. Das Update hat dort
# den Fix ausgeliefert und den Fehler mit woertlich derselben Meldung
# wiederhergestellt, nur eine Zeile tiefer. Jeder kuenftige Fix, der einen
# neuen Konfigurationswert einfuehrt, waere im Feld ab dem Update ein REGRESS
# statt eines Fixes, und welche Klasse er trifft, entschiede der Zufall.
#
# Derselbe Schnitt wie python_abgleich (BL-133) und wie BL-109 bei der
# .gitignore, nur fuer die ganze Schluesselmenge statt fuer EINEN Wert.
#
# GEMELDET, NICHT REPARIERT: Der Installer kennt die Werte dieses Projekts
# nicht, und TEAM_KIT_PFAD ist Maschinensache.
konfig_schluessel() {  # konfig_schluessel <datei> <sh|ps1>
    # tr -d '\r' aus demselben Grund wie in python_aus_config: Eine unter
    # Windows angelegte Konfiguration traegt CRLF, und GNU sed nimmt den
    # Wagenruecklauf nicht von sich aus weg.
    case "$2" in
        sh)  tr -d '\r' < "$1" | sed -n 's/^\(TEAM_[A-Z0-9_]*\)=.*/\1/p' ;;
        ps1) tr -d '\r' < "$1" | sed -n 's/^\$\(TEAM_[A-Z0-9_]*\)[[:space:]]*=.*/\1/p' ;;
    esac
}

# konfig_vorlagenzeile <vorlage> <name>: die kopierbare Zeile aus der VORLAGE.
konfig_vorlagenzeile() {
    tr -d '\r' < "$1" | grep -m1 -E "^\\\$?$2[[:space:]=]" || true
}

konfig_abgleich() {
    local eintrag datei bahn vorlage installiert fehlend name zeile
    local hart=0 gefunden=0
    for eintrag in "team.config.sh:sh:bash/entry/team.config.sh" \
                   "team.config.ps1:ps1:pwsh/entry/team.config.ps1"; do
        datei="${eintrag%%:*}"
        bahn="$(printf '%s' "$eintrag" | cut -d: -f2)"
        vorlage="$KIT/$(printf '%s' "$eintrag" | cut -d: -f3)"
        installiert="$ZIEL/$datei"
        [ -f "$installiert" ] && [ -f "$vorlage" ] || continue
        gefunden=1
        fehlend="$(comm -23 \
            <(konfig_schluessel "$vorlage" "$bahn" | sort -u) \
            <(konfig_schluessel "$installiert" "$bahn" | sort -u))"
        if [ -z "$fehlend" ]; then
            gruen "  ✓ $datei: alle Werte der Vorlage sind da"
            continue
        fi
        while IFS= read -r name; do
            [ -z "$name" ] && continue
            # Ein Wert, der OHNE Inhalt hart abbricht, verdient einen ROTEN
            # Befund statt eines gelben Hinweises: Die Installation ist danach
            # nicht unvollstaendig, sondern kaputt. Erkannt an der GATTUNG und
            # nicht an einer Namensliste — eine leere Werkzeugzeile laeuft in
            # einen Aufruf ohne Programm.
            case "$name" in
                *_TOOL)
                    hart=1
                    rot  "  ✗ $datei: $name fehlt — OHNE diesen Wert bricht der Aufruf ab (BL-200)."
                    ;;
                *)
                    gelb "  ! $datei: $name fehlt — die Bibliothek hat einen Rueckfall (BL-200)."
                    ;;
            esac
            # Die kopierbare Zeile kommt aus der VORLAGE und nicht aus dem Kopf
            # des Lesers. Steht darin noch ein Platzhalter, ist der Wert
            # Projekt- oder Maschinensache; das wird ausdruecklich gesagt,
            # statt den Leser eine geschweifte Klammer eintragen zu lassen.
            zeile="$(konfig_vorlagenzeile "$vorlage" "$name")"
            [ -n "$zeile" ] && gelb "      $zeile"
            case "$zeile" in
                *'{{'*) gelb "      (Der Platzhalter ist Projekt- oder Maschinensache — von Hand fuellen.)" ;;
            esac
        done <<< "$fehlend"
        gelb "    Nachtragen von Hand — --update fasst die Datei bewusst nicht an."
    done
    [ "$gefunden" -eq 1 ] || gelb "  ! keine Konfiguration gefunden"
    [ "$hart" -eq 0 ]
}

# --- basis_werkzeug (Kit-BL-311) ----------------------------------------------
# Das Update traegt Neues aus der Kit-Fassung selbst nach: was seit dem letzten
# Update in .gitignore-Fragment, Konfigurationsvorlage oder CLAUDE.md-Vorlage
# dazugekommen ist. Was damals schon da war und im Projekt fehlt, ist bewusst
# entfernt und wird weiter nur gemeldet (BL-109, BL-200). Die Logik steht EINMAL
# in geteilt/tools/kit_basis.py, fuer beide Bahnen; hier nur die Darstellung:
# `ok` gruen, `!` gelb, `-` als eingerueckte Folgezeile. Rueckgabe ist der
# Exit-Code des Werkzeugs (11: keine Basis — dann gilt der bisherige Weg).
basis_werkzeug() {  # basis_werkzeug <verb> <argumente>...
    local ausgabe zeile rc=0
    [ "${PYTHON_GEFUNDEN:-0}" -eq 1 ] || return 11
    ausgabe="$("$PYTHON" "$KIT/geteilt/tools/kit_basis.py" "$@" 2>&1)" || rc=$?
    while IFS= read -r zeile; do
        # Ein Python unter Windows schreibt CRLF in die Pipe; der
        # Wagenruecklauf bliebe sonst am Zeilenende haengen.
        zeile="${zeile%$'\r'}"
        case "$zeile" in
            'ok '*) gruen "  ✓ ${zeile#ok }" ;;
            '! '*)  gelb  "  ! ${zeile#! }" ;;
            '- '*)  echo  "  ${zeile#- }" ;;
            '')     ;;
            *)      echo  "  $zeile" ;;
        esac
    done <<< "$ausgabe"
    return "$rc"
}

python_abgleich() {
    local datei name gefunden=0 kaputt=0 alt
    for datei in "$ZIEL/team.config.sh" "$ZIEL/team.config.ps1"; do
        [ -f "$datei" ] || continue
        gefunden=1
        name="$(python_aus_config "$datei")"
        if [ -z "$name" ]; then
            gelb "  ! $(basename "$datei"): kein Interpretername auffindbar —"
            gelb "    bitte die Zeile mit team/tools/kosten.py von Hand ansehen."
            continue
        fi
        if command -v "$name" >/dev/null 2>&1 && \
           "$name" -c 'import sys; sys.exit(0 if sys.version_info[:2] >= (3, 11) else 1)' \
                >/dev/null 2>&1; then
            gruen "  ✓ $(basename "$datei"): '$name' startet und ist Python 3.11+"
            continue
        fi
        kaputt=1
        # Startet er, ist er nur zu alt (seit Skizze H, Welle S5 verlangt das
        # Kit 3.11): Die Abhilfe ist ein neueres Python, nicht ein anderer Name
        # — dieselbe Unterscheidung wie in kit-einrichten.sh.
        alt=""
        if command -v "$name" >/dev/null 2>&1; then
            alt="$("$name" -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null)" || alt=""
        fi
        if [ -n "$alt" ]; then
            rot   "  ✗ $(basename "$datei"): '$name' ist Python $alt — zu alt (gebraucht wird 3.11 oder neuer)."
        else
            rot   "  ✗ $(basename "$datei"): '$name' antwortet auf dieser Maschine nicht."
        fi
        if [ "$PYTHON_GEFUNDEN" -eq 1 ]; then
            gelb "    Hier laeuft Python 3.11+ unter dem Namen '$PYTHON'."
        elif [ -n "$alt" ]; then
            gelb "    Es liess sich kein Python 3.11+ finden — erst Python aktualisieren."
        else
            gelb "    Es liess sich auch kein anderer Name finden — Python fehlt."
        fi
        case "$(basename "$datei")" in
            team.config.sh)
                gelb "    Nachtragen (--update fasst die Datei nicht an):"
                gelb "      TEAM_PYTHON=\"\${TEAM_PYTHON:-$PYTHON}\""
                gelb "      TEAM_BEUTEBUCH_TOOL=\"\${TEAM_BEUTEBUCH_TOOL:-\$TEAM_PYTHON team/tools/beutebuch.py}\""
                gelb "      TEAM_KOSTEN_TOOL=\"\${TEAM_KOSTEN_TOOL:-\$TEAM_PYTHON team/tools/kosten.py}\""
                ;;
            team.config.ps1)
                gelb "    Nachtragen (--update fasst die Datei nicht an):"
                gelb "      \$TEAM_BEUTEBUCH_TOOL = Team-Wert 'TEAM_BEUTEBUCH_TOOL' '$PYTHON team/tools/beutebuch.py'"
                gelb "      \$TEAM_KOSTEN_TOOL    = Team-Wert 'TEAM_KOSTEN_TOOL'    '$PYTHON team/tools/kosten.py'"
                # BL-200, Nebenbefund: TEAM_MELDUNG_TOOL ist seit BL-182 die
                # DRITTE Zeile derselben Bauart und fehlte hier.
                gelb "      \$TEAM_MELDUNG_TOOL   = Team-Wert 'TEAM_MELDUNG_TOOL'   '$PYTHON team/tools/kit_meldung.py'"
                ;;
        esac
    done
    [ "$gefunden" -eq 1 ] || gelb "  ! keine Konfiguration gefunden"
    [ "$kaputt" -eq 0 ]
}

if [ "$UPDATE" -eq 1 ] && [ "$FORCE" -eq 1 ]; then
    rot "FEHLER: --update und --force schliessen sich aus."
    echo "  --update hebt ein gelebtes Projekt sicher auf eine neue Kit-Version."
    echo "  --force ueberschreibt ALLES, auch Ledger, State und Beutebuch."
    exit 2
fi

# ---------------------------------------------------------------- Update-Pfad
# BL-8: Bis hierher gab es fuer ein bestehendes Projekt keinen sicheren Weg auf
# eine neue Kit-Version. Ohne Flag ueberspringt der Installer jede vorhandene
# Datei (aendert also nichts), mit --force ueberschreibt er auch die
# PROJEKTDATEN — empirisch nachgestellt: .budget-ledger geleert, .ralph-state
# auf 1 zurueck, Beutebuch-Funde weg, TEAM_SMOKE_TEST aus team.config.sh
# verschwunden. Beides unbrauchbar. --update fasst ausschliesslich die
# Infrastruktur an.
# team_pytest: Der Aufruf, mit dem pytest hier erreichbar ist (BL-124).
# Bevorzugt der MODULAUFRUF ueber denselben Interpreter, unter dem auch
# team/tools/ laeuft: Ein pytest im PATH kann zu einer anderen Installation
# gehoeren, und bei `pip install --user` steht sein bin-Verzeichnis oft gar
# nicht im PATH. Gibt nichts aus und liefert 1, wenn es pytest nicht gibt.
#
# BL-127: Diese Definition stand bis hierher INNERHALB des --update-Blocks.
# Bash definiert eine Funktion erst, wenn die Definition AUSGEFUEHRT wird —
# auf dem Erstinstallations-Pfad wurde der Block nie betreten, und der
# Selbsttest am Ende rief eine Funktion auf, die es nicht gab
# ("team_pytest: command not found", danach "pytest nicht gefunden").
# Jede frische Installation hat damit ihre Regressionstests uebersprungen:
# genau die Pruefung, fuer die BL-124 gebaut wurde, tot auf dem Weg, auf
# dem sie am meisten zaehlt. Die Einrueckung tarnte es — die Funktion stand
# in Spalte 0 und sah aus wie eine Definition auf oberster Ebene.
# finde_python: der Name, unter dem Python auf DIESER Maschine antwortet.
#
# BL-131. Bis hierher stand an drei Stellen fest `python3` — im Installer
# selbst, in team.config.sh und dreizehnmal in lib.sh —, jeweils mit der
# Begruendung "dieser Installer laeuft unter Linux". Unter Git for Windows
# laeuft er das nicht. Und dort ist `python3` nicht etwa abwesend, sondern
# BELEGT: %LOCALAPPDATA%\Microsoft\WindowsApps\python3.exe ist der
# App-Execution-Alias aus dem Microsoft Store. `command -v` findet ihn,
# der Aufruf startet den Store und meldet "Python was not found".
#
# Das ist derselbe Fund wie BL-122/BL-125 auf der pwsh-Bahn; `Finde-Python`
# in install.ps1 loest ihn dort seit Langem. Diese Bahn hatte ihn nie
# nachgezogen, weil niemand sie unter Windows gefahren hat. Die Reihenfolge
# ist deshalb zeichengleich mit der dort: unter Windows `python` zuerst,
# sonst `python3` zuerst.
#
# Geprueft wird START UND VERSION: Der Store-Alias startet und endet mit != 0,
# und ein `python` aus einer Alt-Installation koennte Python 2 sein.
finde_python() {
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

# Einmal aufloesen, ueberall benutzen. Faellt die Probe aus, bleibt der
# POSIX-Name stehen — aber die Luecke wird GENANNT statt verdeckt (die Meldung
# steht unten, wo auch die uebrigen Vorbedingungen gemeldet werden).
if PYTHON="$(finde_python)"; then
    PYTHON_GEFUNDEN=1
else
    PYTHON="python3"; PYTHON_GEFUNDEN=0
fi

# BL-318: Den Arbeitsbaum festhalten, BEVOR der Installer etwas schreibt. Die
# Commit-Zeile am Ende nimmt dann genau das, was er geaendert hat, und nennt,
# was schon vorher dalag. Dort stand `add -A` — und im Feld landete eine halbe
# Produktaenderung im Commit "chore: T.E.A.M. aktualisiert", den jeder
# ueberspringt, der die Geschichte nach Produktaenderungen durchsieht.
if [ "$PYTHON_GEFUNDEN" -eq 1 ]; then
    "$PYTHON" "$KIT/geteilt/tools/kit_stand.py" vorher --ziel "$ZIEL" >/dev/null 2>&1 || true
fi

# commit_vorschlag <nachricht> — die Commit-Zeilen ueber genau die Pfade des
# Installers (BL-318). Ohne Python bleibt nur der Rat, vorher hinzusehen.
# Kit-BL-531 (Welle S56): Selbst committet der Installer nur einen sauberen Vorschlag: frisch erzeugt (die Zeile mit
# Kit-BL-318 steht nur dann darin; sonst laege womoeglich eine alte Pfadliste im Git-Verzeichnis), mit Vorher-Stand
# und ohne Dateien, die schon vorher geaendert waren. Sonst zeigt er die Zeilen wie bisher.
vorschlag_sauber() {  # vorschlag_sauber <text des Vorschlags>
    [[ "$1" == *"Kit-BL-318)"* ]] || return 1
    [[ "$1" != *ACHTUNG* && "$1" != *"Nicht im Commit"* && "$1" != *"schon VORHER"* ]]
}

commit_vorschlag() {
    if [ "$PYTHON_GEFUNDEN" -eq 1 ] && \
       "$PYTHON" "$KIT/geteilt/tools/kit_stand.py" commit-vorschlag \
           --ziel "$ZIEL" --nachricht "$1"; then
        return 0
    fi
    echo "    git -C \"$ZIEL\" status    # erst ansehen: nur die Dateien des T.E.A.M. gehoeren hinein"
    echo "    git -C \"$ZIEL\" add -- <diese Pfade> && git -C \"$ZIEL\" commit -m \"$1\""
}

# finde_claude_cli: derselbe Handgriff fuer die AGENTEN-CLI.
#
# BL-173, und der Grund wiegt hier schwerer als bei Python. Claude Code wird
# legitim IDE-GEBUENDELT ausgeliefert — als VS-Code-/VSCodium-Erweiterung mit
# der Binaerdatei unter resources/native-binary/. Eine Maschine kann eine
# vollstaendig eingerichtete, ANGEMELDETE Installation haben, ohne dass
# `claude` in irgendeinem PATH aufloesbar ist. Genau diese Lage lag im Feld
# vor, und der Erstlauf starb daran.
#
# Steht die CLI im PATH, wird der NAME eingetragen, nicht der Fundort — wie
# bei TEAM_PYTHON (BL-131). Ein Pfad waere dort nur eine Fessel an das heute
# installierte Verzeichnis. Erst wenn der PATH nichts hergibt, wird der volle
# Pfad eingetragen; das ist dann der einzige Weg, unter dem das Team laeuft.
finde_claude_cli() {
    if command -v claude >/dev/null 2>&1; then
        printf 'claude'; return 0
    fi
    local heim="${HOME:-}"
    [ -n "$heim" ] || return 1
    local wurzel treffer
    for wurzel in "$heim/.vscode" "$heim/.vscode-server" "$heim/.vscode-insiders" \
                  "$heim/.vscode-oss" "$heim/.vscodium" "$heim/.cursor" "$heim/.windsurf"; do
        [ -d "$wurzel/extensions" ] || continue
        # Neueste Fassung gewinnt: Die Ordnernamen tragen die Version, und
        # `sort` bringt sie in eine stabile Reihenfolge. Ein Treffer muss
        # AUSFUEHRBAR sein — ein Ordner mit dem richtigen Namen reicht nicht.
        treffer="$(ls -d "$wurzel"/extensions/*claude-code*/resources/native-binary/claude* \
                    2>/dev/null | sort | tail -1)"
        [ -n "$treffer" ] && [ -x "$treffer" ] && { printf '%s' "$treffer"; return 0; }
    done
    return 1
}

if CLAUDE_BIN="$(finde_claude_cli)"; then
    CLAUDE_GEFUNDEN=1
else
    CLAUDE_BIN="claude"; CLAUDE_GEFUNDEN=0
fi

team_pytest() {
    local py
    for py in "$PYTHON" python3 python py; do
        command -v "$py" >/dev/null 2>&1 || continue
        if "$py" -m pytest --version >/dev/null 2>&1; then
            printf '%s -m pytest' "$py"; return 0
        fi
    done
    command -v pytest >/dev/null 2>&1 && { printf 'pytest'; return 0; }
    return 1
}

# pytest_mitschnitt: Fährt die Regressionssuite und zeigt sie GLEICHZEITIG auf
# dem Bildschirm und im Log. Gegenstück zu Pytest-Mitschnitt in install.ps1.
#
# Vorher ging alles nur ins Log (`>… 2>&1`). Der Bildschirm zeigte dann
# "Selbsttest" und danach minutenlang nichts — im Feld sieht das aus wie ein
# Hänger und ist keiner: Die Suite läuft, nur stumm. Wer nicht weiß, dass sie
# einbahnig rund vier und zweibahnig rund zwanzig Minuten braucht, bricht ab und
# hält einen gesunden Installer für kaputt.
#
# Zwei Feinheiten, ohne die es nur halb wirkt:
#
#   1. PYTHONUNBUFFERED. Schreibt Python nicht auf ein Terminal, sondern in eine
#      Pipe, puffert es blockweise. Die Fortschrittszeilen kämen dann in Schüben
#      von einigen KB, also praktisch erst am Schluss — der Hänger wäre nur
#      kürzer geworden, nicht weg.
#   2. `tee` schreibt ROH ins Log; die Einrückung entsteht erst danach für den
#      Bildschirm. Damit bleibt die Datei genau das, was pytest geschrieben hat
#      — die `grep -oE '[0-9]+ passed'` und `tail -3` der Aufrufer lesen
#      unverändert weiter, und wer das Log verschickt, verschickt kein
#      eingerücktes Zerrbild.
#
# Der Exit-Code ist der von pytest, nicht der von sed: Dieses Skript läuft unter
# `set -o pipefail` (Zeile 43), und das ist hier keine Nebensache, sondern die
# Bedingung dafür, dass ein roter Testlauf überhaupt noch rot ankommt.
#
# Aufruf:  pytest_mitschnitt <logpfad> $PYTEST_AUFRUF
#          ^ $PYTEST_AUFRUF bewusst UNGEQUOTET — es ist ein mehrwortiger Aufruf
#            ("python3 -m pytest"), und die Wortzerlegung ist gewollt.
# melde_veralteten_regeltext: BL-177, der Rest aus BL-175.
#
# BL-139 hat die bahnabhaengigen Stellen der VORLAGEN auf Platzhalter gestellt,
# BL-140 die Backlognummern auf `Kit-`. Beides wirkt beim RENDERN — also nur
# bei der naechsten Erstinstallation. Ein Projekt, das vorher eingezogen ist,
# behaelt seine CLAUDE.md, und das Update fasst sie zu Recht nicht an: Sie
# traegt Projektarbeit.
#
# Damit steht in einem gelebten Projekt weiter ein Regeltext, der Dateien
# nennt, die es dort nicht gibt — und der Fehlermodus ist STILL. Ein totes
# ./ralph.sh scheitert sichtbar; ein team.config.sh, in das eine Rolle
# TEAM_SMOKE_TEST eintragen soll, waehrend team/lib.psm1 team.config.ps1
# liest, scheitert nie: Der Wert wird eingetragen und nie gelesen. Jede Rolle
# hat diesen Text im Systemprompt.
#
# REPARIERT WIRD NICHT AUTOMATISCH (Lehre BL-12) — gemeldet wird mit der
# Zuordnung, die der Anwender braucht.
melde_veralteten_regeltext() {
    local datei="$ZIEL/CLAUDE.md"
    [ -f "$datei" ] || return 0
    local arbeit; arbeit="$(mktemp)"
    # Die Zwei-Bahnen-Region ausschneiden: Dort ist das Nennen BEIDER Bahnen
    # die Aufgabe, kein Fehler. An ihrem TEXT erkannt, nicht an Zeilennummern
    # — die verschieben sich beim naechsten Absatz (BL-139).
    "$PYTHON" - "$datei" "$KIT/bootstrap/CLAUDE.md.vorlage" "$KIT" > "$arbeit" <<'PY'
import re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
auf = "Installiert mit dem **T.E.A.M.-Starterkit**. Ablage:"
zu  = "**Der `team/`-Ordner geh\u00f6rt der Infrastruktur"
i = text.find(auf)
if i >= 0:
    j = text.find(zu, i)
    text = text[:i] + (text[j:] if j >= 0 else "")
muster = re.compile(r"(?<![\w/.\\-])(?:\./|\.\\)?((?:team/)?[A-Za-z0-9_.-]+\.(?:sh|ps1|psm1|cmd))")
kit = {"install.sh", "install.ps1", "team-auth-setup.sh", "team-auth-setup.ps1",
       "team-init.sh", "team-init.ps1"}
wurzel = Path(sys.argv[1]).resolve().parent
tot = []
for m in muster.finditer(text):
    rel = m.group(1)
    if rel.split("/")[-1] in kit or rel in tot:
        continue
    if not (wurzel / rel).exists():
        tot.append(rel)
# BL-314: Eine blanke Nummer, die das Kit auch kennt, MEINT nicht deshalb das
# Kit. Gemessen an einem gelebten Feldprojekt traf die alte Form bei vier
# genannten Nummern einmal zu und dreimal nicht — und die eine Zeile, die die
# Regel VORBILDLICH anwendet (eigene Nummer blank, Kit-Nummern mit Praefix),
# stand mit in der Liste. Deshalb zwei Aenderungen:
#   (1) Ein Satz, der daneben schon eine Nummer MIT `Kit-` schreibt, wird
#       uebergangen — dort unterscheidet der Autor nachweislich bewusst.
#   (2) Was uebrig bleibt, wird nicht behauptet, sondern BELEGT: Zu jeder
#       Nummer wird der Gegenstand im Kit-Backlog und — wenn es sie dort gibt
#       — im EIGENEN Backlog danebengestellt. Zuordnen tut der Mensch.
def _satz_um(treffer, voll):
    """Der Satz um eine Fundstelle — grob, aber genug fuer die Frage."""
    a = max(voll.rfind(".", 0, treffer.start()), voll.rfind("\n\n", 0, treffer.start()))
    b = voll.find(".", treffer.end())
    return voll[(a + 1 if a >= 0 else 0):(b if b >= 0 else len(voll))]


def _quellen(wurzel, nr):
    """WO eine Nummer steht, haengt an ihrem Praefix, nicht am Projekt.

    `BL-` fuehrt der Backlog als Tabellenzeile, `HM-` das Beutebuch als
    Ueberschrift. Im Backlog nach einer HM-Nummer zu suchen, findet
    zuverlaessig nichts und meldet "keine solche Nummer" — eine Aussage, die
    dann falsch ist.
    """
    stamm = "beutebuch" if nr.startswith("HM-") else "backlog"
    return [wurzel / "plans" / f"{stamm}.md",
            wurzel / "plans" / f"{stamm}-archiv.md"]


def _gegenstand(wurzel, nr):
    """Die ersten Worte des Eintrags <nr> — Tabellenzeile oder Ueberschrift."""
    for pfad in _quellen(wurzel, nr):
        if not pfad.is_file():
            continue
        inhalt = pfad.read_text(encoding="utf-8-sig")
        for muster in (r"^\|\s*" + re.escape(nr) + r"\s*\|(.{0,160})",
                       r"^#+\s*" + re.escape(nr) + r"\s*[—-]?(.{0,160})"):
            m = re.search(muster, inhalt, re.M)
            if m:
                roh = re.sub(r"[*`]", "", m.group(1)).strip()
                return re.sub(r"\s+", " ", roh)
    return ""


blank = []
vorlage = Path(sys.argv[2])
kit_wurzel = Path(sys.argv[3])
if vorlage.is_file():
    for m in re.finditer(r"Kit-((?:BL|HM)-\d+)", vorlage.read_text(encoding="utf-8-sig")):
        nr = m.group(1)
        if any(z.startswith(nr + "\t") for z in blank):
            continue
        treffer = re.search(r"(?<!Kit-)\b" + re.escape(nr) + r"\b", text)
        if not treffer:
            continue
        # (1) Der Autor unterscheidet in diesem Satz schon selbst.
        if "Kit-" in _satz_um(treffer, text):
            continue
        blank.append(nr + "\t" + _gegenstand(kit_wurzel, nr)
                     + "\t" + _gegenstand(wurzel, nr))
print("TOT " + " ".join(tot))
for z in blank:
    print("BLANK " + z)
PY
    local tot blank
    tot="$(sed -n 's/^TOT //p' "$arbeit")"
    blank="$(sed -n 's/^BLANK //p' "$arbeit")"
    rm -f "$arbeit"
    [ -n "$tot$blank" ] || return 0

    kopf "CLAUDE.md stammt aus einer Fassung vor Kit-BL-139/Kit-BL-140 (Kit-BL-177)"
    echo "  Diese Datei steht im Systemprompt JEDER Rolle. Das Update hat sie"
    echo "  nicht angefasst — sie traegt Projektarbeit, und die gehoert dir."
    if [ -n "$tot" ]; then
        rot "  ✗ Diese genannten Pfade gibt es in dieser Ablage nicht:"
        for p in $tot; do echo "        $p"; done
        gelb "      Der teuerste Fall ist der leiseste: Verlangt der Text Eintraege"
        gelb "      in einer Konfiguration, die hier nicht gelesen wird, wird der"
        gelb "      Wert eingetragen und wirkt nie. Kein Abbruch, keine Meldung."
        echo  "      Zuordnung fuer diese Ablage:"
        echo  "        $BAHN_KONFIG  <- team.config.*"
        echo  "        $BAHN_LIB  <- team/lib.*"
        echo  "        $BAHN_REDTEAM  <- team/redteam.*"
        echo  "        $BAHN_RUF<name>$BAHN_ENDUNG  <- Entrypoints in der Wurzel"
    fi
    if [ -n "$blank" ]; then
        # BL-314: Nicht behaupten, belegen. Welche Nummer welchen Traeger
        # meint, entscheidet der Satz, in dem sie steht — und den liest hier
        # niemand. Gezeigt wird deshalb, womit sie verwechselbar ist.
        gelb "  ! Diese blanken Nummern sind mehrdeutig — das Kit kennt sie auch:"
        while IFS="$(printf '\t')" read -r nr kitgegenstand eigen; do
            [ -n "$nr" ] || continue
            echo "        $nr"
            [ -n "$kitgegenstand" ] && echo "          im Kit:  $kitgegenstand"
            if [ -n "$eigen" ]; then
                echo "          bei dir: $eigen"
            else
                echo "          bei dir: keine solche Nummer"
            fi
        done <<< "$blank"
        gelb "      Meint die Stelle das KIT, gehoert \`Kit-\` davor (Kit-BL-140)."
        gelb "      Meint sie DEINEN Backlog, ist sie richtig, wie sie ist."
        gelb "      Meint sie ein DRITTES Projekt, nenne es im Satz (Kit-BL-180)."
        gelb "      Zuordnen kann das nur, wer den Satz gelesen hat."
    fi
    gelb "  Nicht automatisch ersetzt (Lehre BL-12): In CLAUDE.md steckt deine"
    gelb "  Arbeit. Die Zwei-Bahnen-Region ('Ablage:') bleibt ausdruecklich, wie"
    gelb "  sie ist — dort ist das Nennen beider Bahnen die Aufgabe."
}

pytest_mitschnitt() {
    verteilt_satz "${@:2}"
    suite_mitschnitt "$1" team/tests "${@:2}"
}
# Kit-BL-524 (Welle S54): dasselbe fuer die Suite der Werkbank. Sie lief bis
# dahin vollstaendig ins Log; im Feld stand nach „Regressionstests gruen“
# minutenlang nichts, und der Owner hielt den Installer fuer eingefroren.
werkbank_mitschnitt() {
    suite_mitschnitt "$1" team/werkbank/tests "${@:2}"
}
suite_mitschnitt() {  # suite_mitschnitt <logpfad> <testordner> <pytest-aufruf…>
    local log="$1" tests="$2" verteilt="" code=0 ordner
    ordner="$(verteilt_ordner)"
    shift 2
    verteilt="$(verteilt_schalter "$ordner" "$@" 2>/dev/null)" || verteilt=""
    if [ -n "$verteilt" ]; then
        PYTHONPATH="$ordner${PYTHONPATH:+:$PYTHONPATH}" PYTHONUNBUFFERED=1 \
            "$@" $verteilt -q "$tests" 2>&1 | tee "$log" | sed 's/^/      /' || code="${PIPESTATUS[0]}"
        [ "$code" -eq 1 ] || return "$code"
        nochmal_einzeln "$log" "$@"
    else
        PYTHONUNBUFFERED=1 "$@" -q "$tests" 2>&1 | tee "$log" | sed 's/^/      /'
    fi
}
# Zum Urteil zaehlt, was einer nach dem anderen ergibt, wie ohne pytest-xdist:
# Im Nachweis zu S89 war ein alter Test rot, weil er einen Prozess im
# Augenblick seines Starts ansah, waehrend der Rechner voll ausgelastet war.
# Darum laufen hoechstens fuenf rote Testdateien noch einmal, allein; was dann
# noch rot ist, ist rot. Mehr rote Dateien sind keine Frage der Last.
nochmal_einzeln() {  # nochmal_einzeln <logpfad> <pytest-aufruf…>
    local log="$1" datei dateien=()
    shift
    while IFS= read -r datei; do
        [ -z "$datei" ] || dateien+=("$datei")
    done <<< "$(sed -nE 's/^(FAILED|ERROR) (team\/[^:]+\.py)(::.*| - .*)?$/\2/p' "$log" | sort -u)"
    [ "${#dateien[@]}" -ge 1 ] && [ "${#dateien[@]}" -le 5 ] || return 1
    printf '  · Rot, während mehrere Prozesse zugleich liefen; noch einmal allein: %s\n' "${dateien[*]}"
    PYTHONUNBUFFERED=1 "$@" -q "${dateien[@]}" 2>&1 | tee -a "$log" | sed 's/^/      /' || return 1
    printf '  · Allein grün; das zählt.\n'
}
# Kit-BL-623 (Welle S89): Beide Suiten laufen auf mehrere Prozesse verteilt,
# wenn pytest-xdist da ist: im Feld rund zwei statt vierzehn Minuten, mit
# denselben Ergebnissen; seit Welle S99 (Kit-BL-685) auch ohne --lokal, mit dem
# Plugin aus dem Kit. verteilt_schalter schreibt die Schalter fuer pytest
# (bewusst ungequotet eingesetzt wie $PYTEST_AUFRUF, kein Wert traegt ein
# Leerzeichen); leer heisst einer nach dem anderen: ohne xdist, ohne das
# Plugin oder mit weniger als vier Kernen. Die Haelfte der
# Kerne, hoechstens acht: Der Rechner bleibt benutzbar. Von jedem gruenen Test
# geht sein Ordner unter /tmp gleich weg (tmp_path_retention_policy); acht
# Prozesse zugleich fuellten sonst die Dateiplaetze eines tmpfs.
verteilt_ordner() {  # der Ordner des Plugins: im Projekt, ohne --lokal im Kit
    if [ -d "${ZIEL:-.}/team/werkbank/pytest_plugin" ]; then printf '%s' "${ZIEL:-.}/team/werkbank/pytest_plugin"
    else printf '%s' "${KIT:-}/geteilt/werkbank/pytest_plugin"; fi
}
verteilt_schalter() {  # verteilt_schalter <ordner des plugins> <pytest-aufruf…>
    local ordner="$1" n; shift
    [ -f "$ordner/kit_verteilt.py" ] && [ "${2:-}" = "-m" ] || return 0
    n="$("$1" -c 'import os, xdist; print(min(8, (os.cpu_count() or 1) // 2))')" || return 0
    [ "$n" -ge 2 ] || return 0
    printf -- '-p kit_verteilt -n %s --dist loadfile -o tmp_path_retention_policy=failed' "$n"
}
verteilt_satz() {  # verteilt_satz <pytest-aufruf…>: eine Zeile vor dem Selbsttest
    if [ -n "$(verteilt_schalter "$(verteilt_ordner)" "$@" 2>/dev/null)" ]; then
        printf '  · Die Tests des Kits laufen auf mehrere Prozesse verteilt, ein paar Minuten.\n'
    else
        printf '  · Die Tests des Kits laufen einer nach dem anderen; schneller mit pytest-xdist (Debian: python3-pytest-xdist).\n'
    fi
}

# --- Die Werkbank des local kit (Skizze H, Welle S5a) -------------------------
# Nur mit --lokal, oder bei einem Update in ein Projekt, das sie schon hat
# (Entscheid des Owners vor S5). Die Helfer rufen `kopiere` der jeweiligen
# Strecke — beim Update mit der Sicherung abweichender Dateien (BL-12).
werkbank_gewollt() {
    [ "$LOKAL" -eq 1 ] || [ -d "$ZIEL/team/werkbank" ]
}
# Die Zeilen der Werkbank in team.config.* (Welle S5a bis S5c): der Bau, die
# vier Pruefrollen und der Architekt, je ihr Verb mit den Platzhaltern, die programmstufe.py
# verlangt. bash als EINFACHE Zuweisung — in der Vorgabeform endete
# "${NAME:-…}" an der ersten "}" (Kit-BL-377).
WERKBANK_VERBEN="BAU:bau {plan} {stufe}
HARRY:harry --plan {plan} --von {von}
MARV:marv --plan {plan} --von {von}
FRANK:frank {hm}
AXEL:axel {hm}
PLAN:plan {auftrag}
AUSHAERTUNG:aushaertung {plan} --lokal
ABSCHLUSS:abschluss {plan} --lokal"
werkbank_zeilen() {  # werkbank_zeilen sh|ps1 [nur-fehlende <datei>]
    local art="$1" datei="${3:-}" zeile name verb
    while IFS= read -r zeile; do
        name="${zeile%%:*}"; verb="${zeile#*:}"
        if [ -n "$datei" ] && grep -qsE "^[^#]*TEAM_PROGRAMM_${name}[^A-Z_].*team/werkbank/werkbank\.py" "$datei"; then
            continue
        fi
        if [ "$art" = "sh" ]; then
            printf 'TEAM_PROGRAMM_%s="$TEAM_PYTHON team/werkbank/werkbank.py %s"\n' "$name" "$verb"
        else
            printf "\$TEAM_PROGRAMM_%s = Team-Wert 'TEAM_PROGRAMM_%s' '%s team/werkbank/werkbank.py %s'\n" \
                "$name" "$name" "$PYTHON" "$verb"
        fi
    done <<< "$WERKBANK_VERBEN"
}
werkbank_kopieren() {
    local f
    for f in "$KIT"/geteilt/werkbank/*.py; do
        kopiere "$f" "team/werkbank/$(basename "$f")"
    done
    for f in "$KIT"/geteilt/werkbank/tests/*.py; do
        kopiere "$f" "team/werkbank/tests/$(basename "$f")"
    done
    for f in "$KIT"/geteilt/werkbank/tests/daten/*; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/tests/daten/$(basename "$f")"
    done
    # Welle S89 (Kit-BL-623): das Plugin, mit dem der Selbsttest sich verteilt
    for f in "$KIT"/geteilt/werkbank/pytest_plugin/*.py; do
        kopiere "$f" "team/werkbank/pytest_plugin/$(basename "$f")"
    done
    # Welle S5d: der Messstand samt Sieb und Stichprobe aus K5; die Datensaetze laedt
    # `werkbank.py benchmark laden` je Maschine nach ~/.werkbank/, nie ins Projekt.
    for f in "$KIT"/geteilt/werkbank/messstand/*.py "$KIT"/geteilt/werkbank/messstand/*.md; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/messstand/$(basename "$f")"
    done
    for f in "$KIT"/geteilt/werkbank/messstand/ergebnisse/*.json; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/messstand/ergebnisse/$(basename "$f")"
    done
    # Welle S9a (Kit-BL-397): das Wissen je Sprache — je Ordner wissen/<sprache>/
    # der Index und die Karten, die Berater und Planer nachschlagen.
    for f in "$KIT"/geteilt/werkbank/wissen/*/*.md; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/wissen/$(basename "$(dirname "$f")")/$(basename "$f")"
    done
    # Welle S74 (Kit-BL-394): die Proben je Sprache — je Ordner proben/<sprache>/
    # die Aufgaben und unter loesungen/ je eine Loesung, die ihre Tests pruefen.
    for f in "$KIT"/geteilt/werkbank/proben/*/*.md; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/proben/$(basename "$(dirname "$f")")/$(basename "$f")"
    done
    for f in "$KIT"/geteilt/werkbank/proben/*/loesungen/*; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/proben/$(basename "$(dirname "$(dirname "$f")")")/loesungen/$(basename "$f")"
    done
    # Welle S75a (Kit-BL-395): die Bruecke von pytest zu Node und die package.json eines
    # Projekts in JavaScript; werkbank_js legt sie von hier ins Projekt.
    for f in "$KIT"/geteilt/werkbank/js/*; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/js/$(basename "$f")"
    done
    # Welle S84a (Kit-BL-582): der Tokenizer fuer die Teile einer Datei in PHP und die Bruecke zu PHP
    for f in "$KIT"/geteilt/werkbank/php/*; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/php/$(basename "$f")"
    done
    # Welle S92 (Kit-BL-396): die Bruecke von pytest zu Flutter, drei Dateien
    for f in "$KIT"/geteilt/werkbank/flutter/*; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/flutter/$(basename "$f")"
    done
    # Welle S113 (Kit-BL-387): der Pruefer fuer PowerShell und die Bruecke von pytest dorthin
    for f in "$KIT"/geteilt/werkbank/pwsh/*; do
        [ -f "$f" ] && kopiere "$f" "team/werkbank/pwsh/$(basename "$f")"
    done
    gruen "  ✓ team/werkbank/ — die Werkbank des local kit, $(ls "$KIT"/geteilt/werkbank/tests/test_*.py | wc -l | tr -d ' ') Testdateien"
}
# Welle S91 (Kit-BL-639): Wie dieser Benutzer ein Paket als root installiert. Der Installer zeigt die Zeile nur. Mit
# su ohne Strich behielte root den Suchpfad des Benutzers, unter Debian ohne /usr/sbin, und apt braeche ab.
apt_zeile() {
    if [[ " $(id -nG 2>/dev/null) " =~ \ (sudo|wheel|admin)\  ]]; then
        printf 'sudo apt install %s' "$*"
    else
        printf 'su - -c "apt install %s"' "$*"
    fi
}
# Die Sprache des Produkts aus der Antwort des Menschen; leer, wenn das Kit sie nicht kennt. Dart allein hiesse ohne
# Oberflaeche, gemeint ist eine App: flutter (Welle S92). Bis Welle S99 (Kit-BL-701) wurde aus „TypeScript“ oder
# „fluter“ still Python, und es fiel erst am ersten Plan auf.
sprache_aus() {
    case "$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')" in
        bash*|sh|shell) printf 'bash' ;;
        js|javascript*|html*|css) printf 'js' ;;
        php*) printf 'php' ;;
        dart*|flutter*) printf 'flutter' ;;
        pwsh*|powershell*|ps1) printf 'pwsh' ;;  # Welle S113 (Kit-BL-387)
        ''|py|python*) printf 'python' ;;
    esac
}
sprache_klaeren() {  # setzt SPRACHE; eine unbekannte fragt es noch einmal, ohne Mensch endet es mit Exit 2
    local kennt
    while kennt="$(sprache_aus "$SPRACHE")"; [ -z "$kennt" ]; do
        gelb "  ! „$SPRACHE“ baut das local kit noch nicht. Es kann: Python, Bash, JavaScript, PHP, Flutter (Dart) und PowerShell."
        [ "$INTERAKTIV" -eq 1 ] || exit 2
        read -r -p "  Sprache [python]: " SPRACHE || SPRACHE=python
    done
    SPRACHE="$kennt"
}
# Kit-BL-424 (Welle S100): Nennt der Prüfbefehl keinen Ordner, fährt pytest bei jedem Lauf auch die Tests des Kits
# mit; nennt er einen, den es nicht gibt, findet pytest nichts, und jeder Lauf ist rot. Der Installer sagt es und
# schlägt den richtigen Befehl vor. Wer bei seinem bleibt, tippt ihn noch einmal; ohne Mensch bleibt es beim Hinweis.
pruefbefehl_klaeren() {
    local befund vorschlag neu
    [ -n "$SMOKE_TEST" ] || return 0
    while :; do
        befund="$("$PYTHON" "$KIT/geteilt/tools/smoke_warten.py" ordner --befehl "$SMOKE_TEST" \
                      --projekt "$ZIEL" --test-ordner "$TEST_ORDNER" 2>/dev/null)" && return 0
        [ -n "$befund" ] || return 0
        gelb "  ! ${befund%%$'\n'*}"
        vorschlag="$SMOKE_TEST"
        case "$befund" in *$'\n'*) vorschlag="${befund#*$'\n'}"; vorschlag="${vorschlag#*: }" ;; esac
        if [ "$INTERAKTIV" -eq 0 ]; then
            [ "$vorschlag" = "$SMOKE_TEST" ] || gelb "    Besser wäre: $vorschlag"
            return 0
        fi
        read -r -p "  Prüfbefehl [$vorschlag]: " neu || neu="$SMOKE_TEST"
        [ "$neu" = "$SMOKE_TEST" ] && return 0
        SMOKE_TEST="${neu:-$vorschlag}"
        [ -n "$neu" ] || return 0
    done
}
# Die Sprache des Projekts aus werkbank.toml; leer, wenn sie dort nicht steht.
projekt_sprache() {
    sed -nE 's/^[[:space:]]*stack[[:space:]]*=[[:space:]]*"([a-z]+)".*/\1/p' "$ZIEL/werkbank.toml" 2>/dev/null \
        | sed -n 1p || true
}
# Welle S75a (Kit-BL-395): ein Projekt in JavaScript (stack = "js") bekommt die Bruecke
# von pytest zu Node unter dem Testordner (sie gehoert dem Kit: jedes Update legt sie
# neu ab) und die package.json mit "type": "module" (sie gehoert dem Projekt: gelegt
# nur, wenn sie fehlt). Ohne "type": "module" prueft node --check ein Modul .js nicht
# verlaesslich, und bau lehnt ab.
werkbank_js() {
    [ "$(projekt_sprache)" = "js" ] || return 0
    local f tests="${TEST_ORDNER:-tests}"
    tests="${tests%/}"
    mkdir -p "$ZIEL/$tests"
    for f in "$KIT"/geteilt/werkbank/js/{jsbruecke,browserblick}.{py,mjs}; do
        kopiere "$f" "$tests/$(basename "$f")"
    done
    gruen "  ✓ $tests/jsbruecke.py und jsbruecke.mjs — die Bruecke von pytest zu Node"
    # Welle S122 (Kit-BL-777): der Blick in den echten Browser; ohne Firefox sagt die Probe, dass niemand hinsah
    gruen "  ✓ $tests/browserblick.py und browserblick.mjs — der Blick in den Browser (Firefox, ohne Fenster)"
    if [ ! -e "$ZIEL/package.json" ]; then
        cp "$KIT/geteilt/werkbank/js/package.json" "$ZIEL/package.json"
        GESCHRIEBEN=$((GESCHRIEBEN + 1))
        gruen "  ✓ package.json mit \"type\": \"module\" (ES-Module, ohne Pakete)"
    elif ! grep -Eq '"type"[[:space:]]*:[[:space:]]*"module"' "$ZIEL/package.json"; then
        gelb "  ! package.json traegt kein \"type\": \"module\" — ohne es prueft node --check ein"
        gelb "    Modul .js nicht verlaesslich, und bau lehnt ab. Eintragen: \"type\": \"module\""
    fi
    if ! command -v node >/dev/null 2>&1; then
        gelb "  ! Node.js fehlt: Die Tests rufen den Code ueber node auf. Unter Debian: $(apt_zeile nodejs)"
    fi
}
# Welle S84a (Kit-BL-582): ein Projekt in PHP (stack = "php") bekommt die Bruecke von
# pytest zu PHP unter dem Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab).
# Die Zeilen fuer .gitignore traegt werkbank_gitignore ein (Kit-BL-604).
werkbank_php() {
    [ "$(projekt_sprache)" = "php" ] || return 0
    local f tests="${TEST_ORDNER:-tests}"
    tests="${tests%/}"
    mkdir -p "$ZIEL/$tests"
    for f in "$KIT"/geteilt/werkbank/php/phpbruecke.py "$KIT"/geteilt/werkbank/php/phpbruecke.php; do
        kopiere "$f" "$tests/$(basename "$f")"
    done
    gruen "  ✓ $tests/phpbruecke.py und phpbruecke.php — die Bruecke von pytest zu PHP"
    if ! command -v php >/dev/null 2>&1; then
        gelb "  ! PHP fehlt: Die Tests rufen den Code ueber php auf."
        gelb "    Unter Debian: $(apt_zeile php-cli php-mysql php-mbstring)"
    # Kein `php -m | grep -q`: grep hoert beim Treffer auf, php schreibt weiter und bricht ab, und mit pipefail (oben)
    # hiess das auf einem vollen Rechner „fehlt“, obwohl der Treiber da ist (Welle S93, Kit-BL-673).
    elif ! grep -qx 'pdo_mysql' <<< "$(php -m 2>/dev/null)"; then
        gelb "  ! Der Treiber fuer MariaDB fehlt in PHP. Unter Debian: $(apt_zeile php-mysql)"
    fi
    if ! command -v mariadb-install-db >/dev/null 2>&1; then
        gelb "  ! MariaDB fehlt: Die Tests starten einen eigenen Server. Unter Debian: $(apt_zeile mariadb-server)"
    fi
}
# Welle S92 (Kit-BL-396): ein Projekt in Flutter (stack = "flutter") bekommt die Bruecke von pytest zu Flutter unter
# dem Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab) und, was der App an Geruest fehlt: pubspec.yaml,
# android/, web/, die Schrift, den Verweis lib auf src/. Das legt flutterprojekt.py an, nie ueber etwas, das da ist;
# fehlt Flutter, nennt es den einen Schritt. Laeuft nach dem Anlegen der .gitignore, denn es traegt dort Zeilen nach.
werkbank_flutter() {
    [ "$(projekt_sprache)" = "flutter" ] || return 0
    local f tests="${TEST_ORDNER:-tests}"
    tests="${tests%/}"
    mkdir -p "$ZIEL/$tests"
    for f in "$KIT"/geteilt/werkbank/flutter/*; do
        [ -f "$f" ] || continue
        kopiere "$f" "$tests/$(basename "$f")"
    done
    gruen "  ✓ $tests/flutterbruecke.py und zwei Dateien .dart — die Bruecke von pytest zu Flutter"
    (cd "$ZIEL" && "$PYTHON" team/werkbank/flutterprojekt.py) | while IFS= read -r f; do
        case "$f" in *✓*) gruen "$f" ;; *'  !'*) gelb "$f" ;; *) printf '%s\n' "$f" ;; esac
    done || true
}
# Welle S113 (Kit-BL-387): ein Projekt in PowerShell (stack = "pwsh") bekommt die Bruecke von pytest zu PowerShell unter
# dem Testordner (sie gehoert dem Kit: jedes Update legt sie neu ab).
werkbank_pwsh() {
    [ "$(projekt_sprache)" = "pwsh" ] || return 0
    local f tests="${TEST_ORDNER:-tests}"
    tests="${tests%/}"
    mkdir -p "$ZIEL/$tests"
    for f in "$KIT"/geteilt/werkbank/pwsh/pwshbruecke.py "$KIT"/geteilt/werkbank/pwsh/pwshbruecke.ps1; do
        kopiere "$f" "$tests/$(basename "$f")"
    done
    gruen "  ✓ $tests/pwshbruecke.py und pwshbruecke.ps1 — die Bruecke von pytest zu PowerShell"
    if ! command -v pwsh >/dev/null 2>&1; then
        gelb "  ! PowerShell 7 fehlt: Die Tests rufen den Code ueber pwsh auf. Unter Linux liefert es Microsoft selbst:"
        gelb "    https://learn.microsoft.com/powershell/scripting/install/installing-powershell-on-linux"
    fi
}
# Welle S86 (Kit-BL-602): Zum Ausprobieren braucht ein Projekt in PHP eine Datenbank in MariaDB. Der Owner am
# 2026-12-26, als er sie von Hand anlegen sollte: „Sollte in Zukunft das kit den user automatisch führen“. Als S86
# dafuer sudo rief: „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“ (S86b,
# Kit-BL-603). Faehrt ein Mensch den Installer im Terminal, ruft er werkbank.py datenbank: Das schreibt
# einstellungen.ini ohne root und zeigt die eine Zeile, die der Mensch selbst als root tippt. Ohne Terminal (Tests,
# Claude, ein Skript) nennt der Installer nur den Befehl. Weder er noch die Werkbank rufen je sudo oder su.
werkbank_datenbank() {
    [ "$(projekt_sprache)" = "php" ] || return 0
    [ -f "$ZIEL/team/werkbank/werkbank.py" ] || return 0
    if [ "$INTERAKTIV" -eq 1 ] && [ -t 0 ] && [ -t 1 ]; then
        echo
        (cd "$ZIEL" && "$PYTHON" team/werkbank/werkbank.py datenbank) || true
        return 0
    fi
    [ -f "$ZIEL/einstellungen.ini" ] && return 0
    echo
    gelb "  ! Die Datenbank zum Ausprobieren fehlt noch (einstellungen.ini). Einmal in deinem Terminal:"
    echo "    cd \"$ZIEL\" && $PYTHON team/werkbank/werkbank.py datenbank; echo \"Exit \$?\""
    gelb "    Der Befehl schreibt einstellungen.ini und zeigt dir die eine Zeile, die du selbst als root tippst."
}
# werkbank.toml gehoert dem Projekt: gelegt nur, wenn sie fehlt.
werkbank_toml() {
    if [ -e "$ZIEL/werkbank.toml" ]; then
        gelb "  · werkbank.toml liegt schon — unangetastet (Projektdatei)."
        if grep -q '^\[wege\]' "$ZIEL/werkbank.toml" 2>/dev/null; then
            gelb "    Die Tabelle [wege] darin gilt im Kit nicht: Den Weg gibt das Kit"
            gelb "    (TEAM_WEG_RALPH, Zuruf); bau nennt sie als Hinweis."
        fi
        return 0
    fi
    cp "$KIT/bootstrap/werkbank.toml" "$ZIEL/werkbank.toml"
    GESCHRIEBEN=$((GESCHRIEBEN + 1))
    gruen "  ✓ werkbank.toml (OpenRouter-Modell, Stack; kein Weg)"
}
# Das Briefing des Beraters fuer Cline (Skizze H, Welle S7b): gehoert dem
# Projekt wie werkbank.toml — gelegt nur, wenn es fehlt, dann gefuellt.
# Kit-BL-389: Im Update gleicht kit_basis.py es ab. Gleicht es einer frueheren
# Fassung des Kits, hat das Projekt es nie angepasst, und es wird auf die
# jetzige gehoben; sonst bleibt es, und ein Vorschlag liegt im Temp-Bereich
# (wie bei der CLAUDE.md: eine uncommittete Datei im Projekt saehe fuer den
# Waechter aus wie ein Regelbruch). fuelle_abs gibt es nur im Update.
werkbank_berater() {
    local ziel_datei="$ZIEL/.clinerules/consultant.md" ablage rc=0
    if [ -e "$ziel_datei" ]; then
        if declare -F fuelle_abs >/dev/null; then
            ablage="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-briefing-XXXXXX")"
            cp "$KIT/bootstrap/consultant.md" "$ablage/consultant.md"
            fuelle_abs "$ablage/consultant.md"
            basis_werkzeug briefing --ziel "$ZIEL" --kit "$KIT" \
                --neu "$ablage/consultant.md" --ablage "$ablage" --bahn sh || rc=$?
            rm -f "$ablage/consultant.md"
            [ "$rc" -eq 10 ] || rmdir "$ablage" 2>/dev/null || true
            case "$rc" in 0|10) return 0 ;; esac
        fi
        gelb "  · .clinerules/consultant.md liegt schon — unangetastet (Projektdatei)."
        return 0
    fi
    mkdir -p "$ZIEL/.clinerules"
    cp "$KIT/bootstrap/consultant.md" "$ziel_datei"
    fuelle ".clinerules/consultant.md"
    GESCHRIEBEN=$((GESCHRIEBEN + 1))
    gruen "  ✓ .clinerules/consultant.md (das Briefing des Beraters fuer Cline)"
}
# Welle S26 (Kit-BL-446), Welle S28 (Kit-BL-451): Hooks fuer Cline. Laeuft der
# Berater nicht, tippt der Hook seinen Befehl in das Terminal, in dem er zuletzt
# lief; geht das nicht, haelt Cline die Nachricht an. Cline ruft unter Linux jede
# ausfuehrbare Datei .clinerules/hooks/<Ereignis>, unter Windows <Ereignis>.ps1
# (Welle S114, Kit-BL-387; nicht mit --nur-bash). Eine Datei dieses Namens, die
# nicht vom Kit ist, bleibt unangetastet.
werkbank_hooks() {
    local name quelle modus
    for name in TaskStart TaskResume UserPromptSubmit TaskStart.ps1 TaskResume.ps1 UserPromptSubmit.ps1; do
        quelle="cline_hook.py"; modus=755
        case "$name" in *.ps1)
            [ "$NUR_BAHN" = "bash" ] && continue
            quelle="pwsh/cline_hook.ps1"; modus=644 ;;
        esac
        if [ -e "$ZIEL/.clinerules/hooks/$name" ] && ! grep -q "Kit-BL-446" "$ZIEL/.clinerules/hooks/$name" 2>/dev/null; then
            gelb "  · .clinerules/hooks/$name liegt schon und ist nicht vom Kit — unangetastet."
            continue
        fi
        kopiere "$KIT/geteilt/werkbank/$quelle" ".clinerules/hooks/$name" "$modus"
    done
    gruen "  ✓ .clinerules/hooks/ (laeuft der Berater nicht, startet Cline ihn in seinem Terminal wieder)"
}
# /notizen/: Notizen und Protokoll der Werkbank. bau lehnt einen Notizordner
# ab, den Git nicht ignoriert — ein frisches Projekt scheiterte sonst an der
# ersten Stufe. Versioniert das Projekt selbst einen Ordner notizen/, bleibt
# die .gitignore, wie sie ist: Dann gehoert WERKBANK_NOTIZEN woandershin.
werkbank_gitignore() {
    # Kit-BL-604 (Welle S86b): Ein Projekt in PHP haelt die Zugangsdaten seiner Datenbank und das SQL fuer root aus
    # git. Bis S86 trug werkbank_php die Zeile ein, und in einem frischen Projekt lag .gitignore da noch nicht: Sie
    # fehlte. Hier laeuft es nach dem Anlegen der .gitignore, frisch wie im Update.
    if [ "$(projekt_sprache)" = "php" ]; then
        local zeile fehlt=""
        for zeile in /einstellungen.ini /einstellungen.sql; do
            grep -Fxq -- "$zeile" "$ZIEL/.gitignore" 2>/dev/null || fehlt="$fehlt$zeile\n"
        done
        if [ -n "$fehlt" ]; then
            {
                printf '\n# Die Datenbank zum Ausprobieren: Zugangsdaten und SQL fuer root, nie in git (Kit-BL-582, Kit-BL-603)\n'
                printf '%b' "$fehlt"
            } >> "$ZIEL/.gitignore"
            gruen "  ✓ .gitignore: /einstellungen.ini und /einstellungen.sql (die Datenbank zum Ausprobieren)"
        fi
    fi
    # Kit-BL-443 (Welle S24): Die Tests des local kit laufen immer mit pytest,
    # auch bei einem Produkt in Bash. Der Cache __pycache__/ entsteht neben
    # jedem Test und gehoert nie in Git; er kommt vom Kit, nicht vom Stack des
    # Projekts. Auch das Update traegt die Zeile nach.
    if ! grep -Fxq -- "__pycache__/" "$ZIEL/.gitignore" 2>/dev/null; then
        printf '\n# --- Tests des local kit (pytest) -----------------------------------------------\n# Der Cache von Python entsteht neben jedem Test; nie versionieren (Kit-BL-443).\n__pycache__/\n' >> "$ZIEL/.gitignore"
        gruen "  ✓ .gitignore: __pycache__/ (Tests des local kit)"
    fi
    grep -Fxq -- "/notizen/" "$ZIEL/.gitignore" 2>/dev/null && return 0
    if [ -n "$(git -C "$ZIEL" ls-files -- notizen 2>/dev/null | head -1)" ]; then
        gelb "  ! notizen/ ist in diesem Projekt versioniert — die Werkbank braucht einen"
        gelb "    eigenen Notizordner: WERKBANK_NOTIZEN auf einen Ordner ausserhalb setzen."
        return 0
    fi
    printf '\n# --- Werkbank des local kit (install --lokal) -------------------------------\n# Notizen und Protokoll der Werkbank; bau lehnt einen Notizordner ab, den Git\n# nicht ignoriert (WERKBANK_NOTIZEN setzt einen anderen Ort).\n/notizen/\n' >> "$ZIEL/.gitignore"
    gruen "  ✓ .gitignore: /notizen/ (Werkbank)"
}
# Ihre Suite laeuft fuer sich: Die Kit-Tests holen ihre Helfer mit
# `from conftest import …`, und zwei conftest.py in EINEM Lauf lieferten ihnen
# die falsche. Tests mit dem echten Werkzeug einer Sprache laufen nur in einem
# Projekt dieser Sprache (Welle S99, Kit-BL-685): Echte Apps in Flutter
# kosteten bei jedem Update auch ein Projekt in Python zwei Minuten und
# bewiesen dort nichts. conftest.py liest WERKBANK_TESTS_SPRACHE.
# Kit-BL-701 (Welle S99): Strg+C im Selbsttest beendet nur ihn. Kopiert ist da
# schon alles; ohne die Zeilen fuer den Commit danach hielte der naechste Lauf
# an den offenen Dateien an, und niemand haette sie genannt.
ABGEBROCHEN=0
selbsttest_beginnt() { trap 'ABGEBROCHEN=1' INT; }
selbsttest_zu_ende() {
    trap - INT
    [ "$ABGEBROCHEN" -eq 1 ] || return 0
    gelb "  ! Selbsttest abgebrochen. Eingerichtet ist trotzdem alles; nur die Probe fehlt."
    FEHLER=130
}
werkbank_selbsttest() {  # werkbank_selbsttest <pytest-aufruf…>
    [ -d "$ZIEL/team/werkbank/tests" ] || return 0
    local log sprache
    sprache="$(projekt_sprache)"
    log="$(mktemp "${TMPDIR:-/tmp}/team-werkbank-pytest.XXXXXX")"
    printf '  · Suite der Werkbank:\n'  # Kit-BL-524: sichtbar wie die Regressionstests (BL-179)
    if (cd "$ZIEL" && unset "${!TEAM_@}" && export WERKBANK_TESTS_SPRACHE="$sprache" \
        && werkbank_mitschnitt "$log" "$@"); then
        gruen "  ✓ Suite der Werkbank grün ($(grep -oE '[0-9]+ passed' "$log" | head -1))"
        rm -f "$log"  # Kit-BL-731 (Welle S106): Gebraucht wird es nur, wenn etwas rot ist
    elif [ "$ABGEBROCHEN" -eq 1 ]; then
        rm -f "$log"
    else
        rot "  ✗ Suite der Werkbank NICHT grün — Log: $log"
        tail -3 "$log"
        FEHLER=1
    fi
}

if [ "$UPDATE" -eq 1 ]; then
    kopf "Update — nur Team-Infrastruktur"
    # BL-126: Als Merkmal einer Installation zaehlt JEDE der beiden
    # Konfigurationen. Bis hierher zaehlte nur die Bash-Fassung — und damit
    # war der Rueckweg, den BL-119 ausdruecklich verspricht ("ein --update
    # ohne Schalter macht das Projekt wieder vollstaendig"), fuer ein mit
    # --nur-pwsh installiertes Projekt versperrt: Der Installer erklaerte es
    # fuer keine Installation und stieg aus, bevor er die fehlende Bahn
    # nachziehen konnte. Die Abwahl war in dieser Richtung eine
    # Einbahnstrasse — genau das, was sie nicht sein darf.
    if [ ! -f "$ZIEL/team.config.sh" ] && [ ! -f "$ZIEL/team.config.ps1" ]; then
        rot "FEHLER: $ZIEL sieht nicht nach einer T.E.A.M.-Installation aus"
        echo "  (weder team.config.sh noch team.config.ps1). Fuer eine"
        echo "  Erstinstallation ohne --update aufrufen."
        exit 2
    fi

    # BL-147: Welche Bahn ein Projekt faehrt, sagt die ABLAGE — nicht der
    # Schalter, den beim Update gerade niemand tippt. Bis hierher galt der
    # Umkehrschluss: Ein --update ohne Schalter machte das Projekt "wieder
    # vollstaendig" (BL-119) und legte die zweite Bahn dazu. Als Rueckweg aus
    # einer Abwahl gedacht — im Feld ist es der Normalfall geworden, und der
    # Normalfall will keine zweite Bahn.
    #
    # Feld A, 2026-08-22: Ein Routine-Update legte 21 pwsh-Dateien in ein
    # reines Bash-Projekt. Untracked, unbestellt, und weil sie im Baum lagen,
    # fuhr die Testsuite ab da eine Bahn mit, die dort niemand faehrt
    # (conftest entscheidet an der ANWESENHEIT der Dateien). Der Anwender
    # bemerkt es an 19 fremden Dateien in `git status` — falls er hinsieht.
    #
    # Der Rueckweg bleibt, er wird nur ausdruecklich: --beide-bahnen. Das ist
    # derselbe Schnitt wie bei der Abwahl selbst ("kommt vom Anwender, nie vom
    # Installer") — nur jetzt in beide Richtungen.
    if [ -z "$NUR_BAHN" ] && [ "$BEIDE_BAHNEN" -eq 0 ]; then
        if   bahn_liegt_da bash && ! bahn_liegt_da pwsh; then NUR_BAHN="bash"
        elif bahn_liegt_da pwsh && ! bahn_liegt_da bash; then NUR_BAHN="pwsh"
        fi
        if [ -n "$NUR_BAHN" ]; then
            # Die Bahn steht erst JETZT fest — die Regeltexte muessen ihre
            # Pfade daraus bekommen, sonst nennt der Systemprompt jeder Rolle
            # Dateien, die es hier nicht gibt (BL-139).
            bahn_werte
            gruen "  ✓ Einbahnige Ablage erkannt: nur die ${NUR_BAHN}-Bahn (BL-147)"
            echo  "    Das Update haelt sie einbahnig und legt keine Dateien der"
            echo  "    anderen Bahn dazu. Zweibahnig machen (ausdruecklich):"
            echo  "      bash $KIT/bash/install.sh \"$ZIEL\" --update --beide-bahnen"
        fi
    fi

    # BL-10: NIEMALS in einen laufenden Lauf hinein aktualisieren. Real
    # passiert (2026-08-01, Feld A): Ein Update waehrend
    # eines aktiven vollautomatik.sh-Laufs legte frische, uncommittete Dateien
    # in team/ ab. Der naechste Read-Only-Lauf (Axel, Whitelist nur plans/)
    # wertete sie als GUARD-VERLETZUNG, rollte sie chirurgisch zurueck und
    # buchte seine Runde als Fehlschlag — obwohl er seine Ermittlungsakte
    # geliefert hatte. Das war die dritte Stagnation in Folge und stoppte den
    # Lauf. Der Guard hat richtig gehandelt; fehlen durfte nur diese Sperre.
    # BL-190, zweite Stelle derselben Gattung: Hier stand die flock-Abfrage
    # ohne `command -v` davor. Ein FEHLENDES Programm liefert Nicht-Null, das
    # `!` machte daraus "gehalten" — auf einer Maschine ohne flock brach also
    # JEDES Update ab, sobald die Datei ueberhaupt existierte, mit einer
    # Meldung ueber einen Lauf, der nicht lief. Gefragt werden jetzt BEIDE
    # Mechaniken; die Vorlage ist `team_pipeline_laeuft` in lib.sh. Hier steht
    # sie ausgeschrieben, weil der Installer bewusst nichts sourct — die
    # Zusicherung, dass beide Stellen dieselbe Frage gleich beantworten, haengt
    # deshalb an einem Testfall und nicht am Vertrauen.
    # BL-199, dritte Stelle derselben Gattung: Ein Sperrartefakt, dessen
    # Lebendigkeitsmerkmal HIER nicht auswertbar ist, gilt als GEHALTEN. Beim
    # BL-10-Schutz ist Vorsicht die richtige Richtung — ein zu Unrecht
    # abgelehntes Update kostet einen Satz, ein zu Unrecht erlaubtes hat im
    # Feld einen laufenden Lauf gestoppt.
    LAUF_LAEUFT=0
    if [ -d "$ZIEL/.team-loop.lock.d" ]; then
        LOCK_PID="$(cat "$ZIEL/.team-loop.lock.d/pid" 2>/dev/null || true)"
        if [ -n "$LOCK_PID" ]; then
            # Lesbares eigenes Merkmal: Sein Ergebnis gilt. Eine tote PID
            # heisst verwaist — sonst blockierte ein abgestuerzter Lauf
            # jedes weitere Update, und das ist der Dauer-Fehlalarm, den
            # BL-190 gerade abgestellt hat.
            kill -0 "$LOCK_PID" 2>/dev/null && LAUF_LAEUFT=1
        elif [ -s "$ZIEL/.team-loop.lock.d/winpid" ]; then
            # Nur ein Merkmal, das DIESE Bahn nicht auswerten kann: unklar,
            # und beim BL-10-Schutz ist unklar wie gehalten zu behandeln.
            LAUF_LAEUFT=1
        fi
    fi
    if [ -e "$ZIEL/.team-loop.lock" ]; then
        if command -v flock >/dev/null 2>&1 \
           && ! flock -n "$ZIEL/.team-loop.lock" true 2>/dev/null; then
            LAUF_LAEUFT=1
        fi
        # Die pwsh-Bahn haelt dieselbe Datei mit FileShare::None; flock sieht
        # das nicht, ein Schreib-Oeffnen schon (BL-199, gemessen).
        if ! ( exec 9>>"$ZIEL/.team-loop.lock" ) 2>/dev/null; then
            LAUF_LAEUFT=1
        fi
    fi
    if [ "$LAUF_LAEUFT" = "1" ]; then
        rot "FEHLER: In $ZIEL laeuft gerade ein Team-Lauf (die Sperre ist gehalten)."
        echo "  Ein Update wuerde uncommittete Dateien in team/ ablegen. Der naechste"
        echo "  Read-Only-Lauf (Harry/Marv/Axel) wertet die als Guard-Verletzung,"
        echo "  raeumt sie weg und bucht seine Runde als Fehlschlag — im Feld hat das"
        echo "  einen laufenden Lauf gestoppt (BL-10)."
        echo "  Erst den Lauf beenden lassen, dann erneut aufrufen."
        exit 2
    fi

    # Ein schmutziger Arbeitsbaum ist kein Abbruchgrund, aber die Warnung
    # gehoert VOR das Update: Nach dem Update ist nicht mehr unterscheidbar,
    # was von wem stammt.
    if [ -n "$(git -C "$ZIEL" status --porcelain 2>/dev/null)" ]; then
        gelb "  ! Der Arbeitsbaum ist nicht sauber. Das Update mischt seine Dateien"
        gelb "    unter deine. Empfehlung: abbrechen (Strg+C), erst committen."
        gelb "    Weiter in 5 s …"
        sleep 5
    fi

    # Projektwerte aus der INSTALLIERTEN Konfiguration lesen, nicht aus den
    # Defaults — sonst bekaemen die Rollen-Briefings die falschen Pfade und
    # damit eine falsche Guard-Grenze.
    #
    # BL-126: WELCHE der beiden Fassungen die Werte traegt, haengt an der
    # Installation. Ueblicherweise ist es die .sh (sie liegt in jeder
    # zweibahnigen Ablage); in einem mit --nur-pwsh installierten Projekt
    # gibt es sie nicht, und dann stehen die Werte NUR in der .ps1. Die wird
    # gelesen, nicht gesourct — fuer bash ist sie kein Skript. Die Zeilen,
    # um die es geht, haben eine feste Form, die der Installer selbst
    # erzeugt:  $TEAM_X = Team-Wert 'TEAM_X' 'wert'
    if [ -f "$ZIEL/team.config.sh" ]; then
        KONF_QUELLE="team.config.sh"
        # shellcheck disable=SC1091
        . "$ZIEL/team.config.sh"
    else
        KONF_QUELLE="team.config.ps1"
        for _name in TEAM_PROJEKT TEAM_PRODUKTIVCODE TEAM_TEST_ORDNER \
                     TEAM_PLAN_ORDNER TEAM_SMOKE_TEST TEAM_DOMAENEN \
                     TEAM_TEST_ORDNER_BESTAND TEAM_PLAN_ORDNER_BESTAND; do
            _wert="$(sed -n "s/^\\\$$_name[[:space:]]*=[[:space:]]*Team-Wert[[:space:]]*'$_name'[[:space:]]*'\(.*\)'[[:space:]]*\$/\1/p" \
                     "$ZIEL/team.config.ps1" | head -1)"
            [ -n "$_wert" ] && eval "$_name=\$_wert"
        done
        unset _name _wert
    fi
    PROJEKT="${TEAM_PROJEKT:-$(basename "$ZIEL")}"
    PRODUKTIVCODE="${TEAM_PRODUKTIVCODE:-src/}"
    TEST_ORDNER="${TEAM_TEST_ORDNER:-tests/}"
    PLAN_ORDNER="${TEAM_PLAN_ORDNER:-plans/}"
    SMOKE_TEST="${TEAM_SMOKE_TEST:-}"
    DOMAENEN="${TEAM_DOMAENEN:-produkt}"
    # TECH_STACK/DEPLOY stehen NUR in CLAUDE.md, nicht in team.config.sh — sie
    # sind von hier aus nicht rekonstruierbar. Dieselben Vorgaben wie bei der
    # Erstinstallation, damit der Abgleich unten bei einer unveraenderten
    # CLAUDE.md "deckungsgleich" meldet und nur echte Anpassungen anzeigt.
    TECH_STACK="TODO: in CLAUDE.md nachtragen"
    DEPLOY="TODO: in CLAUDE.md nachtragen"
    DEPLOY_AUSNAHMEN="keine"
    gruen "  ✓ Projektwerte aus $KONF_QUELLE gelesen (Projekt: $PROJEKT)"

    # BL-51: --update ist der einzige Zeitpunkt, zu dem jemand von aussen auf
    # die Installation schaut. Gemeldet wird NUR, was in der Config steht —
    # keine Heuristik ueber den Ordnerinhalt: Nach dem Einzug ist der
    # Plan-Ordner die Arbeitsflaeche des Teams, dort ist "fremd" nicht mehr
    # unterscheidbar. Eine Warnung, die bei jedem Aufruf erscheint, erzieht zum
    # Wegsehen (BL-14).
    if [ -n "${TEAM_PLAN_ORDNER_BESTAND:-}${TEAM_TEST_ORDNER_BESTAND:-}" ]; then
        kopf "Bestand in der Schreibzone (BL-51)"
        [ -n "${TEAM_PLAN_ORDNER_BESTAND:-}" ] && \
            echo "  · ${PLAN_ORDNER}: ${TEAM_PLAN_ORDNER_BESTAND}"
        [ -n "${TEAM_TEST_ORDNER_BESTAND:-}" ] && \
            echo "  · ${TEST_ORDNER}: ${TEAM_TEST_ORDNER_BESTAND}"
        gelb "  Diese Dateien lagen beim Einzug des Teams schon da und stehen"
        gelb "  auf der Guard-Whitelist — die Read-Only-Rollen duerfen sie"
        gelb "  aendern und loeschen. Die Rollen-Prompts nennen sie als fremdes"
        gelb "  Eigentum; erzwingen kann der Guard es nicht. Wer die Mechanik"
        gelb "  will, gibt dem Team einen eigenen leeren Plan-Ordner."
    fi

    # BL-52: Ein Projekt von vor 2.6.0 kennt TEAM_WEITERER_CODE nicht, und
    # --update fasst team.config.sh bewusst nicht an. Der Hinweis kommt nur,
    # wenn im Wurzelverzeichnis ueberhaupt fremder Code liegt — sonst waere er
    # in jedem gruenen Projekt Rauschen.
    if [ -z "${TEAM_WEITERER_CODE:-}" ]; then
        WURZEL_CODE=""
        for f in "$ZIEL"/*; do
            [ -f "$f" ] || continue
            # Die Entrypoints des Kits sind kein Projektcode; Doku und
            # Konfigdateien greift kein Red Team an. Alles andere MIT Endung
            # ist Code, der heute ausserhalb des Pruefumfangs liegt.
            NAME="$(basename "$f")"
            # BL-154: Hier stand eine ABSCHRIFT der Entrypoints — 24 Namen,
            # von Hand gepflegt. Sie war ab dem naechsten neuen Entrypoint
            # falsch, und zwar auf die unangenehme Art: Das Kit meldete seine
            # EIGENE Datei als "ungeprueften Projektcode". Eine Warnung, die
            # in jedem gruenen Projekt erscheint, erzieht zum Wegsehen
            # (BL-14) — und genau daneben stand der Hinweis auf echten
            # Wurzel-Code, den man dann mit uebersieht.
            #
            # Aufgefallen beim Einbau von kit-melden.sh (BL-153): Der leere
            # Selbsttest-Ordner meldete plotzlich drei Dateien, und im
            # Bestandsprojekt verschwand `main.py` hinter ihnen.
            #
            # Gefragt wird jetzt das Kit selbst: Was in bash/entry/ oder
            # pwsh/entry/ liegt, ist ein Entrypoint des Kits. Das kann nicht
            # veralten, weil es keine zweite Liste mehr gibt.
            if [ -e "$KIT/bash/entry/$NAME" ] || [ -e "$KIT/pwsh/entry/$NAME" ]; then
                continue
            fi
            case "$NAME" in
                *.md|LICENSE*|Makefile|*.toml|*.cfg|*.ini|*.txt|*.json|*.yaml|*.yml|*.lock|*.iml) ;;
                *.*) WURZEL_CODE="$WURZEL_CODE $NAME" ;;
            esac
        done
        if [ -n "$WURZEL_CODE" ]; then
            kopf "Pruefumfang endet an ${PRODUKTIVCODE} (BL-52)"
            echo "  Ungeprueft in der Wurzel:$WURZEL_CODE"
            gelb "  Das Red Team prueft ausschliesslich ${PRODUKTIVCODE} — Einstiegs-"
            gelb "  punkte und Build-Skripte daneben sieht es nie, und ein sauberer"
            gelb "  Sweep liest sich trotzdem wie ein sauberes Projekt."
            gelb "  Abhilfe (team.config.sh, --update fasst sie nicht an):"
            gelb "    TEAM_WEITERER_CODE=\"\${TEAM_WEITERER_CODE:-<pfade>}\""
        fi
    fi

    # Der Commit-Entscheid steht NUR im Architekten-Briefing, nicht in der
    # Config. Aus der bestehenden Datei retten, statt ihn stillschweigend auf
    # den Default zurueckzusetzen.
    ARCHITEKT_ALT="$ZIEL/team/prompts/rolle-architekt.md"
    COMMIT_ENTSCHEID=""
    if [ -f "$ARCHITEKT_ALT" ]; then
        COMMIT_ENTSCHEID="$(sed -n 's/^\*\*Committen:\*\* //p' "$ARCHITEKT_ALT" | head -1)"
    fi
    # BL-270/BL-139: Ein ungefuellter Platzhalter ist kein Entscheid. Stand er
    # einmal im Briefing, rettete jedes Update ihn als "Entscheid" weiter — im
    # Feld stand danach wieder {{COMMIT_ENTSCHEID}} im gerenderten Text.
    case "$COMMIT_ENTSCHEID" in *'{{'*) COMMIT_ENTSCHEID="" ;; esac
    if [ -n "$COMMIT_ENTSCHEID" ]; then
        gruen "  ✓ Commit-Entscheid aus dem bisherigen Briefing uebernommen"
    else
        COMMIT_ENTSCHEID="Ich committe NICHT selbst — ich liefere die fertigen Commit-Befehle zum Kopieren, der Stakeholder führt sie aus."
        gelb "  ! Commit-Entscheid nicht lesbar — Default (nicht selbst committen) gesetzt."
    fi

    # BL-270: Was das letzte Update geschrieben hat, steht mit Pruefsumme in
    # team/.kit-stand. Weicht eine Kit-Datei davon ab, hat sie seither jemand
    # geaendert — sie wird gesichert und unten namentlich gemeldet, BEVOR das
    # Kopieren sie ersetzt. Im Feld hat ein Update drei bewusst gesetzte
    # Stellen ueberschrieben und nichts gesagt, Stunden spaeter dieselben drei
    # ein zweites Mal. Ohne Liste (erstes Update seit dieser Fassung) wird
    # alles gesichert: Ohne sie ist eine Aenderung von einer Kit-Neuerung
    # nicht zu unterscheiden.
    STAND_TOOL="$KIT/geteilt/tools/kit_stand.py"
    STAND_STEMPEL="$(date +%Y%m%d-%H%M%S)"
    # Kit-BL-526 (Welle S55): welche Kit-Dateien beider Bahnen unveraendert daliegen, VOR jedem Schreiben. Weiter
    # unten schreibt das Update team/.kit-stand neu; danach gaelte auch eine geaenderte Datei als unveraendert, und
    # die Abwahl einer Bahn haette sie entfernt (beim Bau an einer geaenderten ralph.ps1 gefunden).
    # shellcheck disable=SC2046  # die Pfade der Kit-Dateien tragen keine Leerzeichen
    UNVERAENDERT_VORHER="$("$PYTHON" "$STAND_TOOL" unveraendert --ziel "$ZIEL" $(bahn_kitdateien) 2>/dev/null || true)"
    STAND_LIEGT=0
    LOKAL_GEAENDERT=""
    if LOKAL_GEAENDERT="$("$PYTHON" "$STAND_TOOL" pruefen --ziel "$ZIEL" --kit "$KIT" \
                          --test-ordner "${TEST_ORDNER:-tests/}" 2>/dev/null)"; then
        STAND_LIEGT=1
        LOKAL_GEAENDERT="${LOKAL_GEAENDERT//$'\r'/}"
        if [ -n "$LOKAL_GEAENDERT" ]; then
            # shellcheck disable=SC2086  # eine Zeile je Pfad, ohne Leerzeichen
            "$PYTHON" "$STAND_TOOL" sichern --ziel "$ZIEL" --stempel "$STAND_STEMPEL" \
                $LOKAL_GEAENDERT >/dev/null
        fi
    else
        LOKAL_GEAENDERT=""
        "$PYTHON" "$STAND_TOOL" sichern --ziel "$ZIEL" --kit "$KIT" --test-ordner "${TEST_ORDNER:-tests/}" \
            --stempel "$STAND_STEMPEL" --alle >/dev/null 2>&1 \
            || { rot "FEHLER: Die Sicherung unter backups/ ist nicht gelungen; es ist nichts ersetzt."; exit 1; }
    fi

    FORCE=1   # innerhalb der Infrastruktur bewusst ueberschreiben
    GESCHRIEBEN=0; UEBERSPRUNGEN=0
    ABWEICHEND=""
    kopiere() {
        local quelle="$1" rel="$2" modus="${3:-644}" ziel="$ZIEL/$2"
        mkdir -p "$(dirname "$ziel")"
        # BL-12: Wich die installierte Fassung vom Kit ab, kann darin ein
        # LOKALER Fix stecken, den noch niemand ans Kit zurueckgemeldet hat.
        # Genau so ging im Feld ein 12-USD-Fix an beutebuch.py verloren.
        #
        # Zwei Ausnahmen, beide aus demselben Grund: Briefings UND TEAM.md
        # werden nach dem Kopieren gerendert. Ihre installierte Fassung weicht
        # deshalb IMMER von der Kit-Fassung ab — die Platzhalter sind dort
        # gefuellt. Ein Warner, der bei jedem Lauf dieselben Dateien meldet,
        # erzieht dazu, ihn zu ueberlesen; dann geht der echte Fund darin unter
        # (BL-175).
        case "$rel" in
            team/prompts/*|TEAM.md) ;;
            *) [ -e "$ziel" ] && ! cmp -s "$quelle" "$ziel" \
                   && ABWEICHEND="$ABWEICHEND $rel" ;;
        esac
        cp "$quelle" "$ziel"; chmod "$modus" "$ziel"
        GESCHRIEBEN=$((GESCHRIEBEN + 1))
    }
    fuelle_abs() {
        local datei="$1"
        [ -f "$datei" ] || return 0
        # Die letzten vier kamen mit BL-119 dazu. Sie fehlten hier, solange
        # der Update-Pfad nur BESTEHENDE Dateien nachrenderte — team.config.*
        # fasst er ja nicht an. Seit er eine abgewaehlte Bahn zurueckholen
        # kann, ERZEUGT er team.config.ps1, und dann zaehlt jeder Platzhalter:
        # vier ungefuellte blieben stehen und die Datei war halb fertig.
        "$PYTHON" - "$datei" "$PROJEKT" "$PRODUKTIVCODE" "$TEST_ORDNER" "$PLAN_ORDNER" \
                           "$SMOKE_TEST" "$TECH_STACK" "$DEPLOY" "$DEPLOY_AUSNAHMEN" \
                           "$DOMAENEN" "$COMMIT_ENTSCHEID" \
                           "${TEAM_WEITERER_CODE:-}" "${TEAM_TEST_ORDNER_BESTAND:-}" \
                           "${TEAM_PLAN_ORDNER_BESTAND:-}" "$PYTHON" \
                           "$BAHN_RUF" "$BAHN_ENDUNG" "$BAHN_KONFIG" \
                           "$BAHN_LIB" "$BAHN_REDTEAM" "$KIT" "$CLAUDE_BIN" <<'PY'
import sys, pathlib
(d, projekt, prod, test, plan, smoke, stack, deploy, ausn,
 domaenen, commit, weiterer, test_bestand, plan_bestand,
 python_name, bahn_ruf, bahn_endung, bahn_konfig,
 bahn_lib, bahn_redteam, kit_pfad, claude_bin) = sys.argv[1:23]
def einzeltest_vorschlag(kit, befehl):
    """BL-351: TEAM_EINZELTEST aus dem Smoke-Test (gegenprobe.py) oder ''."""
    try:
        sys.path.insert(0, str(pathlib.Path(kit) / "geteilt" / "tools"))
        from gegenprobe import vorschlag
        return vorschlag(befehl)
    except Exception:
        return ""
# BL-113: siehe die Begruendung bei fuelle() weiter unten. Die Regel steht
# hier ein zweites Mal, weil der Update-Pfad eine eigene Fuell-Routine hat —
# und ein Update, das die Kodierung verliert, ist genau der Fall, in dem ein
# bisher laufendes Projekt ploetzlich nicht mehr startet.
p = pathlib.Path(d); t = p.read_text(encoding="utf-8-sig")
for a, b in [("{{PROJEKTNAME}}", projekt), ("{{PRODUKTIVCODE}}", prod),
             ("{{TEST_ORDNER}}", test), ("{{PLAN_ORDNER}}", plan.rstrip("/")),
             ("{{BEUTEBUCH}}", plan.rstrip("/") + "/beutebuch.md"),
             ("{{CHANGELOG}}", "CHANGELOG.md"),
             ("{{FIX_PRAEFIX}}", "fix(uat)"), ("{{FEAT_PRAEFIX}}", "feat"),
             # BL-149: ZWEI Platzhalter fuer einen Wert, und der Unterschied
             # ist der Unterschied zwischen Prosa und Konfiguration.
             #
             # {{SMOKE_TEST}} steht in Regeltexten (CLAUDE.md, TEAM.md,
             # roadmap-skizzen, Ralphs Briefing). Dort ist der TODO-Satz genau
             # richtig: Er sagt einem Menschen, was noch fehlt.
             #
             # {{SMOKE_TEST_KONFIG}} steht NUR in team.config.*, und dort war
             # derselbe Satz ein Schaden. Die Weichen der Bibliothek
             # unterscheiden "konfiguriert" von "nicht konfiguriert" ueber
             # leer/nicht-leer — ein nicht-leerer Platzhalter war fuer sie ein
             # KONFIGURIERTER Befehl. Folge in Kaskade 1 JEDES Projekts: Die
             # Rollen bekamen "Smoke-Test ausfuehren: TODO: noch keiner …" in
             # den Prompt, das Red Team ein Bash(TODO …) in die Allowlist, und
             # die Selbstpruefung fuehrte den Satz WOERTLICH aus (Exit 127,
             # "ist ROT"). Getroffen wurde ausschliesslich der Erstlauf — die
             # Lage mit der geringsten Projekterfahrung.
             #
             # Dieselbe Bauart wie {{WEITERER_CODE}} weiter unten: Ein
             # Platzhalter, der leer werden darf, gehoert in keine Prosa.
             ("{{SMOKE_TEST}}", smoke or "TODO: noch keiner — Stufe 1 der ersten Kaskade"),
             # BL-170: Die VIERTE Einsetzstelle. In Ralphs Briefing steht der
             # Satz unter den EISERNEN GRENZEN und in Backticks — also in der
             # Auszeichnung, an der eine ausfuehrende Instanz einen Befehl
             # erkennt. Ein TODO-Satz dort ist derselbe Fehler wie ein
             # nicht-leerer Default in team.config.*, nur eine Ebene hoeher.
             # Deshalb ein eigener Platzhalter fuer den GANZEN Satz: Ohne
             # Smoke-Test steht dort Prosa ohne Backticks.
             ("{{SMOKE_TEST_GRENZE}}",
              ("Der Smoke-Test (`" + smoke + "`) muss gruen sein, bevor die "
               "Stufe fertig ist.") if smoke else
              ("Fuer dieses Projekt ist noch KEIN Smoke-Test konfiguriert. "
               "Ihn zu bauen ist Aufgabe von Stufe 1 dieser Kaskade; bis "
               "dahin entfaellt der Schritt, und ich erfinde keinen Befehl.")),
             ("{{SMOKE_TEST_KONFIG}}", smoke),
             # BL-351: der Befehl fuer EINE Testdatei, vorbelegt, wenn der
             # Smoke-Test pytest faehrt — die Regel steht EINMAL, in
             # gegenprobe.py (vorschlag); sonst leer.
             ("{{EINZELTEST_KONFIG}}", einzeltest_vorschlag(kit_pfad, smoke)),
             ("{{TECH_STACK}}", stack), ("{{DEPLOY}}", deploy),
             ("{{DEPLOY_AUSNAHMEN}}", ausn), ("{{DOMAENEN}}", domaenen),
             ("{{COMMIT_ENTSCHEID}}", commit),
             # BL-131: was auf DIESER Maschine wirklich antwortet — nicht
             # der Name, von dem die Bahn annimmt, sie laufe unter Linux.
             ("{{PYTHON}}", python_name),
             # BL-173: dasselbe fuer die Agenten-CLI. Steht sie im PATH,
             # landet hier der NAME; ist sie nur IDE-gebuendelt da, der
             # volle Pfad — sonst startet das Team auf dieser Maschine gar
             # nicht, und die Meldung nennt einen Auth-Fehler.
             ("{{CLAUDE_BIN}}", claude_bin),
             ("{{WEITERER_CODE}}", weiterer),
             ("{{TEST_BESTAND}}", test_bestand),
             ("{{PLAN_BESTAND}}", plan_bestand),
             # BL-139: die bahnabhaengigen Pfade. In einer einbahnigen Ablage
             # nannte der Regeltext sonst Dateien, die es dort nicht gibt.
             ("{{RUF}}", bahn_ruf), ("{{ENDUNG}}", bahn_endung),
             ("{{KONFIG}}", bahn_konfig), ("{{LIB}}", bahn_lib),
             ("{{REDTEAM}}", bahn_redteam),
             # Kit-BL-387 (Welle S114): der Ordner zum Ausprobieren und das Ende einer
             # Zeile, das den Exit zeigt, beide in der Shell dieser Bahn.
             ("{{TEMP}}", "$env:TEMP" if bahn_endung == ".cmd" else "/tmp"),
             ("{{ENDE}}", '; "Exit $LASTEXITCODE"' if bahn_endung == ".cmd"
                          else '; echo "Exit $?"'),
             # BL-153: Wo das Kit auf DIESER Maschine liegt. Stand bis einschliesslich 2.12.0
             # als ~/Source/team-kit in der Prosa und zeigte damit ueberall
             # dorthin, wo der Autor geklont hatte. Steht nur in team.config.*;
             # das Werkzeug kann ohne ihn arbeiten, aber nicht ohne Suchen.
             ("{{KIT_PFAD}}", kit_pfad)]:
    t = t.replace(a, b)
# BL-137: schreiben OHNE Uebersetzung der Zeilenenden.
#
# `write_text()` oeffnet im Textmodus mit `newline=None`, und der uebersetzt
# unter Windows JEDES "\n" in "\r\n" — im ganzen Text, nicht nur an den
# ersetzten Stellen, denn `fuelle()` liest die Datei ganz und schreibt sie
# ganz zurueck. Gemessen an einer frischen Installation unter Git for
# Windows: team.config.sh 181 Wagenruecklaeufe, team.config.ps1 157, jedes
# Rollen-Briefing 33. Betroffen war ausschliesslich, was hier durchlief;
# was nur kopiert wurde, blieb heil.
#
# `p.open(..., newline="")` und nicht `write_text(..., newline=...)`:
# Letzteres gibt es erst ab Python 3.10; das Kit verlangte damals 3.8 (seit
# Skizze H, Welle S5: 3.11 — der Weg bleibt, er ist richtig).
with p.open("w", newline="",
            encoding=("utf-8-sig" if p.suffix in (".ps1", ".psm1")
                      else "utf-8")) as fh:
    fh.write(t)
PY
    }
    fuelle() { fuelle_abs "$ZIEL/$1"; }

    # Entrypoints — team.config.sh UND team.config.ps1 sind AUSGENOMMEN: sie
    # tragen die Projektwerte (Smoke-Test!) und sind damit Projektdatum, nicht
    # Infrastruktur. Beide Bahnen werden aktualisiert; ein Projekt soll nach
    # einem Update nicht auf einer Haelfte veralten.
    for f in "$KIT"/bash/entry/*.sh "$KIT"/pwsh/entry/*.ps1 "$KIT"/pwsh/entry/*.cmd; do
        [ -e "$f" ] || continue
        case "$(basename "$f")" in team.config.sh|team.config.ps1) continue ;; esac
        bahn_abgewaehlt "$f" && continue
        kopiere "$f" "$(basename "$f")" 755
    done
    for f in "$KIT/bash/lib.sh" "$KIT/bash/redteam.sh"; do
        bahn_abgewaehlt "$f" && continue
        kopiere "$f" "team/$(basename "$f")" 755
    done
    # Der PowerShell-Kern gehoert zur Infrastruktur wie lib.sh. Faende er hier
    # keine Erwaehnung, liefe ein Projekt nach `--update` auf einer Haelfte
    # veraltet weiter — und die Gleichstandspruefung in kit-test.sh (10/10)
    # meldete es erst hinterher.
    for f in "$KIT/pwsh/lib.psm1" "$KIT/pwsh/redteam.ps1"; do
        [ -e "$f" ] || continue
        bahn_abgewaehlt "$f" && continue
        kopiere "$f" "team/$(basename "$f")" 755
    done

    # BL-119, die Gegenprobe zum Abwahl-Schalter: Ein Update OHNE Schalter
    # macht das Projekt wieder vollstaendig — sonst waere `--nur-bash` eine
    # Einbahnstrasse, und genau daran ist der Schalter beim ersten Versuch
    # gescheitert. Der Haken sitzt an einer Stelle, die man leicht uebersieht:
    # Die Entrypoints kommen zurueck, die KONFIGURATION nicht. Ein Update
    # fasst team.config.* grundsaetzlich nicht an (Projektdaten, siehe unten)
    # — richtig, solange sie DA ist. Fehlt sie, ist "nicht anfassen" kein
    # Schutz mehr, sondern eine halbe Bahn: ralph.ps1 laege da und faende
    # keine Werte.
    #
    # Erzeugt wird sie aus den Werten der VORHANDENEN Konfiguration (oben
    # gesourct), nicht aus den Defaults — sonst bekaeme die zurueckgeholte
    # Bahn andere Pfade als die, die schon laeuft. Das ist dieselbe Quelle
    # wie bei der Erstinstallation, nur spaeter gelesen.
    for paar in "bash/entry/team.config.sh:team.config.sh" \
                "pwsh/entry/team.config.ps1:team.config.ps1"; do
        quelle="$KIT/${paar%%:*}"; name="${paar##*:}"
        [ -e "$quelle" ] || continue
        bahn_abgewaehlt "$quelle" && continue
        [ -e "$ZIEL/$name" ] && continue
        kopiere "$quelle" "$name" 755
        fuelle "$name"
        gelb "  ! $name fehlte und ist neu erzeugt worden — aus den Werten von"
        echo  "    team.config.sh, nicht aus den Auslieferungswerten. Bitte"
        echo  "    gegenlesen: \$EDITOR \"$ZIEL/$name\""
    done
    for f in "$KIT"/geteilt/tools/*.py;   do kopiere "$f" "team/tools/$(basename "$f")" 755; done
    for f in "$KIT"/geteilt/prompts/*.md; do kopiere "$f" "team/prompts/$(basename "$f")"; done
    # BL-12: Hier stand einmal ein pauschales rm auf team/tests/test_*.py, um
    # umbenannte Kit-Tests einer Altversion loszuwerden. Das hat im Feld einen
    # projekteigenen Infrastruktur-Test geloescht — team/tests/ ist eben NICHT
    # exklusiv Kit-Gebiet, sobald ein Projekt eine Luecke im Team selbst
    # schliesst. Jetzt wird nichts geloescht; Unbekanntes wird gemeldet.
    for f in "$KIT"/geteilt/tests/test_*.py; do kopiere "$f" "team/tests/$(basename "$f")"; done
    # conftest.py ist KEIN Test, aber ohne sie laeuft keiner der Tests, die den
    # Doppelbahn-Harnisch nehmen (`from conftest import …`). Sie faellt durch
    # das test_*.py-Muster und muss ausdruecklich mitkopiert werden — sonst
    # bricht die Installation an einem ModuleNotFoundError, den niemand mit
    # dem Installer in Verbindung bringt.
    kopiere "$KIT/geteilt/tests/conftest.py" "team/tests/conftest.py"
    if werkbank_gewollt; then
        werkbank_kopieren
        werkbank_toml
        werkbank_js
        werkbank_php
        werkbank_pwsh
        werkbank_berater
        werkbank_hooks
        werkbank_gitignore
        werkbank_flutter
        # Das Update fasst die Konfiguration nicht an — die Zeilen nennt es nur.
        for name in team.config.sh team.config.ps1; do
            [ -f "$ZIEL/$name" ] || continue
            fehlend="$(werkbank_zeilen "${name##*.}" nur-fehlende "$ZIEL/$name")"
            [ -n "$fehlend" ] || continue
            gelb "  ! $name: Diese Befehle zeigen noch nicht auf die Werkbank (das Update"
            gelb "    fasst die Konfiguration nicht an). Eintragen:"
            printf '%s\n' "$fehlend" | while IFS= read -r z; do gelb "      $z"; done
        done
    fi
    FREMDE_TESTS=""
    for f in "$ZIEL"/team/tests/test_*.py; do
        [ -e "$f" ] || continue
        [ -e "$KIT/geteilt/tests/$(basename "$f")" ] || \
            FREMDE_TESTS="$FREMDE_TESTS $(basename "$f")"
    done
    for d in "$ZIEL"/team/prompts/*.md; do fuelle "team/prompts/$(basename "$d")"; done

    # BL-175: TEAM.md ist Kit-Doku, keine Projektdatei — und fiel bis
    # hierher durch JEDES Update. Geschrieben wurde sie nur bei der
    # Erstinstallation; in der Liste "Unangetastet geblieben (Projektdaten)"
    # weiter unten steht sie auch nicht. Sie fiel zwischen beide Listen, und
    # das faellt nicht auf: Eine veraltete Anleitung sieht aus wie eine
    # Anleitung.
    #
    # Der Schaden ist zweigeteilt, und der zweite Teil ist der schwerere:
    #
    #   1. Die Bedienungsanleitung eines aktualisierten Projekts bleibt auf dem
    #      Stand des Einzugstags. Exit-Codes, Befehle, Fehlersuche — alles, was
    #      das Kit seither gelernt hat, kommt dort nie an.
    #   2. In einer EINBAHNIGEN Ablage nennt die alte Fassung die ABGEWAEHLTE
    #      Bahn. Im Feld standen in einer --nur-pwsh-Installation 15 tote
    #      .sh-Pfade in TEAM.md; der Text schickte jeden Leser an Dateien, die
    #      es dort nicht gibt. Das ist genau der Befund, den BL-139 fuer die
    #      Vorlagen abgestellt hat — TEAM.md blieb uebrig, weil die Reparatur
    #      am Rendern ansetzte und diese Datei nie neu gerendert wurde.
    #
    # CLAUDE.md bleibt bewusst aussen vor. Die traegt Projektarbeit — gefuellte
    # TODO-Stellen, projekteigene Regeln — und gehoert zu den Projektdaten.
    # TEAM.md traegt keine: Sie wird gerendert und sonst nicht angefasst.
    kopiere "$KIT/bootstrap/TEAM.md" "TEAM.md"
    fuelle "TEAM.md"
    WEGGEFALLEN="$("$PYTHON" "$STAND_TOOL" weggefallen --ziel "$ZIEL" --kit "$KIT" \
                   --test-ordner "${TEST_ORDNER:-tests/}" 2>/dev/null || true)"
    "$PYTHON" "$STAND_TOOL" schreiben --ziel "$ZIEL" --kit "$KIT" --test-ordner "${TEST_ORDNER:-tests/}" \
        || gelb "  ! team/.kit-stand nicht geschrieben (Kit-BL-270) — das naechste Update sichert dann alles."

    gruen "  ✓ $GESCHRIEBEN Infrastruktur-Dateien aktualisiert"
    if [ -n "$WEGGEFALLEN" ]; then  # Kit-BL-700 (Welle S99): nur nennen, nie loeschen (Lehre BL-12)
        gelb "  ! Aus einer früheren Fassung des Kits, heute nicht mehr dabei; du kannst sie löschen:"
        printf '%s\n' "$WEGGEFALLEN" | while IFS= read -r f; do echo "      $f"; done
    fi

    if [ -n "$LOKAL_GEAENDERT" ]; then
        kopf "Im Projekt geaendert und ersetzt — gesichert unter backups/update-$STAND_STEMPEL/ (Kit-BL-270)"
        printf '%s\n' "$LOKAL_GEAENDERT" | while IFS= read -r f; do echo "  ! $f"; done
        gelb "  Diese Dateien standen anders da, als das letzte Update sie geschrieben"
        gelb "  hat — eine Anpassung im Projekt. Ersetzt durch die Kit-Fassung; die"
        gelb "  alte liegt in der Sicherung. Gehoert die Anpassung ins Kit: melden"
        gelb "  (kit-melden). Muss sie bleiben: aus der Sicherung zurueckholen."
        # Kit-BL-378 (Skizze H, Welle S6): Haengt ein Test des Projekts an der
        # alten Fassung, sah das bisher erst die naechste volle Suite. Genannt
        # werden die Tests, die den Modulnamen einer ersetzten .py-Datei nennen
        # (Entscheid des Owners vor S6) — gefahren wird nichts.
        _ersetzt=()   # ohne mapfile: die bash-Bahn laeuft auch unter bash 3.2
        while IFS= read -r _f; do [ -n "$_f" ] && _ersetzt+=("$_f"); done <<< "$LOKAL_GEAENDERT"
        _betroffen="$("$PYTHON" "$STAND_TOOL" tests-zu --ziel "$ZIEL" \
                      --test-ordner "${TEST_ORDNER:-tests/}" "${_ersetzt[@]}" 2>/dev/null || true)"
        if [ -n "$_betroffen" ]; then
            gelb "  Tests des Projekts, die eine ersetzte Datei nennen (Kit-BL-378) —"
            gelb "  vor dem naechsten Lauf fahren, sie pruefen womoeglich die alte Fassung:"
            printf '%s\n' "$_betroffen" | while IFS= read -r f; do echo "    $f"; done
        fi
        unset _ersetzt _betroffen _f
    elif [ "$STAND_LIEGT" -eq 0 ]; then
        gelb "  ! Erstes Update mit Pruefsummenliste: alle Kit-Dateien gesichert unter"
        gelb "    backups/update-$STAND_STEMPEL/ (Kit-BL-270). Ab dem naechsten Update"
        gelb "    nennt es jede Datei einzeln, die im Projekt geaendert wurde."
    fi
    # Mit Liste ist eine Abweichung von der Kit-Fassung nur noch eine aeltere
    # Version — die Aenderungen im Projekt nennt der Block darueber.
    if [ -n "$ABWEICHEND" ] && [ "$STAND_LIEGT" -eq 0 ]; then
        kopf "Ersetzt, obwohl abweichend — bitte gegenlesen"
        for f in $ABWEICHEND; do echo "  ! $f"; done
        gelb "  Diese Dateien wichen von der Kit-Fassung ab. Meist ist das nur"
        gelb "  eine aeltere Version — es kann aber ein LOKALER Fix sein, den"
        gelb "  niemand ans Kit zurueckgemeldet hat. Im Feld ging so ein Fix"
        gelb "  ueber 12,00 USD verloren (BL-12)."
        gelb "  Pruefen mit:  git -C $ZIEL diff -- $ABWEICHEND"
        gelb "  Steckt dort etwas Eigenes drin: ins Kit zurueckspielen, DANN erneut updaten."
    fi
    if [ -n "$FREMDE_TESTS" ]; then
        kopf "Unbekannte Tests in team/tests (unangetastet gelassen)"
        for f in $FREMDE_TESTS; do echo "  · $f"; done
        echo "  Kennt das Kit nicht — entweder vom Projekt ergaenzt (dann ans Kit"
        echo "  melden) oder Rest einer Altversion (dann loeschen)."
    fi

    kopf "Nicht ersetzt (Projektdaten)"
    # team.config.ps1 steht hier aus demselben Grund wie team.config.sh: Sie
    # traegt die Projektwerte (Smoke-Test!) und ist damit Projektdatum, nicht
    # Infrastruktur. Beide werden vom Installer erzeugt, aber nur bei der
    # ERSTINSTALLATION — ein Update ersetzt sie so wenig wie das Ledger.
    # Seit Kit-BL-311 ERGAENZT es .gitignore, Konfiguration und CLAUDE.md um
    # das, was die Kit-Fassung seit dem letzten Update neu hat; die Abschnitte
    # unten nennen jede Ergaenzung.
    for d in team.config.sh team.config.ps1 CLAUDE.md AGENTS.md CHANGELOG.md .budget-ledger .ralph-state \
             .gitignore "${PLAN_ORDNER}"; do
        [ -e "$ZIEL/$d" ] && echo "  · $d"
    done
    echo "  Neues aus der Kit-Fassung tragen die Abschnitte unten nach —"
    echo "  ergaenzt, nie ueberschrieben (Kit-BL-311)."

    # BL-109: .gitignore bleibt unangetastet — aber "unangetastet" darf nicht
    # "ungeprueft" heissen. Bis hierher sah der Update-Pfad die Datei gar nicht
    # an; ein Projekt blieb auf dem Fragmentstand seines Installationstages,
    # waehrend der Installer Erfolg meldete. Gemeldet, nicht ergaenzt.
    kopf ".gitignore gegen die Vorlage (BL-109)"
    # Kit-BL-311: zuerst eintragen, was seit dem letzten Update NEU ist — was
    # danach noch fehlt, stand damals schon da und ist bewusst entfernt.
    basis_werkzeug gitignore --ziel "$ZIEL" --kit "$KIT" || true
    gitignore_abgleich melden

    # BL-136: dieselbe Bauart, dieselbe Begruendung. Ein Projekt ohne diese
    # Regel checkt seine .sh unter Windows mit CRLF aus, und jeder Aufruf
    # endet mit "bad interpreter" — weit weg von der Ursache.
    kopf ".gitattributes gegen die Vorlage (BL-136)"
    gitattributes_abgleich melden

    # BL-133: dieselbe Bauart wie die Zeile darueber — was --update nicht
    # anfasst, muss es trotzdem ANSEHEN. Ein Interpretername, der auf
    # dieser Maschine nicht startet, macht den Kostenpfad tot und die
    # Anzeige leer, ohne je einen Fehler zu melden.
    kopf "Interpreter der Team-Werkzeuge (BL-131/BL-133)"
    python_abgleich || true

    # BL-200: Dieselbe Bauart, eine Ebene hoeher — nicht EIN Wert, sondern
    # die ganze SCHLUESSELMENGE. Ohne diesen Schritt erreicht ein Wert, den
    # die Vorlage neu einfuehrt, eine bestehende Installation nie, und der
    # zugehoerige Fix wird im Feld ab dem Update zum Regress.
    kopf "Werte der Vorlage in der Konfiguration (BL-200)"
    # Kit-BL-311: dieselbe Regel fuer die Schluessel — neu seit dem letzten
    # Update wird mit dem Vorgabewert der Vorlage eingetragen.
    basis_werkzeug konfig --ziel "$ZIEL" --kit "$KIT" || true
    konfig_abgleich || true

    # BL-133: Die Abwahl einer Bahn wirkt bisher nur bei der ERSTinstallation.
    # `bahn_abgewaehlt` laesst den Installer die Dateien der anderen Bahn
    # ueberspringen — was schon daliegt, bleibt liegen. Fuer ein bestehendes
    # zweibahniges Projekt heisst `--nur-pwsh` beim Update also: "ab jetzt
    # nicht mehr aktualisieren", nicht "weg damit". Der Unterschied ist
    # folgenreich: Die Testsuite entscheidet an der ANWESENHEIT der Dateien,
    # welche Bahn sie faehrt (conftest: bahnen_in_der_ablage), und faehrt
    # damit weiter eine Bahn, die der Anwender gerade abgewaehlt hat — mit
    # einer Bibliothek, die von diesem Update an veraltet.
    #
    # Ein pauschales rm loescht trotzdem nichts. Das ist die Lehre aus BL-12:
    # Es hat im Feld einen projekteigenen Test mitgenommen. Seit Welle S55
    # (Kit-BL-526) stellt die Abwahl per Update die Bahn aber wirklich um:
    # Entfernt wird nur, was unveraendert aus dem Kit daliegt (Pruefsumme in
    # team/.kit-stand) und mit --beide-bahnen genau so zurueckkommt, dazu die
    # Konfiguration der Bahn, wenn Git sie sauber fuehrt. Alles andere bleibt
    # und wird genannt, mit dem Befehl daneben.
    if [ -n "$NUR_BAHN" ]; then
        # Gezaehlt wird nur, was das KIT ausliefert (BL-147, dieselbe
        # Ueberlegung wie bei der Erkennung): Ein projekteigenes deploy.ps1
        # gehoert nicht der abgewaehlten Bahn, und ein "git rm" darauf waere
        # ein Rat, der fremde Arbeit loescht.
        RESTE=""
        for f in "$KIT"/bash/entry/*.sh "$KIT"/pwsh/entry/*.ps1 "$KIT"/pwsh/entry/*.cmd; do
            [ -e "$f" ] || continue
            bahn_abgewaehlt "$f" || continue
            [ -f "$ZIEL/$(basename "$f")" ] && RESTE="$RESTE $(basename "$f")"
        done
        for f in "$KIT/bash/lib.sh" "$KIT/bash/redteam.sh" \
                 "$KIT/pwsh/lib.psm1" "$KIT/pwsh/redteam.ps1"; do
            [ -e "$f" ] || continue
            bahn_abgewaehlt "$f" || continue
            [ -f "$ZIEL/team/$(basename "$f")" ] && RESTE="$RESTE team/$(basename "$f")"
        done
        if [ -n "$RESTE" ]; then
            # Kit-BL-526 (Welle S55), der Owner: „Noch besser wäre per Update die Möglichkeit zu haben, auch
            # nachträglich anzupassen, also bash, pwsh oder beides.“
            WEG=""; BLEIBT=""
            UNVERAENDERT="${UNVERAENDERT_VORHER:-}"  # vor dem Neuschreiben von team/.kit-stand erhoben
            for r in $RESTE; do
                # Die Vorlage der Konfiguration liegt unter */entry/; die Konfiguration behandelt der Zweig darunter.
                case "$r" in team.config.sh|team.config.ps1) continue ;; esac
                if grep -Fxq -- "$r" <<< "$UNVERAENDERT"; then
                    rm -f "$ZIEL/$r"; WEG="$WEG $r"
                else
                    BLEIBT="$BLEIBT $r"
                fi
            done
            KONFIG_WEG="team.config.ps1"; [ "$NUR_BAHN" = "pwsh" ] && KONFIG_WEG="team.config.sh"
            if [ -f "$ZIEL/$KONFIG_WEG" ]; then
                if git -C "$ZIEL" ls-files --error-unmatch -- "$KONFIG_WEG" >/dev/null 2>&1 \
                   && git -C "$ZIEL" diff --quiet HEAD -- "$KONFIG_WEG" 2>/dev/null; then
                    rm -f "$ZIEL/$KONFIG_WEG"; WEG="$WEG $KONFIG_WEG"
                else
                    BLEIBT="$BLEIBT $KONFIG_WEG"
                fi
            fi
            kopf "Bahn abgewaehlt: nur noch die ${NUR_BAHN}-Bahn (Kit-BL-526)"
            if [ -n "$WEG" ]; then
                gruen "  ✓ Entfernt, unveraendert aus dem Kit oder sauber in Git (der Commit unten nimmt es mit):"
                for r in $WEG; do echo "    · $r"; done
            fi
            if [ -n "$BLEIBT" ]; then
                gelb "  ! Geblieben, weil geaendert oder nicht sauber in Git (Lehre BL-12):"
                for r in $BLEIBT; do echo "    · $r"; done
                gelb "  Solange sie liegen, faehrt ./team-test die andere Bahn weiter. Entfernen, wenn du sicher bist:"
                gelb "    git -C \"$ZIEL\" rm$(printf ' %s' $BLEIBT)"
            fi
            echo "  Zurueck: bash $KIT/bash/install.sh \"$ZIEL\" --update --beide-bahnen"
        fi
    fi

    # Doku-Dateien tragen Projektanpassungen (gefuellte TODOs, eigene
    # Abschnitte) und werden deshalb NICHT ueberschrieben. Der Mensch muss
    # aber erfahren, dass sich die Kit-Fassung geaendert hat — sonst laufen
    # die REGELN im Projekt der Mechanik hinterher (genau die Haelfte des
    # BL-4-Fehlers).
    # Verglichen wird die MIT DENSELBEN WERTEN gerenderte Kit-Vorlage gegen
    # die installierte Datei — sonst meldet der Abgleich immer eine Abweichung
    # (gefuellte gegen ungefuellte Platzhalter) und wird zur Warnung, die man
    # wegklickt.
    melde_veralteten_regeltext

    kopf "Bitte von Hand abgleichen"
    ABGLEICH=0
    # Die gerenderte Vorlage BLEIBT LIEGEN, wenn es eine Abweichung gibt, und
    # der Hinweis nennt einen Befehl, der sich kopieren laesst. Vorher stand
    # dort `diff <(…)` — ein Platzhalter fuer "die mit deinen Werten gerenderte
    # Vorlage", ohne zu sagen, wie man sie rendert. Der Hinweis verlangte damit
    # genau die Arbeit, die er abnehmen wollte (Bauart BL-44: angekuendigt, aber
    # nicht am wirksamen Ort ausfuehrbar).
    # Ablage im Temp-Bereich, NICHT im Projekt: Eine uncommittete Datei
    # ausserhalb der Whitelist sieht fuer den Read-Only-Guard aus wie ein
    # Regelbruch.
    ABGLEICH_DIR="$(mktemp -d "${TMPDIR:-/tmp}/team-kit-abgleich-XXXXXX")"
    VORSCHLAEGE=0
    for paar in "bootstrap/TEAM.md:TEAM.md" "bootstrap/CLAUDE.md.vorlage:CLAUDE.md"; do
        quelle="$KIT/${paar%%:*}"; ziel="$ZIEL/${paar##*:}"; name="${paar##*:}"
        [ -f "$ziel" ] || continue
        gerendert="$ABGLEICH_DIR/$name"
        cp "$quelle" "$gerendert"
        fuelle_abs "$gerendert"
        # Kit-BL-311: Die CLAUDE.md geht zuerst durch den Dreiwege-Abgleich
        # (Projekt, Kit-Fassung beim letzten Update, Kit-Fassung jetzt). 0:
        # erledigt — eingearbeitet oder nichts Neues. 10: ein Vorschlag liegt
        # in der Ablage; der Vergleich darunter steht trotzdem da, als zweiter
        # Weg zum selben Ziel. Sonst (keine Basis, keine Kit-Geschichte): der
        # Weg darunter allein, wie bisher.
        if [ "$name" = "CLAUDE.md" ]; then
            BASIS_RC=0
            basis_werkzeug claude --ziel "$ZIEL" --kit "$KIT" --neu "$gerendert" \
                --sicherung "$ZIEL/backups/update-$STAND_STEMPEL" \
                --ablage "$ABGLEICH_DIR" --bahn sh || BASIS_RC=$?
            case "$BASIS_RC" in
                0)  rm -f "$gerendert"; continue ;;
                10) VORSCHLAEGE=$((VORSCHLAEGE + 1)) ;;
            esac
        fi
        # BL-137: --strip-trailing-cr, weil der Vergleich sonst am Zeilenende
        # haengenbleibt statt am Inhalt. Die frisch gerenderte Fassung traegt
        # seit diesem Fix LF; eine VOR dem Fix unter Windows installierte
        # traegt CRLF. Ohne die Flagge meldete dieser Abgleich dann JEDE Zeile
        # als abgewichen und stellte den Anwender vor eine Inhaltsaenderung,
        # die keine ist. Ein stiller Fehler, gegen einen lauten Fehlalarm
        # getauscht, ist kein Fortschritt (Bauart BL-14).
        #
        # Die Flagge steht auch im Befehl, den die Meldung zum Nachsehen
        # nennt: Wer dort ein anderes Bild sieht als der Installer, sucht den
        # Fehler an der falschen Stelle.
        if ! diff --strip-trailing-cr -q "$gerendert" "$ziel" >/dev/null 2>&1; then
            zeilen="$(diff --strip-trailing-cr "$gerendert" "$ziel" \
                      | grep -c '^[<>]' || true)"
            echo "  ! $name weicht von der Kit-Fassung ab ($zeilen Zeilen)"
            echo "      diff --strip-trailing-cr -u \"$gerendert\" \"$ziel\""
            ABGLEICH=$((ABGLEICH + 1))
        else
            rm -f "$gerendert"
        fi
    done
    rmdir "$ABGLEICH_DIR" 2>/dev/null || true
    if [ "$ABGLEICH" -eq 0 ] && [ "$VORSCHLAEGE" -eq 0 ]; then
        gruen "  ✓ nichts offen"
    else
        if [ "$ABGLEICH" -gt 0 ]; then
            gelb "  Bei CLAUDE.md ist eine Abweichung normal (Projektanpassungen,"
            gelb "  gefuellte TODOs). Entscheidend ist, ob dir REGELN aus der neuen"
            gelb "  Kit-Fassung fehlen — die Mechanik ist aktualisiert, die Regeln"
            gelb "  im Projekt sind es nicht (das war die Haelfte von BL-4)."
            echo "  Die gerenderte Kit-Fassung liegt unter $ABGLEICH_DIR/ bereit;"
            echo "  sie traegt bereits deine Werte. Behalte deine Projekt-Spezifika"
            echo "  und eigene Regeln, uebernimm den Rest."
        fi
        # BL-196: Die Lebensdauer der Ablage BENENNEN und den Loeschbefehl
        # kopierfertig danebenstellen. Vorher stand hier nur "temporaer —
        # nach dem Abgleich loeschen": ein Verzeichnis, dessen Lebensdauer
        # niemand benennt, wird entweder nie geloescht (gemessen: elf Stueck
        # in %TEMP% nach einem Arbeitstag) oder im falschen Moment, naemlich
        # bevor der Vergleich gefahren ist. Bauart BL-44 — ein Hinweis, der
        # eine Handlung ankuendigt, ohne ihren Rahmen zu nennen.
        echo "  Es ist eine KOPIE zum Nachlesen im Temp-Bereich, kein Teil deines"
        echo "  Projekts. Wenn du fertig verglichen hast, weg damit:"
        echo "      rm -rf \"$ABGLEICH_DIR\""
    fi
    # Kit-BL-311: die Kit-Seite fuer das naechste Update — NACH den Abgleichen,
    # die die alte noch brauchten. Die CLAUDE.md-Basis setzt der Abgleich
    # selbst, und nur, wenn das Projekt die Kit-Fassung aufgenommen hat.
    basis_werkzeug schreiben --ziel "$ZIEL" --kit "$KIT" || true

    kopf "Selbsttest"
    FEHLER=0
    # BL-128: leerer Glob -> bash reicht das Muster durch (Begruendung unten
    # beim Selbsttest der Erstinstallation).
    SH_ANZAHL=0
    for f in "$ZIEL"/*.sh; do
        [ -e "$f" ] || continue
        SH_ANZAHL=$((SH_ANZAHL + 1))
        bash -n "$f" || { rot "  ✗ Syntaxfehler: $(basename "$f")"; FEHLER=1; }
    done
    if [ "$SH_ANZAHL" -eq 0 ]; then
        gruen "  ✓ keine .sh zu pruefen (Bash-Bahn abgewaehlt)"
    elif [ "$FEHLER" -eq 0 ]; then
        gruen "  ✓ Alle Shell-Skripte syntaktisch korrekt"
    fi
    # Der Selbsttest laeuft OHNE die TEAM_*-Variablen, die dieses Skript beim
    # Sourcen der Config geerbt hat. Sonst gilt z. B. TEAM_DOMAENEN des
    # Projekts auch fuer die Fixtures, und jeder Test mit domaene="team"
    # scheitert an einem Projekt, das diese Domaene gar nicht fuehrt.
    # Hier stand, das sei "wie ./team-test.sh beim Anwender". Das galt nur
    # ausserhalb eines Rollenlaufs: Im Rollenlauf erbt ./team-test.sh die
    # Exporte der Config, und die Suite war dort rot (Kit-BL-328). Seither
    # loescht der Harnisch selbst jedes TEAM_* ausser TEAM_PYTHON
    # (team/tests/conftest.py); das unset hier bleibt als zweite Sicherung.
    if [ "$OHNE_SELBSTTEST" -eq 1 ]; then
        gelb "  ! Regressionstests AUF VERLANGEN uebersprungen (--ohne-selbsttest)."
        gelb "    Das ist KEIN gruenes Ergebnis, sondern eine fehlende Probe."
    elif PYTEST_AUFRUF="$(team_pytest)"; then
        # BL-309: dieselbe Regel wie BL-306 bei der Erstinstallation — je Lauf
        # eine EIGENE Datei. Der feste Name war hier stehengeblieben, und wer
        # mehrere Projekte nebeneinander hebt, liess zwei Updates in dieselbe
        # Datei schreiben.
        UPDATE_LOG="$(mktemp "${TMPDIR:-/tmp}/team-update-pytest.XXXXXX")"
        selbsttest_beginnt
        if (cd "$ZIEL" && unset "${!TEAM_@}" && pytest_mitschnitt "$UPDATE_LOG" $PYTEST_AUFRUF); then
            gruen "  ✓ Regressionstests grün ($(grep -oE '[0-9]+ passed' "$UPDATE_LOG" | head -1))"
            rm -f "$UPDATE_LOG"  # Kit-BL-731
        elif [ "$ABGEBROCHEN" -eq 1 ]; then
            rm -f "$UPDATE_LOG"
        else
            rot "  ✗ Regressionstests NICHT grün — Log: $UPDATE_LOG"
            tail -3 "$UPDATE_LOG"
            # BL-261: Wem gehoert der rote Fall? Die Suite prueft in einer
            # INSTALLATION auch den Code des Projekts; ein roter Fall dort
            # liest sich ohne diesen Hinweis wie ein gescheitertes Update.
            gelb "    Die Dateien SIND installiert. Dieser Ausgang bewertet den"
            gelb "    SUITENSTAND, nicht das Update (BL-261)."
            gelb "    In einer Installation prüft die Suite auch DEINEN Code"
            gelb "    (z. B. scripts/). Der Testname steht immer unter"
            gelb "    team/tests/ — welche Datei gemeint ist, sagt die Meldung"
            gelb "    im Log. Liegt sie außerhalb von team/, ist es ein Befund"
            gelb "    an deinem Projekt, und das Update ist davon unberührt."
            FEHLER=1
        fi
        [ "$ABGEBROCHEN" -eq 1 ] || werkbank_selbsttest $PYTEST_AUFRUF
        selbsttest_zu_ende
    else
        gelb "  ! pytest nicht gefunden — Regressionstests übersprungen. Das ist kein grünes Ergebnis."
    fi

    kopf "Update fertig"
    bahnen_satz  # Kit-BL-525
    if werkbank_gewollt; then werkbank_datenbank; fi  # Kit-BL-602
    rot  "  JETZT COMMITTEN — vor dem naechsten Lauf, nicht danach. Genau die Pfade des Updates:"
    commit_vorschlag "chore: T.E.A.M. aktualisiert"
    echo
    if werkbank_gewollt; then
        echo "  Erst committen, dann weiterarbeiten: Mit offenen Dateien hält der nächste Lauf an."
    else
        echo "  Warum das keine Formalie ist: Die neuen Dateien liegen uncommittet in"
        echo "  team/. Der naechste Read-Only-Lauf (Harry/Marv/Axel) sieht sie ausserhalb"
        echo "  seiner Whitelist, wertet sie als Guard-Verletzung und raeumt sie weg —"
        echo "  das Update waere still wieder verschwunden (BL-10)."
    fi
    exit $FEHLER
fi

# ---------------------------------------------------------------- A.1 Vorbedingungen
kopf "A.1 — Vorbedingungen"
if ! git -C "$ZIEL" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    rot "FEHLER: $ZIEL ist kein Git-Repository."
    echo "  Die Rollen committen, rollen zurück und prüfen Commit-Bereiche —"
    echo "  ohne Git funktioniert davon nichts. Zuerst: git -C \"$ZIEL\" init"
    exit 2
fi
# Kit-BL-701 (Welle S99): Ein Rollback einer Rolle traefe sonst das ganze Repository darueber, und der Commit am Ende
# findet das Git-Verzeichnis nicht.
if [ -n "$(git -C "$ZIEL" rev-parse --show-prefix 2>/dev/null)" ]; then
    rot "FEHLER: $ZIEL ist nur ein Ordner in einem anderen Repository: $(git -C "$ZIEL" rev-parse --show-toplevel)"
    echo "  Das T.E.A.M. braucht ein eigenes. Zuerst: git -C \"$ZIEL\" init"
    exit 2
fi
gruen "  ✓ Git-Repository"

# Das local kit braucht weder die Claude-CLI noch eine Anmeldung (Kit-BL-701).
if [ "$LOKAL" -eq 1 ]; then
    :
elif [ "$CLAUDE_GEFUNDEN" -eq 1 ]; then
    gruen "  ✓ Claude-CLI: $("$CLAUDE_BIN" --version 2>/dev/null | sed -n 1p)"
else
    gelb "  ! Claude-CLI nicht gefunden — die Dateien werden trotzdem installiert,"
    gelb "    aber kein Loop kann laufen, bis 'claude' im PATH ist."
fi

if [ "$LOKAL" -eq 1 ]; then
    :
elif [ -f "$HOME/.config/claude-team/api-key" ] || [ -f "$HOME/.config/claude-team/auth-mode" ]; then
    gruen "  ✓ Auth-Konfiguration unter ~/.config/claude-team/"
else
    gelb "  ! Keine Auth-Konfiguration gefunden. Vor dem ersten Lauf:"
    gelb "    bash $KIT/bash/scripts/team-auth-setup.sh"
    gelb "    (oder gleich die ganze Maschine: bash $KIT/bash/kit-einrichten.sh)"
fi

BESTEHENDER_LOOP=""
for f in ralph.sh team-lib.sh vollautomatik.sh; do
    [ -e "$ZIEL/$f" ] && BESTEHENDER_LOOP="$BESTEHENDER_LOOP $f"
done
if [ -n "$BESTEHENDER_LOOP" ] && [ "$FORCE" -eq 0 ]; then
    gelb "  ! Vorhandene Team-Dateien:$BESTEHENDER_LOOP"
    gelb "    Sie bleiben unangetastet (--force überschreibt)."
fi

# ---------------------------------------------------------------- Aufnahme-Interview
frage() {  # frage <variable> <text> <default>
    local var="$1" text="$2" vorgabe="$3" eingabe=""
    local env_name="TEAM_INIT_${var}"
    if [ -n "${!env_name:-}" ]; then printf -v "$var" '%s' "${!env_name}"; return; fi
    if [ "$INTERAKTIV" -eq 0 ]; then printf -v "$var" '%s' "$vorgabe"; return; fi
    # Kit-BL-531 (Welle S56): Mit --lokal fragt der Installer nur, was der Mensch entscheidet. Was im local kit immer
    # Enter bekommt, nimmt er mit der Vorgabe, ohne zu fragen (der Owner: „Das ist mir viel zu verbos.“).
    if [ "$LOKAL" -eq 1 ] && [[ " $LOKAL_STILL " == *" $var "* ]]; then printf -v "$var" '%s' "$vorgabe"; return; fi
    if [ -n "$vorgabe" ]; then read -r -p "  $text [$vorgabe]: " eingabe || true
    else                     read -r -p "  $text: " eingabe || true; fi
    printf -v "$var" '%s' "${eingabe:-$vorgabe}"
}

# erklaerung: Vorspann zu einer Frage. Leerzeile davor, damit Frage und
# Erklaerung im Terminal nicht zu einer Wand verschwimmen — wer die Frage nicht
# findet, liest die Erklaerung nicht (BL-53).
erklaerung() {  # erklaerung <zeile>...
    [ "$INTERAKTIV" -eq 1 ] || return 0
    [ "$LOKAL" -eq 1 ] && return 0  # Kit-BL-531: im local kit nur die kurzen Erklaerungen (lokal_erklaerung)
    echo
    local zeile
    for zeile in "$@"; do echo "  $zeile"; done
}

# kandidaten_ausserhalb: was neben dem Produktivcode-Ordner in der Wurzel liegt
# und nach Code aussieht. Eine Liste zum Abschreiben schlaegt jede Erklaerung —
# die BL-52-Frage wird sonst verneint, weil dem Anwender im Moment der Frage
# nicht einfaellt, was er hat.
kandidaten_ausserhalb() {
    local eintrag name ausgabe="" n=0
    for eintrag in "$ZIEL"/*; do
        [ -e "$eintrag" ] || continue
        name="$(basename "$eintrag")"
        case "$name" in
            "${PRODUKTIVCODE%/}"|"${TEST_ORDNER%/}"|"${PLAN_ORDNER%/}") continue ;;
            team|node_modules|__pycache__|venv|.venv|dist|build|target) continue ;;
            docs|doku|data|assets|static|media|raw|clippings|Clippings|notizen|.*) continue ;;
            ralph.sh|frank.sh|harry.sh|marv.sh|axel.sh|install.sh)      continue ;;
            vollautomatik.sh|halbautomatik.sh|team-*.sh|team.config.sh) continue ;;
            fixphase.sh|fixphase.ps1|fixphase.cmd)                      continue ;;
            architekt.sh|architekt.ps1|architekt.cmd)                   continue ;;
            ralph.ps1|frank.ps1|harry.ps1|marv.ps1|axel.ps1)            continue ;;
            vollautomatik.ps1|halbautomatik.ps1|team-*.ps1|team.config.ps1) continue ;;
            ralph.cmd|frank.cmd|harry.cmd|marv.cmd|axel.cmd|team-*.cmd) continue ;;
            vollautomatik.cmd|halbautomatik.cmd)                        continue ;;
            test_*|*_test.*|*.md|*.txt|*.json|*.toml|*.yaml|*.yml)      continue ;;
            *.cfg|*.ini|*.lock|LICENSE*|Makefile)                       continue ;;
        esac
        [ -d "$eintrag" ] && name="$name/"
        n=$((n + 1))
        [ "$n" -le 10 ] && ausgabe="$ausgabe $name"
    done
    [ "$n" -gt 10 ] && ausgabe="$ausgabe …"
    printf '%s' "${ausgabe# }"
}

# wurzel_ordner: die Ordner, die im Zielprojekt schon existieren. Abschreibhilfe
# fuer den Fall, dass der eingegebene Name ein Tippfehler ist (BL-121). Dieselbe
# Erwaegung wie bei kandidaten_ausserhalb(): Eine Liste zum Abschreiben schlaegt
# jede Erklaerung.
wurzel_ordner() {
    local eintrag name ausgabe="" n=0
    for eintrag in "$ZIEL"/*/; do
        [ -d "$eintrag" ] || continue
        name="$(basename "$eintrag")"
        case "$name" in
            team|node_modules|__pycache__|venv|.venv|dist|build|target|.*) continue ;;
        esac
        n=$((n + 1))
        [ "$n" -le 12 ] && ausgabe="$ausgabe ${name}/"
    done
    [ "$n" -gt 12 ] && ausgabe="$ausgabe …"
    printf '%s' "${ausgabe# }"
}

# produktivcode_anlegen: legt den Ordner an und sichert ihn gegen den naechsten
# Commit ab. Ein LEERER Ordner ist fuer Git nicht vorhanden — und der Schritt
# direkt nach der Installation heisst "Committen, VOR dem ersten Guard-Lauf".
# Ohne Platzhalter waere der Ordner nach dem naechsten Klon wieder weg und der
# Fehler von vorn da. Dieselbe Loesung wie bei ermittlungsakten/ (BL-121).
produktivcode_anlegen() {
    mkdir -p "$ZIEL/${PRODUKTIVCODE%/}"
    if [ -z "$(ls -A "$ZIEL/${PRODUKTIVCODE%/}" 2>/dev/null)" ]; then
        : > "$ZIEL/${PRODUKTIVCODE%/}/.gitkeep"
        return 0
    fi
    return 1
}

# produktivcode_sichern: Guard-Grenze, Pruefumfang und die Briefings der drei
# Read-Only-Rollen zeigen ab hier auf ${PRODUKTIVCODE}. Ein Name, den es nicht
# gibt, ist deshalb kein Schoenheitsfehler: Das Red Team prueft dann einen
# leeren Suchraum, und der erste Bericht meldet "sauber" ueber nichts. Vorher
# wurde der Name nur eingesetzt, nie geprueft und nie angelegt (BL-121).
#
# Im BESTAND ist ein nicht vorhandener Ordner eher ein Tippfehler als ein neues
# Projekt. Deshalb wird nicht wortlos angelegt, sondern erst gezeigt, was da
# ist — und angelegt wird trotzdem, wenn der Name so gewollt war.
produktivcode_sichern() {
    local vorhandene neu
    while :; do
        if [ -d "$ZIEL/${PRODUKTIVCODE%/}" ]; then
            gruen "  ✓ Produktivcode-Ordner ${PRODUKTIVCODE} ist vorhanden."
            return 0
        fi
        if [ "$INTERAKTIV" -eq 0 ] || [ "$LOKAL" -eq 1 ]; then  # Kit-BL-531: das local kit legt ihn ohne Frage an
            if produktivcode_anlegen; then
                gelb "  ! ${PRODUKTIVCODE} gab es nicht — angelegt, mit .gitkeep."
            else
                gelb "  ! ${PRODUKTIVCODE} gab es nicht — angelegt."
            fi
            [ "$INTERAKTIV" -eq 0 ] && gelb "    Nicht-interaktiv: ohne Rueckfrage, aber nicht ohne Ansage."
            return 0
        fi
        gelb "  ! Den Ordner '${PRODUKTIVCODE}' gibt es in diesem Projekt nicht."
        vorhandene="$(wurzel_ordner)"
        if [ -n "$vorhandene" ]; then
            echo "    Hier liegen: $vorhandene"
            echo "    Ist der gesuchte dabei, tipp ihn ab — ein Tippfehler faellt sonst"
            echo "    erst auf, wenn das Red Team "sauber" ueber einen leeren Ordner meldet."
        else
            echo "    Das Projekt ist noch leer. Bei einem neuen Projekt ist das der Normalfall."
        fi
        read -r -p "    Enter = '${PRODUKTIVCODE}' anlegen, oder anderen Namen eingeben: " neu || true
        if [ -z "$neu" ]; then
            if produktivcode_anlegen; then
                gruen "  ✓ ${PRODUKTIVCODE} angelegt — mit .gitkeep, sonst faellt der leere"
                gruen "    Ordner bei dem Commit weg, den der naechste Schritt verlangt."
            else
                gruen "  ✓ ${PRODUKTIVCODE} angelegt."
            fi
            return 0
        fi
        PRODUKTIVCODE="${neu%/}/"
    done
}

# Kit-BL-531 (Welle S56): die Fragen, die das local kit ohne Rueckfrage mit ihrer Vorgabe beantwortet
LOKAL_STILL="PROJEKT PRODUKTIVCODE TEST_ORDNER PLAN_ORDNER WEITERER_CODE SMOKE_TEST DOMAENEN COMMIT_MODUS"
ZWECK="${ZWECK:-}"; SPRACHE="${SPRACHE:-python}"
lokal_erklaerung() {  # lokal_erklaerung <zeile>... — die kurze Erklaerung einer Frage des local kit
    [ "$INTERAKTIV" -eq 1 ] || return 0
    echo
    local zeile
    for zeile in "$@"; do echo "  $zeile"; done
}
if [ "$LOKAL" -eq 1 ] && [ "$INTERAKTIV" -eq 1 ]; then
    kopf "Aufnahme-Interview — vier Fragen (local kit)"
    echo "  Enter nimmt den Vorschlag in [Klammern]. Fest stehen im local kit: src/, tests/,"
    echo "  plans/ und der Prüfbefehl $PYTHON -m pytest -q tests. Alles lässt sich später"
    echo "  in team.config.sh und AGENTS.md ändern."
else
kopf "Aufnahme-Interview — neun Fragen"
fi
if [ "$INTERAKTIV" -eq 1 ] && [ "$LOKAL" -eq 0 ]; then
    echo "  Hinter jeder Frage steht in [Klammern] eine Vorgabe. Enter nimmt sie an."
    echo "  Nichts davon ist endgültig: Alle Antworten landen in team.config.sh"
    echo "  und lassen sich dort jederzeit ändern."
fi
erklaerung "Unter welchem Namen soll das Projekt in Berichten und in der" \
           "Kostenabrechnung auftauchen?"
frage PROJEKT "Projektname" "$(basename "$ZIEL")"

erklaerung "In welchem Ordner liegt dein Programmcode?" \
           "Harry, Marv und Axel — die drei prüfenden Rollen — lesen ihn und" \
           "suchen dort Fehler. Ändern dürfen sie ihn nie; das macht allein" \
           "Frank, der Reparateur. Ein Wächter setzt das durch: Fasst eine der" \
           "drei den Ordner doch an, wird die Änderung automatisch zurückgenommen."
frage PRODUKTIVCODE "Ordner mit dem Programmcode" "src/"
PRODUKTIVCODE="${PRODUKTIVCODE%/}/"
produktivcode_sichern

erklaerung "Wohin dürfen die prüfenden Rollen Testdateien schreiben?" \
           "Findet Harry einen Fehler, legt er hier den Test ab, der ihn zeigt." \
           "Das ist einer von zwei Ordnern, in denen die drei schreiben UND" \
           "löschen dürfen — der Wächter greift hier nicht. Dein eigener" \
           "Testbefehl bleibt davon unberührt." \
           "Liegen dort schon eigene Tests, fragt der Installer gleich noch einmal."
frage TEST_ORDNER "Ordner für Tests" "tests/"
TEST_ORDNER="${TEST_ORDNER%/}/"

erklaerung "Wohin schreiben die Rollen ihre Pläne, Berichte und Fundlisten?" \
           "Der zweite Ordner mit Schreib- und Löschrecht. Am saubersten ist ein" \
           "eigener, leerer Ordner (z. B. team-plans/): Dann kommen die Rollen" \
           "mit deinen vorhandenen Dokumenten gar nicht erst in Berührung."
frage PLAN_ORDNER "Ordner für Pläne und Berichte" "plans/"
PLAN_ORDNER="${PLAN_ORDNER%/}/"

HINWEIS=("Liegt weiterer Programmcode AUSSERHALB von ${PRODUKTIVCODE}?" \
         "Gemeint ist Code, der beim Benutzen wirklich läuft: der Startpunkt in" \
         "der Wurzel (main.py), Build- und Deploy-Skripte (bin/, deploy/)." \
         "Was hier nicht steht, sieht sich nie jemand an — der Bericht meldet" \
         "dann \"sauber\" und meint bloß \"${PRODUKTIVCODE} ist sauber\"." \
         "NICHT eintragen: ${TEST_ORDNER} und ${PLAN_ORDNER}. Die hast du gerade" \
         "als Schreibordner vergeben, beides zugleich geht nicht." \
         "Neues Projekt oder alles unter ${PRODUKTIVCODE}: einfach Enter.")
KANDIDATEN="$(kandidaten_ausserhalb)"
[ -n "$KANDIDATEN" ] && HINWEIS+=("" "Neben ${PRODUKTIVCODE} liegt hier: ${KANDIDATEN}" \
                                     "Übernimm davon, was echter Programmcode ist.")
erklaerung "${HINWEIS[@]}"
frage WEITERER_CODE "Weiterer Code, mit Leerzeichen getrennt (leer = keiner)" ""

erklaerung "Gibt es EINEN Befehl, der zeigt, ob das Projekt noch heil ist?" \
           "Beispiele: 'pytest -q', 'npm test', 'python3 -c \"import src\"'." \
           "Die Rollen rufen ihn nach jeder Änderung auf. Schlägt er fehl, wird" \
           "die Änderung zurückgenommen — er ist das Sicherheitsnetz des Teams." \
           "Kennst du keinen: leer lassen. Dann ist es die erste Aufgabe des" \
           "Teams, einen zu bauen, und bis dahin sagt jede Rolle offen, dass sie" \
           "ohne Netz arbeitet."
SMOKE_VORGABE=""
# Kit-BL-531: Im local kit laufen die Tests immer mit pytest, im Ordner der Tests.
[ "$LOKAL" -eq 1 ] && [ "$INTERAKTIV" -eq 1 ] && SMOKE_VORGABE="$PYTHON -m pytest -q ${TEST_ORDNER%/}"
frage SMOKE_TEST "Prüfbefehl (leer = gibt es noch nicht)" "$SMOKE_VORGABE"
pruefbefehl_klaeren

erklaerung "Womit ist das Projekt gebaut? Eine Zeile, die den Rollen sagt," \
           "worauf sie sich einstellen müssen. Reine Beschreibung, nichts wird" \
           "davon ausgeführt." \
           "Beispiel: \"python3 tkinter sqlite\" oder \"TypeScript React Vite\"."
TECH_VORGABE="TODO: in $REGELN nachtragen"
if [ "$LOKAL" -eq 1 ] && [ "$INTERAKTIV" -eq 1 ]; then
    lokal_erklaerung "1. Wofür gibt es das Projekt? Ein Satz, wie du es jemandem erklären würdest." \
        "   Beispiel: Ein Python-Programm mit sqlite-Datenbank und HTML/CSS/JS als Bedienoberfläche im Browser."
    frage ZWECK "Zweck" ""
    lokal_erklaerung "2. In welcher Sprache schreibt das Team dein Programm: python, bash, js, php, flutter oder powershell?" \
        "   js heisst: eine Seite im Browser mit HTML, CSS und JavaScript, ohne Pakete; Node.js 20 muss da sein." \
        "   php heisst: Seiten, die PHP auf dem Server baut, mit einer Datenbank in MariaDB; PHP und MariaDB muessen da sein." \
        "   flutter heisst: eine App in Dart fuer das Handy (Android) und den Browser; Flutter muss da sein." \
        "   powershell heisst: ein Programm fuer das Terminal, vor allem unter Windows; PowerShell 7 muss da sein."
    frage SPRACHE "Sprache" "python"
    sprache_klaeren  # js, php, flutter, pwsh, python oder bash
    if [ "$SPRACHE" = "bash" ]; then TECH_VORGABE="Bash 5 unter ${PRODUKTIVCODE}, Tests mit pytest"
    elif [ "$SPRACHE" = "js" ]; then
        TECH_VORGABE="JavaScript als ES-Module unter ${PRODUKTIVCODE}, dazu index.html und style.css, Tests mit pytest über die Brücke zu Node"
    elif [ "$SPRACHE" = "php" ]; then
        TECH_VORGABE="PHP 8.4 unter ${PRODUKTIVCODE}, Seiten auf dem Server, Datenbank MariaDB über PDO, Tests mit pytest über die Brücke zu PHP"
    elif [ "$SPRACHE" = "flutter" ]; then
        TECH_VORGABE="Dart mit Flutter unter ${PRODUKTIVCODE}, eine App für Android und den Browser, Tests mit pytest über die Brücke zu Flutter"
    elif [ "$SPRACHE" = "pwsh" ]; then  # Welle S113 (Kit-BL-387)
        TECH_VORGABE="PowerShell 7 unter ${PRODUKTIVCODE}, ein Programm im Terminal, Tests mit pytest über die Brücke zu PowerShell"
    else TECH_VORGABE="Python 3 unter ${PRODUKTIVCODE}, Tests mit pytest"; fi
    lokal_erklaerung "3. Womit ist es gebaut? Ein Satz: Sprache, Ort des Codes, Bausteine, Tests. Beispiele:" \
        "   Python 3 unter src/, Datenbank mit sqlite3, Tests mit pytest" \
        "   Bash 5 unter src/, ruft git und sed auf, Tests mit pytest" \
        "   JavaScript unter src/, eine Seite mit HTML und CSS im Browser, Tests mit pytest" \
        "   Dart mit Flutter unter src/, eine App für Android, Tests mit pytest" \
        "   PowerShell 7 unter src/, ruft git auf, Tests mit pytest"
elif [ "$LOKAL" -eq 1 ]; then
    frage ZWECK "Zweck" ""
    frage SPRACHE "Sprache" "python"
    sprache_klaeren
fi
frage TECH_STACK "Technik in einer Zeile" "$TECH_VORGABE"
if [ "$LOKAL" -eq 1 ]; then
    DEPLOY_VORGABE="TODO: in $REGELN nachtragen"
    if [ "$INTERAKTIV" -eq 1 ]; then
        DEPLOY_VORGABE="Keine: läuft aus dem Ordner im Terminal, nur CLI."
        if [ "$SPRACHE" = "js" ]; then  # Welle S75a: ein Modul braucht einen Server, file:// laedt es nicht
            DEPLOY_VORGABE="Keine: die Seite läuft aus dem Ordner im Browser, gestartet mit $PYTHON -m http.server -d ${PRODUKTIVCODE%/} 8000."
        elif [ "$SPRACHE" = "php" ]; then  # Welle S84a (Kit-BL-582): der eingebaute Server von PHP
            DEPLOY_VORGABE="Keine: die Seiten laufen aus dem Ordner im Browser, gestartet mit php -S localhost:8000 -t ${PRODUKTIVCODE%/}; die Datenbank in MariaDB."
        elif [ "$SPRACHE" = "flutter" ]; then  # Welle S92 (Kit-BL-396)
            DEPLOY_VORGABE="Keine: die App läuft aus dem Ordner, im Browser oder auf dem virtuellen Handy, gestartet mit $PYTHON team/werkbank/werkbank.py app."
        fi
        lokal_erklaerung "4. Wie kommt das Programm zu seinen Nutzern? Beispiele:" \
            "   Als Paket über pip; die Version steht im CHANGELOG." \
            "   Als Release auf GitHub mit Archiv; die Version steht im CHANGELOG." \
            "   Startest du es nur selbst im Ordner: Enter."
    fi
    frage DEPLOY "Auslieferung" "$DEPLOY_VORGABE"
fi

erklaerung "Auf welches Konto sollen die Kosten gebucht werden?" \
           "EIN Konto ist fast immer richtig: Dann landet jeder Lauf auf" \
           "'produkt' und du musst nie überlegen, wohin er gehört." \
           "Mehrere Konten nur, wenn du die Ausgaben wirklich getrennt sehen" \
           "willst. Der Preis: Beim Abrechnen nach jedem Lauf musst du dich für" \
           "GENAU EIN Konto entscheiden — auch wenn der Lauf mehrere Bereiche" \
           "berührt hat."
frage DOMAENEN "Kostenkonten, mit Leerzeichen getrennt" "produkt"

erklaerung "Der Architekt plant im Gespräch mit dir die nächste Runde und legt" \
           "den Plan in ${PLAN_ORDNER} ab. Soll er ihn selbst ins Git eintragen (j)," \
           "oder dir die fertigen Befehle zum Kopieren geben (n)?"
frage COMMIT_MODUS "Architekt committet selbst? (j/n)" "n"

# --- BL-169: paketgebundener Stack gegen die Auslieferungswerte ---------------
# Die Vorgabewerte `src/` + `tests/` tragen, solange der Testlaeufer die
# Dateien am PFAD findet (pytest). Sie tragen NICHT, sobald er sie am PAKET
# findet: Dart/Flutter sammelt ausschliesslich innerhalb des Pakets und
# ausschliesslich unterhalb von `test/`; liegt das Paket unter `src/`, liegt
# der vom Kit vorgesehene Testordner AUSSERHALB davon. Dieselbe Bauart bei
# Cargo, Go und Gradle.
#
# Der Schaden ist stumm und deshalb teuer: Franks regelkonform abgelegter
# Reproducer wird nie ausgefuehrt, der Smoke-Test bleibt gruen, das Beutebuch
# zeigt einen Fund mit Reproducer — geprueft wird nichts. Getroffen wird
# ausschliesslich der ERSTLAUF; hat ein Projekt seine Ordner einmal richtig
# gesetzt, ist der Default fuer immer unsichtbar.
#
# GEMELDET, NICHT REPARIERT — dieselbe Entscheidung wie in BL-200: Der Stack
# steht als freie Prosa da ("Flutter Dart sqlite"), und ein Installer, der
# daraus stillschweigend Ordner umschreibt, raet. Wer die Vorgabe bewusst
# behalten will, darf das; er weiss dann nur, was es kostet.
stack_klein="$(printf '%s' "$TECH_STACK" | tr '[:upper:]' '[:lower:]')"
# Welle S92 (Kit-BL-396): Im local kit sind die Tests einer App in Flutter pytest unter tests/, und lib zeigt auf src/.
if [ "$LOKAL" -eq 1 ] && [ "${SPRACHE:-}" = "flutter" ]; then stack_klein=""; fi
STACK_TREFFER=""; STACK_PROD=""; STACK_TEST=""; STACK_MUSTER=""
case "$stack_klein" in
    *dart*|*flutter*) STACK_TREFFER="Dart/Flutter"; STACK_PROD="lib/"; STACK_TEST="test/"; STACK_MUSTER="<stichwort>_test.dart" ;;
    *cargo*|*rust*)   STACK_TREFFER="Cargo/Rust";   STACK_PROD="src/";  STACK_TEST="tests/"; STACK_MUSTER="<stichwort>.rs" ;;
    *golang*|*" go "*|"go "*|*" go")
                      STACK_TREFFER="Go";           STACK_PROD="./";    STACK_TEST="(Paketverzeichnis)"; STACK_MUSTER="<stichwort>_test.go" ;;
    *gradle*|*kotlin*|*maven*)
                      STACK_TREFFER="JVM/Gradle";   STACK_PROD="src/main/"; STACK_TEST="src/test/"; STACK_MUSTER="<Stichwort>Test.java" ;;
esac
if [ -n "$STACK_TREFFER" ] && { [ "$TEST_ORDNER" = "tests/" ] || [ "$TEST_ORDNER" = "tests" ]; } \
   && [ "$STACK_TEST" != "tests/" ]; then
    echo
    gelb "  ! $STACK_TREFFER erkannt, aber der Testordner steht auf \"$TEST_ORDNER\"."
    gelb "    Dieser Läufer sucht seine Tests nicht am PFAD, sondern am PAKET —"
    gelb "    er wird \"$TEST_ORDNER\" nie lesen. Üblich sind hier:"
    gelb "        Programmcode: $STACK_PROD     Tests: $STACK_TEST"
    gelb "        Reproducer-Dateiname: $STACK_MUSTER"
    gelb "    Bleibt es so, wird Franks Reproducer NIE ausgeführt: Der Smoke-Test"
    gelb "    bleibt grün, das Beutebuch zeigt einen Fund mit Reproducer, geprüft"
    gelb "    wird nichts. Das fällt nur beim Erstlauf auf (Kit-BL-169)."
    gelb "    Geändert wird hier nichts — trag die Werte bei Bedarf selbst nach:"
    gelb "        TEAM_PRODUKTIVCODE / TEAM_TEST_ORDNER in team.config.*"
fi

# Kollision Pruefumfang/Schreibzone: Derselbe Ordner kann nicht beides sein.
# Stand er in beiden Antworten, sagte der Rollen-Prompt in EINEM Absatz "tabu"
# und "schreib hierhin" — beobachtet an Feld C, wo tests/ in beiden
# stand und Harrys Reproducer-Auftrag damit widerspruechlich war. Wer seinen
# Testbestand schuetzen will, ist bei BL-51 richtig, nicht beim Pruefumfang.
if [ -n "$WEITERER_CODE" ]; then
    BEREINIGT=""; ENTFERNT=""
    for eintrag in $WEITERER_CODE; do
        case "${eintrag%/}/" in
            "$TEST_ORDNER"|"$PLAN_ORDNER") ENTFERNT="$ENTFERNT $eintrag" ;;
            *)                             BEREINIGT="$BEREINIGT $eintrag" ;;
        esac
    done
    if [ -n "$ENTFERNT" ]; then
        echo
        gelb "  ! Wieder aus dem Prüfumfang genommen:$ENTFERNT"
        gelb "    Das hast du eben schon als Schreibordner der Rollen vergeben."
        gelb "    Beides zugleich ginge nicht: Ihr Auftrag würde \"nicht anfassen\""
        gelb "    und \"hier ablegen\" im selben Absatz sagen. Um vorhandene Dateien"
        gelb "    darin kümmert sich der nächste Schritt."
        WEITERER_CODE="${BEREINIGT# }"
    fi
fi

# ---------------------------------------------------------------- BL-51
# Test- und Plan-Ordner sind die Schreibzone der drei Read-Only-Rollen: Die
# Guard-Whitelist ist POSITIV, dort schlaegt er nicht an. In einem neuen
# Projekt ist das folgenlos (die Ordner entstehen erst). In einer gewachsenen
# Codebasis ist "plans/" oder "docs/" typischerweise belegt — und Harry, Marv
# und Axel bekommen stillschweigend Schreib- und Loeschrecht auf
# Bestandsdokumente. Beobachtet an Feld C: zehn fachliche Dokumente
# in plans/, darunter die Architektur- und die Refactoring-Planung.
#
# Gewarnt wird, nicht verboten: Ein bewusst geteilter Ordner kann legitim sein.
# Wer den Vorschlag annimmt, bekommt die Mechanik (eigener leerer Ordner); wer
# ihn ablehnt, bekommt den Bestand in team.config.sh vermerkt und damit in die
# Rollen-Prompts.
bestand_eintraege() {  # bestand_eintraege <ordner> — bis zu 12 Namen, sonst mit … gekuerzt
    local d="$ZIEL/${1%/}" n=0 ausgabe=""
    [ -d "$d" ] || return 0
    for eintrag in "$d"/* "$d"/.[!.]*; do
        [ -e "$eintrag" ] || continue
        # Kit-BL-386: Was Python und Betriebssystem von selbst anlegen, gehört niemandem. Was Git sonst ignoriert,
        # zählt weiter: Gerade das könnte Git nicht zurückholen.
        case "${eintrag##*/}" in
            __pycache__|.pytest_cache|.ruff_cache|.mypy_cache|.gitkeep|.DS_Store|Thumbs.db) continue ;;
        esac
        n=$((n + 1))
        [ "$n" -le 12 ] && ausgabe="$ausgabe $(basename "$eintrag")"
    done
    [ "$n" -gt 12 ] && ausgabe="$ausgabe …"
    printf '%s' "${ausgabe# }"
}

bestand_pruefen() {  # bestand_pruefen <ORDNER-VARIABLE> <text> <rollen>
    local var="$1" text="$2" rollen="$3" eintraege neu
    while :; do
        eintraege="$(bestand_eintraege "${!var}")"
        [ -n "$eintraege" ] || break
        gelb "  ! Der $text '${!var}' ist nicht leer:"
        for e in $eintraege; do echo "      · $e"; done
        gelb "    Hier dürfen $rollen schreiben und löschen. Der Wächter, der sie"
        gelb "    von deinem Code fernhält, greift in diesem Ordner NICHT (BL-51)."
        gelb "    Deine Dateien verschwinden nicht einfach: Der Installer merkt sie"
        gelb "    sich und nennt sie den Rollen ausdrücklich als fremdes Eigentum."
        gelb "    Das ist aber eine Auflage an die KI, keine Sperre. Wirklich sicher"
        gelb "    ist nur ein eigener, leerer Ordner — z. B. team-${!var}"
        if [ "$INTERAKTIV" -eq 0 ]; then
            gelb "    Nicht-interaktiv: Ordner bleibt. Der Bestand wird in"
            gelb "    team.config.sh vermerkt und den Rollen als fremdes Eigentum genannt."
            break
        fi
        read -r -p "    Anderen, leeren Ordner nehmen? (Name, Enter = '${!var}' behalten): " neu || true
        [ -n "$neu" ] || break
        printf -v "$var" '%s' "${neu%/}/"
    done
    printf -v "${var}_BESTAND" '%s' "$(bestand_eintraege "${!var}")"
}

kopf "Liegt in den Schreibordnern der Rollen schon etwas? (BL-51)"
bestand_pruefen PLAN_ORDNER "Plan-Ordner" "Harry, Marv und Axel"
bestand_pruefen TEST_ORDNER "Test-Ordner" "Harry und Marv"
if [ -z "$PLAN_ORDNER_BESTAND" ] && [ -z "$TEST_ORDNER_BESTAND" ]; then
    gruen "  ✓ beide Ordner leer oder neu — nichts fremdes in der Schreibzone"
fi

[ "$LOKAL" -eq 1 ] || DEPLOY="TODO: in $REGELN nachtragen"  # Kit-BL-531: mit --lokal aus dem Interview
DEPLOY_AUSNAHMEN="keine"
case "${COMMIT_MODUS,,}" in
    j|ja|y|yes) COMMIT_ENTSCHEID="Ich committe Plan-/Doku-Änderungen selbst (docs(plan): …)." ;;
    *)          COMMIT_ENTSCHEID="Ich committe NICHT selbst — ich liefere die fertigen Commit-Befehle zum Kopieren, der Stakeholder führt sie aus." ;;
esac

# ---------------------------------------------------------------- Kopieren
kopf "A.2 — Dateien installieren"
GESCHRIEBEN=0; UEBERSPRUNGEN=0

kopiere() {  # kopiere <quelle> <ziel-relativ> [modus]
    local quelle="$1" rel="$2" modus="${3:-644}" ziel="$ZIEL/$2"
    mkdir -p "$(dirname "$ziel")"
    if [ -e "$ziel" ] && [ "$FORCE" -eq 0 ]; then
        UEBERSPRUNGEN=$((UEBERSPRUNGEN + 1)); return
    fi
    cp "$quelle" "$ziel"; chmod "$modus" "$ziel"
    GESCHRIEBEN=$((GESCHRIEBEN + 1))
}

schreibe() {  # schreibe <ziel-relativ> <inhalt>
    local ziel="$ZIEL/$1"
    mkdir -p "$(dirname "$ziel")"
    if [ -e "$ziel" ] && [ "$FORCE" -eq 0 ]; then
        UEBERSPRUNGEN=$((UEBERSPRUNGEN + 1)); return
    fi
    printf '%s' "$2" > "$ziel"
    GESCHRIEBEN=$((GESCHRIEBEN + 1))
}

# Platzhalter in einer Datei ersetzen
fuelle() {
    local datei="$ZIEL/$1"
    [ -f "$datei" ] || return 0
    "$PYTHON" - "$datei" "$PROJEKT" "$PRODUKTIVCODE" "$TEST_ORDNER" "$PLAN_ORDNER" \
                       "$SMOKE_TEST" "$TECH_STACK" "$DEPLOY" "$DEPLOY_AUSNAHMEN" \
                       "$DOMAENEN" "$COMMIT_ENTSCHEID" "$WEITERER_CODE" \
                       "$TEST_ORDNER_BESTAND" "$PLAN_ORDNER_BESTAND" "$PYTHON" \
                       "$BAHN_RUF" "$BAHN_ENDUNG" "$BAHN_KONFIG" \
                       "$BAHN_LIB" "$BAHN_REDTEAM" "$KIT" "$CLAUDE_BIN" <<'PY'
import sys, pathlib
(d, projekt, prod, test, plan, smoke, stack, deploy, ausn,
 domaenen, commit, weiterer, test_bestand, plan_bestand,
 python_name, bahn_ruf, bahn_endung, bahn_konfig,
 bahn_lib, bahn_redteam, kit_pfad, claude_bin) = sys.argv[1:23]
def einzeltest_vorschlag(kit, befehl):
    """BL-351: TEAM_EINZELTEST aus dem Smoke-Test (gegenprobe.py) oder ''."""
    try:
        sys.path.insert(0, str(pathlib.Path(kit) / "geteilt" / "tools"))
        from gegenprobe import vorschlag
        return vorschlag(befehl)
    except Exception:
        return ""
# BL-113: utf-8-sig liest ein vorhandenes BOM weg, statt es als ﻿ mitten
# in den Text zu nehmen. Ob beim Schreiben wieder eines hinkommt, entscheidet
# unten allein die Endung — nicht der Zufall, was in der Vorlage stand.
p = pathlib.Path(d); t = p.read_text(encoding="utf-8-sig")
for a, b in [("{{PROJEKTNAME}}", projekt), ("{{PRODUKTIVCODE}}", prod),
             ("{{TEST_ORDNER}}", test), ("{{PLAN_ORDNER}}", plan.rstrip("/")),
             ("{{BEUTEBUCH}}", plan.rstrip("/") + "/beutebuch.md"),
             ("{{CHANGELOG}}", "CHANGELOG.md"),
             ("{{FIX_PRAEFIX}}", "fix(uat)"), ("{{FEAT_PRAEFIX}}", "feat"),
             # BL-149: siehe die Begruendung in der Fuell-Routine des
             # Update-Pfads weiter oben. {{SMOKE_TEST}} ist Prosa und darf den
             # TODO-Satz tragen; {{SMOKE_TEST_KONFIG}} steht nur in
             # team.config.* und muss LEER bleiben, weil die Weichen der
             # Bibliothek an leer/nicht-leer haengen.
             ("{{SMOKE_TEST}}", smoke or "TODO: noch keiner — Stufe 1 der ersten Kaskade"),
             # BL-170: Die VIERTE Einsetzstelle. In Ralphs Briefing steht der
             # Satz unter den EISERNEN GRENZEN und in Backticks — also in der
             # Auszeichnung, an der eine ausfuehrende Instanz einen Befehl
             # erkennt. Ein TODO-Satz dort ist derselbe Fehler wie ein
             # nicht-leerer Default in team.config.*, nur eine Ebene hoeher.
             # Deshalb ein eigener Platzhalter fuer den GANZEN Satz: Ohne
             # Smoke-Test steht dort Prosa ohne Backticks.
             ("{{SMOKE_TEST_GRENZE}}",
              ("Der Smoke-Test (`" + smoke + "`) muss gruen sein, bevor die "
               "Stufe fertig ist.") if smoke else
              ("Fuer dieses Projekt ist noch KEIN Smoke-Test konfiguriert. "
               "Ihn zu bauen ist Aufgabe von Stufe 1 dieser Kaskade; bis "
               "dahin entfaellt der Schritt, und ich erfinde keinen Befehl.")),
             ("{{SMOKE_TEST_KONFIG}}", smoke),
             # BL-351: der Befehl fuer EINE Testdatei, vorbelegt, wenn der
             # Smoke-Test pytest faehrt — die Regel steht EINMAL, in
             # gegenprobe.py (vorschlag); sonst leer.
             ("{{EINZELTEST_KONFIG}}", einzeltest_vorschlag(kit_pfad, smoke)),
             ("{{TECH_STACK}}", stack), ("{{DEPLOY}}", deploy),
             ("{{DEPLOY_AUSNAHMEN}}", ausn), ("{{DOMAENEN}}", domaenen),
             ("{{COMMIT_ENTSCHEID}}", commit),
             # BL-131: In BEIDEN Konfigurationen. Unter Windows heisst der
             # Interpreter je nach Installation python/py, und seit team.config.sh
             # denselben Platzhalter traegt, gilt das fuer beide Bahnen.
             ("{{PYTHON}}", python_name),
             # BL-173: dasselbe fuer die Agenten-CLI. Steht sie im PATH,
             # landet hier der NAME; ist sie nur IDE-gebuendelt da, der
             # volle Pfad — sonst startet das Team auf dieser Maschine gar
             # nicht, und die Meldung nennt einen Auth-Fehler.
             ("{{CLAUDE_BIN}}", claude_bin),
             # BL-52/BL-51: leer ist der Normalfall — die Platzhalter stehen nur
             # in team.config.sh, damit eine leere Ersetzung nirgends Prosa
             # zerreisst.
             ("{{WEITERER_CODE}}", weiterer),
             ("{{TEST_BESTAND}}", test_bestand),
             ("{{PLAN_BESTAND}}", plan_bestand),
             # BL-139: die bahnabhaengigen Pfade. In einer einbahnigen Ablage
             # nannte der Regeltext sonst Dateien, die es dort nicht gibt.
             ("{{RUF}}", bahn_ruf), ("{{ENDUNG}}", bahn_endung),
             ("{{KONFIG}}", bahn_konfig), ("{{LIB}}", bahn_lib),
             ("{{REDTEAM}}", bahn_redteam),
             # Kit-BL-387 (Welle S114): der Ordner zum Ausprobieren und das Ende einer
             # Zeile, das den Exit zeigt, beide in der Shell dieser Bahn.
             ("{{TEMP}}", "$env:TEMP" if bahn_endung == ".cmd" else "/tmp"),
             ("{{ENDE}}", '; "Exit $LASTEXITCODE"' if bahn_endung == ".cmd"
                          else '; echo "Exit $?"'),
             # BL-153: Wo das Kit auf DIESER Maschine liegt. Stand bis einschliesslich 2.12.0
             # als ~/Source/team-kit in der Prosa und zeigte damit ueberall
             # dorthin, wo der Autor geklont hatte. Steht nur in team.config.*;
             # das Werkzeug kann ohne ihn arbeiten, aber nicht ohne Suchen.
             ("{{KIT_PFAD}}", kit_pfad)]:
    t = t.replace(a, b)
# BL-113 — die Kodierungsregel des Kits, zeichengleich mit Team-Kodierung in
# install.ps1: PowerShell-Quelltext MIT BOM, alles andere OHNE.
#
# OHNE, weil ein BOM vor einer Shebang-Zeile aus ihr Zeichensalat macht und
# weil Pythons json.load darueber abbricht (kosten.py zaehlte eine so
# verdorbene Datei stillschweigend als 0.0000).
#
# MIT, weil Windows PowerShell 5.1 eine Datei OHNE BOM nicht als UTF-8 liest,
# sondern in der ANSI-Codepage. Der Geviertstrich wird dabei zu â€", dessen
# letztes Zeichen U+201D ist — fuer PowerShell eine echte Stringgrenze. Jeder
# Gedankenstrich schliesst dann seine Zeichenkette mitten im Satz, und die
# Datei stirbt beim Parsen, BEVOR die Versionspruefung erklaeren kann, dass
# hier pwsh 7 gebraucht wird.
#
# Dass dieser Installer unter Linux laeuft, aendert daran nichts: Er schreibt
# team.config.ps1 fuer eine Maschine, auf der er selbst nie sein wird.
# BL-137, dieselbe Begruendung wie in der Fuell-Routine der Erstinstallation:
# `newline=""`, weil der Textmodus unter Windows sonst jedes "\n" uebersetzt.
# Der Update-Pfad hat seine eigene Routine und braucht deshalb seine eigene
# Zeile — genau die Doppelung, die schon bei BL-113 hier stand.
with p.open("w", newline="",
            encoding=("utf-8-sig" if p.suffix in (".ps1", ".psm1")
                      else "utf-8")) as fh:
    fh.write(t)
PY
}

# Entrypoints in die Repo-Wurzel — der Stakeholder tippt sie direkt
# (Ablage-Konvention aus dem Feld: Einstiegspunkte sichtbar oben).
# BEIDE Bahnen werden installiert, auch wenn dieser Installer unter Linux
# laeuft und den Windows-Teil hier niemand braucht. Der Grund ist die
# Zusicherung, auf der die pwsh-Bahn ruht: team.config.sh und
# team.config.ps1 sind ZWEI GENERATE EINER QUELLE (denselben neun Antworten),
# keine zwei gepflegten Dateien. Installierte nur install.ps1 den
# PowerShell-Teil, haette ein auf Linux eingerichtetes Projekt unter Windows
# keine Konfiguration — und jemand schriebe sie von Hand. Genau dort faengt
# Drift an. Das Projekt ist damit von beiden Systemen aus bedienbar, ohne dass
# irgendwer nachinstalliert.
# Welle S5a: Nur eine Konfiguration, die DIESER Lauf schreibt, bekommt die
# Zeile der Werkbank (--lokal) — eine vorhandene gehoert dem Projekt.
KONFIG_NEU=""
for name in team.config.sh team.config.ps1; do
    { [ ! -e "$ZIEL/$name" ] || [ "$FORCE" -eq 1 ]; } && KONFIG_NEU="$KONFIG_NEU $name"
done
for f in "$KIT"/bash/entry/*.sh "$KIT"/pwsh/entry/*.ps1 "$KIT"/pwsh/entry/*.cmd; do
    [ -e "$f" ] || continue
    bahn_abgewaehlt "$f" && continue
    kopiere "$f" "$(basename "$f")" 755
done
# Alles Aufgerufene in den team/-Namensraum. Damit berührt das Kit die
# Konventionen des Projekts nicht: tests/ und scripts/ bleiben dem Projekt,
# und kein stack-fremder Code landet in deinen Ordnern.
for f in "$KIT/bash/lib.sh" "$KIT/bash/redteam.sh" \
         "$KIT/pwsh/lib.psm1" "$KIT/pwsh/redteam.ps1"; do
    [ -e "$f" ] || continue
    bahn_abgewaehlt "$f" && continue
    kopiere "$f" "team/$(basename "$f")" 755
done
for f in "$KIT"/geteilt/tools/*.py;      do kopiere "$f" "team/tools/$(basename "$f")" 755; done
for f in "$KIT"/geteilt/prompts/*.md;    do kopiere "$f" "team/prompts/$(basename "$f")"; done
for f in "$KIT"/geteilt/tests/test_*.py; do kopiere "$f" "team/tests/$(basename "$f")"; done
# Siehe Begruendung im Update-Pfad: kein Test, aber Voraussetzung mehrerer.
kopiere "$KIT/geteilt/tests/conftest.py" "team/tests/conftest.py"
gruen "  ✓ Entrypoints (Wurzel) + team/ (lib, tools, prompts, $(ls "$KIT"/geteilt/tests/test_*.py | wc -l) Tests)"
[ "$LOKAL" -eq 1 ] && werkbank_kopieren
if [ -n "$NUR_BAHN" ]; then
    ANDERE="pwsh"; [ "$NUR_BAHN" = "pwsh" ] && ANDERE="bash"
    gelb "  ! Nur die ${NUR_BAHN}-Bahn installiert — die ${ANDERE}-Bahn fehlt in"
    echo  "    diesem Projekt, samt ihrer Konfiguration. Das ist deine Abwahl,"
    echo  "    kein Versehen des Installers."
    echo  "    Zurueckholen (macht das Projekt wieder vollstaendig):"
    echo  "      bash $KIT/bash/install.sh \"$ZIEL\" --update --beide-bahnen"
fi

# ---------------------------------------------------------------- A.0 Bootstrap
kopf "A.0 — Bootstrap-Dateien"
# Kit-BL-311: Schreibt dieser Lauf die CLAUDE.md, ist sie danach genau die
# gerenderte Vorlage — die Basis fuer den Abgleich des naechsten Updates. Eine
# vorgefundene CLAUDE.md ist es nicht; dann schaetzt das erste Update.
CLAUDE_FRISCH=0
if [ "$LOKAL" -eq 1 ]; then
    # Kit-BL-420: AGENTS.md statt CLAUDE.md; eine vorhandene CLAUDE.md eines
    # Bestandsprojekts bleibt, wie sie ist, und bekommt keine Basis.
    kopiere "$KIT/bootstrap/AGENTS.md.vorlage"    "AGENTS.md"
else
    CLAUDE_FRISCH=1
    [ -e "$ZIEL/CLAUDE.md" ] && [ "$FORCE" -eq 0 ] && CLAUDE_FRISCH=0
    kopiere "$KIT/bootstrap/CLAUDE.md.vorlage"    "CLAUDE.md"
fi
kopiere "$KIT/bootstrap/TEAM.md"               "TEAM.md"
kopiere "$KIT/bootstrap/CHANGELOG.md"          "CHANGELOG.md"
kopiere "$KIT/bootstrap/beutebuch.md"          "${PLAN_ORDNER}beutebuch.md"
kopiere "$KIT/bootstrap/roadmap-skizzen.md"    "${PLAN_ORDNER}roadmap-skizzen.md"
kopiere "$KIT/bootstrap/backlog.md"            "${PLAN_ORDNER}backlog.md"
schreibe "${PLAN_ORDNER}ermittlungsakten/.gitkeep" ""
schreibe ".budget-ledger" ""
schreibe ".ralph-state" "1
"
mkdir -p "$ZIEL/${TEST_ORDNER}"
# BL-263: der Eingang des Stakeholders. Nur der Ordner — sein Inhalt gehoert
# dem Menschen, und ein vorhandener bleibt, wie er ist (mkdir -p). Nicht
# versioniert: Das gitignore-Fragment unten nimmt ihn heraus.
mkdir -p "$ZIEL/raw"
gruen "  ✓ $REGELN, CHANGELOG, Beutebuch (mit Vorlage-Block), Roadmap, Backlog, Ledger, State"
gruen "  ✓ raw/ — Rohmaterial des Stakeholders, das T.E.A.M. liest dort nur (nicht versioniert)"

# Platzhalter füllen — auch in den Briefings: sie sind selbst Prompts und
# nennen sonst die Pfade des Ursprungsprojekts (falsche Guard-Grenze!).
for d in "$REGELN" TEAM.md team.config.sh team.config.ps1 CHANGELOG.md \
         "${PLAN_ORDNER}roadmap-skizzen.md" "${PLAN_ORDNER}backlog.md" \
         "${PLAN_ORDNER}beutebuch.md"; do
    fuelle "$d"
done
for d in "$ZIEL"/team/prompts/*.md; do
    fuelle "team/prompts/$(basename "$d")"
done

# Welle S5a: Mit --lokal zeigt TEAM_PROGRAMM_BAU auf die Werkbank des Kits.
# bash als EINFACHE Zuweisung: In der Vorgabeform endete "${NAME:-…}" an der
# ersten "}" (Kit-BL-377). Seit Welle S56 (Kit-BL-529) stehen auch die Wege
# aller sechs Rollen auf lokal: Wer --lokal installiert, will lokal, und mit
# der Vorgabe "entfernt" liefe eine vergessene Rolle ueber die Agenten-CLI,
# also in der Cloud. Der Owner: „Warum muss ich das noch selbst einstellen wenn
# ich das teamkit lokal installiere?“ Ein Update fasst die Wege nicht an.
TOML_NEU=0; [ -e "$ZIEL/werkbank.toml" ] || TOML_NEU=1
WEGE_LOKAL=0
if [ "$LOKAL" -eq 1 ]; then
    for name in $KONFIG_NEU; do
        [ -f "$ZIEL/$name" ] || continue
        case "$name" in
            team.config.sh)
                { printf '\n# --- Die Werkbank des local kit (install --lokal, Skizze H Welle S5) -----------\n# Gesetzt von install --lokal: Bau, Pruefrollen, Architekt. Der Weg bleibt\n# TEAM_WEG_<ROLLE> (oben) oder ein Zuruf (./ralph.sh --lokal); als EINFACHE\n# Zuweisung, wegen der Klammern (Kit-BL-377).\n'
                  werkbank_zeilen sh; } >> "$ZIEL/$name" ;;
            team.config.ps1)
                { printf '\n# --- Die Werkbank des local kit (install --lokal, Skizze H Welle S5) -----------\n# Gesetzt von install --lokal: Bau, Pruefrollen, Architekt. Der Weg bleibt\n# TEAM_WEG_<ROLLE> (oben) oder ein Zuruf (.\\ralph.cmd --lokal).\n'
                  werkbank_zeilen ps1; } >> "$ZIEL/$name" ;;
        esac
        werkbank_wege_lokal "$ZIEL/$name"  # Kit-BL-529
        WEGE_LOKAL=1
    done
    if [ "$WEGE_LOKAL" -eq 1 ]; then
        gruen "  ✓ Alle sechs Rollen laufen lokal: Ralph, Harry, Marv, Frank, Axel und der Architekt (Kit-BL-529)"
    fi
    werkbank_toml
    if [ "$TOML_NEU" -eq 1 ] && [ -n "$SPRACHE" ] && [ "$SPRACHE" != "python" ]; then  # Kit-BL-531
        "$PYTHON" - "$ZIEL/werkbank.toml" "$SPRACHE" <<'PY'
import sys
p, sprache = sys.argv[1], sys.argv[2]
t = open(p, encoding="utf-8").read()
open(p, "w", encoding="utf-8").write(t.replace('stack = "python"', f'stack = "{sprache}"', 1))
PY
        gruen "  ✓ werkbank.toml: stack = \"$SPRACHE\""
    fi
    werkbank_js
    werkbank_php
    werkbank_pwsh
    if [ -n "$ZWECK" ] && [ -f "$ZIEL/$REGELN" ]; then  # Kit-BL-531: der Zweck aus dem Interview
        if "$PYTHON" - "$ZIEL/$REGELN" "$ZWECK" <<'PY'
import sys
p, zweck = sys.argv[1], sys.argv[2].replace("|", "/").strip()
t = open(p, encoding="utf-8").read()
alt = "TODO: in AGENTS.md nachtragen — ein Satz, wofür es das Projekt gibt"
if alt not in t:
    sys.exit(1)
open(p, "w", encoding="utf-8").write(t.replace(alt, zweck, 1))
PY
        then
            gruen "  ✓ $REGELN: Zweck eingetragen"
        fi
    fi
    werkbank_berater
    werkbank_hooks
fi

# ---------------------------------------------------------------- .gitignore
gitignore_abgleich ergaenzen
gitattributes_abgleich ergaenzen
if [ "$LOKAL" -eq 1 ]; then werkbank_gitignore; werkbank_flutter; fi

# BL-270: Die Pruefsummenliste — was das Kit hier geschrieben hat, nach dem
# Rendern. Das erste --update erkennt daran eine Aenderung im Projekt.
# Ein zweiter Lauf ohne --force ueberspringt, was daliegt; die Liste nimmt dann nur dazu, was neu ist (Kit-BL-700).
STAND_ART="--ergaenzen"; [ "$FORCE" -eq 0 ] || STAND_ART=""
"$PYTHON" "$KIT/geteilt/tools/kit_stand.py" schreiben --ziel "$ZIEL" --kit "$KIT" \
    --test-ordner "${TEST_ORDNER:-tests/}" $STAND_ART \
    || gelb "  ! team/.kit-stand nicht geschrieben (Kit-BL-270) — das erste Update sichert dann alles."
# Kit-BL-311: die Kit-Seite von .gitignore, Konfiguration und CLAUDE.md, wie
# sie heute ist — das erste Update traegt nach, was danach dazukommt.
if [ "$FORCE" -eq 0 ] && [ -d "$ZIEL/team/.kit-basis" ] && [ "$CLAUDE_FRISCH" -eq 0 ]; then
    :  # ein zweiter Lauf: Sie steht schon da, und die von heute ist nicht die von damals (Kit-BL-700)
elif [ "$CLAUDE_FRISCH" -eq 1 ]; then
    basis_werkzeug schreiben --ziel "$ZIEL" --kit "$KIT" --claude "$ZIEL/CLAUDE.md" || true
else
    basis_werkzeug schreiben --ziel "$ZIEL" --kit "$KIT" || true
fi

# ---------------------------------------------------------------- Selbsttest
kopf "Selbsttest"
FEHLER=0
# BL-128: Findet der Glob nichts, reicht bash das MUSTER selbst durch —
# `bash -n "$ZIEL/*.sh"` scheitert dann an einer Datei namens "*.sh" und der
# Selbsttest meldet "Syntaxfehler: *.sh" samt Exit 1. Genau das passiert in
# einer mit --nur-pwsh installierten Ablage: Dort GIBT es keine .sh, und das
# ist kein Defekt, sondern die Abwahl (BL-119). Ein Installer, der eine
# gelungene Installation als kaputt meldet, verbrennt das Vertrauen in
# jede weitere Meldung.
SH_ANZAHL=0
for f in "$ZIEL"/*.sh; do
    [ -e "$f" ] || continue
    SH_ANZAHL=$((SH_ANZAHL + 1))
    bash -n "$f" || { rot "  ✗ Syntaxfehler: $(basename "$f")"; FEHLER=1; }
done
if [ "$SH_ANZAHL" -eq 0 ]; then
    gruen "  ✓ keine .sh zu pruefen (Bash-Bahn abgewaehlt)"
elif [ "$FEHLER" -eq 0 ]; then
    gruen "  ✓ Alle Shell-Skripte syntaktisch korrekt"
fi

if "$PYTHON" -m py_compile "$ZIEL"/team/tools/*.py 2>/dev/null; then
    gruen "  ✓ Python-Werkzeuge kompilieren"
else
    rot "  ✗ Python-Werkzeuge fehlerhaft"; FEHLER=1
fi

if [ "$OHNE_SELBSTTEST" -eq 1 ]; then
    gelb "  ! Regressionstests AUF VERLANGEN uebersprungen (--ohne-selbsttest)."
    gelb "    Das ist KEIN gruenes Ergebnis, sondern eine fehlende Probe."
elif PYTEST_AUFRUF="$(team_pytest)"; then
    # BL-306: Je Lauf eine EIGENE Datei. Mit einem festen Namen schrieben zwei
    # gleichzeitige Installationen (etwa die Selbsttests beider Bahnen) in
    # dieselbe — unter Windows brach die zweite mit "wird von einem anderen
    # Prozess verwendet" ab, und ihr Selbsttest galt als nicht gefahren.
    INIT_LOG="$(mktemp "${TMPDIR:-/tmp}/team-init-pytest.XXXXXX")"
    selbsttest_beginnt
    if (cd "$ZIEL" && pytest_mitschnitt "$INIT_LOG" $PYTEST_AUFRUF); then
        gruen "  ✓ Regressionstests grün ($(grep -oE '[0-9]+ passed' "$INIT_LOG" | head -1))"
        rm -f "$INIT_LOG"  # Kit-BL-731
    elif [ "$ABGEBROCHEN" -eq 1 ]; then
        rm -f "$INIT_LOG"
    else
        gelb "  ! Regressionstests nicht vollständig grün — Log: $INIT_LOG"
        gelb "    $(tail -3 "$INIT_LOG" | head -1)"
    fi
    [ "$ABGEBROCHEN" -eq 1 ] || werkbank_selbsttest $PYTEST_AUFRUF
    selbsttest_zu_ende
else
    gelb "  · pytest nicht gefunden — Regressionstests übersprungen"
    gelb "    Gesucht als Modul (python3/python/py -m pytest) UND als Befehl im PATH."
fi

# ---------------------------------------------------------------- Abschluss
kopf "Fertig — $GESCHRIEBEN Dateien geschrieben, $UEBERSPRUNGEN übersprungen"
bahnen_satz  # Kit-BL-525
if [ "$LOKAL" -eq 1 ]; then
    # Kit-BL-531 und Kit-BL-421 (Welle S56): Im local kit endet der Installer kurz. Er committet selbst, wenn ein
    # Mensch ihn fuhr; die Schritte fuer Claude Code (Architekt mit Opus, Budget in USD, Closeout) gelten hier nicht.
    PFADE="$ZIEL/.git/team-commit-pfade"
    VORSCHLAG="$(commit_vorschlag "chore: T.E.A.M. eingerichtet" 2>&1)"
    if [ "$INTERAKTIV" -eq 1 ] && [ -s "$PFADE" ] && vorschlag_sauber "$VORSCHLAG" \
       && git -C "$ZIEL" add --pathspec-file-nul --pathspec-from-file="$PFADE" >/dev/null 2>&1 \
       && git -C "$ZIEL" commit -q -m "chore: T.E.A.M. eingerichtet" --pathspec-file-nul \
              --pathspec-from-file="$PFADE" >/dev/null 2>&1; then
        gruen "  ✓ Committet: $(git -C "$ZIEL" log -1 --format='%h %s')"
    else
        gelb "  ! Committen, genau das, was die Einrichtung angelegt hat (Kit-BL-318):"
        printf '%s\n' "$VORSCHLAG" | sed 's/^/  /'
    fi
    werkbank_datenbank  # Kit-BL-602
    if [ -z "$ZWECK" ]; then
        gelb "  ! Der Zweck fehlt: in $REGELN bei „Zweck“ einen Satz eintragen und committen:"
        echo "    codium \"$ZIEL/$REGELN\""
    fi
    echo
    echo "  Weiter mit dem Berater (Anleitung: $KIT/doku/howto-lokal-mit-cline.md, Abschnitt 5):"
    echo "    cd \"$ZIEL\" && $PYTHON team/werkbank/werkbank.py consultant"
    if [ "${SPRACHE:-}" = "flutter" ]; then  # Kit-BL-396
        echo
        echo "  Ein virtuelles Handy richtest du nebenher ein (dieselbe Anleitung, Flutter und Android):"
        echo "    cd \"$ZIEL\" && $PYTHON team/werkbank/werkbank.py android"
    fi
else
cat <<EOF

>>> Alles Weitere steht in $ZIEL/TEAM.md <<<
    Bedienung, Befehle, Exit-Codes und Fehlersuche — für dich, nicht für die KI.
    Diese Terminal-Ausgabe scrollt weg; TEAM.md bleibt im Git.

Nächste Schritte im Zielprojekt:

  1. Werte prüfen:      \$EDITOR "$ZIEL/team.config.sh"
  2. Regeln prüfen:     \$EDITOR "$ZIEL/$REGELN"   (TODO-Stellen füllen)
  3. Committen — genau das, was die Einrichtung angelegt hat (Kit-BL-318):
EOF
commit_vorschlag "chore: T.E.A.M. eingerichtet" | sed 's/^/  /'
cat <<EOF
     ^ WICHTIG: vor dem ersten Lauf committen. Der Wächter hält uncommittete
       Dateien für einen Übergriff der Rollen und räumt sie weg.
  4. Team-Tests:        cd "$ZIEL" && ./team-test.sh
     (pytest, prüft NUR die Team-Infrastruktur — dein Projekt-Testbefehl
      bleibt davon unberührt)
  5. Erste Kaskade planen — Sitzung im Projektordner, starke Stufe (Default Opus):
       "Du bist unser Architekt, lies team/prompts/rolle-architekt.md."
     Er härtet eine Skizze aus ${PLAN_ORDNER}roadmap-skizzen.md zu
     ${PLAN_ORDNER}team-kaskade-1-….md aus (mit RALPH_CAP= und
     BUDGET_EMPFEHLUNG_USD=) und gibt die Scharfschalt-Sequenz aus.
  6. Lauf starten:      cd "$ZIEL" && TEAM_BUDGET_USD=50 ./vollautomatik.sh
     ^ Deckel für DIESEN Lauf (50 USD ist auch der Default, BL-304). Er liegt
       über dem Soft-Cap einer Rolle (20 USD), sonst stoppt er den Lauf vor
       dem Rollen-Cap. Lieber nachziehen als zu tief ansetzen: ein zu
       tiefer Deckel wirft bezahlte Arbeit per Rollback weg und vervielfacht
       die Kosten, statt zu sparen (Feld-Lehre HM-32).
  7. NACH dem Lauf — Closeout, sonst sind die Kosten blind:
       ./team-status.sh --rollen-abschluss <N> <domaene>
       ./team-status.sh --architekt-abschluss <USD> <domaene> "Kaskade N geplant"
     Der Architekt läuft interaktiv, außerhalb der Kostenlogs — ohne diesen
     Schritt bleibt seine Sitzung strukturell unerfasst (im Feld ~16 USD).
EOF
if [ -z "$SMOKE_TEST" ]; then
    echo
    gelb "Hinweis: Kein Smoke-Test konfiguriert. Die Rollen laufen, aber ohne"
    gelb "Verifikationsschritt — sie melden das in jedem Prompt."
    gelb ""
    gelb "In ${PLAN_ORDNER}roadmap-skizzen.md liegt dafür bereits 'Skizze 1:"
    gelb "Verifikationsfähigkeit herstellen'. Der Architekt härtet sie als erste"
    gelb "Kaskade aus — sein Briefing kennt die Vorrangregel. Danach den Befehl"
    gelb "in team.config.sh bei TEAM_SMOKE_TEST eintragen."
fi
fi  # Kit-BL-531: Ende des Schlusses ohne --lokal
# ------------------------------------------------- Der Launcher ausserhalb
# Das EINZIGE Stueck des Kits, von dem eine Kopie ausserhalb des Repos liegen
# kann: ~/.claude/scripts/team-init.sh. Eine Verknuepfung kann nicht veralten,
# eine Kopie schon — und sie meldet sich nicht von selbst, sondern behauptet
# eines Tages, das Kit sei nicht da. Genau so ist der Umzug auf bash/ im Feld
# aufgefallen: nicht durch eine Warnung, sondern durch einen Launcher, der
# nicht mehr lief.
#
# Geprueft wird bei JEDEM Install, weil das der Moment ist, in dem sich die
# Kit-Fassung aendert. GESCHRIEBEN wird hier nichts: Dieses Skript installiert
# ein Projekt, und ein Projekt-Installer, der ungefragt im Home-Verzeichnis
# aufraeumt, ist eine Ueberraschung, keine Hilfe. Repariert wird in
# kit-einrichten.sh — dem Skript, das fuer die MASCHINE zustaendig ist (A.12).
LAUNCHER="$HOME/.claude/scripts/team-init.sh"
if [ -e "$LAUNCHER" ] || [ -L "$LAUNCHER" ]; then
    if [ -L "$LAUNCHER" ] && [ ! -f "$LAUNCHER" ]; then
        echo
        gelb "Hinweis: ~/.claude/scripts/team-init.sh zeigt ins Leere"
        gelb "  ($(readlink "$LAUNCHER"))."
        gelb "  Wieder verknuepfen:  bash $KIT/bash/kit-einrichten.sh --verknuepfen"
    elif [ ! -L "$LAUNCHER" ] && ! grep -q 'INSTALLER_ORTE' "$LAUNCHER" 2>/dev/null; then
        echo
        gelb "Hinweis: ~/.claude/scripts/team-init.sh ist eine KOPIE aus einer"
        gelb "  aelteren Kit-Fassung, keine Verknuepfung. Sie kennt nur den"
        gelb "  damaligen Ort des Installers und schlaegt fehl, sobald er sich"
        gelb "  verschiebt — zuletzt beim Umzug auf bash/ und pwsh/."
        gelb "  Ersetzen (legt eine Sicherung daneben):"
        gelb "    bash $KIT/bash/kit-einrichten.sh --verknuepfen"
    fi
fi

exit $FEHLER
