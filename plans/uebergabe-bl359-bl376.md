# Übergabe 2026-12-03 — `BL-359` bis `BL-376` bauen

**Bauauftrag.** Triagiert am 2026-12-03 auf der Linux-Maschine. Gebaut wird
weiter dort (Entscheid des Owners vom 2026-10-18); die Windows-Maschine prüft
danach mit `pwsh -File pwsh/kit-test.ps1`. Die beiden offenen Übergaben
[`uebergabe-bl328-bl343.md`](uebergabe-bl328-bl343.md) (Wellen 2 bis 5) und
[`uebergabe-bl344-bl357.md`](uebergabe-bl344-bl357.md) (Wellen A bis G) gelten
weiter — die meisten Einträge hier gehören in eine ihrer Wellen, weil sie
dieselben Zeilen anfassen. Diese Datei ist der Auftrag für die achtzehn neuen
Einträge und die Nachträge zu `BL-329`, `BL-337` und `BL-357`. Der letzte
Bau-Commit löscht sie; als Beleg bleiben Archiv, CHANGELOG und Commits.

## Stand beim Pull

- **Triage:** `BL-359` bis `BL-376` stehen in [`backlog.md`](backlog.md), je
  mit Hergang, Meldung, Befund der Triage und den Vorschlägen. Neu ist das
  Feldkürzel `Feld I`; `Feld H` ist abgeschlossen (README, Abschnitt
  Herkunft). Das README nennt 46 offene Einträge, die höchste Nummer ist
  `BL-376`. Zwei Meldungen tragen keine eigene Nummer: Die zu
  `sitzung-messen --help` ist der zweite Feldfall von `BL-329`, ein
  Nebenbefund der Meldung zu `BL-359` der zweite Feldfall von `BL-337`.
- **Wie geprüft:** Jede Meldung am Code beider Bahnen. pwsh ist auf der
  Triage-Maschine nicht installiert: **Jede pwsh-Fundstelle unten ist
  gelesen, nicht gefahren.** Nachgestellt auf der bash-Bahn, in Wegwerf-Repos
  mit den Kit-Werkzeugen: `BL-359` (beide Fälle), `BL-363`, `BL-365`,
  `BL-367`, `BL-372` (der Lint), `BL-373`, `BL-374`. Nachgemessen: `BL-364`.
  An der Sitzung der Triage gesehen (CLI 2.1.332 in der IDE): die geerbten
  Namen aus `BL-362`. Aus der Doku der CLI belegt (Seiten „memory" und
  „env-vars"): der Schalter für `BL-370` und was die CLI ihren Kindprozessen
  setzt; aus `claude --help` (2.1.332): was `--bare` alles abschaltet.
- **Zeilennummern** gelten für `4d968ef`. Der Kit-Code ist seit `1ca387e`
  unverändert, dem Stand, von dem `Feld I` installiert hat. Nach den Bauten
  der beiden anderen Übergaben verschieben sie sich; die Funktionsnamen
  bleiben.
- Die Probeskripte der Triage lagen im Sitzungsordner und kommen nicht mit.
  Was sie zusichern, steht je Eintrag unter **Tests**.
- Die Preise für `claude-haiku-5-5` (`BL-371`) stammen aus der Preisliste des
  Anbieters, Stand November 2026. Vor dem Eintrag an der Preisseite
  bestätigen.

## Reihenfolge — vor die Überführung oder in ihren Strang

Skizze H hat in Frage 8 entschieden: erst die Triage, dann die Übergaben, dann
der Strang. Ein neuer Eintrag gehört danach **vor die Überführung**, wenn er
eine Stelle des Strangs selbst anfasst — dann baut der Strang auf fertigem
Code — oder die Zeilen einer Welle, die ohnehin davor liegt; ihn getrennt zu
bauen hieße, dieselben Zeilen zweimal anzufassen. **In den Strang** gehört,
was erst mit ihm fällig wird.

- **Fasst eine Stelle des Strangs an (6):** `BL-362` und `BL-370` (der eine
  CLI-Aufruf, vor den die Skizze ihre Weiche setzt), `BL-369` (die
  Stufenquittung, die die Programm-Stufe teilen soll), `BL-371` (`kosten.py`
  und das Ledger, in das die Programm-Stufe ihre Zeile schreibt), `BL-363`
  (das Update für die Abnahmekaskade in `Feld H`, Frage 6, nähme den
  lokalen Fix heraus), `BL-361` (vor dem Windows-Lauf der Werkbank-Suite aus
  Frage 7).
- **Teilt Zeilen mit einer Welle davor (8):** `BL-359`, `BL-360`, `BL-367`,
  `BL-368`, `BL-372`, `BL-374`, `BL-375`, `BL-376`.
- **Hängt an keiner dieser Stellen (3):** `BL-365`, `BL-366`, `BL-373` —
  klein; früh, weil `BL-365` jeden weiteren Lauf anhält und `BL-373` zum
  Überlesen erzieht.
- **In den Strang (1):** `BL-364`, beim Schritt „Prüfrollen lokal" (Frage 4).

| Welle | Einträge | Zusammen mit | Warum so |
|---|---|---|---|
| H1 | `BL-359`, `BL-363`, `BL-360` (3) | Welle A der Übergabe zu `BL-344` bis `BL-357` (`BL-346`, `BL-345`) | alles `smoke_warten.py` und der Nachsatz der Rollen; `BL-359` ist dieselbe Funktion wie `BL-346`. `BL-363` muss vor der Abnahmekaskade in `Feld H` im Kit stehen |
| H2 | `BL-371`, Nachtrag zu `BL-329` | Welle 2 der Übergabe zu `BL-328` bis `BL-343` (`BL-339`, `BL-334`, `BL-329`, `BL-332`) | `kosten.py`; `BL-371` braucht die Faktoren je Modell aus `BL-339` und die Regel „keine Buchungszeile bei Exit 2" aus `BL-334` |
| H3 | `BL-367` | Welle D (`BL-344`) | `kit_basis.py` und die Basis nach dem Update |
| H4 | `BL-368`, `BL-372` (1) | Welle E (`BL-351`) | derselbe Beutezug-Dreisatz, dasselbe Ausschlusskriterium in `CLAUDE.md.vorlage`, dieselben Briefings an der 45-Zeilen-Grenze |
| H5 | `BL-369`, `BL-374`, `BL-375`, `BL-376`, `BL-360` (4), `BL-372` nach Entscheid | Welle 4 (`BL-341`, `BL-335`) | Franks Quittung, Franks Briefing, das Ende der Fix-Phase und der Abschlussbericht |
| H6 | `BL-362`, `BL-370` | Welle 5 (`BL-337`) | der eine CLI-Aufruf auf beiden Bahnen |
| H7 | `BL-365`, `BL-373`, `BL-366`, `BL-361` | — | ohne Überschneidung; jederzeit, am besten früh |
| — | `BL-364` | Strang von Skizze H | **nicht hier bauen**, siehe unten |

Jede Welle H*n* wird in derselben Sitzung gebaut wie die Welle, mit der sie
geht — nicht danach als eigener Durchgang. Größen: S sind `BL-361` (Doku),
`BL-366`, `BL-370`, `BL-371`, `BL-373`, `BL-376`, `BL-368` (a) und
`BL-374` (1). M sind `BL-359`, `BL-360`, `BL-362`, `BL-363`, `BL-365`,
`BL-367` und `BL-369`. `BL-372` ist mit (1) S, mit Franks zweiter
Quittungsform L; `BL-375` mit dem Satz S, mit der Prüfung M.

## Fragen an den Owner

Der Bau fragt zu Beginn nach diesen Punkten. Daneben steht die Empfehlung der
Triage. Alles, was hier nicht steht, ist ohne Entscheidung baubar.

| Eintrag | Frage | Empfehlung der Triage |
|---|---|---|
| `BL-359` | Darf `warten` ohne Kennung die Sitzungskennung der CLI (`CLAUDE_CODE_SESSION_ID`) nutzen, um nur Läufe derselben Rolle zu nehmen? Was tut `start`, solange ein Lauf läuft? | ja, ohne Sitzung wie bisher der jüngste eigene Lauf; `start` lehnt ab (Exit 2, Kennung und Startzeit des laufenden) |
| `BL-361` | Prozessname (`RadeonSoftware`) oder eine Messung der Python-Startzeit? | die Messung in `pruefe-windows.ps1`; AMD Software und der Virenscan als bekannte Ursachen im Text |
| `BL-362` | Feste Liste der Sitzungsvariablen, oder alles mit `CLAUDE` außer einer Erlaubnisliste? | feste Liste — eine Erlaubnisliste müsste jede gewollte Einstellung kennen, auch die, die die CLI noch einführt |
| `BL-364` | Eine Längengrenze für die Regeldateien, und für welches Fenster? | im Strang entscheiden, beim Schritt „Prüfrollen lokal"; vorher fehlt der Maßstab |
| `BL-368` | Nur die Regel für Harry und Marv (der Reproducer einer Testlücke ist rot), oder auch eine Quittungsform „durch Reproducer erledigt"? | nur die Regel |
| `BL-369` | Schreibt Ralph je Stufe einen Added-Eintrag? | ja — der `[Unreleased]`-Block ist der Übergabepunkt aller Rollen, und ohne Eintrag fehlt die Stufe in den nächsten Versionsnotizen; dann gelten Prompt und Prüfung für beide Rollen |
| `BL-371` | Die Preisstufe über 100.000 Token je Antwort abbilden, oder Haiku 5.5 mit dem unteren Satz und einer Warnung? | abbilden — `kosten.py` liest die Token je Antwort ohnehin, und der untere Satz allein läge bei einem langen Hilfsleser still um das Fünffache zu tief |
| `BL-372` | Nur der Hinweis im Lint und das erweiterte Ausschlusskriterium, oder dazu ein Ausgang für Frank, wenn er an den Menschen eskaliert? Ein Axel-Ausgang „wartet auf den Menschen"? | (1) sofort; dazu schlank: Setzt Frank `an Mensch eskaliert`, gilt das als Ausgang — die Fix-Phase nimmt den nächsten Fund statt Exit 43, der Bericht listet ihn; kein neues Promise, kein Axel-Ausgang |
| `BL-374` | Ein eigener Status „erledigt bis auf einen benannten Rest"? | nein — der Rest wird ein neuer Fund `offen`, wie ein Beifang, und die Stand-Zeile nennt ihn; so hat es `Feld I` gelöst, und die Status-Kette lesen drei Werkzeuge |
| `BL-375` | Zwei neue Konfigurationswerte (Pfad der Auswerteregel, Log-Präfix) für einen Hinweis in Franks Quittung? | ja, mit leerem Default — der Satz im Prompt stand schon da und wurde dreimal in einer Fix-Phase übergangen |

---

## `BL-359` — `warten` ohne Kennung, `start` neben einem laufenden Lauf

**Wo:** `geteilt/tools/smoke_warten.py:78-111` (`start`), `:114-116`
(`_juengster`), `:119-144` (`warten`). Der Nachsatz der Rollen:
`zwei_schritte` in `bash/lib.sh:133`, `$zweiSchritte` in `pwsh/lib.psm1:350`.

**Bauen:**

- `start` legt neben `smoke-<kennung>.log` eine Begleitdatei ab: die
  Sitzungskennung aus `CLAUDE_CODE_SESSION_ID` (falls gesetzt) und die PID des
  abgekoppelten Kindes.
- `warten` ohne Kennung: Ist `CLAUDE_CODE_SESSION_ID` gesetzt, nur Läufe
  derselben Sitzung, der jüngste davon; keiner da → Exit 2, „kein Lauf dieser
  Sitzung — zuerst `start`". Ohne die Variable wie nach `BL-346` (jüngster
  Lauf im eigenen Namensformat).
- `start`, solange ein Lauf läuft (Log ohne `.rc`, Kind lebt): kein zweiter
  Lauf, Exit 2 mit Kennung und Startzeit des laufenden.

**Fallen:**

- Erst `BL-346` (nur Namen im eigenen Format), dann die Sitzung — dieselbe
  Funktion, dieselbe Zeile im Nachsatz.
- Lebendprüfung nicht mit `os.kill(pid, 0)`: Unter Windows ist Signal 0
  `CTRL_C_EVENT`, der Aufruf schickt ein Strg+C, statt zu prüfen. Dort über
  die Prozesstabelle wie `team_smoke_parallel_lauf` (`BL-207`) oder
  `OpenProcess`. Ein Lauf ohne `.rc`, dessen Kind tot ist, ist abgebrochen,
  nicht laufend.
- Die Kennung, die hier zählt, setzt die CLI der **Rolle** für ihr
  Bash-Werkzeug. `BL-362` entfernt nur die geerbten Variablen der aufrufenden
  Sitzung vor dem CLI-Aufruf — das widerspricht sich nicht, gehört aber in
  einen Test. Die Tests setzen und entfernen die Variable selbst; die
  Sitzung, in der die Suite läuft, trägt sie womöglich (die der Triage tat
  es).
- Die Briefings an der 45-Zeilen-Grenze nicht anfassen; der Nachsatz trägt
  den Satz. Beide Bahnen gleich (`test_bl112`, `test_bl117`).

**Tests:**

- Ein fertiger Lauf im eigenen Format mit `.rc` 0 und der Sitzung `s2`, die
  Variable auf `s1`: `warten` ohne Kennung endet mit 2. Gegen den alten
  Stand: 0 und „Fertig: Exit 0 (gruen)" (so nachgestellt).
- Derselbe Lauf mit der Sitzung `s1`: `warten` nimmt ihn.
- Zwei `start` hintereinander mit einem schlafenden Befehl: Das zweite endet
  mit 2 und nennt die Kennung des ersten, es entsteht ein Log. Gegen den
  alten Stand: zwei Läufe (so nachgestellt).

## `BL-360` — die Dauer der Suite in Prompt und Bericht

**Wo:** `SMOKE_ZEILE` `bash/lib.sh:144`, `SMOKE_SUFFIX` `:168`; pwsh
`$SMOKE_ZEILE` `pwsh/lib.psm1:360`, `$SMOKE_SUFFIX` `:386`. Die Warnung in
`team_quittung_selbstpruefung` (`bash/lib.sh:1420`, Warnung `:1569-1574`;
`pwsh/lib.psm1:2255`, Warnung `:2406-2410`). Volle Suite am Phasenende:
`vollautomatik.sh:323-331`, `vollautomatik.ps1` bei `:434`.

**Bauen:**

- `smoke_warten.py` bekommt ein Verb, das die Dauer des jüngsten
  abgeschlossenen eigenen Laufs ausgibt; kein Lauf → nichts. (3): Die
  Bibliotheken setzen die Zahl in `SMOKE_ZEILE` und `SMOKE_SUFFIX` ein („die
  Suite lief zuletzt N s"); liegt sie über der Frist, steht der
  Zwei-Schritt-Weg vorn, nicht erst nach dem Vordergrund-Satz. In Welle H1,
  zusammen mit dem Nachsatz aus `BL-346`.
- (4): Der Abschlussbericht nennt die jüngste Dauer und warnt ab 75 % der
  Frist, aus derselben Quelle und den eigenen Messungen der Vollautomatik —
  in Welle H5, zusammen mit `BL-341`.

**Fallen:**

- Die Startzeit steckt in der Kennung (`%Y%m%d-%H%M%S-%f`), das Ende in der
  Änderungszeit der `.rc`. Die Änderungszeit des Logs ist nicht der Start:
  `_lauf` schreibt hinein, bis der Lauf endet.
- Läufe im Vordergrund hinterlassen keine Dauer; dann steht „unbekannt" im
  Prompt, kein Schätzwert.
- Die Warnung in der Selbstprüfung bleibt; sie ist dort richtig, nur nicht
  allein.

**Tests:**

- Ein abgeschlossener Lauf mit bekannter Dauer → der Prompt nennt sie; eine
  Dauer über der Frist → der Zwei-Schritt-Weg steht vorn.
- Eine Dauer über 75 % der Frist und jede Stufe mit Promise → die Warnung
  steht im Bericht. Gegen den alten Stand: fehlt.

## `BL-361` — AMD Radeon Software und der Python-Start

**Wo:** `doku/einrichtung.md`, Tabelle „Fehlerbilder" (`:709`);
`bootstrap/TEAM.md`, „Wenn etwas schiefgeht" (`:679`);
`pwsh/pruefe-windows.ps1`.

**Bauen:** je eine Tabellenzeile — Symptom (ein Python-Start über eine halbe
Sekunde, die Suite ein Vielfaches langsamer, Rollen reißen Fristen), bekannte
Ursachen (AMD Software führt `python.exe` als Spiel; der Virenscan je Start,
`BL-232`), Prüfung (`Measure-Command { python -c pass }`, `Get-Process
RadeonSoftware`), Abhilfe (beenden, die Autostart-Aufgaben `StartCN` und
`StartDVR` abschalten, nur den Treiber installieren). Nach Entscheid eine
Messung in `pruefe-windows.ps1`: einige Starts, Warnung ab einer halben
Sekunde im Mittel.

**Fallen:** `TEAM.md` wird in jedes Projekt installiert, und `test_bl165`
hält die Bedienanleitung gegen die Regeln — eine Tabellenzeile, kein neuer
Abschnitt. Die Messung nicht in `team-status`: Es läuft bei jedem Aufruf, und
ein langsamer Start bremst es selbst.

**Tests:** für die Doku die bestehenden Wächter; für die Messung ein Fall auf
Windows mit einer Interpreter-Attrappe, die schläft.

## `BL-362` — die `CLAUDE*`-Variablen der aufrufenden Sitzung

**Wo:** `team_claude_schreiben` `bash/lib.sh:777-785`;
`Team-ClaudeSchreiben` `pwsh/lib.psm1:2467-2496`; die Warnung in
`team-status.sh` und `team-status.ps1`.

**Bauen:**

- Eine feste Liste der Namen, die eine Sitzung setzt — mindestens die aus der
  Meldung (`CLAUDECODE`, `CLAUDE_CODE_ENTRYPOINT`, `CLAUDE_CODE_SESSION_ID`,
  `CLAUDE_CODE_CHILD_SESSION`, `CLAUDE_CODE_MESSAGING_SOCKET`,
  `CLAUDE_CODE_MESSAGING_TOKEN`, `CLAUDE_EFFORT`, `CLAUDE_PID`). Die Sitzung
  der Triage trug 17, darunter auch `CLAUDE_CODE_EXECPATH`,
  `CLAUDE_CODE_CHILD_NOTES_DIR` und `CLAUDE_CODE_SESSION_ATTENDED`: die Liste
  an `env` einer echten Sitzung der installierten CLI nachmessen, nicht von
  hier abschreiben.
- bash: `env -u NAME …` vor `"$TEAM_CLAUDE_BIN"`. pwsh: die Werte vor dem
  Aufruf sichern, entfernen, im `finally` zurücksetzen.
- `team-status` warnt einmal, wenn `CLAUDECODE` gesetzt ist.

**Fallen:**

- Nicht pauschal `CLAUDE*`: `CLAUDE_CONFIG_DIR` und
  `CLAUDE_CODE_USE_BEDROCK` sind gewollt, und `BL-370` **setzt**
  `CLAUDE_CODE_DISABLE_AUTO_MEMORY`.
- Den API-Schlüssel stellt der Aufrufer voran (Kommentar über
  `team_claude_schreiben`); die Entfernung darf diesen Weg nicht berühren.
- pwsh: Die Meldung fand, dass Entfernen im PowerShell-Werkzeug der Sitzung
  nicht hielt (14 blieben im Kind). Dass es im Skript der Bibliothek hält, ist
  an einem Kindprozess zu belegen, nicht anzunehmen — Nachweis auf Windows.
- `BL-337` baut dieselbe Zeile um (`stream-json`); in einem Zug, oder
  `BL-337` zuerst.

**Tests:**

- Eine CLI-Attrappe schreibt ihre Umgebung in eine Datei. Aufruf mit
  gesetztem `CLAUDECODE`, `CLAUDE_CODE_SESSION_ID` und `CLAUDE_CONFIG_DIR`:
  Die ersten beiden fehlen im Kind, das dritte bleibt. Gegen den alten Stand:
  alle da.
- pwsh: Nach dem Aufruf trägt der aufrufende Prozess wieder alle.

## `BL-363` — xdist über die `addopts`

**Wo:** `geteilt/tools/smoke_warten.py:223-247` (`umgebung`), `:160`
(`XDIST_OPTION`), `:186` (`_interpreter`). Gerufen über
`team_smoke_umgebung_befund` (`bash/lib.sh:1377`, `pwsh/lib.psm1:2231`),
beide mit dem Befehl allein und der Projektwurzel als Arbeitsverzeichnis.

**Bauen:**

- Trägt der Befehl selbst kein `-n`/`--dist` und startet er pytest, gelten
  die `addopts` der einen Konfigurationsdatei, die pytest nähme (die erste
  passende in pytests Reihenfolge), dazu `PYTEST_ADDOPTS`. Ein
  `-o addopts=` im Befehl hebt die Datei-`addopts` auf.
- `pyproject.toml` über `tomllib`; ohne (Python vor 3.11) eine Meldung „nicht
  lesbar", nicht still.
- Der Feldfix (`HM-49` in `Feld H`) liegt in der Ablage des Felds; als
  Vorlage lesen, nicht übernehmen.

**Fallen:**

- pytest liest genau eine Datei. Mehrere zu lesen meldet einen Befund, den
  pytest nicht hätte — genau das tut der Feldfix.
- Muss im Kit stehen, bevor die Abnahmekaskade in `Feld H` läuft: Das Update
  dafür ersetzt die lokal geänderte Datei (`BL-270`).
- `test_bl320` hält das heutige Verhalten am Befehl fest; seine Fälle
  bleiben.

**Tests:**

- `addopts = "-n auto"` in `pyproject.toml`, eine Interpreter-Attrappe, die
  die Probe mit 3 beantwortet (so hat es das Feld getestet): Befund, Exit 3.
  Gegen den alten Stand: 0 (so nachgestellt).
- Dasselbe in `pytest.ini`; `addopts` ohne `-n` → kein Befund; `-o addopts=`
  im Befehl → kein Befund; `PYTEST_ADDOPTS="-n 2"` → Befund.
- Zwei Dateien mit `addopts`, die von pytest gewählte ohne `-n` → kein
  Befund.

## `BL-364` — nicht hier bauen, Strang von Skizze H

Die Regeldateien passen nicht in ein 32K-Fenster. Für den ersten Schritt des
Strangs (die Programm-Stufe, nur der Bau) trägt das nichts aus: Das Programm
gibt dem Modell feste, kleine Aufträge und lädt die Regeldatei nicht. Fällig
wird es beim Schritt „Prüfrollen lokal" (Frage 4): Dort braucht jede Rolle
einen kurzen Auftrag neben dem langen, und ein Wächter hält beide gegeneinander.
Eine Kürzung der Regeldatei für die entfernten Rollen ist davon unabhängig und
läuft über das Regel-Inventar, weil sie keine Geltung verlieren darf.

## `BL-365` — alte Steuerzeichen

**Wo:** `geteilt/tools/steuerzeichen.py:182` (`dateien_seit`), `:218`
(`aus_dem_commit`), `:276` (`funde_in`), `:380` (`pruefen`). Gerufen über
`team_steuerzeichen_pruefen` (`bash/lib.sh:2264`, `pwsh/lib.psm1:2053`);
die Ausgänge in `frank.*` (Exit 45) und in Ralphs Nachlauf
(`stufe_steuerzeichen_halt`, `bash/entry/ralph.sh:111`).

**Bauen:** Bei `--seit REV` je berührter Datei die Funde in `REV` und in
`HEAD` ermitteln. Ein Fund an `HEAD`, dessen Zeileninhalt (mit dem Byte) in
`REV` schon vorkommt, ist alt: Hinweis „stand schon vor diesem Lauf da" mit
Datei und Zeile, kein Exit 3. Nur neue zählen für Exit 3. Fehlt die Datei in
`REV`, ist alles neu.

**Fallen:**

- Nicht über die Diff-Zeilen: Ein CR ohne LF lässt git die Datei als binär
  einstufen (Modulkopf von `steuerzeichen.py`); dann liefert der Diff keine
  Zeilen, und ein neues Byte ginge durch.
- Als Multimenge zählen, nicht als Menge: Dieselbe Zeile kann zweimal
  vorkommen, und ein zweites Exemplar ist neu.
- Die Modi ohne `--seit` (Arbeitsbaum, `--versioniert`) bleiben, wie sie sind.

**Tests:** der nachgestellte Fall — CR in einem alten Eintrag, Start, ein
sauberer Eintrag darüber: Exit 0 mit Hinweis. Gegen den alten Stand: Exit 3.
Ein neues CR im neuen Eintrag → Exit 3 mit dessen Zeile. Ein neues CR, das
die Datei für git binär macht → Exit 3.

## `BL-366` — das Beutebuch-Archiv als Team-Artefakt

**Wo:** `geteilt/tools/schreibzone.py:46-49` (`TEAM_ARTEFAKTE`);
`geteilt/tools/beutebuch.py:116` (`ARCHIV`).

**Bauen:** `beutebuch-archiv.md` in `TEAM_ARTEFAKTE`, dazu ein Test, der
beide Namen gegeneinander hält, statt dass ein Werkzeug das andere
importiert.

**Fallen:** Mit `--archiv-pfad` kann das Archiv anders heißen; dann bleibt der
Hinweis, und das ist richtig.

**Tests:** `schreibzone.py pruefen` mit `plans/beutebuch-archiv.md` → nicht
gemeldet. Gegen den alten Stand: gemeldet.

## `BL-367` — `/backups/` und der Ersetzungsweg

**Wo:** `bootstrap/gitignore.fragment:22`; `geteilt/tools/kit_basis.py:162-189`
(`gitignore`); der Abgleich `gitignore_abgleich` in `bash/install.sh:211-258`
und `Gitignore-Abgleich` in `pwsh/install.ps1:844`;
`geteilt/tests/test_bl269_laufzeitartefakte_an_allen_stellen.py:51-57`
(`AUSNAHMEN`).

**Bauen:**

- Das Fragment trägt `/backups/`.
- `kit_basis.py gitignore`: Zeilen der alten Basis, die die Kit-Fassung nicht
  mehr trägt und die im Kit-Block des Projekts unverändert stehen, werden
  entfernt und gemeldet — danach die neuen nachgetragen wie heute.
- Ein Test über das Fragment: Jede Ordnerzeile ohne Schrägstrich am Anfang
  oder in der Mitte greift auch unter `src/<x>/`; erlaubt nur mit Grund (die
  Punkt-Ordner des Kits).

**Fallen:**

- Nur im Kit-Block ersetzen; er beginnt mit der Kopfzeile
  `T.E.A.M.-Loop-Laufzeitartefakte`. Eine gleichlautende Zeile im eigenen Teil
  des Projekts bleibt.
- `test_bl269` führt `backups/` als Ausnahme; der Schlüssel zieht mit, sonst
  prüft der Fall die neue Zeile gegen das Guard-Muster.
- Der Projektfix in `Feld I` (`/backups/` von Hand) muss das Update
  überstehen: Dort steht die neue Zeile schon, die alte nicht mehr.
- Zusammen mit `BL-344`, der die Basis nach dem Update fortschreibt.

**Tests:** `git check-ignore` mit dem Fragment: `src/x/backups/a` nicht
ignoriert (gegen den alten Stand: Zeile 22, so nachgestellt),
`backups/update-1/x` ignoriert. Update eines Projekts mit alter Basis und
unverändertem Block: `backups/` weg, `/backups/` da, gemeldet. Eine eigene
Zeile `backups/` außerhalb des Blocks bleibt.

## `BL-368` — der Reproducer einer Testlücke ist rot

**Wo:** `bootstrap/CLAUDE.md.vorlage:176-189` (Punkt 2 des
Beutezug-Dreisatzes); `geteilt/prompts/rolle-harry.md` und `rolle-marv.md`
(je 45 Zeilen); das Regel-Inventar (`doku/regel-inventar.md`,
`geteilt/kit-regelinventar.py`); Franks Schritt 0 in
`bash/entry/frank.sh:125-129` und `pwsh/entry/frank.ps1`.

**Bauen (Empfehlung (a)):** ein Satz in Punkt 2 — ist der Fund selbst eine
Testlücke, legt der Finder den Reproducer als roten Test der fehlenden
Zusicherung ab (`xfail` mit `strict=True`), nie als schon erweiterten, grünen
Test; sonst kann Franks Schritt 0 nicht rot werden. NORM-Zeile im
Regel-Inventar, zeilenneutral in beide Briefings.

**Fallen:** Harry und Marv stehen auf 45 Zeilen (`test_stufe90_briefings`);
beide zugleich ändern. Zusammen mit `BL-351` und `BL-372` (1), die denselben
Abschnitt anfassen — sonst dreimal am Regel-Inventar.

**Tests:** `kit-regelinventar.py` kennt die neue NORM-Zeile; ein Doku-Fall,
dass beide Briefings den Satz tragen.

## `BL-369` — CHANGELOG-Einträge nach dem Versionsschnitt

**Wo:** Franks Prompt `bash/entry/frank.sh:134`, `pwsh/entry/frank.ps1:141`,
`geteilt/prompts/rolle-frank.md:22`; Ralphs Prompt `bash/entry/ralph.sh:166`,
`pwsh/entry/ralph.ps1:156`, `geteilt/prompts/rolle-ralph.md:9`. Franks
Dreisatz-Prüfung `frank.sh:200-233`, `frank.ps1:201-229`; Ralphs Nachlauf
`stufe_steuerzeichen_halt` (`ralph.sh:111`, `ralph.ps1:104`). Der Schnitt:
`geteilt/prompts/rolle-architekt.md` (Release-Strategie) und
`bootstrap/TEAM.md`. Vorlage `bootstrap/CHANGELOG.md:11-17`.

**Bauen:**

- Eine Bibliotheksfunktion beider Bahnen, die den Diff am CHANGELOG zwischen
  Start und `HEAD` liest: Liegt eine hinzugefügte Zeile unterhalb der ersten
  Versionsüberschrift, ein Hinweis mit Zeile; bei Frank zusätzlich, wenn die
  Fundnummer im `[Unreleased]`-Block fehlt. Kein Exit, kein Rollback.
- Aufruf nach Franks Dreisatz-Prüfung und in Ralphs Nachlauf nach der
  Quittung; der Abschlussbericht sammelt die Hinweise.
- Prompts: „im `[Unreleased]`-Block; fehlt dort die Überschrift, lege sie
  dort an — nie unter einer Versionsnummer" (Ralph nach Entscheid).
- Architekt und `TEAM.md`: beim Schnitt die leeren Überschriften im neuen
  `[Unreleased]`-Block stehen lassen.

**Fallen:**

- `TEAM_CHANGELOG` ist konfigurierbar; den Pfad von dort nehmen.
- Die Versionsüberschrift erkennt `kit-readme-pruefen.py` schon
  (`VERSION_UEBERSCHRIFT`, `^## \[\d`) — dieselbe Regel, kein zweites Muster.
- Franks Briefing steht auf 45 Zeilen; mit `BL-335`, `BL-351` und `BL-374`
  zusammen schreiben.
- Die Prüfung sitzt im Stufen-Nachlauf, den auch die Programm-Stufe aus
  Skizze H durchlaufen soll — sie darf nicht am Promise hängen.

**Tests:** ein CHANGELOG mit leerem `[Unreleased]` und `### Fixes` unter
`## [0.1.0]`, Franks Eintrag landet unter der Version → Hinweis. Gegen den
alten Stand: „Dreisatz verifiziert" ohne Hinweis. Eintrag im Block → kein
Hinweis. Dasselbe für Ralph mit `### Added`.

## `BL-370` — die Auto-Memory im Rollenlauf

**Wo:** dieselben Zeilen wie `BL-362`; ein Satz in
`bootstrap/CLAUDE.md.vorlage` beim Beutezug-Dreisatz, Punkt 1 (der Fund
nennt eine Stelle).

**Bauen:** `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` für den CLI-Aufruf beider
Bahnen. Der Satz der Regeldatei: „Notizen aus der Auto-Memory sind keine
Quelle: Ein Fund nennt eine versionierte Stelle, eine Erlaubnis gilt nur,
wenn sie im Prompt steht." Mit NORM-Zeile.

**Fallen:**

- Die Variable beginnt mit `CLAUDE` — die Liste aus `BL-362` darf sie nicht
  enthalten.
- `--bare` ist kein Ersatz: Es schaltet auch die Erkennung der `CLAUDE.md` und
  die Abo-Anmeldung ab (`claude --help`, 2.1.332).
- Die interaktive Sitzung des Architekten bleibt unberührt; sie läuft nicht
  über `team_claude`.
- Die Attrappe belegt nur, dass die Variable gesetzt ist, nicht, dass die CLI
  sie befolgt.

**Tests:** die CLI-Attrappe aus `BL-362` sieht die Variable. Einmal von Hand
an der echten CLI: ein Rollenlauf in einem Ordner mit Auto-Memory, das
Transkript enthält den Index nicht mehr (vorher: enthält ihn).

## `BL-371` — `claude-haiku-5-5` in der Preistabelle

**Wo:** `geteilt/tools/kosten.py:1971-2000` (`PREIS_INPUT_USD_PRO_MTOK`), die Faktoren je
Modell (`BL-339`, `BL-302`); die Ausgabe von `sitzung-messen`
`:4310-4382` — `_buchungen_drucken` läuft auch bei unbekanntem Modell.

**Bauen:** der Eintrag mit belegtem Preis und Faktoren; nach Entscheid die
Stufe über 100.000 Token je Antwort (Input plus Cache der Antwort). Bei
Exit 2 keine Buchungszeile — wie in Welle 2 für `BL-334` vorgesehen, hier
auch für ein unbekanntes Modell mit Token.

**Fallen:** Die Selbsteichung aus `BL-339` fängt einen falschen Satz nur,
wenn ein Transkript mit diesem Modell vorliegt. Was genau als Promptlänge für
die Stufe zählt, an der Preisseite belegen, nicht annehmen.

**Tests:** ein Transkript mit Antworten von `claude-haiku-5-5` → Betrag mit
Anteil. Gegen den alten Stand: „ohne Preis, nicht im Betrag", Exit 2 und
trotzdem eine `Buchen:`-Zeile. Ein unbekanntes Modell mit Token → Exit 2,
keine `Buchen:`-Zeile.

## `BL-372` — der Fund, der den Menschen braucht

**Wo:** das Ausschlusskriterium `bootstrap/CLAUDE.md.vorlage:229-239`, die
Status-Kette `:305-307`; `geteilt/tools/beutebuch.py:462` (`hinweise_text`);
Exit 43 in `bash/entry/frank.sh:281-294` und `pwsh/entry/frank.ps1`; Axels
Ergebnis `bash/entry/axel.sh:145-150`, `pwsh/entry/axel.ps1:155`; die
Fix-Runden `vollautomatik.sh:507-576`, `vollautomatik.ps1:631-712`.

**Bauen (1), ohne Entscheidung:** ein Hinweis in `hinweise_text` — Status
`an Frank übergeben` und eine Reproducer- oder Stand-Zeile mit „Entscheid",
„Probe", „Stakeholder" oder „nötig" → „Braucht dieser Fund den Menschen? Dann
nicht an Frank (Ausschlusskriterium)". Das Kriterium bekommt die Gattung:
Braucht der Fix einen Entscheid oder einen Lauf, den nur der Mensch liefern
kann, geht der Fund mit dem, was fehlt, an den Menschen. **Nach Entscheid:**
der schlanke Ausgang aus der Fragen-Tabelle.

**Fallen:** derselbe Absatz wie `BL-351` (b), Welle H4. Der Hinweis steht
neben dem aus `BL-289`, den `BL-373` ändert — beide in derselben Funktion.
Exit 43 schützt bezahlte Arbeit vor dem Rollback (`BL-214`); ein neuer
Ausgang darf das nicht für den Normalfall aufweichen.

**Tests:** der nachgestellte Block (Reproducer „nicht angelegt; Entscheid des
Stakeholders nötig", Status `an Frank übergeben`) → Hinweis. Gegen den alten
Stand: Exit 0 ohne Hinweis.

## `BL-373` — die Erwartungsform

**Wo:** `geteilt/tools/beutebuch.py:451-505` (`TESTBEFEHL_RE`, `ZITAT_RE`,
`hinweise_text`); `geteilt/tests/test_bl289_befehlsergebnis_wird_belegt.py`.

**Bauen:** Steht in der Zeile des Testbefehls oder in der folgenden
„Erwartung", „erwartet", „soll rot" oder „nicht ausgeführt", entfällt der
Hinweis.

**Fallen:** Der Feldfall aus `BL-289` muss weiter gemeldet werden; die Fälle
in `test_bl289` bleiben.

**Tests:** der nachgestellte Block (Befehl mit „Erwartung: 1 xfailed (nicht
ausgeführt, Read-Only)") → kein Hinweis. Gegen den alten Stand: Hinweis.

## `BL-374` — der Halbsatz in der Stand-Zeile

**Wo:** `geteilt/tools/beutebuch.py:514` (`_stand_mitziehen`), `:751`
(`set`); Franks Prompt Schritt 3 (`frank.sh:134-137`, `frank.ps1:141`) und
`rolle-frank.md:22`.

**Bauen:** `set <HM> <Status> --stand "<Halbsatz>"` schreibt „Stand: <Datum>
— <Halbsatz>"; ohne `--stand` wie heute. Franks Prompt: bei `erledigt` den
Halbsatz mitgeben, was gebaut ist und was offen bleibt; ein bewusst offener
Rest wird ein neuer Fund `offen` (Empfehlung).

**Fallen:** Der Halbsatz trägt Anführungszeichen und Umlaute; auf der
pwsh-Bahn reicht `Team-Werkzeug` ihn weiter — das Quoting dort am Kind
belegen. Franks Briefing an der 45-Zeilen-Grenze, zusammen mit `BL-369`.

**Tests:** `set HM-1 'erledigt (Frank-Fix, abc)' --stand 'Teil 1 gebaut, Teil
2 offen als HM-2'` → die Stand-Zeile trägt den Halbsatz. Gegen den alten
Stand: unbekanntes Argument bzw. die Formel. Ohne `--stand` → wie heute.

## `BL-375` — die Auswerteregel zieht mit

**Wo:** der Satz aus `BL-325` in `bash/lib.sh:188` und `pwsh/lib.psm1:402`;
Franks Dreisatz-Prüfung `frank.sh:200-233`, `frank.ps1:201-229`; die
Konfigurationsvorlagen `bash/entry/team.config.sh` und
`pwsh/entry/team.config.ps1`.

**Bauen:** (2) ein Satz im `BL-325`-Text beider Bibliotheken: Ändert ein Fix,
was im Log steht oder wann, zieht er die Auswerteregel im selben Commit nach,
auch wenn der Fund sie nicht nennt. Nach Entscheid (1):
`TEAM_LAUFZEIT_AUSWERTUNG` und ein Wert für das Präfix, leer per Default;
die Quittung meldet einen Hinweis, wenn der Diff einer Produktdatei eine Zeile
mit dem Präfix hinzufügt oder ändert und die Auswertung nicht berührt.

**Fallen:** Neue Werte brauchen einen Bibliotheks-Default (`BL-200`), das
Update trägt sie nach (`BL-311`), `test_bl200` und `test_bl117` halten die
Bahnen gegeneinander; `test_bl325` prüft den Satz.

**Tests:** ein Diff mit neuer Präfix-Zeile im Programm, die Auswertung
unberührt → Hinweis; Auswertung berührt → keiner; Werte leer → keine Prüfung.

## `BL-376` — die Rundenlimit-Warnung

**Wo:** `bash/entry/vollautomatik.sh:505-576` (Warnung `:576`),
`pwsh/entry/vollautomatik.ps1:631-712` (Warnung `:711-713`).

**Bauen:** ein Merker beim `break` für „nichts mehr zu tun"; die Warnung nur
ohne ihn.

**Tests:** `TEAM_MAX_RUNDEN=1` und ein Beutebuch ohne übergebenen Fund →
keine Warnung. Gegen den alten Stand: Warnung. Arbeit in jeder Runde bis zum
Limit → Warnung wie heute.

---

## Nachweis

- Auf der Bau-Maschine: `bash bash/kit-test.sh` und
  `python3 -m pytest geteilt/tests -q` im Kit selbst.
- Auf der Windows-Maschine danach: `pwsh -File pwsh/kit-test.ps1` aus einer
  bereinigten Umgebung (ohne `CLAUDE*`, `TEAM_*`,
  `PSExecutionPolicyPreference`). Erst dort belegt: die pwsh-Hälften von
  `BL-360`, `BL-362` (das Entfernen hält im Kind), `BL-369`, `BL-375` und
  `BL-376`, dazu die Messung aus `BL-361`.
- `BL-370` einmal an der echten CLI: Transkript eines Rollenlaufs ohne den
  Index der Auto-Memory.
- Jeder neue Test ist gegen den Stand vor seinem Fix **rot**.
- Die README-Zahlen nach allen Bauten an einer frischen Installation messen,
  dann `python3 geteilt/kit-readme-pruefen.py --faelle N --testdateien N
  --dateien N` und `python3 geteilt/kit-regelinventar.py`.

## Danach

- Jeden Eintrag mit Begründung ins [Archiv](backlog-archiv.md) verschieben,
  `CHANGELOG.md` unter `[Unreleased]` ergänzen und im README die Zahl der
  offenen Einträge nachziehen. Der README-Wächter rechnet nach.
- `BL-364` bleibt offen; gebaut wird er im Strang von Skizze H.
- Wird in Teilen gebaut, die erledigten Abschnitte hier streichen. Der letzte
  Bau-Commit löscht diese Datei und die Hinweise auf sie in `backlog.md` und
  in `roadmap-skizzen.md` (Frage 8).
- Erst nach grünem Nachweis pushen.
