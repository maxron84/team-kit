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
- **Entschieden am 2026-12-04:** jede Frage unten wie empfohlen.
- **Gebaut am 2026-12-04** auf der Linux-Maschine: Welle H1 — `BL-359`,
  `BL-363` und Teil (3) von `BL-360` —, zusammen mit Welle A der Übergabe zu
  `BL-344` bis `BL-357`. `BL-359` und `BL-363` sind im Archiv, ihre
  Abschnitte hier gestrichen; von `BL-360` bleibt Teil (4) für Welle H5. Was
  Windows nachweisen muss, steht unter **Nachweis**.
- **Gebaut am 2026-12-04, zweite Sitzung:** Welle H7 — `BL-361`, `BL-365`,
  `BL-366` und `BL-373` — und Welle H2 — `BL-371` und der Nachtrag zu
  `BL-329` — zusammen mit Welle 2 der Übergabe zu `BL-328` bis `BL-343`.
  Alle im Archiv bis auf `BL-329` (`teilweise`), ihre Abschnitte hier
  gestrichen. Die Preise für `claude-haiku-5-5` sind an der Preisseite
  bestätigt (Stand 2026-12-04); dort steht auch, was als Promptlänge zählt:
  alle Input-Token der Anfrage, Cache-Lesen und -Schreiben eingeschlossen.
- **Gebaut am 2026-12-04, vierte Sitzung:** Welle H3 (`BL-367`) zusammen
  mit Welle D der Übergabe zu `BL-344` bis `BL-357` (`BL-344`). Im Archiv, der
  Abschnitt hier gestrichen.
- **Gebaut am 2026-12-04, vierte Sitzung, Fortsetzung:** der Nachtrag zu
  `BL-357` (die vierte Stelle in `TEAM.md`), mit Welle F der Übergabe zu
  `BL-344` bis `BL-357`. Offen ist von den drei Nachträgen damit nur noch
  der zu `BL-337` (Welle H6).
- **Gebaut am 2026-12-05, erster Commit (Regeltexte, mit Welle 4 und E):**
  Welle H4 — `BL-368` (im Archiv) und `BL-372` (1), das erweiterte
  Ausschlusskriterium und der Hinweis in `beutebuch.py lint` (`BL-372` ist
  `teilweise`; der schlanke Ausgang kommt mit H5). Der Abschnitt zu `BL-368`
  ist gestrichen.
- **Gebaut am 2026-12-05, zweiter Commit (Frank, Beutebuch, CHANGELOG):** aus
  Welle H5 `BL-369` (`team/tools/changelog.py`, gerufen von Frank, Ralph und
  dem Abschlussbericht), `BL-374` (`beutebuch.py set … --stand`) und der
  Ausgang aus `BL-372` (Exit 46 von `frank.*`, die Fix-Phase nimmt den
  nächsten Fund, der Bericht nennt den eskalierten). Alle drei im Archiv,
  ihre Abschnitte hier gestrichen. Offen aus H5: `BL-375`, `BL-376` und
  `BL-360` (4), mit `BL-341`.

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
- **Ohne Bezug zu diesen Stellen (3), gebaut 2026-12-04 in Welle H7:**
  `BL-365`, `BL-366`, `BL-373` — klein und früh gebaut: `BL-365` hielt jeden
  weiteren Lauf an, `BL-373` erzog zum Überlesen.
- **In den Strang (1):** `BL-364`, beim Schritt „Prüfrollen lokal" (Frage 4).

Gebaut sind davon seit 2026-12-04 `BL-359`, `BL-363` und `BL-360` (3) —
Welle H1 —, `BL-361`, `BL-365`, `BL-366`, `BL-373` — Welle H7 —,
`BL-371` — Welle H2 — und `BL-367` — Welle H3.

| Welle | Einträge | Zusammen mit | Warum so |
|---|---|---|---|
| H1 | `BL-359`, `BL-363`, `BL-360` (3) | Welle A der Übergabe zu `BL-344` bis `BL-357` (`BL-346`, `BL-345`) | **gebaut 2026-12-04** |
| H2 | `BL-371`, Nachtrag zu `BL-329` | Welle 2 der Übergabe zu `BL-328` bis `BL-343` (`BL-339`, `BL-334`, `BL-329`, `BL-332`) | **gebaut 2026-12-04** |
| H3 | `BL-367` | Welle D (`BL-344`) | **gebaut 2026-12-04** |
| H4 | `BL-368`, `BL-372` (1) | Welle E (`BL-351`) | **gebaut 2026-12-05** (Regeltexte, mit Welle 4 und E) |
| H5 | `BL-369`, `BL-374`, `BL-375`, `BL-376`, `BL-360` (4), `BL-372` nach Entscheid | Welle 4 (`BL-341`, `BL-335`) | `BL-369`, `BL-374` und der Ausgang aus `BL-372` **gebaut 2026-12-05**; `BL-375`, `BL-376` und `BL-360` (4) kommen mit `BL-341` (das Ende der Fix-Phase und der Abschlussbericht) |
| H6 | `BL-362`, `BL-370` | Welle 5 (`BL-337`) | der eine CLI-Aufruf auf beiden Bahnen |
| H7 | `BL-365`, `BL-373`, `BL-366`, `BL-361` | — | **gebaut 2026-12-04** |
| — | `BL-364` | Strang von Skizze H | **nicht hier bauen**, siehe unten |

Jede Welle H*n* wird in derselben Sitzung gebaut wie die Welle, mit der sie
geht — nicht danach als eigener Durchgang. Größen: S sind `BL-370`, `BL-376`,
`BL-368` (a) und `BL-374` (1). M sind `BL-360` (4), `BL-362`,
`BL-367` und `BL-369`. `BL-372` ist mit (1) S, mit Franks zweiter
Quittungsform L; `BL-375` mit dem Satz S, mit der Prüfung M.

## Fragen an den Owner

**Entschieden am 2026-12-04: alle wie empfohlen.** Der Owner hat die Liste
mit „wie empfohlen" beantwortet; der Entscheid steht auch in der Statusspalte
jedes Eintrags in `backlog.md`. `BL-359` ist danach so gebaut (Archiv).
Alles, was hier nicht steht, ist ohne Entscheidung baubar.

| Eintrag | Frage | Empfehlung der Triage = Entscheid |
|---|---|---|
| `BL-362` | Feste Liste der Sitzungsvariablen, oder alles mit `CLAUDE` außer einer Erlaubnisliste? | feste Liste — eine Erlaubnisliste müsste jede gewollte Einstellung kennen, auch die, die die CLI noch einführt |
| `BL-364` | Eine Längengrenze für die Regeldateien, und für welches Fenster? | im Strang entscheiden, beim Schritt „Prüfrollen lokal"; vorher fehlt der Maßstab |
| `BL-368` | Nur die Regel für Harry und Marv (der Reproducer einer Testlücke ist rot), oder auch eine Quittungsform „durch Reproducer erledigt"? | nur die Regel |
| `BL-369` | Schreibt Ralph je Stufe einen Added-Eintrag? | ja — der `[Unreleased]`-Block ist der Übergabepunkt aller Rollen, und ohne Eintrag fehlt die Stufe in den nächsten Versionsnotizen; dann gelten Prompt und Prüfung für beide Rollen |
| `BL-372` | Nur der Hinweis im Lint und das erweiterte Ausschlusskriterium, oder dazu ein Ausgang für Frank, wenn er an den Menschen eskaliert? Ein Axel-Ausgang „wartet auf den Menschen"? | (1) sofort; dazu schlank: Setzt Frank `an Mensch eskaliert`, gilt das als Ausgang — die Fix-Phase nimmt den nächsten Fund statt Exit 43, der Bericht listet ihn; kein neues Promise, kein Axel-Ausgang |
| `BL-374` | Ein eigener Status „erledigt bis auf einen benannten Rest"? | nein — der Rest wird ein neuer Fund `offen`, wie ein Beifang, und die Stand-Zeile nennt ihn; so hat es `Feld I` gelöst, und die Status-Kette lesen drei Werkzeuge |
| `BL-375` | Zwei neue Konfigurationswerte (Pfad der Auswerteregel, Log-Präfix) für einen Hinweis in Franks Quittung? | ja, mit leerem Default — der Satz im Prompt stand schon da und wurde dreimal in einer Fix-Phase übergangen |

---

## `BL-360` (4) — die Dauer der Suite im Bericht

**Stand 2026-12-04:** Teil (3) ist gebaut (Archiv folgt mit (4)):
`smoke_warten.py dauer` druckt die Sekunden des jüngsten abgeschlossenen
eigenen Laufs, ohne Lauf nichts; `SMOKE_ZEILE` und `SMOKE_SUFFIX` nennen sie,
über der Frist steht der Zwei-Schritt-Weg vorn. Die Lesart der Zeiten (Start
aus der Kennung, Ende aus der `.rc`) steht im Werkzeug und in
`test_bl360_die_dauer_der_suite_steht_im_prompt.py`.

**Wo:** Die Warnung in `team_quittung_selbstpruefung` (`bash/lib.sh`,
`pwsh/lib.psm1`, Suchwort „75 %"). Volle Suite am Phasenende:
`voller_smoke_am_phasenende` in `vollautomatik.sh`, `Voller-Smoke-Am-Phasenende`
in `vollautomatik.ps1`. Der Abschlussbericht beider Vollautomatiken.

**Bauen:** Der Abschlussbericht nennt die jüngste Dauer und warnt ab 75 % der
Frist, aus derselben Quelle (`smoke_warten.py dauer`) und den eigenen
Messungen der Vollautomatik — in Welle H5, zusammen mit `BL-341`, der am Ende
der Fix-Phase ohnehin misst.

**Fallen:**

- Läufe im Vordergrund hinterlassen keine Dauer; dann nennt der Bericht
  „unbekannt", keinen Schätzwert.
- Die Warnung in der Selbstprüfung bleibt; sie ist dort richtig, nur nicht
  allein.

**Tests:** Eine Dauer über 75 % der Frist und jede Stufe mit Promise → die
Warnung steht im Bericht. Gegen den alten Stand: fehlt.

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
- **Aus `BL-359` (gebaut 2026-12-04):** `smoke_warten.py` wählt in einer
  Rolle nach `CLAUDE_CODE_SESSION_ID` — der Kennung, die die CLI der Rolle
  für ihr Bash-Werkzeug selbst setzt. Die Liste nimmt dem CLI-Aufruf nur die
  geerbte des Aufrufers; das widerspricht sich nicht, gehört aber in einen
  Fall: Die Attrappe sieht die geerbte Kennung nicht mehr. Dass die echte CLI
  der Rolle eine eigene setzt, ist an der echten CLI zu belegen, zusammen mit
  `BL-370`.

## `BL-364` — nicht hier bauen, Strang von Skizze H

Die Regeldateien passen nicht in ein 32K-Fenster. Für den ersten Schritt des
Strangs (die Programm-Stufe, nur der Bau) trägt das nichts aus: Das Programm
gibt dem Modell feste, kleine Aufträge und lädt die Regeldatei nicht. Fällig
wird es beim Schritt „Prüfrollen lokal" (Frage 4): Dort braucht jede Rolle
einen kurzen Auftrag neben dem langen, und ein Wächter hält beide gegeneinander.
Eine Kürzung der Regeldatei für die entfernten Rollen ist davon unabhängig und
läuft über das Regel-Inventar, weil sie keine Geltung verlieren darf.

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
- Was die gebauten Wellen H1 und H7 auf Windows belegen müssen, steht samt
  Befehlen für die pwsh-Sitzung gesammelt in
  [`windows-nachweis.md`](windows-nachweis.md), je Eintrag ein Punkt zum
  Abhaken. Jede weitere Welle mit blind geschriebener pwsh-Hälfte trägt ihre
  Punkte dort ein.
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
