# Bahn: pwsh | Gegenstueck: team.config.sh
# team.config.ps1 — alle projektspezifischen Werte des T.E.A.M. an EINER Stelle.
#
# PowerShell-Fassung von team.config.sh. BEIDE werden vom Installer aus
# DENSELBEN neun Antworten erzeugt — sie sind zwei Generate einer Quelle, keine
# zwei gepflegten Dateien. Deshalb koennen sie nicht auseinanderlaufen, und
# deshalb steht hier auch derselbe Text: Wer eine Begruendung sucht, soll sie
# in der Datei finden, die er gerade offen hat.
#
# Wird von team/lib.psm1 per Dot-Sourcing geladen, also von jedem Rollen-Skript.
# Aenderungen hier wirken sofort in allen Rollen — kein erneutes Installieren.
#
# Diese Datei gehoert INS GIT des Zielprojekts (sie enthaelt keine Geheimnisse).
# Geheimnisse (API-Key) liegen unter %APPDATA%\claude-team\, siehe team/lib.psm1.

# Team-Wert: der Ersatz fuer Bashs ${VAR:-vorgabe}. Die Umgebung gewinnt, sonst
# gilt der eingetragene Wert. NICHT zu verwechseln mit `Team-Default` in
# team/lib.psm1: Das ist der BIBLIOTHEKS-Default, den ein Projekt hier
# ueberschreibt. Die Funktion steht bewusst in dieser Datei und nicht in der
# Bibliothek — die Config wird VOR der Bibliothek geladen, und eine
# Reihenfolgeabhaengigkeit an dieser Stelle waere eine Falle, die nur beim
# ersten echten Lauf auffiele.
function Team-Wert {
    param([string]$Name, [string]$Vorgabe)
    $ausEnv = [Environment]::GetEnvironmentVariable($Name)
    if ($ausEnv) { return $ausEnv }
    return $Vorgabe
}

# Ordnerangaben enden IMMER auf genau einen Schraegstrich.
function Team-Ordner { param([string]$Wert) return ($Wert.TrimEnd('/', '\') + '/') }

# --- Projekt ------------------------------------------------------------------
# Name des Projekts/Repos — erscheint in Berichten und Ledger-Notizen.
$TEAM_PROJEKT = Team-Wert 'TEAM_PROJEKT' '{{PROJEKTNAME}}'

# Feldkuerzel: Unter welchem Namen dieses Projekt im Kit gefuehrt wird
# (`Feld A`, `Feld B`, …). LEER lassen, wenn noch keins vergeben ist — der
# Maintainer vergibt es beim Triage der ersten Meldung.
#
# BL-168: Das Kuerzel lebte bis 2026-08-26 AUSSCHLIESSLICH in der
# Profiltabelle des Kit-READMEs, also ausserhalb der Installation, die es
# nennen muesste. Wer eine Meldung schrieb, wusste deshalb nicht, wie sein
# Projekt drueben heisst — und schrieb entweder den NAMEN hinein (den die
# Redaktionspruefung dann zu Recht anschlaegt) oder gar nichts. Genau dieser
# Anonymisierung wegen fuehrt das Kit seine Feldbelege ueberhaupt unter
# Kuerzeln.
$TEAM_FELD_KUERZEL = Team-Wert 'TEAM_FELD_KUERZEL' ''

# --- Pfade --------------------------------------------------------------------
# Produktivcode: das, was Harry, Marv und Axel NIEMALS anfassen duerfen.
# Der abschliessende Schraegstrich ist egal — er wird unten vereinheitlicht.
$TEAM_PRODUKTIVCODE = Team-Wert 'TEAM_PRODUKTIVCODE' '{{PRODUKTIVCODE}}'

# Test-Ordner: hier duerfen Red Team und Frank Reproducer ablegen.
#
# DIE KOPPLUNG, DIE HIER STEHEN MUSS (`Kit-BL-169`): Der Testordner muss dort
# liegen, wo DEIN Testlaeufer sucht, und der Dateiname so heissen, dass er ihn
# nimmt. Beides ist stackabhaengig, und beides faellt sonst LAUTLOS aus:
#   * pytest findet die Dateien am PFAD — `src/` + `tests/` traegt.
#   * Dart/Flutter sammelt ausschliesslich INNERHALB des Pakets und
#     ausschliesslich unterhalb von `test/`. Liegt das Paket unter `src/`,
#     liegt `tests/` ausserhalb davon und wird nie gelesen. Dieselbe Bauart
#     bei Cargo (`tests/` relativ zu `Cargo.toml`), Go (Paketverzeichnis)
#     und Gradle (`src/test/`).
#   * Der Laeufer nimmt oft nur ein NAMENSMUSTER: `_test.dart`, `_test.go`.
#     Die Kit-Konvention `test_hm<nr>_<stichwort>.py` buchstabengetreu auf
#     Dart uebertragen ergibt `test_hm36_foo.dart` — einen Namen, den der
#     Laeufer ignoriert. Pass das Muster im Beutebuch-Format mit an.
# Die Folge ist in beiden Haelften dieselbe und schlimmer als ein Fehler:
# Franks regelkonform abgelegter Reproducer wird NIE ausgefuehrt, der
# Smoke-Test bleibt gruen, das Beutebuch zeigt einen Fund mit Reproducer —
# geprueft wird nichts.
$TEAM_TEST_ORDNER = Team-Wert 'TEAM_TEST_ORDNER' '{{TEST_ORDNER}}'

# Plan-Ordner: Kaskaden-Plaene, Beutebuch, Ermittlungsakten, Roadmap, Backlog.
$TEAM_PLAN_ORDNER = Team-Wert 'TEAM_PLAN_ORDNER' '{{PLAN_ORDNER}}'

# Schreibweise vereinheitlichen. Alles Weitere darf sich darauf verlassen.
# Beachte: hier wird AUCH der Backslash abgeschnitten. Unter Windows tippt
# jeder `src\`, und die Guard-Whitelist ist ein Regex ueber git-Pfade — die
# nennen Schraegstriche, immer, auch unter Windows.
$TEAM_PRODUKTIVCODE = Team-Ordner $TEAM_PRODUKTIVCODE
$TEAM_TEST_ORDNER   = Team-Ordner $TEAM_TEST_ORDNER
$TEAM_PLAN_ORDNER   = Team-Ordner $TEAM_PLAN_ORDNER

# --- Pruefumfang ausserhalb des Produktivcode-Ordners (BL-52) -----------------
# Leerliste von Dateien UND Ordnern, die zum Pruefumfang des Red Teams gehoeren,
# aber nicht unter TEAM_PRODUKTIVCODE liegen: Einstiegspunkt in der Repo-Wurzel,
# Build- und Deploy-Skripte. Beispiel: "main.py bin/ deploy/".
#
# WICHTIG — das erweitert den PRUEFUMFANG, nicht die Schreibrechte: Diese Pfade
# sind fuer Harry, Marv und Axel genauso tabu wie TEAM_PRODUKTIVCODE.
$TEAM_WEITERER_CODE = Team-Wert 'TEAM_WEITERER_CODE' '{{WEITERER_CODE}}'

# --- Bestand in der Schreibzone der Read-Only-Rollen (BL-51) ------------------
# Was hier steht, nennen die Rollen-Prompts ausdruecklich als fremdes Eigentum:
# neue Dateien anlegen ja, Bestehendes aendern oder loeschen nein. Das ist eine
# PROMPT-Auflage, keine Mechanik — der Guard kann es nicht erzwingen, weil die
# Pfade auf seiner Whitelist stehen. Wer die Mechanik will, gibt dem Team einen
# eigenen, leeren Plan-Ordner (z. B. team-plans/).
$TEAM_TEST_ORDNER_BESTAND = Team-Wert 'TEAM_TEST_ORDNER_BESTAND' '{{TEST_BESTAND}}'
$TEAM_PLAN_ORDNER_BESTAND = Team-Wert 'TEAM_PLAN_ORDNER_BESTAND' '{{PLAN_BESTAND}}'

# --- Rohmaterial des Stakeholders (BL-263) ------------------------------------
# Der Eingang des Menschen: Leerliste von Ordnern, in die NUR der Stakeholder
# ablegt (`raw/`, Web-Clippings in `Clippings/`). Fuer JEDE Rolle nur lesbar,
# auch fuer Ralph und Frank. Nicht versioniert (gitignore-Fragment); der
# Ruecksetzweg fasst die Ordner nie an, ein Schnappschuss beim Rollenstart
# meldet jeden Schreibzugriff — siehe die bash-Fassung. Wer einen Ordner
# umbenennt oder ergaenzt, zieht die Zeile im .gitignore mit.
$TEAM_ROHMATERIAL_ORDNER = Team-Wert 'TEAM_ROHMATERIAL_ORDNER' 'raw/ Clippings/'

# Abgeleitete Pfade — nur aendern, wenn die Struktur wirklich abweicht.
$TEAM_BEUTEBUCH       = Team-Wert 'TEAM_BEUTEBUCH'       "${TEAM_PLAN_ORDNER}beutebuch.md"
$TEAM_ERMITTLUNGSAKTEN = Team-Wert 'TEAM_ERMITTLUNGSAKTEN' "${TEAM_PLAN_ORDNER}ermittlungsakten"
$TEAM_ROADMAP         = Team-Wert 'TEAM_ROADMAP'         "${TEAM_PLAN_ORDNER}roadmap-skizzen.md"
$TEAM_BACKLOG         = Team-Wert 'TEAM_BACKLOG'         "${TEAM_PLAN_ORDNER}backlog.md"
$TEAM_CHANGELOG       = Team-Wert 'TEAM_CHANGELOG'       'CHANGELOG.md'

# --- Rueckkanal zum Kit (BL-153) ----------------------------------------------
# Wo liegt das T.E.A.M.-Kit auf DIESER Maschine? Gefuellt vom Installer mit dem
# Pfad, aus dem installiert wurde.
#
# Wozu: Faellt an der Team-Infrastruktur selbst etwas auf — in team/, in einem
# Entrypoint oder in einer Regel aus CLAUDE.md/TEAM.md —, gehoert der Fund ins
# KIT zurueck, nicht nur in den Backlog dieses Projekts. Sonst trifft derselbe
# Fehler jede weitere Installation, und dieses Projekt repariert ihn bei jedem
# Update aufs Neue. Das Werkzeug dafuer ist team/tools/kit_meldung.py.
#
# BL-153: Bis einschliesslich 2.12.0 stand der Pfad als ~/Source/team-kit fest verdrahtet in
# der Prosa — also auf die Ablage EINER Maschine. Wer woandershin geklont
# hatte, bekam eine Anweisung, die ins Leere zeigt; ein fremder Nutzer ohnehin.
#
# ACHTUNG, wenn install.sh diese Datei geschrieben hat: Der bash-Installer
# schreibt team.config.ps1 fuer eine Maschine, auf der er selbst nie war — der
# Pfad hier ist dann der der Linux-Seite. Das Werkzeug faellt in dem Fall auf
# seine eigene Suche zurueck; von Hand nachtragen ist der bessere Weg.
#
# Leer ist erlaubt: Dann sucht das Werkzeug allein, und wenn es nichts findet,
# legt es die Meldung als Datei im Projekt ab, statt sie zu verlieren.
$TEAM_KIT_PFAD = Team-Wert 'TEAM_KIT_PFAD' '{{KIT_PFAD}}'

# --- Verifikation -------------------------------------------------------------
# DER kritische Wert: der eine Befehl, mit dem eine Rolle feststellt, dass das
# Projekt heil ist. Ralph kann ohne ihn keine Stufe abschliessen, Frank keinen
# Fix verifizieren.
#
# Ist er leer, lassen die Rollen den Smoke-Test-Schritt aus und melden das im
# Prompt als offenen Punkt — das Team laeuft, aber ohne Sicherheitsnetz.
# Das ist ein Zustand fuer Tag 1, kein Dauerzustand.
#
# BL-149: Hier stand als Vorbelegung der Satz "TODO: noch keiner — Stufe 1 der
# ersten Kaskade". Er war gut gemeint und hat jede erste Kaskade beschaedigt:
# Ein nicht-leerer Wert ist fuer die Weichen oben ein KONFIGURIERTER Befehl, und
# der Satz landete wörtlich im Prompt der Rollen, in der Werkzeug-Allowlist des
# Red Teams und in der Selbstpruefung, die ihn AUSFUEHRTE (Exit 127, "ist ROT").
# Der Hinweis steht deshalb hier im Kommentar, wo er niemanden ausführt:
# Trägt Stufe 1 der ersten Kaskade den echten Pruefbefehl ein, kommt er unten
# in die Zeile.
$TEAM_SMOKE_TEST = Team-Wert 'TEAM_SMOKE_TEST' '{{SMOKE_TEST_KONFIG}}'

# BL-207: Wie lange dieser Befehl im VORDERGRUND laufen darf. Die Zahl steht
# im Prompt jeder bauenden Rolle — sie ist der Grund, warum die Rolle das
# Zeitlimit ihres Werkzeugs hochsetzt, statt in den Hintergrund auszuweichen.
# Jede Suite waechst; ab dem Tag, an dem sie die Vordergrundgrenze des
# Werkzeugs (120 s) reisst, laeuft jede bauende Rolle sonst regelmaessig in
# den vierten Ausgang (BL-41). Leer lassen heisst: der Bibliotheks-Default.
$TEAM_SMOKE_TEST_TIMEOUT = Team-Wert 'TEAM_SMOKE_TEST_TIMEOUT' '600'

# BL-232: Der schnelle STUFEN-Befehl (optional). Waechst die Suite, erfindet
# sonst jedes Projekt selbst eine schnelle Fassung — und schwaecht dabei
# unbemerkt die Stufenverifikation. Gesetzt verifizieren die Rollen JE STUFE
# mit diesem Befehl, und die Vollautomatik faehrt TEAM_SMOKE_TEST (die volle
# Suite) verbindlich am Ende der Bauphase und der Fix-Phase; ist sie dort rot,
# endet der Lauf mit dem roten Gate (Exit 44). Leer = wie bisher, jede Stufe
# mit TEAM_SMOKE_TEST — und am Ende der Fix-Phase laeuft die volle Suite
# trotzdem, sobald die Fix-Phase committet hat (BL-341).
$TEAM_SMOKE_TEST_SCHNELL = Team-Wert 'TEAM_SMOKE_TEST_SCHNELL' ''

# BL-351: Der Befehl fuer EINE Testdatei (optional). Nach Franks Fix faehrt
# das Kit damit seinen Reproducer zweimal, je in einem eigenen Arbeitsbaum:
# mit dem Fix muss er gruen sein, am Stand OHNE den Fix rot. Ist er dort
# schon gruen, prueft er nichts, was der Fix geaendert hat — die Praemisse
# des Funds traegt nicht, und der Fund geht an den Menschen (Exit 46, wie
# Kit-BL-372); Franks Commits bleiben. Im Feld war genau so ein Test schon
# vor dem Fix gruen, und erst der Closeout fand es. `{datei}` steht fuer den
# Pfad des Reproducers; ohne Platzhalter wird er angehaengt. Leer = die
# Gegenprobe laeuft nicht, Frank sagt es bei jedem Fix. Der Installer belegt
# den Wert vor, wenn der Smoke-Test pytest faehrt.
$TEAM_EINZELTEST = Team-Wert 'TEAM_EINZELTEST' '{{EINZELTEST_KONFIG}}'

# BL-300: Die Zielstand-Pruefung (optional). Prueft, ob das, woran geprueft
# wird — Geraet, Emulator, installierte Fassung —, der Stand ist, der eben
# gebaut wurde. Im Feld lag vor einer entscheidenden Handpruefung noch der Bau
# von vor der Kaskade auf dem Emulator, daneben ein Zwilling unter der alten
# Kennung; headless unsichtbar. Gesetzt ruft die bauende Rolle den Befehl nach
# jeder Aenderung an baubarem Code selbst auf, und die Vollautomatik meldet
# sein Ergebnis am Ende des Laufs. Exit 0 = Ziel und Bau stimmen ueberein.
$TEAM_ZIELSTAND_PRUEFUNG = Team-Wert 'TEAM_ZIELSTAND_PRUEFUNG' ''

# --- Commit-Konventionen ------------------------------------------------------
$TEAM_FIX_PRAEFIX  = Team-Wert 'TEAM_FIX_PRAEFIX'  'fix(uat)'
$TEAM_FEAT_PRAEFIX = Team-Wert 'TEAM_FEAT_PRAEFIX' 'feat'

# --- Werkzeuge der Team-Infrastruktur -----------------------------------------
# Die Team-Werkzeuge liegen unter team/tools/ und sind in Python geschrieben.
# python3 ist damit eine Abhaengigkeit der TEAM-INFRASTRUKTUR — auf einer Ebene
# mit git und der Agenten-CLI. Sie sind der Grund, warum die pwsh-Bahn
# KEIN zweiter Zustandscode ist: Ledger, Beutebuch und Kostenrechnung liegen
# hier wie dort in denselben Dateien.
#
# Unter Windows heisst der Interpreter je nach Installation `python` oder `py`;
# der Installer traegt ein, was er gefunden hat.
$TEAM_BEUTEBUCH_TOOL = Team-Wert 'TEAM_BEUTEBUCH_TOOL' '{{PYTHON}} team/tools/beutebuch.py'
$TEAM_KOSTEN_TOOL    = Team-Wert 'TEAM_KOSTEN_TOOL'    '{{PYTHON}} team/tools/kosten.py'

# Die Agenten-CLI. Wie sie HEISST und wo sie liegt, entscheidet die Maschine —
# dieselbe Erwaegung wie bei TEAM_PYTHON (BL-131), und sie wiegt hier schwerer.
#
# BL-173: Claude Code wird legitim IDE-GEBUENDELT ausgeliefert (VS Code /
# VSCodium-Erweiterung, Binaerdatei unter resources/native-binary/claude). Eine
# Maschine kann eine vollstaendig eingerichtete, ANGEMELDETE Installation
# haben, ohne dass `claude` in irgendeinem PATH aufloesbar ist — genau diese
# Lage lag im Feld vor: .credentials.json vorhanden, Abo aktiv, Erweiterung
# lief, und die Aufloesung ueber den PATH leer.
#
# Der Installer traegt hier ein, was er auf DIESER Maschine gefunden hat:
# den blossen Namen, wenn die CLI im PATH steht, sonst den vollen Pfad zur
# IDE-gebuendelten Binaerdatei. Ein Wert MIT Pfadtrenner wird direkt genommen,
# ohne PATH-Suche.
$TEAM_CLAUDE_BIN = Team-Wert 'TEAM_CLAUDE_BIN' '{{CLAUDE_BIN}}'
# BL-182: Der Rueckkanal braucht dieselbe Zeile wie die anderen beiden. Sie hat
# hier lange gefehlt, und kit-melden.ps1 half sich mit `$TEAM_PYTHON` — einer
# Variablen, die es NUR auf der bash-Bahn gibt. Auf dieser Bahn war sie leer,
# und damit war jedes Verb des Rueckkanals unerreichbar.
$TEAM_MELDUNG_TOOL   = Team-Wert 'TEAM_MELDUNG_TOOL'   '{{PYTHON}} team/tools/kit_meldung.py'

# --- Angriffsflaeche des Red Teams (BL-20) ------------------------------------
# Der ausgelieferte Grundauftrag von Harry und Marv beschreibt die METHODE, nicht
# deinen Stack. Wer die Angriffsflaeche in einem Satz benennen kann, holt hier
# deutlich mehr heraus: Im Feld fand derselbe Sweep ueber denselben Code mit
# passendem Auftrag einen Fund, den er ohne ihn nicht sah.
#
# NICHT zu verwechseln mit TEAM_REDTEAM_FOCUS: Der ist der Fokus EINER Kaskade
# (Umgebungsvariable, gilt fuer einen Lauf). Diese beiden sind der stehende
# Grundauftrag des Projekts.
$TEAM_REDTEAM_AUFTRAG_HARRY = Team-Wert 'TEAM_REDTEAM_AUFTRAG_HARRY' ''
$TEAM_REDTEAM_AUFTRAG_MARV  = Team-Wert 'TEAM_REDTEAM_AUFTRAG_MARV'  ''

# --- Modellstufen -------------------------------------------------------------
# Die Rollen-Skripte kennen KEINE Modellnamen, sondern zwei Stufen. Beide haben
# ihren Default in team/lib.psm1 und sind hier bewusst NICHT gesetzt:
#
#   $TEAM_MODEL_LOOP   = Team-Wert 'TEAM_MODEL_LOOP'   'sonnet'   Ralph, Harry, Marv, Frank
#   $TEAM_MODEL_STRONG = Team-Wert 'TEAM_MODEL_STRONG' 'opus'     Axel (und die Architekten-Sitzung)
#
# Fuer einen einzelnen Lauf reicht die Umgebung:
#   $env:TEAM_MODEL_LOOP = 'opus'; .\vollautomatik.cmd
#
# ALIAS ODER ID (BL-264): `sonnet`/`opus` loest die CLI auf — nach der
# Alias-Tabelle IHRER VERSION, nicht nach dem Abo. Im Feld fuhr eine aeltere
# CLI im PATH mit `sonnet` ein Modell hinter dem neuesten, 126 Rollenlaeufe
# lang. Seit CLI 2.1.354 (2026-12-21) meinen sie Sonnet 5.6 und Opus 5.6
# (Kit-BL-687). Wer ein Modell festnageln will, traegt die volle ID ein
# (`claude-sonnet-5-6`); eine CLI, die die ID noch nicht kennt, reicht sie mit
# einer Warnung durch. Welches Modell wirklich lief und welche CLI der Loop
# ruft, zeigt team-status (Abschnitt "Modell & CLI").

# --- Der Weg des Baus (BL-352, BL-354 Ebene 1) --------------------------------
# Wer die Stufen eines Plans baut. `entfernt` (Default): Ralph ueber die
# Agenten-CLI, wie bisher. `lokal`: je Stufe ein PROGRAMM, etwa eine Werkbank
# mit lokalem Modell. Der Loop ruft es statt der CLI und quittiert die Stufe
# ohne Promise: Exit 0 und mindestens ein neuer Commit. Ob das Programm die
# Abnahmetests unveraendert liess, prueft das Kit am Diff. Die Tests schreibt
# der Architekt VOR dem Bau nach <planstamm>/stufe-<N>/<ziel> — der Planstamm
# ist der Pfad der Plandatei ohne .md, das Ziel der Pfad im Repo —, rot am
# Stand vor der Stufe. Jeder andere Ausgang haelt den Loop mit Exit 47 an,
# ohne Rueckfall auf die CLI und ohne Rollback; der Mensch entscheidet nach
# dem Bericht des Programms. Im Ledger steht die Bauzeile mit 0 USD und
# `auth` `lokal`, Sekunden und Token im Quellenfeld.
#
# `openrouter` (Welle S3): dasselbe Programm ueber OpenRouter — das ist
# "entfernt" im local kit, nur in Ausnahmefaellen (Entscheid des Owners
# 2026-12-06). Sein Betrag zaehlt unter `api` und gegen den Deckel der Stufe.
#
# `gemischt` (die Auswahl je Stufe) kommt spaeter; die Startpruefung lehnt es
# heute ab wie jeden unbekannten Wert. Fuer EINEN Lauf ruft man den Weg zu,
# statt diese Zeile zu aendern: .\ralph.cmd --lokal, --openrouter oder
# --entfernt (ebenso halbautomatik, vollautomatik, fixphase und die Rollen).
# Kein Weg wechselt von selbst.
$TEAM_WEG_RALPH = Team-Wert 'TEAM_WEG_RALPH' 'entfernt'

# Der Befehl fuer `lokal` und `openrouter`, ausgefuehrt in der Wurzel des
# Repos; `{plan}` und `{stufe}` werden ersetzt (beide muessen darin stehen).
# In einfachen Anfuehrungszeichen eintragen, wie im Beispiel — die
# bash-Fassung zerbraeche die Platzhalter in ihrer Vorgabeform (Kit-BL-377),
# diese nicht. Die Werkbank des Kits (Skizze H, Welle S5a) legt
# `install -Lokal` nach team/werkbank/ und traegt diese Zeile am Ende der
# Datei ein:
#     $TEAM_PROGRAMM_BAU = Team-Wert 'TEAM_PROGRAMM_BAU' 'python team/werkbank/werkbank.py bau {plan} {stufe}'
# Ein anderes Programm geht genauso, etwa ein Klon daneben:
#     $TEAM_PROGRAMM_BAU = Team-Wert 'TEAM_PROGRAMM_BAU' 'python ..\werkbank\src\werkbank.py bau {plan} {stufe}'
$TEAM_PROGRAMM_BAU = Team-Wert 'TEAM_PROGRAMM_BAU' ''

# Wie lange das Programm je Stufe laufen darf, in Sekunden (Default 10800,
# drei Stunden). Das Programm hat eigene Fristen; diese schuetzt den Loop vor
# einem haengenden Programm. Gerissen heisst: nicht quittiert (Exit 47).
$TEAM_PROGRAMM_BAU_FRIST = Team-Wert 'TEAM_PROGRAMM_BAU_FRIST' '10800'

# --- Die Wege der Pruefrollen (BL-354, Welle S2) -----------------------------
# Wer sweept, fixt und ermittelt. `entfernt` (Default): Harry, Marv, Frank
# und Axel ueber die Agenten-CLI, wie bisher. `lokal`: das PROGRAMM der Rolle,
# etwa die Verben harry, marv, frank und axel einer Werkbank mit lokalem
# Modell. Der Einstieg der Rolle ruft es statt der CLI; das Programm schreibt
# Fundblock, Fix, CHANGELOG, Status und Akte und committet selbst. Das Kit
# prueft danach am Diff — Harry, Marv und Axel nur in Test- und Plan-Ordner,
# keine Abnahmetests angefasst, sauberer Baum — und bildet den Ausgang auf
# den der Rolle ab; bei Frank folgt der Dreisatz wie heute. Kein Rueckfall
# auf die CLI und kein Rollback: Was nicht quittiert ist, haelt mit Exit 47
# an. Exit 7 des Programms heisst bei Frank und Axel "an den Menschen" (46),
# bei Harry und Marv "gelaufen, ein Punkt an den Menschen" — der
# Abschlussbericht nennt ihn.
#
# Lokal nimmt ein Sweep seinen Fokus aus dem ```fokus-Zaun des Plans (Zeilen
# naht:, bewusst:, marv:), nicht aus TEAM_REDTEAM_FOCUS; den Stand
# (.harry-state, .marv-state) fuehrt das Kit. Die Werkbank liest feste Pfade:
# src/, tests/, plans/, plans/beutebuch.md, CHANGELOG.md mit "### Fixes",
# Franks Commit "fix(uat):", ihre Notizen unter notizen/ (in die .gitignore).
# Ein Projekt mit anderen Werten lehnt die Startpruefung ab, bis S5 die
# Pfade aus der Konfiguration nimmt. `openrouter` (Welle S3) ist dasselbe
# Programm ueber OpenRouter; den Betrag einer Pruefrolle nennt es nicht.
# Fuer EINEN Lauf: .\frank.cmd --openrouter (ebenso --lokal, --entfernt).
$TEAM_WEG_HARRY = Team-Wert 'TEAM_WEG_HARRY' 'entfernt'
$TEAM_WEG_MARV = Team-Wert 'TEAM_WEG_MARV' 'entfernt'
$TEAM_WEG_FRANK = Team-Wert 'TEAM_WEG_FRANK' 'entfernt'
$TEAM_WEG_AXEL = Team-Wert 'TEAM_WEG_AXEL' 'entfernt'

# Die Befehle fuer `lokal` und `openrouter`, ausgefuehrt in der Wurzel des
# Repos. Die Sweeps brauchen {plan} (der aktive Plan) und {von} (der Commit
# seit dem letzten Sweep), Frank und Axel {hm} (der Fund). In einfachen
# Anfuehrungszeichen eintragen, wie im Beispiel (Kit-BL-377). Die Werkbank
# des Kits traegt install -Lokal am Ende der Datei ein:
#     $TEAM_PROGRAMM_HARRY = Team-Wert 'TEAM_PROGRAMM_HARRY' 'python team/werkbank/werkbank.py harry --plan {plan} --von {von}'
#     $TEAM_PROGRAMM_MARV = Team-Wert 'TEAM_PROGRAMM_MARV' 'python team/werkbank/werkbank.py marv --plan {plan} --von {von}'
#     $TEAM_PROGRAMM_FRANK = Team-Wert 'TEAM_PROGRAMM_FRANK' 'python team/werkbank/werkbank.py frank {hm}'
#     $TEAM_PROGRAMM_AXEL = Team-Wert 'TEAM_PROGRAMM_AXEL' 'python team/werkbank/werkbank.py axel {hm}'
# Ein anderes Programm geht genauso, etwa eine Werkbank in src\:
#     $TEAM_PROGRAMM_HARRY = Team-Wert 'TEAM_PROGRAMM_HARRY' 'python src\werkbank.py harry --plan {plan} --von {von}'
#     $TEAM_PROGRAMM_MARV = Team-Wert 'TEAM_PROGRAMM_MARV' 'python src\werkbank.py marv --plan {plan} --von {von}'
#     $TEAM_PROGRAMM_FRANK = Team-Wert 'TEAM_PROGRAMM_FRANK' 'python src\werkbank.py frank {hm}'
#     $TEAM_PROGRAMM_AXEL = Team-Wert 'TEAM_PROGRAMM_AXEL' 'python src\werkbank.py axel {hm}'
$TEAM_PROGRAMM_HARRY = Team-Wert 'TEAM_PROGRAMM_HARRY' ''
$TEAM_PROGRAMM_MARV = Team-Wert 'TEAM_PROGRAMM_MARV' ''
$TEAM_PROGRAMM_FRANK = Team-Wert 'TEAM_PROGRAMM_FRANK' ''
$TEAM_PROGRAMM_AXEL = Team-Wert 'TEAM_PROGRAMM_AXEL' ''

# Wie lange ein Programm je Rollenlauf laufen darf, in Sekunden (Default
# 10800). Gerissen heisst: nicht quittiert (Exit 47).
$TEAM_PROGRAMM_ROLLEN_FRIST = Team-Wert 'TEAM_PROGRAMM_ROLLEN_FRIST' '10800'

# Wo das Programm je Anfrage eine JSON-Zeile mit seinen Token anhaengt — die
# Werkbank in notizen/protokoll.jsonl. Gezaehlt wird, was ein Lauf anhaengt;
# fehlt die Datei, nur die Trailer der Commits (*-Token:).
$TEAM_PROGRAMM_PROTOKOLL = Team-Wert 'TEAM_PROGRAMM_PROTOKOLL' 'notizen/protokoll.jsonl'

# Was das Kit dem Programm auf dem Weg `openrouter` in die Umgebung setzt —
# eine oder mehrere Zuweisungen NAME=WERT, Vorgabe der Schalter der Werkbank.
# Auf dem Weg `lokal` nimmt es dieselben Namen und OPENROUTER_API_KEY heraus:
# Ein stehengebliebener Schalter schickt keinen lokalen Lauf zu OpenRouter.
# Den Schluessel OPENROUTER_API_KEY bringt die Umgebung mit (Welle S3).
$TEAM_PROGRAMM_OPENROUTER = Team-Wert 'TEAM_PROGRAMM_OPENROUTER' 'WERKBANK_OPENROUTER=1'

# --- Der Weg des Architekten (BL-354, Welle S4) -------------------------------
# Wer plant, haertet aus und schliesst ab. `entfernt` (Default): Claude in der
# Sitzung des Menschen, wie bisher — .\architekt.cmd lehnt dann ab. `lokal`:
# das PROGRAMM des Architekten, etwa die Verben plan, aushaertung und
# abschluss einer Werkbank mit lokalem Modell; `openrouter` dasselbe Programm
# ueber OpenRouter. Gerufen wird es von Hand, je Verb ein Lauf:
#     .\architekt.cmd plan plans/team-kaskade-<N>-<name>/auftrag.md
#     .\architekt.cmd aushaertung plans/team-kaskade-<N>-<name>.md
#     .\architekt.cmd abschluss        (ohne Plan: der aktive aus .ralph-plan)
# Die Programme committen nicht. Das Kit prueft am Arbeitsbaum, was sie
# geschrieben haben (plan: Plan und Abnahmetests; aushaertung: Startsequenz
# und fehlende Abnahmetests; abschluss: das Abschluss-Doc und seine Fragen),
# und bucht jeden Lauf sofort als Architektenzeile unter Kaskade N — lokal
# 0 USD, ueber OpenRouter `api` mit unbekanntem Betrag. Frist und Protokoll
# wie bei den Pruefrollen (oben). Exit 7 des Programms heisst "offen, an den
# Menschen" (46). Kein Weg wechselt von selbst; ein Programm-Weg ohne
# Programm ist Exit 2. Fuer EINEN Lauf: --lokal, --openrouter, --entfernt.
$TEAM_WEG_ARCHITEKT = Team-Wert 'TEAM_WEG_ARCHITEKT' 'entfernt'

# Die Befehle je Verb, ausgefuehrt in der Wurzel des Repos: `plan` braucht
# {auftrag}, `aushaertung` und `abschluss` brauchen {plan}. In einfachen
# Anfuehrungszeichen eintragen, wie im Beispiel (Kit-BL-377). Die Werkbank des
# Kits traegt install -Lokal am Ende der Datei ein (--lokal laesst ihr Modell
# schreiben statt des Architekten in der Sitzung):
#     $TEAM_PROGRAMM_PLAN = Team-Wert 'TEAM_PROGRAMM_PLAN' 'python team/werkbank/werkbank.py plan {auftrag}'
#     $TEAM_PROGRAMM_AUSHAERTUNG = Team-Wert 'TEAM_PROGRAMM_AUSHAERTUNG' 'python team/werkbank/werkbank.py aushaertung {plan} --lokal'
#     $TEAM_PROGRAMM_ABSCHLUSS = Team-Wert 'TEAM_PROGRAMM_ABSCHLUSS' 'python team/werkbank/werkbank.py abschluss {plan} --lokal'
# Ein anderes Programm geht genauso, etwa eine Werkbank in src\:
#     $TEAM_PROGRAMM_PLAN = Team-Wert 'TEAM_PROGRAMM_PLAN' 'python src\werkbank.py plan {auftrag}'
#     $TEAM_PROGRAMM_AUSHAERTUNG = Team-Wert 'TEAM_PROGRAMM_AUSHAERTUNG' 'python src\werkbank.py aushaertung {plan} --lokal'
#     $TEAM_PROGRAMM_ABSCHLUSS = Team-Wert 'TEAM_PROGRAMM_ABSCHLUSS' 'python src\werkbank.py abschluss {plan} --lokal'
$TEAM_PROGRAMM_PLAN = Team-Wert 'TEAM_PROGRAMM_PLAN' ''
$TEAM_PROGRAMM_AUSHAERTUNG = Team-Wert 'TEAM_PROGRAMM_AUSHAERTUNG' ''
$TEAM_PROGRAMM_ABSCHLUSS = Team-Wert 'TEAM_PROGRAMM_ABSCHLUSS' ''

# --- Budget (Defaults aus dem Feld, HM-32/BL-30) ------------------------------
# Soft-Cap gilt fuer alle Rollen (nur Hinweis bei Frank/Axel), Hard-Cap bricht ab.
# Zu tiefe Pro-Fall-Caps VERVIELFACHEN die Kosten, statt zu sparen — sie werfen
# teure, aber plausible Fixes per Rollback weg. Lieber grosszuegig ansetzen.
$TEAM_ROLE_BUDGET_USD  = Team-Wert 'TEAM_ROLE_BUDGET_USD'  '20'
$TEAM_ROLE_HARDCAP_USD = Team-Wert 'TEAM_ROLE_HARDCAP_USD' '40'

# --- Domaenen -----------------------------------------------------------------
# Kostenkonten: Unter welchen Namen die Ausgaben im Ledger gebucht werden.
# EIN Name ist der Normalfall (BL-9). Jeder Kostenabschluss bucht auf GENAU
# EINE Domaene; mehrere Namen heissen also: nach jedem Lauf entscheiden, wohin
# er gehoert — auch wenn er mehrere Bereiche beruehrt hat.
$TEAM_DOMAENEN = Team-Wert 'TEAM_DOMAENEN' '{{DOMAENEN}}'
# Die Python-Werkzeuge lesen sie aus der Umgebung — dieselbe Zusicherung wie
# das `export` in der Bash-Fassung.
$env:TEAM_DOMAENEN = $TEAM_DOMAENEN
# BL-209: siehe die bash-Fassung — die Python-Werkzeuge suchen die Plandatei
# einer Kaskade im konfigurierten Ordner, nicht im verdrahteten "plans".
$env:TEAM_PLAN_ORDNER = $TEAM_PLAN_ORDNER

# --- Ledger -------------------------------------------------------------------
# Committete Kostenbasis. NICHT in .gitignore aufnehmen.
$TEAM_LEDGER = Team-Wert 'TEAM_LEDGER' '.budget-ledger'

# --- Abgeleitet: Read-Only-Whitelist fuer Guard Linie 3 -----------------------
# Regex der Pfade, die Harry/Marv schreiben duerfen. Axel bekommt nur den
# Plan-Ordner (enger, siehe axel.ps1). Die Muster nennen SCHRAEGSTRICHE, weil
# git seine Pfade so ausgibt — auch unter Windows.
# --- Preise (BL-211) ----------------------------------------------------------
# Projektlokale Uebersteuerung der Preistabelle in team/tools/kosten.py.
# Format: "<modell>=<usd je Mio Input-Token>", getrennt durch Leerzeichen oder
# Komma:
#
#     $TEAM_PREISE = 'claude-sonnet-5-6=2.00 claude-opus-5-6=4.00'
#
# WARUM ES DAS GIBT: Die Tabelle im Kit ist EINE Zahl je Modell fuer ALLE
# Installationen — und im Feld war sie fuer zwei Projekte gleichzeitig nicht
# richtig (BL-211: 78 von 79 Laeufen 33,3 % daneben, jede Buchung blockiert,
# waehrend derselbe Satz einem anderen Projekt genau passt). Beide Felder
# haben recht: Sie rechnen gegen verschiedene Vertraege ab.
#
# Leer lassen, solange die Selbsteichung "Preistabelle geeicht" meldet. Erst
# ein DURCHGAENGIGER Versatz gehoert hierher; ein einzelner Ausreisser sagt
# nichts ueber die Tabelle (BL-213/BL-218).
$TEAM_PREISE = Team-Wert 'TEAM_PREISE' ''
$env:TEAM_PREISE = $TEAM_PREISE   # die Python-Werkzeuge lesen sie aus der Umgebung

# --- Laufzeit-Belege (BL-325) -------------------------------------------------
# Fuer Projekte, deren Verhalten sich erst im LAUFENDEN Programm zeigt: ein
# Spiel, eine App im Emulator oder auf dem Geraet, eine Oberflaeche. Der
# Smoke-Test prueft dort nur, was statisch pruefbar ist — was das Programm tut,
# sah bisher nur der Mensch, und er wurde zum Debugger: Werte am Bildschirm
# ablesen, beschreiben, wiederholen.
#
# Hier steht in einem Satz, WO das laufende Programm seine Belege schreibt:
#
#     $TEAM_LAUFZEIT_BELEG = 'Log der Engine unter logs\engine.log'
#     $TEAM_LAUFZEIT_BELEG = 'adb logcat -s MeinSpiel, Emulator ohne Fenster'
#
# Gesetzt, bauen Ralph und Frank an jedem Entscheidungspunkt eine Logzeile mit
# Auswerteregel ein, das Red Team sucht Laufzeitbehauptungen ohne Beleg, und
# der Architekt plant Abnahmen aus dem Log statt vom Bildschirm. Der Mensch
# beobachtet und beraet — Look and Feel, Entscheidungen. Leer lassen, wenn
# Tests und Smoke-Test das Verhalten zeigen. Das Verfahren steht im Kit-Repo
# unter doku\laufzeit-belege.md.
$TEAM_LAUFZEIT_BELEG = Team-Wert 'TEAM_LAUFZEIT_BELEG' ''

# BL-375: Die Auswerteregel und das Praefix ihrer Logzeilen (optional, nur mit
# TEAM_LAUFZEIT_BELEG sinnvoll). Im Feld aenderten drei Fixe einer Fix-Phase,
# was im Log steht, und keiner zog die Regel nach, die das Log auswertet —
# jeder Fix gruen, die Regel meldete danach falsche Gruende. Gesetzt meldet
# Franks Quittung einen Hinweis, wenn sein Fix eine Zeile mit dem Praefix im
# Produktivcode hinzufuegt oder aendert und die Regel nicht beruehrt. Beide
# leer = keine Pruefung.
#
#     $TEAM_LAUFZEIT_AUSWERTUNG = 'tools/joblog_auswerten.py'
#     $TEAM_LAUFZEIT_PRAEFIX = '[BELEG]'
$TEAM_LAUFZEIT_AUSWERTUNG = Team-Wert 'TEAM_LAUFZEIT_AUSWERTUNG' ''
$TEAM_LAUFZEIT_PRAEFIX = Team-Wert 'TEAM_LAUFZEIT_PRAEFIX' ''

$TEAM_WHITELIST_REDTEAM = Team-Wert 'TEAM_WHITELIST_REDTEAM' `
    ("^(" + $TEAM_TEST_ORDNER.TrimEnd('/') + "/|" + $TEAM_PLAN_ORDNER.TrimEnd('/') + "/)")
$TEAM_WHITELIST_AXEL = Team-Wert 'TEAM_WHITELIST_AXEL' `
    ("^" + $TEAM_PLAN_ORDNER.TrimEnd('/') + "/")
