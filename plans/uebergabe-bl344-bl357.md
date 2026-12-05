# Übergabe 2026-10-28 — `BL-344` bis `BL-357` bauen

**Bauauftrag.** Triagiert am 2026-10-28, diesmal auf der Windows-Maschine;
`BL-356` und `BL-357` kamen am 2026-10-29 dazu.
Gebaut wird weiter auf der Linux-Maschine (Entscheid des Owners vom
2026-10-18); die Windows-Maschine prüft danach mit
`pwsh -File pwsh/kit-test.ps1`. Die Übergabe zu `BL-328` bis `BL-343`
(Wellen 2 bis 5) galt daneben; seit 2026-12-05 ist sie gebaut und gelöscht. Diese Datei ist der Auftrag für die vierzehn neuen Einträge. Der
letzte Bau-Commit löscht sie; als Beleg bleiben Archiv, CHANGELOG und Commits.
**Seit 2026-12-03** gingen Einträge aus der Übergabe zu `BL-359` bis
`BL-376` (gebaut und gelöscht am 2026-12-05) mit den Wellen A, D und E dieser
Datei, weil sie dieselben Zeilen anfassen (dort Spalte
„Zusammen mit"); wer eine dieser Wellen baut, nimmt sie mit.

## Stand beim Pull

- **Triage:** `BL-344` bis `BL-357` stehen in [`backlog.md`](backlog.md), je
  mit Hergang, Meldung, Befund der Triage und den Vorschlägen. Neu ist das
  Feldkürzel `Feld H` (README, Abschnitt Herkunft). Das README nennt
  27 offene Einträge, die höchste Nummer ist `BL-357`.
- **Wie geprüft:** Jede Meldung am Code beider Bahnen, auf Windows 11 mit Git
  Bash und pwsh 7 nebeneinander. **Gefahren**, nicht nur gelesen: `BL-349` und
  `BL-350` in einer Wegwerf-Installation mit beiden Bahnen; `BL-344` und
  `BL-346` synthetisch am Kit-Werkzeug; `BL-345` und `BL-347` waren am
  2026-10-26 auf dieser Maschine nachgestellt (Code seither unverändert);
  `BL-353` an der laufenden Sitzung gemessen. Aus dem Quelltext hergeleitet
  und nicht gefahren sind nur die bash-Hälfte von `BL-348` und der
  Halb-Fehlschlag von `--rollen-abschluss` in `BL-349`. `BL-355` stammt aus
  einer Rückfrage des Owners; der Stand auf GitHub ist über die öffentliche
  API abgefragt, nicht über `gh` (auf der Windows-Maschine nicht installiert).
- **Nachtrag 2026-10-29:** `BL-356` ist eine Meldung aus `Feld B` vom
  2026-10-26, die erst nach der Triage gepusht wurde; `BL-357` ist ihr
  Beifang. Geprüft auf der Maschine von `Feld B` (Windows 11, pwsh 7, Git
  Bash): am Code beider Bahnen, die Zeile des Briefings **gefahren** — pwsh
  als Skript, bash als Skript und eingefügt. Der Kit-Code ist seit `bbb6efb`
  unverändert, die Zeilennummern gelten auch für diese beiden.
- **Zeilennummern** gelten für `bbb6efb`. Nach den Bauten aus der anderen
  Übergabe verschieben sie sich; die Funktionsnamen bleiben.
- Die Probeskripte der Triage lagen im Sitzungsordner der Windows-Maschine und
  kommen nicht mit. Was sie zusichern, steht je Eintrag unter **Tests**.
- **Entschieden am 2026-12-04:** jede Frage unten wie empfohlen.
- **Gebaut am 2026-12-04** auf der Linux-Maschine: Welle A (`BL-346`,
  `BL-345`), zusammen mit Welle H1 der Übergabe zu `BL-359` bis `BL-376`.
  Beide Einträge sind im Archiv, ihre Abschnitte hier gestrichen; was Windows
  davon noch nachweisen muss, steht unter **Nachweis**.
- **Gebaut am 2026-12-04, dritte Sitzung:** Welle C (`BL-347`, `BL-348`) und
  Welle B (`BL-349`, `BL-350`). Alle vier sind im Archiv, ihre Abschnitte hier
  gestrichen. Die pwsh-Hälften sind geschrieben, nicht gefahren; ihre Punkte
  stehen in [`windows-nachweis.md`](windows-nachweis.md). Seit Welle C ist
  `kit-test.ps1` auf Windows wieder ein Signal.
- **Gebaut am 2026-12-04, dritte Sitzung, Fortsetzung:** Welle G (`BL-356`)
  zusammen mit Welle 3 der Übergabe zu `BL-328` bis `BL-343` (dieselbe
  Buchung). Im Archiv, der Abschnitt hier gestrichen.
- **Gebaut am 2026-12-04, vierte Sitzung:** Welle D (`BL-344`) zusammen mit
  Welle H3 der Übergabe zu `BL-359` bis `BL-376` (`BL-367`). Beide im Archiv,
  die Abschnitte gestrichen. Die Logik ist Python; was Windows davon belegt,
  steht in [`windows-nachweis.md`](windows-nachweis.md).
- **Gebaut am 2026-12-04, vierte Sitzung, Fortsetzung:** Welle F (`BL-355`,
  `BL-357`, dazu die vierte Stelle aus dem Nachtrag der Übergabe zu `BL-359`
  bis `BL-376`). Beide im Archiv, die Abschnitte gestrichen. Offen bleibt aus
  `BL-355` der Handgriff des Owners auf GitHub (Watch für PRs und Issues).
  Offen sind in dieser Übergabe jetzt nur Welle E (`BL-351`, `BL-353`) und
  der Strang von Skizze H (`BL-352`, `BL-354`).
- **Gebaut am 2026-12-05, erster Commit (Regeltexte, mit Welle 4 und H4):**
  von `BL-351` der Regeltext — (a) in Punkt 3, (b) im Ausschlusskriterium,
  dazu der feste Planabschnitt `## Verträge` (Planungsregel 2, Briefing des
  Architekten) —, von `BL-353` der Satz in der Verifikationskette. Beide
  Einträge sind `teilweise`. Franks Teil von `BL-351` und das Werkzeug aus
  `BL-353` kommen mit dem zweiten Commit (Mechanik der Fix-Phase); die
  Gegenprobe als Mechanik ist danach ein eigener Schritt.
- **Gebaut am 2026-12-05, zweiter Commit:** Franks Teil von `BL-351`.
- **Gebaut am 2026-12-05, dritter Commit:** das Werkzeug aus `BL-353`;
  `BL-353` ist im Archiv. Offen in dieser Übergabe: die Mechanik aus
  `BL-351` (ein eigener Schritt) und der Strang von Skizze H.

## Reihenfolge

| Welle | Einträge | Warum so |
|---|---|---|
| A | `BL-346`, `BL-345` | **gebaut 2026-12-04**, mit Welle H1. `Feld B` hält den Umstieg auf den Zwei-Schritt-Weg zurück, bis Windows den Fall aus `BL-345` bestätigt hat |
| B | `BL-349`, `BL-350` | **gebaut 2026-12-04**, blind geschrieben; Nachweis auf Windows (`windows-nachweis.md`) |
| C | `BL-347`, `BL-348` | **gebaut 2026-12-04**. Seitdem ist `kit-test.ps1` auf Windows wieder ein Signal |
| D | `BL-344` | **gebaut 2026-12-04**, mit Welle H3 (`BL-367`), dieselbe Basis nach dem Update |
| E | `BL-351`, `BL-353` | **gebaut 2026-12-05** bis auf die Mechanik aus `BL-351` (ein eigener Schritt): Regeltexte mit Welle 4 und H4, Franks Teil und das Werkzeug aus `BL-353` mit der Fix-Phase |
| F | `BL-355`, `BL-357` | **gebaut 2026-12-04**, samt dem Nachtrag zu `BL-357` (`TEAM.md`). Der Positivtest läuft auf der Bau-Maschine (die `gh`-Attrappe ist ein sh-Skript), das Eingangswerkzeug überall |
| G | `BL-356` | **gebaut 2026-12-04**, mit Welle 3 der anderen Übergabe (`BL-330`, dieselbe Buchung) |
| — | `BL-352`, `BL-354` | **nicht hier bauen:** Skizze H in `roadmap-skizzen.md`, am 2026-12-03 entschieden; gebaut wird sie als eigener Strang nach dieser und der anderen Übergabe (Frage 8 der Skizze) |

Größen: S sind `BL-347`, `BL-348`, `BL-350` und `BL-357`. M sind `BL-344`, `BL-349`, `BL-355` und `BL-356`. `BL-351` ist als Regeltext S, mit
mechanischer Gegenprobe L; `BL-353` als Satz S, mit Werkzeug M.

## Fragen an den Owner

**Entschieden am 2026-12-04: alle wie empfohlen.** Der Owner hat die Liste
mit „wie empfohlen" beantwortet; der Entscheid steht auch in der Statusspalte
jedes Eintrags in `backlog.md`. Alles, was hier nicht steht, ist ohne
Entscheidung baubar.

| Eintrag | Frage | Empfehlung der Triage = Entscheid |
|---|---|---|
| `BL-344` | Ausstehende Basis mechanisch übernehmen, oder nur ein Hinweis auf `kit_basis.py schreiben --claude`? | mechanisch mit den drei Kriterien unten, der Hinweis zusätzlich |
| `BL-348` | `kit-test.sh` nach einem roten Schritt 2 weiterfahren wie `kit-test.ps1`? | ja |
| `BL-351` | Wer entscheidet über einen vertragsändernden Fund? Wird „Verträge" ein fester Planabschnitt? Wird Franks Gegenprobe Mechanik? | der Architekt; ja; die Mechanik als eigener Schritt nach `BL-335` |
| `BL-353` | Nur der Satz in der Verifikationskette, oder auch ein Werkzeug? | beides — das Werkzeug ruft die Vollautomatik am Ende, statt einen weiteren Satz in den Closeout zu schreiben |
| `BL-352`, `BL-354` | Welche Ebene zuerst? Betrifft „nur ausdrücklich" auch den heutigen Rückfall vom Abo auf die API? | entschieden am 2026-12-03 (Skizze H, Fragen 1 und 2): zuerst die Programm-Stufe, ausgewählt über die Vorgabe je Rolle; der Rückfall bleibt, wird aber ausdrücklich |
| `BL-355` | Darf der Eingangsschritt ohne `gh` über die öffentliche API laufen? Legt bei einem Issue das Werkzeug die Datei an oder ein Mensch? | ja, gelesen wird nur; das Werkzeug, wörtlich wie gemeldet — Kommentieren und Schließen auf GitHub bleibt beim Menschen |
| `BL-356` | Bucht der Architekt seine Aushärtung selbst, bevor er die Sequenz ausgibt — oder bleibt die Buchung der erste Schritt der Sequenz, dann als eine Zeile ohne Platzhalter? | selbst buchen: Der Mensch kennt die Werte nicht, im Feld läuft es so schon von Hand, und „vor dem Start" (`BL-291`) gilt weiter |

---

## `BL-351` — Vertragswerte und Franks Gegenprobe

**Wo:** `bootstrap/CLAUDE.md.vorlage:190-215` (Beutezug-Dreisatz, Punkt 3,
der Absatz zu `Kit-BL-289` ab `:207`) und `:229-240` (Ausschlusskriterium).
Im Regel-Inventar `doku/regel-inventar.md:90`. Frank:
`geteilt/prompts/rolle-frank.md:19-20` (Gegenprobe) und `:35-41` (zentrale
Werte); Schritt 0 in `bash/entry/frank.sh:125-129` und
`pwsh/entry/frank.ps1:132-136`. Die Prüfung nach dem Lauf:
`team_reproducer_liegt_vor` in `bash/lib.sh:2219-2238` und
`pwsh/lib.psm1:2029`.

**Gebaut am 2026-12-05:** die beiden Regeltexte (a) und (b) unten, je mit
NORM-Zeile, und „Verträge" als fester Planabschnitt (erster Commit); Franks
Teil, der dritte Punkt unten (zweiter Commit: die Planstelle im Briefing und
im Prompt, und ein schon grüner Test geht über den Ausgang aus `BL-372` an
den Menschen). **Offen:** die Mechanik, ein eigener Schritt.

**Bauen — Regeltext, Vorschlag der Triage:**

- Punkt 3, ein Absatz nach dem zu `Kit-BL-289`: *„Dasselbe gilt für das
  Verhalten eines Fremdsystems, das der Plan gemessen hat (`Kit-BL-351`):
  Behauptet ein Fund, was ein Server, ein Gerät oder ein Dienst tut, den im
  Loop niemand starten darf, und nennt der Plan dazu eine Messung, zitiert der
  Fund die Planstelle und sagt, warum die Messung nicht trägt."*
- Ausschlusskriterium, ein zweiter Fall: *„Ebenso nicht an Frank geht ein
  Fund, dessen Erwartung einen Wert aus den Verträgen des Plans umstellt
  (Grenze, Konstante, Exit-Code, Format). Er geht an den Architekten; der
  entscheidet die Richtung, wenn nötig mit dem Stakeholder, und übergibt
  dann."*
- Frank, zeilenneutral: Stellt sein Fix einen Wert um, den der Plan festlegt,
  nennt der Commit-Text die Planstelle. Ist der Test schon ohne den Fix grün,
  fixt er nicht; die Prämisse geht zurück an den Architekten.

**Fallen:**

- `rolle-frank.md`, `rolle-harry.md` und `rolle-marv.md` stehen auf genau
  45 Zeilen (`test_stufe90_briefings.py`). Die einzige Reserve bei Frank ist
  die Zeile, die `BL-335` mit seiner Sechszeilen-Fassung freigibt — darum
  beide zusammen. Die Prüfmarken gelten weiter: „zwei fremde Werte",
  „zurück", „Suite", „das Verstellen", „sieben" (`test_bl49`), „Eingaben aus
  echter Quelle", „wie dokumentiert" (`test_bl219`), „Dreisatz"
  (`test_stufe90`), seit `BL-335` dazu „zentralen Wert ein", „Rot ist der
  Beleg", „Kit-BL-167", „roten Tests", „schreibe ich" und „Lücke"
  (`test_bl49`, `test_bl165`). Franks Briefing steht nach `BL-335` bei 44
  Zeilen; die freie Zeile ist für diesen Teil.
- Jede neue Regel bekommt eine NORM-Zeile im Regel-Inventar;
  `kit-regelinventar.py` prüft wörtlich. Schreibweise `Kit-BL-351` in der
  Vorlage, sonst schlägt `test_bl140` an.
- „Verträge" ist heute kein fester Planabschnitt; das Kit kennt den Begriff
  nur als Planungsfrage (`rolle-architekt.md:110`). Hängt am Owner.
- Die mechanische Gegenprobe (das Kit fährt Franks neuen Test gegen den
  Elternstand) ist ein Bau am geldausgebenden Pfad. Nicht in diesem Zug,
  sondern nach der Entscheidung als eigener Schritt.

**Tests:** Textwächter: Punkt 3 nennt das Fremdsystem und die Planstelle;
das Ausschlusskriterium nennt die Verträge des Plans; Franks Briefing nennt
die Planstelle im Commit-Text. Je eine Inventarzeile.

## `BL-353` — die Konsole gehört zur Umgebung

**Wo:** `bootstrap/CLAUDE.md.vorlage:26-43` (Verifikationskette), im
Regel-Inventar `doku/regel-inventar.md:54`. Der Zwei-Schritt-Weg startet die
Suite in `smoke_warten.py:97-104` mit `DETACHED_PROCESS` und
`CREATE_NEW_PROCESS_GROUP`.

**Was gemessen ist:** In der laufenden Sitzung hatte `claude.exe` selbst
Strg+C eingeschaltet. Im Baum des Bash-Werkzeugs war es ab dem ersten
`bash.exe` von Git abgeschaltet, und alles darunter erbte es. Im Baum des
PowerShell-Werkzeugs (`cmd.exe` → `pwsh.exe`) war es eingeschaltet; unter
einem Git Bash, aus diesem pwsh gestartet, war es wieder abgeschaltet. Die
Marke kommt also mit Git Bash. Gelesen wurde rein lesend das Bit 0 von
`ConsoleFlags` in den Prozessparametern jedes Prozesses der Kette.

**Gebaut am 2026-12-05:** der Satz, mit NORM-Zeile (erster Commit), und das
Werkzeug `team/tools/konsolenprobe.py`, das die pwsh-Vollautomatik am Ende
ruft (dritter Commit). Die bash-Bahn ruft es bewusst nicht — unter Windows
liefe der Befehl dort durch Git Bash, das Strg+C selbst abschaltet. Im Archiv.

**Bauen:**

- Ein Satz in der Verifikationskette mit NORM-Zeile: Auch was die Sitzung
  vererbt, gehört zur Umgebung — unter Windows erbt jeder Befehl aus dem
  Bash-Werkzeug eine Konsole mit abgeschaltetem Strg+C, das Terminal des
  Menschen hat es eingeschaltet.
- Falls der Owner das Werkzeug will: unter Windows den Smoke-Test einmal in
  einer neuen, verborgenen Konsole mit eingeschaltetem Strg+C fahren
  (`CREATE_NEW_CONSOLE`, im Kind `SetConsoleCtrlHandler(NULL, FALSE)` vor dem
  Start) und den Exit-Code melden. Die Vollautomatik ruft es am Ende einmal;
  auf anderen Plattformen tut es nichts.

**Fallen:**

- Nicht in den Zwei-Schritt-Weg einbauen: Dort läuft die Suite ohne Konsole,
  eine Konsolenprobe ist da sinnlos.
- Nur auf Windows nachweisbar. Für den Test genügt ein Python-Kind, das sich
  selbst `GenerateConsoleCtrlEvent(CTRL_C_EVENT, 0)` schickt und abbricht,
  wenn Strg+C eingeschaltet ist. **Nur in einer eigenen, neuen Konsole** —
  nie in der Konsole der laufenden Sitzung: Das Ereignis erreicht jeden
  Prozess dieser Konsole, und die CLI selbst hat Strg+C eingeschaltet.

## `BL-352`, `BL-354` — nicht hier bauen, eigener Strang (Skizze H)

**Stand 2026-12-03:** Die Skizze steht als Skizze H in
[`roadmap-skizzen.md`](roadmap-skizzen.md), nachgezogen auf den Abschluss von
`Feld H` und vom Owner entschieden. Gebaut wird sie als eigener Strang nach
dieser und der anderen Übergabe (Frage 8 der Skizze).

Die Skizze trägt beide Einträge zusammen: die drei Ebenen der Wahl (Vorgabe je
Rolle, je Stufe im Plan, auf Zuruf), die Programm-Stufe als Ebene „je Stufe",
„entfernt nur ausdrücklich", das Einrichtungsskript je Anbieter, die
Kosteneinheit aus `BL-247` Punkt 4, eine Phase ohne Modell aus `BL-340`
Teil B und das Verhältnis zu Skizze F. Bis dahin ist aus `BL-352` nur Doku
fällig: Für die dritte Naht genügt ein Muster in `TEAM_PLAN_ORDNER_BESTAND`
(etwa `*/stufe-*/tests/*`). Es nennt die Abnahmequellen im Prompt der
Read-Only-Rollen als fremdes Eigentum und macht den Hinweis aus
`schreibzone.py` stumm; eine Guard-Sperre bräuchte eine Entscheidung gegen
`BL-51`.

---

## Nachweis

- Auf der Bau-Maschine: `bash bash/kit-test.sh` und
  `python3 -m pytest geteilt/tests -q` im Kit selbst.
- Auf der Windows-Maschine danach: `pwsh -File pwsh/kit-test.ps1` aus einer
  bereinigten Umgebung (ohne `CLAUDE*`, `TEAM_*`,
  `PSExecutionPolicyPreference`). Erst dort sind `BL-345`, `BL-347`, `BL-349`,
  `BL-350`, `BL-353` und die pwsh-Hälfte von `BL-348` belegt. `BL-356` und
  `BL-357` sind schon auf der Bau-Maschine ganz nachweisbar.
- Was die gebauten Wellen A, C und B auf Windows belegen müssen, steht samt
  Befehlen für die pwsh-Sitzung gesammelt in
  [`windows-nachweis.md`](windows-nachweis.md),
  je Eintrag ein Punkt zum Abhaken. Jede weitere Welle mit blind
  geschriebener pwsh-Hälfte trägt ihre Punkte dort ein. `Feld B` steigt auf
  den Zwei-Schritt-Weg um, wenn der Punkt zum Fall aus Welle A abgehakt ist.
- Jeder neue Test ist gegen den Stand vor seinem Fix **rot**.
- Die README-Zahlen nach allen Bauten an einer frischen Installation messen,
  dann `python3 geteilt/kit-readme-pruefen.py --faelle N --testdateien N
  --dateien N` und `python3 geteilt/kit-regelinventar.py`.

## Danach

- Jeden Eintrag mit Begründung ins [Archiv](backlog-archiv.md) verschieben,
  `CHANGELOG.md` unter `[Unreleased]` ergänzen und im README die Zahl der
  offenen Einträge nachziehen. Der README-Wächter rechnet nach.
- `BL-352` und `BL-354` bleiben offen; gebaut werden sie im Strang von
  Skizze H, nach dieser und der anderen Übergabe (Entscheid 2026-12-03).
- Wird in Teilen gebaut, die erledigten Abschnitte hier streichen. Der letzte
  Bau-Commit löscht diese Datei und den Hinweis auf sie in `backlog.md`.
- Erst nach grünem Nachweis pushen.
