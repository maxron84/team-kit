#!/usr/bin/env bash
# Bahn: bash | Gegenstueck: team.config.ps1
# team.config.sh — alle projektspezifischen Werte des T.E.A.M. an EINER Stelle.
#
# Wird von team/lib.sh gesourct, also von jedem Rollen-Skript. Änderungen hier
# wirken sofort in allen Rollen — kein erneutes Installieren nötig.
#
# Diese Datei gehört INS GIT des Zielprojekts (sie enthält keine Geheimnisse).
# Geheimnisse (API-Key) liegen unter ~/.config/claude-team/, siehe team/lib.sh.

# --- Projekt ------------------------------------------------------------------
# Name des Projekts/Repos — erscheint in Berichten und Ledger-Notizen.
TEAM_PROJEKT="${TEAM_PROJEKT:-{{PROJEKTNAME}}}"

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
TEAM_FELD_KUERZEL="${TEAM_FELD_KUERZEL:-}"

# --- Pfade --------------------------------------------------------------------
# Produktivcode: das, was Harry, Marv und Axel NIEMALS anfassen dürfen.
# Der abschließende Schrägstrich ist egal — er wird unten vereinheitlicht.
TEAM_PRODUKTIVCODE="${TEAM_PRODUKTIVCODE:-{{PRODUKTIVCODE}}}"

# Test-Ordner: hier dürfen Red Team und Frank Reproducer ablegen.
#
# DIE KOPPLUNG, DIE HIER STEHEN MUSS (`Kit-BL-169`): Der Testordner muss dort
# liegen, wo DEIN Testläufer sucht, und der Dateiname so heißen, dass er ihn
# nimmt. Beides ist stackabhängig, und beides fällt sonst LAUTLOS aus:
#   * pytest findet die Dateien am PFAD — `src/` + `tests/` trägt.
#   * Dart/Flutter sammelt ausschließlich INNERHALB des Pakets und
#     ausschließlich unterhalb von `test/`. Liegt das Paket unter `src/`,
#     liegt `tests/` außerhalb davon und wird nie gelesen. Dieselbe Bauart
#     bei Cargo (`tests/` relativ zu `Cargo.toml`), Go (Paketverzeichnis)
#     und Gradle (`src/test/`).
#   * Der Läufer nimmt oft nur ein NAMENSMUSTER: `_test.dart`, `_test.go`.
#     Die Kit-Konvention `test_hm<nr>_<stichwort>.py` buchstabengetreu auf
#     Dart übertragen ergibt `test_hm36_foo.dart` — einen Namen, den der
#     Läufer ignoriert. Pass das Muster im Beutebuch-Format mit an.
# Die Folge ist in beiden Hälften dieselbe und schlimmer als ein Fehler:
# Franks regelkonform abgelegter Reproducer wird NIE ausgeführt, der
# Smoke-Test bleibt grün, das Beutebuch zeigt einen Fund mit Reproducer —
# geprüft wird nichts.
TEAM_TEST_ORDNER="${TEAM_TEST_ORDNER:-{{TEST_ORDNER}}}"

# Plan-Ordner: Kaskaden-Pläne, Beutebuch, Ermittlungsakten, Roadmap, Backlog.
TEAM_PLAN_ORDNER="${TEAM_PLAN_ORDNER:-{{PLAN_ORDNER}}}"

# Schreibweise vereinheitlichen: Ordner enden IMMER auf genau einen Schrägstrich,
# egal wie sie oben eingetragen wurden. Alles Weitere darf sich darauf verlassen.
TEAM_PRODUKTIVCODE="${TEAM_PRODUKTIVCODE%/}/"
TEAM_TEST_ORDNER="${TEAM_TEST_ORDNER%/}/"
TEAM_PLAN_ORDNER="${TEAM_PLAN_ORDNER%/}/"
# BL-209: Die Python-Werkzeuge suchen die Plandatei einer Kaskade darin
# (`kaskade_beginn`, Grundlage des Zeitraum-Abgleichs aus BL-45 und der
# P1b-Pruefung aus BL-27). Ohne diesen Export nahmen sie "plans" an — in einem
# Projekt mit anderem Ordner fanden sie nie etwas und schwiegen dazu.
export TEAM_PLAN_ORDNER

# --- Prüfumfang außerhalb des Produktivcode-Ordners (BL-52) -------------------
# Leerliste von Dateien UND Ordnern, die zum Prüfumfang des Red Teams gehören,
# aber nicht unter TEAM_PRODUKTIVCODE liegen: Einstiegspunkt in der Repo-Wurzel,
# Build- und Deploy-Skripte. Beispiel: "main.py bin/ deploy/".
#
# In einem frisch angelegten Projekt bleibt der Wert LEER — dort liegt alles
# unter TEAM_PRODUKTIVCODE, und die Annahme trägt. In einer gewachsenen
# Codebasis ist er der Unterschied zwischen „src/ ist sauber" und „das Projekt
# ist geprüft": Der Code, der als erstes läuft, liegt dort regelmäßig daneben
# und wurde bis 2.6.0 nie angegriffen, ohne dass es jemandem auffiel.
#
# WICHTIG — das erweitert den PRÜFUMFANG, nicht die Schreibrechte: Diese Pfade
# sind für Harry, Marv und Axel genauso tabu wie TEAM_PRODUKTIVCODE. Die
# Guard-Whitelist unten bleibt unverändert (nur Test- und Plan-Ordner).
# KEIN abschließender Schrägstrich nötig; die Liste wird nicht normalisiert,
# weil sie auch einzelne Dateien enthalten darf.
TEAM_WEITERER_CODE="${TEAM_WEITERER_CODE:-{{WEITERER_CODE}}}"

# --- Bestand in der Schreibzone der Read-Only-Rollen (BL-51) ------------------
# Test- und Plan-Ordner sind die EINZIGEN Pfade, die Harry, Marv und Axel
# schreiben dürfen (siehe Whitelist unten) — dort schlägt der Guard also nicht
# an. Zog das Team in eine gewachsene Codebasis ein, lagen in diesen Ordnern
# schon fremde Dateien: eine gewachsene Testsuite, fachliche Dokumente.
#
# Was hier steht, nennen die Rollen-Prompts ausdrücklich als fremdes Eigentum:
# neue Dateien anlegen ja, Bestehendes ändern oder löschen nein. Das ist eine
# PROMPT-Auflage, keine Mechanik — der Guard kann es nicht erzwingen, weil die
# Pfade auf seiner Whitelist stehen. Wer die Mechanik will, gibt dem Team einen
# eigenen, leeren Plan-Ordner (z. B. team-plans/).
#
# Leerliste, vom Installer beim Einzug gefüllt (bis zu zwölf Einträge, dann
# gekürzt — der Prompt ergänzt ohnehin „und alles, was du dort nicht selbst
# angelegt hast"). Leer = der Ordner war leer, der Normalfall im neuen Projekt.
# Von Hand nachtragen ist ausdrücklich erlaubt. Dateinamen mit Leerzeichen
# werden nicht unterstützt.
TEAM_TEST_ORDNER_BESTAND="${TEAM_TEST_ORDNER_BESTAND:-{{TEST_BESTAND}}}"
TEAM_PLAN_ORDNER_BESTAND="${TEAM_PLAN_ORDNER_BESTAND:-{{PLAN_BESTAND}}}"

# --- Rohmaterial des Stakeholders (BL-263) ------------------------------------
# Der Eingang des Menschen: Leerliste von Ordnern, in die NUR der Stakeholder
# ablegt — Notizen, Vorlagen, Datenauszüge (`raw/`), Web-Clippings
# (`Clippings/`). Für JEDE Rolle nur lesbar, auch für Ralph und Frank. `raw/`
# legt der Installer an; `Clippings/` taucht auf, sobald dort abgelegt wird.
#
# Nicht versioniert (gitignore-Fragment): Git, der Guard und jeder Rollback
# sehen die Ordner nicht. Zusätzlich fasst der Rücksetzweg
# (team_pfade_zuruecksetzen) keinen Pfad darunter an, und ein Schnappschuss beim
# Rollenstart macht jeden Schreibzugriff sichtbar — gemeldet, nie rückgängig
# gemacht, weil nicht zu unterscheiden ist, ob die Rolle oder der Mensch ihn
# verändert hat. Wer einen Ordner umbenennt oder ergänzt, zieht die Zeile im
# .gitignore mit. Ordnernamen mit Leerzeichen werden nicht unterstützt.
TEAM_ROHMATERIAL_ORDNER="${TEAM_ROHMATERIAL_ORDNER:-raw/ Clippings/}"

# Abgeleitete Pfade — nur ändern, wenn die Struktur wirklich abweicht.
TEAM_BEUTEBUCH="${TEAM_BEUTEBUCH:-${TEAM_PLAN_ORDNER}beutebuch.md}"
TEAM_ERMITTLUNGSAKTEN="${TEAM_ERMITTLUNGSAKTEN:-${TEAM_PLAN_ORDNER}ermittlungsakten}"
TEAM_ROADMAP="${TEAM_ROADMAP:-${TEAM_PLAN_ORDNER}roadmap-skizzen.md}"
TEAM_BACKLOG="${TEAM_BACKLOG:-${TEAM_PLAN_ORDNER}backlog.md}"
TEAM_CHANGELOG="${TEAM_CHANGELOG:-CHANGELOG.md}"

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
# BL-153: Bis einschliesslich 2.12.0 stand der Pfad als ~/Source/team-kit in der Prosa der
# Backlog-Vorlage und im Briefing des Architekten — also fest verdrahtet auf
# die Ablage EINER Maschine. Wer woandershin geklont hatte, bekam eine
# Anweisung, die ins Leere zeigt; ein fremder Nutzer ohnehin. Der Wert steht
# deshalb hier, wo ihn ein Mensch korrigieren kann, und das Werkzeug sucht
# zusaetzlich die ueblichen Orte ab, falls er nicht stimmt.
#
# Leer ist erlaubt: Dann sucht das Werkzeug allein, und wenn es nichts findet,
# legt es die Meldung als Datei im Projekt ab, statt sie zu verlieren.
TEAM_KIT_PFAD="${TEAM_KIT_PFAD:-{{KIT_PFAD}}}"

# --- Verifikation -------------------------------------------------------------
# DER kritische Wert: der eine Befehl, mit dem eine Rolle feststellt, dass das
# Projekt heil ist. Ralph kann ohne ihn keine Stufe abschließen, Frank keinen
# Fix verifizieren.
#
# Ist er leer, lassen die Rollen den Smoke-Test-Schritt aus und melden das im
# Prompt als offenen Punkt — das Team läuft, aber ohne Sicherheitsnetz.
# Das ist ein Zustand für Tag 1, kein Dauerzustand.
#
# BL-149: Hier stand als Vorbelegung der Satz "TODO: noch keiner — Stufe 1 der
# ersten Kaskade". Er war gut gemeint und hat jede erste Kaskade beschädigt:
# Ein nicht-leerer Wert ist für die Weichen oben ein KONFIGURIERTER Befehl, und
# der Satz landete wörtlich im Prompt der Rollen, in der Werkzeug-Allowlist des
# Red Teams und in der Selbstprüfung, die ihn AUSFÜHRTE (Exit 127, "ist ROT").
# Der Hinweis steht deshalb hier im Kommentar, wo er niemanden ausführt:
# Trägt Stufe 1 der ersten Kaskade den echten Prüfbefehl ein, kommt er unten
# in die Zeile.
TEAM_SMOKE_TEST="${TEAM_SMOKE_TEST:-{{SMOKE_TEST_KONFIG}}}"

# BL-207: Wie lange dieser Befehl im VORDERGRUND laufen darf. Die Zahl steht
# im Prompt jeder bauenden Rolle — sie ist der Grund, warum die Rolle das
# Zeitlimit ihres Werkzeugs hochsetzt, statt in den Hintergrund auszuweichen.
# Jede Suite waechst; ab dem Tag, an dem sie die Vordergrundgrenze des
# Werkzeugs (120 s) reisst, laeuft jede bauende Rolle sonst regelmaessig in
# den vierten Ausgang (BL-41). Leer lassen heisst: der Bibliotheks-Default.
TEAM_SMOKE_TEST_TIMEOUT="${TEAM_SMOKE_TEST_TIMEOUT:-600}"

# BL-232: Der schnelle STUFEN-Befehl (optional). Waechst die Suite, erfindet
# sonst jedes Projekt selbst eine schnelle Fassung — und schwaecht dabei
# unbemerkt die Stufenverifikation. Gesetzt verifizieren die Rollen JE STUFE
# mit diesem Befehl, und die Vollautomatik faehrt TEAM_SMOKE_TEST (die volle
# Suite) verbindlich am Ende der Bauphase und der Fix-Phase; ist sie dort rot,
# endet der Lauf mit dem roten Gate (Exit 44). Leer = wie bisher, jede Stufe
# mit TEAM_SMOKE_TEST — und am Ende der Fix-Phase laeuft die volle Suite
# trotzdem, sobald die Fix-Phase committet hat (BL-341).
TEAM_SMOKE_TEST_SCHNELL="${TEAM_SMOKE_TEST_SCHNELL:-}"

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
TEAM_EINZELTEST="${TEAM_EINZELTEST:-{{EINZELTEST_KONFIG}}}"

# BL-300: Die Zielstand-Pruefung (optional). Prueft, ob das, woran geprueft
# wird — Geraet, Emulator, installierte Fassung —, der Stand ist, der eben
# gebaut wurde. Im Feld lag vor einer entscheidenden Handpruefung noch der Bau
# von vor der Kaskade auf dem Emulator, daneben ein Zwilling unter der alten
# Kennung; headless unsichtbar. Gesetzt ruft die bauende Rolle den Befehl nach
# jeder Aenderung an baubarem Code selbst auf, und die Vollautomatik meldet
# sein Ergebnis am Ende des Laufs. Exit 0 = Ziel und Bau stimmen ueberein.
TEAM_ZIELSTAND_PRUEFUNG="${TEAM_ZIELSTAND_PRUEFUNG:-}"

# --- Commit-Konventionen ------------------------------------------------------
TEAM_FIX_PRAEFIX="${TEAM_FIX_PRAEFIX:-fix(uat)}"
TEAM_FEAT_PRAEFIX="${TEAM_FEAT_PRAEFIX:-feat}"

# --- Werkzeuge der Team-Infrastruktur ------------------------------------------
# Die Team-Werkzeuge liegen unter team/tools/ und sind in Python geschrieben.
# Python ist damit eine Abhängigkeit der TEAM-INFRASTRUKTUR — auf einer Ebene
# mit git, flock und der Agenten-CLI. Das PROJEKT bleibt davon unberührt: ein
# Rust-Projekt bleibt ein reines Rust-Projekt, in dem ein Werkzeugordner liegt.
#
# BL-131: Wie der Interpreter HEISST, entscheidet die Maschine, nicht diese
# Datei. Unter Windows legen weder python.org noch winget ein python3.exe an;
# was dort unter dem Namen antwortet, ist der App-Execution-Alias aus dem
# Microsoft Store — er startet den Store und meldet "Python was not found".
# Der Installer trägt hier ein, was er auf DIESER Maschine gefunden hat.
TEAM_PYTHON="${TEAM_PYTHON:-{{PYTHON}}}"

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
TEAM_CLAUDE_BIN="${TEAM_CLAUDE_BIN:-{{CLAUDE_BIN}}}"
TEAM_BEUTEBUCH_TOOL="${TEAM_BEUTEBUCH_TOOL:-$TEAM_PYTHON team/tools/beutebuch.py}"
TEAM_KOSTEN_TOOL="${TEAM_KOSTEN_TOOL:-$TEAM_PYTHON team/tools/kosten.py}"

# --- Angriffsfläche des Red Teams (BL-20) -------------------------------------
# Der ausgelieferte Grundauftrag von Harry und Marv beschreibt die METHODE, nicht
# deinen Stack — er behauptet bewusst nichts über dein Projekt. Wer die
# Angriffsfläche in einem Satz benennen kann, holt hier deutlich mehr heraus:
# Im Feld fand derselbe Sweep über denselben Code mit passendem Auftrag einen
# Fund, den er ohne ihn nicht sah.
#
# Beispiele: "Level-Dateien und Speicherstände kommen von der Platte und sind
# nicht vertrauenswürdig" · "Alle Eingänge sind HTTP-Handler unter api/" ·
# "Der Prozess liest Sensordaten über die serielle Schnittstelle".
#
# Diese Werte stehen hier und nicht in harry.sh/marv.sh, weil `install.sh
# --update` diese Datei bewusst überleben lässt — eine Anpassung im Skript wäre
# beim nächsten Update weg. Leer lassen ist in Ordnung; dann gilt der
# stack-neutrale Default.
#
# NICHT zu verwechseln mit TEAM_REDTEAM_FOCUS: Der ist der Fokus EINER Kaskade
# (Umgebungsvariable, gilt für einen Lauf). Diese beiden sind der stehende
# Grundauftrag des Projekts.
TEAM_REDTEAM_AUFTRAG_HARRY="${TEAM_REDTEAM_AUFTRAG_HARRY:-}"
TEAM_REDTEAM_AUFTRAG_MARV="${TEAM_REDTEAM_AUFTRAG_MARV:-}"

# --- Modellstufen -------------------------------------------------------------
# Die Rollen-Skripte kennen KEINE Modellnamen, sondern zwei Stufen. Beide haben
# ihren Default in team/lib.sh und sind hier bewusst NICHT gesetzt — wer sie
# einträgt, überschreibt die Kit-Defaults dauerhaft für dieses Projekt:
#
#   TEAM_MODEL_LOOP="${TEAM_MODEL_LOOP:-sonnet}"    Ralph, Harry, Marv, Frank
#   TEAM_MODEL_STRONG="${TEAM_MODEL_STRONG:-opus}"  Axel (und die Architekten-
#                                                   Sitzung, die du selbst führst)
#
# Für einen einzelnen Lauf reicht die Umgebung:
#   TEAM_MODEL_LOOP=opus ./vollautomatik.sh
#
# ALIAS ODER ID (BL-264): `sonnet`/`opus` loest die CLI auf — nach der
# Alias-Tabelle IHRER VERSION, nicht nach dem Abo. Im Feld fuhr eine aeltere
# CLI im PATH mit `sonnet` ein Modell hinter dem neuesten, 126 Rollenlaeufe
# lang. Seit CLI 2.1.354 (2026-12-21) meinen sie Sonnet 5.6 und Opus 5.6
# (Kit-BL-687). Wer ein Modell festnageln will, traegt die volle ID ein
# (`claude-sonnet-5-6`); eine CLI, die die ID noch nicht kennt, reicht sie mit
# einer Warnung durch. Welches Modell wirklich lief und welche CLI der Loop
# ruft, zeigt team-status (Abschnitt "Modell & CLI").
#
# Die Stufen sind Absicht, nicht Zufall: Die schwache trägt die Masse der
# Aufrufe und damit der Kosten. Sie ist zugleich die Stelle, an der ein anderes
# Modell — künftig auch ein lokales — zuerst eingewechselt wird. Vorausgesetzt
# wird kein bestimmtes Modell, sondern Fähigkeit: große Regeldatei tragen,
# Werkzeuge zuverlässig aufrufen, das Promise-Protokoll bis zum Ende
# durchhalten, ohne Rückfragen arbeiten. Näheres im README des Kits, Abschnitt
# „Modelle".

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
# statt diese Zeile zu aendern: ./ralph.sh --lokal, --openrouter oder
# --entfernt (ebenso halbautomatik, vollautomatik, fixphase und die Rollen).
# Kein Weg wechselt von selbst.
TEAM_WEG_RALPH="${TEAM_WEG_RALPH:-entfernt}"

# Der Befehl fuer `lokal` und `openrouter`, ausgefuehrt in der Wurzel des
# Repos; `{plan}` und `{stufe}` werden ersetzt (beide muessen darin stehen).
# Als EINFACHE Zuweisung eintragen, wie im Beispiel — nicht in die
# Vorgabeform der Zeile darunter: bash beendet "${NAME:-…}" an der ersten
# "}", und aus "bau {plan} {stufe}" wuerde "bau {plan {stufe}}" (Kit-BL-377).
# Die Werkbank des Kits (Skizze H, Welle S5a) legt `install --lokal` nach
# team/werkbank/ und traegt diese Zeile am Ende der Datei ein:
#     TEAM_PROGRAMM_BAU="$TEAM_PYTHON team/werkbank/werkbank.py bau {plan} {stufe}"
# Ein anderes Programm geht genauso, etwa ein Klon daneben:
#     TEAM_PROGRAMM_BAU="python3 ../werkbank/src/werkbank.py bau {plan} {stufe}"
TEAM_PROGRAMM_BAU="${TEAM_PROGRAMM_BAU:-}"

# Wie lange das Programm je Stufe laufen darf, in Sekunden (Default 10800,
# drei Stunden). Das Programm hat eigene Fristen; diese schuetzt den Loop vor
# einem haengenden Programm. Gerissen heisst: nicht quittiert (Exit 47).
TEAM_PROGRAMM_BAU_FRIST="${TEAM_PROGRAMM_BAU_FRIST:-10800}"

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
# (.harry-state, .marv-state) fuehrt das Kit. Die Werkbank des Kits
# (install --lokal, Welle S5b) nimmt ihre Pfade aus dieser Datei; sie braucht
# CHANGELOG mit "### Fixes" und ihre Notizen unter notizen/ (in die
# .gitignore). Ein anderes Programm mit festen Pfaden (wie die Werkbank aus
# Feld H: src/, tests/, plans/, "fix(uat):") prueft die Startpruefung gegen
# diese Werte und lehnt Abweichungen ab. `openrouter` (Welle S3) ist dasselbe
# Programm ueber OpenRouter; den Betrag einer Pruefrolle nennt es nicht.
# Fuer EINEN Lauf: ./frank.sh --openrouter (ebenso --lokal, --entfernt).
TEAM_WEG_HARRY="${TEAM_WEG_HARRY:-entfernt}"
TEAM_WEG_MARV="${TEAM_WEG_MARV:-entfernt}"
TEAM_WEG_FRANK="${TEAM_WEG_FRANK:-entfernt}"
TEAM_WEG_AXEL="${TEAM_WEG_AXEL:-entfernt}"

# Die Befehle fuer `lokal` und `openrouter`, ausgefuehrt in der Wurzel des
# Repos. Die Sweeps brauchen {plan} (der aktive Plan) und {von} (der Commit
# seit dem letzten Sweep), Frank und Axel {hm} (der Fund). Als EINFACHE
# Zuweisung eintragen, wie im Beispiel — in der Vorgabeform "${NAME:-…}"
# zerbraeche bash die Platzhalter an der ersten "}" (Kit-BL-377). Die
# Werkbank des Kits traegt install --lokal am Ende der Datei ein:
#     TEAM_PROGRAMM_HARRY="$TEAM_PYTHON team/werkbank/werkbank.py harry --plan {plan} --von {von}"
#     TEAM_PROGRAMM_MARV="$TEAM_PYTHON team/werkbank/werkbank.py marv --plan {plan} --von {von}"
#     TEAM_PROGRAMM_FRANK="$TEAM_PYTHON team/werkbank/werkbank.py frank {hm}"
#     TEAM_PROGRAMM_AXEL="$TEAM_PYTHON team/werkbank/werkbank.py axel {hm}"
# Ein anderes Programm geht genauso, etwa eine Werkbank in src/:
#     TEAM_PROGRAMM_HARRY="python3 src/werkbank.py harry --plan {plan} --von {von}"
#     TEAM_PROGRAMM_MARV="python3 src/werkbank.py marv --plan {plan} --von {von}"
#     TEAM_PROGRAMM_FRANK="python3 src/werkbank.py frank {hm}"
#     TEAM_PROGRAMM_AXEL="python3 src/werkbank.py axel {hm}"
TEAM_PROGRAMM_HARRY="${TEAM_PROGRAMM_HARRY:-}"
TEAM_PROGRAMM_MARV="${TEAM_PROGRAMM_MARV:-}"
TEAM_PROGRAMM_FRANK="${TEAM_PROGRAMM_FRANK:-}"
TEAM_PROGRAMM_AXEL="${TEAM_PROGRAMM_AXEL:-}"

# Wie lange ein Programm je Rollenlauf laufen darf, in Sekunden (Default
# 10800). Gerissen heisst: nicht quittiert (Exit 47).
TEAM_PROGRAMM_ROLLEN_FRIST="${TEAM_PROGRAMM_ROLLEN_FRIST:-10800}"

# Wo das Programm je Anfrage eine JSON-Zeile mit seinen Token anhaengt — die
# Werkbank in notizen/protokoll.jsonl. Gezaehlt wird, was ein Lauf anhaengt;
# fehlt die Datei, nur die Trailer der Commits (*-Token:).
TEAM_PROGRAMM_PROTOKOLL="${TEAM_PROGRAMM_PROTOKOLL:-notizen/protokoll.jsonl}"

# Was das Kit dem Programm auf dem Weg `openrouter` in die Umgebung setzt —
# eine oder mehrere Zuweisungen NAME=WERT, Vorgabe der Schalter der Werkbank.
# Auf dem Weg `lokal` nimmt es dieselben Namen und OPENROUTER_API_KEY heraus:
# Ein stehengebliebener Schalter schickt keinen lokalen Lauf zu OpenRouter.
# Den Schluessel OPENROUTER_API_KEY bringt die Umgebung mit (Welle S3).
TEAM_PROGRAMM_OPENROUTER="${TEAM_PROGRAMM_OPENROUTER:-WERKBANK_OPENROUTER=1}"

# --- Der Weg des Architekten (BL-354, Welle S4) -------------------------------
# Wer plant, haertet aus und schliesst ab. `entfernt` (Default): Claude in der
# Sitzung des Menschen, wie bisher — ./architekt.sh lehnt dann ab. `lokal`:
# das PROGRAMM des Architekten, etwa die Verben plan, aushaertung und
# abschluss einer Werkbank mit lokalem Modell; `openrouter` dasselbe Programm
# ueber OpenRouter. Gerufen wird es von Hand, je Verb ein Lauf:
#     ./architekt.sh plan plans/team-kaskade-<N>-<name>/auftrag.md
#     ./architekt.sh aushaertung plans/team-kaskade-<N>-<name>.md
#     ./architekt.sh abschluss        (ohne Plan: der aktive aus .ralph-plan)
# Die Programme committen nicht. Das Kit prueft am Arbeitsbaum, was sie
# geschrieben haben (plan: Plan und Abnahmetests; aushaertung: Startsequenz
# und fehlende Abnahmetests; abschluss: das Abschluss-Doc und seine Fragen),
# und bucht jeden Lauf sofort als Architektenzeile unter Kaskade N — lokal
# 0 USD, ueber OpenRouter `api` mit unbekanntem Betrag. Frist und Protokoll
# wie bei den Pruefrollen (oben). Exit 7 des Programms heisst "offen, an den
# Menschen" (46). Kein Weg wechselt von selbst; ein Programm-Weg ohne
# Programm ist Exit 2. Fuer EINEN Lauf: --lokal, --openrouter, --entfernt.
TEAM_WEG_ARCHITEKT="${TEAM_WEG_ARCHITEKT:-entfernt}"

# Die Befehle je Verb, ausgefuehrt in der Wurzel des Repos: `plan` braucht
# {auftrag}, `aushaertung` und `abschluss` brauchen {plan}. Als EINFACHE
# Zuweisung eintragen, wie im Beispiel (Kit-BL-377). Die Werkbank des Kits
# traegt install --lokal am Ende der Datei ein (--lokal laesst ihr Modell
# schreiben statt des Architekten in der Sitzung):
#     TEAM_PROGRAMM_PLAN="$TEAM_PYTHON team/werkbank/werkbank.py plan {auftrag}"
#     TEAM_PROGRAMM_AUSHAERTUNG="$TEAM_PYTHON team/werkbank/werkbank.py aushaertung {plan} --lokal"
#     TEAM_PROGRAMM_ABSCHLUSS="$TEAM_PYTHON team/werkbank/werkbank.py abschluss {plan} --lokal"
# Ein anderes Programm geht genauso, etwa eine Werkbank in src/:
#     TEAM_PROGRAMM_PLAN="python3 src/werkbank.py plan {auftrag}"
#     TEAM_PROGRAMM_AUSHAERTUNG="python3 src/werkbank.py aushaertung {plan} --lokal"
#     TEAM_PROGRAMM_ABSCHLUSS="python3 src/werkbank.py abschluss {plan} --lokal"
TEAM_PROGRAMM_PLAN="${TEAM_PROGRAMM_PLAN:-}"
TEAM_PROGRAMM_AUSHAERTUNG="${TEAM_PROGRAMM_AUSHAERTUNG:-}"
TEAM_PROGRAMM_ABSCHLUSS="${TEAM_PROGRAMM_ABSCHLUSS:-}"

# --- Budget (Defaults aus dem Feld, HM-32/BL-30) ------------------------------
# Soft-Cap gilt für alle Rollen (nur Hinweis bei Frank/Axel), Hard-Cap bricht ab.
# Zu tiefe Pro-Fall-Caps VERVIELFACHEN die Kosten, statt zu sparen — sie werfen
# teure, aber plausible Fixes per Rollback weg. Lieber großzügig ansetzen.
TEAM_ROLE_BUDGET_USD="${TEAM_ROLE_BUDGET_USD:-20}"
TEAM_ROLE_HARDCAP_USD="${TEAM_ROLE_HARDCAP_USD:-40}"

# --- Domänen ------------------------------------------------------------------
# Kostenkonten: Unter welchen Namen die Ausgaben im Ledger gebucht werden.
# Welche Namen gelten, bestimmt DIESES Projekt — die Werkzeuge schreiben keine
# vor. Der erste Wert gilt als Produktarbeit und wird im Statusbericht als
# solche ausgewiesen.
#
# EIN Name ist der Normalfall (BL-9). Jeder Kostenabschluss bucht auf GENAU
# EINE Domäne; mehrere Namen heißen also: nach jedem Lauf entscheiden, wohin er
# gehört — auch wenn er mehrere Bereiche berührt hat. Nur eintragen, wenn die
# Ausgaben wirklich getrennt gelesen werden sollen, z. B. "backend frontend".
#
# KEINE eigene Domäne für die Arbeit am T.E.A.M. selbst: Am Team wird hier
# nicht entwickelt — was auffällt, geht ins Kit-Repo zurück und wird dort
# verbucht. Eine "team"-Zeile bliebe hier strukturell 0.0000, und eine
# Kennzahl, die immer null zeigt, erzieht dazu, den Block zu überlesen.
TEAM_DOMAENEN="${TEAM_DOMAENEN:-{{DOMAENEN}}}"
export TEAM_DOMAENEN   # die Python-Werkzeuge lesen sie aus der Umgebung

# --- Ledger -------------------------------------------------------------------
# Committete Kostenbasis. NICHT in .gitignore aufnehmen.
TEAM_LEDGER="${TEAM_LEDGER:-.budget-ledger}"

# --- Preise (BL-211) ----------------------------------------------------------
# Projektlokale Uebersteuerung der Preistabelle in team/tools/kosten.py.
# Format: "<modell>=<usd je Mio Input-Token>", getrennt durch Leerzeichen oder
# Komma:
#
#     TEAM_PREISE="claude-sonnet-5-6=2.00 claude-opus-5-6=4.00"
#
# WARUM ES DAS GIBT: Die Tabelle im Kit ist EINE Zahl je Modell fuer ALLE
# Installationen — und im Feld war sie fuer zwei Projekte gleichzeitig nicht
# richtig. Der mit BL-166 auf 2.00 gesenkte claude-sonnet-5-Satz traf das eine
# Projekt genau; im anderen weichen damit 78 von 79 abgerechneten Laeufen um
# 33,3 % ab, und die Selbsteichung verweigert regelkonform JEDE Buchung. Wer
# den Satz zurueckdreht, dreht ihn dem ersten Projekt kaputt. Beide Felder
# haben recht: Sie rechnen gegen verschiedene Vertraege ab.
#
# Leer lassen, solange `kosten.py sitzung-messen` "Preistabelle geeicht"
# meldet. Meldet es einen durchgaengigen Versatz — JEDER Lauf desselben
# Modells weicht um denselben Faktor ab —, gehoert der Satz hierher; ein
# EINZELNER Ausreisser dagegen sagt nichts ueber die Tabelle (BL-213/BL-218)
# und wird hier nicht ausgeglichen.
#
# Ein unlesbarer Eintrag wird beim naechsten Aufruf namentlich gemeldet und
# uebersprungen — er gilt dann NICHT, still ist er nie.
TEAM_PREISE="${TEAM_PREISE:-}"
export TEAM_PREISE   # die Python-Werkzeuge lesen sie aus der Umgebung

# --- Laufzeit-Belege (BL-325) -------------------------------------------------
# Fuer Projekte, deren Verhalten sich erst im LAUFENDEN Programm zeigt: ein
# Spiel, eine App im Emulator oder auf dem Geraet, eine Oberflaeche. Der
# Smoke-Test prueft dort nur, was statisch pruefbar ist — was das Programm tut,
# sah bisher nur der Mensch, und er wurde zum Debugger: Werte am Bildschirm
# ablesen, beschreiben, wiederholen.
#
# Hier steht in einem Satz, WO das laufende Programm seine Belege schreibt:
#
#     TEAM_LAUFZEIT_BELEG="Log der Engine unter logs/engine.log"
#     TEAM_LAUFZEIT_BELEG="adb logcat -s MeinSpiel, Emulator ohne Fenster"
#
# Gesetzt, bauen Ralph und Frank an jedem Entscheidungspunkt eine Logzeile mit
# Auswerteregel ein, das Red Team sucht Laufzeitbehauptungen ohne Beleg, und
# der Architekt plant Abnahmen aus dem Log statt vom Bildschirm. Der Mensch
# beobachtet und beraet — Look and Feel, Entscheidungen. Leer lassen, wenn
# Tests und Smoke-Test das Verhalten zeigen. Das Verfahren steht im Kit-Repo
# unter doku/laufzeit-belege.md.
TEAM_LAUFZEIT_BELEG="${TEAM_LAUFZEIT_BELEG:-}"

# BL-375: Die Auswerteregel und das Praefix ihrer Logzeilen (optional, nur mit
# TEAM_LAUFZEIT_BELEG sinnvoll). Im Feld aenderten drei Fixe einer Fix-Phase,
# was im Log steht, und keiner zog die Regel nach, die das Log auswertet —
# jeder Fix gruen, die Regel meldete danach falsche Gruende. Gesetzt meldet
# Franks Quittung einen Hinweis, wenn sein Fix eine Zeile mit dem Praefix im
# Produktivcode hinzufuegt oder aendert und die Regel nicht beruehrt. Beide
# leer = keine Pruefung.
#
#     TEAM_LAUFZEIT_AUSWERTUNG="tools/joblog_auswerten.py"
#     TEAM_LAUFZEIT_PRAEFIX="[BELEG]"
TEAM_LAUFZEIT_AUSWERTUNG="${TEAM_LAUFZEIT_AUSWERTUNG:-}"
TEAM_LAUFZEIT_PRAEFIX="${TEAM_LAUFZEIT_PRAEFIX:-}"

# --- Abgeleitet: Read-Only-Whitelist für Guard Linie 3 ------------------------
# Regex der Pfade, die Harry/Marv schreiben dürfen. Axel bekommt nur den
# Plan-Ordner (enger, siehe axel.sh).
TEAM_WHITELIST_REDTEAM="${TEAM_WHITELIST_REDTEAM:-^(${TEAM_TEST_ORDNER%/}/|${TEAM_PLAN_ORDNER%/}/)}"
TEAM_WHITELIST_AXEL="${TEAM_WHITELIST_AXEL:-^${TEAM_PLAN_ORDNER%/}/}"
