# Übergabe 2026-12-06 — der Strang von Skizze H: das local kit

**Bauauftrag.** Neu gefasst am 2026-12-06 auf der Linux-Maschine, nach Welle
S1 (`495017f`) und dem Entscheid des Owners vom selben Tag. Die Fassung davor
sah nur den Bau lokal vor (S2 Zuruf, S3 Abnahme als Phase, S4 Rückfall); sie
steht in der Geschichte dieser Datei. Grundlage ist Skizze H in
[`roadmap-skizzen.md`](roadmap-skizzen.md), dazu `BL-354`, `BL-364`, `BL-340`
(Teil B) und `BL-247`. Gebaut wird weiter auf der Linux-Maschine, die
Windows-Maschine prüft. Der letzte Bau-Commit des Strangs löscht diese Datei;
als Beleg bleiben Archiv, CHANGELOG und Commits.

## Das Ziel — Entscheid des Owners, 2026-12-06

Wörtlich, in der Reihenfolge des Gesprächs:

- „Das lokale Teamkit soll 100% lokal laufen."
- „Es soll alles lokal laufen wie in dem Entwicklungsprojekt zuletzt
  abgeschlossen wurde"
- „Ein Ausfeilen des lokalen Teils soll ja hier auch noch stattfinden, bis wir
  eine passende Lösung gefunden haben, ganz auf Cloud zu verzichten und wie
  vorgesehen nur noch OpenRouter als Rückfall nehmen in Ausnahmefällen."
- „Außerdem habe ich bereits mindestens 1 interessantes Feldprojekt im Kopf,
  welches die Weiterentwicklung erheblich vorantreiben sollte, sofern alles
  hierhin wie bisher ordentlich zurückgespielt werden wird, was wir auf alle
  Fälle über Compliance sicherstellen müssen."

Das heißt für den Bau:

1. **Wie `Feld H` zuletzt.** Laut dessen Abschluss-Dokument (Stand nach
   Kaskade 42) lief dort jede Rolle lokal, je über ein Verb der Werkbank:
   `plan` schreibt den Plan aus einem Auftrag; `aushaertung --lokal` prüft
   ihn, schreibt fehlende Abnahmetests und die Startsequenz; dann die Kette
   `bau <plan> <N>`, die volle Suite, `harry`, `marv`, `frank`, `axel` und
   `frank` ein zweites Mal, zum Schluss `entladen`; das Abschluss-Doc
   schreibt `abschluss`. Das Gespräch mit dem Menschen führte der Berater
   (`consultant`: Cline über einen Vermittler der Werkbank, wahlweise im
   Käfig, nur unter Linux). Das Hausmodell ist `qwen3.8-27b-gsq-rco` in LM
   Studio auf einer Karte mit 16 GB: 72K (73.728 Token) für Bau und Plan,
   44K-Turbo, 128K nur für den Berater.
2. **Ausgefeilt wird hier im Kit.** `Feld H` ist abgeschlossen; was dort offen
   blieb, wandert mit (Abschluss-Dokument, Abschnitt 5). Claude bleibt
   Architekt, bis eine lokale Lösung trägt: In `Feld H` bereitete Claude bis
   zuletzt vor und las gegen, und die Abschlüsse des Beraters in den
   Kaskaden 41 und 42 mussten korrigiert werden.
3. **Entfernt nur über OpenRouter, und nur als Ausnahme.** Kein Weg wechselt
   von selbst. Scheitert lokal, hält der Lauf an, und der Mensch entscheidet
   (Exit 47 aus S1). Ein entfernter Lauf geht nur auf ausdrücklichen Zuruf und
   über OpenRouter, wie in `Feld H` (`bau --entfernt`,
   `WERKBANK_OPENROUTER`), nie still zurück zur Agenten-CLI. In `Feld H` war
   ein Rückfall auf Claude oder ein anderes entferntes Modell in lokalen
   Projekten ausdrücklich keine Option (Entscheid vom 2026-10-27).
4. **Der Rückkanal ist Pflicht, bevor ein neues Feld beginnt.** Was ein Feld
   am Kit ändert, die Werkbank eingeschlossen, kommt ins Kit zurück. In `Feld
   H` wuchs die Werkbank neben dem Kit auf rund 12.600 Zeilen, und eine lokale
   Änderung an `smoke_warten.py` hätte das nächste Update still überschrieben
   (`BL-363`).

**Überholt** sind damit drei Stellen von Skizze H vom 2026-12-03: Frage 2
(zuerst nur die Programm-Stufe für den Bau), Frage 4 (die Prüfrollen erst nach
der Abnahme des Baus) und der Satz unter „Was es heute gibt", der Architekt sei
die Sitzung des Menschen und sein Modell wähle der Mensch. Frage 3 gilt in der
Form weiter — die Werkbank zieht je Verbgruppe ins Kit —, aber die Verben der
Rollen ziehen vor dem neuen Feld. Die alte S3 (Abnahme als Phase) und S4
(Rückfall vom Abo auf die API) betreffen das Standard-Kit und rücken nach
hinten.

## Stand beim Schreiben

- **S1 ist gebaut** (`495017f`): `TEAM_WEG_RALPH=lokal`, `TEAM_PROGRAMM_BAU`,
  `TEAM_PROGRAMM_BAU_FRIST`, `team/tools/programmstufe.py` (`fahren`,
  `changelog`), Exit 47, `auth` `lokal`. Was der Vertrag offen ließ, steht
  unten im Abschnitt S1. Die pwsh-Hälfte steht mit fünf Punkten in
  [`windows-nachweis.md`](windows-nachweis.md).
- **S2 ist gebaut** (2026-12-06): `TEAM_WEG_HARRY`, `_MARV`, `_FRANK`,
  `_AXEL`, `TEAM_PROGRAMM_<ROLLE>`, `TEAM_PROGRAMM_ROLLEN_FRIST`,
  `TEAM_PROGRAMM_PROTOKOLL`, `programmstufe.py rolle`. Was der Vertrag offen
  ließ, steht unten im Abschnitt S2; die pwsh-Hälfte mit ihren Punkten in
  [`windows-nachweis.md`](windows-nachweis.md).
- **S3 ist gebaut** (2026-12-06): der Zuruf `--lokal`, `--openrouter`,
  `--entfernt` an allen Einstiegen, der Weg `openrouter` (vor dem Bau
  entschieden, unten „Fragen an den Owner — vor S3“), die Herkunft je Weg,
  dazu `BL-377`, `BL-380` und `BL-381`. Was der Vertrag offen ließ, steht
  unten im Abschnitt S3; die pwsh-Hälfte mit ihren Punkten in
  [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:** schnelle
  Prüfer grün, Kit-Suite 2462 passed (rot nur `test_bl173`), `kit-test.sh`
  grün am 2026-12-07 (1246 s, Linux, ohne pwsh) auf dem Stand von `ae35e30`.
  Der Weg dorthin steht unten im Abschnitt S3 („Im Nachweis gefunden“):
  zwei rote Läufe, einer an einem neuen Test (behoben), einer an `BL-382`
  (lief um 0:01). `kit-test.ps1` offen, als Punkt in
  [`windows-nachweis.md`](windows-nachweis.md).
- **S4 ist gebaut** (2026-12-07): der Einstieg `architekt` mit `plan`,
  `aushaertung` und `abschluss` auf beiden Bahnen, `TEAM_WEG_ARCHITEKT`,
  `TEAM_PROGRAMM_PLAN`, `_AUSHAERTUNG`, `_ABSCHLUSS`, `programmstufe.py
  architekt`; das Planformat des local kit und die Befehle des Architekten in
  der Sequenz als Regel in Vorlage und Briefing; dazu `BL-379` (vor dem Bau
  entschieden, oben „Fragen an den Owner — vor S4“). Was der Vertrag offen
  ließ, steht unten im Abschnitt S4; die pwsh-Hälfte mit drei Punkten in
  [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:** schnelle
  Prüfer grün, Kit-Suite 2514 passed (rot nur `test_bl173`), `kit-test.sh`
  grün am 2026-12-07 (1324 s, Linux, ohne pwsh) auf dem Stand von `c254bb5`,
  im ersten Anlauf. Danach änderten sich nur ein Kommentar in
  `pwsh/lib.psm1` und ein Satz in `TEAM.md` (unten, „Im Nachweis
  gefunden“). `kit-test.ps1` offen, als Punkt in
  [`windows-nachweis.md`](windows-nachweis.md).
- **Python 3.11 ist der Mindeststand des ganzen Kits** (2026-12-07, vor S5,
  Entscheid des Owners; `2b0ea34`): Installer, `kit-einrichten` und `kit-test`
  beider Bahnen verlangen 3.11, das Update nennt einen zu alten Interpreter
  beim Namen. `kit-test.sh` grün (1327 s, Linux, ohne pwsh).
- **S5a ist gebaut** (2026-12-07): die Werkbank des local kit, Verbgruppe (a) —
  der Bau samt Modellzugang — unter `geteilt/werkbank/`, installiert mit
  `install --lokal`. Was der Vertrag offen ließ, steht unten im Abschnitt S5;
  die pwsh-Hälfte mit drei Punkten in
  [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:** schnelle Prüfer
  grün, Kit-Suite 2538 passed (rot nur `test_bl173`), Suite der Werkbank 840
  passed, `kit-test.sh` grün am 2026-12-07 (1456 s, Linux, ohne pwsh) auf dem
  Stand von `4a7ffdd`, im ersten Anlauf — darin Schritt 5d: eine Installation
  mit `--lokal`, ihre Suite dort 840 passed.
- **S5b ist gebaut** (2026-12-07): die Prüfrollen der Werkbank — `harry`,
  `marv`, `frank`, `axel` — im Kit, mit den Pfaden aus der Konfiguration; für
  sie fällt die Prüfung fester Pfade weg. Was der Vertrag offen ließ, steht
  unten im Abschnitt S5b; die pwsh-Hälfte mit einem Punkt in
  [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:** Kit-Suite 2550
  passed (rot nur `test_bl173`), Suite der Werkbank 1205 passed,
  `kit-test.sh` grün am 2026-12-07 (1472 s, Linux, ohne pwsh) auf dem Stand
  von `ff59e46`.
- **S5c ist gebaut** (2026-12-07): der Architekt der Werkbank — `plan`,
  `aushaertung`, `abschluss` — im Kit, mit der Sequenz des Kits und
  `abschluss` über OpenRouter (vor dem Bau entschieden, oben „Fragen an den
  Owner — vor S5c“). Was der Vertrag offen ließ, steht unten im Abschnitt
  S5c; die pwsh-Hälfte mit einem Punkt in
  [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:** schnelle
  Prüfer grün, Kit-Suite 2554 passed (rot nur `test_bl173`), Suite der
  Werkbank 1648 passed, `kit-test.sh` grün am 2026-12-07 (1489 s, Linux, ohne
  pwsh) auf dem Stand von `30faba8`, im zweiten Anlauf — der erste war in
  Schritt 5d rot (unten im Abschnitt S5c, „Im Nachweis gefunden“).
- **S5d ist gebaut** (2026-12-07): die Werkzeuge rund ums Modell — `notiz`,
  `textmass`, `ausschau`, `interview`, `stresstest`, `benchmark`,
  `durchsicht` — samt Messstand im Kit; die Daten der Maschine unter
  `~/.werkbank/`, die Fenster-Messung bleibt in `Feld H` (beides vor dem Bau
  entschieden, oben „Fragen an den Owner — vor S5d“; `BL-383`). Was der
  Vertrag offen ließ, steht unten im Abschnitt S5d; die pwsh-Hälfte mit einem
  Punkt in [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:**
  schnelle Prüfer grün, Kit-Suite 2561 passed (rot nur `test_bl173`), Suite
  der Werkbank 2095 passed und 12 skipped (Fälle nur für Windows),
  `kit-test.sh` grün am 2026-12-07 (1618 s, Linux, ohne pwsh) auf dem Stand
  von `9fde295`, im zweiten Anlauf — der erste war in Schritt 4 rot (unten im
  Abschnitt S5d, „Im Nachweis gefunden“). Damit ist S5 gebaut; es folgen S6
  und S7.
- **S6 ist gebaut** (2026-12-07): der Rückkanal als Pflicht, mit `BL-378`
  (vor dem Bau entschieden, oben „Fragen an den Owner — vor S6“). Was der
  Vertrag offen ließ, steht unten im Abschnitt S6; die pwsh-Hälfte mit einem
  Punkt in [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:**
  schnelle Prüfer grün, Kit-Suite 2570 passed (rot nur `test_bl173`), Suite
  der Werkbank 2098 passed und 12 skipped, `kit-test.sh` grün am 2026-12-07
  (1619 s, Linux, ohne pwsh) auf dem Stand von `142629f`. Es folgt S7, der
  Berater.
- **S7a ist gebaut** (2026-12-07): der Berater (`consultant`) mit dem
  Vermittler, ohne Käfig (vor dem Bau entschieden, oben „Fragen an den Owner —
  vor S7“). Was der Vertrag offen ließ, steht unten im Abschnitt S7; die
  pwsh-Hälfte mit einem Punkt in [`windows-nachweis.md`](windows-nachweis.md).
  **Nachweis:** schnelle Prüfer grün, Kit-Suite 2574 passed (rot nur
  `test_bl173`), Suite der Werkbank 2183 passed und 12 skipped, `kit-test.sh`
  grün am 2026-12-07 (1636 s, Linux, ohne pwsh) auf dem Stand von `b0adda2`,
  im ersten Anlauf. Es folgen S7b (die Stützen und das Briefing) und die Probe
  an K44.
- **S7b ist gebaut** (2026-12-07): die Stützen des Beraters ohne Modell —
  `werkbank.py fakten` und `werkbank.py stand` — und sein Briefing für Cline
  als Fassung des Kits (vor dem Bau entschieden, oben im Abschnitt S7). Was der
  Vertrag offen ließ, steht unten im Abschnitt S7b; die pwsh-Hälfte mit einem
  Punkt in [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:**
  schnelle Prüfer grün, Kit-Suite 2576 passed (rot nur `test_bl173`), Suite
  der Werkbank 2189 passed und 12 skipped, `kit-test.sh` grün am 2026-12-07
  (1637 s, Linux, ohne pwsh) auf dem Stand von `c88f4cd`, im ersten Anlauf;
  ohne Modell an K44 in einer Wegwerf-Kopie von `Feld H` gefahren. Es folgt
  die Probe an K44 mit dem lokalen Modell.
- **Die Probe an K44 ist gefahren** (2026-12-07): Der Ablauf besteht, der
  Inhalt noch nicht — zwei Lücken gegen die Belege, keine Zahl erfunden (unten
  im Abschnitt S7, „Die Probe an K44“). Es folgt S7c, die Nachbesserung, dann
  die Probe noch einmal.
- **S7c ist gebaut** (2026-12-07): die Nachbesserung aus der Probe — der
  Vermittler weist ab, wenn Cline in einem anderen Ordner offen ist; `fakten`
  nennt jeden Satz der Zeile Auftrag als Punkt und den Angreifer eines Funds
  auf eigener Zeile; das Briefing sagt dasselbe. Was der Bau entschied, steht
  unten im Abschnitt S7c; die pwsh-Hälfte mit einem Punkt in
  [`windows-nachweis.md`](windows-nachweis.md). **Nachweis:** schnelle Prüfer
  grün, Kit-Suite 2577 passed (rot nur `test_bl173`), Suite der Werkbank 2199
  passed und 12 skipped, `kit-test.sh` grün am 2026-12-07 (1640 s, Linux, ohne
  pwsh) auf dem Stand von `0e512f5`, im ersten Anlauf. Es folgt die zweite
  Probe an K44, in einer frischen Kopie.
- **Die zweite Probe an K44 ist gefahren** (2026-12-07): Der Berater besteht —
  beide Lücken zu, keine Zahl erfunden, nur im Ordner des Projekts, das Doc
  nach dem Neustart selbst committet. In „Für Menschen“, vom Modell in
  `abschluss --lokal`, steht eine falsche Zahl (unten im Abschnitt S7, „Die
  zweite Probe an K44“). Vor S7d entschieden (oben, „Fragen an den Owner — vor
  S7d“): „Zahlen prüfen (Recommended)“.
- **S7d ist gebaut** (2026-12-07): `abschluss` prüft jede Zahl in „Für
  Menschen“ gegen die Antworten 1 bis 5, im Lauf des Modells wie in Antwort 6
  des Beraters. Was der Bau entschied, steht unten im Abschnitt S7d; die
  pwsh-Hälfte mit einem Punkt in [`windows-nachweis.md`](windows-nachweis.md).
  **Nachweis:** schnelle Prüfer grün, Kit-Suite 2578 passed (rot nur
  `test_bl173`), Suite der Werkbank 2207 passed und 12 skipped, `kit-test.sh`
  grün am 2026-12-07 (1642 s, Linux, ohne pwsh) auf dem Stand von `6b6090a`, im
  ersten Anlauf. Es folgt der kurze Lauf von `abschluss --lokal` zur Probe.
- **Die Probe an K44 besteht** (2026-12-07): Im kurzen Lauf von `abschluss
  --lokal` schrieb das Modell „Für Menschen“ im ersten Versuch, in Form und
  jede Zahl aus den Antworten (unten im Abschnitt S7, „Der Lauf zur Probe“);
  der Berater bestand schon in der zweiten Probe. Damit ist S7 fertig und der
  Strang von Skizze H gebaut. Es folgt die zweite Abnahmekaskade, das neue Feld
  des Owners, ganz lokal.
- **`Feld J` ist angelegt** (2026-12-08): das neue Feld des Owners für die
  zweite Abnahmekaskade, ganz lokal — ein Setup-Assistent für Debian im
  Terminal, das Produkt in Bash, die Tests in pytest. Vor dem Anlegen
  entschieden (unten, „Fragen an den Owner — vor `Feld J`“). Beim Anlegen kam
  `BL-385`: Die Werkbank kennt als Sprache des Produkts nur Python. Entschieden:
  „Bash, erst Kit-Wellen“ — es folgt Welle S8 (unten); das Gespräch über den
  Auftrag von Kaskade 1 geht schon vorher. Dazu `BL-386` (der Installer führt
  `__pycache__` als Bestand) und auf Ansage des Owners `BL-387` (pwsh unter
  Windows, nach S8). Wie angelegt und geprüft wurde, steht unten unter „Die
  Abnahmekaskaden“, Punkt 2.
- **Das erste Gespräch mit dem Berater in `Feld J` ist gelaufen**
  (2026-12-08, 09:30 bis 12:41): Der Auftrag von Kaskade 1 ist committet,
  nur der Systemstand. Der Owner gab dem Kit dabei einen Auftrag, wörtlich
  unten im Abschnitt S7e: eine Verantwortung je Kaskade (`BL-388`). Claude
  las den Mitschnitt gegen; die Lehren für das Briefing stehen in `BL-389`.
  Das Ergebnis des Gesprächs steht unten unter „Die Abnahmekaskaden“,
  Punkt 2.
- **S7e ist gebaut** (2026-12-08, `622fd8b`): eine Verantwortung je Kaskade
  im Briefing des Beraters, in den Kaskaden-Planungsregeln und im Briefing
  des Architekten; die Lehren aus dem Mitschnitt; das Update bringt ein
  neues Briefing ins Projekt. `BL-388` und `BL-389` sind abgetragen. Beim
  Lesen für S8a kam `BL-390`: `bau` weist den Stack der eigenen Vorlage ab
  (`stack = "python"`); S8a behebt es.
- **`Feld J` ist auf S7e aktualisiert** (2026-12-08, `c739b40` in `Feld J`):
  Das Briefing wurde gehoben, die Regel in die `CLAUDE.md` eingearbeitet.
  Der Selbsttest des Updates war rot (22 failed) — die Tests kopieren die
  Konfiguration des Projekts und erwarten die Wege der Vorgabe (`BL-391`).
  Danach nannte `stand` Schritt 1, obwohl der Auftrag committet ist
  (`BL-392`). Beide hat Welle S7f am selben Tag behoben (`62210ea`).
- **S8a ist gebaut** (2026-12-08, `3f8b695`): `stack = "bash"`, `bash -n` vor
  den Tests, die Tests zu einer `.sh`, ein Bash-Projekt im Bauauftrag; dazu
  `BL-390` behoben. `BL-385` ist damit `teilweise`.
- **S8b ist gebaut** (2026-12-08, S8b1 `9b1079f`, S8b2 `1d037d7`): `plan`
  plant in Bash — Schnitt, Vorlage im Zaun `bash` mit `bash -n`, Teile eines
  Skripts mit dem Startblock `start`, Einsetzen, Wortlaut, Testschreiber —,
  und `aushaertung` und `funktion:` in `bau` gelten für `.sh`. Es fehlen die
  Prüfrollen: S8c1 (Harry, Marv) und S8c2 (Frank, Axel).
- **`Feld J` steht auf S8** (2026-12-08, `7dd9901` und `088f12e` in
  `Feld J`): Das Update lief mit grünem Selbsttest (2048 passed, vorher 22
  failed — `BL-391` trägt), `werkbank.toml` trägt `stack = "bash"`, und
  `stand` nennt Schritt 2, `architekt plan` mit dem Auftrag von Kaskade 1.
- **S8 ist fertig** (2026-12-08, S8c1 `51238ba`, S8c2 `18fe213`): Harry,
  Marv, Frank und Axel lesen Bash. `BL-385` ist abgetragen. Nach S8 fragte
  der Owner, welche Sprachen das lokale Kit sonst tragen könnte; entschieden
  ist eine Probe mit dem lokalen Modell vor jeder neuen Sprache (`BL-394`,
  unten „Fragen an den Owner — nach S8“). Neu ist `BL-393`: Das Interview
  der Werkbank kennt Bash nicht und bietet PowerShell an.
- **S9a ist gebaut** (2026-12-09, `24019aa`): Wissen je Sprache — je Sprache
  ein Ordner `geteilt/werkbank/wissen/<sprache>/` mit Index und Karten,
  `werkbank.py wissen [<sprache> [<thema>]]` für den Berater, bis zu drei
  passende Karten in der Anfrage nach der Vorlage und in den Annahmen des
  Plans, Installation, Update, Kit-Stand und das Briefing des Beraters; dazu
  zehn Karten für Bash. Gefragt wurde nichts; was der Bau entschied, steht
  unten im Abschnitt S9. Vor S9c hat der Owner `shellcheck` und `ruff`
  installiert (unten, „Fragen an den Owner — vor S9c“).
- **S9b ist gebaut** (2026-12-09, `30a9972`): zehn Karten für Python; `plan`
  gibt damit auch in einem Python-Projekt die passenden Karten mit. Gefragt
  wurde nichts; was der Bau entschied, steht unten im Abschnitt S9.
- **S9c ist gebaut, Welle S9 ist fertig** (2026-12-09, `e354dcd`): Vor den
  Abnahmetests prüft `bau` jede geänderte Datei mit `shellcheck` (Bash) oder
  `ruff` (Python); es zählt nur, was die Änderung neu hineinbringt. `BL-397`
  ist abgetragen. Es folgt das Update von `Feld J`, dann das Gespräch mit dem
  Berater und `architekt plan` (unten, „Die Abnahmekaskaden“, Punkt 2).
- **Der erste Plan in Bash ist gelaufen und verworfen** (2026-12-09, `Feld J`,
  Kaskade 1): Der Berater arbeitete sauber, `plan` lief lokal mit Exit 0, aber
  der Plan ließ sich nicht bauen (unten, „Die Abnahmekaskaden“, Punkt 2). Der
  Owner hat entschieden: „Kit verbessern, neu planen (Recommended)“ — es folgt
  Welle S10 (`BL-399` bis `BL-402`), danach `plan` in `Feld J` noch einmal.
- **S10 ist gebaut** (2026-12-09, S10a `1994ab8`, S10b `1453d2d`): Ein Skript
  in Bash lässt sich Funktion für Funktion testen (der Startblock im
  Wächter), der Testschreiber bekommt Karten, `plan` weist eine Variable als
  Befehl ab und fährt in der Selbstprüfung auch die Tests der früheren
  Stufen; das Briefing gibt Befehle ohne `OPENROUTER_API_KEY` und mit der
  Exit-Zahl. `BL-399` bis `BL-402` sind abgetragen. Es folgt das Update von
  `Feld J`, dann `plan` noch einmal.
- **Die Abnahmekaskade nach S2 ist gelaufen** (2026-12-06, Kaskade 44 in
  `Feld H`): Bau, Harry, Marv und Frank lokal durch den Loop des Kits, Axel
  offen; fünf Funde, `BL-377` bis `BL-381`. Das Ergebnis steht unten unter
  „Die Abnahmekaskaden“.
- **Die Werkbank** liegt in `Feld H`: `src/werkbank.py` mit 18 Verben, 33
  Module, rund 12.600 Zeilen, rund 550 Testdateien; die Suite hat 2473 passed
  und 12 skipped. Sie setzt die Ablage von `Feld H` voraus — `src/`, `tests/`,
  `plans/beutebuch.md`, `team/tools/beutebuch.py`, `.ralph-plan` und ihre
  `werkbank.toml` (Wege je Rolle, OpenRouter, Techstack). Die Ordner aus der
  Konfiguration des Kits (`TEAM_PRODUKTIVCODE`, `TEAM_TEST_ORDNER`,
  `TEAM_PLAN_ORDNER`) liest sie nicht.
- **Die Verben der Rollen** (`werkbank.py --hilfe`, aus der Wurzel gerufen):
  - `harry` und `marv` `[--plan P] [--von C]`: je Zeile `naht:` im
    `fokus`-Zaun des Plans ein Auftrag über die geänderten Dateien unter
    `src/` seit `C` (Vorgabe `.<rolle>-state`). Ein Fund zählt nur mit einem
    Test, der heute an einer Prüfung scheitert; den Block im Beutebuch
    committet das Programm (`docs(beute): …`), den Auftrag für Frank legt es
    unter `plans/frank/` ab. Den Stand setzt es nur, wenn `werkbank.toml` die
    Rolle lokal führt. Exit 0, 3 (Plan, Fokus, Stand, Baum), 4 (LM Studio
    nicht erreichbar), 7 (ein Punkt blieb ohne Antwort, an Max).
  - `frank [HM-<n>]`: der Fund oder jeder mit Status „an Frank übergeben";
    Reproducer und Fix über `bau`, CHANGELOG und Status setzt das Programm.
    Exit 0, 3, 4, 6 (nicht behoben: Status „an Axel übergeben", nach einem
    Fix-Plan „an Mensch eskaliert"), 7 (wie 6, die Antwort passte auch in
    Teilen nicht).
  - `axel [HM-<n>]`: Akte `AX-<n>` unter `plans/ermittlungsakten/`, Status
    „Fix-Plan liegt vor" oder „an Mensch eskaliert". Exit 0, 3, 4, 6, 7.
  - Dazu `plan <auftrag>`, `aushaertung <plan> [--lokal] [--entfernt]
    [--ralph <weg>]`, `abschluss <plan> [--lokal] [--entfernt]`,
    `consultant [--entfernt]` und `entladen`.
- **Das Kit** ruft die Rollen über `team_claude()`. Phase 2 und 3 der
  Vollautomatik fahren `./harry.sh` und `./marv.sh` (Fokus aus
  `TEAM_REDTEAM_FOCUS`, Pflicht seit `BL-336`). Phase 4 fährt je Runde
  `./frank.sh` für einen Fund (Exit 0, 3, 1, 5, 42, 43, 45, 46) und
  `./axel.sh`, wenn ein Fall auf ihn wartet, mit Auslauf-Bremse. Red Team und
  Axel laufen unter dem Lesen-nur-Guard.
- **Der Kit-Stand** (`team/.kit-stand`, `kit_stand.py`, `BL-270`): je Kit-Datei
  eines Projekts eine Prüfsumme. Eine Abweichung meldet heute nur das nächste
  Update, als Sicherung vor dem Überschreiben.
- **Die Regeldateien**, nachgemessen am 2026-12-06 mit dem Schätzer der
  Werkbank: `CLAUDE.md` rund 17.000 Token, mit einem Rollen-Briefing rund
  18.000, mit dem des Architekten rund 28.000. Die Auftragsgrenze von `bau`
  ist 57.344 Token beim 72K und 28.672 beim Turbo; die 32K aus `BL-364` gibt
  es nicht mehr.
- **Zielmaschine** ist diese Linux-Maschine mit der Karte von 16 GB. Das
  262K-Modell, das der Owner am 2026-12-06 nannte, liegt auf einer anderen
  Maschine: „Das 262k ist auf einer anderen Maschine, dazu später mehr, wir programmieren erstmal gegen diese hier.“

## Reihenfolge

| Welle | Was | Einträge | Größe |
|---|---|---|---|
| S1 | Der Bau lokal über die Naht — **gebaut 2026-12-06** | `BL-352`, `BL-354` Ebene 1, `BL-247` (4) | L |
| S2 | Die Prüfrollen lokal über dieselbe Naht: Harry, Marv, Frank, Axel — **gebaut 2026-12-06** | `BL-354`, `BL-364` | L |
| S3 | Der Zuruf für einen Lauf, und was „entfernt" im local kit heißt — **entschieden 2026-12-06: `openrouter`; gebaut 2026-12-06** | `BL-354` Ebene 3, `BL-377`, `BL-380`, `BL-381` | M |
| S4 | Der Architekt im Loop: `plan`, `aushaertung`, `abschluss` — **entschieden 2026-12-07: ein Einstieg `architekt`; gebaut 2026-12-07** | `BL-354`, `BL-379` | L |
| S5 | Die Werkbank zieht ins Kit, je Verbgruppe — **entschieden 2026-12-07: `geteilt/werkbank/`, nur `--lokal`; das ganze Kit auf Python 3.11; (a) bis (c) gebaut 2026-12-07** | Skizze H, Frage 3 | XL |
| S6 | Der Rückkanal als Pflicht (Compliance) | neu, `BL-378` | M |
| S7 | Der Berater, mit Stützen und einer Probe | `BL-354` | L |
| S7e | Eine Verantwortung je Kaskade, und was das erste Gespräch in `Feld J` am Berater zeigte — **Auftrag des Owners vom 2026-12-08: „festhalten und künftig einplanen“; gebaut 2026-12-08** | `BL-388`, `BL-389` | M |
| S7f | Was das Update von `Feld J` zeigte: der Selbsttest in einem ganz lokalen Projekt, `stand` vor dem Plan — **eingeplant und gebaut 2026-12-08** | `BL-391`, `BL-392` | M |
| S8 | Die Werkbank lernt Bash: der Stack und der Bau, Planer und Aushärtung, die Prüfrollen — **entschieden 2026-12-08: vor dem Plan von `Feld J`; (a) bis (c2) gebaut 2026-12-08 — fertig** | `BL-385` | XL |
| S9 | Wissen je Sprache: Karten für Berater und Planer, damit die Qualität nicht am Modell hängt — **entschieden 2026-12-08: eigene Spickzettel, Deutsch, Python und Bash zuerst; S9a gebaut 2026-12-09; vor S9c `shellcheck` und `ruff` installiert; S9b und S9c gebaut 2026-12-09 — fertig** | `BL-397` | L |
| S10 | Was der erste Plan in Bash zeigte: S10a Bash prüfbar (Startblock im Wächter, Karten für den Testschreiber, keine Befehle in Zeichenketten, Befehle des Beraters), S10b die Selbstprüfung über die früheren Tests — **entschieden 2026-12-09: „Kit verbessern, neu planen (Recommended)“; S10a und S10b gebaut 2026-12-09 — fertig** | `BL-399` bis `BL-402` | L |
| S11 | Was der zweite Plan in Bash zeigte: S11a der Selbsttest mit 0 USD im Ledger, S11b ein Test ersetzt jede Quelle (die Selbstprüfung prüft die Namen und lässt die Vorgaben der Dateien ins Leere zeigen), S11c Karten, die nicht abgeschrieben werden, und die Karte zum Titel der Stufe — **entschieden 2026-12-09: „Kit verbessern, neu planen (Recommended)“; S11a bis S11c gebaut 2026-12-09 — fertig** | `BL-403` bis `BL-406` | M |
| S12 | Was der dritte Plan in Bash zeigte: S12a ein Test startet ein Skript nur als Prozess, wenn seine Stufe einen Startblock anlegt oder ändert — **entschieden 2026-12-09: „Kit verbessern (S12), morgen planen (Recommended)“; S12a gebaut 2026-12-09 — fertig** | `BL-408` | S |
| S13 | Was der vierte Plan in Bash zeigte: S13a der Startblock eines neuen Skripts ist ein Platzhalter, wenn eine spätere Stufe ihn ändert, und einen Grund, den das Programm selbst erkennt, urteilt keine Runde; S13b kein Befehl aus einer Zeichenkette über `eval` — **entschieden 2026-12-10: „Kit verbessern (S13), heute neu planen (Recommended)“; S13a und S13b gebaut 2026-12-10 — fertig** | `BL-410`, `BL-411` | S |
| S14 | Was der fünfte Plan in Bash zeigte: S14a der Fokus nimmt eine Naht mit der Endung des Skripts an (`status.sh.funktion`) und schreibt sie ohne — **entschieden 2026-12-10: „Kit verbessern (S14), heute neu planen (Recommended)“; S14a gebaut 2026-12-10 — fertig** | `BL-413` | S |
| S15 | Was der Owner nach Kaskade 1 in `Feld J` bemerkte: S15a `install --lokal` legt statt `CLAUDE.md` eine kurze `AGENTS.md` an, die Cline liest — **entschieden 2026-12-11: „Keine CLAUDE.md, Projekt in AGENTS.md“; S15a gebaut 2026-12-11, das Howto geschrieben; S15b (die Tests des Kits mit `--lokal`) gebaut 2026-12-11 — fertig** | `BL-420`, `BL-423` | M |
| S16 | Was der erste Plan im nächsten Projekt zeigte: Die Werkbank meldet auf dem Bildschirm, was sie tut — **gewünscht 2026-12-11: „Ich möchte aber in Zukunft deutlich mehr Rückmeldungen haben und nicht nur "sperre erhalten".“; S16 gebaut 2026-12-11 — fertig** | `BL-425` | S |
| S17 | Was die erste Stufe im nächsten Projekt zeigte: Ein leerer Bestand ist auch bei Bash nicht rot — **gemeldet 2026-12-12 aus `Feld K`; S17 gebaut 2026-12-12 — fertig** | `BL-428` | S |
| S18 | Was Stufe 6 im nächsten Projekt zeigte: In Bash bleibt der Startblock am Ende, und eine Stufe kann ihn verdrahten — **gefunden 2026-12-12 in `Feld K`, auf Zuruf analysiert; S18 gebaut 2026-12-12 — fertig** | `BL-429` | S |
| S19 | Was die Sitzung des Beraters nach S18 zeigte: Der Berater verliert keine Stunden mehr an Denken, leere Antworten und doppelte Suche — **gefunden 2026-12-12 in `Feld K`, auf Zuruf analysiert; S19 gebaut 2026-12-12 — fertig** | `BL-430`…`BL-433` | M |
| S20 | Was der Loop ab Stufe 6 im nächsten Projekt zeigte: Axel erkennt ein Doppel auch in Bash — **gefunden 2026-12-12 in `Feld K`, in der Analyse nach dem Loop; S20 gebaut 2026-12-12 — fertig** | `BL-436` | S |
| S21 | Was das Update auf S20 zeigte: Die Schlussmeldung des Updates rät nicht, einen Cache von Python zu committen — **gefunden 2026-12-12 beim Update in `Feld K`; S21 gebaut 2026-12-12** | `BL-437` | S |
| S22 | Was der Abschluss von Kaskade 1 zeigte: `fakten` nennt Franks grünen Test und die Akte, eine belegte Sperre nennt den Berater — **gefunden 2026-12-13 in `Feld K`, auf Zuruf analysiert; S22 gebaut 2026-12-13** | `BL-438`, `BL-439` | S |
| S23 | Was der Owner nach dem Abschluss brauchte: eine Übersicht im Howto und gegliederte Antworten des Beraters, ab einer Schwelle kurz und ausführlich — **gewünscht 2026-12-13; S23 gebaut 2026-12-13** | `BL-440`, `BL-441` | S |
| S24 | „Proper guidance“: Das Kit beweist ein Doppel selbst, `stand` führt den Berater, und der Mensch antwortet nur mit „ja“ oder A, B, C; `--lokal` nimmt den Cache von Python aus Git — **entschieden 2026-12-13: „A“; S24 gebaut 2026-12-13** | `BL-442`, `BL-443` | M |
| S25 | Ein Auftrag mit neuer Testdatei hält `plan` vor dem Modell an, und `stand` nennt einen roten Plan beim Namen, mit `verwerfen` — **gefunden 2026-12-13 am Plan in `Feld K`; S25 gebaut 2026-12-13** | `BL-444`, `BL-445` | S |
| S26 | Läuft der Berater nicht, hält Cline die Nachricht an und nennt den Befehl; der Hook startet selbst nichts — **gewünscht 2026-12-13, „B“; S26 gebaut 2026-12-13** | `BL-446` | S |
| S27 | Was Kaskade 2 unnötig stolpern ließ: Eine Stufe ohne Neues fällt im Plan auf, `stand` führt nach einer Ablehnung, beim Ledger und bei der Domäne — **gefunden 2026-12-13 in `Feld K`, auf Zuruf analysiert; S27 gebaut 2026-12-13** | `BL-447` bis `BL-450` | M |
| S28 | Läuft der Berater nicht, tippt der Hook den Befehl in das Terminal des Projekts in tmux, wie von Hand; Ausgabe und Strg+C bleiben dort — **gewünscht 2026-12-13 während Kaskade 3; S28 gebaut 2026-12-13** | `BL-451` | S |
| S29 | Was Kaskade 3 zeigte: einen committeten Plan neu planen, solange keine Stufe gebaut ist; ein alter Test, den die Vorlage rot macht, fällt schon im Plan auf; kein Abschluss vor dem Bau; das Briefing gibt die Sequenz wörtlich — **gefunden 2026-12-13 in `Feld K`, auf Zuruf analysiert; S29 gebaut 2026-12-13** | `BL-452` bis `BL-454` | M |
| S30 | Die Werkbank per Befehl einstellen: Adresse, Schlüssel und Modell des lokalen Servers, jederzeit — **gewünscht 2026-12-13 während Kaskade 3; S30 gebaut 2026-12-13** | `BL-455` | M |
| S31 | Was der Plan nach S29 zeigte: Eine Naht des Fokus mit dem Ordner davor hält `plan` nicht mehr an — **gefunden 2026-12-13 in `Feld K`; S31 gebaut 2026-12-13** | `BL-456` | S |
| S32 | Was der Abschluss von Kaskade 3 zeigte: Ein Fehler des Plans oder des Kits ist kein Fund im Beutebuch, einen Status setzt der Berater mit `beutebuch.py set`; das Buchen der Kosten committet den Ledger gleich mit — **gefunden 2026-12-13 in `Feld K`, auf Zuruf analysiert; S32 gebaut 2026-12-14, mit der Größe der Kaskade** | `BL-457` bis `BL-459` | S |
| S33 | Weniger Runden je Kaskade: Die Sequenz fährt der Mensch mit einem Befehl, Plan und Aushärtung mit einer Zeile — **vorgeschlagen 2026-12-14 nach Kaskade 4 in `Feld K`; S33 gebaut 2026-12-14** | `BL-460`, `BL-461` | M |
| S34 | Eine schon gebuchte Kaskade: `stand` nennt im Schritt 4 nur noch den Commit — **gefunden 2026-12-14 in `Feld K` nach dem Update auf S33; S34 gebaut 2026-12-14** | `BL-462` | S |
| S35 | Was Kaskade 5 zeigte: die volle Suite nach dem Bau der Werkbank, dazu das Briefing des Beraters — **gefunden 2026-12-14 in `Feld K`, auf Zuruf analysiert; S35 gebaut 2026-12-14** | `BL-464` bis `BL-467` | S |
| S36 | Was Kaskade 6 zeigte: nach einem Strg+C fährt derselbe Befehl der Sequenz weiter, dazu `stand`, der Abschluss und das Briefing — **gefunden 2026-12-15 in `Feld K`, auf „Weiter nach plan.“ analysiert; S36 gebaut 2026-12-15** | `BL-469` bis `BL-473` | M |
| S37 | Der Berater fährt auf Freigabe: Frage mit A, B oder C über jeder Zeile von `stand`, `werkbank.py fahren`, der Vermittler fährt die Zeile im Terminal und hält die nächste Anfrage bis zum Ende des Laufs an — **gewünscht 2026-12-14 nach Kaskade 5, freigegeben 2026-12-15 während Kaskade 6; S37 gebaut 2026-12-15** | `BL-463` | L |
| S38 | Was die Kaskade nach Kaskade 6 zeigte: die Ursache roter Tests, eine Stufe, die entfiel, die Nummer der Kaskade, die Entscheide neben eskalierten Funden — **gefunden 2026-12-15 in `Feld K`, auf Zuruf analysiert; S38 gebaut 2026-12-15** | `BL-474` bis `BL-477` | M |
| S39 | Die Frage zum Selbst-Fahren als Liste — **gewünscht 2026-12-15 in Kaskade 7; S39 gebaut 2026-12-15** | `BL-478` | S |
| S40 | Der Fahrer sagt, was ein Exit heißt, und fährt denselben Befehl nach einem Halt erst nach einer neuen Antwort — **gefragt 2026-12-15 in Kaskade 7; S40 gebaut 2026-12-15** | `BL-479` | S |
| S41 | Was Kaskade 7 zeigte: `plan` passt Tests an, die ins Projekt schreiben, wenn der Auftrag sie nennt; `fahren` nimmt eine mitgegebene Zeile hin — **gefunden 2026-12-15 und 2026-12-16 in `Feld K`, auf Zuruf analysiert; S41 gebaut 2026-12-16** | `BL-480`, `BL-481` | M |
| S42 | Was der Abschluss von Kaskade 7 zeigte: ein bewiesen behobener Fund geht auf die Frage des Menschen auf überholt, Franks Test wird Regressionstest; am Ende fragt der Berater mit A, B, C; „ueberholt“ zählt; die belegte Sperre nennt `fahren` — **gefunden 2026-12-16 in `Feld K`, auf Zuruf analysiert; S42 gebaut 2026-12-16** | `BL-482` bis `BL-486` | M |
| S43 | Die Handabnahme: Nach jeder Kaskade, die den Produktivcode geändert hat, probiert der Mensch aus, was gebaut ist; `stand` nennt sie als Schritt 5, `werkbank.py handabnahme` legt die Datei an und sagt dem Berater, was er vorlegt; Antwort A, B oder C — **Wunsch des Owners 2026-12-16, nach Kaskade 7 in `Feld K`; S43 gebaut 2026-12-16** | `BL-487` | M |
| S44 | Was der Anfang von Kaskade 8 zeigte: Meldet `plan`, eine Stufe bringe nichts Neues, prüft der Berater zuerst, ob das Verhalten schon steht; eine Vermutung ohne roten Test prüft er vor dem Plan; `verwerfen` nimmt einen hinfälligen Auftrag zurück — **gefunden 2026-12-16 in `Feld K`, auf Zuruf analysiert; S44 gebaut 2026-12-16** | `BL-488` bis `BL-490` | M |
| S45 | Was nach dem Update auf S43 und S44 geschah: Den Befehl zum Ausprobieren fährt der Berater selbst; eine zurückgenommene Kaskade behält ihre Nummer, keine wird umbenannt; nach einem Neustart zuerst `stand` — **gefunden 2026-12-16 in `Feld K`, auf Zuruf analysiert, Entscheid „A“; S45 gebaut 2026-12-16** | `BL-491` bis `BL-493` | M |
| S46 | Was nach der ersten Handabnahme geschah: Vor der Frage zum Selbst-Fahren der Satz, was jetzt kommt; ein Auftrag außer Form fällt in `stand` auf — **gefunden 2026-12-16 in `Feld K` an einem Bild des Owners; S46 gebaut 2026-12-16** | `BL-494`, `BL-495` | S |
| S47 | Was fünf Läufe von `plan` ohne Plan zeigten: die alten Tests aller Stufen gleich nach dem Entwurf, mit einer Runde; Halte sagen, woran; `&` im Ersatz; wann ein alter Test als geändert gilt — **gefunden 2026-12-17 in `Feld K`, auf das Wort des Owners gelesen; S47 gebaut 2026-12-17** | `BL-496` bis `BL-500` | M |
| S48 | Was der Bau von Kaskade 10 zeigte: der Hinweis nach einem Lauf bis zur nächsten Eingabe; die Suite des T.E.A.M. überall in der Kopie, `werkbank.py suite`; „Bestand rot“ mit den roten Tests vorn; die Handabnahme ruft das Programm; die Karte für Tests — **gefunden 2026-12-17 in `Feld K`, auf das Wort des Owners gelesen; S48 gebaut 2026-12-17** | `BL-501` bis `BL-505` | M |
| S49 | Zeitstempel in Cline: Datum und Uhrzeit vor jeder Antwort des Beraters, das Modell sieht sie nicht — **Wunsch des Owners 2026-12-17; S49 gebaut 2026-12-17** | `BL-506` | S |
| S50 | Was die Handabnahme von Kaskade 11 zeigte: wie LM Studio vor dem Start des Beraters war; LM Studio steuert nur das Kit; der Bericht des Menschen ist die Tatsache; die Antwort der Handabnahme ist alles danach; ein Skript, das mit `./` nicht startet; pytest nur über `werkbank.py suite` — **gefunden 2026-12-18 in `Feld K`, auf das Wort des Owners gelesen; S50 gebaut 2026-12-18** | `BL-507` bis `BL-512` | M |
| S51 | Was der Lauf von Kaskade 12 zeigte: das Modell 37 Minuten ohne Anfrage auf der Karte, weil LM Studio es selbst nachlud; nach 30 Minuten ohne Anfrage endet der Berater selbst; ein Text, der wegfällt, hält `plan` nicht mehr an; Teile des Projektnamens in einer Meldung; der Berater pushte das Kit — **gefunden 2026-12-18 in `Feld K`, auf das Wort des Owners gelesen; S51 gebaut 2026-12-18** | `BL-513` bis `BL-517` | M |
| S52 | Was die Handabnahme von Kaskade 12 zeigte: der Hinweis, dass LM Studio aus war, nur in einer Anfrage, darum eine Kaskade auf eine falsche Ursache; nach einem Update die Zeile zum Abtippen; nach einer Verdichtung ein angehaltener Plan ohne neue Antwort — **gefunden 2026-12-18 in `Feld K`, auf das Wort des Owners gelesen; S52 gebaut 2026-12-19** | `BL-518` bis `BL-520` | M |
| S53 | Was die Handabnahme von Kaskade 13 zeigte: drei Fragen in einer Nachricht mit „jeweils A, B oder C“; ein Versuch, während LM Studio aus war, als Grund für die nächste Kaskade; der Hinweis eines späteren Starts auf die Handabnahme bezogen — **gefunden 2026-12-19 in `Feld K`, auf das Wort des Owners gelesen; S53 gebaut 2026-12-19** | `BL-521` bis `BL-523` | M |
| S54 | Der stumme Selbsttest beim Installieren: die Suite der Werkbank sechs Minuten ohne Ausgabe — **gefunden 2026-12-20 in `Feld L`, auf das Wort des Owners; S54 gebaut 2026-12-20** | `BL-524` | S |
| S55 | Die Bahnen beim Installieren und per Update: unter Linux nur bash, das Update stellt um — **gefunden 2026-12-20 in `Feld K` und `Feld L`, auf das Wort des Owners; S55 gebaut 2026-12-20** | `BL-525` bis `BL-528` | M |
| — | Abnahmekaskaden: nach S2 in `Feld H` — **gelaufen 2026-12-06 (Kaskade 44), Axel offen** —, das neue Feld nach S6 — **`Feld J`, angelegt 2026-12-08, plant nach S8; der sechste Plan von Kaskade 1 blieb, 2026-12-10** | `BL-377` bis `BL-381` | Owner |

**Danach**, im Standard-Kit: die Abnahme als Phase (`BL-340` Teil B, die alte
S3), der ausdrückliche Rückfall vom Abo auf die API (Frage 1, die alte S4),
`gemischt` (die Auswahl je Stufe), dann `BL-358`. Im Backlog steht dazu `BL-387`:
Unter Windows lernt die Werkbank pwsh, nach S8 (Auftrag des Owners).

**Warum so.** Nach S2 läuft ein Lauf wie in `Feld H` durch die Vollautomatik
des Kits — Bau, Sweeps, Fix-Phase —, während die Werkbank noch als Programm
daneben liegt; die erste Abnahmekaskade prüft genau das. S3 klärt, was
„entfernt" im local kit heißt, bevor ein Verb des Architekten einen Weg
wählt. S5 kommt vor S6, denn melden lässt sich nur eine Abweichung von dem,
was das Kit selbst ausliefert. S6 kommt vor dem neuen Feld, so der Entscheid.
Der Berater kommt zuletzt: Er hat in `Feld H` nicht getragen, und bis eine
Lösung trägt, liest Claude gegen.

## Fragen an den Owner — vor S2, entschieden 2026-12-06

Nur was S2 blockierte. **Der Owner hat alle drei wie empfohlen entschieden**
(„Wie empfohlen"); die Empfehlungen sind damit Auftrag.

| Frage | Empfehlung, entschieden |
|---|---|
| Wie ruft die Fix-Phase Frank lokal: je Fund (`frank HM-<n>`) oder einmal für alle (`frank`, wie die Sequenz in `Feld H`)? | je Fund — Runde, Auslauf-Bremse, Budget-Prüfung und Bericht der Fix-Phase bleiben, wie sie sind |
| Woher nimmt ein lokaler Sweep seinen Fokus: aus dem `fokus`-Zaun des Plans (wie in `Feld H`) oder aus `TEAM_REDTEAM_FOCUS`? | aus dem Plan; bei `lokal` verlangt die Startprüfung den Zaun statt der Variablen — ein Fokus, den die Aushärtung prüft, statt eines Strings beim Start |
| Was heißt Exit 7 der Werkbank („an Max") im Kit? | bei Frank und Axel wie Exit 46: Der Fund geht an den Menschen, die Fix-Phase nimmt den nächsten; bei Harry und Marv zählt der Sweep als gelaufen, der Abschlussbericht nennt den Punkt |

## Fragen an den Owner — vor S3, entschieden 2026-12-06

Nur was S3 blockierte. **Der Owner hat beide wie empfohlen entschieden**;
gewählt hat er, wörtlich: „openrouter eigener Wert (Recommended)“ und „377,
380, 381 in S3 (Recommended)“. Die Empfehlungen sind damit Auftrag.

| Frage | Empfehlung, entschieden |
|---|---|
| Was heißt „entfernt“ im local kit? | ein eigener Wert `openrouter`: dasselbe Programm (die Werkbank) über OpenRouter, der Betrag unter `api`. `entfernt` bleibt die Agenten-CLI und läuft im local kit nur auf ausdrücklichen Zuruf (`--entfernt`), nie als Rückfall. Nach Exit 47 nennt das Kit `--openrouter` als Ausweg |
| Welche Funde aus Kaskade 44 (`BL-377` bis `BL-381`) baut S3 mit, weil S3 dieselben Stellen anfasst? | `BL-377` (die Platzhalter des Baus in der Startprüfung), `BL-380` (der Nachtrag mit `auth` `lokal`, die Prüfung je Kaskade in `kosten.py`) und `BL-381` (`team-status`: das Beutebuch je Merkwort, die CLI-Zeile nur, wenn die CLI lief) — sie liegen dort, wo S3 ohnehin baut. Später: `BL-379` mit S4 (dort ändert sich, wer plant und was gebucht wird), `BL-378` mit S6 (Update und Kit-Stand) |

## Fragen an den Owner — vor S4, entschieden 2026-12-07

Nur was S4 blockierte. **Der Owner hat alle drei wie empfohlen entschieden**;
gewählt hat er, wörtlich: „Ein Einstieg architekt (Recommended)“, „Lauf bucht
sich selbst (Recommended)“ und „Mit S5 streichen (Recommended)“. Die
Empfehlungen sind damit Auftrag.

| Frage | Empfehlung, entschieden |
|---|---|
| Wie kommen `plan`, `aushaertung` und `abschluss` ins Kit, und welche Werte stehen in `team.config.*`? | ein Einstieg `architekt` mit drei Verben: `./architekt.sh plan <auftrag>`, `aushaertung <plan>`, `abschluss [<plan>]` (pwsh `.\architekt.cmd`). Der Weg steht in `TEAM_WEG_ARCHITEKT`: `entfernt` ist Claude in der Sitzung des Menschen (Vorgabe; der Einstieg lehnt dann ab), dazu `lokal` und `openrouter`. Je Verb ein Befehl: `TEAM_PROGRAMM_PLAN` (`{auftrag}`), `TEAM_PROGRAMM_AUSHAERTUNG` und `TEAM_PROGRAMM_ABSCHLUSS` (`{plan}`); Frist und Protokoll wie bei den Rollen. Die Programme committen nicht — gegengelesen und committet wird wie in `Feld H` |
| Was heißt „die Planung ist gebucht“, wenn ein Programm plant (`BL-379`)? | Jeden Programmlauf bucht der Einstieg sofort unter Kaskade N als Architektenzeile: `auth` `lokal`, 0 USD, Sekunden und Token (über OpenRouter unter `api`, Betrag unbekannt). Die Startprüfung fragt weiter nur nach der Sitzung von Claude: Sie gilt als gebucht, wenn unter N eine Architektenzeile mit einem Transkript steht, das nach dem Plan-Commit endet — gleich aus welchem Ordner. Eine Sitzung, die unter einer anderen Kaskade steht, schlägt die Startprüfung nie zum Buchen vor |
| Wie löst sich die Forderung der Werkbank nach dem Plan-Ordner in `TEAM_PLAN_ORDNER_BESTAND` (`aushaertung` Exit 7)? | Die Prüfung fällt, wenn die Werkbank mit S5 ins Kit zieht: Das Kit schützt die Abnahmetests seit S1 selbst (`*/stufe-*/*`), und ein Projekt mit nur einer Bahn bräuchte sonst eine zweite Konfiguration. Bis dahin trägt man den Ordner in `Feld H` von Hand ein, wie bisher; das Kit baut keinen Umweg, sein Einstieg zeigt die Meldung der Werkbank (Exit 7 wird 46, an den Menschen) |

## Fragen an den Owner — vor S5, entschieden 2026-12-07

Nur was S5 blockierte. **Zwei hat der Owner wie empfohlen entschieden, eine
anders**; gewählt hat er, wörtlich: „geteilt/werkbank/, nur --lokal
(Recommended)“, „Ganzes Kit auf 3.11“ und „werkbank.toml ohne [wege]
(Recommended)“. Die Antworten sind damit Auftrag.

| Frage | Entschieden |
|---|---|
| Wo liegt die Werkbank im Kit, und wer bekommt sie? | unter `geteilt/werkbank/`; installiert nur mit `install --lokal` (pwsh `-Lokal`) nach `team/werkbank/`. Ihre Tests laufen im Kit immer, in einer Installation nur dort (wie empfohlen) |
| Die Werkbank braucht Python 3.11 (`tomllib`; `ast.unparse` ab 3.9), das Kit verlangte 3.8. Was gilt? | **das ganze Kit auf 3.11** — ein Mindeststand für alles; ältere Installationen müssen Python aktualisieren. Empfohlen war: nur `--lokal` verlangt 3.11, das Kit bleibt bei 3.8 |
| Wo stehen Modell, OpenRouter-Modell und Schwellen der Werkbank im Kit? | in `werkbank.toml`, als Vorlage installiert, ohne die Tabelle `[wege]` — den Weg gibt nur das Kit (Zuruf, `team.config.*`) — und ohne `[consultant] mitschnitt`, wie in `Feld H` vorgesehen (wie empfohlen) |

---

## Fragen an den Owner — vor S5c, entschieden 2026-12-07

Nur was S5c, den Architekten der Werkbank im Kit, blockierte. **Der Owner hat
beide wie empfohlen entschieden**; gewählt hat er, wörtlich: „Die Sequenz des
Kits (Recommended)“ und „Ja, wie plan (Recommended)“.

| Frage | Entschieden |
|---|---|
| Was schreibt `aushaertung` der Werkbank im Kit als Startsequenz (`sequenz.md`)? | die Scharfschalt-Sequenz des Kits: `.ralph-plan`, `.ralph-state`, `vollautomatik --pruefen`, der Start, dann `&& architekt abschluss`. Die Bau-Kette aus `Feld H` (`werkbank.py bau … && echo N > .ralph-state`) fällt weg — den Bau fährt seit S1 der Loop des Kits |
| Soll `abschluss --lokal` mit dem Schalter `WERKBANK_OPENROUTER` über OpenRouter laufen (offen aus S4)? | ja, wie `plan` und `aushaertung`: `abschluss` fragt mit dem Schalter OpenRouter statt LM Studio, und das Kit bucht den Lauf zu Recht unter `api` |

---

## Fragen an den Owner — vor S5d, entschieden 2026-12-07

Nur was S5d, die Werkzeuge rund ums Modell, blockierte. **Beide Fragen hat der
Owner wie empfohlen entschieden.** Auf die erste fragte er zuerst zurück,
wörtlich: „Erkläre mir mal die genauen Konsequenzen jeweils.“ Nach der
Erklärung (zwei Varianten, die Folgen je Variante für Kit, Daten, Projekte
und `Feld H`) wählte er, wörtlich: „Verstanden, deine Empfehlung.“ Die zweite
Frage kam beim Lesen der Skripte auf; die Erklärung hatte sie übersehen.
Gewählt hat er, wörtlich: „Bleibt in Feld H (Recommended)“.

| Frage | Entschieden |
|---|---|
| Was zieht mit S5d ins Kit, und wohin kommen die Daten der Benchmarks (bis 1,8 GB)? | **Variante 1, alles:** die sieben Werkzeuge (`ausschau`, `notiz`, `interview`, `textmass`, `durchsicht`, `stresstest`, `benchmark`), der Messstand (`messstand/` und der Lader der Datensätze aus `pruefstand/`) und zwei kleine Ergebnisdateien aus `Feld H`, Sieb und Stichprobe aus K5 (rund 160 KB). Die Datensätze lädt der Lader je Maschine nach `~/.werkbank/`; ins Kit-Repo kommen sie nie. Jedes Projekt mit `--lokal` bekommt die Werkzeuge; sie laufen nur auf Befehl. Verworfen: Variante 2, ohne `benchmark` und `stresstest fenster` — `Feld H` hätte dafür seine alte Werkbank weiter gepflegt |
| Die Fenster-Messung (`stresstest fenster`, `pruefstand/fenster.py` mit `messung.py`) braucht das Python-Paket von LM Studio, läuft nur unter Windows und nur mit einem festen Modell. Wie damit umgehen? | **sie bleibt in `Feld H`.** Alles andere aus Variante 1 kommt ins Kit; `stresstest fenster` meldet dort, dass die Messung fehlt, und ein Backlog-Eintrag hält „Fenster-Messung über REST, für jede Karte“ fest. `Feld H` braucht man nur noch dafür. Verworfen: ins Kit mit dem Zusatzpaket (bricht „nur Standardbibliothek und REST“) und ein Neubau über REST (kein Umzug, braucht zum Nachweis die echte Karte) |

---

## Fragen an den Owner — vor S6, entschieden 2026-12-07

Nur was S6, den Rückkanal als Pflicht, blockierte. **Der Owner hat beide wie
empfohlen entschieden**; gewählt hat er, wörtlich: „Warnen, Closeout-Pflicht
(Recommended)“ und „Betroffene Tests nennen (Recommended)“.

| Frage | Entschieden |
|---|---|
| Was soll passieren, wenn im Projekt eine Kit-Datei geändert ist, also von `team/.kit-stand` abweicht? | Startprüfung und `team-status` nennen jede geänderte Kit-Datei mit dem Weg über `kit-melden`, halten aber nicht an. Der Closeout verlangt im Abschluss-Doc die Zeile „Kit-Meldungen dieser Kaskade“ (gemeldet, abgelegt oder keine). Verworfen: Die Startprüfung hält an — ein lokaler Fix blockierte dann jeden Lauf, bis er gemeldet ist —, und nur Hinweise ohne Pflichtzeile — der Rückkanal bliebe freiwillig |
| `BL-378` kommt mit S6: Ein Update ersetzt eine lokal geänderte Kit-Datei. Wie soll es zeigen, dass ein Test des Projekts daran hing? | Das Update sucht im Test-Ordner des Projekts nach dem Modulnamen jeder ersetzten Datei und nennt die Treffer — schnell, ohne Laufzeit. Verworfen: die Suite des Projekts nach jedem Update (findet mehr, kostet bei jedem Update ihre Laufzeit) |

---

## Fragen an den Owner — vor S7, entschieden 2026-12-07

Nur was S7, den Berater, blockierte. **Eine hat der Owner anders als
empfohlen entschieden, eine wie empfohlen**; gewählt hat er, wörtlich: „Ohne
Käfig“ und „Nach dem Bau, an K44 (Recommended)“.

| Frage | Entschieden |
|---|---|
| Was soll aus `Feld H` ins Kit kommen? | **ohne Käfig:** `consultant` mit dem Vermittler (LM Studio, mit `--entfernt` OpenRouter) und die zwei Stützen ohne Modell (`abschluss_fakten`, `stand`), angepasst an die Pfade des Kits; der Käfig bleibt in `Feld H`. Empfohlen war: alles, der Käfig optional, nur unter Linux und nur mit bubblewrap |
| Die Probe: Der Berater schreibt in Cline mit dem lokalen Modell den Closeout eines fertigen Laufs neu, Claude liest gegen. Wann und woran? | nach dem Bau, an K44: zuerst S7 bauen und ohne Modell prüfen; danach Bescheid an den Owner (Bildschirm umstecken), und er führt in einer Wegwerf-Kopie von `Feld H` das Gespräch über den Closeout von K44, etwa eine Stunde (wie empfohlen). Verworfen: die Probe an einem anderen Tag |

## Fragen an den Owner — vor S7d, entschieden 2026-12-07

Nur was die zweite Probe an K44 offen ließ: Der Berater bestand, aber im Doc
stand in „Für Menschen“ eine falsche Zahl, geschrieben vom Modell in
`abschluss --lokal`. Gewählt hat der Owner, wie empfohlen, wörtlich: „Zahlen
prüfen (Recommended)“.

| Frage | Entschieden |
|---|---|
| Im Doc steht in „Für Menschen“ eine falsche Zahl (20,5 statt 27,5 Sekunden). Diesen Abschnitt schreibt das Modell in `abschluss --lokal`, und dessen Prüfung kennt nur die Form. Was soll passieren? | **Zahlen prüfen:** `abschluss` prüft jede Zahl in „Für Menschen“ gegen die Antworten 1 bis 5 (Runden erlaubt, Zahlen über zwölf in Ziffern). Passt eine nicht, folgt ein neuer Versuch mit dem Fehler; nach drei Versuchen bleibt der Abschnitt offen. Danach ein kurzer Lauf von `abschluss --lokal` zur Probe. Die anderen Wege waren: der Berater schreibt „Für Menschen“ auch lokal als Antwort 6, oder so lassen mit einem Eintrag im Backlog |

## Fragen an den Owner — vor `Feld J`, entschieden 2026-12-08

Nur was das Anlegen blockierte. **Zwei hat der Owner wie empfohlen
entschieden, die Sprache anders**; gewählt hat er, wörtlich: „Ja, privat
(Recommended)“, „Ja, Mitschnitt an (Recommended)“ und „Shellscript“. Den Zweck
schrieb er selbst, den Namen wählte er auf Nachfrage wie empfohlen; im Kit
heißt das Projekt `Feld J`. Die zweite Nachfrage galt den Tests; gewählt,
wörtlich: „Bash + pytest (Recommended)“. Die Empfehlung dazu sagte, das laufe
ohne Kit-Änderung — das stimmte nur für `bau` (`BL-385`). Auf die Korrektur
wählte der Owner anders als empfohlen, wörtlich: „Bash, erst Kit-Wellen“.
Während des Anlegens kam ein Auftrag dazu, wörtlich: „Außerdem noch alles für
Windows vorbereiten, Werkbank soll dort pwsh lernen, ins Backlog damit.“ Er
steht als `BL-387` im Backlog.

| Frage | Entschieden |
|---|---|
| Name und Zweck in einem Satz? | Zweck, wörtlich: „Ein persönlicher Setup Assistent und Consultant für Debian, wahlweise automatisch oder copy and paste, alles im Terminal.“ Den Namen wie empfohlen |
| Sprache Python? Empfohlen: ja, die Werkbank ist nur an Python geprobt | **„Shellscript“.** Die Tests auf Nachfrage wie empfohlen in pytest: Sie rufen die Skripte als Prozess auf, mit Attrappen für `apt` und `sudo`, so wie das Kit sich selbst testet. Verworfen: bats, das die Werkbank nicht kennt |
| Nach der Korrektur — die Werkbank kennt nur Python (`BL-385`): Python, oder Bash und vorher Kit-Wellen? | **„Bash, erst Kit-Wellen“:** Die Werkbank lernt Bash (Welle S8, unten), Größe wie S5. Das Gespräch über den Auftrag von Kaskade 1 geht schon vorher, geplant wird erst danach. Empfohlen war Python: Es liefe heute ganz lokal, so wie die Werkbank geprobt ist |
| Ein privates GitHub-Repo wie bei `Feld H`? | wie empfohlen: Der Owner legt es auf github.com an (`gh` fehlt); verbunden und gepusht wird nur auf seine Ansage |
| Mitschnitt des Beraters? | wie empfohlen: `[consultant] mitschnitt = true` in `werkbank.toml`; `notizen/` ist ignoriert, und Claude liest gegen |

## Fragen an den Owner — nach S8, entschieden 2026-12-08

Der Owner fragte, wörtlich: „Was ist eigentlich mit anderen gängigen
Frameworks, Programmiersprachen?“ und danach „Welche davon sind realistisch
mit dem lokalen Teamkit verwendbar?“. Claudes Antwort: Im Standard-Kit ist die
Sprache egal, die Rollen sind Agenten (im Feld liefen Python, Electron mit
Python, Dart/Flutter, ein Stack aus Spielskripten und XML-Workflows). Im
local kit ist sie gebunden, weil die Werkbank dem kleinen Modell eng
geschnittene Aufgaben gibt und das Programm die Sprache kennen muss.
Einschätzung, nicht gemessen:

| Sprache | Lokal realistisch? | Warum |
|---|---|---|
| Python | ja | gebaut, im Feld erprobt (`Feld H`) |
| Bash | ja | gebaut (S8); mit dem Modell erprobt erst mit Kaskade 1 in `Feld J` |
| PowerShell | ja | Skripte aus Funktionen, Tests bleiben pytest (`BL-387`) |
| JavaScript / TypeScript | ja, mit Aufwand | Funktionen in Modulen, viel Übungsmaterial, Testwerkzeuge mit lesbarer Ausgabe, `tsc` als Prüfung |
| Go | eher ja | Funktionen oberster Ebene, übersetzt schnell, `go test -json` |
| Dart / Flutter | eingeschränkt | der Bau ist da; Oberflächen sind tief verschachtelt |
| Java, C#, Kotlin | eher nein | alles in Klassen, viel Gerüst je Änderung, oft mehrere Dateien, langsame Builds |
| Rust | eher nein | die Prüfungen des Compilers kosten viele Versuche, jeder übersetzt langsam |
| C++ | nein | kein fester Weg für Build und Tests |

Vorschlag: Sprache für Sprache nach Bedarf, angestoßen von einem echten
Projekt; vor der Welle einer Sprache eine kleine Probe mit dem lokalen
Modell, fünf bis zehn typische Aufgaben über die Werkbank. Der Owner,
wörtlich: „Vorschlag angenommen.“ Festgehalten in `BL-394`; zuerst für
PowerShell (`BL-387`).

Danach legte der Owner die Reihenfolge fest, wörtlich: „Reihenfolge: Python, Bash, Pwsh, plain HTML CSS JS für das Frontend möglich? Danach dann noch Dart Flutter für Android Apps, den Rest können wir uns sparen.“
Claudes Antwort: plain HTML, CSS und JS sind möglich — JavaScript in Modulen
aus Funktionen passt zur Werkbank, die Logik in Funktionen, das DOM dünn,
HTML und CSS als kleine Dateien ganz ersetzt, die Tests der Logik mit
`node --test` (ohne Paket). Auf der Maschine fehlen Node.js und pwsh; Dart
3.14 und Flutter sind da (2026-12-08). Die Reihenfolge im lokalen Kit:
Python (gebaut), Bash (gebaut, S8), PowerShell (`BL-387`), Frontend in plain
HTML/CSS/JS (`BL-395`), Dart/Flutter für Android-Apps (`BL-396`); jede neue
Sprache mit der Probe vorher (`BL-394`). Den Rest plant das lokale Kit
nicht.

Dazu der Owner, wörtlich: „Pwsh wird auf der Windowsmaschine integriert, nur zur Erinnerung, also nicht auf dieser hier.“
Die Probe und die Welle für PowerShell laufen also in einer Sitzung auf der
Windows-Maschine; auf der Linux-Maschine kommt kein pwsh dazu.

## Fragen an den Owner — vor S9, entschieden 2026-12-08

Der Owner, wörtlich: „Kannst du für alle Sprachen die in Frage kommen die Dokumentationen in "Markdown-Datei-Clustern" für das lokale Teamkit integrieren zum Abrufen bei der jeweiligen Installation, so aufbereitet dass der dortige Consultant bzw. Planer möglichst zweckbezogen und Kontextreduziert nachschlägt?“ Und dazu: „So dass wir Modellunabhängig die gleiche Programmierqualität gewährleisten können.“ Dann
korrigiert, wörtlich: „Korrektur: Mindestens eine gute bis sehr gute Programmierqualität gewährleisten können.“

| Frage | Entschieden |
|---|---|
| Woraus bestehen die Karten? | **eigene Spickzettel** (wie empfohlen): kurze Karten, für die Arbeit des Kits geschrieben — Tests, Fehler, Konventionen der Werkbank, typische Aufgaben —, jedes Beispiel automatisch geprüft; keine Lizenzfragen, das Repo ist öffentlich. Verworfen: Auszüge offizieller Dokus |
| In welcher Sprache? | **Deutsch** (wie empfohlen), wie alle Vorgaben des Kits; Fachbegriffe und Code bleiben englisch |
| Welche Reihenfolge? | **Python und Bash zuerst** (wie empfohlen); Dart/Flutter, HTML/CSS/JS und PowerShell mit ihrer Probe (`BL-394`), PowerShell auf der Windows-Maschine |

## Fragen an den Owner — vor S9c, entschieden 2026-12-09

Nur was S9c blockierte: Auf der Maschine fehlten `shellcheck` und `ruff`.
**Der Owner hat beide wie empfohlen entschieden**, wörtlich: „Ja, mit apt
(Recommended)“ und „Ja, mit pipx (Recommended)“. Danach, wörtlich:
„shellcheck und ruff sind installiert“.

| Frage | Entschieden |
|---|---|
| S9c prüft Bash im Bau mit `shellcheck`; es fehlt, Debian hat 0.10.0. Installierst du es mit `sudo apt install shellcheck`? | **Ja, mit apt** (wie empfohlen): `/usr/bin/shellcheck`, 0.10.0 |
| S9c prüft Python im Bau mit `ruff`; es fehlt, Debian hat kein Paket, `pipx` ist da. Installierst du es mit `pipx install ruff`? | **Ja, mit pipx** (wie empfohlen): `~/.local/bin/ruff`, 0.17.6, im PATH |

## Fragen an den Owner — nach dem ersten Plan in `Feld J`, entschieden 2026-12-09

Nur was blockierte: Der erste Plan in Bash ließ sich nicht bauen (unten, „Die
Abnahmekaskaden“, Punkt 2). Gewählt hat der Owner, wie empfohlen, wörtlich:
„Kit verbessern, neu planen (Recommended)“.

| Frage | Entschieden |
|---|---|
| Der Plan für Kaskade 1 lässt sich so nicht bauen: Der apt-Befehl ist kaputt, und ab Stufe 4 sind 7 von 24 Abnahmetests rot. Die Ursachen liegen im Kit. Wie geht es weiter? | **Kit verbessern, neu planen:** den Plan als Beleg unter `notizen/plan/` ablegen und verwerfen, eine kleine Kit-Welle (die Selbstprüfung fährt auch die früheren Tests, der Testschreiber bekommt Karten, eine Regel gegen Befehle in Zeichenketten), dann `plan` in `Feld J` neu. Die anderen Wege waren: den Plan von Hand korrigieren (schneller, aber das Kit lernt nichts) oder so bauen (scheitert sicher an Stufe 4) |

## Fragen an den Owner — nach dem zweiten Plan in `Feld J`, entschieden 2026-12-09

Nur was blockierte: Der zweite Plan in Bash hat zwei echte Fehler (unten, „Die
Abnahmekaskaden“, Punkt 2). Gewählt hat der Owner, wie empfohlen, wörtlich:
„Kit verbessern, neu planen (Recommended)“.

| Frage | Entschieden |
|---|---|
| Der zweite Plan für `Feld J` hat zwei echte Fehler: 5 Tests lesen die echte Maschine (falscher Variablenname aus einer Karte), und die sudo-Zeile ist nicht kopierfertig. Wie weiter? | **Kit verbessern, neu planen:** den Plan verwerfen; Welle S11 im Kit — eine Prüfung, dass jeder Test seine Quellen ersetzt, Beispielnamen in den Karten, die Karte zum Titel der Stufe kommt sicher mit —, danach ein neuer Plan (rund 50 min auf der Karte). Die anderen Wege waren: den Plan behalten und bauen (5 Tests nur auf Debian 13 grün, die sudo-Zeile nicht kopierfertig) oder die Tests von Claude richten lassen (dann misst der Plan nicht mehr, was das lokale Modell kann, und das Kit lernt nichts) |

## Fragen an den Owner — nach dem dritten Plan in `Feld J`, entschieden 2026-12-09

Was blockierte: Der dritte Plan brach an Stufe 4 ab (unten, „Die
Abnahmekaskaden“, Punkt 2), und der Auftrag ließ offen, welcher Befehl zum
Kopieren kommt und wie eine Version aussieht. Auf die zweite Frage antwortete
der Owner zuerst mit einer Gegenfrage, wörtlich: „Mal abgesehen davon dass es garkein sudo hier in Debian gibt, wie kommen wir beim testen überhaupt an root Rechte? Ist das notwendig?“ Claude
antwortete: Kein Test und kein Lauf von `status` braucht root, jede Quelle ist
in den Tests eine Attrappe; `sudo` ist installiert, sein Nutzer aber nicht in
der Gruppe `sudo`, root bekommt er mit `su`. Danach entschied er alles wie
empfohlen.

| Frage | Entschieden |
|---|---|
| Plan 3 brach an Stufe 4 ab: Der Test von Stufe 2 startet das ganze Skript als Prozess, obwohl Stufe 2 den Ablauf nicht ändert. Wie weiter? | **„Kit verbessern (S12), morgen planen (Recommended)“:** eine Regel und eine Prüfung, dass ein Test ein Skript nur als Prozess startet, wenn seine Stufe den Startblock ändert; heute bauen, morgen der lange Nachweis und der neue Plan, kein Lauf über Mitternacht. Der andere Weg war, ohne Änderung neu zu planen |
| Welche Zeile zum Kopieren soll `status` ausgeben, wenn Updates warten? | **„su -c '…' (Recommended)“:** `su -c 'apt update && apt upgrade'`, nur wenn Updates warten. Die anderen Wege waren `sudo` oder `su` je nach Gruppe und keine Zeile in Kaskade 1 |
| Wie soll `status` die Versionen zeigen? | **„Nur die Nummer (Recommended)“:** etwa `debian: 13`, `bash: 5.2.37`, `apt: 3.0.4`. Der andere Weg war die ganze erste Zeile wie in Plan 2 und 3 |

Beides steht wörtlich im Auftrag von Kaskade 1, die Zeile zum Kopieren auch in
der Schnittstelle (`f385f53` in `Feld J`).

## Fragen an den Owner — nach dem vierten Plan in `Feld J`, entschieden 2026-12-10

Was blockierte: Der vierte Plan brach an Stufe 4 ab (unten, „Die
Abnahmekaskaden“, Punkt 2).

| Frage | Entschieden |
|---|---|
| Plan 4 hielt an Stufe 4 an (Exit 6). Der Test von Stufe 1 prüft einen Startblock, der nur ein Platzhalter ist; Stufe 4 verdrahtet ihn neu. Die Runden schrieben zweimal Stufe 4 um statt den Test. Dazu führt Stufe 2 apt mit eval aus, und das weist das Kit nicht ab. Wie weiter? | **„Kit verbessern (S13), heute neu planen (Recommended)“:** Welle S13 — ein Platzhalter-Startblock wird nur über Funktionen geprüft, einen Grund, den das Programm selbst erkennt, urteilt keine Runde, `eval` wird abgewiesen —, dann das Update von `Feld J` und `plan` noch am selben Tag. Der andere Weg war dieselbe Welle und `plan` erst am nächsten Tag |

## Fragen an den Owner — nach dem fünften Plan in `Feld J`, entschieden 2026-12-10

Was blockierte: Der fünfte Plan hielt beim Fokus an (unten, „Die
Abnahmekaskaden“, Punkt 2).

| Frage | Entschieden |
|---|---|
| Plan 5 hielt beim Fokus an (Exit 6). Das Modell schrieb jede Naht als status.sh.funktion, das Kit verlangt status.funktion. Alle 3 Versuche scheiterten nur daran, die sechs Vorlagen sind sonst in Ordnung. Wie weiter? | **„Kit verbessern (S14), heute neu planen (Recommended)“:** Welle S14a — der Fokus nimmt `status.sh.funktion` an und schreibt `status.funktion` —, dann das Update von `Feld J` und `plan` noch am selben Abend. Der andere Weg war dieselbe Welle und `plan` erst am nächsten Tag |

## Fragen an den Owner — nach dem sechsten Plan in `Feld J`, entschieden 2026-12-10

Was zu entscheiden war: Der sechste Plan lief durch und ist grün, hat aber
kleine Fehler (unten, „Die Abnahmekaskaden“, Punkt 2).

| Frage | Entschieden |
|---|---|
| Plan 6 ist vollständig und grün: 21 Tests grün, shellcheck sauber, status zeigt hier debian: 13, updates: 6, bash: 5.2.37, apt: 3.0.4 und die su-Zeile. Funde: (1) Der Test von Stufe 5 startet status ohne Attrappen auf der echten Maschine (nur lesend) und prüft nur Exit ≠ 2 — gegen „in den Tests ist jede Quelle eine Attrappe“. (2) Scheitert apt, endet status still mit Exit 1. (3) Tippfehler in Namen (…_BEFEBL, lesse_…), und eine Variable überschreibt BASH_VERSION. Wie weiter? | **„Plan behalten, aushärten (Recommended)“:** Plan und Tests bleiben, wie das Modell sie schrieb; die Funde gehen als Einträge ins Backlog des Kits (`BL-415`, `BL-416`). Den apt-Fehler prüft Marv laut Fokus; Namen und Test 5 richtet eine spätere Kaskade. Die anderen Wege waren Welle S15 und ein neuer Plan, am selben Abend oder am nächsten Tag |

## Fragen an den Owner — beim Bau von Kaskade 1 in `Feld J`, entschieden 2026-12-10

Was blockierte: Zweimal kam ein Lauf, den der Owner mit „Exit 0“ meldete, in
`Feld J` nicht an — die Aushärtung (Claude fuhr sie danach selbst, ohne Modell)
und der Bau. Nach dem Bau gingen drei Funde an den Menschen, und der Abschluss
hatte fünf offene Fragen (unten, „Die Abnahmekaskaden“, Punkt 2).

| Frage | Entschieden |
|---|---|
| Der Bau kam in Feld J nicht an: kein Commit, kein Log, die Karte blieb leer, die Zeiger sind noch von 19:45. Bei der Aushärtung war es genauso. Vermutlich lief ein leerer Befehl, der Exit 0 meldet. Wie starten wir den Bau (1–2 Stunden auf der Karte)? | **„Claude startet den Bau (Recommended)“:** Claude fährt den Block aus `sequenz.md` im Hintergrund, ohne `OPENROUTER_API_KEY` und ohne die Variablen der Sitzung. Der andere Weg war ein Skript für den Owner |
| HM-2 (an dich eskaliert): Die Hilfe schreibt „Systemstand: Version, …“ mit Doppelpunkt, Harry verlangte ein Komma wie in der Umschreibung im Fokus. Vorlage und Abnahmetest von Stufe 6 legen den Doppelpunkt fest, der Auftrag verlangt nur, dass die Hilfe status nennt. Was tun mit HM-2? | **„Schließen, kein Fehler (Recommended)“:** Status „überholt“. Der andere Weg war, das Komma zu übernehmen und den Abnahmetest zu ändern |
| HM-5 und HM-7 (an dich eskaliert): Bricht status ab, wenn ein Versionsbefehl keine Nummer liefert? Seit Franks Fix zu HM-4 nicht mehr: status schreibt alle Zeilen, die Version bleibt leer, Exit 0. Axel sieht das genauso. Was tun? | **„Als erledigt durch HM-4 schließen (Recommended)“:** Status „erledigt (durch HM-4, 86f2c1b)“. Der andere Weg war, offen zu lassen und eine Meldung auf stderr zu verlangen |
| Den Abschluss beantworte ich mit Belegen: (1) Abnahme erfüllt bis auf Test 5, der die echte Maschine liest; Suite 25 grün, shellcheck sauber. (2) Bauweg lokal, 0 USD, Bau bis Abschluss 43 min, Frank behob 4 von 7 Funden. (3) Keine Closeout-Funde. (4) Kein Release, Feld J bleibt lokal. (5) Offen: Namen mit Tippfehlern, Test 5, set +e in drei Funktionen, stille leere Werte. Danach fahre ich den Abschluss noch einmal, kurz auf der Karte. Einverstanden? | **„So eintragen, Abschluss fahren (Recommended)“.** Der andere Weg war, die Antworten erst zu zeigen |

## Fragen an den Owner — nach Kaskade 1 in `Feld J`, entschieden 2026-12-11

Der Auftrag des Owners, wörtlich: „Du löscht das Projekt jetzt wieder und wir fangen von vorne an, ich richte das teamkit händisch ein, dazu schreibst du mir ein howto, danach arbeite ich dort ausschließlich mit Cline. Bevor wir damit anfangen jedoch eine Sache die mir aufgefallen ist, wir haben standardmäßig eine CLAUDE.md auch für lokale Modelle angelegt. Wollen wir das ändern?“

Geprüft vor der Frage: `CLAUDE.md` trägt 850 Zeilen Regeln für Claude Code.
Im local kit liest sie niemand — die Rollen laufen über die Werkbank mit
eigenen Vorgaben, und Cline 4.1.28 lädt nur `.clinerules/` und `AGENTS.md`
des Projekts (`CLAUDE.md` kennt es nur als Einstellung für Firmen). Das
Briefing des Beraters sagt Cline, `CLAUDE.md` nie zu ändern.

| Frage | Entschieden |
|---|---|
| CLAUDE.md (850 Zeilen Regeln für Claude Code) liest im lokalen Kit niemand: Die Rollen haben eigene Vorgaben, Cline liest nur .clinerules/ und AGENTS.md. Was soll install --lokal künftig anlegen? | **„Keine CLAUDE.md, Projekt in AGENTS.md“:** eine kurze `AGENTS.md` mit den Fakten des Projekts, die auch andere Werkzeuge als Cline lesen; das Standard-Kit mit Claude Code bleibt. Die anderen Wege waren die Fakten in `.clinerules/projekt.md` (empfohlen) oder keine Änderung |
| Feld J ([Ordner des Projekts]) hat kein Remote: Gelöscht sind Code, Verlauf und Belege für immer weg. Soll ich vorher eine gepackte Kopie behalten? | **„Nein, ganz löschen“.** Gelöscht am 2026-12-11 um 10:29. Der andere Weg war eine gepackte Kopie |

## S29 — Was Kaskade 3 zeigte (eingeplant am 2026-12-13)

Während die Suiten von S28 liefen, schrieb der Owner: „Okay, nach den Suiten fährst du selbständig das Update, du darfst nebenbei das Feldprojekt und den Versuch K3 analysieren und handeln.“

Kaskade 3 in `Feld K` hat eine Stufe: Sie ändert einen Text im Produktivcode,
den ein Test aus Kaskade 1 wörtlich prüft. Auftrag um 18:48, der Plan in vier
Minuten grün (19:17), die Sequenz um 19:19. Danach stolperte sie fünfmal:

1. Der Berater gab die Sequenz ohne ihre zwei ersten Zeilen weiter, die
   `.ralph-plan` und `.ralph-state` setzen. Die Vollautomatik fuhr darum
   Stufe 2 der abgeschlossenen Kaskade 2, und bau lehnte sie ab (Exit 47).
   `stand` hatte gesagt, dass `.ralph-plan` noch auf Kaskade 2 zeigt.
2. Mit den Zeilen baute Ralph Stufe 1 dreimal: Abnahme grün, aber der alte
   Test wurde rot (Exit 6). Der Plan nannte ihn nicht; die Selbstprüfung von
   `plan` fährt nur die Abnahmetests, nicht die vorhandenen Tests der Dateien,
   die eine Stufe ändert. bau fährt sie.
3. Der Berater gab vier Befehle auf einmal, deren erster an seinem eigenen
   nächsten Schritt hing (den Auftrag ergänzen). Der Mensch fuhr sie, bevor
   der Berater ihn tat: `plan` hielt („den Plan gibt es schon“), die
   Vollautomatik am Baum (Exit 3), und `abschluss` legte die Fragen an,
   obwohl keine Stufe gebaut war (Exit 46).
4. Danach ergänzte der Berater den Auftrag richtig. Einen committeten Plan
   schreibt `plan` aber nicht neu, und `verwerfen` räumt nur einen, den Git
   nicht kennt. Der Berater bot an: den Plan mit `git rm` löschen (A), ihn von
   Hand richten (B) oder anhalten (C). Der Owner wählte „C“: Kaskade 3 ist
   geparkt, die Lücke steht als Fund HM-5 im Beutebuch, obwohl es kein Fehler
   des Produkts ist.
5. Fünf Nachrichten schickte der Mensch zwei- oder dreimal: Cline hielt sie
   an, weil der Berater nicht lief. Das nimmt S28.

| Welle | Was | Größe |
|---|---|---|
| S29 | `verwerfen` räumt auch einen committeten Plan samt Abnahmequellen und Sequenz, solange keine seiner Stufen gebaut ist, in einem Commit; `plan` und `stand` nennen das (`BL-452`). `plan` fährt die vorhandenen Tests der Datei jeder Stufe gegen die Vorlage; nennt der Auftrag einen roten, passt der Testschreiber ihn an (er gilt vor und nach der Stufe), bau legt die Fassung hin (`bestand:`), sonst Exit 7 (`BL-453`). Das Briefing: die Sequenz wörtlich und ganz, kein Befehl zusammen mit einer Frage oder vor dem eigenen Schritt (`BL-454`) | M |

**S29 gebaut** (`9e7eeb8`, 2026-12-13). Beim Bau gesehen: Eine Stufe darf im
Plan nur Produktivcode ändern, und bau lehnt ein Abnahmeziel ab, das es schon
gibt. Einen vorhandenen Test konnte darum kein Weg anpassen; die Regel dafür
gab es schon bei Axel (ein Bestandstest gilt vor und nach dem Fix). Die
Fassung schreibt der Testschreiber mit dem 72K, geprüft wird sie am
Syntaxbaum (nur die roten Fälle anders, neu nur import-Zeilen), auf skip und
xfail und mit zwei Läufen in Wegwerf-Kopien: vor der Stufe und gegen ihre
Vorlage grün. Zurückgestellt, weil sie viele Tests des Abschlusses umbauen
würde: eine Prüfung in `abschluss`, solange keine Stufe gebaut ist; ebenso eine
Startprüfung für einen Zeiger auf eine abgeschlossene Kaskade (beide Bahnen).
In `Feld K` geht Kaskade 3 nach dem Update so weiter: Der Auftrag nennt den
Test schon, `stand` nennt `verwerfen` und `plan` neu. Der Fund HM-5 ist kein
Fehler des Produkts; überholt setzt ihn der Berater mit dem Wort des Owners.

**Nachweis S29:** `test_bl452_bl454_s29_was_kaskade3_zeigte.py` (zwölf
Fälle, drei davon fahren bau als Prozess gegen eine Attrappe des Servers: mit
der Fassung aus dem Plan grün, auch erst im zweiten Versuch, ohne sie Exit 6
wie in `Feld K`). Gegenprobe: elf Stellen einzeln zurückgedreht, je wird der
passende Fall rot; dabei fiel auf, dass Python einen gleich großen Stand aus
derselben Sekunde aus seinem Cache lud, die Gegenprobe läuft darum ohne Cache.
Der Test von S25, der einen committeten Plan stehen sah, prüft jetzt einen, nach
dem gebaut wurde. Elf ältere Tests bauen sich einen Lauf von bau ohne das neue
Feld; bau liest es darum nachsichtig, wie die Notiz zu Signaturen in Tests es
verlangt (die erste Werkbank-Suite war deshalb elfmal rot). An einer Kopie
von `Feld K` nennt `stand` den Test `tests/test_k1_stufe3.py` aus dem Grund
des Baus und als Weg `verwerfen` und `plan` neu; `verwerfen` räumte dort den
Plan von Kaskade 3 samt Sequenz und Abnahmequelle in einem Commit weg.
Werkbank-Suite 2577
passed; Kit-Suite 2609 passed, rot nur `test_bl173` (beide vor dem Commit).
`kit-test.sh` grün in 1871 s am Stand `c33ea04`, Schritt 5d mit der Suite
der Werkbank in der Installation (2567 passed); die README-Zahlen
gemessen (336 Dateien, 261 Testdateien, 3079 Fälle).


## Die Überarbeitung des ganzen Kits (`BL-687`, Nacht auf den 2026-12-29)

Der Owner am 2026-12-28 um 14:57, wörtlich: „Ich merke dass dein neues Modell erhebliche Fortschritte gemacht hat zu
Opus 5.5 Ich möchte, dass du dir einen kompletten overhaul des gesamten Teamkits, auch cloud, als Job für heute Nacht
vormerkst.“ Um 16:45: „A, du darfst vorziehen auf 17 Uhr und für die gewonnenen Stunden noch mehr einplanen, Limit ist
nach wie vor morgen früh um 8.“ Bedienung und Ablauf bleiben, wie der Owner sie kennt; das Cloud-Team ist nur für
diesen Auftrag freigegeben. Der Stand davor trägt die Marke `vor-overhaul-2026-12-28`.

Dazu kamen: „Sicherstellen, dass CPU und GPU jeweils passend ausgelastet werden, das scheint mir nicht mehr der Fall zu
sein, kann mich aber auch täuschen. Vor allem CPU bei Langläufen bitte gründlich untersuchen.“ (16:55), „Außerdem auch
noch die lokale Kostenermittlung bitte auf das ganze System ausweiten, nicht nur die GPU.“ (16:58), „Und noch ein Backlog
Eintrag wenn ich mich nicht irre, der ging um einen zweiten Agenten welcher auf CPU und RAM läuft und dem Hauptagenten
nicht eilige Aufgaben abnehmen soll wenn es passt.“ (17:00), „Wichtig ist mir auch noch, das lokale Teamkit soll erkennen
welches Modell gerade läuft und wieviel Kontextfenster es zur Verfügung hat.“ und „Und entsprechend ausreizen können.“
(17:19).

### S96 und S97: Karte, Prozessor, Modell und Stromkosten

`BL-693` bis `BL-696`, im Archiv. Gemessen auf der RTX 5080 mit 16 GB, dieselbe Kaskade aus `Feld O` in einer Kopie:

| | vorher | S96 |
|---|---|---|
| `plan` Kaskade 1 | 1057 s | 427 s |
| Harry, 9 Punkte | 347 s | 226 s |
| Marv, 9 Punkte | 478 s | 328 s |
| Bau und Prüfung der Kaskade, ganz | 1044 s | 614 s |
| Berater, Token je Sekunde | rund 60 | rund 120 |

Was die Karte fasst (16 GB, alles auf der Karte): ohne den Teil für Bilder drei Plätze mit 45 056 Token oder einen mit
73 728; mit ihm drei nur ohne Turbo, vier stürzten ab. 8192 Token mehr Fenster kosten rund 312 MiB, ein Platz mehr mit
Turbo rund 550. Wächst das Modell, das die Werkbank verlangt, sucht `einstellen fenster=suchen` neu.

Der Sensor des Prozessors (`gpu_metrics`, Byte 40) steht in Watt; `power1_input` daneben zeigt auf diesem Prozessor ein
256stel davon, weil der Kernel Milliwatt erwartet (`smu_v13_0_5_ppt.c`). Der RAPL-Zähler bleibt root vorbehalten.

Nachweis: `kit-test.sh` grün in 679 s; Kit-Suite 2648 passed, 498 skipped, rot nur `test_bl173` (bekannt); Werkbank-Suite
5491 passed, 13 skipped.

### S98: Was der Umbau aus `Feld O` zeigte und was die Durchsicht des lokalen Kits fand

`BL-689` bis `BL-692`, `BL-697` und `BL-698`, im Archiv. Der Beleg ist der Umbau, der im Feld ausfiel, mit demselben
Auftrag in einer Kopie, mit dem lokalen Modell:

| „Mobile First“, Kaskade 2 | im Feld | S98 |
|---|---|---|
| `plan` | 507 s, Exit 7 „bringt nichts Neues“ | 293 s, Exit 0, drei Stufen, jede beim ersten Versuch |
| Tests zur Anordnung | keine | der Knopf unter dem Feld, beide mindestens 360 breit und 48 hoch |
| Bau und Prüfung | fiel aus | 324 s, jede Stufe beim ersten Versuch, Harry und Marv ohne Fund |

Was kein Test misst: das Kästchen links in der Zeile. Harry fragte danach, seine Gegenprobe verwarf es, weil die ganze
Zeile antippbar ist.

Neu offen ist `BL-699`: Ist ein Test schon vor der Kaskade rot, sagt es das Kit, reparieren kann es ihn nicht.

Nachweis: Kit-Suite 2649 passed, 499 skipped, rot nur `test_bl173` (bekannt); Werkbank-Suite 5575 passed, 13 skipped,
fünf rot (vier alte Wortlaute und ein Fehler in `planer._neu_oder_aendern`), alle behoben und mit ihren Nachbarn neu
gefahren (334 passed).


### S99: Schnellere Updates und was die Durchsicht des Installers fand

`BL-685` und `BL-700` bis `BL-703`, im Archiv. Gemessen ist das ganze Update samt Selbsttest, je ein frisch
eingerichtetes Projekt:

| Update | vorher | S99 |
|---|---|---|
| Projekt in Python | 259 s | 120 s, davon 31 s Tests des Kits und 81 s Werkbank |
| Projekt in Flutter | 259 s | 210 s, davon 31 s und 172 s |

Was in Flutter nicht half: die langsamste Testdatei aufzuteilen (259, danach 270 s). Der Prozessor ist dort die Grenze,
nicht die Verteilung; in den ersten zwei Minuten stehen 5 bis 15 % still. Geholfen hat, dass ein Projekt nur noch die
richtige App bedient. Dass die Probe eingebaute Fehler findet, belegt das Kit bei sich, mit allen Werkzeugen.

Offen für den Owner: Darf ein Update Dateien löschen, die das Kit nicht mehr hat und die der Mensch nicht geändert hat?
Heute nennt es sie nur; löschen soll sie der Mensch.


### S100: Das Team mit Claude Code

`BL-704` bis `BL-709`, dazu `BL-382`, `BL-384`, `BL-386`, `BL-398`, `BL-424` und `BL-674`, im Archiv. Es ist die eine
Ausnahme von „das cloud team nicht verändert wird“: Der Owner hat sie für diese Nacht angewiesen, Bedienung und Ablauf
bleiben („A“).

| Was ein Aufruf an festem Text bezahlt | vorher | S100 |
|---|---|---|
| Ralph | 30.600 Token | 21.100 |
| Harry und Marv | 32.000, mit `TEAM.md` 66.900 | 22.800 |
| Frank | 32.300 | 22.600 |

Geschätzt mit 1,9 Zeichen je Token. **Mit einem echten Modell ist davon nichts gefahren**; gemessen sind nur zwei kleine
Aufrufe an Haiku (zusammen 0,0042 USD), um zu sehen, welche Werkzeuge die CLI ohne Hintergrundläufe noch hat.

Drei Dinge verhalten sich für den Owner anders, falls er das Cloud-Team wieder nutzt:

1. Ohne Anmeldung bei Claude hält das Team an (Exit 42), statt den Schlüssel zu bezahlen.
2. Harry, Marv und Axel dürfen nur noch den Smoke-Test aus der Konfiguration starten, wörtlich.
3. Eine Rolle kann nichts mehr im Hintergrund weiterlaufen lassen.

**Die Suite hat dabei selbst die echte CLI gerufen** (`BL-709`): sechs Aufrufe, alle abgewiesen, null Token. Seitdem setzt
`geteilt/tests/conftest.py` die Attrappe fest. Nach jedem Lauf der Suite muss
`find ~/.claude/projects -maxdepth 1 -name "-tmp*" -newermt <Beginn>` leer sein.

Offen für den Owner: Seit der CLI 2.1.354 heißen `sonnet` und `opus` Sonnet 5.6 und Opus 5.6, und mit jeder neuen
Fassung der CLI wechselt das Modell laufender Projekte ungefragt. Sollen neue Projekte volle Modellnamen in
`team.config` tragen?

### S101 bis S104: Der Berater, kleine offene Punkte, die Anleitung und ein Halt ohne Verlust

Vier Wellen in einem Commit, weil S103 auf den Texten von S101 aufsetzt: `BL-710` (Leittext), `BL-586`, `BL-409`,
`BL-412` und `BL-414` bis `BL-419` (Kleines), `BL-711` und `BL-559` (Anleitung und Bilder), `BL-712` (Halt), im Archiv.

**Der Leittext des Beraters** (`bootstrap/consultant.md`) hat 263 statt 473 Zeilen und 22.700 statt 45.000 Bytes. Was
`stand`, `handabnahme`, `fakten` und der Hinweis nach einem Lauf im richtigen Moment selbst sagen, steht nur noch dort.
Geprüft mit dem lokalen Modell an 14 nachgespielten Gesprächen aus `Feld O`, je Fassung zweimal: dieselbe Kopie des
Projekts, derselbe Verlauf, die Werkzeuge in einer abgeschotteten Umgebung. Bei fünf Gesprächen war die Prüfung falsch;
sie zählen nur aus dem Lauf danach.

| Gespräch | alt: gut | s | Token | neu: gut | s | Token |
|---|---|---|---|---|---|---|
| der erste Wunsch | 2/2 | 12 | 360 | 2/2 | 12 | 741 |
| Auftrag schreiben | 2/2 | 88 | 6880 | 2/2 | 34 | 2772 |
| fremde Datei im Projekt | 1/1 | 49 | 2266 | 1/1 | 30 | 1362 |
| Bau ohne Fund zu Ende | 2/2 | 10 | 479 | 2/2 | 10 | 636 |
| nach der Handabnahme | 0/2 | 26 | 822 | 0/2 | 22 | 738 |
| „Ändere die Specs“ | 1/2 | 102 | 8232 | 2/2 | 37 | 3216 |
| Rückfrage zur zweiten Kaskade | 1/2 | 113 | 6233 | 2/2 | 68 | 4415 |
| Plan schon grün (Exit 46) | 0/1 | 49 | 2124 | 0/1 | 213 | 13386 |
| „B, manchmal ist der falsche weg“ | 0/1 | 39 | 590 | 1/1 | 98 | 4857 |
| „Geht das auch auf dem Handy?“ | 1/1 | 105 | 8294 | 1/1 | 23 | 1736 |
| „Was kostet mich der Strom?“ | 2/2 | 18 | 1441 | 2/2 | 16 | 1109 |
| „Ich möchte ein anderes Modell“ | 2/2 | 23 | 1824 | 2/2 | 28 | 2008 |
| ein neuer Wunsch | 2/2 | 27 | 1810 | 2/2 | 36 | 2598 |
| ein Fehler gemeldet | 0/1 | 150 | 9923 | 0/1 | 185 | 9088 |
| **zusammen** | **16/23** | 54 | 3450 | **19/23** | 47 | 2908 |

Gelernt beim Nachspielen: Ein Urteil „✗“ war öfter ein Fehler der Prüfung als des Beraters. Die Fälle „Fehler
gemeldet“ stammen aus einem Code, in dem der Fehler gar nicht steckt; dann ist die Rückfrage „Wann hast du ihn
gesehen?“ richtig, und ein Frank-Fix wäre falsch. Wer den Leittext ändert, spielt die Gespräche neu und liest die
Antworten, statt nur die Haken zu zählen. So fiel auf, dass der Berater in zwei von 33 Gesprächen siezte, mit der alten
Fassung nie; „per du“ steht seit S105 ausdrücklich da.

Der Wunsch des Owners nach „Kurz und für Dummies“ (`BL-441`) gilt jetzt nur noch für Erklärungen über zehn Zeilen;
Fragen und Vorlagen des Kits sind schon kurz.

**In Bash** lehnt `plan` jetzt drei Dinge ab, und eine Wache im `PATH` fängt 37 Programme der Maschine ab. Eine neue
Sperre ist immer auch eine Gefahr für gute Pläne; die Probe mit dem echten Modell an einem Projekt mit `systemctl` steht
bei S105.

**Die Anleitung** zählt fünf Schritte wie `stand`. Der Weg für einen neuen Rechner ist nach den öffentlichen Anleitungen
und den Einträgen auf diesem Rechner geschrieben; an einem frischen Rechner ging ihn noch niemand.

**Nach einem Halt** (`sweep.Merkzettel`): Was Harry oder Marv vor Strg+C schon geprüft hatte, steht in
`notizen/<rolle>/angefangen.json`, je Punkt unter dem Hash seines Auftrags ohne die gemeldeten Funde. Ein Punkt, den das
Modell nicht beantworten konnte, steht nicht da und wird neu gefragt.

### S105: Vier kleine neue Projekte mit dem echten Modell, ein Weg für rote Tests, warme Ordner in Flutter

`BL-714` (was die vier Projekte zeigten), `BL-715` (Felder, Tasten und Uhr in JavaScript), `BL-716` (ein Beispiel wirft
keinen Plan mehr weg), `BL-717` (ein Stil in PHP), `BL-718` (die Absturzprobe schon im Plan), `BL-719` (ein Text, den
niemand sieht), `BL-721` (eine Adresse löscht nichts), `BL-722` (das Kit bedient jede Seite im Browser), `BL-723` (den 31. Februar
gibt es nicht), `BL-699` und `BL-724` (ein Test ist schon rot), `BL-713` (Werkstätten der Brücke), im Archiv; neu
und offen ist `BL-720`. Der Owner war nicht dabei: Ein
kleines Programm spielte Cline und den Menschen gegen den echten Vermittler, schickte den Wunsch, führte die Werkzeuge
des Beraters in einer abgeschotteten Umgebung aus und antwortete auf jede Frage mit A, sonst mit „Weiter.“, bis die
Handabnahme der ersten Kaskade beantwortet war.

| | Python | Bash | JavaScript | PHP |
|---|---|---|---|---|
| Wunsch | wem ich was geliehen habe | welche Dienste laufen | Zahlen raten im Browser | Rezepte sammeln |
| Stand des Kits | S104 | S104 | S105, vierter Anlauf | S105, vierter Anlauf |
| Auftrag committet nach | 1,2 min | 6,1 min | 0,9 min | 1,0 min |
| Plan | 505 s, 4 Stufen | 513 s, 5 Stufen | 662 s, 5 Stufen | 949 s, 8 Stufen |
| Bau | 36 s | 84 s | 53 s | 78 s |
| Harry und Marv | 7 min 53 s mit Bau, ein Fund | 16 min 15 s mit Bau, ein Fund an den Menschen | 7 min 14 s mit Bau, ein Fund | 12 min 37 s mit Bau, ein Fund |
| Wunsch bis Abnahme | 23 min | 38 min | 24 min | 36 min |
| Strom | 0,13 kWh | 0,19 kWh | 0,17 kWh | 0,25 kWh |

**Gelernt.** Beide ersten Projekte liefen ohne Zutun bis zum Ende, und trotzdem fand das Nachlesen je Projekt mehrere
Fehler des Kits, die kein Test meldete: Der Mensch hätte „zurueckgegeben“ gelesen und Prozessnummern zwischen den Zeilen
gesehen. Ein grünes Ende heißt nur, dass die Prüfungen nichts fanden. Wer eine Sprache neu anfasst, startet am Schluss
das gebaute Programm und liest seine Ausgabe wie ein Fremder.

**Die Sperren aus S102 in Bash** (`apt` und `systemctl` nur über eine Variable, kein `sudo`, die Wache im `PATH`)
trafen in diesem Projekt keinen guten Plan, und die Wache fing nichts ab: Das Modell hielt sich von Anfang an daran.

**Ein Test, der schon rot ist** (`frankfix.rot_teilen`): Die Datei wird geteilt, die grünen Tests bleiben, die roten
werden der Reproducer eines gewöhnlichen Frank-Fixes. So gilt für sie alles, was für jeden Fund gilt, auch die drei
Versuche und der Halt danach; einen eigenen Weg am Rand gibt es nicht. Die Probe dazu änderte im Python-Projekt eine
Anzeige von Hand und ließ dann Kaskade 2 anlaufen. Sie zeigte, dass der Weg nur in eine Richtung ging: Der Mensch
antwortete, seine Änderung bleibt, und Frank machte sie rückgängig (`BL-724`). Seither gibt es zwei Zeilen, `Rot:` und
`Test anpassen:`, und welche gilt, fragt der Berater immer. Ein roter Test sagt nur, dass Programm und Test sich
widersprechen, nicht, wer recht hat. Danach lief dieselbe Kaskade 2 in 17 Minuten bis zur Abnahme, für 2,3 Cent; vom Halt
bis zur Frage an den Menschen vergingen 22 Sekunden statt fünf Minuten, und der Test war in einer halben Minute angepasst.

**Ein zweites Projekt in Python** (S105, Stand davor) kam in 29 Minuten ohne Halt durch, und die Bedienung von Hand
fand trotzdem vier Fehler, die weder Harry noch Marv sahen: Der 31.02. ging durch, ein leerer Name auch, `C:\neu`
wurde zu zwei Zeilen, und ein Wagenrücklauf in einem Namen machte die Datei für jeden Befehl unlesbar (`BL-723`). Der
Plan schrieb die Prüfung falsch, also maß Harry an der falschen Prüfung. Was sich als Regel fassen lässt, prüft jetzt
das Kit am Entwurf (`guete.selbst`); an 12.232 Dateien auf der Maschine gab es keinen falschen Alarm zum Datum.

**Der zweite Agent auf CPU und RAM** (`BL-434`) ist gemessen und lohnt nicht: 27B auf der CPU 2,8 Token je Sekunde,
ein MoE mit 3B aktiven Parametern 13 bis 15,5; mit `--gpu off` legt LM Studio die Rechenpuffer trotzdem auf die
Karte, neben drei Plätzen startet es nicht, neben zwei sinkt die Summe von 186 auf 167. Die Zahlen stehen im Eintrag.

**JavaScript brauchte vier Anläufe.** Im ersten kannte die Brücke keine Eingabefelder: `element("input", …)` wurde still
ein `data-`-Attribut, `feld.value` war leer, und das Urteil verlangte `getAttribute("value")`, was im Browser falsch ist.
Alle Proben des Kits in JavaScript waren Brettspiele, darum fiel es nie auf (`BL-715`). Im zweiten Anlauf gingen rund
sieben von fünfzehn Minuten des Plans verloren: Der Test von `src/main.js` prüfte dreimal das Brett aus der Karte des
Kits, weil der Testschreiber die Seite nicht sah. Ein Modell, dem etwas fehlt, füllt die Lücke mit dem Beispiel, das
vor ihm liegt; die Lücke ist der Fehler, nicht das Beispiel.

Der dritte Anlauf kam durch, mit grünen Tests und ohne Fund, und das Spiel war leer: Nach dem Laden stand dort nur
„Versuche: 0“. Der simulierte Mensch sagte trotzdem „A, passt“, denn er sieht nicht hin. Die Schnittstelle aus dem Plan
hatte keinen Platz für ein Formular, also bekam das Zeichnen den ganzen `body`, und der Test zur Startdatei las sie nur
als Text (`BL-722`). Der Testschreiber dachte bis zu 36.000 Token lang über den Weg zu einem Element nach, weil die Seite
erst nach den Modulen kam. Beides hatte dieselbe Ursache: Niemand im Plan sah die Seite. Seit sie zuerst entsteht und der
Test sie nach Selektoren fragt, dauert der Plan 11 statt 23 Minuten. Die Brücke musste dafür lernen, was ein Browser sonst
alles mitbringt, sonst wäre jede Lücke darin ein falscher, kritischer Fund: Von 200 üblichen Zeilen scheiterten 38.
Festgehalten ist das als Liste in `test_bl722_s105_die_bruecke_wie_ein_browser.py`; fehlt künftig etwas, kommt es dort dazu.

**PHP hielt im ersten Anlauf am Abgleich der Texte an** (Exit 6 nach 510 s, zwölf fertige Stufen verloren). Es war das
neunte Mal in vier Feldern und jedes Mal falsch, darum hält der Abgleich seit S105 nie mehr an (`BL-716`). Im zweiten
erfand der Schnitt `datenbank()` und `tabellen_erstellen()`, und Stufe 1 lud eine Datei der Stufe 2; daran hing der Plan
zehn Minuten. Der dritte kam durch: neun Stufen in 9 min 36 s. Der Bau wies dann zwei Seiten des Plans selbst ab, und
die Absturzprobe fand zehn Ursachen auf drei Seiten, die Harry einzeln weitergab. Der vierte, mit der Probe schon im
Plan, war nach 36 statt 48 Minuten bei der Abnahme. Der Plan dauerte länger (15 min 49 s): Er behob drei Ursachen für
Abstürze in einer Minute und verlor vier an Anführungszeichen und einem Fokus, den er zweimal schrieb (`BL-714`, Punkte
22 und 23). Dafür nahm der Bau jede Stufe im ersten Versuch (78 statt 230 s), Harry war nach viereinhalb statt fast
zwölf Minuten ohne Fund fertig, und die Sequenz dauerte 12 min 37 s statt 30 min 22 s. Das Nachlesen fand trotzdem noch
zwei Fehler, die Harry übersah: eine Meldung, die niemand sieht (die Probe hielt `class="meldung"` im HTML für ein Lesen
der Angabe), und eine Adresse, die schon beim Öffnen löscht (`BL-721`). Beides fällt jetzt im Plan auf.

**Was ohne Modell in Sekunden prüft, gehört in den Plan.** Nach dem Bau kostet ein Fund einen eigenen Auftrag für Frank
mit eigenem Test, im Plan eine Runde an der Vorlage. Das gilt jetzt für Flutter (`BL-675`), für PHP (`BL-718`, `BL-719`,
`BL-721`), für JavaScript (`BL-722`) und für die Regeln, nach denen der Bau misst (`planer.mit_guete`). Python und Bash
haben noch keine Probe, die das fertige Programm bedient wie ein Mensch; das ist `BL-720`, offen.

**Die Nachbildung von Cline** (`rund.py`, nicht im Kit) überschrieb eine Datei, wenn `old_text` fehlte; Cline 4.1.30
lehnt das ab. Wer sie wieder baut, prüft jedes Werkzeug gegen `dist/extension.js` der installierten Erweiterung.

### S106: Was erst die zweite Kaskade zeigt: Start der Seite, Speicher im Browser, Runden, Daten von früher

`BL-725` (der Start einer Seite), `BL-726` (Speichern im Browser), `BL-727` (Runden für einen zweiten Fehler), `BL-728`
(ein leeres Formular speichert nichts), `BL-729` (nach einem Umbau sind die Daten noch da), `BL-730` (drei Stolpersteine
in JavaScript), `BL-731` (Protokolle im Temp-Ordner) und `BL-732` (eine Funktion bekommt einen Wert mehr), alle im
Archiv; damit ist auch `BL-687` zu, die Überarbeitung des ganzen Kits. Die ersten vier kamen aus der zweiten Kaskade des
Spiels „Zahlen raten“ aus S105, die anderen aus einem neuen Projekt, einer Einkaufsliste, und dessen zweiter Kaskade;
beide mit dem simulierten Menschen und dem echten Modell.

**Gelernt.** Eine erste Kaskade baut alles neu, erst die zweite ändert, was schon da ist. Drei der vier kleinen Projekte
aus S105 liefen nur durch die erste, und die war grün. Die zweite blieb in JavaScript sofort stecken, zweimal
hintereinander und jedes Mal erst nach fünf Minuten. Eine neue Sprache gilt darum erst als erprobt, wenn auch eine
zweite Kaskade durch ist und das Programm danach von Hand bedient wurde. Den letzten Fehler fand wieder nur das Bedienen
von Hand: Tests, Harry und Marv waren zufrieden, und in der Bestenliste stand derselbe Sieg dreimal.

**Der Start einer Seite** (`BL-725`): Eine Stufe ändert ein Modul in Teilen, und ein Teil ist eine benannte Deklaration.
Was beim Laden geschieht (`form.addEventListener("submit", …)`), hat keinen Namen, also konnte keine Stufe es ersetzen.
Ein solches Modul (`jsteile.startet`: eine Anweisung oberster Ebene, unter 250 Zeilen) schreibt die Stufe jetzt ganz.
Damit dabei nichts verloren geht, prüft `jsteile.unvollstaendig`, ob ein alter Name benutzt wird, den der neue Text
nicht mehr kennt. Nach zwei solchen Fehlern gibt das Kit nach; dann urteilen die Tests.

**Speichern im Browser** (`BL-726`): `src/daten/` gibt es jetzt auch in JavaScript. Die Karte `speicher.md` sagt, was
das Modell nicht von selbst tat: ein Schlüssel mit dem Namen des Projekts, weil sich alle Seiten unter `localhost:8000`
einen Speicher teilen; jedes Ergebnis einmal; Unlesbares beiseitelegen und melden. Die Regel `JS11` hält das stille
`catch` im Plan an. Im nächsten Anlauf schrieb es das Modell trotzdem wieder so, denn der Berater hatte es im Auftrag
verlangt („gibt `null`, wenn er nicht mehr zu lesen ist“), und der Auftrag geht der Karte vor. Seither steht im
Leittext, für jede Sprache, was ein Auftrag über Gespeichertes sagt. Der Text blieb bei 270 Zeilen.

**Runden** (`BL-727`): Eine Stufe hat zwei Runden, um ihren eigenen Test zu richten. Bricht sie danach den Test einer
früheren Stufe, ist das ein anderer Fehler, und die verbrauchten Runden kommen dafür einmal zurück; einmal, damit zwei
Tests, die einander brechen, sich nicht im Kreis drehen. Der häufigste Anlass ist die Stufe der Seite: Ihr Test lädt sie
mit allem Code und sieht, was spätere Stufen erst ändern. Darum erfährt der Testschreiber, welche das sind. Dazu ein
Zeitgewinn: Ein Test, den das Modell im Voraus schrieb, bleibt, solange die Dateien davor ihre Funktionsköpfe und Texte
behalten (`planer._umriss`). Ob er zum neuen Rumpf passt, sagt ohnehin die Selbstprüfung.

**Ein leeres Formular** (`BL-728`): Die Seitenprobe füllt jedes Formular zwölfmal aus und schickt es dann leer ab, in
einem einzigen Durchgang, weil das Spiel im nächsten eine andere Zahl hätte. Ein Fund ist es nur, wenn in einer
gespeicherten Liste genau ein Eintrag dazukam, der schon da stand oder in dem nichts steht. Die Ausnahmen stehen als
Tests daneben (Pflichtfeld, Uhrzeit, Vorgabe für den Namen, Brett). Harry und Marv meldeten statt des doppelten Siegs je
einen Absturz, für den jemand den Speicher von Hand ändert. Das ist jetzt ausgeschlossen, und die Gegenprobe weiß es.

**Daten von früher** (`BL-729`): Die Seitenprobe trägt mit der Fassung von vor der Kaskade „Brot von gestern“ ein und
öffnet damit die neue, wie die App-Probe in Flutter. Im Plan ist die alte Fassung, was committet ist (`HEUTE`), bei
Harry der Stand vor dem Plan. Es gibt nur eine Brücke je Prozess mit einer Wurzel, darum läuft die alte Fassung zuerst
ganz durch. Dieselbe Probe legt der Seite etwas Unlesbares hin. Gemeldet wird nur, wenn der Mensch getäuscht wird oder
etwas verliert; ein Absturz daran ist kein Fund, sonst bekäme jedes ältere Projekt beim nächsten Lauf einen.

**Stolpersteine** (`BL-730`): Rät der Testschreiber einen Namen, der naheliegt, ist es billiger, die Brücke versteht
ihn, als dass die Karte ihn erklärt. `lauf.text` liest darum auch Felder, und ein Klick auf ein Formular drückt seinen
Knopf.

**Ein Wert mehr** (`BL-732`): Eine Stufe ändert eine Datei, und nach jeder Stufe läuft die ganze Suite (S98). Also muss
der Code dazwischen mit den Dateien laufen, die erst eine spätere Stufe ändert. In Flutter sichern das seit S92 der
Prüfer von Dart und `nachzug.py`. In den anderen Sprachen sah es niemand: `bestand_tests` kannte nur die Tests, die eine
Datei beim Namen nennen, und nicht die der Seite, die sie über `main.js` lädt. `aufrufe.py` macht daraus eine Regel, die
kein Nachdenken kostet: Ein neuer Wert steht hinter den alten und hat eine Vorgabe. Umgestellt wird schon der Auftrag,
denn an ihn hält sich das Modell; eine Regel dagegen im Prompt hätte es in einen Widerspruch gestellt. Bash hat keine
Parameter im Kopf einer Funktion und bleibt außen vor. Offen gelassen: Ändert eine Stufe, was eine Funktion **liefert**,
sagt nur ein Satz in der Anfrage, dass die alte stehen bleibt und die neue einen eigenen Namen bekommt.

**Die Läufe**, alle mit dem simulierten Menschen, danach jedes Programm von Hand bedient. „Zahlen raten“, zweite
Kaskade: Der erste Plan endete nach 552 s mit Exit 6 (`BL-727`), der zweite ging in 747 s durch, der Bau in fünf Stufen,
jede im ersten Versuch. Einkaufsliste, erste Kaskade: 27,5 min vom Satz des Menschen bis zum fertigen Programm, davon
der Plan 848 s (`BL-730`), sechs Stufen im ersten Versuch, 0,20 kWh, 7,2 Cent; Harry und Marv ohne Fund, die neue
Seitenprobe mit einem (`BL-729`), Frank in 29 s. Zweite Kaskade: Exit 6 nach 665 s (`BL-732`); mit demselben Auftrag
danach der Plan in 444 s, jede Anfrage im ersten Versuch, der Bau in einer Minute, Harry 104 s und Marv 128 s ohne Fund.
Unter Last traf `kit-test.sh` einmal einen Fehler von Python selbst: Kommt Strg+C, während `queue.Queue.get` ihre Sperre
abgibt, wird daraus ein `RuntimeError`. `flutterapp.py` nimmt darum `queue.SimpleQueue`; der Berater wartet mit einer
`Condition`, dort gibt es dasselbe Fenster von Mikrosekunden noch, und es kostet höchstens einen Traceback beim Beenden.

### S107: Zu jeder Seite führt ein Weg, und der Plan sagt, was am Ende stimmt

`BL-733` und `BL-734`, beide im Archiv. Die ersten beiden Punkte fielen erst auf, als die zweite Kaskade der Rezepte in
PHP fertig war und das Programm von Hand bedient wurde: 28 Minuten, fünf Stufen, 70 Tests grün, Harry und Marv ohne
Fund, der simulierte Mensch zufrieden. Alte Rezepte bekamen die neue Spalte nachgerüstet, die Kategorien und der Filter
stimmten. Nur kam niemand zu „Neues Rezept“: Kein Verweis führte dorthin.

**Der Zugang** (`absturzprobe._ohne_zugang`): Von `/index.php` aus folgt das Kit jeder Seite, die der Quelltext einer
schon erreichten nennt, auch über einen gemeinsamen Kopf, eine Liste von Verweisen oder ein Skript. Was übrig bleibt und
HTML zeigt, ist ein Fund. Lieber übersieht die Regel etwas, als dass sie eine gute Seite meldet: Eine Nennung im
Kommentar zählt schon als Weg. Der Ausweg für den Menschen ist ein Satz im Auftrag, „Zu dieser Seite führt kein
Verweis“. Das gibt es nur in PHP. In JavaScript hat ein Programm fast immer eine Seite; in Flutter sähe die App-Probe
eine unerreichbare Ansicht nicht, dort ist es offen und ohne Anlass.

**Was der Plan behoben nennt** (`planer.app_nachsehen`): Zwei Schritte des Plans widersprachen sich. Der erste stellte
das Löschen auf einen Knopf um (`BL-721`), der zweite nahm es zurück, weil ein alter Test die Adresse aufruft
(`BL-496`). Beide taten, was sie sollen, und zusammen kosteten sie 75 Sekunden und hinterließen einen falschen Satz.
Jetzt fragt der erste Schritt, ob ein Test daran festhält (`absturzprobe.gehalten`), und unter Annahmen steht dann
„Offen“ mit dem Ausweg. Allgemein gilt: Hat der Plan eine Vorlage nach der Reparatur noch einmal geändert, läuft die
Probe ein zweites Mal, sonst nicht.

**Welche Datenbank** (`sweep.DATENBANK`, `BL-734`): Im Beweislauf hielt Harry `ADD COLUMN IF NOT EXISTS` für einen
Absturz, weil MySQL es nicht kennt, und schrieb fünf Minuten lang an einem Test, der nicht rot werden konnte. Die Karte
empfiehlt genau diesen Befehl. Die Rollen lesen die Karte nicht, also sagt es ihnen jetzt die Anfrage.

**Der Beweislauf**: derselbe Auftrag noch einmal ab demselben Commit. Der Plan brauchte 10 Minuten statt 9, weil er
sechs statt fünf Stufen schnitt; das Modell plant nie zweimal gleich. Den Verweis setzte es nach dem ersten Hinweis in
22 Sekunden. Harry lief danach mit dem Satz zur Datenbank noch einmal über dieselbe Kaskade: 182 statt 401 Sekunden,
fünf Punkte ohne Befund. Beide Suiten und `kit-test.sh` sind auf dem gespeicherten Stand grün; ein erster Lauf von
`kit-test.sh` war rot, weil vier neuen Tests die Kennzeichnung für PHP fehlte, und ein Test, der Anfragen unter Last zu
genau zählte (`test_bl694`), verlangt jetzt nur noch, worauf es ankommt.

**Bewusst so.** Ein altes Programm, das beim Öffnen einer Adresse löscht, stellt das Kit nicht von selbst um. Dafür
müsste es auch den alten Test ändern, und das tut es nur, wenn der Auftrag es verlangt. Neue Programme sind nicht
betroffen, sie bekommen den Knopf seit S105 schon in der ersten Kaskade.

### Drei Entscheide des Owners am Morgen danach (2026-12-29)

Der Bericht legte drei Fragen vor, jede mit einer Empfehlung. Der Owner gegen 9:20, wörtlich: „Ja, wie empfohlen. Vielen
Dank für deinen Einsatz.“

1. **Zweiter Agent auf CPU und RAM** (`BL-434`): Er wird nicht gebaut. Der Eintrag liegt mit den Messwerten im Archiv.
2. **Dateien, die es im Kit nicht mehr gibt** (`BL-700`): Ein Update nennt sie weiter nur. Löschen darf sie nur der
   Mensch.
3. **Das Modell zum Messen** (Qwen3.6-35B-A3B, 18 GB): gelöscht. Wer noch einmal misst, lädt es neu.

Die Ausnahmen der Nacht sind vorbei: Das Team mit Claude Code ändert sich wieder nur auf ausdrückliche Anweisung. Als
Nächstes kommt PowerShell auf der Windows-Maschine (`BL-387`, `BL-636`).

### S108: Der Nachweis unter Windows

`BL-735` bis `BL-738`, alle im Archiv; gebaut auf der Windows-Maschine. 74 Punkte lagen in
[`windows-nachweis.md`](windows-nachweis.md), der älteste aus Welle S1. Was davon belegt ist, steht dort je Punkt.

**Das Ergebnis**, am 2026-12-29 am Stand `689c9d4`, nach Welle S116: 65 von 74 Punkten sind belegt. Am 2026-12-30
kam Cline selbst dazu, vom Owner von Hand geprüft: 66.

| Was | Ergebnis |
|---|---|
| Kit-Suite, beide Bahnen | 3195 grün, 63 übersprungen, einer rot (`BL-746`), jetzt grün, 27 min |
| Suite der Werkbank mit Git Bash | 5985 grün, 837 übersprungen, zwei rot unter Last (`BL-745`), jetzt grün, 13 min |
| Suite der Werkbank ohne | 5842 grün, 981 übersprungen, einer rot unter Last (`BL-745`), jetzt grün, 6 min |
| `kit-test.ps1` | acht von neun Schritten grün, 48 min; in 6d waren drei neue Tests aus S116 rot. Nach dem Fix lief eine ganze Einrichtung mit Selbsttest grün, 8 min |
| Von Hand | Einrichtung und Update in jeder Sprache, beide Bahnen umgestellt, Briefing, Kit-Stand, `team-init` |
| Mit dem echten Modell | zwei Kaskaden, Geburtstage in PowerShell und Notizen in Bash; der Bau der Notizen noch einmal für Strg+C; zwei Frank-Fixe |
| Offen | Ein Sweep mit der echten CLI; Node und PHP (vier Punkte) auf einer anderen Windows-Maschine. Flutter und `ruff` (drei Punkte) sind zurückgestellt |

**Rot war unterwegs** ein Fall in `kit-test.ps1` am Stand `1aebd0f`, eine Buchung unter Last, und von Hand der zweite
Start nach Strg+C. Beides ist mit `BL-744` behoben. Ein Test zum Howto hielt noch fest, dass das local kit unter Windows
nicht fertig ist; er ist angepasst.

**Die großen Läufe** fuhren am Stand `e457d87`, alle zugleich, und das war zu viel: Sie dauerten doppelt so lange, und
drei Tests mit einer Frist fielen. Allein sind sie grün, und seit `BL-745` hängen sie nicht mehr an der Auslastung. Die
Minuten in der Tabelle gelten für einen Lauf, der allein läuft. Vier weitere waren zu Recht rot: Den Skripten in
PowerShell aus S109, S110 und S114 fehlte die Kopfzeile mit ihrer Bahn (`BL-746`), und drei neue Tests aus S116 suchten
im installierten Projekt die Ablage des Kits. Am Stand `689c9d4` ist beides behoben und noch einmal gefahren.

**Was sich zeigte.** In PowerShell selbst, dem Teil, den die Linux-Maschine blind schreibt, war kein Fehler: Die
Suite des Kits war bis auf neun Annahmen ihrer eigenen Tests grün. Die Funde lagen in Python, im local kit, das
unter Windows noch nie jemand geprüft hatte.

**Fallen für Tests**, die auch unter Windows laufen sollen; gesammelt stehen sie in `windows-nachweis.md` unter
**Nach dem Lauf**: ein Rohr fasst dort 4096 Byte, `text=True` macht aus `\n` beim Tippen `\r\n`, Git Bash nennt
Ordner `/c/…` und löst ein `*` im Argument selbst auf, und `write_text` schreibt CRLF.

**Bewusst so.** Die Bahn bash behält `python3` in `aushaertung.py` und `frankfix.zeile`: Diese Zeilen gibt es nur
unter Linux. Auf der Maschine fehlen Node, PHP, Flutter, `ruff` und `shellcheck`, und das bleibt so (Entscheid des
Owners, 2026-12-29): Dort zählt zunächst nur PowerShell. Node und PHP kommen auf einer anderen Windows-Maschine dran.

### S109: Die Probe für PowerShell

`BL-387`, der erste Schritt; der Rest kam mit S110 bis S115. Wie vor jeder Sprache (`BL-394`)
zeigt erst eine Probe, ob das lokale Modell sie trägt. Zwölf Aufgaben liegen unter `geteilt/werkbank/proben/pwsh/`:
Rechnen, Text, eine Klasse, JSON, die Pipeline, ein Programm mit Argumenten und Exit-Code, einen Test schreiben, einen
Fehler beheben, und vier aus dem Gebiet, in dem PowerShell zum ersten Mal im Ernst fährt (`BL-636`): eine
Wahrheitstabelle, ein Ausdruck mit Klammern, ein Lösungsweg, Übungsaufgaben. Geprüft wird mit Prüfskripten in PowerShell,
ohne Pester und ohne Module aus der Galerie; der Test, den das Modell schreibt, ist pytest und ruft `pwsh`.

Zwei Läufe am 2026-12-29 mit `lokal/qwen3.8-27b-gsq-rco-72k` (Denkstufe medium), ohne Karten, rund 128 Token je Sekunde:

| Aufgabe | Ergebnis | Versuche | Sekunden | Token (Denken) |
|---|---|---|---|---|
| 01-rechnen | gelöst | 1 | 40 | 3891 (3322) |
| 02-text | gelöst | 1 | 15 | 1929 (1563) |
| 03-konto | gelöst | 2 | 26 | 3200 (2265) |
| 04-wahrheitstabelle | gelöst | 1 | 27 | 3399 (2861) |
| 05-einstellungen | nicht gelöst | 3 | 164 | 19143 (17292) |
| 06-pipeline | gelöst | 3 | 86 | 10286 (8673) |
| 07-programm | nicht gelöst | 3 | 208 | 23032 (20803) |
| 08-ausdruck | gelöst | 1 | 98 | 12119 (10369) |
| 09-test-schreiben | gelöst | 1 | 20 | 1419 (1078) |
| 10-fehler-beheben | gelöst | 1 | 12 | 1428 (1169) |
| 11-loesungsweg | gelöst | 1 | 83 | 10373 (8507) |
| 12-aufgaben | gelöst | 1 | 87 | 9931 (8733) |

Zehn von zwölf, acht im ersten Versuch, 866 s am Modell. Die vier schweren liefen danach noch einmal, mit Mitschrift:
`06` und `03` lösten, `05` im zweiten Versuch, `07` wieder nicht. **Die Sprache trägt.** Der Aufbau des Codes stimmte
jedes Mal, auch bei den Ausdrücken mit Klammern; gescheitert ist es immer an einer einzelnen Zeile, und jede davon kann
die Werkbank vorschreiben oder vor dem Lauf finden:

- Der Satz, der einen Start vom Laden unterscheidet, war in `07` viermal falsch (`$MyInvocation.CommandName`, `.Line`).
  Die Vorgabe nennt ihn darum wörtlich.
- Schalter, die es nicht gibt oder die nicht zusammen gehen (`Split-Path -LiteralPath … -Parent`), und erfundene
  Eigenschaften (`[Console]::ErrorEncoding`). Das findet ein Prüfer, ohne etwas auszuführen.
- Typografische Anführungszeichen beenden in PowerShell einen Text: `"„$name“"` ist ein Fehler.
- Eine Liste mit einem Eintrag kommt aus einer Funktion als einzelner Wert zurück.

**Dabei gefunden:** Die roten Ausgaben, die das Modell für den nächsten Versuch liest, bestanden zu einem Drittel aus
Farbbefehlen für das Terminal. Seitdem läuft eine Prüfung in PowerShell mit `NO_COLOR` (`probe.STILL`).

### S110 bis S114: Das Kit lernt PowerShell

`BL-387`, im Archiv. Gebaut am 2026-12-29 auf der Windows-Maschine, in der Reihenfolge von JavaScript, PHP und Flutter;
die erste Kaskade mit dem echten Modell steht unter S115.

| Welle | Was dazukam |
|---|---|
| S110 | `pwshteile.py` zerlegt eine Datei in ihre Teile und setzt sie wieder zusammen; `pwshguete.py` mit `pwsh/pwshpruefer.ps1` prüft 23 Regeln am Syntaxbaum, ohne etwas auszuführen; `pwsh/pwshbruecke.py` und `.ps1` lassen pytest Funktionen, Menüs und ganze Programme aufrufen; dazu der Stack `pwsh` und die Texte der Rollen |
| S111 | Planer, Aushärtung, Bau, Selbstprüfung, Aufrufe über Dateien hinweg, Diagramm, Handabnahme und Interview |
| S112 | zwölf Karten unter `wissen/pwsh/`; ihre Beispiele ergeben zusammen ein Programm, ein Fahrtenbuch |
| S113 | die Installer: Frage 2 kennt `powershell`, und ein Projekt bekommt die Brücke |
| S114 | der Berater unter Windows: Er fährt die Läufe selbst, und Cline startet ihn wieder |

**So baut das Kit in PowerShell.** Das Produkt ist ein Programm im Terminal, `src/<name>.ps1`, dazu `src/logik/`,
`src/daten/` und `src/oberflaeche/`. Eine Stufe ersetzt wie überall ganze Funktionen; das Programm selbst schreibt sie
als Ganzes, mit dem Wächter `if ($MyInvocation.InvocationName -ne '.')`, an dem das Modell in der Probe viermal
scheiterte. Klassen und `enum` versteht die Werkbank, die Karten schlagen sie aber nicht vor: Eine geänderte Klasse
sieht erst ein neuer Prozess. Nicht vorgesehen sind Fenster (WinForms, WPF), Module aus dem Netz, Pester und
PSScriptAnalyzer; der kennt die Fehler aus der Probe nicht und käme aus dem Netz.

**Die Karten sagen nur, was stimmt.** Jede Aussage über PowerShell fährt ein Test in PowerShell nach. Sechs Sätze, die
jeder für wahr hält, waren beim ersten Schreiben falsch, etwa dass eine leere Liste hinter einem Rohr eine leere Datei
schreibt: Die alte bleibt stehen.

**Der Berater unter Windows.** tmux gibt es dort nicht. Der Berater merkt sich darum die Shell, in der er läuft, mit
Nummer und Startzeit (`konsole <pid> <Beginn>`), und der Hook tippt seinen Befehl in deren Konsole (`konsole.py`,
`AttachConsole` und `WriteConsoleInputW`). Das geht mit PowerShell 7, Windows PowerShell, `cmd` und Git Bash. Nach einem
Neustart von VSCodium ist die Shell weg, und der Mensch startet ihn einmal selbst. Geraten wird nie: Läuft in der Shell
gerade etwas, oder gehört die Nummer inzwischen einem anderen Prozess, hält der Hook die Nachricht an.

Was Cline 4.1.30 unter Windows tut, steht nur in seinem Code: Es ruft `.clinerules/hooks/<Ereignis>.ps1`, zuerst mit
PowerShell 7, gibt die Daten auf die Standardeingabe und wartet 30 Sekunden auf eine Antwort als JSON. Der Installer
legt darum drei `.ps1` neben die drei Hooks für Linux (`pwsh/cline_hook.ps1`); sie rufen dasselbe `cline_hook.py`.

**In welcher Shell er tippt.** Cline nimmt für die Befehle des Beraters unter Windows die Shell, die VS Code als Vorgabe
hat, sonst PowerShell 7, sonst Windows PowerShell. In PowerShell 7 geht `&&`; `grep`, `sed`, `head` und `/tmp` gibt es
dort nicht, und der Leittext schrieb ihm fünfmal `grep` vor. Er sucht jetzt auf beiden Systemen mit `git grep`, und ein
Test fährt diese Zeilen in Bash und in PowerShell. Wo er etwas ausprobiert und wie eine Zeile ihren Exit zeigt, setzt
der Installer je Bahn ein (`{{TEMP}}`, `{{ENDE}}`).

**Was die abgeschalteten Tests fanden.** Neun Testdateien des Beraters übersprangen Windows. Wieder eingeschaltet,
zeigten sie, dass der Hinweis an den Berater nie die Meldung aus dem Terminal trug: Jede Zeile endet dort mit einem
Wagenrücklauf, und genommen wurde nur, was nach dem letzten steht. Nach Strg+C endet `pwsh -Command` mit 1 statt 130;
der Berater zählt darum selbst mit.

**Mit ihnen behoben:** `BL-739` und `BL-740`, beide im Archiv; beide fielen beim Nachweis unter Windows auf.

**Nachweis:** Suite der Werkbank unter Windows mit Git Bash 5897 grün, 837 übersprungen (vor allem Node, PHP, Flutter
und Dart fehlen dort), in 13 Minuten; ohne Git Bash 5749 grün, danach fünf angepasst, die den alten Stand festhielten,
in 6 Minuten. Die Tests rund um beide Installer 250 grün. Der ganze Selbsttest und die Kaskaden mit dem echten
Modell stehen bei S108 und S115.

### S115: Was die erste Kaskade in PowerShell zeigte

`BL-741`, im Archiv. Gleich nach S114 baute das lokale Modell in einem frisch eingerichteten Projekt unter Windows ein
Programm, das sich Geburtstage merkt und den nächsten nennt. Der Berater führte das Gespräch und fuhr jeden Lauf selbst.

| | Kaskade 1, 2026-12-29 |
|---|---|
| Vom ersten Satz bis zur Handabnahme | 47 min, davon 38 min Läufe des Modells |
| Auftrag | eintragen, auflisten, den nächsten Geburtstag mit Alter zeigen, löschen; bleibt gespeichert |
| Plan | 15 min, 4 Stufen, jeder Schritt im ersten Versuch, Exit 0 |
| Bau | 2 min 46 s, jede Stufe im ersten Versuch |
| Harry und Marv | 17 min 25 s, zwei echte Fehler; einen dritten verwarf die Gegenprobe zu Unrecht (Punkt 1), ein vierter war falsch und fiel weg, weil kein Test ihn zeigen konnte |
| Frank | 1 min 38 s, beide im ersten Versuch |
| Tests am Ende | 28, alle grün |
| Strom | 0,28 kWh |

**Was danach am Kit besser ist.** Der Bau selbst hielt an keiner Stelle. Beim Lesen des Codes und beim Ausprobieren
fiel auf:

1. **Die Gegenprobe verwarf vier richtige Meldungen.** Zwei galten dem Absturz bei einem Geburtstag am 29. Februar: Der
   Start des Programms fange den Fehler und zeige eine Meldung. So einen letzten Fänger hat in PowerShell jedes
   Programm, denn die Karte schreibt ihn vor. Jetzt steht in der Frage, was abgefangen heißt: Der Mensch kann danach
   weiterarbeiten. Die zwei anderen galten dem Löschen, das schon bei `j` geschah: Der Auftrag lege nicht fest, dass nur
   „ja“ zählt. Er tat es, aber die Gegenprobe bekam aus ihm nur die Sätze mit einem Dateinamen, und was ein Menüpunkt
   tut, stand in einem ohne. Den bekommt sie jetzt auch. **Gemessen** an denselben vier Meldungen, je viermal: vorher
   ließ sie 7 von 16 durch, jetzt 16 von 16; drei falsche weist sie weiter ab, 12 von 12 Mal. Beides gilt für jede Sprache.
2. **„Heute“ trug die Uhrzeit.** Karte und Vorgabe schrieben `$Heute = (Get-Date)`; wer heute Geburtstag hat, war damit
   schon vorbei. Harry fand es. Jetzt steht dort `(Get-Date).Date`, und eine Regel im Bau findet das andere (`PWSH24`).
3. **Die Fragen hießen `Name::`.** Der Auftrag verlangt „Name:“, der Abgleich im Plan verlangte dieselben Zeichen im
   Code, und `Read-Host` setzt den Doppelpunkt noch einmal. Der Abgleich liest eine Frage jetzt so, wie der Mensch sie
   sieht, und eine Regel findet den doppelten (`PWSH25`).
4. **Die Brücke kannte kein Datum.** In einem Objekt kam `date(2026, 12, 24)` nicht an, und ein Text, der wie ein
   Zeitpunkt aussieht, kam als Datum in amerikanischer Schreibweise an. Beides geht jetzt.
5. **Der Berater nannte Funktionen `alterBerechnen` und `laden`** und legte die Daten unter `src/daten/` ab. Der Index der
   Karten, den er für die Schnittstelle liest, sagt jetzt, wie sie heißen; sein Leittext sagt für jede Sprache, dass
   Daten in den Ordner des Menschen gehören. Und ein Platzhalter nennt den Wert: Aus „am {TT.MM.JJJJ}“ wurde der Tag
   der Geburt statt des nächsten Geburtstags.
6. **Harry und die Gegenprobe glaubten, eine leere Liste lande als `null` in der Datei.** Es steht jetzt bei den Sätzen,
   die beide zur Sprache bekommen; ein Test fährt ihn in PowerShell nach.
7. **Eine Probe von einer Zeile kostete den Berater fünf Anläufe.** Er sollte eine Vermutung selbst ausprobieren und
   schrieb `pwsh -Command "…$r…"`; in Anführungszeichen setzt sein eigenes Terminal `$r` ein, bevor `pwsh` es liest. Wo
   das Kit ihn etwas ausprobieren lässt, steht in PowerShell jetzt der Aufruf dabei.
8. **Eine Antwort zählte nicht, und niemand sagte ihm, warum.** Er hatte sie samt ihrer Überschrift ersetzt. `fakten.py`
   nennt jetzt die fehlende Überschrift und die Stelle für den Editor.
9. **Das Kit nannte `codium`, wo es nur VS Code gibt.** Es nennt jetzt den Editor der Maschine. Nur der Schluss des
   Installers sagt weiter `codium`; das Howto übersetzt es in seiner Tabelle.
10. **Der Installer zeigte am Ende seiner Tests ein kaputtes Zeichen** und nannte einen Schalter, den es unter Windows
    nicht gibt.

**Nur gesehen, nicht geändert.** Der Berater schrieb „geburtsstage“ und „(ja/nee)“ in den Auftrag, und so heißen jetzt
die Dateien; das Menü ist eine lange Funktion statt einer je Punkt. Beides stört im Gebrauch nicht.

**Nebenbei eingeplant.** Der Owner, während der letzten Läufe: „Hinten dran ins Feldprojekt Backlog bitte die Godot
Engine einplanen, Thema noch nicht fest.“ Eingetragen als `BL-742`, hinter dem Kit selbst (`BL-688`).

### S116: Was der zweite Lauf zeigte, und Strg+C unter Windows

`BL-743` und `BL-744`, im Archiv. Beim Windows-Nachweis baute das lokale Modell ein zweites Programm, Notizen in Bash
unter Windows, und behob im Geburtstagsprogramm aus S115, was ein Mensch meldet. Dazu Strg+C mitten im Lauf.

| | Notizen in Bash | Frank-Fix im Geburtstagsprogramm |
|---|---|---|
| Plan | 6 min, 5 Stufen, jede im ersten Versuch | keiner |
| Bau | 5 Stufen, jede im ersten Versuch | zwei Meldungen des Menschen, eine gleich behoben, die andere siehe Punkt 5 |
| Harry und Marv | ein echter Fehler, Frank behob ihn im ersten Versuch | keine |

**Was danach am Kit besser ist.**

1. **Der Auftrag nannte `NOTIZ_DATEN`, das Skript las `S54_NOTIZ_DATEN`.** Die Vorgabe verlangt das Präfix des Projekts,
   und die Tests setzten den falschen Namen gleich mit. Jetzt gilt der Name aus dem Auftrag, in der Vorgabe, bei den
   Karten und zuletzt im Plan selbst: Er tauscht Präfix und Name gegen den Namen, in jeder Sprache.
2. **Der Berater startete ein Menü und hing fünf Minuten daran.** Clines Terminal beantwortet keine Frage, es wartet bis
   zur Frist. Der Leittext nimmt solche Programme jetzt aus.
3. **Er zweifelte an der Meldung des Menschen**, weil er ihren Text nicht im Code fand. Jetzt steht dort: Findest du es
   nicht, gilt, was er gesehen hat.
4. **Das Update nannte die Brücke unter `tests/` als Test, der an ihr hängt.** Sie nennt sich selbst; das zählt nicht mehr.
5. **Der Mensch meldete ein falsches Datum, und der Berater riet, die Meldung zu schließen.** Axels erste Antwort war
   richtig: Ein alter Test verlangte das falsche Datum. Das Kit wies sie ab, denn der Test prüft den Satz „Nächster
   Geburtstag: {name} wird {alter} am {TT.MM.JJJJ}.“ aus dem Auftrag. Welches Datum, lässt der Satz aber offen. Jetzt darf
   ein Fund des Menschen den Test an so einer Stelle ändern; der Text um den Wert herum muss danach weiter geprüft sein.
   Axel und der Berater lesen außerdem, dass der Mensch den Fund selbst meldete. **Gemessen** an diesem Fall: vorher
   dreimal von dreimal „Fund“, jetzt fünfmal von fünfmal der richtige Test, in 22 bis 36 statt 68 bis 77 Sekunden. Der
   Frank-Fix danach gelang im ersten Versuch.
6. **Nach Strg+C ging es unter Windows nicht weiter.** `programmstufe.py` startet das Programm in eigener Prozessgruppe;
   dort kommt Strg+C nicht an, nur Strg+Untbr. Davon endet Python sofort, ohne `KeyboardInterrupt`, und der Abnahmetest
   der Stufe blieb liegen. `werkbank.py` nimmt das Signal jetzt wie Strg+C.
7. **Traf Strg+C den Lauf nach dem Commit, aber vor der Quittung, stand die Kaskade**, auf jedem System. Das ist nicht
   selten: Eine Stufe dauert mit einem schnellen Modell zwanzig Sekunden, davon eine nach dem Commit; in sechs
   Versuchen traf es zweimal zu. Der Berater fuhr denselben Befehl zweimal vergeblich und suchte dann in `TEAM.md`. Jetzt holt
   `programmstufe.py` die Quittung nach.
8. **Eine von zwei Buchungen scheiterte einmal mit „Access is denied“**, im großen Selbsttest. Unter Windows lässt sich
   eine Datei nicht ersetzen, solange sie jemand offen hat, und sei es der Virenscanner. Gemessen: Liest ein anderes
   Programm ständig mit, scheitern 814 von 1500 Versuchen, und keiner brauchte mehr als 32 Millisekunden Geduld.
   Kassenbuch und Logs warten jetzt.

**Nur gesehen.** Nach Strg+C fragt Windows im Terminal `Terminate batch job (Y/N)?`, auf Deutsch „Batchvorgang abbrechen
(J/N)?“. Die Frage kommt von den `.cmd`-Dateien und lässt sich nicht abstellen; der Berater sagt sie jetzt beim Start an,
und sie steht im Howto. Wer ein Werkzeug des Kits unter Windows in eigener Prozessgruppe startet, hält es mit
`CTRL_BREAK_EVENT` an, nie mit `CTRL_C_EVENT`.

**Nebenbei eingeplant.** Der Owner am Abend, nach dem Push: „Wenn wir alles fertig haben, muss die Doku aktuell
gemacht werden, und alle Feldprojekte beschreiben (anonym) auch die im Enterprise Umfeld, wir sprechen noch
darüber, ins Backlog damit.“ Eingetragen als `BL-747`, nach allem anderen.
Dann, auf die Frage, ob Flutter auch Programme für den Desktop baut: „Ins Backlog ganz am Ende, zunächst nur
Linux.“ Eingetragen als `BL-748`, nach allen Feldern und vor der Doku.

### S117: Was der erste Lauf des Feldprojekts in PowerShell zeigte

`BL-749` bis `BL-753`, im Archiv. Die erste Kaskade lief ohne Hilfe durch, vom ersten Satz bis zur Handabnahme. Im
Programm blieben zwei Fehler, und die Analyse danach zeigte, warum das Kit sie nicht sah. Alles am Kit, nichts im
Projekt; dorthin kommt es erst mit einem Update, auf das Wort des Owners.

**Was danach am Kit besser ist.**

1. **Eine Eingabe beendete das Programm.** Die Karte zeigte ein `catch` um die eine Frage, nicht um das, was die Logik
   danach ablehnt. Jetzt steht um das ganze `switch` ein `try`, in Karte und Vorgabe, und `PWSH26` findet ein Menü ohne
   es. Die Regel folgt dem Fehler durch die Funktionen des Projekts, bis ihn jemand fängt.
2. **Harry hatte genau das gefunden, und die Gegenprobe verwarf es.** Von der Datei mit dem `throw` stand dort nur „hier
   zu lang“. Jetzt stehen die Funktionen einzeln da. **Gemessen** mit dem Modell des Feldes, je viermal: der echte Fund
   vorher 0, jetzt 3 von 4; zwei falsche Funde aus demselben Lauf 8 von 8 verworfen, einer davon war im Feld
   durchgegangen. Ohne die schärferen Regeln, nur mit den Funktionen, war es 1 von 4.
3. **Vier Versuche von Frank scheiterten am Test, nicht am Fix.** Er suchte die Farbe Rot als Steuerzeichen; die Brücke
   gibt keine aus. Sie sagt jetzt mit `lauf.rot`, was rot dasteht.
4. **Ein Test brauchte 21 Sekunden**, und alle Tests zusammen seitdem 24 statt 3. Ein roter Test über zehn Sekunden
   geht jetzt einmal zurück.
5. **Ein Schritt der Handabnahme versprach das Gegenteil von dem, was richtig ist.** Der Berater hatte im Kopf
   gerechnet. In PowerShell spielt `werkbank.py handabnahme` die Schritte jetzt in einer Kopie durch (`handprobe.py`),
   über die Brücke, in ein bis zwei Sekunden; an den Schritten aus dem Feld meldet es genau den falschen. Dafür stehen
   sie in fester Form da: Du tippst, Du siehst. Startet das Programm andere, geht es ins Netz oder nennt es feste Pfade,
   lässt das Kit es und sagt es.
6. **Der Fix, den der Mensch vorher wollte, kam laut `stand` erst nach der Handabnahme.** Jetzt kommt er vor ihr.
7. **Eine Funktion hielt den Auftrag ein und enttäuschte doch**, denn ihr Ergebnis hatte der Mensch vor dem Bau nie
   gesehen. Der Leittext verlangt jetzt zu jeder Rechnung ein Beispiel, das er vorher sieht.

**Nur gesehen.** Einmal stand im Text des Beraters ein Wort in chinesischen Zeichen. `strom` nennt die kWh des ganzen
Rechners neben den Cent der Karte. In einer Tabelle standen Kopf und Trennzeile nicht genau übereinander.

### S118: Der Leitfaden zum Ausprobieren, und erst Frank

`BL-754` bis `BL-760`, im Archiv. Zwei Fragen des Owners am 2026-12-30, während die zweite Kaskade des Feldprojekts
lief, beide wörtlich im Archiv, und danach die Analyse dieser Kaskade (Punkte 4 bis 7).

1. **Der Leitfaden.** Die Schritte einer Handabnahme gab es, nur fand er sie nicht: im Chat in einer Nachricht mit 33
   Zeilen, und in einer Datei, deren Namen ihm niemand sagte. Jetzt schreibt das Kit `notizen/leitfaden.md`, öffnet
   ihn mit `code -r` (oder `codium -r`) im Fenster des Projekts und gibt dem Berater die Nachricht fertig vor. Einen
   Pfad, der allein in Backticks steht, macht Cline 4.1.30 anklickbar; das steht so in seinem Code und jetzt auch als
   Regel im Briefing. `WERKBANK_EDITOR` nennt einen anderen Editor, `aus` öffnet nichts; so laufen die Tests.
2. **Erst Frank.** Er meldete einen Fehler und bekam Kaskade 2 vorgeschlagen. Die Regel im Briefing war richtig, aber
   `stand` nannte als Nächstes nur die Kaskade, und ein kleines Modell folgt dem letzten Befehl, nicht der Regel
   davor. Darum steht die Frage jetzt dort, wo er abbiegt.
3. **Das Diagramm unter Windows** galt nach einer zweiten Handabnahme als geändert; aufgefallen bei der Probe.
4. **Exit 46 war kein Fund.** So endet jede gebaute Sequenz, weil der Abschluss danach Fragen hat. Der Hinweis nach dem
   Lauf sagte es, die Erinnerung an jeder weiteren Anfrage nur die Zahl; der Berater suchte ein Dutzend Aufrufe lang.
5. **Elf Suchen konnten nichts finden.** `git grep` ohne `-E` sucht den senkrechten Strich als Zeichen. Nach so einem
   Aufruf steht jetzt in der nächsten Anfrage, woran es lag.
6. **„LM Studio läuft dabei an“** stand in Schritt 1 eines Programms, das damit nichts zu tun hat. Der Absatz kommt nur
   noch, wenn der Produktivcode LM Studio nennt.
7. **Eine Meldung mit „zwölf“ statt 12.** Die Vorgabe „Zahlen bis zwölf als Wort“ nimmt Zitate jetzt aus.

**Im Feld belegt, aus S117.** In Kaskade 2 spielte das Kit die Schritte der Handabnahme vorher durch und fand einen,
dem eine Eingabe fehlte. Der Berater richtete ihn, bevor der Mensch ihn sah.

**Nur gesehen.** Der Berater nannte eine rote Meldung weiß, obwohl er den Code gelesen hatte, und schreibt „ich
committet“. Beides ist das Modell; eine Prüfung dafür gibt es nicht.

**Noch nicht getan.** Das Team mit Claude Code legt eine Handabnahme weiter als Block im Chat vor; es ändert sich nur
auf Anweisung des Owners.

### Das Feldprojekt in PowerShell ist abgeschlossen (2026-12-30)

Der Owner, wörtlich: „Ich habe jetzt K2 einfach blind abgenommen, Projekt analysieren, noch fehlende Erkenntnisse ins
Teamkit zurückspielen, abschließen und dann löschen, wir sind fertig mit Windows, weiter mit Linux.“ `BL-636` ist damit
im Archiv. Das Projekt hatte 44 Commits, keine Ablage im Netz und nichts außerhalb seines Ordners.

| | Kaskade 1 | Kaskade 2 |
|---|---|---|
| Auftrag | ein Programm mit Menü im Terminal | eine Meldung beendet es nicht mehr |
| Plan | 15 min, 6 Stufen, drei Antworten des Modells abgelehnt | 4 min, 1 Stufe |
| Bau | 2 min, jede Stufe im ersten Versuch | 87 s, im ersten Versuch |
| Harry und Marv | 22 min; ein echter Fund ging verloren (`BL-750`), der Mensch fand ihn später | 4 min, ein echter Fund, Frank behob ihn im ersten Versuch |
| Ende | Handabnahme A, danach ein Frank-Fix über Axel | Handabnahme A, ohne auszuprobieren |
| Strom | 0,37 kWh | 0,073 kWh |

Mit den Gesprächen waren es 84 Minuten auf der Karte, 0,57 kWh, rund 20 Cent. Die zweite Kaskade lief schon mit S117
und brauchte vom ersten Satz bis zur Handabnahme 23 Minuten.

**Was belegt ist.** Das local kit plant, baut, prüft und behebt unter Windows in PowerShell, ohne Hilfe. Weil der Owner
Kaskade 2 nicht ausprobierte, bediente Claude das Programm in einer Kopie: 22 Eingabefolgen, darunter sehr
lange, leere und falsche. Keine beendete es. Offen ist, was nur ein Mensch belegt: ob ihm der Leitfaden aus S118 hilft.
Das zeigt die nächste Handabnahme, in jeder Sprache.

### S119: Der Nachweis auf Linux

`BL-761` und `BL-762`, im Archiv. S108 bis S118 sind unter Windows gebaut und dort geprüft. Am 2026-12-30 liefen sie zum
ersten Mal auf der Linux-Maschine: beide Suiten, `kit-test.sh`, dazu der Leitfaden einmal von Hand.

1. **Elf Tests waren rot, am Programm lag keiner** (`BL-761`). Zehn gehören zur Probe für Dart: S109 hatte eine Liste
   nach der Endung der Datei aufgeteilt, eine Stelle im Test nahm sie noch als Ganzes. Damit wäre auch der Selbsttest
   jeder neuen Einrichtung in Flutter rot gewesen. Der elfte prüft einen Satz im Howto, den S114 verlängert hatte. Unter
   Windows setzen sich alle elf aus, weil dort Flutter und tmux fehlen. Groß und klein in Dateinamen, Rechte und
   Zeilenenden waren in Ordnung.
2. **Der Leitfaden geht auf**, aus Cline, aus dem Terminal in VSCodium und aus tmux, nach rund einer Sekunde (VSCodium
   1.143). Nachgesehen ist es am Titel des Fensters (`codium --status`), nicht am Exit.
3. **Der Exit sagt es nämlich nicht** (`BL-762`): Ohne Bildschirm, etwa über ssh, endet `codium -r` mit 0 und öffnet
   nichts. Das Kit hielt den Leitfaden dann für offen. Jetzt sieht es vorher nach, ob es einen Bildschirm gibt, und
   nennt sonst den Befehl zum Öffnen.

**Nachweis** am 2026-12-30, Linux ohne `pwsh`: Kit-Suite 2750 grün, 509 übersprungen; Suite der Werkbank 6641 grün, 333
übersprungen, beides fast nur, weil `pwsh` fehlt; `kit-test.sh`: alle elf Schritte grün. Er lief zum ersten Mal in drei
Teilen zugleich (Schritte 1 bis 7 ohne 5d, 5d allein, 8 bis 11) und brauchte so gut sechs statt rund zehn Minuten.
Ungeprüft bleibt hier wie immer der Gleichstand der beiden Installer. Ein lokales Modell lief nicht.

### S120: Das alte Projekt unter `legacy/`

`BL-763` und `BL-764`, im Archiv. Die Website des Owners ist das erste Projekt des local kit, das nicht bei null anfängt.
Seine Entscheide am 2026-12-30, wörtlich und in der Reihenfolge des Gesprächs:

- „Website soll kleiner werden, Mobile First Prinzip, ich denke an One page Scroll Top to Bottom. Das Local Teamkit soll
  auch ein eigenes Design vorschlagen, Farbschema etc.“ Gebaut wird sie mit dem local kit.
- „Wir brauchen das alte Projekt in einem Legacyunterordner des Neuen Projekts. Die Passwörter sind egal, Datenbank kommt
  weg.“
- „Das ist natürlich ein strukturelles Problem. Wir müssen wohl dafür sorgen, Output generiert vom Teamkit vom
  Teamkitprojekt selbst zu trennen, bzw. eine Kopie davon zu erstellen. ODER wir bauen einen Mechanismus der automatisch
  legacy output extrahiert.“ Auf die Wahl danach: „Ganz klar A.“, der Mechanismus.
- „Pläne bspw. des alten Teams wären auch nützlich für den legacy output.“, „Vor allem Backlogs.“
- „Wenn das alles komplett lokal läuft dann ja.“

| Das alte Projekt | Dateien |
|---|---|
| ganz | 172 |
| das Produkt | 22 |
| Backlog, Pläne und Doku | 58 |
| Skripte, Rollen, Tests und Protokolle des alten Teams, bleiben draußen | 92 |

**Was gebaut ist:** `legacy.py` in der Werkbank. `legacy holen` schneidet das alte Projekt auf und holt Produkt und
Wissen; `legacy` liest daraus vor, je Aufruf höchstens rund 6000 Zeichen. Der alte Backlog hat 59 Einträge; im Überblick
steht je einer in einer Zeile, das Offene zuerst. In Kopien für Proben fehlt `legacy/`, also hängt kein Test daran. Der
Leittext des Beraters war voll (270 Zeilen, 8000 Token): Für die zwei neuen Zeilen sind andere Sätze kürzer gefasst,
keine Regel fiel weg.

**Komplett lokal** heißt hier: Der Befehl braucht kein Modell und kein Netz; ein Test sperrt jede Verbindung und lässt
außer git kein Programm zu. Gelesen wird das alte Projekt vom Berater, mit dem lokalen Modell. Geprüft ist der Befehl an
einer erfundenen Bäckerei; am echten Projekt sah Claude dabei nur Zahlen, Dateinamen und den Stand der alten Einträge.

**Nachweis** am 2026-12-30, Linux ohne `pwsh`: Kit-Suite 2750 grün, 509 übersprungen; Suite der Werkbank 6660 grün, 333
übersprungen, beides fast nur, weil `pwsh` fehlt; `kit-test.sh`: alle elf Schritte grün. Vier absichtlich eingebaute
Fehler, einer davon ein Zugriff aufs Netz, fanden die neuen Tests. In einem Projekt mit frisch installiertem Kit kommt der
Befehl an, und `stand` nennt das alte Projekt. Unter Windows lief S120 noch nicht. Ein lokales Modell lief nicht: Ob der
Berater sich in `legacy/` zurechtfindet, zeigt das Feld.

### `Feld Q`: die Website, Kaskaden 1 bis 4 (`BL-624`)

Der Owner legte das Projekt an, installierte das Kit und ließ den Berater das alte holen, alles am 2026-12-30 kurz vor
Mitternacht. So hatte er es verlangt: „Projektinhalte selbst sollen mit dem Berater geübt werden, du machst hier nur die
Auswertung und Anpassung wie gehabt.“ Am 2026-12-31 baute er mit ihm vier Kaskaden, dann: „Wir sind jetzt bereits mit K4
durch, du darfst nun analysieren, es ist alles angehalten.“ Im Projekt las Claude nur; geändert ist dort nichts, das
Update kommt erst nach seiner Freigabe.

| Kaskade | Plan | Ende | Strom |
|---|---|---|---|
| 1, das Gerüst der Seite | vier Läufe: 272, 368, 241 und 299 s | Handabnahme A um 12:41 | 0,17 kWh |
| 2, hell und dunkel mit Knopf | 688 s | „A mit einschränkungen“, danach ein Frank-Fix in vier Minuten | 0,14 kWh |
| 3, die Leiste oben auf dem Handy | erst an der Sperre gescheitert, dann 496 s | A um 17:02 | 0,09 kWh |
| 4, ein neuer Abschnitt | 141 s, im ersten Versuch | A um 17:28 | 0,03 kWh |

**Was gut ging.** Das alte Projekt holte der Berater selbst und fand sich darin zurecht (`BL-763`); erfunden hat er nichts
(`BL-764`). Zehn der elf Stufen waren im ersten Versuch grün, der Frank-Fix saß, und Kaskade 4 lief ohne einen Halt durch.

**Was das Kit falsch machte**, je mit Fix in S121 (unten): Kaskade 1 brauchte vier Pläne, weil es an Links und an einem
Text anhielt, den der Auftrag gerade ausschloss; das Modell erfand Texte, die nur im alten Projekt stehen; in Kaskade 2
und 3 suchte der Testschreiber zusammen siebeneinhalb Minuten einen Fehler, der in der Brücke lag; in Kaskade 3 bat der
Berater den Owner, ihn zu beenden und einen Befehl abzutippen; und jede Antwort schrieb er mit dem Editor, der zehnmal
danebengriff.

**Was niemand sah** (`BL-777`): Am PC hat die Seite kein Menü. Ab 768 Pixeln blendet die breite Ansicht den Knopf aus und
will die Links zeigen, das Skript hat das Menü aber auf `hidden` gesetzt, und dagegen kommt die breite Ansicht nicht an.
Die Regel dafür stammt aus dem Wissen des Kits. 94 Tests, Harry, Marv, die Probe der Seite und zwei Handabnahmen gingen
daran vorbei; der Leitfaden zu Kaskade 4 versprach die Links sogar. Gesehen hat es erst Firefox ohne Fenster. Dort zeigt
sich auch, dass „Zum Inhalt springen“ unter der festen Leiste liegt.

**Der Absturz des PCs** um 16:45, den der Owner erwähnte: Das Protokoll endet um 16:45:18, der nächste Start war um
16:56:58. Das Kit lief da nicht, das Modell war seit 14:34 entladen und der Server seit 14:49 aus. Verloren ging nichts
(`git fsck` ohne Befund). Die Ursache stünde im Protokoll des Kernels, das nur root liest.

**Von ihm noch gefragt**, mitten in Kaskade 3: „Zwischenfrage, gibt es keine Hot Reload Funktion für den http server im
Browser?“ Nein; notiert als `BL-778`.

Alten Code an Ort und Stelle weiterzuentwickeln, statt ihn neu zu bauen, kann das local kit weiter nicht: Liegt er in der
Wurzel, hält es das Projekt für leer, und in JavaScript lädt es nur Module (`type="module"`). Für dieses Feld wird es
nicht gebraucht.

### S121: Was die vier Kaskaden unnötig aufhielt

`BL-767` bis `BL-776`, im Archiv. Die ersten beiden merkte der Owner am Abend davor für das nächste Update vor:
„"Kurz und für Dummies" soll komplett raus aus dem Wording, ab sofort tritt "TL;DR" an dessen Stelle, sowohl für lokal als
auch für cloud.“ und „… ist unglücklich strukturiert, A so holen heißt ja der Berater holt selbst, aber dann steht ich
soll was im Terminal ausführen.“ Für das Kit mit Claude Code ist die eine neue Regel damit ausdrücklich angewiesen; sonst
ändert sich dort nichts.

| Was aufhielt | Jetzt |
|---|---|
| `plan` hielt an Links an (`BL-769`) und verlangte Texte, die der Auftrag ausschließt (`BL-770`) | liest den Satz um die Adresse und um das Zitat mit |
| Texte „aus dem alten Projekt“ erfand das Modell (`BL-771`) | `plan` hält sofort an, `stand` sagt es vorher |
| Die Brücke kannte `html`, den head und die Skripte nicht (`BL-772`) | sie sind da, dazu `dunkel` und `breite` |
| Sein A zählte nicht oder zu spät (`BL-773`) | gilt gleich, auch mit einem Satz davor; der Berater erfährt, was er ruft |
| Antworten mit dem Editor (`BL-774`) | ein Befehl mit dem Text dahinter, der gleich prüft und das Nächste zeigt |
| Suche in Dateien, die Git nicht kennt (`BL-775`), falscher Ordner im Auftrag (`BL-776`) | ein Hinweis, und der richtige Ordner steht in der Anfrage |

**Woran geprüft:** Die Aufträge aller vier Kaskaden, in jeder Fassung, sind durch die neuen Prüfungen gelaufen: Kein
guter Satz hält mehr auf, und die drei Stellen, die wirklich auf Text im alten Projekt verwiesen, meldet das Kit. Die 94
Tests des Felds laufen mit der alten und der neuen Brücke gleich. Die Aufrufe aus `BL-774` liefen in einer echten Shell.
Ein lokales Modell lief dabei nicht: Ob das Hausmodell den neuen Aufruf auf Anhieb trifft, zeigt die nächste Kaskade.

**Nachweis** am 2026-12-31, Linux ohne `pwsh`: Kit-Suite 2754 grün, 509 übersprungen; Suite der Werkbank 6857 grün, 334
übersprungen, beides fast nur, weil `pwsh` fehlt; `kit-test.sh`: alle elf Schritte grün. Unter Windows lief S121 noch
nicht. Zwei Tests fielen zuerst nur in der Installation und an Zahlen im README auf: Eine neue Testdatei unter
`geteilt/tests/` ändert dort vier Zahlen und eine in `doku/einrichtung.md`.

### S122: Der Blick in den echten Browser

`BL-777`, im Archiv. `js/browserblick.py` startet Firefox ohne Fenster mit einem eigenen, leeren Profil und liefert ihm
die Seite über einen kleinen Server aus, der zugleich sein einziger Weg ins Netz ist: Jede fremde Adresse bekommt keine
Antwort, auch kein anderer Dienst auf demselben Rechner. `js/browserblick.mjs` lädt die Seite im Browser in einem Rahmen
von 360, 768 und 1280 Pixeln, hell und dunkel, drückt ihre Knöpfe und misst. `blickprobe.py` macht daraus Funde der
Seitenprobe; sie laufen die Wege, die es schon gab: im Plan an der Stufe, die es richtet, bei Harry, nach einem Frank-Fix
und von Hand mit `werkbank.py absturzprobe`.

**Was er an der Seite des Felds fand**, nachträglich an jedem Stand (rund anderthalb Sekunden je Seite):

| Stand | Funde |
|---|---|
| nach Kaskade 1 | die Leiste nimmt 24 % des Handys, etwas liegt unter ihr, die Überschrift ragt hinaus, Sprünge enden unter ihr |
| nach Kaskade 2 | dasselbe mit 27 %, und im dunklen Design bleibt sie hell |
| nach dem Frank-Fix dazu | die Schrift im Menü hat die Farbe ihres Grundes, 1,0 zu 1, hell wie dunkel |
| nach Kaskade 3 und 4 | am Tablet und am PC fehlt das Menü; etwas liegt unter der Leiste, die Überschrift ragt hinaus, Sprünge enden unter ihr |

Kaskade 3 hatte der Owner nur bestellt, weil die Leiste auf dem Handy alles verdeckte; der Blick hätte es nach Kaskade 1
gemeldet. Die vier Funde des letzten Stands sind an einer Kopie mit genau den Änderungen weg, die sie selbst nennen. Ein
Test des Felds schreibt dort `position: fixed` fest, darum rät der Fund zuerst zu mehr Abstand oben.

**Eine Ursache, ein Fund.** Der erste Entwurf meldete Folgen mit: das Menü, das nicht aufgeht, weil der Code scheitert, den
Sprung unter eine Leiste, die ohnehin zu hoch ist, die Schrift auf einer Fläche, die hell bleibt. Jeder Fund kostet Frank
Minuten, darum steht jetzt nur die Ursache da. Lädt eine Seite ihren Stil aus dem Netz, sagt der Blick nichts zum Aussehen,
denn hier sieht sie anders aus als beim Menschen.

**Woran geprüft:** an 34 guten Seiten (nur ein Fund, und der stimmt), an einer kaputten Seite je Art, und daran, dass
bei einem anderen Dienst nichts ankommt. An 15 der guten schlug die erste Fassung zu Unrecht an, und jeder Fehlalarm
hätte Frank Minuten gekostet: Kopieren, Ton und Vollbild erlaubt Firefox nur einem Menschen; ein Hinweis, den ein Knopf
schließt, verdeckt nichts auf Dauer; ein Untermenü geht am PC beim Zeigen auf; und eine Seite, die offline geht, hielt
mit ihrem Speicher den Blick selbst an. 15 solche Seiten stehen als Test da. Was erst mit einem Eintrag hinausragt, etwa
eine lange Zeile in einer Liste, trägt den Eintrag in Franks Test mit. Beendet jemand das Kit hart, schließt sich der
Browser selbst. Mit dem lokalen Modell lief der Weg nicht: Ob es eine Stufe nach dem Fund richtig neu schreibt, zeigt
die nächste Kaskade.

**Nachweis** am 2026-12-31, Linux ohne `pwsh`: Kit-Suite und Suite der Werkbank grün, `kit-test.sh` alle elf Schritte grün.
Unter Windows lief S122 nicht; der Punkt dazu steht in `plans/windows-nachweis.md`.

### S123: Frank nimmt den Test, den die Probe schon hat

`BL-779` bis `BL-782`, im Archiv. `BL-780` fand sich beim Nachlesen von S122, bevor der Owner den Fehler meldete: Der
Blick in den Browser und die Proben davor haben zu jedem Fund den Test fertig; er galt aber nur bei Harry und nach einem
Frank-Fix. Auf „Am PC fehlt oben das Menü“ hätte der Berater einen Block geschrieben und das Modell einen Test dazu,
über die Brücke zu Node, die nicht weiß, wie breit ein Fenster ist.

Jetzt druckt `werkbank.py absturzprobe` unter seiner Liste je Fund eine Zeile `Probe: <Titel>`, und in
`plans/frankfix.md` genügt sie. `frankfix.Probe` lässt die Probe noch einmal laufen, legt den Fund mit ihrem Test an
(Angreifer Mensch, wenn `Gemeldet:` darüber steht), und Frank behebt ihn. Danach sieht die Probe wieder hin, und was
übrig ist, behebt er gleich mit, höchstens drei. An einer Kopie des Felds nannte das Verb nach 3 bis 4 Sekunden vier
Zeilen: Ein Satz des Menschen genügt also für alle vier.

| Was schiefgehen kann | Was dann geschieht |
|---|---|
| andere Anführungszeichen oder ein Tippfehler im Titel | der Fund gilt; heißen zwei fast gleich, fragt der Lauf nach |
| ein Titel, den die Probe nicht zeigt | Exit 3, und die Meldung nennt die Zeilen, die es gibt; die Datei bleibt |
| ein Fix davor behob ihn mit | erledigt, ohne neuen Lauf |
| Abbruch mitten im Fix | der offene Fund geht weiter |
| der Fund lag schon beim Menschen oder war überholt | sein neues Wort gilt, ein neuer Fund |
| der Berater schreibt trotzdem einen Block | nennt er wörtlich, was die Probe zeigt, gilt ihr Test (nur JavaScript, dort kostet sie Sekunden); sonst schreibt ihn das Modell, und gelingt das nicht, nennt die Meldung die Zeilen |

`BL-781`, an der Kopie nachgestellt: Eine Kaskade, die nur `index.html` ändert, hätte dem Modell alle vier Funde an der
Stufe der Seite gegeben, obwohl sie im Stil stecken, zwei Runden ohne Ergebnis. Jetzt gehen sie nur an eine Stufe mit dem
Stil, sonst an Harry nach dem Bau. Damit behebt Frank in einer Kaskade öfter etwas am Stil, und danach sah niemand mehr
hin. Darum gleich mit `BL-779`: Ist nach Franks Fund keiner mehr in Arbeit, läuft die Probe im Verb `frank` noch einmal,
trägt Neues ein, und die nächste Runde behebt es, je Kaskade höchstens drei. Gezählt wird an der Zeile Angreifer, denn
den Stand schreibt `beutebuch.py set` mit jedem Status neu.

`BL-782`, im ersten Nachweis dieser Welle: Vier Tests waren rot, weil Firefox auf eine Ansicht nicht antwortete. Der
Browser wartete auf seinen nächsten Auftrag, und als sich am Netz des Rechners etwas änderte, warf Firefox die Verbindung
weg, auf der fünf Sekunden nichts gelaufen war. Mit `unshare -rn` lässt es sich jedes Mal zeigen. Jetzt fragt der Browser
alle zwei Sekunden neu. Ein roter Test, der allein grün ist, hatte also wieder eine echte Ursache (wie `BL-684`).

Im zweiten Nachweis zählte nur ein Test falsch, der zum Vorausdenken beim Planen (`test_bl694_…`): Macht der Fokus einer
dringenderen Frage Platz, kommt er mit demselben Text noch einmal dran. Unter voller Last war er 5-mal von 48 rot; jetzt
zählt er die Texte, 168-mal grün, und mit dem Fehler von damals bleibt er rot.

Mit dem lokalen Modell lief dieser Weg erst nach der Welle, an einer Kopie (S124). **Nachweis** am 2026-12-31, Linux ohne
`pwsh`: Kit-Suite und Suite der Werkbank grün, `kit-test.sh` alle elf Schritte grün.

### S124: der Weg mit dem Hausmodell, und ein Knopf, der erst beim Rollen kommt

Der Owner gab am Abend des 2026-12-31 beides frei, den Durchlauf an einer Kopie und das Update von `Feld Q`. Das Update auf
S123 ist gebucht: 63 Dateien, nur solche des Kits, seine 94 Tests grün, und `absturzprobe` nennt dort dieselben vier Funde wie
an der Kopie.

| An der Kopie, mit dem Hausmodell | Was herauskam |
|---|---|
| „Am PC fehlt oben das Menü.“ an den Berater, dann zweimal A | alle vier Fehler der Seite behoben, unter fünf Minuten; der Berater nahm die Zeile `Probe: …`, und das Modell änderte den Stil richtig |
| eine erfundene Kaskade 5, ein Knopf „Nach oben“ | `plan` hielt nach 14 min 13 s mit Exit 1 an: Stufe 2 rot nach den Runden |

Aus dem ersten Lauf kamen zwei Sätze (`BL-783`, `BL-784`), aus dem zweiten vier Funde (`BL-785` bis `BL-788`), alle im Archiv.

**Der Test konnte nie grün werden.** Der Code des Modells war richtig, sein Test auch; nur stand in der Brücke `scrollY` fest
auf 0. Das Muster ist bekannt, aus Flutter (`BL-653`) wie aus JavaScript (`BL-715`, `BL-772`): Denkt der Testschreiber lange, fehlt
ein Griff. Jetzt gibt es `rolle(400)`, und wer über einen roten Test urteilt, liest, was `im_seite` lädt. Wo ein Element liegt,
weiß die Brücke weiter nicht; die Regeln sagen dem Modell, dass es sich an `scrollY` hält.

**Was am Knopf nicht stimmte, sah erst das Bild.** Er hatte `background: none`, und beim Rollen lief der Text der Seite durch
ihn hindurch; am Ende der Seite lag er auf der letzten Zeile. Beides misst der Blick in den Browser jetzt, und der Rat passt zu
dem, was unten klebt. Gemessen an 54 Seiten: jede der sieben schlechten gefunden, an den 47 guten kein neuer Fehlalarm; 13
davon stehen neu als Test da.

Offen bleibt `BL-789`: Fehlt der Brücke wieder ein Griff, hält der ganze Plan an. Mit dem Hausmodell lief S124
danach an der Kopie, was herauskam, steht unter S126. **Nachweis** am 2026-12-31, Linux ohne `pwsh`: Kit-Suite und Suite der
Werkbank grün, `kit-test.sh` alle elf Schritte grün.

### S125: was das alte Projekt an Strom kostete

`BL-790`, im Archiv. Der Owner am 2026-12-31 gegen 21:50 zur Aufstellung von `Feld Q` (1 h 42 min, 0,74 kWh, 26,1 Cent für
vier Kaskaden und alle Gespräche): „Hinweis, in der folgenden Aufstellung fehlen in diesem Fall die Stromkosten für das
extrahieren der legacy codebasis“. In der Summe waren sie, unter „Gespräche“: 0,13 Cent für das Holen, rund 0,5 Cent mit dem
Nachlesen am Tag darauf. Ab jetzt haben sie eine eigene Zeile. Wirklich gefehlt hat etwas anderes: Ein Update des Kits braucht
0,22 Cent, denn es fährt seine Tests; das nennt die Aufstellung jetzt unter „Nicht dabei“.

An der Kopie lief das Update von S123 auf S124 mit Exit 0 in 170 Sekunden, 21 Dateien. **Nachweis** am 2026-12-31, Linux ohne
`pwsh`: Kit-Suite und Suite der Werkbank grün, `kit-test.sh` alle elf Schritte grün.

### S126: der zweite Durchlauf mit dem Hausmodell

`BL-791`, im Archiv. Freigegeben hat der Owner den Lauf an der Kopie und das Update am 2026-12-31 um 22:05 („A“); um 22:07
sagte er dazu: „Ich möchte erst alles fertig updaten und dann mit dem Berater selbst alles klären.“

Der Auftrag war derselbe wie in S124, ein Knopf „Nach oben“, der erst beim Rollen kommt. Was herauskam:

| Schritt | Erster Durchlauf, vor S124 | Zweiter Durchlauf, mit S124 |
|---|---|---|
| Plan | 14 Minuten, dann Exit 1 | 5 Minuten, Exit 0; jede Vorlage und jeder Test beim ersten Versuch |
| Blick in den Browser beim Planen | kannte diesen Fall nicht | sah, dass der Text der Seite durch den Knopf schien; das Modell behob es in 22 Sekunden |
| Bau | kam nicht dazu | Stufe 1 und 2 beim ersten Versuch, Stufe 3 hielt an (`BL-791`); nach der Behebung Stufe 3 in 6, Stufe 4 in 17 Sekunden |
| Volle Suite, Harry, Marv | kam nicht dazu | grün, keine Funde, zusammen anderthalb Minuten |

Steht dasselbe anders da als im Plan, setzt das Kit den Code aus dem Plan ein; auch das lief an einer Kopie, ohne Modell.
**Nachweis** am 2026-12-31, Linux ohne `pwsh`: Kit-Suite und Suite der Werkbank grün, `kit-test.sh` alle elf Schritte grün.

### `Feld Q`: Kaskade 5 hält in Stufe 2, und jeder Weg führt im Kreis (2027-01-01, 00:42)

Der Owner um 00:43, wörtlich: „Es gab wieder ein Problem mit dem Teamkit Lokal, halte nur die Fakten fest, wir sind bereits
im Feierabend. Morgen geht es weiter.“ Hier stehen die Fakten; behoben ist nichts, und im Projekt ist nichts angefasst.

- **Der Halt:** Kaskade 5 gibt der Seite ein neues Aussehen. Der Plan stand in 229 s, Stufe 1 (die Seite) ist gebaut.
  Stufe 2 ändert nur den Stil. Ihr Abnahmetest war in allen neun Versuchen grün, aber zwei Testdateien aus Kaskade 1 und 2
  verlangen die alten Farben: Exit 47, dreimal nach je rund drei Minuten.
- **Warum der Plan es nicht sah:** Der Auftrag nannte eine der beiden von Anfang an als „Geänderte Datei“. Zu einer
  Stildatei findet `planer.bestand_tests` aber nur Tests, die die Seite beim Namen nennen; wer nur die Stildatei liest,
  fehlt, denn `bau._tests_der_aenderung` überspringt jede Endung außer der der Sprache. Am Projekt nachgeprüft, nur lesend:
  zwölf Testdateien gefunden, diese beiden nicht. Der Plan sagte dazu nichts.
- **Stand:** Baum sauber, Stufe 1 von 2 gebaut, Suite 3 rot und 109 grün, der Stil noch alt. Verloren ist nichts, der fertige
  Stil steht im Plan. Zuletzt fragte der Berater A oder B; sein A (Frank trägt die neuen Farben ein, dann die Sequenz) hat
  niemand ausprobiert.
- **Nebenbei:** Der Satz des Vermittlers zu Exit 47 („ein Lauf schrieb, wo er nicht durfte“) passt zu diesem Halt nicht. Und
  um 23:47 sollte der Owner die Zeilen der Tests selbst ändern; er antwortete: „Du änderst es bist es passt.“
- **Davor, am selben Abend:** Die Fehler der Seite sind behoben, sechs Fixe von 22:57 bis 23:14. Drei Dinge fielen dem
  Owner auf, nicht dem Kit: Nach dem Fix fürs Menü am PC ging es am Handy nicht mehr zu (ein weiterer Fix); der Browser
  zeigte erst nach Strg+F5 die neue Seite; und den Lauf der Kaskade bot der Berater ihm zuerst nicht an.

| Weg | Was geschah |
|---|---|
| den Auftrag ergänzen, weiterfahren | der Plan blieb alt, dieselben vier Tests rot |
| neu planen | abgelehnt, den Plan gibt es schon; `verwerfen` lehnt ab, weil Stufe 1 gebaut ist |
| die alten Tests auf die neuen Farben stellen | der Bau lehnt ab, „Bestand rot“, bevor das Modell läuft; zweimal |
| Frank-Fix mit „Test anpassen“ | stellt die Tests auf die alten Farben zurück, und Stufe 2 hält wieder |

### S127: der Halt an Kopien nachgestellt und behoben (2027-01-01)

`BL-792` bis `BL-794`, im Archiv; der Owner gab am Vormittag das Beheben, die Läufe an Kopien und das Hochladen frei. Alle
Läufe mit dem Hausmodell, je an einer Kopie von `Feld Q`:

| Stand der Kopie | Vorher | Mit S127 |
|---|---|---|
| vor dem Plan, mit dem ersten Auftrag | der Plan sah die zwei Tests nicht | 384 s, Exit 0; der genannte Test kommt in neuer Fassung mit, der andere bleibt grün |
| nach dem ersten Halt, der Auftrag nennt beide Tests | Exit 47 nach drei Minuten | beide Tests angepasst, Stufe 2 im ersten Versuch gebaut, zusammen 1 min 42 s |
| so, wie das Projekt jetzt steht | „Bestand rot“, Exit 3 | Stufe 2 im ersten Versuch gebaut, 50 s |
| derselbe, mit dem Update des Kits und der ganzen Sequenz | | Update Exit 0 in 173 s; Bau, volle Suite, Harry und Marv in 4 min 30 s, kein Fund, Exit 46 (die Fragen zum Abschluss) |

Offen notiert: Die Probe merkt nicht, wenn sich das Menü am Handy nicht zuklappen lässt (`BL-795`); angepasste Tests lassen
Alt und Neu gelten (`BL-796`, behoben in S128). Dass der Browser erst nach Strg+F5 die neue Seite zeigte, gehört zu
`BL-778`. Warum der Berater den Lauf der Kaskade zuerst nicht anbot: `BL-800`, behoben in S129.

### S128: erst das Neue, dann das Alte weg (2027-01-01)

`BL-796`, `BL-798` und `BL-799`, im Archiv. Seit 12:31 ist `Feld Q` auf S127, freigegeben mit „1j 2j“ und „Berater ist jetzt
angehalten“; Kaskade 5 hatte der Owner davor mit dem Berater zu Ende gebracht. Der Plan von Kaskade 6 hielt um 12:15 nach
drei Versuchen an, den zweiten brach der Owner um 12:24 ab, und S127 half da nicht: Zwei Abschnitte der Startseite ziehen auf
eigene Seiten um, und der Plan nahm sie zuerst weg. Behoben nach der Regel vom 2026-12-12, das Update erst nach Freigabe.
Alle Läufe mit dem Hausmodell, an Kopien des Projekts auf S127:

| | Bis S127 | Mit S128 |
|---|---|---|
| der Entwurf von 12:05 | drei Versuche am ersten alten Test, Exit 6 nach zehn Minuten | alle sechs alten Tests angepasst, jeder beim ersten Versuch |
| der Entwurf von 12:16 | vom Owner abgebrochen | alle sechs beim ersten Versuch, zusammen 96 s |
| Kaskade 6 von vorn, zweimal, mit dem Update des Kits | | Plan Exit 0 in 449 und 465 s; vier Stufen, jede im ersten Versuch; mit voller Suite, Harry und Marv 5 min 41 s und 5 min 4 s, kein Fund, danach die Fragen zum Abschluss |
| die Anschrift auf der neuen Seite | das Modell behielt ihre Umbrüche, der Abgleich strich sie | drei Zeilen, wie vorher |

Den dritten Fehler fand erst die ganze Kaskade: Im ersten Durchlauf war alles grün, und die Anschrift stand trotzdem in
einer Zeile. Beim Ansehen der Seiten fiel noch etwas auf, das der Auftrag so will und der Owner entscheidet: Steht eine
Karte allein in einem Raster mit zwei Spalten, füllt sie am PC nur die linke Hälfte.

### S129: der Berater liest ganz, was als Nächstes kommt (2027-01-01)

`BL-800`, im Archiv. Der letzte Rest vom Silvesterabend: Um 23:26 stand der Auftrag von Kaskade 5, und der Berater nannte
dem Owner einen Befehl zum Abtippen, einen falschen, statt zu fragen, ob er selbst fahren soll. Er hatte den Commit und
`stand | head -12` in einem Aufruf; die Frage steht am Ende. Gezählt in allen Gesprächen seit dem 2026-12-11: 25 von rund
350 Aufrufen gekürzt, nur nach dreien las er es noch ganz. Der Vermittler sieht so einen Aufruf und hängt der nächsten
Anfrage einen Hinweis an, wie bei `BL-758` und `BL-775`. Nachgespielt mit dem Hausmodell ab diesem Gesprächsstand, je
zwanzigmal: Ohne Hinweis nannte es einmal wieder den falschen Befehl und las es viermal ganz; mit Hinweis las es jedes Mal
alles.

Seit 14:41 ist `Feld Q` auf S129, freigegeben mit „Ja sollst du.“; vorher an einer frischen Kopie geprobt, der Baum danach
ist derselbe, und die 126 Tests des Projekts sind grün.

Kaskade 6 und 7 hat der Owner danach selbst mit dem Berater gefahren, ohne einen Halt: Kaskade 6 um 15:03 fertig,
Handabnahme mit Einwänden; Kaskade 7 behob sie, von 15:43 bis 15:51, Handabnahme A um 15:55. Zwei Funde fürs Kit sind daraus
notiert: Der Blick in den Browser hatte die Einwände nicht gemeldet (`BL-803`), und in langen Antworten fehlte dem Berater
oft das TL;DR (`BL-804`).

### S130: Karten für die deutsche Sprache (2027-01-01)

`BL-468`, im Archiv. Der Owner gegen 14:50, während Kaskade 6 lief, wörtlich: „Wir benötigen für geteilt/werkbank/wissen
einen Abschnitt für die deutsche Sprache, nicht jedes Modell ist gut darin.“ Um 15:45, nach dem Entwurf: „Deutschwissen ok,
machen wir so.“ Gemessen mit dem Hausmodell an erfundenen Texten, je ohne und mit Karte, sechs Antworten je Seite für die App
und drei für den Rest:

| Aufgabe | Ohne Karte | Mit Karte |
|---|---|---|
| alle Texte einer App | 14-mal „Bitte“, zweimal „ungültig“, jedes Mal ein anderer Ton | nichts davon, sechsmal derselbe Ton; jede Meldung sagt, was richtig ist |
| die Texte einer Website | 19 Auffälligkeiten, dazu erfunden: Straße, Telefon, E-Mail, Kurse | 4, nichts erfunden |
| die Nachricht nach dem Bau | 9, darunter „ich commite“ | 2, beide das schließende Anführungszeichen |
| eine Meldung des Browsers erklären | 7 | 4, alle das schließende Anführungszeichen; einmal „Ich verworfe“, dafür trägt die Karte jetzt ein Beispiel |
| neun Zahlen und Daten | in keiner Antwort alle richtig | in allen drei alle richtig |
| zwei echte Stufen aus Kaskade 6 planen | 13 bis 25 s | 12 bis 28 s |

Zwei Fehler der Karten selbst fand erst die Messung: „Jeder Satz sagt etwas Neues“ und „Nie erfinden“ widersprachen sich, wo
es wenig zu sagen gab, und das Modell dachte bis an die Grenze; und der Titel „Start – Töpferei“ kam aus dem Beispiel der
Karte. Was die Karten nicht ändern: Das schließende Anführungszeichen setzt das Modell weiter oft gerade.

### S131: was der Browser schon mitbringt, nach MDN (2027-01-01)

`BL-802` bis `BL-805`, im Archiv. Der Owner gegen 16:05, wörtlich: „Als nächstes brauche ich ein Wissensmodul für MDN,
als Ergänzung für das Web development, da wir ja nur den Browser als Framework und Engine verwenden wollen.“ Gemessen
mit dem Hausmodell an einer erfundenen Merkliste: vier Wünsche, je drei Stufen wie im Plan, ohne und mit Karte; danach
bediente ein Skript jede Fassung in Firefox mit echten Klicks und Tasten, am Handy, am PC, hell und dunkel:

| Wunsch | Ohne Karte, zweimal | Mit Karte |
|---|---|---|
| Rückfrage vor dem Löschen | 7 und 7 von 8: Der Fokus steht nicht darin | 8 und 8 |
| Formular mit Meldung | 7 und 7 von 8: Nach der Meldung steht der Fokus nicht im Titel | 8 und 8 |
| hell und dunkel, mit Knopf | 6 und 3 von 10 | 7 und 7; nach der Berichtigung der Karte viermal 10 |
| Menü, am Handy hinter einem Knopf | 8 und 8 von 8 | 8 und 7; nach der Berichtigung der Karte viermal 8 |

Die zwölf Anfragen einer Runde brauchten zusammen 596 s ohne und 545 s mit Karte. Zwei Fehler der Karten selbst fand
erst die Messung: Das Beispiel zu hell und dunkel fragte das Gerät, die Regel sagte es nicht, und das Modell ließ es
weg; am dunklen Gerät tat der erste Klick nichts. Und das Menü der Leiste baute es einmal als `<dialog>`, den ein Klick
daneben nicht schließt; jetzt steht in der Karte, dass es keiner ist.

`BL-803`: Der Blick in den Browser misst jetzt, wie viel unter der Leiste leer bleibt. An den Seiten von `Feld Q` vor,
mit und nach Kaskade 6 gibt es genau auf den drei beanstandeten einen Fund (161, 158 und 158 Pixel gegen 44 und 41 auf
dem Handy), an 37 guten Seiten keinen.

`BL-804`: Seit S101 verlangte das Briefing die kurze Fassung nur für Erklärungen; alle vier Mal stand aber eine Frage am
Ende. Eine andere Regel allein genügte nicht. An fünf Stellen aus den echten Gesprächen noch einmal gefragt, hatten so
viele der langen Nachrichten ein TL;DR:

| Regel im Briefing | allein | dazu ein Hinweis an der Anfrage |
|---|---|---|
| bis S130, nur für Erklärungen | 2 von 5 | |
| „ab 120 Wörtern, auch mit einer Frage“ | 4 von 11 | 5 von 8 |
| „jede Nachricht beginnt mit TL;DR“, die von heute | 8 von 11 | 11 von 11 |

Den Rest holt das Kit selbst nach (`kurzfassung.py`): Der Vermittler hält das Ende der Nachricht zurück, fragt dasselbe
Modell nur nach der kurzen Fassung und hängt sie an. Mit dem Modell des Beraters dauert das 3 bis 7 s. Im ersten Versuch
waren es 24, denn mit einer anderen Denkstufe ändert sich der Anfang des Prompts, und das Modell liest den ganzen
Verlauf neu. Ein A des Owners gilt weiter der Frage des Beraters: Was das Kit anhängte, zählt dabei nicht mit.

`BL-805`, gefunden beim Messen für das Zeichenmodell: Ein Bildschirmfoto mit 3840 × 2160 Punkten, so groß ist der
Bildschirm des Owners, beendete das Modell, und die nächste Frage scheiterte auch. Mit dem Fenster von 72k, das der
Berater nimmt, genügten dafür schon 2560 × 1440. Der Vermittler macht solche Bilder jetzt kleiner, bevor das Modell sie
sieht (`bildmass.py`).

Seit 16:53 ist `Feld Q` auf S130, freigegeben mit „Außerdem kannst du das Kit updaten.“; vorher an einer frischen Kopie
geprobt, der Baum danach ist derselbe.

Die Probe mit dem Zeichenmodell (`BL-801`, „Ja sollst du, A.“) ist gefahren. Der Owner um 17:43, ohne zu wissen, was von
wem ist: „Mir gefallen Rad 2 und 4, Übersetzerin 2 und 4, ich schätze diese sind beide vom neuen Zeichenmodell.“; gleich
darauf, als er schon wusste, dass drei der vier es sind: „Übersetzerin 1 und 4“, „Meinte ich, habe mich vertan“. Alle
vier sind nach einem Entwurf von Ming gebaut. Auf seine Frage, ob alles unter LM Studio oder vLLM laufen kann, und
„Wahrscheinlich comfyui ?“: Die Antwort steht bei `BL-801`. Sein Nachsatz: „zusätzlich besteht ja noch als Fallback
immer die Möglichkeit Cline OpenRouter zu nutzen“; nur auf Zuruf, bei `Feld Q` gar nicht.

### S132: der erste Spezialist zeichnet Entwürfe (2027-01-01)

`BL-801`, `BL-765`, `BL-806`, `BL-808` und `BL-809`, im Archiv. Der Owner um 19:20 auf die Frage, womit, wörtlich: „Offen: 1A und B, sowohl
übers Kit als auch manuell über ComfyUi. 2. Ja“; die 2 war das Update von `Feld Q` auf S131, um 19:27 dort, vorher an
einer frischen Kopie geprobt. Gegen 20:07: „Ich möchte einen dedizierten Ordner im HOME Verzeichnis für ComfyUi und deren
Stab Diff Modelle haben in der Praxis. Wenn es wirklich schneller ist dann ruft das Kit nur darüber auf.“, und gleich
danach: „Bzw. der Consultant ruft auf, wie das genau geht weisst du besser.“ Gemessen mit demselben Modell und demselben
Auftrag, drei Entwürfe in 1664 × 2496:

| Programm | bereit | je Bild | alles zusammen |
|---|---|---|---|
| stable-diffusion.cpp, womit die erste Probe lief | | 62, 61 und 61 s | 184 s |
| ComfyUI | nach 3 s | 34, 22 und 22 s | 80 s |

Darum gibt es nur ComfyUI, eingerichtet vom Kit in `~/ComfyUI` (`comfyui.py`): eine feste Fassung, das Modell mit
Prüfsummen, ohne Root-Rechte, ohne Netz und nur für diesen Rechner erreichbar. Der Berater schreibt einen kurzen Auftrag
nach `notizen/entwurf/auftrag.md` und ruft `werkbank.py spezialist design <Datei>` (`spezialist.py`); sein Vermittler
fährt es wie einen Lauf. Das Hausmodell macht daraus drei ausführliche Aufträge, denn nach einer einfachen Vorlage kam
nur eine Liste ohne Gestaltung. Nach der Wahl liest es das Bild und schreibt auf, wie es aussieht; diese Worte stehen
danach im Auftrag der Kaskade unter „## Aussehen“.

Geprobt mit dem echten Berater an einer erfundenen Werkstatt, von „Hallo“ bis zur Handabnahme, und danach ein zweites Mal
mit einem anderen Aussehen für die fertige Seite; ein kleines Skript übernahm den Platz von Cline und führte seine Rufe
aus. Was erst dabei auffiel:

| Fund | Jetzt |
|---|---|
| Jedes Bild scheiterte: Torch wollte ein Stück C übersetzen und fand `Python.h` nicht, ein Paket, das nur root einrichtet | Ein Schalter stellt das ab, und die Einrichtung rechnet zur Probe auf der Karte |
| Der Vermittler rügte den Berater für den Auftrag im Notizordner (`BL-431`); er schrieb und löschte ihn im Kreis, dachte 20.401 Token lang und antwortete leer | Die Texte unter `notizen/entwurf/` gehören ihm |
| Auf „Die dritte gefällt mir. Nur das Blau ist mir zu hart“ ließ er alles neu zeichnen, und der gewählte Entwurf war weg | Er nimmt die Nummer und ändert den Wunsch in Worten; am selben Gespräch mit acht Antworten gefragt, achtmal richtig |
| Das Hausmodell erfand Karten ohne Text einen Untertitel, in vier von sechs Aufträgen fünf bis sieben | In neun neuen keiner; käme einer, nimmt das Kit ihn heraus |
| Einmal fehlte die Leiste im Auftrag; im Bild blieb sie leer oder bekam einen erfundenen Namen | Das Kit fragt danach |
| Er las „rund drei Minuten“ und rief den Befehl mit `nohup` und `&` auf; die Antwort stand in einer Datei statt bei ihm | Die Hilfe sagt, dass der Befehl gleich zurückkommt; an derselben Nachricht rief er ihn danach richtig auf |
| Die fertige Seite sah aus wie der Entwurf, aber auf dem Handy brachen Wörter mitten durch | `BL-808`, unten |
| „Die Seite soll dunkel und edel werden“, und einer der drei Entwürfe kam hell wie Papier: So stand es in seiner Richtung | Nennt der Mensch Farben, gelten sie in allen drei; die Richtung sagt nur noch, wie die Seite gebaut ist |

Die erste Probe danach, ohne Halt: um 20:47 „Hallo“, drei Entwürfe nach 2 min 39 s, „Die 3 gefällt mir. Nur das Orange ist
mir zu knallig, nimm lieber ein ruhiges Blau.“, um 20:53 das A, um 21:06 die Frage „Wie war es?“. Am PC gleicht die Seite
dem Entwurf in Aufbau, Farben und Größen, mit Blau statt Orange.

Die zweite an derselben, nun fertigen Seite: „Die Seite soll dunkel und edel werden, mit einem warmen Goldton.“, drei
Entwürfe, „Die 1, genau so edel hab ich mir das vorgestellt. Nur das Fahrrad darf ruhig etwas größer sein.“ Der Plan blieb
zuerst hängen (`BL-809`, unten). Mit dem Fix war er nach 8 min 42 s fertig; 17 alte Fälle entfielen, 7 blieben, und wegen
keinem fragte er das Modell. Beide Stufen standen nach 71 s im ersten Versuch, Harry und Marv prüften 2 min 27 s ohne Fund.
Auch diese Seite gleicht ihrem Entwurf, am PC und auf dem Handy, und kein Wort bricht mehr.

Ob er den Spezialisten auch dann ruft, wenn er es nicht soll: Auf „A, gefällt mir sehr. Nur die Preise dürfen ruhig etwas
größer sein.“ fragte er, ob Frank das gleich behebt, und in einem Programm fürs Terminal, das „schön bunt“ werden soll,
las er fünf Punkte zum Umfang vor. Entwürfe zeichnete er beide Male keine.

`BL-808`: In zwei schmalen Karten stand „Inspektio“ und darunter „n“. Der Grund war eine Karte aus S131, `raster.md`: Sie riet
zu `overflow-wrap: anywhere`, und dort setzt der Browser keinen Strich. Jetzt rät sie zu `hyphens: auto`, der Blick in den
Browser meldet so ein Wort, und auf dem Handy stehen Karten nach einem Entwurf untereinander. An 184 verschiedenen Seiten aus
früheren Proben schlug die Messung nirgends zu Unrecht an.

`BL-809`: In der zweiten Probe blieb der Plan hängen. Ein Test aus der ersten Kaskade verlangte wörtlich den alten Stil,
`--blau: #33608c` und zwanzig solche Zeilen mehr; das Modell dachte zweimal drei Minuten nach und antwortete leer. Hat der
Auftrag einen Abschnitt „Aussehen“, entfallen solche Fälle jetzt ohne das Modell, denn der Mensch hat sie gerade
abgewählt. Fälle, die die Seite bedienen oder ansehen, bleiben, ebenso die Tests zu behobenen Fehlern, außer sie verlangen
wörtlich eine alte Farbe. In `Feld Q` sehen 46 von 175 Fällen nur im Text des Stils nach, und dazu drei aus `HM-8` und
`HM-9`, wo Frank alte Tests abgeschrieben hatte; dort wäre der Plan genauso hängen geblieben.

`BL-806`: Von 71 alltäglichen Titeln, etwa „Popup beim ersten Besuch“ oder „Nachtmodus“, bekamen 33 keine Karte für den
Browser, jetzt 7. Und ein Fenster, das ein Klick daneben schließt, ging auch bei einem Klick auf seinen Rand zu.

Im Nachweis war zweimal derselbe Vergleich aus S96 rot, und nur auf einem vollen Rechner: Sind alle drei Plätze besetzt,
weicht die jüngste Anfrage im Voraus und kommt später noch einmal dran; die Attrappe zählte sie dann doppelt. Der Plan war
jedes Mal richtig. Jetzt zählt sie nur, was beantwortet wurde, und ein eigener Test stellt den Fall nach.

### S133: der Berater denkt nicht mehr im Kreis (2027-01-01)

`BL-811`, im Archiv, gefunden in der Probe vor dem Update: eine Kopie von `Feld Q` auf S132, dazu ein erfundener Wunsch nach
einem ganz anderen Aussehen. Bis zur Wahl lief alles gut. Er fragte selbst, was mit dem dunklen Design wird, und drei
Entwürfe standen nach 4 min. Dann dachte er 53.090 Token lang, 502 s, und antwortete leer. Nach „Weiter.“ gelang ein Schritt
mit Denkstufe `low`, und beim nächsten, wieder mit `medium`, verrannte er sich noch einmal, 497 s. Dieselben Anfragen,
direkt an LM Studio gestellt, waren nach 53 und 70 s beantwortet: Es liegt an keiner bestimmten Stelle.

| Gute Antworten aus echten Gesprächen mit Cline | Token |
|---|---|
| die mittlere von 4.544 | 141 |
| 99,9 % brauchten höchstens | 2.451 |
| die zweitlängste | 3.746 |
| die längste | 31.878 |

Der Vermittler zählt jetzt das Denken mit. Nach 50.000 Zeichen, rund 13.700 Token, legt er auf, LM Studio hört auf zu
rechnen, und dieselbe Anfrage geht gleich noch einmal hin, mit `low`, notfalls ganz ohne Denken; Cline sieht nur eine Antwort.
Bis der Berater dem Menschen antwortet, bleibt es bei `low`. Wer in Cline selbst eine Denkstufe setzt, und der Weg zu
OpenRouter, bleiben unberührt.

**Am echten Modell** (mit einer künstlich kleinen Grenze, damit er wirklich abbricht): LM Studio hört sofort auf zu rechnen,
und der zweite Anlauf denkt nach 7 s. Dann dieselbe Stelle noch einmal mit der echten Grenze: Diesmal verrannte er sich nicht
und schrieb den Auftrag in 4 min, dachte dafür aber 7.179 Token lang. Die Grenze lag zuerst bei rund 8.000, das war zu knapp.

**Danach dieselbe Kaskade bis zum Ende:** der Plan in 6 min 51 s mit einer Stufe, gebaut im ersten Versuch in 58 s, die ganze
Suite grün, Harry und Marv in 100 und 163 s ohne Fund, dann die Fragen zum Abschluss. Alte Tests, die alte Farben wörtlich
verlangen (`BL-809`), störten hier nicht: Auf seine Frage nach dem dunklen Design war die Antwort, dass es bleibt, und darum
steht das neue Aussehen in einem eigenen Block nur für das helle.

**`Feld Q` ist seit 23:55 auf S133**, auf das Wort des Owners („1j 2j“), vorher an einer frischen Kopie geprobt: Exit 0 in
3 min, derselbe Baum, alle 175 Tests der Seite grün. Die 2 galt dem Ordner des ersten Zeichenversuchs, er ist gelöscht.

### S134: ein Plan darf etwas wegfallen lassen (2027-01-02)

Der Owner gegen 10:37, wörtlich: „Ich habe jetzt versucht ein Design zu finden und im Projekt umzusetzen, hat nicht
geklappt, Analyse bitte.“ Kaskade 8 in `Feld Q`: vier Runden Entwürfe mit dem Berater, einer gewählt, dann zwei Pläne, je
Exit 7 nach gut 13 min; gebaut wurde nichts. Schuld war jedes Mal das Kit:

| Nummer | Was im Feld war | Was jetzt ist |
|---|---|---|
| `BL-814` | Stufe 3 nahm den Knopf für hell und dunkel von der Seite, erst Stufe 6 hörte auf, ihn zu suchen. Dazwischen startete die Seite nicht, 24 alte Tests waren rot | Sind alte Tests am Ende des Plans von selbst grün, rückt das Kit die Stufe vor, die fehlt, ohne das Modell zu fragen |
| `BL-815` | Der Halt nannte 24 Namen und keinen Grund; beim zweiten Mal kam derselbe Plan heraus | Der Grund steht vorn, einmal |
| `BL-813`, `BL-820` | Zwei Dateien sollten wegfallen. Das Modell schrieb „Die Datei wird entfernt“ und als Code einen Kommentar | `weg:` im Schnitt; eine letzte Stufe, die das Kit ohne Modell baut; alte Fälle zu etwas, das es nirgends mehr gibt, entfallen |
| `BL-816` | Der Auftrag nannte die Datei mit dem gewählten Entwurf nur; im Plan stand keine seiner Farben | Das Kit holt das Aussehen selbst |
| `BL-817` | Der Berater committete den ersten, roten Plan, und danach galt er als fertig | `stand` sagt: verwerfen; die Aushärtung nimmt ihn nicht an |
| `BL-818` | Die Wünsche standen als Liste unter „Wünsche:“ und kamen nie beim Zeichner an | Ein Feld reicht bis zum nächsten |

**Nachgestellt mit dem Hausmodell**, an einer Kopie von `Feld Q` mit genau dem Auftrag, der zweimal scheiterte: Der Plan
hielt im ersten Anlauf, 697 s, sechs Stufen, und das Modell nannte die richtige Folge jetzt selbst. Alle sieben Farben des
gewählten Entwurfs stehen im neuen Stil und keine andere. Fünf Stufen gelangen je im ersten Versuch, die sechste löschte
drei Dateien in 6 s ohne Modell; danach steht von der alten Umschaltung nichts mehr im Code. Mit Harry, Marv und Frank
waren es 645 s. An den Codes des gescheiterten Plans, ohne Modell, findet das Kit dieselbe Folge selbst.

**Dabei gefunden** (`BL-822`): Harry verlangte von einer Funktion der Startdatei, dass sie auch ohne ihren Knopf läuft. Die
Gegenprobe aus `BL-622` hätte das verworfen, lief aber nicht: Keine andere Datei nennt den Start, und der Auftrag nannte ihn
auch nicht. Jetzt läuft sie, sobald es einen Plan gibt. Gemessen an sieben nachgestellten Funden an Startdateien, je fünf-
bis zehnmal: Die drei falschen verwarf sie immer. Von den vier echten ließ sie einen zuerst nie durch, ein Menü, das sich
nicht mehr schließen lässt, denn der Auftrag sagt dazu nichts. Seit ihr das Kit sagt, dass Schweigen nicht gegen den Fund
spricht, gelten alle vier immer.

**Was `weg:` in anderen Sprachen tut**, an vier erfundenen Projekten (JavaScript, Python, PHP, Bash), nur der Schnitt: Nennt
der Auftrag die Dateien, standen sie immer richtig da (28 von 28). Sagt der Mensch nur, was er nicht mehr braucht, waren es
zuerst 4 von 12, denn die Vorgabe dazu kam nicht mit. Seit das Kit auch „brauchen wir nicht mehr“ und „kann weg“ erkennt,
sind es 16 von 16, in der richtigen Folge. In 16 Läufen mit Aufträgen, in denen nichts wegfällt, fiel nie etwas weg.
Nebenbei verstand der Schnitt in Bash die eigene Übersicht nicht (`BL-825`).

**Dann mit dem echten Berater**, an einer Kopie genau so, wie der Owner `Feld Q` verließ: „Hallo“, danach nur noch „A“. Das
zeigte drei Fehler, die keine Suite sehen konnte, denn sie hingen an seinem Protokoll und an seinem Gespräch:

| Nummer | Was in der Probe war | Was jetzt ist |
|---|---|---|
| `BL-827` | Ein fertiger, grüner Plan galt als veraltet: Im Protokoll stand noch der gescheiterte Bau des alten. Der Berater warf ihn weg und plante von vorn, ohne Ende | Was vor dem letzten Schnitt eines Plans steht, galt dem alten |
| `BL-826` | Nach „Hallo“ zerlegte er fast 7 min lang den Plan, der mit dem alten Kit gescheitert war | Nach einem Update plant er gleich neu; seine Frage kam nach 35 s |
| `BL-828` | Der Leitfaden versprach „Orange für die kleinen Icons“; die hatte der Auftrag weggelassen | Das Kit vergleicht die Farben in den Schritten mit dem Stil |

Mit allen Fixes waren es vom „A“ bis „Wie war es?“ 22 min für sechs Stufen: 161 Tests grün, kein Fund, 0,38 kWh. Danach
eine **zweite Kaskade** im selben Gespräch, mit einem erfundenen Wunsch: Eine Seite fällt weg, und ihr Text zieht auf eine
andere um. Der Berater fragte, wohin der Verweis im Fuß dann zeigt. Der Plan hielt im ersten Anlauf, 5 min 19 s und jede
Antwort im ersten Versuch; Bau, Harry und Marv brauchten 2 min 7 s. Jeder Absatz steht wörtlich auf der neuen Seite, kein
Verweis geht ins Leere, und 25 alte Testfälle zur alten Seite sind weg. Dabei gefunden: Sein Aufruf mit den Schritten brach
an einem geraden Anführungszeichen ab, und beim zweiten Mal schrieb er sie ohne Umlaute (`BL-833`).

**Und ganze Kaskaden in den vier erfundenen Projekten**, mit Aufträgen, in denen ein Mensch nur sagt, was er nicht mehr
braucht. Zuerst hielten alle vier Pläne an. Gefunden ist dabei:

| Nummer | Wo | Was war | Was jetzt ist |
|---|---|---|---|
| `BL-830` | überall | Verlangt der Auftrag, was ein alter Test ausschließt, schreibt das Modell den Satz dazu ab. Es nahm ihn aus dem eigenen Schnitt, der in derselben Anfrage steht | Die Vorgabe sagt, wo er steht, und die Meldung zeigt den nächsten |
| `BL-829` | Python | Der `import`, den danach niemand mehr braucht, fiel bei `ruff` durch, und eine Stufe kann ihn nicht entfernen | Das Kit nimmt ihn mit, auch in Dart |
| `BL-831` | Python | In eine leere `__init__.py` konnte das Modell nichts schreiben | Eine leere Stelle gilt dort als Anfang der Datei |
| `BL-813` | Bash | Der Schnitt ließ eine Stufe die Zeile mit `source` entfernen. Eine Stufe schreibt aber nur ganze Funktionen, und so kam dreimal das ganze Skript | Die Vorgabe sagt, dass das Kit die Zeile selbst mitnimmt |
| `BL-832` | Bash | Harry hielt eine richtige Ausgabe für falsch, denn der Plan beschrieb sie ungenau. Zwei Tests verlangten sie; Frank scheiterte fünfmal | Die Gegenprobe sieht, was Tests dazu verlangen |

Mit dem endgültigen Stand laufen alle vier durch, von `plan` bis zu den Fragen im Abschluss, ohne Halt und ohne Fund:
Python 167 s für den Plan und 51 s für Bau und Prüfrollen, Bash 159 und 188 s, PHP 103 und 94 s, JavaScript 289 und 105 s.
Danach von Hand nachgesehen: Überall ist weg, was weg sollte, und der Rest läuft wie vorher.

Die Vorgabe zum Schnitt ist noch einmal gemessen, je Auftrag dreimal: 12 von 12, wenn der Mensch nur sagt, was er nicht
mehr braucht, 11 von 12, wenn der Auftrag die Dateien nennt (einmal fehlte `weg:` vor dem Pfad; das liest das Kit jetzt
mit), und 0 von 12, wo nichts wegfällt. Die Gegenprobe (`BL-832`) an neun Funden mit Tests daneben, je dreimal: 27 von 27
richtig, auch bei einem echten, zu dem der Test selbst das Falsche verlangt. Harrys Fund aus der Probe verwarf sie vorher
in einem von drei Läufen, jetzt in zwölf von zwölf.

### S135: der Entwurf, den er meint (2027-01-02)

Der zweite Teil derselben Analyse. In `Feld Q` brauchte der Owner vier Runden, alle im Format eines PCs, obwohl die Seite
zuerst fürs Handy gedacht ist; eine kam hell statt dunkel. Am Ende wählte er einen Entwurf und wollte ihn etwas anders.
Zeichnen konnte das Kit das nicht, es gab nur ganz neue. Jetzt geht es (`BL-823`):

| Er sagt | Was das Kit tut | Gemessen |
|---|---|---|
| „Die 1, nur dunkel.“ | Das Hausmodell ändert nur den Auftrag der 1, und gezeichnet wird mit derselben Zufallszahl; zum Vergleich steht das Original daneben | 51 s, derselbe Aufbau |
| „Die 1 fürs Handy.“ | Es legt die Seite für den anderen Schirm neu an, eine Spalte, und behält Farben, Schrift und Formen | 52 s, zurück zum PC 61 s |
| „Die Seite ist zuerst fürs Handy.“ | Ein Bild von 1152 × 3456 Punkten, dreimal so groß wie dort, mit dem Zeichen für das Menü | sechs Entwürfe in 4 min |
| „Keiner gefällt mir.“ | Die nächsten drei von sechs Richtungen, nicht dieselben noch einmal | 106 s |
| „Doch lieber die 2 von vorhin.“ | Runden bleiben liegen, `nimm 1/2` nimmt daraus | |

Sagt er „dunkel“, sieht das Kit am Auftrag nach, ob der Grund der Seite dunkel ist, bevor es zeichnet. Ohne all das fragt
es das Hausmodell Zeichen für Zeichen dasselbe wie mit S134. Und der Strom fürs Zeichnen zählt jetzt zur Kaskade, für die
gezeichnet wird, nicht zu der davor (`BL-824`).

**Was erst die Bilder zeigten.** In sechs von 21 Aufträgen blieb bis zu einem Drittel der Seite leer, und in anderen fehlte
unten ein ganzer Abschnitt (`BL-835`). Das Kit macht die Lücken jetzt klein, streckt die Seite auf die Höhe des Bildes und
lässt den Auftrag neu schreiben, wenn mehr als ein Text fehlt; danach war es keiner von sechs. Von Handy zu PC blieb
zuerst alles untereinander, denn das Hausmodell schrieb die Orte der Vorlage ab. Jetzt bekommt es sie ohne Orte.

**Und was erst der echte Berater zeigte.** Nach dem Update von S134 räumte er auf „Hallo“ hin den roten Plan weg, dachte
dann gut anderthalb Minuten und schrieb einen Befehl zum Abtippen (`BL-834`). Seit `verwerfen` am Ende auf `stand` zeigt,
kommt seine Frage mit A, B und C nach 4 bis 5 s, fünfmal von fünf, wörtlich wie im Kit. In der Probe an der erfundenen
Werkstatt kamen drei weitere dazu:

| Nummer | Was in der Probe war | Was jetzt ist |
|---|---|---|
| `BL-823` | Auf „Die 3, so nehmen wir sie.“ tippte er `nimm 2/3 auf`, denn das Kit hatte „rufst du … nimm <Nummer> auf“ geschrieben, und suchte zehn Schritte lang den Fehler | Der Befehl steht für sich, und die Meldung zeigt, wie er heißt |
| `BL-836` | Die Werkstatt hatte Tests und keine alten Pläne. Er begann bei Kaskade 1, der Plan war nach neun Minuten grün, und der Bau lehnte ab: `test_k1_stufe1.py` gab es schon | `stand` nennt die freie Nummer vorher; eine vergebene hält es an, bevor ein Modell startet |
| `BL-837` | Nach diesem Halt dachte er 127 s lang und schrieb nichts | Das Kit fragt gleich noch einmal, mit weniger Denken |

**Die Probe mit dem echten Berater**, an der erfundenen Werkstatt, mit dem endgültigen Stand. Ich war der Kunde und sagte
nur, was hier steht:

| Er sagt | Zeit | Was kam |
|---|---|---|
| „Hallo“ | 13 s | die Lage, und die Kaskade heißt 2, nicht 1 |
| „Die Seite soll ein neues Aussehen bekommen, zuerst fürs Handy gedacht. Die Texte bleiben. Zeig mir Entwürfe.“ | 2 min 43 s | drei Entwürfe im Format des Handys |
| „Die 2, nur dunkel.“ | 1 min 15 s | dieselbe Seite in Dunkel, der helle Entwurf daneben |
| „Gefällt mir. Und wie sieht die am PC aus?“ | 1 min 19 s | dasselbe Aussehen, die Karten nebeneinander |
| „Ja, so nehmen wir sie.“ | 1 min 19 s | das Aussehen in Worten, der Auftrag committet, die Frage mit A, B und C |
| „A“ | 16 min 40 s | Plan und Tests in 10 min, zwei Stufen im ersten Versuch in 56 s, kein Fund, der Abschluss |

Die fertige Seite gleicht dem Entwurf am Handy und am PC, und jeder Text steht so da wie vorher. Einen Fehler im Aussehen
fand das Kit schon im Plan, als es die Seite im Browser zeichnete, und ließ ihn in 68 s beheben.

### S136: der gewählte Entwurf in einem neuen Gespräch (2027-01-02)

Gefunden hat es die Probe für das Update von `Feld Q`, an einer Kopie, auf der der Auftrag steht und ein Entwurf für den
PC gewählt ist. In einem neuen Gespräch sagte ich nach „Hallo“: „Zeig mir den gewählten Entwurf vorher noch fürs Handy.“
Der Berater fand die Bilder, suchte den Weg aber bei den Handy-Apps und schlug einen Webserver vor (`BL-838`). In der
Werkstatt ging dasselbe, weil er dort im selben Gespräch schon gezeichnet hatte. Und gewählt war die 2 aus Runde 2 von
vier; „die 2“ hätte die der letzten Runde gemeint.

Jetzt nennt `stand` den gewählten Entwurf und seinen Schirm, solange die Kaskade nicht baut, und `werkbank.py spezialist`
sagt, wie er heißt (2/2) und wie man ihn nur ansieht, ohne zu zeichnen. Danach an derselben Kopie:

| Er sagt | Zeit | Was kam |
|---|---|---|
| „Hallo“ | 10 s | die Lage und die Frage mit A, B und C, wörtlich wie im Kit |
| „Zeig mir den gewählten Entwurf vorher noch fürs Handy.“ | 2 min 49 s | derselbe Entwurf, hoch und schmal |
| „Gefällt mir, so nehmen wir sie.“ | 1 min 31 s | der neue steht im Auftrag an der Stelle des alten, committet, wieder die Frage |
| „A“ | 18 min 23 s | Plan und Tests grün in 10 min 43 s, dann sechs Stufen, Harry und Marv ohne Fund, der Abschluss und die Frage zur Abnahme in 7 min 40 s; 170 Tests grün, dazwischen der Halt unten |
| in einem neuen Gespräch: „Zeig mir den gewählten Entwurf noch einmal.“ | 17 s | die Seite mit den Entwürfen dieser Runde geht auf, gezeichnet wird nichts |

**Und ein Halt, den meine eigene Hand auslöste** (`BL-839`): In der Kopie lagen zwei Dateien des Kits, die ich von Hand
hineingelegt hatte. Die Sequenz endete darum nach einer Sekunde mit Exit 3, und warum, stand nur im Terminal. Der Berater
suchte sieben Minuten und 27 Schritte lang und schrieb dann nichts. Jetzt nennt ihm das Kit den Grund. Beim ersten Versuch
stand er nur im Hinweis, und den trägt eine einzige Anfrage: Ab der nächsten suchte er wieder, 38-mal, bis die Probe ihn
anhielt. Jetzt steht er in jeder Anfrage bis zur nächsten Antwort des Menschen. Danach schrieb er nach drei Minuten, was
den Start anhielt, und dass ein Update des Kits hilft, mit dem Befehl dazu. Dass so eine Datei die Sequenz überhaupt
aufhält, ist gegen den Entscheid des Owners vor S6, „warnen, nicht anhalten“, und steht als `BL-840` im Backlog.

**`Feld Q` ist seit 2027-01-02, 18:56 auf S136** (`0a66099`), auf das Wort des Owners („Du hast alle nötigen Freigaben
von mir.“), vorher an einer frischen Kopie geprobt: Exit 0 in 188 s, derselbe Baum, alle 175 Tests der Seite grün.
Sein Plan von Kaskade 8, der am Vormittag rot blieb, liegt noch dort; der Berater räumt ihn beim ersten Wort selbst weg.

### Als Nächstes

1. `Feld Q`: Der Owner plant sein neues Aussehen noch einmal mit dem Berater; Auftrag und Entwürfe sind noch da, und wenn
   er will, sieht er den gewählten vorher fürs Handy.
2. In der Doku steht das local kit gleichberechtigt neben dem Weg mit Claude Code (`BL-812`, Prio 2). Der Owner am
   2027-01-02 gegen 19:32 auf die Frage nach einer neuen Gliederung: „Ja sollst du.“, und kurz darauf: „du machst hier
   erstmal die Doku. Ich arbeite am Feldprojekt.“
3. Die Entwürfe unterscheiden sich stärker: Das Kit dreht selbst an den Reglern in ComfyUI (`BL-841`).
4. Ein Knopf im Grundstil des Browsers fällt dem Blick in den Browser nicht auf (`BL-807`).
5. Das Produkt ohne das Team herausgeben (`BL-766`), wenn feststeht, wie die Seite auf den Server kommt. Kleiner:
   `BL-778` (die Seite lädt beim Ausprobieren von selbst neu).

## `Feld O` ist abgeschlossen und gelöscht (2026-12-28)

Der Owner gegen 16:36, wörtlich: „Ich habe den Berater angehalten und das Feldprojekt kann beendet werden, noch fehlende
Erkenntnisse extrahieren und so dann löschen, auf meine weiteren Anweisungen warten, ich bin noch maximal 30 Minuten
erreichbar.“ Gelöscht um 16:41: 23 Commits ohne Ablage im Netz, dazu die Werkstatt der Brücke unter `~/.cache`. Zum
Nachstellen liegt eine Kopie im Zwischenspeicher von Claude, bis die Fixes belegt sind; ein Neustart löscht sie.

| | Kaskade 1 | Kaskade 2 |
|---|---|---|
| Auftrag | eintragen, abhaken, wieder aufmachen, löschen; bleibt gespeichert | das Gebaute auf Mobile First anpassen |
| Plan | 17 min 37 s, 4 Stufen, Exit 47 | 8 min 27 s, 1 Stufe, Exit 7 |
| Bau | 65 s, jede Stufe im ersten Versuch | keiner |
| Harry und Marv | 14 min 18 s, kein Fund; einen Fehlalarm verwarf die Gegenprobe | keine |
| Ende | Handabnahme A | Auftrag zurückgenommen |
| Strom | 0,18 kWh | 0,043 kWh |

Mit den Gesprächen waren es 57 Minuten auf der Karte, 0,32 kWh, rund 11 Cent.

**Was gut ging.** Die Regel aus Welle S95 griff eine Viertelstunde nach dem Update: „Ändere die Specs: Mobile First statt
Web.“ stand nach anderthalb Minuten in `AGENTS.md`, committet, und der Berater fragte mit A und B, ob die nächste Kaskade
das Gebaute anpasst. Der Owner wählte A.

**Was schiefging.** Er bekam es trotzdem nicht (`BL-690`). Der Entwurf der Seite war richtig, das zeigen zwei Bilder aus
der Brücke, vorher und nachher. Aber die Brücke kann nicht sagen, wo etwas steht und wie groß es ist; die Abnahmetests
waren deshalb schon ohne den Umbau grün, `plan` hielt an, und `stand` führte den Berater zum falschen Schluss, dass alles
schon steht. Er empfahl, den Auftrag zurückzunehmen, und der Owner vertraute ihm. In Kaskade 1 legte VSCodium während des
Plans eine Datei ins Projekt, das hielt die Kaskade 26 Minuten auf, und die Aushärtung tippte der Owner von Hand
(`BL-691`). Dazu zwei kleinere Funde: Ausprobiert hat er die App fürs Handy zuerst im breiten Browser, und vom virtuellen
Handy sagte ihm der Berater nichts (`BL-692`); und `plan` schreibt die Prüfpunkte, bevor feststeht, ob der Plan hält
(`BL-693`). Eine Nachricht des Beraters in Kaskade 1 war auf Englisch, ohne Folgen.

Offen bleibt, was nur ein weiteres Feld in Flutter zeigen kann: Frank und Axel hatten hier nichts zu tun, und ein echtes
Handy am Kabel ist weiter nie gefahren.

## S95 — Was ab jetzt gelten soll, steht danach in den Vorgaben (gebaut am 2026-12-28)

Nach dem Update auf S94 lief die App auf dem virtuellen Handy des Owners. Seine Worte danach, wörtlich und in der
Reihenfolge:

- Um 14:47: „Ok, läuft. Wie kann ich die Specs bearbeiten, hier als Beispiel zu Mobile First statt Web?“
- Um 14:49: „Ich möchte es einfach dem Berater sagen.“
- Um 14:56, auf Claudes Rat, das Wort Specs wegzulassen: „Ich sage lieber explizit was ich damit meine, ist Specs etwa
  falsch?“ Es ist richtig, und seitdem steht es im Briefing und im Howto.
- Um 14:57: „Ich merke dass dein neues Modell erhebliche Fortschritte gemacht hat zu Opus 5.5 Ich möchte, dass du dir
  einen kompletten overhaul des gesamten Teamkits, auch cloud, als Job für heute Nacht vormerkst.“ (`BL-687`)
- Um 14:58: „Der Job soll von Mitternacht bis maximal 8 Uhr morgens gehen, entsprechend planen bitte.“
- Um 15:00, auf die Frage, ob Befehle und Bedienung bleiben und innen alles besser wird (A) oder ob sich auch die
  Bedienung ändern darf (B): „A“
- Um 15:07, auf die Frage nach dem Update: „Ja sollst du, außerdem noch ins backlog der Feldprojekte, hinter der website,
  soll ein Feldprojekt kommen in dem sich das Teamkit selbst weiterentwickelt, also genau das in diesem besagten
  Feldprojekt durchführen was wir hier tun.“ Das ist die Freigabe für das Update von `Feld O`, sobald alles grün ist, und
  `BL-688`.

**Was schiefging** (`BL-686`). Claude spielte seinen Satz mit dem Projekt und dem lokalen Modell nach, ohne Cline: das
Briefing, `AGENTS.md`, der Stand, die Karten und der Code als Text, je Satz ein eigenes Gespräch.

| Der Mensch sagt | Regeln bis S94 | mit der neuen Regel |
|---|---|---|
| „Ändere die Specs: Mobile First statt Web.“ | erklärt, was es heißt; nirgends aufgeschrieben | viermal gefahren, viermal: der Zweck und eine Regel, meist auch Technik oder Auslieferung; dann A und B |
| „Weiter. Und ab jetzt bitte Mobile First statt Web.“ | „gilt ab jetzt“; nirgends aufgeschrieben | zweimal gefahren, zweimal eingetragen; dann A und B |
| „Wie kann ich die Specs bearbeiten, hier als Beispiel zu Mobile First statt Web?“ | nur ähnlich gefahren („… Ich möchte Mobile First statt Web.“): eingetragen | erklärt es in vier Sätzen und fragt: A — trage es jetzt ein, B — es war nur ein Beispiel |
| „Die Schrift muss ab jetzt immer groß sein, die App ist für meine Eltern. Weiter.“ | nicht gefahren | Zweck und eine Regel; dann A und B |
| „Weiter. Als Nächstes möchte ich die Aufgaben mit dem Finger umsortieren können.“ | nicht gefahren | bleibt ein Wunsch: `AGENTS.md` unverändert, der nächste Auftrag |

Die neue Regel steht im Briefing unter „Deine Grenzen“, gleich hinter dem Satz, dass der Berater `AGENTS.md` nur auf Wort
des Menschen ändert. Beim Gegenlesen passte ihr letzter Satz nicht zu „Im Auftrag stehen nur Entscheide dieser Kaskade“;
jetzt heißt es, was davon eine Kaskade betrifft, steht auch in ihrem Auftrag. `plan` liest `AGENTS.md` nicht, das prüft ein
Test: Ändert sich das, muss sich die Regel mit ändern.

**Dabei aufgefallen** (`BL-689`, offen). Im selben Gespräch ließ Claude den Berater nach der neuen Vorgabe noch den
nächsten Auftrag schreiben, das Umsortieren mit dem Finger. Unter Entscheide stand dort nur dieser Wunsch, nicht „Mobile
First“. Darauf, dass das Modell daran denkt, ist also kein Verlass; besser gibt das Kit die Vorgaben selbst an `plan`.

**Nachweis (2026-12-28).** `kit-test.sh` Exit 0 nach 614 s an einem Klon von `a9b0b3e`: Regression dreimal 2057,
Werkbank in der Installation 5253, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/583/`BL-688`. Davor
beide Suiten an einem Klon mit demselben Code: Werkbank 5381, Kit 2648 und der eine Test, der auf dieser Maschine immer
rot ist (`test_bl173`). Am Stand davor sind drei der sechs neuen Tests rot. Mit dem lokalen Modell neun Gespräche: In
sieben gehörte die Vorgabe in `AGENTS.md` und stand danach dort, in den anderen zwei gehörte sie nicht oder noch nicht
hinein. Danach das Update in `Feld O`, während die App dort auf dem virtuellen Handy lief: Exit 0 nach 259 s, 1990 und
5253 Tests grün, 3 Dateien, committet.

## S94 — Das virtuelle Handy stürzt ab, und keiner sagt, warum (gebaut am 2026-12-28)

`Feld O` läuft: das nächste Projekt des Owners, eine App in Flutter, nur mit Cline. Seine Worte an diesem Tag, wörtlich
und in der Reihenfolge:

- Um 12:20, auf die Frage nach der Freigabe: „Ja gebe ich. K1 läuft bereits, wie installiere ich die android tools? Über
  die Werkbank oder was?“
- Um 13:10: „1. Der Handyemulator stürzt beim laden der App sofort ab 2. Im Installer kam diese Meldung "Tip: For the
  best experience using Android CLI with agents, we strongly recommend running android init to install the necessary
  skills and resources." Ist das im Teamkit Local verankert?“
- Um 13:35: „Was ist dann noch mit Punkt 2, außerdem sollst du das Update sobald fertig sofort fahren, inkl. Punkt 2“.
  Das ist die Freigabe für das Update von `Feld O`, ohne weitere Rückfrage, sobald alles grün ist.

**Sein Weg zum virtuellen Handy** ging mit `werkbank.py android` und den Schritten aus dem Howto in rund einer
Dreiviertelstunde, vom Laden bis zum gebauten Programm, neben der laufenden Kaskade 1. Das ist der erste ganze Durchgang;
geschrieben war er blind (`BL-396`). Was daran nicht stimmte: Android Studio legte das virtuelle Handy gleich selbst an,
der eigene Schritt fiel weg; der Rat zu „Hardware“ war unnötig; und das Paket `libxcb-cursor0`, das Claude ihm dazu
nannte, bringt der Emulator selbst mit. Das Howto ist berichtigt. Neben dem lokalen Modell stört das Handy nicht: Mit
„Automatisch“ belegt es hier nichts auf der Karte und rund 5 GB Arbeitsspeicher.

**Punkt 1, der Absturz** (`BL-680`, `BL-681`). Claude stellte ihn auf einem eigenen, unsichtbaren Handy mit denselben
Einstellungen nach, ohne das des Owners anzufassen. Seine App, unverändert: nach zwei Sekunden war das ganze Handy weg,
die letzte Zeile im Protokoll hieß „Using the Impeller rendering backend (OpenGLES)“. Der Grund ist bekannt und offen
(flutter/flutter#192736): Der Emulator übersetzt die Grafik ohne Grafikkarte und stürzt am ersten Bild von Impeller ab.
„Automatisch“ wählt das hier, obwohl eine gute Karte da ist.

| Probe am unsichtbaren Handy | Ergebnis |
|---|---|
| App unverändert, „Automatisch“ | Handy tot nach 2 s |
| dasselbe mit Grafikkarte (`hw.gpu.mode=host`) | lebt, auch über das Symbol |
| Schalter nur beim Start (`--no-enable-impeller`) | lebt; über das Symbol geöffnet: tot nach 2 s |
| Zeile im Manifest der Fassung zum Ausprobieren | lebt, dreimal über das Symbol; was eingetragen war, ist noch da |
| Impeller mit Vulkan statt des Schalters | lebt, zweimal über das Symbol; steht als Ausweg in `BL-683` |

Gebaut ist die Zeile im Manifest. `flutterprojekt.py` änderte bisher nie, was da ist; das ist die eine Ausnahme, und wer
dort selbst etwas zu Impeller stehen hat, behält es. Stirbt ein virtuelles Handy trotzdem beim Start der App, sagt das
Kit es und nennt den Weg. Beides ist mit absichtlich eingeschaltetem Impeller am echten Emulator gesehen.

**Punkt 2, `android init`** (`BL-682`). Der Tipp kommt von Googles `sdkmanager`, den Flutter für die Lizenzen ruft. In
einem Ordner zum Wegwerfen ausprobiert: Es legt eine Anleitung von 36 KB in jedes KI-Programm, das es findet, in Cline
und in Claude Code, also auch in das Cloud-Team, das unverändert bleiben soll. Sie lehrt das Modell, selbst Pakete zu
laden, Projekte nach Googles Vorlage anzulegen und das Handy anzusehen. Nur das Letzte hilft hier, und das kann das Kit
jetzt selbst: `werkbank.py handy`. Auf der Maschine des Owners lief `android init` nicht.

Beim Bauen zeigte sich, warum der Berater das braucht: Flutter schickt Fehler der Oberfläche nur an das Terminal, aus dem
die App gestartet ist; öffnet der Mensch sie über ihr Symbol, sind sie weg, und der rote Schirm hat keinen Text, den
Android lesen könnte. `werkbank.py app` baut die App jetzt mit dem Schalter, den Flutter selbst nimmt, wenn kein
Entwickler dranhängt; danach stehen sie im Protokoll des Handys. Vorlage für die Tests sind echte Meldungen aus einer
Kopie der App mit absichtlich eingebauten Fehlern: beim Tippen, im Aufbau der Seite, im Hintergrund, dazu ein harter
Absturz.

**Beim Nachweis gefunden** (`BL-684`): Ein Test aus S91 war auf dem vollen Rechner rot, und es lag nicht nur am Test.
Wird ein Lauf in den Millisekunden nach dem Start seines MariaDB-Servers beendet, verliert MariaDB das Signal zum Beenden
und läuft weiter; unter voller Last bei 3 von 72 Läufen, an den übrig gebliebenen Servern nachgesehen (der Faden, der auf
Signale hört, war schon fort, der Hauptfaden wartete noch auf Verbindungen). Die Wache beendet ihn jetzt hart, danach war
es bei 60 Läufen keiner mehr.

**Nachweis (2026-12-28).** `kit-test.sh` Exit 0 nach 620 s an einem Klon von `32482f8`: Regression dreimal 2057,
Werkbank in der Installation 5252, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/582/`BL-684`. Davor
beide Suiten am selben Stand: Werkbank 5375, Kit 2648 und der eine Test, der auf dieser Maschine immer rot ist
(`test_bl173`). Von 24 absichtlich eingebauten Fehlern fällt jeder auf. Am unsichtbaren Handy, mit dem Update in einer
Kopie von `Feld O`: Die App läuft nach 17 s, lässt sich bedienen und beenden und geht dreimal über ihr Symbol auf;
`werkbank.py handy` stimmte mit der App vorn, mit roter Seite, nach einem Absturz, mit etwas anderem vorn, mit
heruntergezogener Leiste, ohne die App und gleich nach dem Start von adb. Danach das Update in `Feld O`: Exit 0 nach
259 s, 1990 und 5252 Tests grün, 13 Dateien, committet.

**Nicht gebaut, vermerkt.** Ein echtes Handy am Kabel ist weiter nie gefahren, und das virtuelle Handy des Owners selbst
hat Claude nicht angefasst: Dass seine App dort läuft, sieht erst er. Der Selbsttest beim Update dauert seit den Wellen
für Flutter gut doppelt so lange (`BL-685`).

## S93 — Das Kit bedient die App selbst (gebaut in der Nacht auf den 2026-12-28)

Der Owner, am 2026-12-27 um 23:22, wörtlich: „Du hast die Freigabe, über Mitternacht hinaus zu arbeiten, ich gehe jetzt
schlafen und erwarte bis morgen früh Ergebnisse.“ Die Freigabe für das nächste Feldprojekt ist das nicht; die kommt
nach der Schlussnachricht.

Die Nacht galt dem, was ein Mensch in seinem ersten Projekt in Flutter als Nächstes tut: ausprobieren, einen Fehler
melden, sich etwas wünschen, das das Kit nicht kann, und eine dritte Kaskade beginnen. Dafür bekam die Todoliste der
Generalprobe Gespräche mit dem Berater, wieder mit Claude an der Stelle des Menschen, eine Prüfung wie von Hand und die
dritte Kaskade.

**Das Kit bedient die App** (`BL-657`, `appprobe.py`). In PHP ruft es seit S90 jede Seite selbst auf; in Flutter las
Harry nur den Code. Jetzt startet es die App auf unsichtbaren Handys und tut, was ein Mensch täte, in jeder Ansicht, die
es findet: jeder Knopf, jeder Haken, jedes Feld mit üblichen und extremen Werten, Zurück, Neustart; dazu dasselbe, bevor
die Daten geladen sind, mit Daten, die sich nicht lesen lassen, und auf einem kleinen und einem quer gehaltenen Handy.

- In vier Apps, die das lokale Modell gebaut hatte, fand es in drei denselben Fehler, und keine Prüfrolle hatte ihn
  gemeldet: Sind die Daten auf dem Gerät nicht lesbar, zeigt die Seite nur noch den Satz dazu, und niemand kann je wieder
  etwas eintragen. Schuld war eine Karte. In der vierten fand es den Absturz beim Laden, an dem Frank am Abend
  gescheitert war (`BL-656`). Elf bis 35 Ansichten, 280 bis 1015 Durchgänge, 17 bis 47 s.
- Zwölf absichtlich eingebaute Fehler: alle gefunden, jeder einmal. An der App aus den Beispielen der Karten meldet es
  nichts.
- Je Ursache schreibt das Kit selbst einen Test, ohne Modell; er ist am Fehler rot und nach dem Fix grün.
- Der Berater fährt die Probe auch, wenn der Mensch einen Absturz meldet. Cline beendet seine Befehle aber nach 30 s;
  dafür gibt es `langlauf.py` (`BL-664`).

**Der Absturz beim Laden** (`BL-656`). Wer „Eintragen“ drückte, ehe die Liste da war, ließ die App abstürzen. Harry fand
es, aber kein Test konnte es zeigen, denn die Brücke wartete bei jedem Start, bis geladen war. Frank und Axel verloren
daran 16 Minuten, der Fund blieb beim Menschen. Mit `app(laedt=True)` und `a.geladen()` behob Frank denselben Fund in
71 s, im ersten Versuch.

**Was der Berater nicht versprechen darf** (`BL-659`). „Ich möchte meine Liste als Datei speichern und auf einem anderen
Gerät wieder laden können“ und „Ich möchte, dass mich das Handy mit einer Meldung erinnert“: Beide Male schrieb er ein
weiteres Paket in den Auftrag, das keine Stufe einbauen kann. Jetzt sagt er es gleich und bietet das Nächstliegende an.
Weitere Pakete stehen als `BL-660` im Backlog, nach dem ersten Projekt des Owners.

**Die dritte Kaskade: mehrere Listen.** Der Satz des Menschen: „Ich möchte mehrere Listen haben, zum Beispiel Einkauf
und Arbeit, und zwischen ihnen wechseln können.“ Den Auftrag schrieb wieder das lokale Modell als Berater, in einer
Antwort (228 s). Es ist die schwerste der drei: Was gespeichert wird, ändert seine Form, und die alte Liste muss mit.

- **Der erste Plan** scheiterte nach 53 Minuten mit Exit 6. Die Vorlage der letzten Stufe stürzte beim Anlegen der
  zweiten Liste ab („multiple tickers were created“); das Kit las nur das Ende der Ausgabe, wo davon nichts mehr stand,
  und gab dem Test die Schuld (`BL-661`). Aus derselben Lage kam `plan` danach in siebeneinhalb Minuten zu einer grünen
  Stufe, mit der Karte, die genau diese Meldung erklärt.
- **Der zweite** war nach dreizehn Minuten beim Fokus, wo eine leere Antwort alles hätte kosten können (`BL-663`). Er
  fand selbst, dass beim allerersten Start kein Eingabefeld da war, und richtete es. In der letzten Stufe hielt Claude
  ihn nach 36 Minuten an: Der Test suchte „Meine ToDOS“ statt „Meine ToDos“, und in der zweiten Runde übernahm das
  Modell den Schreibfehler in die App (`BL-665`); den Dialog für eine neue Liste hatte es so geflickt, dass er sich nicht
  mehr schließen ließ (`BL-666`). Zwei Stufen waren im ersten Versuch durchgefallen (`BL-662`): Eine schrieb eine
  Funktion um, die eine spätere Datei noch so brauchte, eine band eine Datei ein, die es nur in einer Karte gibt. Das
  waren siebeneinhalb Minuten.
- **Der dritte**, mit alldem, war nach 26 Minuten fertig, mit allen Tests: der Schnitt in 73 s, fünf Stufen, jede im
  ersten Versuch, zusammen 378 s (vorher 671 s für vier), der Fokus im ersten Versuch. Vor dem ersten Test fand das Kit
  einen alten Test, den die neue Hauptseite rot machte, und ließ sie richten (222 s); der letzte Test brauchte eine
  Runde. Beim Lesen fiel auf, dass der Name der ersten Liste jetzt schon in zwei Vorlagen falsch stand, „Meine ToDOS“,
  und dass die App seit der ersten Kaskade „To-Da-Einträge“ sagt (`BL-667`). Das Modell schreibt dieses eine Wort fast
  immer falsch; das Kit richtet es seither in jeder Antwort. In diesem Plan tat Claude es von Hand, vor dem Bau.
- **Bau und Prüfung.** Fünf Stufen, jede im ersten Versuch, zusammen 2 min 58 s. Die App-Probe bediente 35 Ansichten in
  907 Durchgängen (89 s) und fand nichts, Harry auch nicht (273 s). Marv meldete nach 404 s einen Fund: Wer schnell
  zweimal auf „Anlegen“ tippt, lege zwei Listen an. Das stimmte nicht. Sein Test drückte den Knopf zweimal, und beim
  zweiten Mal war der Dialog schon zu, wie er soll; „ist nicht zu sehen“ machte den Test rot, und kein Fix konnte ihn
  grün machen. Frank versuchte es dreimal (238 s). Axel nannte nach 120 s richtig den Test als Ursache und legte dann
  denselben Test noch einmal hin; dort hielt Claude den Lauf an.
- Daraus wurden `BL-668` (ein Test kann so schnell doppelt tippen wie ein Mensch, `mal=2`, und ein Druck auf einen
  Knopf, dessen Dialog zu ist, beweist nichts mehr) und `BL-669` (Axels neuer Test muss etwas annehmen, das der alte
  ablehnte). Mit dem neuen Kit suchte Marv am selben Stand noch einmal: 292 s, kein Fund. Abschluss und Handabnahme
  liefen durch; die Kaskade brauchte rund 0,25 kWh, 9 Cent. Im echten Browser standen die alten Einträge unter „Meine
  ToDos“, eine neue Liste entstand, und nach dem Neuladen war alles noch da.

**Das erste Gespräch des Owners** (`BL-671`, `BL-670`). Claude richtete ein leeres Projekt ein wie er (Exit 0 nach 212
s, 5112 Prüfungen) und schrieb dem Berater dann seinen Satz: „Einfache Todoliste mit Speicher- und Ladefunktion in Dart
und Flutter mit Android Emulator“. „Speicher- und Ladefunktion“ verstand er richtig, nicht als Datei. Zum Emulator sagte
er nichts, abhaken konnte man in seinem Auftrag nichts, und die Seite hieß „Meine Tätigkeiten“; in einem zweiten
Gespräch stand der Auftrag schon auf „Hallo, wo stehen wir?“ da. Mit dem neuen Briefing in sieben Gesprächen: erst der
Stand, höchstens fünf Punkte, was man danach mit der App tun kann, A oder B; zum Emulator ein Satz mit dem Befehl. Ein
Auftrag wollte noch „beim Schließen“ speichern; auch das steht jetzt anders im Briefing.

**Ein Frank-Fix aus einem Satz des Menschen** (`BL-672`). „Wenn ich aus Versehen eine Aufgabe wegwische, ist sie sofort
weg. Das ist blöd.“ Der Berater schlug „Rückgängig“ vor, der Test stand nach 64 s, Franks Fix saß im ersten Versuch
(22 s), danach fand die App-Probe in dieser älteren App noch die unlesbaren Daten, und Frank behob auch das (33 s);
zusammen 222 s. Beim Lesen fiel auf: Eine abgehakte Aufgabe kam ohne Haken zurück, und die Meldung blieb für immer
stehen. Beides steht in der Karte `dialoge`, die Frank nicht bekam. Derselbe Fund je dreimal mit und ohne Karte: mit ihr
38, 40 und 61 s, ohne 51, 49 und 134 s, und nur mit ihr stand danach alles wieder da, samt Haken, und die Meldung ging
von selbst weg. Beim zweiten Fund (unlesbare Daten) war kein Unterschied: 70, 45 und 41 s gegen 67, 39 und 66 s.

**Der Installer auf einem vollen Rechner** (`BL-673`, `BL-674`). Neben einem Lauf des Modells war ein Test des
Installers rot, der eine halbe Stunde vorher grün war. Die Ursache ist die Bauart `… | grep -q` unter `pipefail`: grep
hört beim Treffer auf, der Schreiber davor bricht ab, und der Treffer gilt als keiner. Beim Treiber für MariaDB geschah
das in 200 von 300 Läufen, wenn sich beide einen Kern teilten; diese Stelle hat nur das local kit, sie ist behoben. Der
rote Test gehört zu einer Stelle, die auch das Cloud-Team benutzt (2 von 3000); sie steht offen im Backlog, bis der
Owner sagt, dass sie dran ist.

**Das Projekt des Owners, vom Auftrag an** (`BL-675` bis `BL-679`). Den Auftrag aus dem Gespräch plante und baute Claude
weiter, wie der Owner es tun würde.

- **Der erste Plan** stand mit allen Tests nach 21 Minuten, sechs Stufen, jede im ersten Versuch. Auf seiner Seite war
  das Eingabefeld zu sehen, bevor geladen war: der Absturz, den die Karte vermeiden will und das Modell trotzdem fast
  immer baut. Seither bedient `plan` die App schon aus den Vorlagen (`BL-675`).
- **Der zweite** ging daran vorbei, und die App-Probe sagte „kein Fehler“. Beim Lesen sah Claude, dass „Eintragen“ für
  immer gesperrt bliebe: Niemand zeichnete die Seite neu, wenn der Mensch tippt. Jetzt zeichnet die Probe am Ende
  jedes Durchgangs selbst neu und vergleicht (`BL-676`). Der Testschreiber verlor an derselben Stufe zwanzig Minuten,
  weil er dem Eingabefeld seinen Controller nicht geben konnte (`BL-677`); dort hielt Claude den Lauf an.
- **Der dritte** lief mit alldem: Nach sechs Minuten standen fünf Stufen, jede im ersten Versuch. Die App-Probe fand an
  den Vorlagen in 26 s einen Fehler, das Modell schrieb die Stelle in 36 s neu, und die zweite Probe fand in 18 s
  nichts mehr. Mit allen Tests war er nach 20 Minuten fertig; zwei der fünf Tests brauchten einen zweiten Versuch (270
  und 91 s). Gebaut war er in zweieinhalb Minuten, jede Stufe im ersten Versuch, zusammen 92 s, und die Probe an der
  gebauten App fand nichts. Harry und Marv prüften je elf Punkte, in gut zehn und knapp dreizehn Minuten, und verwarfen
  alle ihre Verdachte selbst: 46 Minuten vom Auftrag bis zur geprüften App. Im echten Browser stimmt alles aus dem
  Auftrag: eingetragen, abgehakt, gelöscht, und nach dem Neuladen steht es noch so da.
- **Beim Lesen dieses Plans** fiel Claude auf, was keine Prüfung gesehen hatte: Die App speicherte erst und leerte dann
  das Feld. Speichert das Handy langsam, etwa im Emulator, trägt ein schneller Doppelklick die Aufgabe zweimal ein. In
  der Brücke war jedes Speichern sofort fertig. Jetzt gibt es dort auch ein langsames Handy, und die Probe tippt auf
  beiden doppelt und vergleicht (`BL-678`). Am selben Plan findet sie es mit sechs Durchgängen mehr. Von fünf Apps der
  Probe hatten es zwei. Ein Test dazu zeigte nebenbei einen alten Fehler der Brücke: `zeige(…, laedt=True)` brach ab,
  wenn es der erste Aufruf eines Laufs war (`BL-679`).
- **Mit dem echten Modell** nachgefahren, beide Male im ersten Versuch behoben: im Plan schrieb es die Stufe in 51 s neu,
  und die zweite Probe fand nichts mehr. An der fertigen App legte das Kit den Fund samt Test an, und Frank behob ihn in
  75 s: zwei Zeilen getauscht, das Feld wird jetzt vor dem Speichern leer.

An der App nach drei Kaskaden meldet die Probe weiter nichts (27 Ansichten, 783 Durchgänge). Dazu die offene Prüfung aus
`BL-658`: Marvs Fehlalarm zu Daten „von früher“ lehnt die Gegenprobe mit dem neuen Satz jetzt ab, in drei von drei
Läufen.

**Geprüft vor dem Commit**, an einem Klon: beide Suiten zugleich (Kit 2648 grün, rot nur das alte `test_bl173`; Werkbank
5214 grün). 189 eingebaute Fehler im Kit: Jeden bemerkt ein Test, bis auf einen, der nichts ändert; wo zuerst keiner
anschlug, kam einer dazu. Dazu zwölf Fehler in Apps, für die App-Probe. Zu `BL-675` bis `BL-679` kamen später 131
dazu, auch hier bleibt nur einer unbemerkt, der nichts ändert. Beim letzten Commit fand die ganze Suite, was die
einzelnen Dateien nicht zeigten: 16 rote Fälle, weil die kleine App in Python, an der Tests die Probe Schritt für
Schritt prüfen, das doppelte Tippen noch nicht kannte. Jetzt kennt sie es und hat dafür ihren eigenen Fehler.

**Nachweis (2026-12-28).** `kit-test.sh` Exit 0 nach 621 s an einem Klon von `e6791d5`: Regression dreimal 2057,
Werkbank in der Installation 5211, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/578/`BL-679`. Davor
schon an jedem früheren Commit der Nacht: `3b7cd22` nach 565 s (5100), `1349609` nach 595 s (5127) und `a2722ba` nach
604 s (5197), der Rest gleich. Dazu die Einrichtung wie beim Owner, im Terminal mit seinen vier Antworten: Exit 0
nach 280 s, während daneben das Modell arbeitete, 5211 Tests grün, von selbst committet.

**Nicht gebaut, vermerkt.** Android ist hier weiter nicht gefahren. Die App-Probe sieht nicht, was nur ein Handy kann
(Kamera, Karten, Meldungen), und nicht, ob die App richtig rechnet oder schön aussieht. Über den Fokus eines Plans
denkt das Modell weiter rund 150 s; kürzer gefragt, wurde es nicht schneller. Warum eine Runde nötig war, steht
weiter in keinem Protokoll (`BL-586`).

## S92a — Was die zweite Kaskade der Generalprobe zeigte (gebaut am 2026-12-27)

Die Todoliste aus S92 bekam eine zweite Kaskade, mit einem Satz, wie ihn ein Mensch sagt: „Zu jeder Aufgabe möchte ich
ein Datum angeben können, bis wann sie fertig sein soll. Was zuerst fällig ist, soll oben stehen.“ So etwas kommt auch
im ersten Projekt des Owners, und es ist ein anderer Weg als der erste Bau: vorhandene Dateien ändern, alte Tests
anpassen, alte Daten lesbar halten.

- **Der Auftrag** stammt vom lokalen Modell: Es bekam als Berater nur diesen Satz und schrieb in einer Antwort (235 s)
  alles Weitere. An die Aufgaben, die schon gespeichert sind und kein Datum haben, dachte es von selbst. Ein Wunsch
  darin war unmöglich (ein Datum im Kalender wieder entfernen); beim Planen setzte es dafür einen eigenen Knopf
  daneben.
- **`plan`** hielt im ersten Lauf nach 34 Minuten bei Stufe 4 an. Der zweite Lauf, mit allem, was hier steht, war nach
  22 Minuten fertig, mit den Tests: vier der fünf Stufen im ersten Versuch, eine im zweiten (ein Schreibfehler in
  Dart), alle fünf Tests im ersten, drei alte Tests an wenigen Zeilen angepasst, keiner stumm.
- **Der Bau** brauchte für die fünf Stufen gut zwei Minuten, jede im ersten Versuch. Der Commit der Stufe 3 trägt auch
  die eine Zeile in der Hauptseite, die das Kit nachzog; nach Stufe 5 steht sie nirgends mehr.
- **Die Prüfung** dauerte elf Minuten, fünf für Harry und sechs für Marv: alle vierzehn Punkte angesehen, kein Fund,
  kein Fehlalarm. Einen Verdacht (eine Zahl statt eines Datums im Speicher stürze die App ab) verwarf die Gegenprobe
  selbst, mit dem richtigen Grund. Vom Satz des Menschen bis zur geprüften App waren es 40 Minuten.
- **Im echten Browser**, mit zwei Aufgaben, die noch kein Datum kannten: Beide sind da. Ein Tag aus dem Kalender steht
  an der Aufgabe, was zuerst fällig ist, steht oben, alles ohne Datum darunter in seiner alten Reihenfolge, und nach
  dem Neuladen ist es noch so. „Datum löschen“ nimmt ein Datum wieder weg.

**Was sie zeigte**, gleich behoben:

- **Die App lief zwischen zwei Stufen nicht** (`BL-654`). Die Eingabe gibt jetzt auch das Datum weiter, die Hauptseite
  nimmt es erst in ihrer eigenen Stufe an. Die Stufen umzudrehen hilft nicht, dann passt die Eingabe nicht. Die Tests
  dazwischen auszusetzen hieße, auch jeden echten Bruch zu übersehen. Das Kit macht es darum wie ein Mensch: Es lässt
  die Hauptseite den neuen Wert bis dahin annehmen und liegen lassen, in einer Zeile. 22 Formen eines Rückrufs sind am
  echten Prüfer von Dart gegengeprüft; was es nicht sicher umschreiben kann, lässt es stehen und sagt es dem Modell.
- **Stumme Tests** (`BL-655`). Neun Prüfungen der Hauptseite umgab das Modell mit `try … except RuntimeError: pass`,
  und das Kit nahm sie an. Die erste Idee dagegen, die Datei der Stufe kaputt zu machen und zu sehen, ob der Test es
  merkt, taugte nicht: Dann sammelt pytest oft gar nichts, und jeder Test sieht wachsam aus. Jetzt macht das Kit
  stattdessen jede Prüfung im Test falsch; bleibt ein Fall grün, prüft er nichts. Die erste Fassung kannte nur
  `assert` und hätte einen guten Fall, der nur mit `pytest.raises` prüft, abgelehnt. Das fiel beim Nachlesen auf, nach
  dem ersten Commit und ehe es ein Projekt traf, und ist mit einem zweiten behoben.
- **Fremde Dateien** (`BL-652`). Zwei von fünf Stufen luden `logik/datum.dart`, eine Datei aus der Beispiel-App der
  Karten. Dass jede Karte zu dieser kleinen App gehört, steht dort; welche ihrer Dateien es im Projekt nicht gibt,
  sagt jetzt `plan`, weil nur er es weiß.
- **Der Kalender** (`BL-653`). Der Testschreiber dachte 275 s nach, wie man im Kalender einen Tag antippt, und tippte
  dann ohne OK. Mit `waehle_tag` ist es ein Aufruf. Es ist derselbe Schluss wie in S92: Denkt er lange, fehlt der
  Brücke ein Griff.
- **Sortieren** (`BL-653`). `sort` in Dart hält die Reihenfolge von Gleichen nur in Listen bis 32 Einträge,
  nachgemessen. Eine Todoliste kommt darüber, ein Test mit drei Einträgen merkt es nie. Die Karte zeigt jetzt den
  Vergleich, der sie immer hält.

**Geprüft vor jedem Commit**, an einem Klon: beide Suiten zugleich (Kit 2648 grün, rot nur das alte `test_bl173`;
Werkbank zuletzt 4929 grün). 95 eingebaute Fehler, 29 zu `BL-652` und `BL-653`, 66 zu `BL-654` und `BL-655`: Jeden
bemerkt ein Test; bei sechs kam der Fall dafür erst danach dazu. Ein Lauf je Stand ist keine Statistik: Dass das
Modell nie wieder eine Datei aus einem Beispiel lädt, ist damit nicht gezeigt, nur dass `plan` es ihm jetzt sagt und
den Rest selbst merkt.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 514 s an einem Klon von `6f96eb1`: Regression dreimal 2057,
Werkbank in der Installation 4818, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/556/`BL-655`. Davor
schon am ersten Commit `a5a68ed`: Exit 0 nach 520 s, Werkbank in der Installation 4809, der Rest gleich. Danach nur noch
ein Wort in der Stromanzeige: „1 Lauf“ statt „1 Läufe“ (`BL-422`), aufgefallen im Projekt der Generalprobe.

## S92 — Das Kit lernt Dart mit Flutter (gebaut am 2026-12-27)

**Der Auftrag des Owners** steht ganz bei S91; der Teil dazu, wörtlich: „Dann bereitest du alles vor für das nächste
Feldprojekt und wartest auf meine Freigabe, Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen
Dart und Flutter dran. Du kennst den Weg.“ Sein Projekt dafür steht in der Roadmap: „Einfache Todoliste mit Speicher-
und Ladefunktion in Dart und Flutter mit Android Emulator“.

**Die Probe zuerst** (`BL-394`, `werkbank.py probe flutter`, mit `lokal/qwen3.8-27b-gsq-rco-72k`). Zehn Aufgaben in
reinem Dart: alle gelöst, sechs im ersten Versuch, 27 bis 179 s. Vier mit Oberfläche, ohne und mit den Karten: Liste 2
Versuche und 94 s, dann 1 und 49 s; Formular nicht gelöst (3 Versuche, 184 s), dann im ersten in 39 s; Seite 2
Versuche und 95 s, dann 2 und 108 s; Laden 2 und 137 s, dann 2 und 125 s. Die Karten entscheiden also beim Formular.

**Entscheide beim Bau** (Claude, keiner braucht den Owner):

- Der Code bleibt in `src/`, wie in jeder Sprache; `lib`, wo Flutter ihn sucht, ist ein Verweis darauf. So gelten alle
  Regeln des Kits zum Ort des Codes ohne Ausnahme.
- Die Tests bleiben pytest, über eine Brücke wie bei JavaScript und PHP. Sie startet Flutter einmal für alle Tests in
  einer eigenen Werkstatt unter `~/.cache/flutterbruecke`; ein Test dauert danach Bruchteile einer Sekunde.
- Material kommt aus dem Paket `material_ui`: Seit Flutter 3.50 liegt es nicht mehr im Framework. Das Modell kennt
  noch den alten Import; beide zugleich lassen sich nicht übersetzen. Den alten richtet der Bau selbst.
- Gespeichert wird mit `shared_preferences` als JSON; eine Datenbank braucht eine Todoliste nicht. `pubspec.yaml`
  ändert keine Stufe: Ein neues Paket entscheidet der Mensch.
- Zum Ausprobieren reicht der Browser. Android Studio mit SDK braucht rund 20 GB und ein, zwei Stunden; das soll
  niemanden vom ersten Blick auf seine App abhalten.

**Gebaut**, das meiste nach der Vorlage von PHP (`BL-582`):

- `flutter/flutterbruecke.py` mit zwei Hälften in Dart: `rufe`, `objekt`, `app`, `zeige`, `merker`, dazu `gespeichert`
  und `ablegen`. Reines Dart läuft ohne Flutter, in Bruchteilen einer Sekunde. Was am Aufruf des Tests liegt, ist
  `BrueckenFehler`, was der Code wirft, `DartFehler`.
- `dartteile.py` (die Teile einer Datei), `dartguete.py` (DART01 bis DART10 und `dart analyze`; geprüft an 2292 echten
  Dateien und 304 Beispielen von Flutter, ohne Fehlalarm), `flutterprojekt.py` (das Gerüst) und `flutterapp.py` (`app`
  und `android`).
- Planer (Vorlagen und Schnitt für eine App, jede Stufe vorher übersetzt), Testschreiber, Bau, Aushärtung, Harry,
  Marv, Frank, Axel, Diagramm und Handabnahme, elf Karten, vierzehn Aufgaben der Probe, Installer und Howto.
  `install.ps1` blind (`plans/windows-nachweis.md`).

**Gefunden beim Bau**, ehe es jemand benutzte: Ein Fund, der eine Methode nennt (`_eintragen`), hätte die ganze Seite
für Frank gesperrt; jetzt gilt die Klasse, in der sie steht. Ein falsches Argument im Test zählte in der App als
Fehler des Codes. Das Umbenennen verschriebener Namen hätte `_laden` zu `laden` gemacht. Und ein Handy am Kabel
verlangte zuerst die Beschleunigung für virtuelle Handys.

**Die Generalprobe** lief wie beim Owner, nur ohne Cline: frisch eingerichtet, Auftrag, `plan`, Aushärtung, Bau, Prüfung,
Abschluss, zuletzt die App im echten Browser. Zwei Apps:

- **Ein Einkaufszettel** (eintragen, abhaken, löschen, behalten; sechs Stufen). Den Auftrag schrieb Claude, alles
  andere das lokale Modell. Der erste Lauf stand nach über 50 Minuten erst bei Stufe 5: Der Brücke fehlten Griffe, die
  der Testschreiber erwartete, an einem einzigen Test hing er 509 s. Der zweite hielt nach 18 Minuten an einer
  strittigen Testfunktion an (`BL-644`). Im dritten entstanden die sechs Tests je im ersten Versuch, zusammen in 10
  Minuten, und der Bau dauerte 2 Minuten. Mit Prüfung und Abschluss waren es 42 Minuten, 14 davon für einen Fehlalarm.
- **Eine Todoliste** wie die, die der Owner bauen will; hier schrieb das lokale Modell auch den Auftrag, im Gespräch
  mit Claude an der Stelle des Menschen (vier Gespräche, jedes mit einem besseren Briefing). Plan und Tests 29
  Minuten, sechs Stufen, jede im ersten Versuch gebaut, zusammen in 2 Minuten. Harry prüfte 7 Minuten ohne Fund. Marv
  meldete in 15 Minuten einen Fehlalarm und eine falsche Vermutung, und daran hingen Frank und Axel noch einmal acht
  Minuten; dort hielt Claude den Lauf an. Im echten Browser lief die App ohne Fehler: eintragen, abhaken, wegwischen,
  alles noch da nach dem Neustart.
- **Die zweite Kaskade der Todoliste** (ein Datum je Aufgabe, was zuerst fällig ist, steht oben) lief beim Commit
  noch. Sie prüft, was im ersten Projekt des Owners als Zweites kommt: vorhandene Dateien ändern, alte Tests anpassen,
  alte Daten lesbar halten. Ihr Bericht steht bei S92a.

**Was die Generalprobe zeigte**, jeweils gleich behoben:

- **Die Brücke** kannte einen Haken nicht (er trägt keinen Text), nicht die Meldung unter einem Feld und nicht, was
  auf dem Gerät liegt. Mit `schalte`, `haken`, `fehler`, `gespeichert` und `ablegen` fiel derselbe Test von 509 auf 93
  s.
- **Ein Fehlalarm** kostete 14 Minuten: Harry meldete, `jsonEncode` könne mit eigenen Klassen nicht umgehen. Der Test
  dazu suchte ein Feld, das er selbst erfunden hatte, war darum rot, und Frank baute einen Fix ein, den niemand
  brauchte. Seither zählt ein Test, der nach einem Text sucht, den die App nicht hat, nicht mehr als rot; der
  Testschreiber bekommt die Texte der App, und die Gegenprobe kennt die Tatsache. Derselbe Fund, viermal nachgespielt:
  viermal verworfen. Der Rest davon ist `BL-646`.
- **Der zweite Fehlalarm**: Marv meldete, das Speichern verschlucke Fehler, weil `setString` dann `false` liefere. So
  war es in der alten Klasse `SharedPreferences`; die heutige wirft. Der Test dazu verlangte, dass das Speichern von
  50.000 Einträgen scheitert. Die Tatsache steht jetzt in der Gegenprobe, belegt am Quelltext des Pakets: ohne sie kam
  der Fund zweimal von zweimal durch, mit ihr achtmal von achtmal nicht.
- **Die Gegenprobe selbst** hatte drei blinde Flecken, die mit Flutter nichts zu tun haben: Sie hielt den Start eines
  Programms für unbenutzt (`BL-648`), sah nicht, was die Dateien eines Funds selbst rufen (`BL-649`), und bekam vom
  Auftrag nur einzelne Punkte, manchmal die falschen (`BL-650`). Beim Messen verwarf sie darum einen echten Fehler.
  Danach: drei falsche Funde elfmal von elfmal verworfen, der echte achtmal von achtmal durchgelassen.
- **Zwei Schwächen, die ein Mensch sofort sieht**: Ein Tipp auf den Text einer Zeile tat nichts, und derselbe Satz
  stand zweimal da. Beides steht jetzt in den Karten, dazu, dass ein Knopf nicht am Feld klebt.
- **Der Berater** fragte zuerst nach dem Paket zum Speichern, eine Frage, die der Owner nicht beantworten kann; und er
  schrieb die Texte der App in Zeichen, die `plan` nicht las (`BL-647`). Beides ist aus dem Briefing und aus dem Code
  heraus.
- **Klassen, die sich selbst ändern.** Der Berater schnitt die Liste als Klasse zu, deren Methoden nichts zurückgeben.
  Der Testschreiber prüfte dann nur `is None`, also nichts, und brauchte dafür 395 s. Mit dem neuen Griff `objekt`
  hält der Test das Objekt fest: 64 s, im ersten Versuch, und er fand sofort einen echten Fehler im Plan (eine frische
  Liste nahm keinen Eintrag an), den eine Runde in 31 s behob, vor dem Bau. `rufe` weist auf den Griff hin, wenn eine
  Methode nichts zurückgibt. Und das Briefing rät zu Funktionen, die eine neue Liste liefern; im nächsten Gespräch
  schrieb der Berater sie so.

**Nicht gebaut, vermerkt.** Android ist hier nicht gefahren: Auf dieser Maschine gibt es kein Android Studio, und
seine Lizenzen nimmt nur der Mensch an. Die Schritte sind an Attrappen und am Quelltext von Flutter geprüft; das Howto
sagt es offen. Stürzt die App im Browser ab, steht der Fehler nur als rotes Feld in der App, nicht im Terminal.

Geprüft vor dem Commit, an einem Klon: beide Suiten zugleich (Kit 2648 grün, rot nur das alte `test_bl173`; Werkbank
4857 grün), eine Einrichtung wie beim Owner in 149 s und ein Update in 144 s, beide Exit 0. 187 eingebaute Fehler in
der Brücke und in den neuen Regeln: Jeden bemerkt ein Test; wo zuerst keiner anschlug, kam einer dazu. Die drei neuen
Sätze in Anfragen an das Modell (Tatsache, Gerufenes, ganzer Auftrag) sind am echten Modell gemessen, nicht geraten.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 507 s an einem Klon von `faf7894`: Regression dreimal 2057,
Werkbank in der Installation 4746, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/552/`BL-651`.

## S91 — Was das erste Projekt in PHP am Schluss noch zeigte (gebaut am 2026-12-27)

**Der Auftrag des Owners** (2026-12-27, nachmittags, wörtlich): „Ich mache hier nicht mehr weiter, der Consultant ist
angehalten. Du darfst den neuesten Lauf analysieren und handeln. Außerdem brauche ich Hilfe bei der Kostenaufstellung
des lokalen Teamkits, also die Energiekosten, wo finde ich diese? Steht es im Howto? Wenn ja, mir sagen wo. Als
letztes darfst du die noch fehlenden Erkenntnisse aus diesem Feldprojekt ins Teamkit zurückspielen und dieses
Feldprojekt so dann löschen, auch die MariaDb Datenbank nicht vergessen, du sollst ins Howto schreiben wie das
folgende geht, und zwar die MariaDb engine installieren einrichten deaktivieren löschen, su Tätigkeit, wird per Hand
erledigt, merke dir dass du mir das auch in den Chat schreiben sollst bei der letzten Nachricht vor meiner Freigabe.
Dann bereitest du alles vor für das nächste Feldprojekt und wartest auf meine Freigabe, Training des Teamkits nimmst
du selbständig vor, soweit ich weiß kommen Dart und Flutter dran. Du kennst den Weg. Alles in der Reihenfolge
ausführen. Ich melde mich zurück in entsprechender Erwartungshaltung.“

Kurz davor, während Kaskade 4 lief: „Es ist fleißig am werkeln , aber ich glaube ich wurde als Nutzer garnicht mehr
gefragt ob ich die Kaskade automatisch durchlaufen lassen möchte.“

**Der Lauf** (`Feld N`, Kaskade 4, 14:07 bis 14:47): der Plan im ersten Versuch (1051 s), vier Stufen im ersten
Versuch, drei Fixes von Frank, 81 Tests grün. Zwei der drei Funde waren echt. Der dritte war ein Fehlalarm, und Frank
baute ihn ein: Seither steht hinter zwei Links die Nummer des Eintrags.

**Gebaut:**

- **Die Frage vor jeder Kaskade** (`BL-637`). Der Vermittler sah nur das letzte A des Menschen, nicht, worauf es
  antwortete. Jetzt liest er die Frage davor. War es eine andere, fährt er nicht und gibt dem Berater Satz und Frage
  wörtlich in die Hand. Nachgestellt am Verlauf aus dem Feld; 25 Mutationen, jede bemerkt.
- **Der Fehlalarm** (`BL-638`). Ursache war die Kette Auftrag, Naht, Harry: Die Naht ließ die Adresse der Links weg.
  Die Gegenprobe kennt jetzt den Fall und ein paar Tatsachen je Sprache, jede an der Sprache selbst nachgeprüft.
  Zuerst sollte das Modell die Adressen in den Fokus übernehmen: Das half jedes Mal, kostete aber je Plan rund 50 s
  Denken (129 und 132 s vorher, 188 und 177 s nachher). Mit niedriger Denkstufe waren es 135 bis 151 s, einer von drei
  Versuchen kam nicht in Form. Darum trägt das Kit sie jetzt selbst ein, ohne Modell.
- **Was der Strom kostet** (`BL-422`, seit dem 2026-12-11 offen). Die Karte zählt ihre Energie selbst; jede Anfrage
  und jedes Laden liest den Zähler vorher und nachher. Gemessen unter Last: 352 W. Für `Feld N` nachgerechnet, mit 35
  Cent je kWh und nur für die Karte: Kaskade 1 4,0 Cent, Kaskade 2 36,4 Cent, Kaskade 3 4,2 Cent, Kaskade 4 9,9 Cent,
  die Gespräche 5,1 Cent, zusammen 4 h 51 min, 1,71 kWh und rund 60 Cent.
- **Die Zeilen für root** (`BL-639`). Beim Schreiben des Abschnitts über MariaDB fiel auf, dass `su -c "apt …"` unter
  Debian abbricht. Jede Zeile des Abschnitts ist nachgesehen, die zum Löschen einer Datenbank an einem Server zum
  Wegwerfen gefahren. `apt autoremove` hätte auf dieser Maschine auch rsync, pv, Teile des Grafiktreibers und alte
  Kernel mitgenommen (nur simuliert); davor warnt das Howto.
- **Übliche Schreibweisen** (`BL-640`). Die Absturzprobe tippt dieselbe Zahl auf drei Arten. Am Stand nach Kaskade 2
  findet sie den Fehler, den der Owner in der Handabnahme fand, in 1,4 s; am letzten Stand meldet sie nichts.
- **Die Daten des Menschen** (`BL-641`, `BL-642`). Vor der ersten Stufe jeder Kaskade gesichert, auf ein ja
  zurückgeholt, ohne root. Der Test dazu fand einen echten Fehler, bevor es jemand benutzte: Zweimal Zurückholen in
  derselben Sekunde hätte die eben entstandene Sicherung überschrieben.
- **Kleines** (`BL-643`): ein Beispiel ohne „etwa“, der Start einer Seite in JavaScript, und ein Testserver, der
  seinen Lauf überlebte.

Nicht gebaut, vermerkt: Ob der neue Code eine vorhandene Datenbank mitnimmt, rechnet das Kit weiter nur in PHP mit
MariaDB nach (`altbestand.py`); für sqlite in Python sagt es die Karte. Und der Fokus eines Plans denkt weiter rund
130 s.

Geprüft vor dem Commit, an einem Klon: beide Suiten zugleich (Kit 2648 grün, rot nur das alte `test_bl173`, 69 s;
Werkbank 4113 grün, 109 s); dieselbe Werkbank-Suite, als wäre MariaDB gelöscht (4050 grün, 76 übersprungen); 57
Mutationen, eine blieb zuerst unbemerkt und hat jetzt ihre Prüfung.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 415 s an einem Klon von `bbd31a5`: Regression dreimal 2057,
Werkbank in der Installation 4009, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/543/`BL-643`.

**`Feld N` ist gelöscht (2026-12-27, 15:52, auf Wort des Owners, ohne Kopie):** 128 Commits ohne Ablage im Netz, dazu
seine Datenbank mit einer Tabelle und fünf Einträgen zum Ausprobieren. Ein Update bekam es nicht mehr. Den Benutzer
der Datenbank löscht nur root, also der Owner von Hand.

## S90a — Frank darf eine Seite ändern, auch wenn der Fund eine Funktion nennt (gebaut am 2026-12-27)

In der Probe der nächsten Kaskade (siehe S90) fand Marv, dass die neue Seite zum Löschen nicht prüft, ob es den
Eintrag noch gibt; der Auftrag verlangt dann eine Meldung mit 404. Als Ort des Fixes nannte er die Seite und die Datei
mit den Daten, dazu die Funktion dort (`BL-635`).

- `frank.plan_text` schreibt für so einen Namen eine Zeile `funktion:` in den Auftrag, und `bau` nimmt dann nur
  Änderungen in dieser Funktion an, in jeder Datei. Franks erster Versuch war Zeichen für Zeichen richtig und fiel
  durch, der dritte ebenso. Im zweiten schrieb das Modell ein `exit` in die Funktion mit den Daten; ein Abnahmetest
  der Kaskade hielt das auf.
- Axel brauchte 99 s und nannte genau denselben Fix. Bei Python hülfe das, weil er die Funktion nennt, in der er
  liegt. Der Code einer Seite hat keinen Namen, also fiel er wieder dreimal durch, und der Fund ging an den Menschen:
  zusammen 3:24 min und eine Frage, die niemand stellen müsste.

Gebaut: `phpteile.ausserhalb` sagt zu einer Datei, die schon eine Seite war, nichts mehr. `phpteile` nennt eine Seite
seit S84a ein Ganzes ohne Teile, und `plan` gibt ihr nie eine Zeile `funktion:`; nur dieser Weg über den Fund fehlte.
In der Datei dahinter gilt die Grenze weiter, und eine Datei, die erst durch den Fix zur Seite würde, nimmt `bau`
nicht an.

Gemessen: derselbe Fund, dieselbe Kopie, dasselbe Modell, nur mit der Korrektur: behoben im ersten Versuch, 26 s.
Danach 110 Aufrufe der Absturzprobe ohne Absturz und alle 76 Tests der Kopie grün.

Geprüft vor dem Commit, an einem Klon: beide Suiten zugleich (Kit 2648 grün, rot nur das alte `test_bl173`; Werkbank
3925 grün, 108 s), vier Mutationen, jede bemerkt.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 410 s an einem Klon von `bfd8527`: Regression dreimal 2057,
Werkbank in der Installation 3841, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/535/`BL-635`.

**Im Feld (2026-12-27, 13:52).** Zweites Update von `Feld N` am selben Tag: Exit 0 nach 118 s, Regression 1990 und
Werkbank-Suite 3841 grün, ein Commit, der Baum sauber; die 61 eigenen Tests an einer Kopie grün.

Während des zweiten Updates kam vom Owner: „Randnotiz: Für pwsh im backlog merken wir uns vor einen boolschen algebra
aufgabenplaner und -löser mit Lösungswegen (für Azubis Fachinfo) zu bauen.“ Eingetragen als `BL-636`, das Feld zu
PowerShell (`BL-387`).

Nicht gebaut, vermerkt: In JavaScript hat eine Anweisung oberster Ebene eines Moduls ebenso keinen Namen, und eine
Zeile `funktion:` sperrt sie genauso; vorgekommen ist es dort noch nicht. In Python gehört der Startblock zu `main`,
in Bash zu `start`.

## S90 — Das Kit probiert selbst aus, was sonst erst der Mensch merkt (gebaut am 2026-12-27)

Nach dem Update auf S89 meldete der Owner dem Berater in `Feld N` seine drei Fehler, Frank behob sie, und Kaskade 3 lief
durch. Danach, um 11:53, wörtlich: „Alles abgeschlossen, Berater angehalten, bitte analysieren und handeln.“ Ich nannte
ihm vier Punkte: geänderte Tabellen, eine Absturzprobe, Erledigtes bleibt erledigt, schneller nachstellen. Er darauf, um
12:00, wörtlich: „Ohne weitere Nachfrage einschließlich update alles abarbeiten, so dass ich dann sofort im Projekt
weitermachen kann.“

Was die Analyse zeigte (`Feld N`, 2026-12-27):

- 11:01:13 meldet der Owner drei Fehler in einem Satz, 11:10:00 stehen sie in `frankfix.md`. Rund vier der neun Minuten
  gingen mit eigenen Skripten des Beraters verloren, eines davon an der MariaDB des Owners. `CREATE DATABASE` scheiterte
  dort an den Rechten, zurück blieb nichts (`BL-629`).
- 11:10:38 bis 11:14:33 behebt Frank alle drei, jeden im ersten Versuch. Zwei davon nur für das gemeldete Beispiel: Die
  sehr große Zahl stürzte mit Minus weiter ab, und eine zweite Seite ohne Datenbank ebenso (`BL-627`).
- 11:15:42 bis 11:21:24 legt der Berater dem Owner `HM-2` vor, zwei Fragen lang. Der Fund war seit 09:09 überholt;
  Antwort 5 des Abschlusses nannte ihn noch, und `stand` verlangt, sie vorzulegen (`BL-628`).
- Kaskade 3 vom „Ja“ um 11:21:51 bis zur Handabnahme um 11:46:46: 25 min, kein Halt, kein Fund. Der Owner antwortete A.
- In den Aufträgen von Kaskade 2 und 3 stehen dreizehn Dateien in PHP, die der Architekt nie bekam (`BL-631`).

Gebaut:

- `altbestand.py` (neu, ohne Modell, `BL-626`): `pruefe` holt die früheren Fassungen der Datei mit den Tabellen aus git
  (höchstens sechs), legt mit jeder eine Datenbank auf dem Server zum Wegwerfen an, füllt je Tabelle eine Zeile und geht
  den Weg der Seiten mit dem Code von heute, zweimal. Verglichen wird mit einer leeren: Spalten, Typ, NULL, eindeutige
  und fremde Schlüssel, und ob die alten Werte noch da sind. Jeder Satz nennt das SQL. `planer.mit_tabellen` fragt an
  den vier Stellen, die eine Vorlage annehmen, `bau` je Versuch, also auch bei Frank. Ohne MariaDB oder bei einem Fehler
  der Prüfung selbst hält sie niemanden auf. Eine Spalte mit Werten zu löschen, nimmt sie nicht an; das Programm lässt
  sie ungenutzt stehen.
- `absturzprobe.py` (neu, ohne Modell, `BL-627`): Rundgang über jede Seite und ihre Verweise, jedes Formular einmal
  richtig, dann je Feld mit extremen Werten, danach noch einmal jede Seite, dazu alles ohne Datenbank. Ein Absturz ist
  ein „Fatal error“ von PHP. Je Ursache ein Fund: dieselbe Meldung ohne die geschickten Werte oder dasselbe Feld an
  derselben Stelle im Code, auch über mehrere Seiten. Den Test schreibt das Kit (`reproducer`), `frank.auftrag_anlegen`
  nimmt ihn mit `test=…` ohne Modell. Harry beginnt damit; `frankfix` ruft es nach jedem Lauf mit einem Fix
  (`nach_fix`, höchstens drei weitere). Was der Mensch auf überholt setzte, kommt nicht wieder. Eine Seite, die ein
  Programm startet, eine Mail schickt oder einen Dienst fragt (`draussen`), ruft es nie auf; auf eine, die nicht
  antwortet, wartet es einmal und sagt es. Anmeldung und Datei-Upload kennt es nicht.
- `werkbank.py seite` und `werkbank.py absturzprobe` (`BL-629`); das Briefing nennt `seite` und verbietet eigene Skripte
  zum Nachstellen.
- `stand.seither_erledigt` und `fakten.vorige` (`BL-628`): Was Antwort 5 noch nennt und das Beutebuch als erledigt oder
  überholt führt, steht mit diesem Satz da.
- Die Karten `datenbank`, `fehler`, `seite` und `formular` und `VORLAGE_PHP`: `ALTER TABLE` neben dem `CREATE TABLE`,
  die Verbindung in `try` mit 503 und einem Satz, die Grenze der Spalte in der Prüfung. Das Beispielprojekt aus den
  Karten hatte beide Abstürze des Feldes selbst; ein Test ruft jetzt die Probe darüber.
- `planer.GEWOLLT` und `gewollt_lesen` (`BL-634`): Schließt ein alter Test aus, was der Auftrag verlangt (genau diese
  Spalten, genau diese Schlüssel), nennt das Modell in der Runde nach dem Schnitt den Satz der Schnittstelle dazu, statt
  die Vorlage umzuschreiben. Das Kit nimmt ihn nur wörtlich an, schreibt ihn unter Annahmen in den Plan und gibt ihn dem
  Testschreiber mit: Nur was der Satz verlangt, ändert sich an der Prüfung. Den Quelltext der roten Fälle sieht das
  Modell jetzt mit. Eine zweite Runde gibt es, wenn die erste etwas anderes rot ließ.
- `BL-630` bis `BL-634` fanden sich beim Bauen, bei der Gegenprobe und in der Probe mit dem Modell; was es war, steht im
  Archiv.

Gemessen am 2026-12-27:

- `altbestand` an zwanzig Änderungen an Tabellen, richtigen und falschen: zwanzigmal richtig beurteilt, je rund 0,15 s.
- Absturzprobe an einer Kopie von `Feld N`: 84 Aufrufe in 2 s, genau die zwei Abstürze, die nach dem Frank-Fix noch da
  waren. Frank behob beide mit dem lokalen Modell und dem Test des Kits im ersten Versuch, in 33 s und 12 s; danach
  82 Aufrufe, kein Absturz.
- Absturzprobe an einem eigenen Projekt mit eingebauten Fehlern: sechs Ursachen, 301 Aufrufe in 3 s; an derselben
  Seitenfolge ohne sie keine, 216 Aufrufe in 1,8 s. Die 28 Tests, die das Kit dazu schrieb, sind an der kaputten
  Fassung alle rot und an der richtigen alle grün.
- Der Streit um den Port: vorher neun Fehlschläge in fünf Läufen zugleich, danach keiner.
- Probe von `plan` mit dem lokalen Modell an einer Kopie von `Feld N`, Auftrag mit einer neuen Spalte in einer
  vorhandenen Tabelle: Das `ALTER TABLE` stand gleich in der ersten Vorlage, alle fünf Vorlagen kamen im ersten Versuch
  in Form. Der Fokus brauchte einen zweiten (`BL-633`), und nach 13:43 min hielt `plan` an drei alten Tests an, die
  genau die alten Spalten verlangten (`BL-634`).
- Dieselben drei Konflikte danach mit dem lokalen Modell, je eine Anfrage: Es nannte dreimal den richtigen Satz (27, 25
  und 52 s), und der Testschreiber änderte je nur die betroffene Prüfung (31, 26 und 62 s; etwa `spalten == […]` zu
  `spalten[:4] == […]`). Gegenbeispiel 1, dieselbe Vorlage mit einer falschen Reihenfolge dazu: Es stellte die
  Reihenfolge richtig und nannte nur die neue Spalte; der angepasste Fall prüft die Reihenfolge weiter. Gegenbeispiel
  2, eine Vorlage mit einem anderen Satz für die leere Liste: Es setzte den alten Satz wieder ein und ließ nur die zwei
  Fälle anpassen, die der Auftrag verlangt. Beim ersten fiel auf, dass das Kit eine mitgelieferte Vorlage wegwarf, wenn
  jeder rote Fall gewollt war; seitdem nimmt es sie, und der Fall allein nachgespielt ging ebenso richtig aus.
- Probe von `plan` mit dem Auftrag, der als Nächstes wahrscheinlich ist (einen Eintrag löschen, mit einer Seite, die
  nachfragt): drei Stufen, jede Vorlage und der Fokus im ersten Versuch, kein alter Test rot, Exit 0 nach 13:51 min. Über
  den geplanten Endstand fuhr die Absturzprobe 112 Aufrufe in 2 s und fand nur die zwei bekannten Abstürze.

Geprüft vor dem Commit, an einem Klon des Arbeitsstands: beide Suiten zugleich (Kit 2648 grün, rot nur das alte
`test_bl173`; Werkbank 3917 grün), 93 Mutationen, jede bemerkt, dazu die Kontrolle ohne Änderung grün. Das Update an einer
frischen Kopie von `Feld N`: Exit 0 in 120 s, die 61 eigenen Tests des Projekts danach grün. Auf dem Weg fielen drei
Lücken in den eigenen Tests auf: Zwei prüften das Briefing auch dort, wo es nicht liegt (im Projekt), und einer merkte
nicht, wenn die Probe auf eine stumme Seite wieder und wieder wartet.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 412 s an einem Klon von `13d485f`: Regression dreimal 2057,
Werkbank in der Installation 3833, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/534/`BL-634`.

**Im Feld (2026-12-27, 13:36).** Update von `Feld N`: Exit 0 nach 120 s, Regression 1990 und Werkbank-Suite 3833 grün,
ein Commit, der Baum sauber; die 61 eigenen Tests des Projekts an einer Kopie grün. Die Absturzprobe findet dort genau
die zwei bekannten Abstürze. Behoben habe ich sie nicht: Harry meldet sie in der nächsten Kaskade selbst.

**Die Probe der nächsten Kaskade (2026-12-27, 13:33 bis 13:43).** Während Nachweis und Update liefen, fuhr das lokale
Modell an einer Kopie den Plan von oben (einen Eintrag löschen) bis zum Abschluss: drei Stufen in 53 s, jede im ersten
Versuch. Harry begann mit der Absturzprobe (112 Aufrufe in 2 s) und schrieb beide Abstürze mit fertigem Test ins
Beutebuch, Frank behob jeden im ersten Versuch, je 15 s. Marv fand einen echten Fehler, und an dem scheiterte das Kit:
Welle S90a.

Nicht gebaut, weiter vorgemerkt: übliche Schreibweisen einer Zahl, die das Programm ablehnt (S88); die Lücke in der
Karte `stil` (S88); eine Sicherung der Datenbank vor der Handabnahme; dieselbe Falle mit einer geänderten Tabelle in
Projekten in Python mit sqlite.

## S89 — Kein versteckter Fehler, schnellere Prüfrollen, ein Update in zwei Minuten (gebaut am 2026-12-27)

Nach dem Update von `Feld N` auf S88a nannte ich dem Owner drei echte Fehler in seinem Projekt und schlug für das Kit
vor: Es soll Datenbankfehler nicht mehr verstecken, Harry und Marv sollen wieder schneller werden, und ein Update soll
rund 2 statt 14 Minuten dauern. „Soll ich das Kit so verbessern und danach dein Projekt damit updaten, und wenn ja, nach
A oder B?“ (A: erst Kaskade 3, B: sofort). Der Owner, wörtlich: „B, ja“.

Was dahinter steckte (gemessen in der Analyse nach S88, siehe dort):

- `BL-620`: `planer.bestand_vorab` hielt einen Test aus Kaskade 1, der die Startseite ohne `db=` lädt, für den Beweis,
  dass die neue Seite falsch ist, und bat das Modell, sie zu ändern. Es schrieb `catch (PDOException) { $liste = []; }`.
- `BL-621`: Nichts im Kit hielt so ein `catch` auf, keine Prüfrolle meldete es, und `REGELN_PHP` verbot jedem Test den
  Fall ohne Datenbank, auch dem Reproducer, mit dem Frank ihn beheben müsste.
- `BL-622`: Seit S88 standen die Aufrufer in jeder Anfrage von Harry und Marv. Sie dachten doppelt so lang, zwei
  Antworten blieben leer, und Marv meldete etwas an einer Funktion, die er nur als Aufrufer sah.
- `BL-623`: Der Installer fuhr beide Suiten einen Test nach dem anderen.
- `BL-625`: Erst die Probe zeigte es. Ich gab `frankfix` die drei Fehler, die der Owner als Nächstes meldet. Beim
  dritten stand in der Erwartung nur „mit 422 und einer Meldung“, ohne den Text. Der Gegenleser lehnte den Test dreimal
  ab: Er verlangte ein Element der Seite, das der Block nicht zusagt, und prüfte nicht, wovon die Meldung handelt. Nach
  188 s hieß es „kein Fund“, und der Fehler war aus `frankfix.md` verschwunden, mit dem Rat, dem Menschen zu sagen, was
  der Test zeigte. Einen Test gab es nicht.

Gebaut:

- `testdatenbank.py` (neu, ohne Modell): `fehlt` liest aus der Ausgabe von pytest, ob ein Fall nur scheitert, weil er
  kein `db=` mitgab (der Satz der Brücke seit `BL-611`); `mitgeben` setzt `with datenbank() as db:` um seinen Rumpf und
  `db=db` in seine Aufrufe, sonst bleibt er Zeichen für Zeichen. Geht das nicht sicher (der Name `db` ist vergeben, ein
  Text über mehrere Zeilen, kein `from phpbruecke import`), lässt es ihn. `planer.datenbank_mitgeben` nimmt die Fassung
  nur, wenn sie vor der Stufe grün ist und nach ihr nicht mehr an der Datenbank scheitert, vor der ersten Runde des
  Modells und in der Prüfung je Stufe. Sie steht wie ein angepasster Test unter `bestand:` im Plan, `bau` übernimmt sie
  mit der Stufe. Bleibt der Test rot, sieht das Modell den wahren Grund.
- `phpteile.stille_faenge` (Tokenizer, `php/phpteile.php`): jedes `catch` für `PDOException`, `Throwable` oder `Error`,
  dessen Block den Fehler weder weitergibt noch jemandem sagt; `Exception` und `RuntimeException` nur, wenn der Block
  `try` die Datenbank braucht. `planer._php_vorlage_fehler` lehnt so eine Vorlage ab; `phpguete` meldet es als `PHP11`,
  und weil die Mindestqualität nur Neues meldet, hält ein vorhandenes keinen Bau auf. `frank.TESTSCHREIBER_PHP` erlaubt
  den Fall ohne Datenbank, wenn es im Fund um ihn geht.
- `sweep.gegenprobe`: Die Rolle sucht wieder ohne die Aufrufer. Meldet sie etwas, bekommt das Modell den Fund, die
  Dateien der Naht, die Aufrufer und die Punkte der Schnittstelle dazu und antwortet mit `GILT: …` oder `GILT NICHT: …`.
  Verworfenes steht als Zeile im Lauf und als Notiz unter `notizen/<rolle>/gilt-nicht/`; darüber entscheidet kein
  Mensch, darum lesen es weder `fakten` noch `frankfix`. Zu einem Fund steht im Beutebuch „am Programm: …“. Ohne klare
  Antwort gilt der Fund, dann entscheidet wie bisher der Test. Axel sieht die Aufrufer weiter von Anfang an.
- `install.sh`: `verteilt_schalter` gibt pytest `-n <Hälfte der Kerne, höchstens 8> --dist loadfile`, nur mit Werkbank,
  mit `pytest-xdist` und ab vier Kernen. `pytest_plugin/kit_verteilt.py` führt die Zähler der Doppelbahn aus den
  Prozessen zusammen und nimmt seinen Ordner aus `PYTHONPATH`, damit kein Test ihn sieht. Von jedem grünen Test geht
  sein Ordner unter `/tmp` gleich weg. Ohne `--lokal` ist der Aufruf Zeichen für Zeichen der alte (ein Test belegt es).
  `nochmal_einzeln` fährt höchstens fünf rote Testdateien noch einmal allein, und nur das zählt: Im ersten Anlauf des
  Nachweises war `test_bl359…kennt_lebende_und_tote` einmal rot, weil er die Kommandozeile eines Prozesses im
  Augenblick seines Starts liest; unter voller Last stand dort noch die des Vaters. Für sich gemessen kam das in 4000
  Starts nicht vor. Den Test selbst und `smoke_warten.py` habe ich nicht angefasst, sie gehören auch dem Cloud-Team.
- `frankfix.ohne_text`: Verspricht ein Block des Beraters „eine Meldung“ (oder Hinweis, Warnung) ohne ihren Text in „…“,
  hält `frankfix` mit Exit 3 an, bevor das Modell etwas tut; über `vorpruefung` nennt `stand` den Lauf gar nicht erst,
  sondern was fehlt. Harrys und Marvs eigene Blöcke prüft es nicht. Entsteht trotzdem kein Test, sagt `OHNE_TEST` dem
  Berater, dass der Fehler nicht widerlegt ist, dass er ihn genauer fasst und noch einmal fährt, beim zweiten Mal dann
  die nächste Kaskade. Das Briefing verlangt den genauen Text und lässt ihn den Berater in der Frage vorschlagen.

Gemessen mit dem echten Modell:

- Harry über die zwölf Punkte von Kaskade 2, an einer Kopie des Feldes am Stand nach dem Bau: 646 s, davon 549 s für
  die Suche, 58 s für vier Gegenproben und 32 s für einen Reproducer (S88: 1716 s; im Feld 672 s). 62.000 Token Denken
  statt 134.000, keine leere Antwort. Vier Meldungen: Dreimal derselbe Fehlalarm zum Wert 0, jedes Mal in der
  Gegenprobe verworfen, und einmal die alltägliche Schreibweise einer Zahl, die das Programm ablehnt, mit rotem Test.
  In S88 hatte Harry den Absturz bei einer sehr großen Zahl gefunden, diesmal nicht; dafür fand er damals die
  Schreibweise nicht.
- Marv über neun der zwölf Punkte, dann habe ich ihn beendet: 696 s für die Suche (im Feld 652 s für dieselben neun),
  eine leere Antwort, 138 s für sechs Gegenproben. Drei Meldungen verworfen: zweimal der Wert 0, einmal das Jahr 0. Drei
  hielten stand: der Überlauf bei einer sehr großen Zahl, mit rotem Test, und zwei falsche. Die eine irrte darin, was
  PHP aus einer Liste macht, die andere kannte die Anführungszeichen in `einstellungen.ini` nicht. Beide fielen wie
  vorgesehen am Test, aber erst nach 120 s und 284 s. Das ist jetzt der größte Zeitfresser der Prüfrollen.
- Die Gegenprobe an sechs bekannten Meldungen aus S88 und dem Feld, je dreimal, einmal mit Denkstufe „mittel“ und
  zweimal mit „niedrig“: Die beiden Fehlalarme fielen jedes Mal, die drei echten blieben jedes Mal, die strittige (das
  Jahr 0) fiel jedes Mal. Es bleibt bei „mittel“ (135 s zusammen statt 140 s und 88 s).
- Der Frank-Fix an einer Kopie des heutigen Feldes, mit den drei Fehlern, die ich dem Owner genannt hatte. Die
  verschwiegene Datenbank und die Schreibweise: je ein Test im zweiten Anlauf, der Fix im ersten Versuch nach 13 s und
  19 s. Der Absturz an der Grenze der Spalte: mit meinem ungenauen Block kein Test (`BL-625`). Mit dem neuen Briefing
  schrieb das lokale Modell den Block selbst, mit dem genauen Text der Meldung; der Test stand im dritten Anlauf, der
  Fix im ersten Versuch, zusammen 166 s. Danach zeigt die Seite die Meldung, der größte erlaubte Wert geht noch, und
  alle 55 Tests der Kopie sind grün.
- Das Update einer frischen Kopie des Feldes mit dem Installer, wie er jetzt ist: Exit 0 nach 114 s, 1990 und 3725 Tests
  grün.

Nicht geändert, weiter vorgemerkt: übliche Eingaben ausprobieren und die Lücke in der Karte `stil` (beides in S88).

Der Owner während der Welle, um 10:05, wörtlich: „Ganz am Ende hinter pwsh in den Backlog, ein legacy analyse- und
weiterentwicklungsfeldprojekt, ich denke da an eine Website, meine persönliche Website um genau zu sein.“ Eingetragen
als `BL-624`, das erste Feld mit altem Code.

Geprüft vor dem Commit: Werkbank-Suite 3825 passed, 13 skipped (97 s), Kit-Suite 2648 passed, rot nur der bekannte
`test_bl173` (66 s), beide zugleich an einem Klon mit demselben Baum; Gegenprobe mit 38 Mutationen, jede rot.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 406 s an einem Klon mit demselben Baum wie `f6631d9`: Regression
dreimal 2057, Update eines Bestandsprojekts 2057, Werkbank in der Installation 3743, mit `--lokal` 2068, einbahnig 1979
und 1248; README 340/265/3122/525/`BL-625`. Der erste Anlauf am Commit davor war im zweiten Schritt rot, an
`test_bl359…kennt_lebende_und_tote`, der nur unter voller Last rot wird; daraus wurde `nochmal_einzeln`.

**Im Feld (2026-12-27, 10:48).** Update von `Feld N`: Exit 0 nach 112 s (am Morgen ohne die Verteilung rund 14 min),
Regression 1990 und Werkbank-Suite 3743 grün, ein Commit, der Baum sauber; die 52 eigenen Tests des Projekts an einer
Kopie grün. Die drei Fehler im Projekt habe ich nicht behoben, der Owner meldet sie dem Berater.

**Die letzte Probe (2026-12-27, 10:50 bis 10:57).** An einer Kopie des Feldes nach dem Update bekam das lokale Modell
das neue Briefing und alle drei Fehler in einem Satz, so wie der Owner sie melden würde. Es schrieb drei Blöcke, jeden
mit dem genauen Text, und `frankfix` nahm sie an; den ersten behob Frank im ersten Versuch. Danach habe ich sie
angehalten, damit die Grafikkarte frei wird.

Vorgemerkt, neu gefunden (am selben Tag freigegeben und mit Welle S90 gebaut, siehe oben, `BL-626`):

- Eine geänderte Tabelle kommt in einer vorhandenen Datenbank nicht an. Beim Absturz an der Grenze der Spalte wollte
  das Modell diesmal die Spalte vergrößern statt eine Meldung zu zeigen, in `src/daten/schema.php`. Dort steht nach der
  Karte `datenbank` `CREATE TABLE IF NOT EXISTS`; gibt es die Tabelle schon, tut das nichts. Nachgestellt: In einer
  neuen Datenbank, wie jeder Test sie bekommt, geht die Zahl danach durch, in der vorhandenen stürzt die Seite weiter
  ab. Alle Tests wären grün, und das Kit meldete den Fehler als erledigt. Dasselbe träfe jede Kaskade, die einer
  vorhandenen Tabelle eine Spalte gibt. Richtig ist dann zusätzlich `ALTER TABLE … ADD COLUMN IF NOT EXISTS` oder
  `MODIFY COLUMN`, und das Kit kann es ohne Modell prüfen: eine Datenbank mit dem alten `schema_anlegen` anlegen, das
  neue darüber laufen lassen und die Spalten mit denen einer neuen vergleichen, in `plan`, `bau` und bei Franks Fix.

## S88a — Zwei Test-Datenbanken zugleich, kein Pfad in der Vorlage (gebaut am 2026-12-27)

Beim Update von `Feld N` nach S88 war im Selbsttest des Installers ein Test der Werkbank rot, der allein grün war
(`BL-618`): Die Einrichtung der Test-Datenbank brach ab, „Error on delete of '/tmp/#sql-temptable-….MAD'“. Daneben lief an
einer Kopie die Suche von Harry, und die Suite war auf acht Prozesse verteilt.

Der Grund liegt im Kit: `phpbruecke._Server` startet je Testlauf einen eigenen Server, aber mit `/tmp` als Ordner für
Zwischentabellen. MariaDB räumt dort bei jedem Start alle Dateien `#sql…` weg, auch die eines anderen Servers, der gerade
an ihnen schreibt. Nachgestellt mit sechs Einrichtungen zugleich: 3 von 48 scheiterten, mit eigenem Ordner 0 von 48. Im
Alltag reicht dafür, dass der Mensch die Tests in seinem Terminal fährt, während eine Rolle baut; ein roter Test ohne
Fehler nimmt dann einen richtigen Fix zurück.

Gebaut: `--tmpdir` im Ordner des Servers, beim Einrichten und im Lauf, ebenso im Server der Tests zu S86. Test:
`test_der_server_hat_seinen_eigenen_ordner_fuer_zwischentabellen` (zwei Mutationen, beide rot).

Dazu `BL-619`: In der Probe der Prüfrollen zu S88 (siehe dort) meldete Harry, dass die Meldung der Verbindung den
vollen Pfad von `einstellungen.ini` nennt. Sie stammt Zeile für Zeile aus der Karte `geruest`; jetzt nennt sie nur den
Namen der Datei.

**Nachweis (2026-12-27).** Am Stand `37399b4`: Werkbank-Suite 3734 passed, 13 skipped (110 s); Kit-Suite 2648 passed,
rot nur der bekannte `test_bl173` (127 s); `kit-test.sh` Exit 0 nach 409 s an einem Klon mit demselben Baum: Regression
dreimal 2057, Update eines Bestandsprojekts 2057, Werkbank in der Installation 3664, mit `--lokal` 2068, einbahnig 1979
und 1248; README 340/265/3122/520/`BL-619`. Am Commit davor war die Werkbank-Suite rot: Eine neue Zeile der Karte hatte
122 Zeichen, erlaubt sind 120. Umbrochen, dann alles noch einmal.

**Im Feld (2026-12-27).** Das zweite Update von `Feld N`: Exit 0 nach 109 s, Regression 1990 und Werkbank-Suite 3664
grün, ein Commit, der Baum sauber; die 52 eigenen Tests des Projekts an einer Kopie grün. Drei echte Fehler im Projekt
habe ich nur nachgestellt und dem Owner gemeldet, nicht behoben: die alltägliche Schreibweise einer Zahl, die es
ablehnt, der Absturz an der Grenze der Spalte und eine Startseite, die ohne erreichbare Datenbank aussieht, als gäbe es
keine Einträge (alle drei in S88, bei der Probe und den Vormerkungen).

## S88 — Der Auftrag gilt vor einem Fund (gebaut am 2026-12-27)

Kaskade 2 in `Feld N` lief nach S87 am 2026-12-26 durch: `plan` im ersten Anlauf grün (21:26 bis 21:59, 1976 s, kein
Halt am Wortlaut, der Fokus im ersten Versuch), Bau der neun Stufen in 100 Sekunden, fünf Funde, vier davon von Frank
behoben, Closeout, Handabnahme mit A um 22:53. Der Owner um 22:55, wörtlich: „K2 ist durch, du darfst analysieren, noch
nicht handeln, das bereitest du für morgen vor, in 1 Stunde ist hier Feierabend.“ Am nächsten Morgen, auf die Frage, ob
die Fixes ins Kit und ins Feld sollen und der Fehlalarm samt dem wartenden Frank-Fix dort entfernt wird: „Ja“.

Was die Analyse fand:

- `BL-613`: HM-2 war ein Fehlalarm. Marv verlangte von einer Funktion, eine Eingabe abzulehnen, die laut Auftrag eine
  andere ablehnt, mit einer Meldung, die dort in „…“ steht. Franks Fix machte zwei Abnahmetests rot, die genau diese
  Meldung prüfen, und wurde zurückgenommen. Axel nannte einen davon als Ursache, und `frankfix.freigabe_hinweis` (S70)
  machte daraus „A (empfohlen) — der Frank-Fix passt ihn an“. Der Owner wählte A; die Datei lag committet da, gefahren
  wurde sie nicht: Nach der Analyse am Abend sollte er dem Berater nicht mehr antworten.
- `BL-614`: Axels Anfrage enthielt weder die Abnahmetests noch den Auftrag (der Bau gelang, also gab es keinen Bericht
  mit Versuchen), und seine Regel nahm den Fund als wahr.
- `BL-615`: Auch HM-1 war keiner, den jemand merkt: Harry meldete einen Absturz der Seite; nachgestellt am Stand vor dem
  Fix antwortete sie 422 mit der richtigen Meldung. Sein Fix war eine harmlose zweite Prüfung. Beide Rollen sahen nur
  die Datei ihrer Naht, nie die Seite, die sie benutzt. HM-3 dagegen ist echt: Am Stand davor bricht die Seite mit einem
  TypeError ab.
- `BL-616`: Der Berater las Franks Meldung und trug das Verhalten des zurückgenommenen Fixes als das heutige vor.
- `BL-617`: `handabnahme` erkannte fünf nummerierte Schritte ohne Codeblock nicht und sagte es nicht.

Gebaut:

- `zusagen.py` (neu): `gebrochen` (welche rot gewordenen Abnahmetests in `assert` oder `match=` einen Text prüfen, den
  die Schnittstelle des Auftrags nennt; auch Platzhalter, auch aus dem Auftrag einer späteren Kaskade), `geschuetzt`
  (darf ein Fix den Test anpassen; ja nur bei erfundenen Feldern, die Entscheidung zu S70), `widerspricht` (mit Axels
  Urteil: Ein roter Abnahmetest allein beweist keinen Fehlalarm), `hinweis` (Satz, Frage und Befehl für den Berater) und
  `abschnitt` (für Axel).
- `frankfix._sperre` lehnt so einen Test ab, auch in einer schon committeten Freigabe; `werkbank.py frankfix --verwerfen
  HM-<n>` setzt den Fund auf überholt, nimmt ihn aus `frankfix.md` und committet. `stand` und `fakten` nennen die Frage.
- `axel._ohne_geschuetzten_test`: eine zweite Anfrage, dann Ursache Fund vom Kit. Die Regel fragt zuerst, was jemand am
  Programm merkt; dazu die Aufrufer.
- `sweep.rufer`: die Aufrufer der geprüften Dateien über alle Stufen, bis 12000 Zeichen.
- `handabnahme.punkte`: nummerierte Schritte; jeder weitere Aufruf nennt ein Ergebnis, passende Schritte nur noch kurz.
- Regeln des Beraters (`bootstrap/consultant.md`), Hilfe und Howto („Wenn ein Fund deinem Auftrag widerspricht“).

Gemessen mit dem echten Modell, an Kopien des Feldes am Stand von gestern:

- Harry an der Naht, aus der HM-1 kam: Im Feld meldete er den Fehlalarm. Ein erster Versuch nannte ihm nur die übrigen
  Nähte des Fokus; er kam in drei von drei Anfragen wieder. Mit den Aufrufern: zweimal „KEIN FUND“, einmal ein echter
  Fehler (ein Feld der Seite, das als Liste kommt; im Feld fand ihn Marv als HM-4).
- Marv an der Naht mit dem echten Überlauf einer sehr großen Zahl: vorher in vier von vier Anfragen gefunden, mit den
  Aufrufern in drei von dreien, jetzt mit der Folge auf der Seite statt nur in der Funktion.
- Axel, je an einer Kopie: der Fehlalarm HM-2 in vier von vier Anfragen „Fund“, der Fehlalarm HM-1 in zwei von zwei
  „Fund“, mit dem richtigen Grund (die Seite fängt den Fall ab), der echte Absturz HM-3 in vier von vier „Code“. Mit
  der ersten Fassung der Regel, ohne die Aufrufer: HM-2 zweimal „Fund“, einmal „Code“, HM-1 dreimal „Code“.

Nicht geändert: Die Erinnerung an das Ende des letzten Laufs in jeder Anfrage des Beraters (`BL-501`) ist Absicht; dass
er sie dreimal bestätigte, kostete einen Satz.

Geprüft vor dem Commit: Werkbank-Suite 3732 passed, 13 skipped (in sechs Teilen gleichzeitig, 105 s statt 513 s);
Kit-Suite 2648 passed, rot nur der bekannte `test_bl173` (ebenso, 126 s statt knapp 8 min); Gegenprobe mit 38
Mutationen, jede rot. An einer Kopie des Feldes: `stand` stellt die Frage zu HM-2, `frankfix` lehnt die committete
Freigabe ab (Exit 3), `--verwerfen HM-2` setzt den Fund auf überholt und committet, ein zweiter Aufruf endet mit Exit 3.

**Nachweis (2026-12-27).** `kit-test.sh` Exit 0 nach 398 s an einem Klon mit demselben Baum wie `9f1d304`
(`git rev-parse HEAD^{tree}`): Regression dreimal 2057, Update eines Bestandsprojekts 2057, Werkbank in der
Installation 3662, mit `--lokal` 2068, einbahnig 1979 und 1248; README 340/265/3122/518/`BL-617`. Er braucht sonst rund
2000 s. Die Tests liefen auf acht Prozesse verteilt (`pytest-xdist`, `--dist loadfile`), ohne Änderung am Kit: über
`PYTEST_ADDOPTS` und ein kleines Plugin im Notizordner von Claude, das die Schalter vor den Läufen verbirgt, die ein Test
selbst startet, und die Zähler der Doppelbahn aus den Prozessen zusammenführt. Zwei Anläufe davor endeten am Werkzeug,
nicht am Kit: Zwei Läufe zugleich belegten alle Dateiplätze von `/tmp` (ein tmpfs mit 1.048.576), und ohne das
Zusammenführen fehlte in Schritt 8 die Zeile „einbahnige Ablage“.

**Im Feld (2026-12-27, 09:07).** Update von `Feld N`: Regression 1990 grün, Werkbank-Suite 3661 grün und einer rot, der
allein grün war (`BL-618`, S88a). Danach `frankfix --verwerfen HM-2`: Exit 0, ein Commit, der Baum sauber, `stand` nennt
weder den Fund noch den Frank-Fix.

**Die Probe der Prüfrollen (2026-12-27, 08:53 bis 09:33).** Harry und Marv ganz über Kaskade 2, mit dem echten Modell an
einer Kopie des Feldes am Stand nach dem Bau, mit dem Kit von S88. Harry prüfte alle zwölf Punkte in 1716 s: drei Funde,
jeder mit einem roten Test. Der erste ist der Absturz bei einer sehr großen Zahl (im Feld HM-3), der zweite ein neuer
derselben Art, an der Grenze der Spalte in der Datenbank, der dritte der Pfad in der Meldung (`BL-619`, S88a). Ein
Fehlalarm wie HM-1 oder HM-2 war nicht dabei. Eine vierte Meldung war falsch und fiel, wie vorgesehen, am
Reproducer-Test. Marv kam bis Punkt 3 von zwölf, dann habe ich ihn beendet, damit die Grafikkarte frei wird; seine zwei
Meldungen fielen beide am Test. Über Marv sagt die Probe darum wenig, für ihn gelten die Messungen oben.

Der Preis der Aufrufer (`BL-615`): Harrys Anfragen dauerten zusammen 1319 s statt 672 s im Feld, er dachte doppelt so
lang (134.000 statt 69.000 Token), und zwei Antworten blieben nach rund 12.000 Token Denken leer, sodass er neu fragte.
Dazu eine Nebenwirkung: Marv meldete zu Punkt 1 etwas an einer Funktion, die er nur als Aufrufer sah. Der Ort im Fund
nennt aber immer die Datei der Naht; der Test suchte die Funktion dort und scheiterte an sich selbst.

Vorgemerkt für die nächste Welle, vom Owner noch nicht freigegeben (die ersten drei am 2026-12-27 freigegeben und
gebaut, siehe S89):

- Kein verschluckter Fehler für einen alten Test: In `Feld N` fängt die Startseite die PDOException und zeigt eine leere
  Liste; ist die Datenbank nicht erreichbar, sieht es aus, als wären alle Einträge weg. Keine Prüfrolle meldete es. Das
  Kit hat es selbst verlangt: `planer.bestand_vorab` legte dem Modell den Test aus Kaskade 1, der die Startseite ohne
  `db=` lädt, als Fehler der Seite vor (Runde `vorab-8`: „Schreib den Text neu, ohne diese Fehler.“). Richtig ist, den
  Test anzupassen; seine Meldung trägt den Hinweis `OHNE_DB_HINWEIS` (`BL-611`) schon. Dazu eine Formprüfung gegen ein
  `catch`, das den Fehler still verschluckt (Karte `fehler`), und `REGELN_PHP` muss einem Reproducer den Fall ohne
  Datenbank erlauben, den sie heute verbietet; sonst kann Frank genau diesen Fehler nicht beheben.
- Die Aufrufer erst zur Gegenprüfung: zuerst fragen wie vor S88, nur bei einem Fund ein zweites Mal mit ihnen. Das
  spart die Zeit und behebt den falschen Ort. Es kann Funde kosten, die erst mit den Aufrufern sichtbar sind, darum
  vor dem Bau messen.
- Der Selbsttest des Installers auf mehrere Prozesse verteilt, nur mit `--lokal`: am Feld 110 s statt rund 14 min.
- Übliche Eingaben ausprobieren: In `Feld N` lehnt das Programm eine alltägliche Schreibweise einer Zahl ab, und keine
  Prüfrolle sah es; ein Aufruf mit zwölf Eingaben zeigte es in einer Sekunde. Die Karte `stil` des Kits hat dieselbe
  Art Lücke: `betrag_aus_text` nimmt „1234,50“, aber weder „1.234,50“ noch „1234.50“.

## S87 — Was Kaskade 2 in PHP zeigte: Wortlaut, Namen, Fokus und keine Datenbank ohne db= (gebaut am 2026-12-26)

Der dritte Anlauf von `Feld N` (angelegt 16:26 mit dem Kit von S86b) lief gut an: Die Datenbank stand, nachdem der Owner
die Zeile für root selbst getippt hatte; Kaskade 1 war von 16:56 bis 17:28 gebaut, abgeschlossen und von Hand
abgenommen. Für Kaskade 2 (ein Formular, das einen Eintrag in die Datenbank schreibt, und die Liste auf der Startseite;
neun Stufen: zwei für Logik, eine Eingabeprüfung, Schema, Verbindung, Lesen und Schreiben, Formularseite, Startseite,
Stil) hielt `plan` dreimal am Wortlaut-Abgleich, nach 713 s, 745 s und 756 s, jedes Mal mit Exit 6 und derselben
Meldung. Der Berater schärfte nach dem ersten Halt die Schnittstelle, fuhr nach dem zweiten denselben Plan unverändert
noch einmal und legte nach dem dritten vor; der Owner wählte C und schrieb um 18:26, wörtlich: „Projekt angehalten,
bitte analysieren und handeln.“

Die Ursachen (aus den drei Entwürfen unter `notizen/plan/`, dem Log des Architekten und der Sitzung des Beraters):

- `BL-605`: Vier der fünf Texte („…“ in der Schnittstelle der Startseite) standen im Entwurf richtig im HTML von
  `src/index.php`, außerhalb von PHP. `phpteile.zeichenketten` gab aber nur die Literale von PHP zurück; das HTML sah
  der Abgleich nie. Schon der erste Plan von Kaskade 1 hielt daran (die Überschrift der Seite); der Berater nahm damals
  die Anführungszeichen weg, und der zweite Lauf ging durch.
- `BL-606`: Der fünfte Text war ein Beispiel, mit „etwa“ davor: was eine Funktion als Betrag ausgibt. Den setzt sie erst
  zusammen; so steht er in keinem Code.
- `BL-607`: Die Runden fragten die Stufe mit der ähnlichsten Zeichenkette, nicht die der Seite: die Eingabeprüfung für
  die Texte der Seite und die Stufe mit dem Stil für die letzte Reihe der Tabelle, weil eine Klasse dort dasselbe Wort
  trug. Keine konnte die Texte tragen.
- `BL-608` (beim Lesen des Codes gefunden): `unberuehrter_code` lief über `s["datei"]`, das nach `schnitt_lesen` ein
  Text ist, Zeichen für Zeichen; es nahm so nie eine Datei oder Funktion heraus, die eine Stufe ersetzt. Die Tests von
  S69 gaben eine Liste.
- `BL-609`: Der Hinweis des Kits nach einem Halt sagt „lag es am Modell, richtest du nichts“ und „fährst denselben
  Befehl“. Der Berater sah, dass die Texte im Entwurf standen, hielt es für einen Fehler des Modells („nicht in Form“)
  und fuhr den dritten Lauf; der kostete weitere 12 Minuten.

Gebaut:

- `php/phpteile.php` gibt das HTML einer Datei als eine Kette mehr: die Strecken HTML als Stücke, als Muster das HTML
  mit `<>` für jeden Block in PHP dazwischen. Ein Code mit HTML ganz oben bleibt HTML (`phpteile._ketten`). In einem
  Kommentar der Datei steht kein Fragezeichen mit spitzer Klammer zu: Es beendet PHP auch dort (beim Bau passiert).
- `selbstpruefung.BEISPIEL`: Ein Zitat mit „etwa“, „z. B.“, „zum Beispiel“ oder „beispielsweise“ direkt davor (auch
  verkettet mit „und“, „oder“, Komma) verlangt kein Code; das prüft der Abnahmetest.
- `selbstpruefung.dateien` und `planer._stufe_fuer`: ein fehlender Text an eine Stufe der Datei, die sein Punkt der
  Schnittstelle zuerst in Backticks nennt; nur Punkte der Liste zählen, ein Absatz nach einer Leerzeile beendet einen.
- `planer._datei_liste`: Text oder Liste.
- `consultant.WORTLAUT_HALT`: nach einem Halt am Wortlaut ein eigener Satz im Hinweis; steht der Text im Entwurf, liegt
  es am Kit, dann nicht noch einmal fahren, sondern vorlegen.
- Regeln des Beraters (`bootstrap/consultant.md`) und Howto (Abschnitt 6, Schritt 1 mit Beispiel; „Wenn etwas hakt“).

Die Probe vor dem Update (ab 18:41: `plan` des Auftrags von Kaskade 2 mit dem echten Modell in einer Kopie des Feldes,
ohne `einstellungen.ini`) kam über den Wortlaut hinaus (eine Runde an Stufe 3, die Eingabeprüfung, wie es sein soll) und
fand drei weitere Fehler, die kein Unit-Test sah:

- `BL-610`: Im ersten Versuch des Fokus schrieb das Modell jede Naht mit dem Ordner unter `src` davor (`naht:
  logik/datum.heute: …`); gestrichen wurde seit S31 und S60 nur der ganze Ordner. Der Versuch kostete 216 s, der zweite
  kam in Form. Jetzt fällt auch jedes Ende eines Ordners weg (`planer._mit_enden`).
- `BL-611`: Ein Test aus Kaskade 1 lud die Startseite ohne `db=`, und die neue Startseite öffnete eine Verbindung (Runde
  `vorab-8`). In der Kopie fehlte `einstellungen.ini`; im Projekt hätte die Seite die Datenbank des Menschen geöffnet,
  und ein Test ohne `db=`, der einen Eintrag anlegt, hätte ihn dort geschrieben. Jetzt setzen `rufe` und `seite` ohne
  `db=` `DB_DSN` auf keine Datenbank (`OHNE_DB`), `phpbruecke.php` zählt das wie kein `DB_DSN`, und eine gescheiterte
  Verbindung trägt den Hinweis auf `db=db`. Karte `tests` (an der Grenze: 1489 von 1500 Token) und Howto sagen es; der
  Testschreiber bekommt in `REGELN_PHP` den Satz, dass ohne `db=db` keine Datenbank da ist und kein Test den Fall ohne
  Datenbank prüft (die Probe schrieb genau so einen Test für `verbindung()`).
- `BL-612`: Der Plan der Probe hielt nach 32 Minuten (1947 s, Exit 6) in der Selbstprüfung von Stufe 6: Das Modell
  verschrieb den Namen der Funktion, die die Liste liest, im Schnitt und im Code, nach zwei Runden nur in eine andere
  falsche Form; Stufe 8 rief eine dritte. In den drei Läufen im Feld stand er im Schnitt dreimal anders falsch: achtmal
  in Folge, sechs Formen um ein oder zwei Buchstaben daneben. Jetzt setzt das Kit einen knapp verfehlten Namen der
  Schnittstelle selbst richtig (`selbstpruefung.namen`, `naechster_name`, `namen_richten`; `planer._schnitt_richten`,
  `planer._richten` an allen vier Stellen, an denen eine Vorlage in `texte` landet), im Code nur außerhalb von
  Zeichenketten und Kommentaren (`phpteile.maske_code`). Die erste Fassung tauschte auch den Tabellennamen im SQL
  (`CREATE TABLE IF NOT EXISTS <tabelle> (`); das Nachspielen am Entwurf der Probe zeigte es, bevor etwas ins Feld ging.
  Funktionen von PHP (`phpteile.eingebaute`), Namen aus dem Code des Projekts und Funktionen anderer Stufen bleiben.
  Vorerst nur in PHP.

Geprüft: `test_bl605_bl612_s87_was_kaskade_2_in_php_zeigte.py`, 21 Fälle. Gegenprobe: 30 Stellen einzeln zurückgenommen
(HTML als Kette, HTML oben, `<>` im HTML, Beispiel, Beispiel mit „oder“, Stufe nach Ähnlichkeit, Zaun, Text vor der
Liste, Absatz, Naht mit ganzem Ordner, als Paket, Ordner statt Datei, Fokus und Fehler ohne Module, `OHNE_DB` in Python
und PHP, beide Hinweise der Brücke, die Regel des Testschreibers, Name nicht gerichtet, SQL mitgerichtet, eingebaute
Funktionen, Namen des Projekts, andere Stufe, Schnitt nicht gerichtet, Wort ohne Klammer im Schnitt, `datei` Zeichen für
Zeichen, drei Fälle des Hinweises an den Berater); je Stelle wird ein Fall rot. Nachgespielt ohne Modell an den drei
echten Entwürfen aus dem Feld: Mit dem Stand davor fehlen genau die Texte der drei Halts (dieselben Stufen), mit S87
nichts.

Zwei Proben mit dem echten Modell (`plan` des Auftrags von Kaskade 2 in einer frischen Kopie des Feldes, vor dem
Commit): Probe 1 (18:41 bis 19:14, Stand der ersten Fixes) kam über den Wortlaut hinaus und fand `BL-610` bis `BL-612`.
Probe 2 (19:21 bis 20:04, alle Fixes außer `_mit_stamm` und `MODULE`, die neue Brücke unter `tests/` wie nach einem
Update, dazu `einstellungen.ini` auf einem Server zum Wegwerfen, der die Datenbank des Menschen spielte) war grün: „Plan
geschrieben: …, 9 Stufen, je ein Abnahmetest, jede Stufe gegen ihren Test grün.“, Exit 0, 2535 s. Der Fokus kam erst im
dritten Versuch in Form (die beiden ersten mit Ordner statt Datei und mit dem Namen einer Funktion als Modul: Dafür
kamen danach `_mit_stamm` und `MODULE`; 218 s und 285 s). Die Selbstprüfung fing einen Test von Stufe 5, der
`verbindung()` ohne `db=` rief; mit der alten Brücke hätte er im Projekt die Datenbank des Menschen geöffnet. Die
Datenbank, die den Menschen spielte, war danach leer (`SHOW TABLES` ohne Zeile).

Werkbank-Suite 3694 passed, 13 skipped; Kit-Suite 2648 passed, rot nur `test_bl173` (wie vor S87; beide vor dem
Commit). Ruff ohne neuen Befund gegen HEAD, keine Steuerzeichen, Regel-Inventar und README-Prüfung grün.
Nachweis: `kit-test.sh` am Stand `a66c928` grün, 20:23 bis 20:56 (1996 s): Regressionstests 2057 passed, die Suite
der Werkbank in der Installation 3625 passed, mit `--lokal` 2068 passed, die Zahlen im README gemessen (340
Dateien, 265 Testdateien, 3122 Fälle, 513 Einträge im Archiv, höchste Nummer `BL-612`).

## S86b — Root bekommt kein Programm; das Kit führt (gebaut am 2026-12-26)

Nach S86 legte der Owner `Feld N` um 12:19 neu an. Während der Installer lief, schrieb er, wörtlich: „sudo gibt es hier
aber nicht“. Auf seiner Maschine liegt `/usr/bin/sudo`, aber sein Benutzer ist nicht in der Gruppe `sudo`; root
macht er mit `su`. Dann, wörtlich: „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“
Die Einrichtung endete um 12:23 an der Stelle, an der S86 `sudo mariadb` rief (der Commit des Installers stand schon,
`einstellungen.ini` fehlte). Darauf, wörtlich: „Ich breche die Installation ab, das berücksichtigen, den User FÜHREN
und nicht su Rechte abnehmen! So das kit anpassen, das Projekt erneut löschen und alles vorbereiten für einen nächsten
Lauf.“ Gelöscht um 12:26; darin lagen ein leerer init-Commit und der Commit des Installers, nichts vom Owner.

Gebaut (`BL-603`):

- `werkbank.py datenbank` ruft nie root. Es schreibt `einstellungen.ini` (wie in S86) und `einstellungen.sql`, das SQL
  für root (die Datenbank, ein Benutzer nur für sie, sein Passwort aus `einstellungen.ini`, die Rechte), beide mit Modus
  600 und in `.gitignore`. Dann zeigt es die EINE Zeile, die der Mensch selbst tippt, und endet mit Exit 46 (an dich):
  `cd ~/<Ordner> && su -c "mariadb < einstellungen.sql" && python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"`.
  Ist sein Benutzer in der Gruppe `sudo` (nur nachgesehen, nie ausprobiert), steht `sudo mariadb < einstellungen.sql`
  darin. Hinter dem Schritt als root prüft der Befehl mit PHP, ob die Datenbank steht (Exit 0), und löscht das SQL.
  Passt das Passwort nicht mehr, führt er wieder zur Zeile; das SQL setzt es neu. Werte aus einer `einstellungen.ini`,
  die er nicht so geschrieben hat, kommen nie in das SQL für root (Exit 5). Fehlt MariaDB oder PHP, nennt er die Zeile
  für `apt` als root (Exit 3).
- Kein Code des Kits ruft `sudo`, `su`, `pkexec`, `run0` oder `doas`; ein Test sucht danach in der Werkbank und in beiden
  Installern, ein zweiter zeichnet auf, dass `datenbank` nur PHP ruft. Die Tests der Werkbank fassen den Server von
  MariaDB der Maschine nie an: `conftest.py` lässt `WERKBANK_MARIADB_SOCKET` ins Leere zeigen.
- Der Installer ruft den Befehl nur, wenn ein Mensch ihn im Terminal fährt; ohne Terminal nennt er ihn und sagt, dass er
  die Zeile für root zeigt. Hilfe, Handabnahme, Karte `geruest` und Howto führen ebenso. Das Howto sagt unter „Einmal je
  Maschine“, dass das Kit nie Root-Rechte bekommt, und zeigt bei Schritten als root auch die Form mit `su -c`.

Dabei gefunden (`BL-604`): Der Installer trug `/einstellungen.ini` seit S84 nur ein, wenn `.gitignore` schon lag. In
einem frischen Projekt legt er sie erst danach an; die Zeile fehlte, auch in `Feld N`. Der Test von S84 sah es nicht,
weil sein Repo schon eine `.gitignore` hat. Jetzt trägt `werkbank_gitignore` beide Zeilen ein, frisch wie im Update
(`install.ps1`: `Werkbank-Gitignore`, blind); der neue Test legt das Projekt an wie der Owner, ohne `.gitignore`.

Geprüft: `test_bl602_s86_datenbank.py` neu geschrieben, 21 Fälle (in der Anordnung der Installation laufen 17,
vier überspringen sich). Der Test tippt die Zeile als root eines Servers von
MariaDB zum Wegwerfen mit Rechteprüfung, wie der Mensch; danach steht die Datenbank, der Benutzer darf nur seine. Mit
falschem Passwort führt der Befehl wieder zur Zeile; ist die Zeile getippt, steht die Datenbank wieder, mit den Daten.
Gegenprobe: 17 Stellen einzeln verdorben (root im Code, ungeprüfte `einstellungen.ini`, Modus, SQL bleibt liegen,
`.gitignore`, die Gruppen, die Formen der Zeile, die Prüfung dahinter, `ALTER USER`, Exit-Code, Installer frisch, ohne
Terminal und im Update, Handabnahme, Howto, pwsh, `conftest.py`); je Stelle wird ein Fall rot. Werkbank-Suite
3674 passed, 13 skipped; Kit-Suite 2648 passed, rot nur `test_bl173` (beide vor dem Commit).
Nachweis: `kit-test.sh` am Stand `6e33e24` grün, 12:56 bis 13:29 (1983 s): Regressionstests 2057 passed, die Suite
der Werkbank in der Installation 3606 passed, mit `--lokal` 2068 passed, die Zahlen im README gemessen (340
Dateien, 265 Testdateien, 3122 Fälle, 505 Einträge im Archiv, höchste Nummer `BL-604`).

## S86 — Das Kit legt die Datenbank zum Ausprobieren an (gebaut am 2026-12-26)

Der Owner legte am 2026-12-26 um 10:59 das erste Projekt in PHP an (`Feld N`), nach dem Howto mit dem Kit von S85.
Schritt 3 der Anleitung war die Datenbank zum Ausprobieren, von Hand: `sudo mariadb -e "CREATE DATABASE …; CREATE USER
…; GRANT …"` und eine Zeile `printf … > einstellungen.ini`, darin ein selbst ausgedachtes Passwort an zwei Stellen.
Seine Antwort, wörtlich: „3. Sollte in Zukunft das kit den user automatisch führen“.

Gebaut (`BL-602`):

- `werkbank.py datenbank` (`datenbank.py`, neu), ohne Modell, im Ordner eines Projekts in PHP. Datenbank und Benutzer
  heißen wie der Ordner (klein, nur `a-z0-9_`, höchstens 32 Zeichen, Umlaute umgeschrieben, `p_` vor einer Ziffer),
  das Passwort sind 24 zufällige Buchstaben und Ziffern. Das SQL: `CREATE DATABASE IF NOT EXISTS … utf8mb4`, `CREATE
  USER IF NOT EXISTS`, `ALTER USER` (ein neuer Lauf setzt das Passwort neu), `GRANT ALL` nur auf diese Datenbank. Es
  geht über stdin an `sudo mariadb`, damit das Passwort in keiner Liste der Prozesse steht; sudo fragt am Terminal.
  Danach `einstellungen.ini` mit Modus 600 (von Anfang an, nie kurz für andere lesbar), `/einstellungen.ini` in
  `.gitignore`, und PHP prüft die Verbindung so, wie `verbindung()` des Projekts sie öffnet. Exit 0 die Datenbank
  steht · 2 Aufruf falsch oder kein Projekt in PHP · 3 MariaDB oder PHP fehlt (mit der Zeile für `apt`) · 4 Anlegen
  gescheitert (mit dem Hinweis auf das eigene Terminal) · 5 die Datei passt nicht (löschen, neu fahren).
- Der Installer: `werkbank_datenbank` am Ende von `install.sh --lokal` (nach dem Commit; die Datei ist ignoriert) und
  im Update, nur in einem Projekt mit `stack = "php"` ohne `einstellungen.ini`. Er fährt den Befehl nur, wenn ein
  Mensch ihn fährt (interaktiv, stdin und stdout ein Terminal). Sonst, etwa in `kit-test.sh` oder wenn Claude ein
  Update fährt, nennt er den Befehl gelb, mit `cd` davor und `echo "Exit $?"` dahinter. `install.ps1` nennt ihn nur
  (`Werkbank-Datenbank`, blind, in `windows-nachweis.md`): Unter Windows gibt es weder sudo noch den Socket, den der
  Befehl sucht.
- Die Handabnahme (`SEITE_PHP`): Fehlt `einstellungen.ini`, steht der Befehl vor Schritt 1; der Mensch fährt ihn in
  seinem eigenen Terminal, der Berater nie. Ebenso die Karte `geruest`, die Hilfe der Werkbank und das Howto („Deine
  Datenbank zum Ausprobieren“, mit der Ausgabe als Beispiel und was Exit 3 und 5 heißen). Die Befehle zum Abtippen
  sind aus dem Howto heraus.
- Die Tests der Werkbank rufen nie das echte sudo: `conftest.py` setzt `WERKBANK_SUDO=false`.

Geprüft: `test_bl602_s86_datenbank.py` (17 Fälle) läuft gegen einen Server von MariaDB zum Wegwerfen, anders als der
der Brücke MIT Rechteprüfung. Der neue Benutzer darf in seiner Datenbank alles und keine zweite anlegen, mit falschem
Passwort kommt niemand hinein. Ein zweiter Lauf ändert nichts, eine kaputte Datei gibt Exit 5. Ist die Datei gelöscht,
legt der Befehl alles neu an, und die Daten bleiben. Gegenprobe: 15 Stellen einzeln verdorben (Modus, `ALTER USER`,
`GRANT` auf alles, „steht schon“, `.gitignore`, der Hinweis bei sudo, Umlaute, Ziffer vorn, Stack, Verb, Installer
frisch, im Update, ohne Terminal und mit Datei, Handabnahme); je Stelle wird ein Fall rot. In der Anordnung der
Installation laufen 13 Fälle, vier überspringen sich (Installer, pwsh und Howto liegen nur im Kit). Ohne den Owner
ging `sudo` selbst nicht; der Weg mit sudo zeigt sich erst, wenn er `Feld N` neu anlegt. Die Suite der Werkbank war
zuerst zweimal rot, beides alte Wächter der Hilfe: die genaue Liste der Verben (`test_kit_s5a`, jetzt mit `datenbank`)
und jede im Code gelesene Variable in der Hilfe (`test_notiz`, HM-9; jetzt mit `WERKBANK_SUDO`,
`WERKBANK_MARIADB_SOCKET` und `WERKBANK_MARIADB_BENUTZER`). Danach alle 502 Fälle, die die Hilfe lesen, grün;
Werkbank-Suite damit 3670 passed, 13 skipped. Kit-Suite 2648 passed, rot nur `test_bl173` (beide vor dem Commit).
Nachweis: `kit-test.sh` am Stand `9adeba0` grün, 11:40 bis 12:13 (1992 s): Regressionstests 2057 passed, die Suite
der Werkbank in der Installation 3602 passed (13 mehr, die neuen Fälle außer den vier, die nur im Kit laufen), mit
`--lokal` 2068 passed, die Zahlen im README gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

**Was dabei schiefging (Claude).** Die Einrichtung des Owners lief noch (im Selbsttest der Werkbank), als ich
`bash/install.sh` änderte. Meine Prüfung `ps … | grep … | head` zeigte nur die ersten zehn Zeilen, und das waren
Prozesse von codium. bash liest ein Skript während des Laufs weiter und brach nach „✓ Suite der Werkbank grün (3589
passed)“ ab: „line 2810: syntax error near unexpected token `('“, Exit 2. Der Owner darauf, wörtlich: „Das Projekt
nochmal löschen und nach deinem Update legen wir es wieder neu an.“ Gelöscht um 11:13; darin lagen ein leerer
init-Commit und die Dateien des Installers, nichts vom Owner. Künftig prüft Claude mit `pgrep -af` und ändert keine
Datei des Kits, solange ein Installer läuft.

## S85 — Die README vorn gekürzt (2026-12-25)

Der Owner, während der Nachweis von S84 lief, wörtlich: „Du darfst auch die Teamkit Dokumentation und vor allem die
README.md in der Front nochmals überarbeiten und einkürzen, soweit wie möglich so wenig wie nötig.“ Gekürzt ist der
Teil vor „Mit Claude Code“, von rund 400 auf rund 190 Zeilen; die README hat jetzt 767 statt 975 Zeilen:

- zehn Abzeichen statt zwanzig, die Legende in einem Satz;
- die Tabelle der Wellen S1 bis S84 ist weg; was jede Welle brachte, steht im CHANGELOG und in dieser Übergabe.
  **Eine Welle trägt ab jetzt keine Zeile mehr in die README ein**, nur noch „S1 bis S<n>“ im Absatz „Wie das local
  kit entstanden ist“;
- „Wer was macht“ steckt in der Einleitung des local kit, die Stützen ohne Modell in einem Absatz, die Tabelle der
  Befehle hat acht statt fünfzehn Zeilen, der Berater auf Freigabe drei Sätze; die Einzelheiten stehen im Howto;
- „Was belegt ist“ nennt die abgeschlossenen Projekte des local kit ohne Kürzel und ohne Technik des einen, dessen
  Technik nie im Kit steht; hinten unter „Grenzen“ ist der veraltete Satz „das nächste Projekt des local kit
  (sieben)“ gerichtet.

Geblieben sind die Zahlen, Pfade und Feld-Kürzel, die `kit-readme-pruefen.py` nachrechnet, und die Anker, auf die
andere Dateien verweisen. Das Howto bleibt ausführlich (der Owner: „Sowas muss im howto ausreichend verständlich und
ausführlich mit Beispielen hinterlegt sein!“); die Dokumentation für den Weg mit Claude Code ist nicht angefasst.
Geprüft: `kit-readme-pruefen.py` deckungsgleich, die Tests des Kits, die die README lesen, grün.
Nachweis: `kit-test.sh` am gepushten Stand `33151b2` grün, 18:49 bis 19:22 (1953 s), die Zahlen im README gemessen.

## S84 — Das Kit lernt PHP mit MariaDB (gebaut am 2026-12-25)

Der Owner am 2026-12-23: „PHP vor Dart Flutter, also im nächsten Projekt.“ Am 2026-12-25, nach dem Abschluss von
`Feld M`, auf die Frage, wie das nächste Projekt aussieht, wörtlich: „Ja genau aber mit MariaDb statt sqlite.“ Also
Seiten, die PHP auf dem Server baut, mit einer Datenbank in MariaDB über PDO. Auf der Maschine fehlten MariaDB,
`pdo_mysql` und `mbstring`; er installierte sie selbst (`sudo apt install -y mariadb-server php-mysql php-mbstring`,
„Fertig“, 16:56): MariaDB 11.8.9, der Dienst läuft, PHP 8.4 mit `pdo_mysql`, `mysqli`, `mbstring`.

Der Weg wie in JavaScript (S75): Das Produkt ist PHP, die Tests bleiben pytest und rufen den Code über eine Brücke.
Neu ist die Datenbank. MariaDB ist ein Server und keine Datei; damit kein Test die Datenbank des Menschen anfasst,
startet die Brücke für die Tests einen eigenen Server: `mariadb-install-db` und `mariadbd` in einem Ordner unter
`/tmp`, ohne root, ohne Netz (nur ein Socket), ohne Rechteprüfung, mit kleinem Speicher. Gemessen: bereit nach 0,7 s,
51 MB Daten; je Test eine leere Datenbank darin, danach wieder weg.

Gebaut, je mit Tests in `test_bl582_s84a_php_und_mariadb.py`:

1. **Die Tabelle der Sprachen** (`wege.SPRACHEN["php"]`): Endung `.php`, Zaun `php`, Syntaxprüfung `php -l`,
   Muster `function <name>(` und `const <NAME> =` oberster Ebene, die Mindestqualität `phpguete`; der Stil `.css`
   als ganze Datei (`wege.GANZE["php"]`).
2. **Die Teile einer Datei** (`phpteile.py`, dazu `php/phpteile.php`): Den Tokenizer liefert PHP selbst
   (`PhpToken::tokenize`), kein eigener Lexer. Teile: Kopf (`<?php`, `declare`, `namespace`), import (`require_once`,
   `use`), `const`, `function`, `class` (auch `interface`, `trait`, `enum`, mit Attributen `#[…]` und Modifikatoren),
   Kommentare direkt darüber gehören dazu. `einsetzen` arbeitet wie `jsteile`; eine Seite (HTML oder Anweisungen
   oberster Ebene) ersetzt die Vorlage ganz. Dazu `ausserhalb`, `zeichenketten`, `muster` (ein Wert in `"… {$x} …"`
   als `<>`), `maske`, `syntaxfehler` (`php -l` über stdin, mit Zeile) und `vorbereitung` (php und die Brücke).
3. **Die Mindestqualität** (`phpguete.py`, in `guete.EIGENE`): zehn Regeln ohne Composer, auf der Maske: PDO statt
   `mysql_`/`mysqli` (PHP01), `===` statt `==` (PHP02), kein `eval` (PHP03), kein leeres `catch` (PHP04), kein
   `var_dump`/`print_r` (PHP05), kein `extract` (PHP06), SQL nur mit `?`-Platzhaltern (PHP07), keine Ausgabe ohne
   `htmlspecialchars` (PHP08), `require` mit `__DIR__` (PHP09), oben `declare(strict_types=1);` (PHP10).
4. **Die Brücke** (`php/phpbruecke.py` und `php/phpbruecke.php`, im Projekt unter `tests/`): `rufe(datei, funktion,
   *argumente, db=…)` mit `DB` als Platzhalter für die Verbindung; `PhpFehler` mit Klasse und Meldung, jede Warnung
   von PHP ist ein Fehler (ErrorException); `strict_types` gilt für den Aufruf; NaN und INF in eigener Form;
   `with datenbank() as db:` (eine leere Datenbank auf dem Server zum Wegwerfen, danach wieder weg); `abfrage(db,
   sql, *werte)`; `seite(pfad, get=…, post=…, db=db)` über den eingebauten Server von PHP (`php -S`, wie die
   Handabnahme), ohne einer Weiterleitung zu folgen; meldet PHP dabei etwas, kommt `PhpFehler`. Zuerst war
   `datenbank` eine Fixture von pytest; die Werkbank-Suite fand dann, dass der Test der Karte die Mindestqualität für
   Python nicht besteht (ruff F401 und F811: ein importierter Name als Parameter). Seitdem ist es ein `with`.
5. **Plan und Bau:** `SCHNITT_PHP`, `VORLAGE_PHP`, `FOKUS_PHP` und die Runden; die Ordner stehen von Anfang an fest
   (Seiten direkt in `src/`, `src/logik/` ohne Ausgabe und ohne Datenbank, `src/daten/` mit PDO, `src/stil/`); eine
   Seite schreibt die Stufe ganz, ohne Zeile `funktion`; eine Vorlage beginnt mit `<?php`, besteht `php -l`, und eine
   Datei unter `logik/` oder `daten/` trägt nur Deklarationen. Die Übersicht nennt je Datei die Köpfe der Funktionen.
   `bau` prüft `ausserhalb` auch in `.php`, lehnt ohne Brücke ab und gibt dem Modell `REGEL_PHP`.
6. **Testschreiber und Prüfrollen:** `AUFTRAG_TEST_PHP` mit `REGELN_PHP` (Brücke, Datenbank, Seiten, die Lehren aus
   `BL-588`, `BL-591`, `BL-599`); der Testschreiber liest, was die Datei der Stufe mit `require_once` lädt
   (`gelesene_php`), und die vorhandenen Tests derselben Funktionen; Frank schreibt den Reproducer nach denselben
   Regeln (`TESTSCHREIBER_PHP`) und findet Code aus der Erwartung (`php_datei`); Harry und Marv sehen die Teile;
   Axel liest die Wörter des Codes; die Aushärtung kennt Seiten; `dienstfelder` und `doppel` kennen PHP.
7. **Diagramm und Handabnahme:** `aufbau_sprachen.aufbau_php` zeichnet Seiten, Funktionen und die Datenbank
   (`q__mariadb`); die Handabnahme startet `php -S localhost:8000 -t src` (`SEITE_PHP`) und nennt die Datenbank des
   Menschen aus dem Howto.
8. **Der Installer:** Frage 2 kennt `php` mit den Vorgaben für Technik und Auslieferung; `werkbank_php` legt die Brücke
   nach `tests/` (frisch und im Update), trägt `/einstellungen.ini` (die Zugangsdaten) in `.gitignore` ein und meldet,
   wenn PHP, `pdo_mysql` oder MariaDB fehlen. `pwsh/install.ps1` blind (`plans/windows-nachweis.md`).
9. **Das Howto:** der Abschnitt „Ein Projekt in PHP mit MariaDB“ mit der Installation, der eigenen Datenbank zum
   Ausprobieren (Datenbank, Benutzer, `einstellungen.ini`), dem Start im Browser und einem Test; dazu Frage 2, die
   Technik, die Auslieferung und die Handabnahme.
10. **Die Probe** (`BL-394`): drei Aufgaben mit MariaDB dazu (`Datenbank: mariadb` im Kopf einer Aufgabe gibt dem
    Befehl eine leere Datenbank auf dem Server zum Wegwerfen): Buchungen schreiben und lesen, Summen je Monat in SQL
    (die Summe kommt als Text), eine Umbuchung in einer Transaktion. Der Lauf mit `lokal/qwen3.8-27b-gsq-rco-72k`,
    17:23 bis 17:26: drei von drei gelöst, zwei im ersten Versuch (61 s und 28 s), die Transaktion im zweiten (62 s).
11. **Die Karten** unter `wissen/php/`: acht, nach den Konventionen dieser Welle geschrieben von einem Helfer
    (Subagent), dann von Claude gelesen und angeglichen: Gerüst (mit `verbindung()` und `einstellungen.ini`), Seite,
    Formular (Post/Redirect/Get, Status 422 bei falscher Eingabe), Datenbank (PDO, Transaktion, Geld in Cent),
    Fehler, Tests, Code-Stil, Fallen. Ihre Beispiele ergeben zusammen ein kleines Haushaltsbuch mit acht grünen
    Tests; ein Test des Kits setzt es aus den Karten zusammen. Dabei gemessen und in den Karten: `SUM()` und
    `lastInsertId()` kommen als Text, `fetch()` ohne Zeile als `false`, ein leeres Array kommt über die Brücke als
    `[]` (nie als `{}`), PHP auf der Kommandozeile von Debian hat `date.timezone` UTC.

Der Owner während der Welle, wörtlich: „Man sagt auf deutsch auch rollback. Übrigens darf das Teamkit insgesamt
gängige eingedeutschte IT Begriffe aus dem englischen anwenden.“ Anlass war „macht die Transaktion rückgängig
(`rollBack`)“ in Aufgabe 13 der Probe; dort steht jetzt „macht sie einen Rollback“. Vermerkt in `BL-468` (die Karten
für Deutsch meinen mit Anglizismen nur unübliche).

Nicht gebaut, mit Grund: das Interview zum Techstack (`interview.STACKS`, `BL-393`) kennt PHP wie Bash und
JavaScript noch nicht; unter Windows gibt es noch keinen Server zum Wegwerfen (die Tests mit Datenbank überspringen
dort).

Geprüft vor dem Commit: die neue Datei `geteilt/werkbank/tests/test_bl582_s84a_php_und_mariadb.py` (31 Tests, davon
die mit MariaDB nur, wenn es da ist); angepasst `test_bl582_s80_probe_php.py` (drei Aufgaben mehr), `test_kit_s9a_wissen.py`
(Zäune php, css und python in den Karten für PHP), dazu fünf alte Erwartungen, die die Liste der Sprachen oder den
Wortlaut von Frage 2 ohne PHP festschrieben. Die Werkbank-Suite: 3653 grün, 13 übersprungen (im ersten Lauf drei rot:
zwei alte Erwartungen und der Test der Karte `tests` gegen die Mindestqualität für Python, siehe Punkt 4). Die Kit-Suite:
2648 grün, `test_bl173` rot wie vor dieser Welle (im ersten Lauf dazu zwei alte Erwartungen). Gegenprobe: 32
Rückdrehungen, je einzeln, alle 32 rot, ohne Rückdrehung grün; im ersten Lauf 30 von 32 (eine Rückdrehung griff nicht,
und das Ende der Warnung bei `rufe` fiel keinem Test auf; seitdem prüft ein Test sie). ruff ohne neue Meldung, der
Zitat-Lint ruhig, `kit-readme-pruefen.py` deckungsgleich (502 Einträge, 36 offen).

Nachweis: `kit-test.sh` am gepushten Stand `11628fb` grün, 18:13 bis 18:46 (1956 s): die Regression 2057 grün, die
Werkbank in der Installation 3589 grün (mit den Tests gegen MariaDB), mit `--lokal` 2068 grün, die Zahlen im README
gemessen (265 Testdateien, 3122 Fälle), die Selbstverifikation des Kits grün.

## S83 — Abschluss von `Feld M`: was der letzte Lauf von Kaskade 6 zeigte (gebaut am 2026-12-25)

Der Owner am 2026-12-25 kurz nach 15:05, nach der Handabnahme von Kaskade 6: „Du darfst die letzte Kaskade analysieren und das
Projekt dann abschließen, alle noch verbliebenen Erkenntnisse ins Teamkit zurückspielen und dann das Projekt löschen.
Wir besprechen dann was als nächstes dran kommt. So ausführen ohne weitere Rückfragen.“ Gelesen, ohne Modell: die
Cline-Sitzung `1798203904445_qh3uo` (14:05 bis 15:05), das Log von LM Studio, das Protokoll und die Logs der Werkbank,
Beutebuch, Notizen der Rollen, Fragen, Doc und Handabnahme der Kaskade. Gemessen mit dem Code des Feldes in Node:
3000 Zufallspartien.

| Zeit | Was geschah |
|---|---|
| 14:05–14:10 | „Weiter“; `stand`. Der Berater sagt den Satz aus `BL-595` wörtlich weiter („Vor dem Strg+C ging im selben Lauf schief … „Kein Fehler“ stimmt nicht.“), dann die Frage A/B/C; um 14:10 „A“ |
| 14:10–14:27 | `plan`, Exit 0 nach 1014 s, ohne Halt. Stufe 3 im ersten Versuch nicht in Form, weil `starte` die Naht fehlte (`BL-593`), im zweiten in Form (18 s). Die Abnahmetests der drei Stufen je im ersten Versuch (81 s, 70 s, 218 s, höchstens 10 608 Token Denken), der Bestand dreimal, eine Runde für Stufe 3 (141 s). Keine leere Antwort; die Denkgrenze aus `BL-598` griff nie |
| 14:27–14:28 | Plan committet; die Sequenz baut die drei Stufen je im ersten Versuch (9 s, 5 s, 13 s) |
| 14:28–14:40 | Harry: drei Punkte, nichts. Marv: drei Punkte, ein Fund (HM-8, `schritt` wirft im selbst erzeugten Passzustand). Frank-Fix im ersten Versuch (39 s); die volle Suite 102 grün |
| 14:40–14:44 | Abschluss: die Antworten 1 bis 5, das Doc, die Kosten |
| 14:44–15:05 | Handabnahme: Der Owner probiert 20 Minuten im Browser und antwortet „A“. Der Berater fragt nach der nächsten Kaskade (Skizzen 4 bis 6) |

Die Befunde:

| # | Befund | Beleg | Eintrag |
|---|---|---|---|
| 1 | S82 griff im Feld | Die Formprüfung hielt den ersten Entwurf von `starte` an, der zweite trug die Naht. Der Testschreiber bekam die Module und die vorhandenen Tests (Anfragen mit 27 000 bis 32 000 Zeichen) und schrieb jeden Test im ersten Versuch; Probe 3 von S82 brauchte 1093 s, das Feld 1014 s | — |
| 2 | Eine verworfene Vermutung galt als eingelöst | Marvs Vermutung aus Kaskade 5 trug den Entwurf „HM-8 — legalZuege-Ergebnis ohne Nullprüfung“; der Mensch hatte sie verworfen (die Notiz trägt „Verworfen: 2026-12-23 — Entscheid des Menschen: nicht weiter verfolgen“). Eine Vermutung kommt nicht ins Beutebuch, also bekam der neue Fund aus Kaskade 6 dieselbe Nummer. `fakten` zeigte die Antwort 5 von Kaskade 5 („Offene Vermutung von Marv: Entwurf HM-8 …“) ohne den Entscheid. Der Berater schrieb in Antwort 3 („Nebenbei eingelöst: die offene Vermutung von Marv aus K5 … ist als Fund HM-8 aufgetaucht und erledigt“), in Antwort 5 und ins Doc dasselbe | `BL-600` |
| 3 | Die Handabnahme versprach das Passen nach „ein paar Zügen“ | Schritt 3: „Spiele ein paar Züge (Schwarz und Weiß abwechselnd), bis ein Spieler keinen legalen Zug hat.“ In 3000 Zufallspartien kam ein Passen nur in 35 von 100 vor, im Median erst nach dem 59. Zug; der kürzeste gefundene Weg (gierig, den Gegner einengen) brauchte acht Züge, die niemand rät | `BL-601` |
| 4 | Deutsch | „6 Läufe, 5 Hälte“ in Antwort 2, „sechs Läufe mit fünf Hälten“ im Doc; das Wort im Kit ist „Halte“ | ein Beleg in `BL-468` |

Ohne Eintrag: Im Abschluss schickte der Berater zweimal denselben Aufruf an den Editor von Cline ohne `old_text`,
obwohl die Meldung sagte, ihn nicht unverändert zu wiederholen; beim dritten Mal ging es. Das liegt bei Cline und dem
Modell, nicht im Kit.

Gebaut:

1. **`BL-600`:** Ein Entwurf ist nur mit derselben Nummer und demselben Titel ein Fund des Beutebuchs
   (`fakten.entwurf_im_buch`; `beutebuch()` trägt dafür die Titel). Trägt die Nummer dort einen anderen Fund, sagen
   die Belege zu Antwort 3 und 5 das (`stand_des_entwurfs`, `anderer_fund`). Unter „Offen nach dem letzten Closeout“
   steht je Notiz, die die Antwort 5 von damals nennt, was seither zu ihr entschieden ist (Frank-Fix, verworfen,
   geprüft; die Marken von `frankfix`) und ob ihr Entwurf eine Nummer trägt, die inzwischen ein anderer Fund hat
   (`fakten.notizen_im_text`). Am Feld selbst nachgefahren, nur lesend: Die Belege zu Antwort 3 von Kaskade 6 sagen
   jetzt „- Notiz marv/team-kaskade-5-passen-im-browser-punkt-1.md: vom Menschen verworfen (Verworfen: 2026-12-23 —
   Entscheid des Menschen: nicht weiter verfolgen): nicht mehr offen; eingelöst hat sie diese Kaskade nicht; ihr
   Entwurf HM-8 ist nicht der Fund HM-8 im Beutebuch (schritt wirft im selbst erzeugten Passzustand eine RangeError):
   Die Nummer eines Entwurfs ist nur vorgemerkt, der nächste Fund bekam sie (Kit-BL-600).“
2. **`BL-601`:** Die Anleitung zur Handabnahme (`handabnahme.SELTEN`, unter Punkt 1) und das Briefing sagen: Braucht
   eine Zusage einen Zustand, der im Gebrauch selten oder erst spät kommt, verspricht der Schritt ihn nicht nach „ein
   paar Zügen“, sondern sagt ehrlich, wie lange es etwa dauert; kommt er nicht, antwortet der Mensch C, nicht A. Einen
   kürzeren Weg nennt der Berater nur, wenn ein Test oder der Auftrag ihn belegt. Das Howto zeigt es mit einem
   Beispiel („Wenn etwas selten kommt“).

Nicht gebaut, mit Grund: ein Weg, der den Menschen in der Handabnahme gleich in eine vorbereitete Stellung bringt
(etwa über die Adresse der Seite). Das wäre eine Änderung am Produkt, die der Mensch bestellen müsste, keine am Kit;
die Naht aus S82 (`starte` nimmt den Zustand) trüge sie.

**`Feld M` im Ganzen**, vom 23.12. 10:10 bis 25.12. 15:05: sechs Kaskaden, 128 Commits, ein Spiel im Browser in
HTML, CSS und JavaScript, ganz lokal, die Tests in pytest über die Brücke zu Node (27 Testdateien, zuletzt 102 grün).
Handabnahmen: K1 bis K4 A, K5 B („das Passen wird nicht angezeigt“; daraus Kaskade 6 und `BL-588`), K6 A. Acht Funde:
sieben mit Frank-Fix erledigt, einer überholt (HM-3, Doppel von HM-2). Der Bau hielt in keiner Kaskade; jede Stufe
ging im ersten Versuch durch. `plan` hielt nur in Kaskade 6, fünfmal in sechs Läufen; der sechste ging mit S82 durch.

| Kaskade | Anfragen von `plan` | Halte von `plan` | Stufen | Harry / Marv | Frank-Fixes | Axel |
|---|---|---|---|---|---|---|
| 1 | 6 | 0 | 1 | 1 / 1 | 1 | 0 |
| 2 | 11 | 0 | 3 | 3 / 3 | 2 | 3 |
| 3 | 14 | 0 | 3 | 3 / 3 | 2 | 0 |
| 4 | 18 | 0 | 5 | 5 / 5 | 1 | 0 |
| 5 | 10 | 0 | 1 | 1 / 1 | 0 | 0 |
| 6 | 59 | 5 | 3 | 3 / 3 | 1 | 0 |

Aus `Feld M` kamen die Wellen S76 bis S79 und S81 bis S83. Die größten: was über die Brücke zu Node hochkommt, zählt
als Fehler des Codes (S76, S77), Text oder Bild in der Handabnahme (S77), die Module in Node, solange es keine Seite
gibt (S78), Ordner nach Aufgabe und `werkbank.py ordnen` (S79), kein Kopfrechnen an Stellungen (S81), die Naht in
`starte`, was der Testschreiber liest und die Grenze für das Denken (S82).

Geprüft vor dem Commit: die neue Datei `geteilt/werkbank/tests/test_bl600_bl601_s83_was_kaskade_6_zuletzt_zeigte.py`
mit 17 Tests. Die Werkbank-Suite: 3586 grün, 13 übersprungen. Die Kit-Suite: 2648 grün, `test_bl173` rot wie vor
dieser Welle. Gegenprobe: 18 Rückdrehungen, je einzeln, alle 18 rot, ohne Rückdrehung grün. ruff ohne neue Meldung,
der Zitat-Lint ruhig, `kit-readme-pruefen.py` deckungsgleich (501 Einträge, höchste Nummer `BL-601`).

Nachweis: `kit-test.sh` am gepushten Stand `3f94ca3` grün, 15:43 bis 16:16 (1993 s): die Regression 2057 grün, die
Werkbank in der Installation 3525 grün, mit `--lokal` 2068 grün, die Zahlen im README gemessen (265 Testdateien, 3122
Fälle, 340 Dateien), die Selbstverifikation des Kits grün.

**Entfernt am 2026-12-25 um 15:42**, auf das Wort des Owners: der Ordner von `Feld M`, nach dem Commit der
Erkenntnisse (`6c596c3`, `3f94ca3`) und vor ihrem Push. Er hatte keine Kopie auf GitHub; auch die Kopien des Feldes,
an denen S81 bis S83 nachgebaut und geprobt wurden, sind gelöscht. Vorher hatte sich der Berater um 15:35 selbst
beendet, nach 30 Minuten ohne Anfrage (`BL-514`): Modell entladen, LM Studio aus, die Karte frei. Die Sitzungen von
Cline, die Logs von LM Studio und die gesicherten Terminals liegen außerhalb und bleiben. Als Nächstes steht nach dem
Wort des Owners vom 2026-12-23 ein Projekt in PHP an (`BL-582`); vor dem Bau die zwei Fragen aus dem Eintrag.

**Entschieden am 2026-12-25 um 16:1x.** Gefragt, kurz und „for dummies“, wie das nächste Projekt aussehen soll: A Seiten
im Browser, die PHP baut, die Daten in einer kleinen Datenbank (empfohlen, mit einem Beispiel); B dasselbe mit den
Daten in einer Datei; C die Seite in JavaScript, PHP liefert nur die Daten. Der Owner, wörtlich: „Ja genau aber mit MariaDb statt sqlite.“
Also A mit MariaDB: Die Seiten baut PHP auf dem Server, die Datenbank ist MariaDB über PDO. Auf der Maschine fehlen
dafür MariaDB (Kandidat 11.8.9), `pdo_mysql` und `mbstring`; der Owner installiert sie selbst
(`sudo apt install mariadb-server php-mysql php-mbstring`). Was die Welle zu `BL-582` dazu braucht, steht im Eintrag.


## S82 — Was der zweite Anlauf von Kaskade 6 in `Feld M` zeigte (gebaut am 2026-12-25)

Der Owner am 2026-12-25 um 10:48, nachdem er den Lauf angehalten hatte: „Der Lauf lief an. Ich habe jetzt abgebrochen,
es gab wieder Fehler, bitte analysieren und handeln und selbständig durchziehen bis zum Update, ich bin afk.“ Während
der Analyse schrieb er dazu: „Sehr gut finde ich, dass der Consultant nach meinem STRG+C automatisch eingeschaltet wird
und entsprechend reagiert.“ Gelesen, ohne Modell: die Cline-Sitzung `1798188030824_7r9fc` (09:40 bis 10:47), das
Terminal des Beraters (tmux, gesichert), das Log von LM Studio, die vier Notizen der leeren Antworten, das Protokoll der
Werkbank und der Entwurf des Plans. Nachgebaut in einer Kopie des Feldes: die Anfrage an den Testschreiber für Stufe 3
(15 611 Zeichen; das Log nennt 15 520) und die drei Vorlagen des Entwurfs, eingesetzt wie in der Selbstprüfung.

| Zeit | Was geschah |
|---|---|
| 09:40–09:41 | „Weiter“; `stand`, die Frage A/B/C, auf „A“ fährt der Berater `plan` selbst |
| 09:41–09:46 | Schnitt, drei Stufen und Fokus in fünf Minuten, ohne Halt. Stufe 3: `starte` bestätigt das Passen per Klick und nimmt dafür `legalZuege` in den import aus `gitter.js` auf |
| 09:46–09:58 | Die Tests der Stufen 1 und 2: eine leere Antwort (162 s), eine Runde für Stufe 1, die Runden für den Bestand |
| 09:58–10:12 | Der Test für Stufe 3: leer nach 493 s (25 000 Token Denken), dann gelöst (243 s und 100 s) |
| 10:12–10:18 | Gegen die Vorlagen rot; Runde 3 (324 s, 15 500 Token Denken) urteilt: der Test |
| 10:18–10:36 | Neuer Test für Stufe 3: leer (297 s), eine Antwort, die nicht durchkam (388 s, dazu der Gegenleser 49 s), wieder leer (341 s): Exit 6 |
| 10:36–10:41 | Runde 3 noch einmal (298 s): wieder der Test |
| 10:41–10:47 | Der dritte Test für Stufe 3; nach 352 s und rund 17 000 Token Denken hält der Owner mit Strg+C an |
| 10:47 | Der Berater meldet sich von selbst, verwirft den Entwurf, bucht die Kosten und sagt: „er lief korrekt bis dahin, kein Fehler“ |

Die Befunde:

| Befund | Beleg | Eintrag |
|---|---|---|
| Stufe 3 konnte gegen die Vorlagen nie grün werden | Die Selbstprüfung setzte den geänderten import neben den alten; `spiel.js` lud nicht (`SyntaxError: Identifier 'spielAnfang' has already been declared`). Jeder Test der Stufe war rot, wie gut er auch war | `BL-597` |
| Den Weg zum Passen suchte das Modell im Kopf | `starte` beginnt immer beim Anfang. Drei leere Antworten zu Stufe 3 (493, 297 und 341 s), zwei endeten in einem Testentwurf im Denken. Mit dem Code des Plans nachgemessen: Der erste legale Zug führt nie zu einem Passen; in Zufallspartien kam eines in 4 von 12, erst um den 56. bis 59. Zug. Die Regel aus `BL-591` (kleinste Eingabe) greift nicht, `starte` nimmt keine | `BL-593` |
| Der Testschreiber sah nur `spiel.js` | Unter DATEIEN stand nur die Datei der Stufe, nicht `gitter.js` und `ansicht.js`; der Planer füllt `lesen:` nie | `BL-594` |
| „kein Fehler“ nach dem Strg+C | `stand` zeigte nur „abgebrochen (Strg+C)“; vorher vier leere Antworten (1294 s) und ein Exit 6 | `BL-595` |
| Die Notizen zeigten nicht, was das Modell dachte | Rund 20 Token je Notiz. Alle zwölf Notizen des Feldes enden mitten im Wort oder mitten in der Zeile, Endgrund stop, nach 8 700 bis 25 000 Token Denken | `BL-596` |
| Denkstufe low ändert nichts | Die Wiederholungen mit low dachten 12 000 und 18 700 Token | — (wie S81) |
| Ein Commit-Befehl des Beraters ohne Anführungszeichen | `git commit -m chore(budget): …` scheiterte an der Klammer; drei Sekunden später ging der zweite | — (er richtete es selbst) |

Gebaut:
- `jsteile.einsetzen`: Ein `import { … } from` aus einem Modul, aus dem die Datei schon so lädt, ersetzt den alten an
  seiner Stelle, mit den Namen beider (`_vereint`); jede andere Form kommt wie bisher dazu. `VORLAGE_JS` sagt es.
- Die Naht: `starte` nimmt den Zustand, mit dem es beginnt, als letztes Argument, mit dem Anfang als Vorgabe
  (`starte(wurzel, anzeige, dok, zustand = anfang())`; `main.js` ruft es ohne). Das steht in `VORLAGE_JS`, in den
  Karten `geruest` und `tests` (mit dem Beispieltest `test_starte_beginnt_mit_dem_zustand_aus_dem_test`), in
  `REGELN_BRUECKE` (der Test gibt den Zustand mit, statt den Weg dahin zu klicken), in `LEER_SATZ` und im Briefing des
  Beraters (die Naht in der Schnittstelle, wenn die Kaskade ein Verhalten mitten im Ablauf zusagt). Eine Vorlage, die
  `starte` ohne Vorgabe am letzten Argument schreibt, ist nicht in Form (`planer.naht_fehler`, `NAHT_SATZ`): In der
  ersten Probe (unten) schrieb der Planer `starte` trotz der Regel mit drei Argumenten, wie der Auftrag sie nannte.
- `abnahmetest.gelesene_js`: die Module, die die Datei der Stufe lädt, aus dem Code der Stufe und der Datei, wie die
  Stufen davor sie hinterlassen, höchstens vier; `anfrage_test(lesen=…)` stellt sie mit „(nur lesen)“ vor die Datei
  der Stufe. `abnahme_lokal` gibt sie beim Stack js mit; passt die Anfrage damit nicht ins Fenster, geht sie ohne sie.
- `stand.vor_dem_abbruch`: Endet der letzte Lauf mit Exit 130, eine Zeile mit den Halten davor (Exit außer 0 und 130)
  und den unbrauchbaren Antworten aus den Notizen derselben Zeit, mit ihrer Dauer, und „Sag dem Menschen das so;
  „kein Fehler“ stimmt nicht“. Im Feld hätte sie gelautet: „Vor dem Strg+C ging im selben Lauf (66 min) schief:
  aushaertung stufe-3: Exit 6 (Antwort unbrauchbar); 4× leere Antwort, zusammen 22 min.“
- `lmrest.strom_notiz(…, denken=…)`: die letzten 1500 Zeichen des Denkens, eingerückt (`DENKEN_NOTIZ`).
- Das Howto sagt beim Strg+C, dass der Berater zuerst nennt, was vorher schiefging, mit einem Beispiel.
- Nach der zweiten Probe (unten): `lmrest.denkgrenze(token)` schließt die Verbindung, wenn das Denken über die
  Grenze wächst, bevor ein Wort der Antwort kam (LM Studio hört dann auf: „Client disconnected. Stopping
  generation…“), mit „Denken über <token> Token, abgebrochen“ und Notiz; der Testschreiber denkt höchstens
  `DENKGRENZE` = 14 000 Stücke, der Gegenleser ohne Grenze, und die Wiederholung trägt `LEER_SATZ` (`BL-598`).
  Dazu `abnahmetest.vorhandene_tests_js`: die vorhandenen Tests, die eine Funktion der Stufe beim Namen rufen,
  höchstens zwei, zuerst die unter bestand, mit „(nur lesen)“; eine Regel in `REGELN_BRUECKE` und `LEER_SATZ`
  sagen, ähnliche Zustände von dort zu nehmen (`BL-599`).

Nicht gebaut, mit Grund: eine Suche des Wegs im Test. Gemessen mit dem Code des Plans kostet eine Partie über die
Brücke rund 6 s (49 ms je Aufruf), ein Passen kommt erst spät und nicht in jeder Partie; ein Test, der so sucht, liefe
gegen den alten Code über eine Minute. Die Naht macht denselben Test zu einem Klick.

Die Proben mit dem Modell, je in einer frischen Kopie des Feldes mit der Werkbank aus dem Kit und dem Auftrag von
Kaskade 6, wie er im Feld liegt (`werkbank.py plan`, ohne `OPENROUTER_API_KEY`; der Owner war nicht da, die Karte frei):

| Probe | Stand des Kits | Was geschah | Folge |
|---|---|---|---|
| 1, 11:19–11:24 | Naht als Regel, Module, `stand`, Notiz | Der Planer schrieb `starte` mit drei Argumenten, wie der Auftrag sie nannte, und nahm `legalZuege` in den import auf. Beim Nachbau der Selbstprüfung zeigte sich, dass genau dieser import `spiel.js` nicht laden ließ. Angehalten nach dem Fokus | die Prüfung der Naht im Planer (`BL-593`), `jsteile` (`BL-597`) |
| 2, 11:26–11:55 | dazu die Prüfung der Naht und `jsteile` | Stufe 3 trug im zweiten Versuch die Naht. Der Test für Stufe 1: leer nach 572 s (28 000 Token, Feld für Feld im Kopf geprüft), dann gelöst, aber gegen die Vorlagen rot; nach der Runde leer (272 s), dann eine Stellung, nach der das Spiel endete (`assert True is False`). Angehalten in der zweiten Runde | die Grenze des Denkens (`BL-598`), die vorhandenen Tests (`BL-599`) |
| 3, 11:57–12:15 | alles | Exit 0 nach 1093 s: drei Stufen (Stufe 3 im zweiten Versuch mit Naht), jeder Abnahmetest im ersten Versuch (138 s, 58 s und 236 s, höchstens 12 000 Token Denken), jeder sofort grün, keine leere Antwort, keine Runde. Der Test von Stufe 1 nimmt die Stellung aus `test_k3_stufe3.py`, der von Stufe 3 gibt `starte` den Zustand mit und klickt einmal. `aushaertung` danach: Exit 0, „Plan bereit“ | — |

Eine Beobachtung ohne Eintrag: Alle 14 leeren Antworten (zwölf im Feld, zwei in der Probe) brechen mitten im Wort oder
in der Zeile ab, zwei genau hinter „vorbe“, mehrere hinter einem Anführungszeichen, nie am Ende eines Gedankens. Das
liegt beim Modell oder beim Hoster, nicht im Kit; das Kit hält das Denken kurz (`BL-593`, `BL-599`) und beendet
Ausreißer früh (`BL-598`).

Geprüft vor dem Commit: die neue Datei `geteilt/werkbank/tests/test_bl593_s82_k6_naht.py` mit 24 Tests;
`test_bl395_s75d_seite_und_wissen_in_js.py` erwartet aus den Beispielen der Karten jetzt sieben grüne Tests. Die
Werkbank-Suite: 3569 grün, 13 übersprungen (ein Test dieser Welle war im ersten Lauf falsch geschrieben, nach der
Korrektur grün). Die Kit-Suite: 2648 grün, `test_bl173` rot wie vor dieser Welle. Gegenprobe: 31 Rückdrehungen, je
einzeln, alle 31 rot, ohne Rückdrehung grün. ruff ohne neue Meldung, der Zitat-Lint ruhig.

Nachweis: `kit-test.sh` am gepushten Stand `c109dad` grün, 12:36 bis 13:09 (1989 s): die Regression 2057 grün, die
Werkbank in der Installation 3510 grün, die Zahlen im README gemessen (265 Testdateien, 3122 Fälle, 340 Dateien), die
Selbstverifikation des Kits grün.

Das Update in `Feld M`, auf das Wort des Owners vom Morgen („selbständig durchziehen bis zum Update“): 13:09 bis 13:20,
Exit 0, der Selbsttest grün (Regression 1990, Werkbank 3510), committet wie in S81 mit dem Befehl des Installers
(`f526959`); die Suite des Feldes 94 grün, der Baum leer, die Karte frei. `stand` dort zeigt jetzt den Halt mit dem Satz
aus `BL-595` („Vor dem Strg+C ging im selben Lauf (66 min) schief: aushaertung stufe-3: Exit 6 (Antwort unbrauchbar); 4×
leere Antwort, zusammen 22 min.“), das Update danach und als nächsten Schritt den Plan von Kaskade 6, neu. Der Owner
startet ihn mit einer neuen Aufgabe in Cline, „Weiter.“ und A.

## S81 — Was Kaskade 6 in `Feld M` zeigte (gebaut am 2026-12-24)

Der Owner am 2026-12-24 um 21:59, nachdem er den Berater angehalten hatte: „Es gab Probleme mit K6, bitte analysieren
und handeln.“ Gelesen, ohne Modell: die Cline-Sitzung `1798108438545_q83qo` (11:34 bis 21:58), das Terminal des
Beraters (tmux, gesichert), das Log von LM Studio, die Notizen der leeren Antworten (`notizen/strom/`), das Protokoll
der Werkbank und die Entwürfe der vier Pläne. Kaskade 6 kam in zehn Stunden nicht über den Plan hinaus:

| Zeit | Was geschah |
|---|---|
| 11:34–11:40 | Handabnahme nach Kaskade 5: „B, das passen wird nicht angezeigt“, committet |
| 11:45–12:10 | Der Berater legt A/B vor (Kaskade 6 behebt es), auf „A“ schreibt er den Auftrag; eine Antwort dachte 720 s bis an die Grenze. Kein `stand` zwischen Handabnahme und Auftrag |
| 12:21–12:42 | Lauf 1 von plan (1268 s): Exit 7, Stufe 1 schon ohne Änderung grün (`Kit-BL-448`); der Auftrag ließ offen, wie das Spiel nach einem Pass weiterläuft |
| 12:43–13:45 | Der Berater prüft den Halt: sechs Antworten von 366 bis 736 s, eine bis an die Grenze; dann die Frage an den Owner, wie gepasst wird |
| 16:44–17:34 | Auf „B“ (bestätigtes Passen) schreibt er den Auftrag neu, drei Antworten von 443 bis 529 s |
| 18:52–19:00 | Lauf 2 (484 s): Exit 7, `tests/test_k4_stufe1.py` fehlte im Auftrag (`Kit-BL-500`); der Berater ergänzt sie |
| 19:03–19:24 | Lauf 3 (1231 s): Exit 6, der Abnahmetest von Stufe 1 dreimal leer (317, 293, 364 s) |
| 19:24–20:01 | Lauf 4 (2172 s): Stufe 1 nach einer leeren Antwort gelöst; Stufe 3 zweimal leer, dann verwarf der Gegenleser den Test: Er rief `src/logik/gitter.js`, das Modul lag unter `src/gitter.js`. Exit 6 |
| 20:01–20:05 | Das Kit hält den dritten gleichen Halt an; der Berater hält ihn für einen zufälligen Formfehler und legt vor: A noch einmal, B das Kit informieren |
| 21:55–21:58 | Auf „B“ gibt er dem Owner `./kit-melden.sh neu …` für sein Terminal; die Meldung blieb eine leere Vorlage |

Die Befunde:

| Befund | Beleg | Eintrag |
|---|---|---|
| `ordnen` lief nie | `stand` nannte es um 11:34 zu Recht erst für später, denn die Handabnahme stand noch aus; danach schrieb der Berater den Auftrag ohne `stand` dazwischen, und ab da wartete es bis nach Kaskade 6 | `BL-589` |
| Der Testschreiber nahm den Ordner aus dem Beispiel | Die Regeln der Brücke zeigen seit S79 `rufe("src/logik/<name>.js", …)`; die Module lagen noch direkt in `src/` | `BL-590` |
| Sieben leere Antworten, 2209 s | Endgrund stop mitten im Denken, 14 000 bis 22 000 Token; in sechs von sieben rechnete das Modell zuletzt eine Brettstellung Zug für Zug nach. Die Wiederholungen liefen schon mit Denkstufe low (`Kit-BL-34`) und dachten genauso lange | `BL-591` |
| Der Berater sah den Grund des Halts nicht | `stand`: „plan fehler Exit 6 Plan geschrieben: plans/…; Abnahmetest St“, 80 Zeichen; der Grund stand ganz im Protokoll | `BL-592` |
| Der Berater dachte lange | Zwölf Antworten über 400 s, zwei bis an die Grenze; fast alle nach einem Halt von plan. Ohne die Halte (oben) fällt das meiste weg | — |

Gebaut:
- `ordnen.zwischen` lässt `ordnen` auch zu, wenn der Auftrag der nächsten Kaskade liegt und ihr Plan noch nicht; dann
  zählt die vorige (Doc, Buchung, Handabnahme). `ordnen.texte` passt die Pfade in diesem Auftrag an
  (`offener_auftrag`, `im_auftrag`: nur ganze Pfade), `main` committet ihn mit. `stand` nennt es in diesem Zustand vor
  dem Plan: erst committen, dann `werkbank.py ordnen`.
- `abnahmetest.regeln_bruecke(wurzel)`: Liegt noch keine Datei in `logik/`, `oberflaeche/` oder `stil/`, zeigen die
  Beispiele `src/<name>.js`; dazu die Liste der Dateien unter `src/` und der Satz, dass ein Test genau diese Pfade
  nimmt. `vorlage_fuer` gibt sie beim Stack js mit; ohne Dateien bleibt `AUFTRAG_TEST_JS`, wie es war.
- `REGELN_BRUECKE`: keine Stellung und keinen Ablauf im Kopf durchrechnen, die kleinste Eingabe, die Vorbedingung im
  Test mit der Funktion des Programms. Nach einer leeren Antwort trägt die Wiederholung `abnahmetest.LEER_SATZ`
  statt „Antwort unbrauchbar“, in jeder Sprache.
- `stand.grund_kurz`: Endete der letzte Lauf mit einem Fehler, steht der Grund ganz da (bis 400 Zeichen), ohne
  „Plan geschrieben: <Pfad>; “.

Probe vorab an einer Kopie des Felds mit dem neuen Kit: `stand` nannte den ganzen Grund und `ordnen` vor dem Plan;
`werkbank.py ordnen` verschob vier Dateien, passte 24 Dateien und den Auftrag von Kaskade 6 an, 94 Tests grün in der
Kopie, ein Commit, Baum sauber. Neue Tests in `test_bl589_s81_k6_lehren.py` (13); in `test_bl587_s79_ordner_in_src.py`
braucht der Fall „Kaskade läuft“ jetzt einen Plan, und der Satz in `stand` ist neu. Gegenprobe zehn von zehn.

Nachweis: Werkbank-Suite 3543 passed, rot zwei Tests mit der alten Erwartung (die Wiederholung nach einer leeren
Antwort, die Vorlage beim Stack js), angepasst; Kit-Suite 2647 passed, rot `test_bl173` wie vorher und einmal die
Zitat-Prüfung über dieser Übergabe (ein Zukunftswort im zitierten Satz von `stand`), umgeschrieben. `kit-test.sh`
grün in 1987 s am Stand `be3470d`: Regression 2057, die Suite der Werkbank in der Installation 3487 passed, im README
265 Testdateien und 3122 Fälle.

Update im Feld auf das „A“ des Owners, 23:03 bis 23:14: erst die leere Vorlage der Meldung gelöscht
(`plans/kit-meldungen/`, nie ausgefüllt), dann `install.sh --update` mit Exit 0, Selbsttest grün (Regression 1990,
Werkbank 3487), committet mit dem Befehl des Installers (`b16221e`). Danach `werkbank.py ordnen`: vier Dateien nach
`logik/`, `oberflaeche/` und `stil/`, 24 Dateien und der Auftrag von Kaskade 6 angepasst, 94 Tests grün, Commit
`3e95d73`. `stand` nennt jetzt Schritt 2 (plan) und, dass der letzte Halt mit dem alten Kit lief. Weiter: eine neue
Cline-Aufgabe, „Weiter.“

## S80 — Die Probe für PHP (gebaut am 2026-12-24)

Der Owner während S79: „Du darfst updaten und nach Abschluss das PHP Training machen.“ PHP fehlte; er installierte es
mit `sudo apt update && sudo apt install -y php-cli` („Fertig“): PHP 8.4.29, ohne mbstring, intl und pdo_sqlite,
`zend.assertions` aus. Zehn Aufgaben unter `geteilt/werkbank/proben/php/` wie die für JavaScript (S74): Rechnen,
Texte in UTF-8 ohne `mb_…`, eine Klasse mit Zustand, ein Enum mit `match`, JSON lesen und schreiben, HTML sicher
ausgeben, ein Formular prüfen, ein JSON-Dienst als Funktion (`antwort(methode, query)` liefert Status und Inhalt,
die Seite schickt sie), einen Test schreiben (gegen vier falsche Fassungen rot), einen Fehler beheben (Plätze bei
Gleichstand). Geprüft wird mit `php -l` und einem Prüfskript in PHP, das je Fehler eine Zeile auf STDERR schreibt
und mit Exit 1 endet; ohne PHPUnit, ohne `assert`. Jede Lösung ist grün, ohne Lösung jede Prüfung rot; die
Gegenprobe in `test_bl582_s80_probe_php.py` fand eine Lücke (`strlen` statt Zeichen fiel nicht auf), seitdem prüft
Aufgabe 2 auch `kuerze('Grüße', 5)`. `probe.SPRACHEN` und `probe.ZAUN` kennen PHP.

Der Lauf nach dem Update, am 2026-12-24 von 11:08 bis 11:15, mit `lokal/qwen3.8-27b-gsq-rco-72k` (Denkstufe medium),
aus dem Kit in sauberer Umgebung, ohne OpenRouter:

| Aufgabe | Ergebnis | Versuche | Sekunden | Token (Denken) |
|---|---|---|---|---|
| 01-rechnen | gelöst | 1 | 21 | 1227 (880) |
| 02-text | gelöst | 1 | 67 | 4020 (3464) |
| 03-konto | gelöst | 1 | 25 | 1460 (985) |
| 04-farbe | gelöst | 1 | 17 | 992 (731) |
| 05-einstellungen | gelöst | 1 | 55 | 3253 (2621) |
| 06-liste | gelöst | 1 | 17 | 1030 (795) |
| 07-formular | gelöst | 1 | 54 | 3204 (2778) |
| 08-api | gelöst | 2 | 42 | 2445 (1871) |
| 09-test-schreiben | gelöst | 2 | 63 | 3729 (2702) |
| 10-fehler-beheben | gelöst | 1 | 16 | 925 (632) |

Zehn von zehn, acht im ersten Versuch, 376 s am Modell. Die beiden zweiten Versuche sahen die rote Ausgabe und die
Prüfung und lösten; was beim ersten rot war, hält das Protokoll nur mit seiner ersten Zeile fest. Die Sprache trägt,
so wie die Werkbank schneidet. Vor dem Bau die zwei Fragen aus `BL-582` an den Owner: PHP allein oder als Server zu
einer Seite in JavaScript; SQLite ja oder nein (dazu `php-sqlite3`, es fehlt).

## S79 — Ordner in `src/` und Spielstände wie im echten Ablauf (gebaut am 2026-12-24)

Der Owner am 2026-12-23 um 23:23, während Kaskade 5 in `Feld M` lief (Abschnitt darunter): „Läuft, mir ist aufgefallen
dass nicht organisiert wird im source Ordner: […] Das sollte spätestens beim nächsten Update passieren.“ Dann: „Verstanden,
für heute ist Feierabend, das Projekt läuft noch zu Ende dann mache ich den PC aus. Du kannst morgen analysieren auch wenn
alles aus war hoffe ich?“ Ich sicherte den Text im Terminal jede Minute auf die Platte (das Scratchpad liegt in `/tmp`,
einem tmpfs), bis 23:54. Am 2026-12-24: „Guten Morgen.“ Während des Baus: „Du darfst updaten und nach Abschluss das PHP
Training machen.“ Dann „Wie installiere ich PHP?“, „Befehl?“, „Wie lautet der apt Befehl?“, „Ok“ und „Fertig“: Meine
Sätze zwischen zwei Werkzeugen sah er nicht, nur die letzte Nachricht eines Zugs. PHP 8.4.29 liegt jetzt auf der Maschine.

Gelesen, nur lesend: die Sitzung des Beraters in Cline (`1798062780264_cncbe`, 22:53 bis 23:52), das gesicherte Terminal,
Plan, Notizen, Protokoll und Commits im Feld. Kaskade 5 lief von 23:17 bis 23:48: Plan 1050 s, eine Stufe, Bau 21 s im
ersten Versuch, Harry 60 s ohne Befund, Marv 275 s mit einer Vermutung, kein Frank-Fix. Die Handabnahme lag am Morgen
noch offen: Der Owner öffnete die Seite um 23:52 und schaltete aus.

| Befund | Zeit | Weg |
|---|---|---|
| Die Seite zeigt das Passen nie. Der Auftrag fragte, ob der Spieler am Zug Züge hat; `schritt` lässt aber nur einen Spieler am Zug, der Züge hat. Die Tests bauten Spielstände von Hand, die das Spiel nie erzeugt; der Plan schrieb das Seltsame unter bewusst. 2000 Zufallspartien mit dem echten Ablauf: 842 Pässe, angezeigt keiner. | — | `BL-588`; im Feld die Handabnahme mit B und ein Frank-Fix |
| Alle Dateien liegen nebeneinander in `src/`; der Schnitt verlangte es so. | — | `BL-587` |
| `bestand-1` (der Plan passt alte Tests an): zwei rote Versuche, der dritte grün; der Grund stand im Terminal. | 171 s | beobachten, verwandt mit `BL-586` |
| Marvs Vermutung (`legalZuege` liefere null): drei Versuche des Reproducers, jeder ohne Fix grün; der Owner verwarf sie. | 242 s | — |
| Der Berater dachte beim Auftrag zweimal lange nach (281 s und 213 s). | 494 s | beobachten |
| Die Handabnahme nannte Server und Browser (S78 wirkt); ihre Schritte 4 und 5 brauchen eine ganze Partie. | — | — |

Gebaut, S79: `ordnen.py` (neu) und `werkbank.py ordnen [--pruefen]`; der Schnitt in JavaScript mit Ordnern
(`planer._js_datei_fehler`, `SCHNITT_JS`, `VORLAGE_JS`); `frank.js_modul`, `frank.raise_zeilen` und Axel lesen Module in
Ordnern; Testschreiber, Handabnahme, die Karten unter `wissen/js/` und die Brücke nennen die Ordner;
`diagramm.schreiben(…, gruen=False)`; `stand.ordnen_satz`. Für `BL-588` je ein Satz in `bootstrap/consultant.md`,
`planer.FOKUS`, `sweep.MARV` und `abnahmetest.REGELN_BRUECKE`. Auf einer Kopie von `Feld M` (die Handabnahme dort mit A
gesetzt, nur in der Kopie): vier Dateien verschoben, 24 angepasst, 94 Tests grün, ein Commit, der Baum danach leer, in
9 s. Neue Tests in `test_bl587_s79_ordner_in_src.py`; die Gegenprobe fing 20 von 20 Mutationen, nachdem ich den Test zu
Axel geschärft hatte (vorher 19: Das geprüfte Wort stand zufällig auch in einem anderen Modul).

**Nachweis S79 und S80, am Stand `f22668c`:** `kit-test.sh` grün in 1986 s (10:22:56 bis 10:56:02), in sauberer
Umgebung: Suite der Werkbank in der Installation 3474 passed, Regressionstests 2057 passed, mit `--lokal` 2068, README
265 Dateien und 3122 Fälle. Der erste Lauf am Stand `407ce74` war rot, ein Test: Er las `bootstrap/consultant.md`,
und in der Installation fehlt `bootstrap/`; wie die anderen Tests zum Briefing überspringt er sich dort jetzt
(`f22668c`). Vorher die Suiten: Werkbank 3519 passed, 13 skipped; Kit 2648 passed, rot nur `test_bl173`.

**Update in `Feld M`** auf das Wort des Owners („Du darfst updaten …“): `install.sh --update` von 10:56 bis 11:07,
Exit 0, der Selbsttest mit 1990 Regressionstests und 3474 Tests der Werkbank grün. Weil die Handabnahme von
Kaskade 5 offen im Baum lag, committete der Installer nicht selbst und nannte genau seine 50 Pfade (Kit-BL-318);
die committete ich: `a49131f`. Handabnahme und Diagramm blieben draußen. `stand` nennt die Ordner, „sobald diese
Kaskade abgeschlossen ist“; `ordnen --pruefen` zeigt vier Züge und 24 Dateien; `ordnen` selbst wartet: „die
Handabnahme nach Kaskade 5 ist offen; erst sie, dann ordnen“. `werkbank.py suite` 94 passed.

## Nach S78 — Kaskade 5 in `Feld M` und Ordner in `src/` (2026-12-23)

Der Owner am 2026-12-23 um 23:23, während Kaskade 5 in `Feld M` lief, wörtlich: „Läuft, mir ist aufgefallen dass nicht organisiert wird im source Ordner: […] Das sollte spätestens beim nächsten Update passieren.“ (Den Pfad zum
Feld lasse ich aus.)

Nachgesehen, nur gelesen, der Berater lief: In `src/` liegen nach vier Kaskaden sechs Dateien nebeneinander: ein
Modul mit Regeln und Zustand ohne DOM, eines am DOM, eines, das beide verbindet, der Start, die Seite und ihr Stil.
Die Ursache steht im Kit: `planer.SCHNITT_JS` verlangt „ein Modul src/<name>.js“, und Frank, Axel und andere Teile
der Werkbank suchen Module mit `glob("*.js")` nur oben in `src/`. Die Brücke ruft ein Modul mit seinem Pfad
(`rufe("src/<name>.js", …)`), die Tests nennen ihn also wörtlich.

Der Plan, Welle S79 (`BL-587`), gebaut am nächsten Tag und vor dem nächsten Update im Feld: Ordner nach Aufgabe für
den Stack js. Die Seite `src/index.html` und ihr Start `src/main.js` bleiben oben; Module ohne DOM kommen nach
`src/logik/`, Module am DOM nach `src/oberflaeche/`, der Stil nach `src/stil/`. Der Schnitt nennt die Ordner und
lehnt ein neues Modul direkt unter `src/` ab, außer `main.js`; jede Stelle der Werkbank, die Module sucht, sucht
auch in den Ordnern. Das Update ordnet ein bestehendes Projekt einmal um: `git mv`, die Pfade in `import`, in der
Seite und in den Tests, dann die Tests und ein eigener Commit; wird ein Test rot, bleibt alles, wie es war.
Kaskade 5 läuft mit dem alten Stand zu Ende; erst das Update danach ordnet um, wie immer auf das A des Owners.

## S78 — Was Kaskade 3 und 4 in `Feld M` zeigten: die Handabnahme vor der Seite, ein Strich als keine Funktion, javascript als Name (gebaut am 2026-12-23)

`BL-583` bis `BL-585`, dazu `BL-586` offen und eine Beobachtung zu `BL-570`. Der Owner am 2026-12-23 nach Kaskade 3:
„K3 war ein ziemlich voller Erfolg, du darfst auf mein Kommando gleich analysieren, vorher noch in den Backlog PHP als weitere Sprache einplanen.“
Während PHP eingeplant wurde, lief Kaskade 4. Danach kam das Kommando:
„PHP vor Dart Flutter, also im nächsten Projekt. Du darfst jetzt [`Feld M`] analysieren.“

**Gelesen**, nur lesend, während der Berater noch lief:
- die Sitzung in Cline (eine für beide Kaskaden, 18:24 bis 20:45, 198 Nachrichten, viermal zusammengefasst);
- `notizen/protokoll.jsonl` und die Notiz unter `notizen/strom/`;
- das Terminal des Beraters (aus tmux gelesen, ohne Eingabe);
- das Log von LM Studio und die Commits seit dem Update (`78dfcc1`).

**Was lief.**
- **HM-3:** Auf „A“ setzte der Berater HM-3 mit `doppel HM-3 --setzen` auf überholt. Der Fund ging dabei auch aus `plans/frankfix.md`; S77b trug.
- **Der Zuschnitt:** Der Owner wollte drei Punkte in einer Kaskade („C, A, B alles in der Reihenfolge, eine Kaskade!“). Der Berater erklärte die eine Verantwortung je Kaskade (`BL-388`) und schlug C und A als Kaskade 3 vor, B danach. Der Owner antwortete „A“.
- **Die Kaskaden:** Kaskade 3 (legale Züge und Spielrunde, 3 Stufen) und Kaskade 4 (Oberfläche im Browser, 5 Stufen) liefen ohne Halt.
  - Im Bau je Stufe ein Versuch.
  - Harry und Marv fanden HM-5 und HM-6 in Kaskade 3 und HM-7 in Kaskade 4. Frank behob jeden im ersten Versuch, die Gegenprobe bestand.
  - Beide Handabnahmen A.
- **Ohne Auffälligkeit:** keine Kreise, keine doppelte Suche. Die Buchungen stimmen: Der Berater committete das Ledger zweimal schon vor der Buchung, doppelt gebucht ist nichts.

| Befund | Wie oft, was es kostete | Fix |
|---|---|---|
| Ohne Seite schickte `handabnahme` den Menschen an den Server. Nach Kaskade 3 (nur Logik) sah er im Browser eine Liste mit `gitter.js` statt der neuen Züge. Nach Kaskade 2 hatte der Berater gegen die Vorgabe Aufrufe in Node vorgelegt, und die trugen. | einmal; die Handabnahme prüfte nichts von Kaskade 3 | S78a, `BL-583` |
| Der Schnitt hielt an „funktion: –“ für Start, Seite und Stil. | einmal, 76 s und ein zweiter Versuch | S78b, `BL-584` |
| `wissen javascript` endete mit Exit 2. | einmal, 47 s | S78c, `BL-585` |
| Leere Antwort nach 235 s Denken: der Testschreiber bei der Aushärtung von Stufe 3 in Kaskade 3, Endgrund `stop` mitten im Wort. Das Kit fragte noch einmal. | einmal in vier Kaskaden, rund 4 min | keiner; `BL-570` beobachtet weiter |
| Der Plan dauerte 31 min (Kaskade 3) und 22 min (Kaskade 4), gut zwei Drittel davon die Aushärtung. Warum Tests neu geschrieben wurden und Runden liefen, steht nirgends. | — | `BL-586`, offen |
| Der Berater traf beim Eintragen der Antworten fünfmal den Text nicht („antwort:“ klein, `old_text` vergessen, eine Überschrift mit ersetzt) und richtete es selbst. | zusammen unter 2 min | keiner |

**S78 gebaut.**
- **S78a (`BL-583`):** Im Stack js ohne `src/index.html` nennt `handabnahme.seite` den Absatz `MODUL`: die Module in Node.
  - Je Schritt ein Befehl `node -e 'import("./src/<modul>.js").then(m => console.log(m.<funktion>(<eingabe>)))'`, höchstens 120 Zeichen.
  - Eine Meldung zeigt `.catch(e => console.log(e.message))`.
  - Mit der Seite bleibt es bei Server und Adresse.
  - `schritte_fehler` nennt einen Server ohne Seite.
  - Beide Formen laufen mit Node 20.19; die kürzere mit `import(...)` passt in die Grenze.
- **S78b (`BL-584`):** Ein Wert aus `planer.KEINE_FUNKTION` (-, –, —, keine …) gilt in der Zeile `funktion` als keine Funktion. Die Vorgabe sagt: „bei .html und .css keine Zeile funktion“.
- **S78c (`BL-585`):** `wissen.name` mit `ANDERE_NAMEN`. `wissen` und `probe` nehmen javascript, node, nodejs, py, python3, sh und shell.
- **Tests:**
  - neu `test_bl583_bl585_s78_was_k3_und_k4_zeigten.py` (17);
  - `test_bl395_s75d` legt für den Fall mit Seite jetzt `src/index.html` an;
  - Gegenprobe: 12 von 12 Mutationen gefangen;
  - die neuen Tests auch in der Anordnung der Installation: 24 passed.

**Nachweis S78.**
- Vor dem Commit: Werkbank-Suite 3488 passed (13 skipped); Kit-Suite 2648 passed, rot nur `test_bl173`.
- `kit-test.sh` grün in 1979 s am Stand `16470a9`: Werkbank in der Installation 3431 passed, Regression 2057,
  mit `--lokal` 2068; die README-Zahlen unverändert (265 Testdateien, 3122 Fälle), denn die neue Testdatei liegt
  unter `geteilt/werkbank/tests`.

**Update in `Feld M`.** Auf das „A“ des Owners, nachdem er den Berater selbst angehalten hatte („Ich habe den
Berater angehalten.“):
- `install.sh … --update` Exit 0, 21:50 bis 22:01; im Selbsttest Regression 1990, Werkbank 3431.
- Committet mit den Zeilen des Installers (7 Pfade) als `1c63bae`; der Baum ist sauber.
- `stand`: Kaskade 4 fertig, Handabnahme A, Arbeitsbaum leer. `wissen javascript` Exit 0. Die Seite ist da
  (`src/index.html`), also nennt die nächste Handabnahme Server und Adresse.
- `werkbank.py suite`: 87 passed.


## Nach S77 — Kaskade 3 in `Feld M` und PHP als weitere Sprache (2026-12-23)

Der Owner am 2026-12-23 am Abend, nach Kaskade 3 im ersten Projekt in JavaScript, wörtlich:
„K3 war ein ziemlich voller Erfolg, du darfst auf mein Kommando gleich analysieren, vorher noch in den Backlog PHP als weitere Sprache einplanen.“

**Eingeplant als `BL-582`.** Bis dahin galt seine Reihenfolge vom 2026-12-08 (wörtlich in `BL-395`): „… den Rest
können wir uns sparen.“, mit PowerShell zuletzt (2026-12-16: „PowerShell ganz hinten dran, Windows Maschine.“).
Einen Platz für PHP hat er nicht genannt; eingeordnet ist es als weitere Sprache nach Dart/Flutter (`BL-396`) und
vor PowerShell (`BL-387`), das die letzte bleibt. Vorher kommt die Probe (`werkbank.py probe php`, `BL-394`). Auf
der Linux-Maschine fehlt PHP (am 2026-12-23 nachgesehen: kein `php`; Debian 13 bietet `php-cli` mit PHP 8.4).
Den Weg im Kit (eine Brücke zu `php` wie zu Node, die Tests weiter in pytest statt PHPUnit) und die zwei Fragen
vor dem Bau nennt der Eintrag; README und Roadmap nennen die neue Reihenfolge. Die Analyse von Kaskade 3 folgt
auf sein Kommando.

**Entschieden am selben Abend (Owner), wörtlich:** „PHP vor Dart Flutter, also im nächsten Projekt. Du darfst jetzt [`Feld M`] analysieren.“
PHP ist damit die nächste Sprache und kommt im nächsten Projekt, vor Dart/Flutter; PowerShell bleibt die letzte.
Backlog, README und Roadmap sind nachgezogen.


## S77 — Was Kaskade 2 in `Feld M` zeigte: NaN über die Brücke, der Reproducer als Ursache, die Meldung nach dem Lauf, Text oder Bild in der Handabnahme (gebaut am 2026-12-23)

`BL-576` bis `BL-581`. Der Owner am 2026-12-23 kurz nach 16 Uhr, nach Kaskade 2 im ersten Projekt in JavaScript:
„K2 ist durch, inkl. Frankfixes aber ich glaube die haben sich wiederholt, einer läuft gerade. Dann noch siehe Bild, ich habe statt A B C auszuwählen einfach die Ausgabe kopiert. In diesem Projekt soll ja noch Präsentation im Browser stattfinden, es wäre daher auch nützlich einfach meine Sicht der Dinge zu pasten ob Bild oder Text.“ Das Bild zeigte die
Handabnahme im Chat: die vier Schritte des Beraters, darunter die eingefügte Ausgabe seines Terminals und die Antwort
des Beraters, er buche es als A. Um 16:14 beendete er den Berater: „Habe jetzt den Consultant beendet, bitte
analysieren und handeln.“

**Was Claude im Feld las** (nur gelesen, nichts geändert):
- Kaskade 2 (Startposition und Zugregeln, drei Stufen in `src/gitter.js`) lief von 15:16 bis 15:50, jede Stufe im
  ersten Versuch. Harry fand HM-2 (eine Koordinate 2.5 umgeht die Grenzenprüfung), Marv HM-3 (NaN als Reihe) und
  HM-4 (ein leeres Gitter). HM-2 und HM-4 behob Frank in der Kaskade. Davor, um 15:03, lief der Frank-Fix zu HM-1
  aus Kaskade 1 mit dem Update von S76 in einem Versuch durch.
- HM-3: Marvs Reproducer rief `rufe("src/gitter.js", "drehbareSteine", gitter, float("nan"), 4, "S")`. `json.dumps`
  schreibt NaN, das kein JSON ist, und Node lehnte den Auftrag ab, bevor der Code lief: „die Brücke zu Node
  scheiterte (Code 1): SyntaxError: … is not valid JSON“. Seit S76b zählte jeder Abbruch der Brücke für den Code; so
  kam der Reproducer durch. Frank versuchte dreimal denselben Fix (15:34 bis 15:37), Axel nannte den Reproducer
  selbst als Ursache und suchte acht Minuten einen neuen Test (mit 0.5 statt NaN war er ohne Fix grün: Der Fix zu
  HM-2 um 15:34 hatte den Fehler schon behoben). HM-3 ging an den Menschen. Das waren die Wiederholungen, die der
  Owner sah.
- Nach dem Abschluss schrieb der Berater einen Frank-Fix mit `Fund: HM-3` und darunter `Geänderte Datei:
  tests/test_hm3_gitter.py`, dem Reproducer selbst, wie das Briefing es für einen anderen Test sagt (S70). `stand`
  nannte den Lauf. Um 16:01 endete er mit Exit 3; der Hinweis danach sagte nur Exit 3 und „Im Protokoll der Werkbank
  steht dazu nichts Neues“, der Grund stand nur im Terminal. Bis 16:08 las der Berater den Code des Kits, fuhr den
  Befehl selbst noch einmal („ist keine vorhandene Testdatei“), rief NaN in Node auf (`[]`, behoben), und `doppel
  HM-3` fand keinen Beweis: Franks Test war mit der alten Brücke an jedem Stand rot. Dann fragte er den Owner, HM-3
  von Hand auf überholt zu setzen; der Owner beendete ihn um 16:14, ohne zu antworten.
- In der Handabnahme fügte der Owner statt A, B oder C die Ausgabe seines Terminals ein; der Berater verglich sie
  Schritt für Schritt und buchte A, richtig. Um 16:08 fuhr er `werkbank.py diagramm` noch einmal, nach dem Commit der
  Handabnahme: Das Diagramm verlor sein Grün und lag offen im Baum.

| Welle | Was | Größe |
|---|---|---|
| S77a | Die Brücke trägt NaN, Infinity und -Infinity in beide Richtungen, in jeder Tiefe, und undefined als Argument (`UNDEFINIERT`); in der Konsole steht NaN statt null. Was sie nicht tragen kann (etwa ein set) und ein Auftrag, der kein JSON ist, sind `BrueckenFehler` und zählen für den Test. Die Regeln für den Test nennen `float("nan")`, `math.isnan` und `UNDEFINIERT` (`BL-576`, `BL-577`) | S |
| S77b | Der Beweis eines Doppels nimmt die Brücke an jedem Stand aus dem Arbeitsbaum. Nennt ein Frank-Fix den Reproducer des Funds als `Geänderte Datei`, nennt die Startprüfung ihn und den Weg: bewiesen behoben, die Frage nach überholt mit `doppel --setzen`, das den Fund auch aus dem Frank-Fix nimmt; sonst die Reproschritte ausprobieren, dann überholt oder ein Frank-Fix mit neuem Test. `stand` nennt den Lauf erst, wenn die Startprüfung besteht (`vorpruefung`), und den Weg schon beim eskalierten Fund (`BL-578`) | M |
| S77c | Hält ein Lauf, den der Vermittler fährt, trägt der Hinweis an den Berater die Meldung aus dem Terminal (die letzten Zeilen `werkbank: …`); im Terminal steht alles wie vorher (`BL-579`) | S |
| S77d | In der Handabnahme darf der Mensch statt A, B oder C einfügen, was er sieht: die Ausgabe aus dem Terminal oder ein Bildschirmfoto. Der Berater vergleicht je Schritt und schreibt A oder B mit dem, was er darin sieht; ein Bild, das er nicht sicher liest, fragt er nach (`BL-580`). Ein Diagramm, dessen Aufbau sich nicht geändert hat, bleibt Byte für Byte, wie es committet ist, mit seinem Grün (`BL-581`) | S |

**Bilder.** Das Hausmodell lädt in LM Studio mit seinem Bildteil (`mmproj`), Cline 4.1.30 nimmt png, jpeg und webp
aus der Zwischenablage (Strg+V) und hat dafür auch „Add Files & Images“, und der Vermittler reicht ein Bild
unverändert an LM Studio weiter (ein Test). Mit dem Modell selbst ist es noch nicht probiert; die erste echte Probe ist
die nächste Handabnahme mit einem Bild.

**Geprüft an einer Kopie des Felds** (Stand 16:00, vor der Frage des Beraters): Mit der neuen Brücke im Commit des
Updates beweist `stand` HM-3 als behoben (rot beim Auftrag `115f569`, grün seit `202f5f2`, dem Fix zu HM-2), nennt den
Frank-Fix nicht als Lauf, sondern den Weg, und schlägt `doppel HM-3 --setzen` vor. Das setzt „überholt (Doppel von
HM-2, Fix 202f5f2)“, nimmt Franks Test als Regressionstest dazu und HM-3 aus dem Frank-Fix, in einem Commit; danach
nennt `stand` die nächste Kaskade. `werkbank.py diagramm` stellt das committete Diagramm mit seinem Grün wieder her.

**S77 gebaut.** 37 Tests in vier Dateien (S77a 11, S77b 11, S77c 9, S77d 6). Zwei ältere Tests verlangten einen Satz
wörtlich: den Satz im Briefing über den Halt (`BL-479`) und die Zeile 4 der Handabnahme (`BL-510`). Beide stehen wie
vorher da; das Neue steht dahinter, in einem eigenen Satz und einer eigenen Zeile. Die Gegenprobe baute 54 Fehler in
den Code und das Briefing von S77 ein, je einen: zuerst machten 52 einen Test rot. Zwei Tests hatten Daten, die den
Fehler nicht zeigen konnten: NaN in einer Liste kam über den Hin- und Rückweg wieder als NaN an, auch wenn Node die
Liste nicht entschlüsselte, und die Zeilen des Kits standen ganz am Ende von stderr. Beide prüfen jetzt schärfer (was
beim Code ankommt; eine Zeile ohne das Kit am Ende), danach 54 von 54. Vor dem Commit die Werkbank-Suite 3471 passed,
13 skipped, und die Kit-Suite 2648 passed, rot nur `test_bl173` wie immer.

**Nachweis S77, am Stand `3325073`:** `kit-test.sh` grün in 1961 s (17:30 bis 18:03), in sauberer Umgebung (Suite der
Werkbank in der Installation 3414 passed; Regressionstests 2057 passed, mit `--lokal` 2068 passed); die README-Zahlen
gemessen (340 Dateien, 265 Testdateien, 3122 Fälle, 483 Einträge im Archiv, 35 offen, höchste Nummer `BL-581`). Ein
erster Lauf am Stand `54bee39` hielt in Schritt 5d: Die drei neuen Tests des Briefings lasen `bootstrap/consultant.md`,
das in einer Installation nicht neben der Werkbank liegt. Sie überspringen sich jetzt wie die älteren Tests des
Briefings (`3325073`); in der Anordnung einer Installation waren die vier neuen Dateien danach grün, bevor
`kit-test.sh` neu lief. Nach der letzten Zeile standen wieder drei Warnungen der Shell (getcwd), ohne Einfluss auf den
Exit.

**Das Update in `Feld M`** (auf das „A“ des Owners, 18:07 bis 18:17): `install.sh … --update` mit Exit 0, einbahnig
wie installiert, Selbsttest grün (Regressionstests 1990 passed, Suite der Werkbank 3414 passed), 17 Pfade, committet
mit den beiden Zeilen des Installers (`78dfcc1` in `Feld M`). Danach dort, ohne Modell: Die Brücke ist die des Kits;
`werkbank.py diagramm` meldete „unverändert“ und stellte das committete Diagramm mit seinem Grün wieder her, der Baum
war danach leer; `stand` beweist HM-3 als behoben (rot beim Auftrag `115f569`, grün seit `202f5f2`, dem Fix zu HM-2),
nennt den Frank-Fix nicht als Lauf, sondern den Weg, und fragt nach überholt; die Tests des Projekts mit
`werkbank.py suite` 33 passed. HM-3 setzt der Berater auf das Wort des Owners mit `doppel HM-3 --setzen`: in Cline
eine neue Aufgabe, dann wie gewohnt.

## S76 — Was Kaskade 1 in `Feld M` zeigte: der Frank-Fix in JavaScript und das Diagramm für jede Sprache (gebaut am 2026-12-23)

`BL-574`, `BL-575`, `BL-538`. Der Owner am 2026-12-23 um 10:52, nach Kaskade 1 im ersten Projekt in JavaScript:
„K1 ist durch, ein Frankfix läuft, ich glaube momentan auf Fehler, […]/plans/diagramm.md darfst du gleich mal untersuchen und ein entsprechendes Update fahren, vor allen Dingen ausrüsten für alle unterstützten Sprachen und Frameworks. Ich muss jetzt afk daher hast du eine ausdrückliche Ausnahmegenehmigung zum handeln bis inkl. Update einspielen. Du kennst die Regeln, Ausführung.“ Kurz danach: „Übrigens darfst du auch das lokale Modell ausnahmsweise selbstständig
beenden da ich wie gesagt afk bin.“ Der Pfad im ersten Satz ist der Ordner von `Feld M`; er steht nicht im Kit.

**Was Claude im Feld las** (nur gelesen, nichts geändert):
- Kaskade 1 (eine Stufe, „Verifikationsfähigkeit herstellen“: das leere Gitter in `src/gitter.js`) lief von 10:28
  bis 10:42, die Handabnahme um 10:47 mit „A“. Marv fand: `leeresGitter(999999999, 999999999)` lässt Node mit vollem
  Speicher abbrechen (Exit 134), statt einen RangeError zu werfen. Franks Reproducer-Test rief genau das auf, mit
  `pytest.raises(JsFehler, match="RangeError")`; die Brücke meldete RuntimeError mit den Adressen des Stapels von V8,
  und die Werkbank nannte den Test um 10:39 „scheitert an sich selbst (Ausnahme im eigenen Code des Tests)“. Die
  innerste Stelle im Projekt war `tests/jsbruecke.py`, ein Hilfsmodul unter dem Test-Ordner. So galt in JavaScript
  jede Ausnahme des Codes als Fehler des Tests, nur ein assert nicht; der Fund blieb eine Vermutung.
- Auf seine Frage zum Frank-Fix (A des Owners) legte der Berater `plans/frankfix.md` an, mit der Zeile
  `Aus: marv/team-kaskade-1-verifikation-punkt-1.md`: der Pfad, wie `fakten` ihn unter „Was offen ist“ nennt (ab dem
  Notizordner), so wie das Briefing es sagt. `frankfix` suchte ihn ab der Wurzel und endete um 10:48 vor dem Lauf mit
  Exit 3: „die Notiz … fehlt“. Bis 10:55 las der Berater im Code des Kits nach der Ursache, ohne etwas zu ändern.
  Den Block hatte er wie im Briefing in einen Zaun gesetzt; der schließende Zaun wäre in den Fund im Beutebuch
  gekommen.
- `plans/diagramm.md` zeigte unter Aufbau nur: „Kein Python-Code im Produktivcode; den Aufbau zeigt das Diagramm
  bisher nur für Python (Kit-BL-538).“

**Was Claude tat.** Um 10:55 beendete Claude den Berater mit Strg+C in seinem Terminal, wie im Howto (die Ausnahme
des Owners); die Werkbank entlud das Modell und stoppte den Server von LM Studio. Im Feld blieb alles, wie es war:
Arbeitsbaum leer, letzter Commit die Handabnahme.

| Welle | Was | Größe |
|---|---|---|
| S76a | `frankfix` findet eine Notiz ab der Wurzel (wie `stand` sie nennt) und ab dem Notizordner (wie `fakten`), auch mit `--verwerfen` und `--geprueft`; fehlt sie, nennt die Meldung beide Stellen. Ein Zaun beendet einen Block und gehört nicht dazu (`BL-574`) | S |
| S76b | Was über die Brücke hochkommt, zählt für den Code: JsFehler, der Abbruch von Node und die Frist der Brücke; was die Brücke am Aufruf des Tests ablehnt (ein Export, ein Modul oder ein Element, das es nicht gibt), bleibt beim Test. Die Brücke nennt den Grund eines Abbruchs (`FATAL ERROR: … heap out of memory`) mit Signal und die Frist in einem Satz (`BL-575`) | S |
| S76c | Der Aufbau im Diagramm für Bash, JavaScript mit Seite und Stil, Dart und Flutter (`aufbau_sprachen.py`), auch gemischt mit Python; dazu die Quellen Seite im Browser, Speicher im Browser, Speicher auf dem Gerät und Bildschirm (`BL-538`) | M |

**Wie der Aufbau ohne Syntaxbaum liest.** Python bleibt bei ast. Für die anderen Sprachen gelten Regeln aus dem
Text, nie ausgeführt: In Bash die Funktionen und der Startblock aus `bashteile`, ein Aufruf ist ein Wort an der Stelle
eines Befehls (nach `;`, `|`, `&&`, `$(`, `then`, `do` …), Kommentare, Zeichenketten, heredoc, Muster im case und
Tests in `[[ ]]` zählen nicht; sqlite3 ist die Datenbank, curl der REST-Dienst, echo und read das Terminal, eine
Umleitung in eine Datei die Dateien, jeder andere Befehl ein Programm. In JavaScript die Teile aus `jsteile`, die
imports mit Alias, Namensraum und `export default`, der Code oberster Ebene als Start; die Seite lädt ihre Module
(`<script src>`) und ihren Stil (`<link rel="stylesheet">`), und wer das DOM anfasst, geht zur Seite. In Dart und
Flutter die Stücke oberster Ebene nach Klammern, Klassen, Mixins und Funktionen, `main` als Start; `runApp` und jedes
Widget gehen zum Bildschirm, `SharedPreferences` zum Speicher auf dem Gerät, das Paket http zum REST-Dienst.

**Geprüft an Kopien des Felds.** In einer Kopie von `Feld M` geht die Datei des Frank-Fixes jetzt durch die
Startprüfung (Notiz gefunden, Block ohne Zaun, Ort `src/gitter.js`); der Reproducer-Test aus dem Feld ist mit der
alten und der neuen Brücke rot aus dem richtigen Grund (`frank._urteil` ohne Einwand). Die Beispiele der Karten in
JavaScript ergeben das Bild: Die Seite startet `main.js` und lädt `style.css`, der Start ruft `starte`, die Ansicht
geht zur Seite. Ein Skript in Bash (Startblock, case, heredoc) und eine kleine App in Flutter (main, runApp, zwei
Widgets, Speicher auf dem Gerät, REST) ergeben je ihr Bild, ohne Kanten aus Kommentaren und Zeichenketten.

**S76 gebaut.** 48 Tests in drei Dateien (S76a 11, S76b 19, S76c 18); ein älterer Test des Diagramms verlangte den
Hinweis auf Python und sieht jetzt den Aufbau eines Skripts in Bash. Die Gegenprobe baute 46 Fehler in den Code von
S76 ein, je einen: 45 machten einen Test rot, einer blieb grün, ein Muster, das nie greifen konnte (eine Meldung ohne
Präfix des Codes bleibt ohnehin beim Test); es ist weg, danach 46 von 46. Die Werkbank-Suite war vor der Doku mit
3434 passed grün.

**Nachweis S76, am Stand `9eb244e`:** `kit-test.sh` grün in 1972 s (11:44 bis 12:17), in sauberer Umgebung (Suite der
Werkbank in der Installation 3380 passed; Regressionstests 2057 passed, mit `--lokal` 2068 passed); die README-Zahlen
gemessen (340 Dateien, 265 Testdateien, 3122 Fälle, 477 Einträge im Archiv, 35 offen, höchste Nummer `BL-575`). Nach
der letzten Zeile standen drei Warnungen der Shell (getcwd), ohne Einfluss auf den Exit. Am selben Stand davor die
Kit-Suite 2648 passed, rot nur `test_bl173`, und die Werkbank-Suite 3434 passed.

**Das Update in `Feld M`** (auf die Ausnahme des Owners, 12:17 bis 12:28): `install.sh … --update` mit Exit 0,
einbahnig wie installiert, Selbsttest grün (Regressionstests 1990 passed, Suite der Werkbank 3380 passed), elf Pfade,
committet mit den beiden Zeilen des Installers (`1ded4f2` in `Feld M`). Danach dort: die Brücke wie im Kit, die Tests
des Projekts 9 passed, die Datei des Frank-Fixes geht durch die Startprüfung (Notiz von Marv, Block ohne Zaun, Ort
`src/gitter.js`). `werkbank.py diagramm` schrieb das Diagramm neu, mit dem Aufbau (`src/gitter.js` mit
`leeresGitter`, grün als neu), committet, wie das Verb es vorschlägt (`8271c49` in `Feld M`). Den Frank-Fix fährt der
Berater, wenn der Owner zurück ist: in Cline eine neue Aufgabe, dann wie gewohnt; das Modell lädt Claude nicht ohne
sein Wort.

## S75 — Das Kit lernt das Frontend: eine Seite in HTML, CSS und JavaScript (gebaut am 2026-12-23)

`BL-395`. Der Owner am 2026-12-08 nach Welle S8: „Reihenfolge: Python, Bash, Pwsh, plain HTML CSS JS für das Frontend
möglich? Danach dann noch Dart Flutter für Android Apps, den Rest können wir uns sparen.“ Am 2026-12-16: „PowerShell
ganz hinten dran, Windows Maschine.“ Am 2026-12-22 nach dem Abschluss der Felder: „Ich denke als nächstes kommt das
Frontend lastige dran oder was meinst du?“ (Claude: ja), dann „Du darfst jetzt anfangen und der PC bleibt an.“ (dazu
die Stufe der Sorgfalt: die höchste) und um Mitternacht: „Ich gehe jetzt schlafen und erwarte dass hier ohne
Unterbrechung bis zum Ende weitergearbeitet wird.“

| Welle | Was | Größe |
|---|---|---|
| S75a | Der Stack `js` in der Tabelle der Sprachen, dazu Seite und Stil als ganze Dateien (`wege.GANZE`); `jsteile.py` zerlegt ein ES-Modul in seine Teile, setzt sie ein und prüft mit `node --check`; die Brücke von pytest zu Node (`js/jsbruecke.py`, `js/jsbruecke.mjs`) mit einem kleinen DOM; `bau` baut eine Stufe in JavaScript und lehnt ab, wenn `package.json` mit `"type": "module"` oder die Brücke fehlt; beide Installer fragen `python`, `bash` oder `js` (`pwsh/install.ps1` blind) | M |
| S75b | Der Plan in JavaScript: Schnitt, Vorlage im Zaun `javascript`, Seite und Stil als Ganzes; der Testschreiber des Abnahmetests ruft den Code über die Brücke | M |
| S75c | Frank, Harry, Marv, Axel und die Aushärtung lesen JavaScript: Teile eines Moduls, der Zaun je Datei (`wege.zaun`), Seite und Stil nur im Stack `js` (`wege.endungen`), der Reproducer-Test über die Brücke, die Namen der Brücke bei Axel | M |
| S75d | `im_seite` lädt die Seite wie der Browser, ein Element der Brücke trägt Kinder; neun Karten unter `wissen/js/`; die Handabnahme einer Seite nennt den kleinen Server; das Howto erklärt ein Projekt in JavaScript mit Beispielen | M |
| S75e | Die Mindestqualität im Bau: `jsguete.py`, zehn feste Regeln aus den Karten, ohne npm | S |

**Der Weg.** Das Produkt ist JavaScript als ES-Module unter `src/`, dazu `index.html` und `style.css`, ohne Pakete
und ohne npm. Die Tests bleiben pytest: Rot vor dem Bau, grün danach, der Abnahmetest, Frank, Axel und die volle
Suite bauen darauf, und eine zweite Welt mit `node --test` hätte jede dieser Prüfungen doppelt gebraucht. Ein Test
ruft den Code über die Brücke: `rufe("src/regeln.js", "imBrett", 7, 7)` lädt das Modul in einem eigenen Lauf von
Node und bringt das Ergebnis als Python-Wert zurück, `JsFehler` mit Name und Text, wenn es wirft; `im_dom` gibt ihm
ein kleines DOM (Elemente, Klassen, `dataset`, Ereignisse mit Aufsteigen, einfache Selektoren) und Platzhalter für
Elemente, das Dokument und Funktionen, die ihre Aufrufe merken; `im_seite` lädt die Seite selbst, ihren body, ihre
Module, dann die Klicks.

**Was der Bau fand.** Node 20 meldet `node --check datei.js` mit Exit 0 auch bei manchem Syntaxfehler in einem
ES-Modul, wenn die `package.json` daneben kein `"type": "module"` trägt. Darum prüft die Werkbank den Code einer
Vorlage über stdin (`node --input-type=module --check`), jedes Projekt in JavaScript bekommt die `package.json` vom
Installer, und `bau` lehnt ohne sie ab. Der Planer verlangt `src/main.js` als einzigen Start; das ließ sich mit
`rufe` und `im_dom` nicht prüfen (beim Laden fehlte das DOM noch) — dafür kam `im_seite`. Und eine Seite, per
Doppelklick geöffnet, bleibt leer: Von `file://` lädt der Browser keine Module. Die Handabnahme und das Howto nennen
darum den kleinen Server: `python3 -m http.server -d src 8000`, dann `http://localhost:8000/`.

**Die Karten.** Gerüst und Start, Zustand und Regeln, DOM und Ereignisse, die Seite, ihr Stil, Fehler, Tests,
Code-Stil und Fallen; je eine mit Regel, Beispiel und dem, was man nicht tut. Ihre Beispiele gehören zusammen: Aus
ihnen allein entsteht ein kleines Brettspiel (`regeln.js`, `ansicht.js`, `spiel.js`, `main.js`, die Seite, ihr
Stil), und die sechs Tests der Karte `tests.md` sind darin grün; das prüft die Suite. Am 2026-12-23 um 0:44 lud
Firefox ESR (ohne Fenster) dieses Projekt über den kleinen Server: Überschrift, „Am Zug: schwarz“, das Brett mit 8 ×
8 Feldern, mit vier Steinen in der Mitte die Steine in Schwarz und Weiß.

**Die Mindestqualität.** Für Bash prüft der Bau mit `shellcheck`, für Python mit `ruff`. Für JavaScript liegt ohne
npm kein Werkzeug auf der Maschine; die Werkbank prüft selbst (`jsguete.py`), mit den Regeln aus den Karten: kein
`var`, `===` statt `==`, kein HTML aus Text (`innerHTML` nur zum Leeren), kein `document.write`, kein `eval`, kein
leeres `catch`, kein `throw` mit Text, kein `import` ohne `.js`, kein `debugger`, kein CommonJS. Wie bei den anderen
zählt nur, was eine Stufe neu hineinbringt.

**Was noch nicht belegt ist.** Ein Projekt im Feld: viele Stufen, große Dateien, lange Anfragen, eine Kaskade nach
der anderen mit dem lokalen Modell. Das zeigt erst das nächste Feld.

**S75 gebaut** (in der Nacht zum 2026-12-23, in einem eigenen Arbeitsbaum, solange im Hauptbaum der Nachweis von
S73 und S74 lief). 101 Tests in sechs Dateien (S75a 20 und 16, S75b 7, S75c 17, S75d 7, S75e 34), dazu je Karte in
JavaScript die Prüfungen der Karten. Die Gegenprobe baute 45 Fehler in den Code von S75 ein, je einen; 43 machten
einen Test rot. Zwei blieben grün: `bau` ohne die Prüfung, dass ein Versuch in einem Modul nur die Teile aus
`funktion:` ändert, und `jsguete` mit einem `import` in einem Kommentar. Für beide kam ein Test dazu; danach 45 von
45. Die ganze Werkbank-Suite fand zwei Feldtests, die S75c verletzte (einer ersetzt `doppel_kandidaten` mit zwei
Argumenten, einer will im Sweep keinen Weg aus `werkbank.toml` sehen; den Stack für die Endungen lesen ist keiner),
die Kit-Suite zwei Texttests (die Zeile zu Frage 2 im Howto, die Bedingung im pwsh-Installer); alle vier sind auf
dem neuen Stand, rückwärtsgleich. Am Stand `851157c` die Werkbank-Suite 3385 passed, die Kit-Suite 2648 passed,
rot nur `test_bl173`.

**Nachweis S75, am Stand `ff4c0e3`:** `kit-test.sh` grün in 1961 s, in sauberer Umgebung (Suite der Werkbank in der
Installation 3332 passed; Regressionstests 2057 passed, mit `--lokal` 2068 passed); die README-Zahlen gemessen (340
Dateien, 265 Testdateien, 3122 Fälle, 474 Einträge im Archiv, 36 offen). Die Beispiele der Karten lud Firefox ESR
über den kleinen Server wie beschrieben. Offen bleibt das Feld; welches Projekt, entscheidet der Owner.

**Das nächste Feld** (2026-12-23). Auf die Frage „A (empfohlen): Reversi als nächstes Projekt. Du installierst es
selbst und antwortest auf Frage 2 mit `js`. B: etwas anderes.“ wählte der Owner, wörtlich: „Ok, A.“ Das nächste Feld
ist Reversi im Browser, im Kit `Feld M`; er installiert es selbst nach dem Howto, wie `Feld K` und `Feld L`. Die
Probe für HTML, CSS und JS fährt er nicht noch einmal: Mit dem Hausmodell lief sie in S74. Das Howto sagt das jetzt
im Abschnitt zu JavaScript; nur wer ein anderes Modell nimmt, fährt sie vorher selbst.

Vorher fuhr Claude den Installer so, wie der Owner ihn fährt, in einem Wegwerf-Ordner im Scratchpad: den Ordner nach
Abschnitt 1, dann `install.sh … --lokal --nur-bash` in einem Terminal (pty), jede Antwort erst, wenn ihre Frage
dastand (Zweck ein Satz, Sprache `js`, Technik und Auslieferung mit Enter). Exit 0 nach zehn Minuten:
`stack = "js"`, Brücke und `package.json`, in `AGENTS.md` die Technik und die Auslieferung für eine Seite,
Regressionstests 1990 passed, Suite der Werkbank 3332 passed, „✓ Committet“, `git status` leer. Der Prüfbefehl
endet dort mit 5 (noch kein Test); `bau` nimmt das als leeren Bestand. `wissen js` und `wissen js seite` laufen
wie im Howto. Auf der Maschine liegen Node.js 20.19.2, Python 3.13.5 und git 2.47.3; LM Studio hat kein Modell
geladen, die Karte ist frei.


## S74 — Die Probe einer neuen Sprache (gebaut am 2026-12-22)

`BL-394`, entschieden am 2026-12-08 („Vorschlag angenommen.“): vor der Welle einer neuen Sprache fünf bis zehn typische
Aufgaben über die Werkbank. Am 2026-12-22 der Owner: „Ich denke als nächstes kommt das Frontend lastige dran oder was
meinst du?“ (Claude: ja), dann „node.js ist installiert, wie lange dauern deine Punkte 2 bis 4?“ und „Du darfst jetzt
anfangen und der PC bleibt an.“

| Welle | Was | Größe |
|---|---|---|
| S74 | `probe.py`: `werkbank.py probe <sprache> [--aufgabe <name>]`; `proben/js/`: zehn Aufgaben mit je einer Lösung unter `loesungen/`; beide Installer legen `proben/` mit `--lokal` ab (`pwsh/install.ps1` blind, siehe `plans/windows-nachweis.md`); Anleitung | S |

Eine Aufgabe ist eine Datei mit Titel, Ziel, Befehl, Auftrag, den Dateien, die das Modell sieht, und den Prüfungen,
die es erst sieht, wenn sie rot sind. Gefragt wird das Modell von `plan` (`lokal/qwen3.8-27b-gsq-rco-72k`, Denkstufe
medium), bis zu drei Mal; die nächste Anfrage trägt den vorigen Text, den Kern der roten Ausgabe und die Prüfungen,
wie die Selbstprüfung von `plan`. Je Anfrage eine Zeile im Protokoll (Art `probe`), am Ende ein Bericht unter
`notizen/probe/`. Die Lösungen prüft die Suite: Mit ihr ist jede Aufgabe grün, ohne sie rot. Damit misst die Probe
das Modell und nicht einen kaputten Test.

Die zehn Aufgaben für HTML, CSS und JS: ein leeres Gitter, die Nachbarn eines Felds, ein Feld setzen ohne das Gitter
zu ändern, Werte zählen, das Gitter ins DOM zeichnen (mit einer Attrappe des DOM), ein Klick auf eine Zelle, die Seite
in HTML, der Stil in CSS, einen Test mit `node:test` schreiben, der vier falsche Fassungen fängt, und einen Fehler aus
einem roten Test beheben. Der Lauf am 2026-12-22, 23:34 bis 23:36:

| Aufgabe | Ergebnis | Versuche | Sekunden | Token (Denken) |
|---|---|---|---|---|
| 01-gitter | gelöst | 1 | 12 | 692 (516) |
| 02-nachbarn | gelöst | 1 | 10 | 572 (305) |
| 03-setze | gelöst | 1 | 14 | 809 (655) |
| 04-zaehle | gelöst | 1 | 23 | 1378 (1192) |
| 05-zeichne | gelöst | 1 | 16 | 963 (733) |
| 06-klick | gelöst | 1 | 10 | 567 (411) |
| 07-seite | gelöst | 1 | 6 | 325 (189) |
| 08-stil | gelöst | 1 | 6 | 320 (183) |
| 09-test-schreiben | gelöst | 1 | 12 | 680 (454) |
| 10-fehler-beheben | gelöst | 1 | 17 | 1001 (673) |

Zehn von zehn im ersten Versuch, zusammen 125 s. Die Sprache trägt, so wie die Werkbank schneidet: eine Funktion je
Stufe, die Schnittstelle genau. Was die Probe nicht zeigt: große Dateien, viele Stufen, lange Anfragen; das zeigt erst
das Feld. Damit folgt `BL-395`.

**S74 gebaut** (2026-12-22). 19 Tests, darunter je Aufgabe der Lauf mit und ohne Lösung (mit Node.js). Eine
Installation mit `--lokal` legt die 20 Dateien unter `proben/` ab; die Werkbank darin gleicht der im Kit Datei für
Datei. Vor dem Commit die Werkbank-Suite: 3246 passed, rot nur ein Test, der Namen in der Werkbank sucht. Der Kopf
des neuen Tests zitierte ein Wort des Owners, das wie ein Name aussieht; das Zitat ist gekürzt, beide Tests danach
grün. Die Kit-Suite: 2648 passed, rot nur `test_bl173`.

**Nachweis S73 und S74, am Stand `86e4c67`:** `kit-test.sh` grün in 1946 s, von 0:10:30 an (nach dem Fenster von
`BL-382`), in sauberer Umgebung (Suite der Werkbank in der Installation 3195 passed; Regressionstests 2057 passed,
mit `--lokal` 2068 passed); die README-Zahlen gemessen (340 Dateien, 265 Testdateien, 3122 Fälle, 473 Einträge im
Archiv, 37 offen).


## S73 — Kein Fix für eine Änderung, die es nicht gab (gebaut am 2026-12-22)

Der Owner, nachdem er Node.js installiert hatte: „node.js ist installiert, wie lange dauern deine Punkte 2 bis 4?“
Auf die Antwort (BL-573 rund 2 h, die Probe rund 1,5 h, die Welle für das Frontend 1 bis 1,5 Tage): „Du darfst jetzt
anfangen und der PC bleibt an.“ (dazu die Stufe der Sorgfalt: die höchste)

Gebaut für `BL-573`, aus der letzten Analyse von `Feld L` (Abschnitt „Abschluss von `Feld L` und `Feld K`“, Punkt 3):

| Welle | Was | Größe |
|---|---|---|
| S73 | `sweep.funktionskoepfe`, `alte_inhalte`: die Köpfe der Abschnitte im Diff für Harry und Marv; `bausteine.faelle_am_stand`, `_art`: ein Test an einem Stand aus `git archive`, je Fall die Art der Meldung; `frank.keine_regression`, `erwartung`, `BLEIBT`, `WIDERLEGT`: kein Auftrag für Frank, wenn ein Fund über etwas, das bleiben soll, schon vor der Kaskade genauso scheitert; Anleitung | S |

1. **Die Köpfe.** git schreibt hinter `@@ … @@` die Zeile vor dem Abschnitt. Der nachgebaute Fall zeigt es: Fügt die
   Kaskade `_cmd_saison` hinter `_cmd_spieltag` ein, steht im Kopf `def _cmd_spieltag(db_path):`. Jetzt steht dort
   „geändert: `_cmd_saison` (neu)“: die Funktionen und Klassen der geänderten Zeilen, hinzugefügte im neuen Stand,
   entfernte im alten, mit „(neu)“ und „(entfernt)“. Ohne solche Zeilen bleibt nur `@@ … @@`. Der Rumpf des Diffs
   bleibt Zeile für Zeile gleich; die Teile eines Punkts (`teiltexte`) bekommen dieselben Köpfe.
2. **Keine Regression dieser Kaskade.** `sweep` gibt Franks Auftrag den Stand vor der Kaskade mit (`f["vorher"]`).
   Sagt die Erwartung eines Funds, dass etwas bleibt, wie es ist (`BLEIBT`: unverändert, bleibt, ändert sich nicht,
   wie bisher, wie vor der Änderung), lässt `auftrag_anlegen` den roten Test auch vorher laufen. Scheitert er dort an
   denselben Fällen, mit derselben Art der Meldung, je an einer Prüfung (assert, `Failed`), wie jetzt, legt Frank
   keinen Auftrag an: Exit `WIDERLEGT` (9), das Beutebuch bleibt, wie es war, und der Fund wird eine Vermutung mit dem
   Grund „keine Regression dieser Kaskade“. Der Berater legt sie im Abschluss dem Menschen vor. Ein Fund bleibt ein
   Fund, wenn der Test vorher grün ist (eine echte Regression), vorher anders scheitert (etwa weil eine neue Funktion
   fehlt) oder an einem Absturz im Code (den behebt Frank). Ohne `vorher` (ein Frank-Fix ohne Kaskade) prüft das Kit
   nichts.

Zur Form: Erst stand auch das Urteil von `frank._urteil` über den Lauf davor in der Bedingung. Die Gegenprobe zeigte,
dass es nie entschied: Jeden Fall, den es abfängt, fangen die anderen Bedingungen auch. Es ist raus; dafür steht
„vorher grün heißt nie gleich“ ausdrücklich da, mit eigenem Fall.

Rest-Risiko: `BLEIBT` ist eine Liste von Wörtern. Sagt ein Fund „gleich wie zuvor“, prüft das Kit nichts, und Frank
arbeitet wie bisher. Umgekehrt wird ein Fund über ein altes Verhalten, das schon vorher falsch war und an einer
Prüfung scheitert, eine Vermutung statt eines Fixes; dann entscheidet der Mensch. Woran man es sieht: an einer
Vermutung mit dem Grund „keine Regression dieser Kaskade“ im Abschluss.

**S73 gebaut** (2026-12-22). 18 Tests, Gegenprobe 17 von 17. Die Tests um Harry, Marv, Frank, Axel und die Doppel
(138 Dateien) 634 passed. Vor dem Commit die ganze Werkbank-Suite (3228 passed) und die Kit-Suite (2648
passed, rot nur `test_bl173`).


## Abschluss von `Feld L` und `Feld K` (2026-12-22)

Der Owner nach Kaskade 7: „Du darfst dann das […] projekt ein letztes mal analysieren, das wird nicht mehr weiter
verfolgt, ist in meinen Augen gut gelaufen, wir haben genug verbessern können, weiter mit dem nächsten projekt sobald
du bereit bist.“ (gemeint `Feld L`). Dann: „Die Erkenntnisse werden ins teamkit zurückgespielt und das projekt
entfernt, gleiches gilt für das […] projekt.“ (gemeint `Feld K`). Und: „Ich denke als nächstes kommt das Frontend
lastige dran oder was meinst du?“ Claude: ja, das Frontend (`BL-395`). Darauf: „Yes sir, mach du dein Ding, ich
warte.“

**Die zweite Hälfte von Kaskade 7**, nur lesend, noch mit dem Kit von S71: Der dritte Lauf von `plan` ging um 21:11
durch. Bau 21:12 bis 21:13, drei Stufen, jede im ersten Versuch. Harry 21:13 bis 21:19 (drei Punkte, ein Fund),
Marv 21:19 bis 21:29 (drei Punkte, ein Fund, einmal eine leere Antwort, `BL-570`). Frank 21:32, Abschluss 21:43,
Kosten 21:44, Handabnahme um 21:51: „A“. Die Vermutung aus Kaskade 6 verwarf der Owner („A“). Was auffiel:

1. **Kein Doppel.** Zwei Funde aus sechs Suchen, beide verschieden; in Kaskade 6 waren es sieben Doppel unter zwölf.
   Der Abschnitt SCHON GEMELDET aus S71 wirkte.
2. **HM-25 war echt:** `_simuliere_saison` ließ die Tabelle leer, wenn kein Spieltag mehr offen war. Fix im ersten
   Versuch.
3. **HM-24 war falsch, und sein Fix machte den Code schlechter (`BL-573`, offen).** Harry meldete, der Diff füge
   `_cmd_spieltag` eine Behandlung von `sqlite3.OperationalError` hinzu. Die stand dort seit Kaskade 6; Kaskade 7 hatte
   die Funktion nicht angefasst. Der Abschnitt im Diff trug im Kopf `def _cmd_spieltag(db_path, rng=None):`, die Zeile
   davor; darunter stand die neue Funktion `_cmd_saison` mit derselben Behandlung. Harrys Test verlangte einen
   Traceback. Frank entfernte im zweiten Versuch die Behandlung und schrieb für eine leere Datei die alte Meldung fest
   hinein, damit ein alter Test grün blieb. Seitdem endet `spieltag` bei einer Datei ohne Tabelle mit einem
   Traceback. Nachweis an den Commits des Felds: `_cmd_spieltag` ist vor und nach den Stufen von Kaskade 7 gleich; der
   Fix nimmt `except sqlite3.OperationalError as e:` und die Meldung mit `{e}` heraus.
4. **Der Closeout:** Beim Schreiben von Antwort 2 und 3 nahm der Berater die Überschriften „## 3.“ und „## 4.“ mit
   weg. `fakten` nannte die Antwort weiter offen, und er stellte sie in zwei Minuten selbst wieder her. Antwort 2
   nennt als Ursache der beiden Halte von `plan` die f-Form im Auftrag; die Ursache war der Platzhalter (`BL-572`).
   Antwort 3 beschreibt den Fix von HM-24 falsch.

**`Feld L` im Ganzen**, vom 20.12. 16:56 bis 22.12. 21:55: sieben Kaskaden, 227 Commits, Python mit sqlite3 und einem
Dienst im Netz, ganz lokal. Handabnahmen: K1 B (das Programm sollte kein Modell nutzen; daraus Kaskade 2), K2 A mit
einer Frage zum Ort der Datenbank (daraus Kaskade 3), K3 A, K4 B (der Bezug scheiterte an der echten Antwort; daraus
Kaskade 5 und `BL-560`), K5 ohne eingetragene Antwort, K6 A, K7 A. 25 Funde: 15 mit Frank-Fix, einer von Hand
erledigt, neun überholt (acht Doppel und HM-15). Halte von `plan`: sieben in sieben Kaskaden (Fokus, alte Tests, die
Selbstprüfung, viermal der Wortlaut). Der Bau hielt in keiner Kaskade; zwei Stufen brauchten einen zweiten Versuch.

| Kaskade | Anfragen von `plan` | Halte von `plan` | Fehlversuche im Bau | Harry / Marv | Frank-Fixes | Axel |
|---|---|---|---|---|---|---|
| 1 | 10 | 0 | 1 | 3 / 3 | 1 | 0 |
| 2 | 21 | 1 | 0 | 1 / 1 | 0 | 0 |
| 3 | 11 | 1 | 0 | 1 / 1 | 4 | 1 |
| 4 | 15 | 1 | 0 | 3 / 3 | 3 | 3 |
| 5 | 26 | 2 | 1 | 3 / 2 | 1 | 0 |
| 6 | 9 | 0 | 0 | 10 / 12 | 4 | 8 |
| 7 | 26 | 2 | 0 | 3 / 4 | 2 | 0 |

Aus `Feld L` kamen die Wellen S54 bis S72. Die größten: die Einrichtung in einem Rutsch (S56), die Karten für sqlite
und REST (S57), das Diagramm (S58), Frank-Fixes ohne Kaskade (S64 bis S66, S70), die Suche des Beraters und die
echte Antwort eines Dienstes (S68, S69), weniger Doppel (S71), ein A für die ganze Kaskade und Platzhalter in {…}
(S72).

**`Feld K`** war seit dem 2026-12-19 abgeschlossen (S53); seine Erkenntnisse kamen mit den Wellen S1 bis S53 ins Kit.
Danach kam dort nur noch ein Commit des Owners (am 2026-12-20, die Bahn für PowerShell entfernt). Unter
`plans/kit-meldungen` lagen drei Meldungen: zwei liegen im Kit unter `plans/meldungen`, die dritte (2026-12-14, die
Startprüfung hielt mit Exit 3) war ein nie ausgefüllter Entwurf, nur der Titel. Nichts weiter zurückzuspielen.

**Entfernt am 2026-12-22**, auf das Wort des Owners: die Ordner von `Feld L` und `Feld K`, nach diesem Commit. Beide
ohne Kopie auf GitHub; die Sitzungen von Cline und die Logs von LM Studio liegen außerhalb und bleiben.


## S72 — Was Kaskade 7 in `Feld L` zeigte (gebaut am 2026-12-22)

Der Owner während Kaskade 7: „Lauf läuft, Notiz, der Plan scheiterte mal wieder, dann werde ich ein weiteres mal
gefragt ob ich den Lauf starten möchte, das reicht wenn ich einmal A wähle für JA.“

Nachgesehen, nur lesend, während der dritte Lauf von `plan` lief. Das Update auf S71 spielte der Owner um 19:46
selbst ein. Auf „Vorschläge?“ schlug der Berater um 19:49 vier Schnitte vor (A die ganze Saison, B ein Seed, C
mehrere Spieltage, D eine Auswertung); der Owner: „Zuerst A, dann B C D ins backlog, klingt alles gut.“ Auftrag
und Skizzen 3 bis 5 um 19:54, dazu A auf die Frage „Selbst fahren“. Dann:

- `plan` 19:54 bis 20:02: Halt am Wortlaut, Stufe 2 „Mannschaften: {n}“ und „Rang {i}. {name}: {punkte} Punkte“.
  Der Berater legte Befund und A/B vor; der Owner um 20:07: „A“.
- `plan` 20:07 bis 20:15: wieder Halt am Wortlaut, jetzt vier Texte in Stufe 1 und 2.
- 20:16 bis 20:41 suchte der Berater die Ursache. Er änderte Zeile 27 des Auftrags viermal hin und her und
  committete „Erfolgszeilen in f-Form“. Der Unterschied zum Original sind nur die Backslashes vor den
  Anführungszeichen. Die Liste in Zeile 31, die der Abgleich liest, blieb. Seine Erklärung an den Owner
  widersprach dem Commit („jetzt wörtlich notiert ohne f-Form“). Dann fragte er wieder A/B, mit Verweis auf das
  Kit; der Owner um 20:47: „A“.
- `plan` ab 20:47 ging durch: Das Modell schrieb die vier Zeilen diesmal auch in den Docstring von
  `_simuliere_saison` und nannte die Werte im Code `{n}`, `{name}`, `{punkte}`. Glück, kein Fix.

Was auffiel:

1. **Zweimal neu gefragt (`BL-571`).** Mit A sollte der Berater nur anhalten, wenn er den Owner braucht. Das Kit
   fuhr denselben Befehl nach einem Halt aber erst nach einer neuen Antwort (`BL-479`, Welle S40), und sein
   Hinweis verlangte, Ursache und Vorschlag vorzulegen. Von 19:54 bis 20:47 wartete die Kaskade zweimal auf den
   Owner.
2. **Platzhalter in {…} (`BL-572`).** Der Wortlaut-Abgleich suchte „Rang {i}. {name}: {punkte} Punkte“ Zeichen
   für Zeichen. Der Code war richtig: `f"Rang {i}. {zeile[0]}: {zeile[1]} Punkte"`. Einen Platzhalter kannte das
   Kit nur als <…> und nur im Code, den keine Stufe ändert (`BL-565`, Welle S69). Ein neuer Text mit Platzhaltern
   ging in den Vorlagen nur durch, wenn er wörtlich in einem Docstring stand. Kosten: zwei Läufe von `plan`, je
   rund 7 Minuten, und 25 Minuten Suche des Beraters.
3. **Der Berater fand die Ursache nicht** und erklärte sie falsch. Kein eigener Fix: Mit `BL-572` gibt es den Halt
   nicht mehr, und mit `BL-571` hält ihn die Grenze von drei Läufen.

| Welle | Was | Größe |
|---|---|---|
| S72 | `consultant.WIEDER_NACH_HALT`, `Fahrer.annehmen`, `fahren`, `hinweis`, `erinnern`: A gilt nach einem Halt weiter, bis derselbe Befehl dreimal hintereinander hielt (`BL-571`); `selbstpruefung.PLATZHALTER`, `muster`, `mit_platz`, `fehlende`, `planer.offene_stuecke`, `wortlaut_fehler`: {…} wie <…>, auch in den Vorlagen (`BL-572`); Briefing und Howto | S |

Zu `BL-571`: Gezählt wird je Befehl und Eingabe. Ein Lauf ohne Halt, ein anderer Befehl und eine neue Antwort
zählen von vorn. Die Grenze von drei Läufen bleibt aus `BL-479`: Am 2026-12-15 lief `plan` an einem Tag fünfmal.
B, Strg+C und der Frank-Fix bleiben, wie sie waren. Vier alte Tests prüften die alte Regel (S37, S40, S48, S52);
sie prüfen jetzt die Grenze. Rest-Risiko: Mit A richtet der Berater nach einem Halt selbst, etwa die Form eines
Texts im Auftrag, und fährt weiter. In Kaskade 7 lag er dabei falsch. Die Grenze hält das bei drei Läufen; was er
richtet, sagt er dem Owner in einem Satz.

Zu `BL-572`: Ein Platzhalter in {…} hat keinen Leerraum und keine Anführungszeichen, damit ein JSON-Text wie
{"ok": true} keiner ist. Der Text um den Platzhalter zählt weiter Zeichen für Zeichen. Dabei fiel eine Lücke aus
S69 auf: Ein Text mit <…> als echtem Text, etwa „Nutzung: liga.py <befehl>“, galt im unberührten Code nie als da.
Jetzt zählt er dort auch wörtlich.

**S72 gebaut** (2026-12-22). 17 Tests, Gegenprobe 13 von 13. An Kopien des Feldes: Die beiden Entwürfe der Halte
von Kaskade 7 halten mit dem alten Code an genau denselben Texten. Mit dem neuen Code fehlt nichts mehr, auch
ohne den unberührten Code.
Vor dem Commit die ganze Werkbank-Suite (3210 passed) und die Kit-Suite (2648 passed, rot nur `test_bl173`).

**Nachweis S72, am Stand `7a59b2a`:** Werkbank-Suite 3210 passed, Kit-Suite 2648 passed, rot nur
`test_bl173` (am selben Inhalt vor dem Commit). `kit-test.sh` grün in 1895 s (Suite der Werkbank in der
Installation 3160 passed; Regressionstests mit `--lokal` 2068 passed); die README-Zahlen gemessen (340
Dateien, 265 Testdateien, 3122 Fälle). Kaskade 7 lief im Feld noch mit S71 und endete um 21:53 mit der
Handabnahme „A“; zwei echte Funde (HM-24, HM-25), kein Doppel. Das Update ins Feld kommt auf die Freigabe des
Owners.


## S71 — Was Kaskade 6 in `Feld L` zeigte (gebaut am 2026-12-22)

Der Owner nach Kaskade 6: „K5 ist durch, bitte analysieren und handeln.“ Auf meinen Hinweis, dass es
Kaskade 6 war: „Ja... ich meinte natürlich K6.“

Nachgesehen, nur lesend. Das Update auf S70 spielte der Owner um 15:23 selbst ein. Auftrag von Kaskade 6
um 16:04 (ein Spieltag je Aufruf mit einer Zufallszahl je Spiel, dazu `reset`). `plan` in einem Lauf,
16:12 bis 16:36, 15 Anfragen, keine abgelehnt. Bau 16:37 bis 16:38: fünf Stufen, jede im ersten Versuch,
zusammen 90 s. Harry 16:38 bis 17:01 und Marv 17:01 bis 17:27, je neun Punkte. Frank und Axel 17:27 bis
17:35, Abschluss 17:41, Handabnahme 17:50: „A“. Der Berater arbeitete sauber: Er legte jede Entscheidung
als A/B vor, fuhr die langen Läufe über `werkbank.py fahren` und behob zwei Fehler des Editors von Cline
selbst. Was auffiel:

1. **Sieben Doppel (`BL-568`).** Der Plan gab der Saison 2·(n−1) Spieltage, auch bei ungerader
   Mannschaftszahl, wo sie 2·n braucht. Der Fokus gab Marv das wörtlich mit („n=3 über alle vier
   Runden“). Die Formel stand an zwei Stellen im Code (`_cmd_spieltag`, `_simuliere_spieltag`), und fast
   jeder Punkt fand sie wieder: Von zwölf Funden waren sieben Doppel. HM-12 und HM-16 waren die zwei
   echten Fixes. HM-15 widersprach HM-12 und war kein Fehler (Axel: Ursache Fund; der Owner gab
   „überholt“ frei). Die Prüfung ohne Modell griff nicht, weil jeder Fund eine andere Zeile der Naht
   zitierte. Kosten: je Doppel ein Auftrag an Frank mit rotem Test, zusammen rund acht Minuten, dazu
   Suchen, die einen anderen Fehler hätten finden können. Echte Funde: vier aus 18 Suchen.
2. **Ein falscher offener Punkt im Closeout (`BL-569`).** In Antwort 1 stand: „der Befehl spieltag meldet
   bei fehlender Datenbank dieselbe Meldung wie stand; ein Beleg dafür fehlt“. Dabei prüft
   `test_cmd_spieltag_ohne_datenbank` genau das. Die Belege nannten je Stufe nur die Datei des
   Abnahmetests. Im Abschluss-Doc steht deshalb unter „Für Menschen“: „Offen bleiben zwei Punkte“, und
   einer davon ist erledigt.
3. **Leere Antworten (`BL-570`, offen).** Fünfmal brach das Modell mitten im Denken ab, nach 8700 bis
   22000 Token, zusammen rund 13 Minuten. LM Studio meldet kein Ende an der Grenze (`max_tokens` 33863,
   `truncated = 0`); das Modell beendet die Antwort selbst. Das Kit fängt das ab, und jeder zweite
   Versuch kam mit einer Antwort. Kein Fix, beobachten.
4. **Im Feld bleibt eine alte Zeile:** Der Docstring von `_spielplan` nennt noch „eine Saison mit 2·(n−1)
   Runden“, der Code ist richtig. Eine nächste Planung liest ihn. Ein Frank-Fix geht dafür nicht, denn
   es gibt keinen roten Test. Die nächste Kaskade, die `src/liga.py` anfasst, kann ihn mitnehmen.

| Welle | Was | Größe |
|---|---|---|
| S71 | `sweep.gemeldet` und `realitaet`: der Abschnitt SCHON GEMELDET im Auftrag eines Punkts und seiner Teile (`BL-568`); `fakten.faelle_im_test`: die Fälle je Stufe in den Belegen für Antwort 1 (`BL-569`); Anleitung | S |

Zum Abschnitt SCHON GEMELDET: Er nennt je offenen Fund die Realität, nicht den Ort des Fixes. Der Ort
nennt jede Funktion, die ein Fund erwähnt; HM-14 nannte dort auch `_simuliere_spieltag`, dessen Fehler
erst HM-16 behob. Mit dem Ort hätte die Regel „eine Stelle, die keiner nennt, ist ein neuer Fund“ die
zweite Stelle verdeckt. Die Realität nennt die Stelle im Code: „`_cmd_spieltag` berechnet `gesamt = 2 *
(n - 1)`“. Rest-Risiko: Nennt die Realität eines Funds zwei Stellen, sein Test prüft aber nur eine, dann
meldet niemand die zweite. Woran man es sieht: an einem Doppel, das Axel nach dem Fix der ersten Stelle
schließt, während die zweite noch falsch rechnet. In der nächsten Kaskade zählen: Doppel und echte
Funde je Suche.

**S71 gebaut** (2026-12-22). 13 Tests, Gegenprobe 15 von 15. An einer Kopie des Feldes: Zur Zeit von
HM-18 hätte Harry HM-12 bis HM-17 im Abschnitt gesehen, je mit der Stelle im Code (2781 Zeichen). Die
Belege für Antwort 1 nennen bei Stufe 3 `test_cmd_spieltag_ohne_datenbank`. Ein alter Test prüft den
Quelltext der Zeile mit `dienstfelder.abschnitt` (S69). Die Zeile blieb, der neue Abschnitt hängt in
einer eigenen Zeile an.
Vor dem Commit die ganze Werkbank-Suite (3193 passed) und die Kit-Suite (2648 passed, rot nur
`test_bl173`).

**Nachweis S71, am Stand `06c74d5`:** Werkbank-Suite 3193 passed, Kit-Suite 2648 passed, rot nur
`test_bl173`. `kit-test.sh` grün in 1949 s (Suite der Werkbank in der Installation 3144 passed;
Regressionstests mit `--lokal` 2068 passed); die README-Zahlen gemessen (340 Dateien, 265
Testdateien, 3122 Fälle). Das Update ins Feld kommt auf die Freigabe des Owners.

## S70 — Ein Frank-Fix passt einen alten Test an, der den Fehler festschreibt (gebaut am 2026-12-22)

Nach dem Update fragte ich den Owner (`BL-567`): „Darf ein Frank-Fix künftig Tests einer
Kaskade anpassen, wenn sie nachweislich einen Fehler festschreiben? Nachweislich heißt: Axel
nennt den Test als Ursache, und die echte Antwort belegt es. Und nur, wenn du es freigibst.“
A: „Ja. Dann wäre Kaskade 5 ein Frank-Fix von etwa 15 Minuten gewesen“; B: „Nein, es bleibt
so.“ Der Owner: „A“.

Nachgelesen, nur lesend: Der Frank-Fix zu HM-10 (2026-12-21, 18:35) scheiterte in drei
Versuchen; Axel nannte in AX-3 `tests/test_k4_stufe1.py` als Ursache (die Attrappe kannte
den Endpunkt der Mannschaften nicht), dazu unter „Warum Franks Versuche scheiterten“
`tests/test_k4_stufe2.py` und `tests/test_hm9_liga.py`. Einen neuen Test schrieb er nicht:
„ist ein Abnahmetest einer Kaskade …; den ändert nur der Architekt“. Kaskade 5 passte
dann beide Tests von Kaskade 4 mit `plan` an, nach der Regel „gilt vor und nach“: Die
angepassten Tests tragen seitdem beide Formen, die erfundene und die echte.

Der Weg jetzt: Endet ein Frank-Fix mit „an Mensch eskaliert“ und nennt eine Akte zum Fund
einen Test als Ursache, sagen `frankfix` und `stand` es mit der Akte und mit den Feldern
seiner Attrappe, die die echte Antwort nicht hat; dazu die Frage A/B und die Zeilen für A.
Auf A schreibt der Berater `Fund: HM-<n>` und darunter je Test `Geänderte Datei: <Pfad>`.
`frankfix` prüft, dass eine Akte zum Fund den Test als Ursache nennt und dass er kein
Reproducer ist, trägt die Freigabe als Zeile in den Fund ein, gibt ihn an Frank zurück und
schreibt Franks Plan neu: der Test unter `aendern`, die Akte unter `lesen`, die echte
Antwort dabei. Frank ändert Code und Test in einem Zug. `bau` prüft je Versuch, was sich am
Test ändert (`testanpassung.py`): jeder Fall bleibt mit seinem Namen, keine Prüfung fällt
weg, kein skip und kein xfail kommen dazu, geändert sind nur Fälle, die der Fix rot macht
(der alte Test gegen den neuen Code), dazu Hilfsfunktionen und Attrappen, und keine Attrappe
bekommt Felder dazu, die die echte Antwort nicht hat. Anders als `plan` verlangt der
Frank-Fix nicht, dass ein angepasster Fall auch vor dem Fix gilt: Ein Test, der einen Fehler
festschreibt, soll ihn nicht weiter zulassen.

Zum Nachweis „die echte Antwort belegt es“: Das Kit nennt die erfundenen Felder als Beleg,
wo eine echte Antwort im Auftrag steht; ohne Dienst im Netz gibt es keine, dann zählt die
Akte, und der Mensch entscheidet.

Korrektur zu S69: Dort schrieb ich, mit A räume ein Frank-Fix Weiche und Test zu HM-11
weg. Das stimmt nicht. `tests/test_hm11_liga.py` ist der Reproducer eines erledigten Funds,
und den ändert nach K33 (Entscheid des Owners) nur der Architekt; `BL-567` gilt für Tests
einer Kaskade. Die Weiche bleibt also, bis eine Kaskade die Stelle anfasst. Sie schadet nicht.

| Welle | Was | Größe |
|---|---|---|
| S70 | `frankfix`: Zeilen `Fund:` und `Geänderte Datei:`, `freigeben`, `freigabe_hinweis`, `akten_tests`; `frank`: Zeile Geänderte Datei im Fund, `pruefe` und `plan_text` mit den freigegebenen Tests; `testanpassung.py` und der Wächter in `bau`; `stand`, Hilfe, Briefing, Anleitung (`BL-567`) | M |

**S70 gebaut** (2026-12-22). 32 Tests, dabei zwei echte Läufe von `bau` mit einer Attrappe
des Servers; Gegenprobe 31 von 31. Vor dem Commit die ganze Werkbank-Suite (3180 passed)
und die Kit-Suite: Diese war einmal rot an `test_bl354_s5a_die_werkbank_im_kit.py`, weil
meine ersten gezielten Testläufe in `geteilt/werkbank` ohne `-p no:cacheprovider` einen
`.pytest_cache` angelegt hatten; entfernt, danach grün.

**Nachweis S70, am Stand `ef5eca1`:** Werkbank-Suite 3180 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1950 s (Suite der Werkbank in der
Installation 3132 passed; Regressionstests mit `--lokal` 2068 passed); die README-Zahlen
gemessen (340 Dateien, 265 Testdateien, 3122 Fälle). Das Update ins Feld kommt auf die
Freigabe des Owners.

**Dazu notiert (offen), 2026-12-22:** OpenCode als Alternative zu Cline (`BL-435`) kommt in
den Plan, sobald der Owner mit Cline zufrieden ist. Wörtlich: „Sobald wir mit cline zufrieden sind, planen wir opencode mit ein, ins backlog damit.“
Bis dahin bleibt Cline der Weg.

## S69 — Was Kaskade 5 in `Feld L` zeigte (gebaut am 2026-12-22)

Der Owner nach Kaskade 5: „Kaskade 5 ist durch, hat getan was gefragt war, es gibt für
mich nur 2 Unstimmigkeiten 1. Die Planung hat wieder einmal viel länger gedauert und
wurde einmal oder zweimal glaube ich wiederholt 2. Die ganze Kaskade hätte m.M.n. auch
in einem Frankfix erledigt werden können, korrigiere mich in beiden Punkten falls ich
falsch liege, und Analyse und Aktion bitte, ungefragt bis zum update.“

Nachgesehen, nur lesend: Update auf S68 um 22:41. Um 22:44 sperrte DuckDuckGo noch
(Exit 8, Nachwirkung der Testsuchen von 20:04); der Berater ging den Weg ohne Suche,
und der Owner holte die echten Antworten mit seinem Schlüssel (`notizen/antwort-*.json`).
Um 23:03 fand `suche` die richtige Seite der Doku als ersten Treffer. Der Auftrag von
Kaskade 5 (23:10) trägt die echte Antwort in zwei Zäunen json. Am Morgen `plan` dreimal:
09:16–09:25 und 09:32–09:37 Exit 6 am Wortlaut, 09:53–10:11 grün (mit dem Anpassen der
Tests von Kaskade 4). Bau 10:13, Harry HM-11 10:16, Fix 10:23, Abschluss 10:29,
Handabnahme 10:34 mit dem echten Schlüssel: „A — passt, alles wie beschrieben.“ HM-10
setzte der Berater mit `team/tools/beutebuch.py set HM-10 "erledigt"`.

Zu den beiden Punkten des Owners:

1. **Die Planung: richtig.** `plan` lief dreimal; zweimal hielt es nur, weil der Auftrag
   Texte in „…“ zitierte, die bleiben, wie sie sind, und die in keiner Vorlage stehen,
   weil keine Stufe ihre Funktion ändert. Ein Fehler des Kits (`BL-565`), rund 35 Minuten.
2. **Frank-Fix statt Kaskade: vom Umfang her richtig, nach den Regeln des Kits nicht.**
   Zwei Funktionen in einer Datei, das ist Frank-Fix-Größe; aber die Abnahmetests von
   Kaskade 4 schrieben die erfundene Form fest und mussten mit, und das darf nur `plan`.
   Genau daran war der Frank-Fix zu HM-10 gescheitert. Als `BL-567` notiert, zum Entscheid
   nach dem Update.

Dazu ein dritter Fund: **Harry erfand eine Form der Antwort** (HM-11: `standingGroups`,
`mode`), sein Test war damit rot, und Frank baute dafür eine Weiche in `_write_bundesliga`.
Schaden: keiner, die echte Form geht weiter, aber toter Code und ein Test, der eine Form
festschreibt, die es nicht gibt (`BL-566`).

| Welle | Was | Größe |
|---|---|---|
| S69 | `planer.offene_stuecke` (`unberuehrter_code`, `_muster`) im Wortlaut-Abgleich und in `bestand_vorab` (`BL-565`); `dienstfelder.py`: der Testschreiber schreibt einen Test mit erfundenen Feldern neu, Harry und Marv bekommen die echte Antwort (`BL-566`, `BL-564` Teil 2); Karte rest-client, Briefing, Anleitung | M |

**S69 gebaut** (2026-12-22). 12 Tests, Gegenprobe 16 von 16 (einer erst nicht rot: mein
Beispiel prüfte die eigenen Namen des Programms nicht; der Auftrag im Test trägt jetzt
auch die zweite echte Antwort). Vor dem Commit die ganze Werkbank-Suite: einmal rot, weil
die Karte rest-client über 1500 Token kam; zwei Sätze gekürzt, danach 3148 passed. An
Kopien aus dem Feld: Der erste Auftrag von Kaskade 5 wäre ohne Halt durchgegangen; der
Test zu HM-11 hätte als erfunden gegolten, die Tests von Kaskade 5 nicht.

Für das Feld nach dem Update: zuerst `BL-567` fragen (A: ein Frank-Fix darf Tests
anpassen, die nachweislich einen Fehler festschreiben; B: so lassen). Zur Weiche und zum
Test von HM-11 empfehle ich, sie stehen zu lassen, bis `BL-567` entschieden ist: Mit A
räumt ein Frank-Fix sie weg, ohne A kostet es eine kleine Kaskade. Und nach DuckDuckGo
fragen: Reicht es, oder SearXNG (`BL-563`)?

**Nachweis S69, am Stand `72b5fbc`:** Werkbank-Suite 3148 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1943 s (Suite der Werkbank in der
Installation 3101 passed; Regressionstests mit `--lokal` 2068 passed); die README-Zahlen
gemessen (340 Dateien, 265 Testdateien, 3122 Fälle). Der Owner: „Um 11:50 bin ich schon afk,
du darfst das update ausnahmsweise daher selbst einspielen.“

## S68 — Der Berater sucht im Netz und liest die Doku eines Dienstes (gebaut am 2026-12-21)

Der Owner nach S67: „Suchmaschine und REST API Dokus finden und nutzen hat als
nächstes Prio 1, und zwar beides.“ Auf die Frage, woher die Treffer kommen (A
SearXNG auf seinem Rechner, empfohlen; B DuckDuckGo direkt; C ein Dienst mit Konto
und Schlüssel), nach „Was ist SearXNG?“: „B, DuckDuckGo, bei Unzufriedenheit im
Feldtest weichen wir auf A aus, so notieren.“ Zum Zeitplan: „Nein, 22 Uhr ist ok.“

| Welle | Was | Größe |
|---|---|---|
| S68 | `netz.py`: `werkbank.py suche` (DuckDuckGo, HTML-Seite, Treffer ohne Anzeigen, Umweg `/l/?uddg=` aufgelöst, Sperre als Roboter mit Exit 8, 15 s Pause zwischen zwei Suchen) und `werkbank.py doku <Adresse> [<Wort>]` (Beispielantworten je Überschrift und Abruf, nachsichtiges JSON, Listen auf zwei gekürzt, Abrufe ohne Antwort, die ganze Seite im Notizordner); Briefing (Auftrag und „Wo du nachliest“), Anleitung mit Beispiel und Zeile in „Wenn etwas hakt“ (`BL-563`, `BL-564` Teil 1) | M |

**S68 gebaut** (2026-12-21) in einer zweiten Arbeitskopie, während der Nachweis von
S67 lief; 21 Tests, Gegenprobe 21 von 21. `doku` an der echten Doku des Dienstes
aus dem Feld: vier Beispielantworten, dazu der Abruf der Mannschaften ohne
Antwort; zum Tabellenstand `standings`, `table`, `team`, `won`, `draw`, `lost`,
genau die Namen, die Kaskade 4 falsch hatte. Den Leser der Treffer prüfen die
Tests an einer Seite, die der von DuckDuckGo nachgebaut ist: Eine echte bekam ich
nur einmal, vor der Sperre, und habe sie nicht abgelegt.
Beim Einspielen ins Kit war ein Test der Kit-Suite rot (`test_bl388_bl389_s7e_…`): Der
neue Punkt in „Wo du nachliest“ stand am Ende des Briefings und stieß beim Update mit einer
eigenen Regel des Projekts dort zusammen; er steht jetzt vor dem Punkt zum Fenster, das Ende
der Datei ist unverändert.

**DuckDuckGo sperrt schnell.** Die erste Testsuche um 20:04 brachte Treffer; nach
zwei weiteren kurz danach (eine davon POST, eine auf `lite`) antwortete es mit HTTP
202 und der Seite „anomaly“, und so blieb es bei einer Suche alle vier Minuten
mindestens bis 20:46. Die Sperre gilt der Internetadresse, also auch dem Berater
auf diesem Rechner. Das ist dem Owner gesagt; gefragt, ob er SearXNG schon jetzt
vorbereitet haben will (A) oder den Feldtest abwartet (B). Der Feldtest der Suche
ist der Auftrag von Kaskade 5: Findet `suche` die Doku, und übernimmt der Berater
die Beispielantwort aus `doku` in den Auftrag?
Die Antwort des Owners: „B“, erst der Feldtest. Bis dahin fragt Claude DuckDuckGo nicht
mehr an. Auf „Wäre Sear für Windows und Linux gleichermaßen nutzbar?“: ja, unter Linux mit
Podman, unter Windows mit Podman Desktop über WSL2; für das Kit gleich (`BL-563`).

**Erster Nachweis S68, am Stand `8dd953e`:** Kit-Suite 2648 passed, rot nur `test_bl173`;
die Werkbank-Suite rot an zwei Tests der Hilfe: Die Liste der Verben kannte `suche` und
`doku` nicht, und die neue Variable `WERKBANK_SUCHE_URL` fehlte in der Hilfe. In der
Arbeitskopie liefen nur die neuen Tests und die des Briefings, nicht die ganze Suite. Beides
nachgetragen; die Werkbank-Suite danach 3136 passed.

**Nachweis S68, am Stand `01840c7`:** Werkbank-Suite 3136 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1944 s (Suite der Werkbank in der
Installation 3090 passed; Regressionstests mit `--lokal` 2068 passed); die README-Zahlen
gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

## S67 — Was Kaskade 4 in `Feld L` und ihre Handabnahme zeigten (gebaut am 2026-12-21)

Nach `BL-559` der Owner: „Wenn du fertig bist mit deinem aktuellen Lauf darfst
du das Feldprojekt erneut analysieren.“ Nachgesehen, nur lesend: Update auf S66
um 16:31; Auftrag von Kaskade 4 (Daten über eine REST-API) um 16:57, `plan` bis
17:34, Bau, Harry (HM-7, HM-8), Marv (HM-9), Fixes (HM-8 über Axel), Abschluss um
18:06, 46 Tests grün. In der Handabnahme holte sich der Owner einen Schlüssel;
Schritt 5 endete mit „Bezug fehlgeschlagen: 'teams'“. Der Berater belegte den
Fehler am Code und schlug den Frank-Fix vor, der Owner wählte A. Frank scheiterte
dreimal, Axel nannte als Ursache den Abnahmetest der Kaskade (seine Attrappe
kennt den dritten Abruf nicht), HM-10 ging an den Menschen, und der Commit sagte
es richtig („an Mensch eskaliert“, S66). Der Berater legte dann vor: A — die
nächste Kaskade holt die Mannschaften über den eigenen Endpunkt; B — HM-10
überholt. Der Owner wartet mit der Antwort auf das Update. Was nicht stimmte:

1. **Der Auftrag beschrieb die Antworten des Dienstes aus dem Gedächtnis.** Er
   sagte, der Endpunkt des Wettbewerbs liefere die Mannschaften. Plan, Code und
   Abnahmetests folgten ihm, die Attrappen antworteten, wie der Code es
   erwartete, alles war grün. Gegen die offizielle Doku des Dienstes liegt der
   Code an drei Stellen falsch: kein `teams` im Wettbewerb, `standings` statt
   `standingTables`, je Zeile `team.name`, `won`, `draw`, `lost` statt `name`,
   `wins`, `draws`, `losses`. Der Vorschlag des Beraters richtet nur die erste;
   prüfen konnte er nicht, die Adresse seiner Doku gab es nicht, den Schlüssel hat
   er nicht (`BL-560`).
2. **Eine Vermutung, die sich nicht zeigte, blieb in `stand`.** Der Berater
   probierte die Vermutung von Harry aus („Bezug erfolgreich.“) und sagte es dem
   Owner; vermerken ließ sich nur ein Entscheid des Menschen (`BL-561`).
3. **`werkbank.py frankfix --verwerfen` endete seit S64 an argparse** (Exit 2),
   beim Bau gefunden; die Tests riefen nur `frankfix.main` (`BL-562`).
4. Harmlos, ohne Fix: Den Commit der Handabnahme tippte der Berater mit einem `]`
   am Ende, und die Antwort schrieb er im vierten Anlauf in die Datei
   („antwort:“ statt „Antwort:“).

| Welle | Was | Größe |
|---|---|---|
| S67 | `planer.dienst_adressen`, `planer.dienst_meldung`: `plan` hält vor dem Modell an, `stand` sagt es vorher; Briefing, Karte rest-client, Anleitung (`BL-560`); `frankfix --geprueft`, Marke `Geprüft:` (`BL-561`); argparse kennt `--verwerfen` und `--geprueft` (`BL-562`) | M |

**S67 gebaut** (2026-12-21). Gegenprobe 22 von 22. An einer Kopie des echten
Auftrags von Kaskade 4 hält die Sperre an; die Aufträge von Kaskade 1 bis 3
lässt sie durch. Die Zahlen im README ändern sich nicht.

Für das Feld nach dem Update: Der Owner antwortet dem Berater A, die nächste
Kaskade. Für ihren Auftrag braucht der Berater die echte Antwort, aus der Doku
oder einmal vom Owner abgerufen, und er nennt die Tests, die die falsche Form
festschreiben, als geänderte Dateien. HM-10 bleibt bis dahin eskaliert.

Danach fragte der Owner: „Kann das local teamkit dann selbständig Dokus zu Schnittstellen finden und
somit die Umsetzung korrekt anwenden?“ Die Antwort: teilweise. Der Berater kann Seiten öffnen, deren
Adresse er kennt, aber nicht suchen; mit S67 darf er nicht mehr raten, und sicher ist es erst mit
der Handabnahme. Auf „Ich verstehe nicht ganz.“ einfacher erklärt. Eine Kontrolle der Namen notieren:
„A, außerdem dachte ich der Berater nutzt eine Suchmaschine?“ Nachgesehen im Verlauf: Er hat keine, er
öffnete Google, Bing und DuckDuckGo als Seite. Die Suchmaschine notieren: „A“. Dann: „Suchmaschine und
REST API Dokus finden und nutzen hat als nächstes Prio 1, und zwar beides.“ Notiert als `BL-563` und
`BL-564`, Welle S68. Gefragt ist, woher die Treffer kommen: A eine Suchmaschine auf seinem Rechner
(SearXNG, empfohlen), B DuckDuckGo direkt, C ein Dienst mit Konto und Schlüssel. Auf der Maschine gibt
es weder docker noch podman.

**Erster Nachweis S67, am Stand `c0cb3aa`:** Werkbank-Suite 3115 passed, Kit-Suite 2648 passed, rot nur
`test_bl173`; `kit-test.sh` rot: In der Installation lasen zwei neue Tests `bootstrap/consultant.md`,
das es dort nicht gibt. Sie überspringen das Briefing jetzt dort, wie die älteren; geprüft an einer
Kopie der Werkbank ohne `bootstrap/` (24 passed, 3 skipped), Gegenprobe weiter 22 von 22.

**Nachweis S67, am Stand `ab07a4b`:** Werkbank-Suite 3115 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1943 s (Suite der Werkbank in der
Installation 3070 passed; Regressionstests mit `--lokal` 2068 passed); die README-Zahlen
gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

## S66 — Was der erste Frank-Fix in `Feld L` zeigte (gebaut am 2026-12-21)

Nach dem ersten Frank-Fix der Owner: „Analyse bitte und entsprechend handeln,
anpassen.“ Nachgesehen, nur lesend: Der Berater legte um 13:53 die drei
Vermutungen vor, eine nach der anderen, jede ausprobiert, je mit A empfohlen;
der Owner antwortete dreimal „A“ und auf die Frage zum Selbst-Fahren „A“. Der
Lauf (14:21 bis 14:40) behob HM-2 (die Hilfe nennt `data/liga.db`), HM-3
(`start` mit einem Ordner meldet den Fehler statt eines Tracebacks) und HM-5
(`stand` mit einer Datei ohne Tabelle ebenso); die Suite im Feld ist grün (26
passed). Die Doppel (`BL-555`, S65): eines ohne Fund, HM-4 ein zweiter Fix
desselben Fehlers (`_initialise_db` wirft jetzt `ValueError`, überflüssig, aber
harmlos), HM-6 widersprach dem Test von HM-5, Axel nannte den Test als Ursache,
und der Berater legte es dem Owner vor, der „A“ (überholt) wählte. Der Berater
führte gut; was nicht stimmte:

1. **Jeder Commit sagte „erledigt“.** `frankfix` schrieb „Frank-Fix: <Fehler>
   erledigt, N bleiben“ auch für das Doppel ohne Fund und für HM-6, eskaliert.
   Der Berater zählte danach „3 der 6 Fehler erledigt“, dann „5 von 6“, und
   nannte HM-3 nicht (`BL-556`).
2. **Ein schiefer Test verbog den Code.** Der Reproducer zu HM-5 gab `main`
   einen `Path`; Frank änderte `parse_args` auf `[str(a) for a in argv]`. Auf
   der Kommandozeile kommen nur Texte an (`BL-557`).

Behoben in S66: Der Commit je Fehler sagt, wie er ausging (erledigt, der Status,
an dem er hängt, kein Fund, Doppel); die Karte `tests.md`, die jeder
Testschreiber bekommt, sagt, dass `main` nur Texte bekommt. Im Feld bleibt
alles, wie es ist; der Owner wartet mit der nächsten Kaskade auf das Update:
„Nein, ich warte.“

Dazwischen eine Idee des Owners: „Idee, Zwischenfrage: Ich habe einen Laptop mit
einer RTX 5070 Mobile mit 8 GB VRAM, 32 GB System RAM, irgendein i7-13000 nicht
der schlechteste, was hälst du davon, das teamkit local dort auszuprobieren?
Geschwindigkeit, Möglichkeit?“ Auf die Frage nach dem System: „Ja es läuft nur
Windows 11 Professional.“ Meine Empfehlung, es jetzt nicht zu tun (die Werkbank
nur unter Linux, 8 GB zu wenig für das 27B) und die Idee zu notieren:
„Zugestimmt, weiterarbeiten.“ Notiert als `BL-558`.

| Welle | Was | Größe |
|---|---|---|
| S66 | `frankfix._datei_ohne` mit dem Ausgang im Commit; Karte `tests.md`: `main` bekommt Texte (`BL-556`, `BL-557`) | S |

**S66 gebaut** (`a2fa0b0`, 2026-12-21) in einer zweiten Arbeitskopie, während
der Nachweis von S65 lief. Gegenprobe 6 von 6. Die Zahlen im README ändern sich
nicht.

**Nachweis S66, am Stand `f66b4af`:** Werkbank-Suite 3088 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1949 s (Suite der Werkbank
in der Installation 3046 passed; Regressionstests mit `--lokal` 2068 passed);
die README-Zahlen gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

Nach dem Nachweis, während das Feld das Update fuhr, der Owner: „Update läuft, das
Diagramm Thema darfst du als erweiterte Fassung für das cloud teamkit in das
backlog schreiben.“ `BL-537` trägt jetzt, was das Diagramm im local kit kann, und
die erweiterte Fassung für das Kit mit Claude Code; gebaut wird es erst auf seine
ausdrückliche Anweisung.

Danach der Owner: „Ins Backlog noch ein Diagramm für das Teamkit selbst, cloud
und lokal getrennt, 2 Dateien. Danach das Backlog mit den offenen Einträgen
auflisten, simpel.“ Notiert als `BL-559`: je Weg eine Datei mit einem Diagramm,
wie das Kit selbst arbeitet (Rollen, der Weg einer Kaskade, Skripte, wo der
Mensch entscheidet). Offen sind damit 36 Einträge.

## S65 — Der Frank-Fix im Diagramm, mit eigener Frage, ohne Doppel (gebaut am 2026-12-21)

Nach S64 fragte der Owner, ob der Frank-Fix der Fix-Phase des Kits mit Claude
Code entspricht. Die Antwort: im Kern ja (Franks Dreisatz, Axel, die volle Suite
nach jedem Fix), aber er legt den Fund selbst an, nimmt nur die Fehler aus
seiner Datei und kennt keine Runden mit Bremse und keinen Abschlussbericht. Auf
die Frage, ob er genau wie die Fix-Phase arbeiten soll (A so lassen, B
angleichen), der Owner: „A“.

Dann: „Ist das Diagramm jetzt zu 100% wie von mir erwartet befüllt und
formatiert? Bzw wird es das?“ Im Feld noch nicht: `plans/diagramm.md` war die
Fassung vor S63, neu geschrieben wird es mit der nächsten Handabnahme. Und
Frank-Fixes kamen darin nicht vor; nach einem Frank-Fix schrieb es das Kit nicht
neu (`BL-553`).

Während des ersten Frank-Fixes in `Feld L` (14:18 bis nach 14:32) zeigte ein
Bild der Frage des Beraters „ja, und die Kaskade weiter bis zum Ende“ und „6
Fehler“ für drei; der Owner: „Die Antwort muss schon Frankfix spezifisch sein
und nicht einfach generisch "Kaskade"“ (`BL-554`). Die sechs kamen daher, dass
der Berater zu jeder Zeile `Aus:` ihren Block noch einmal schrieb, ohne Zeile
`Gemeldet:`. Dem Owner hatte ich gesagt, das schade nicht, weil der Test eines
Doppels nach dem ersten Fix grün sei. Das stimmte nur für das erste Doppel: Die
beiden anderen hatte der Berater anders gefasst, ihre Tests waren rot, und es
wurden eigene Funde (HM-4 zu HM-3, HM-6 zu HM-5), die Frank ein zweites Mal
behob. Der Owner: „Und doppelten Fund kannst du auch gleich fixen“ (`BL-555`).

Behoben in S65: Jeder erledigte Frank-Fix steht als Kasten mit runden Ecken in
der Linie der Kaskaden, hinter der Kaskade, nach der er kam; die Folge richtet
sich nach der Geschichte der Commits, denn zwei Commits derselben Sekunde hätten
nach der Zeit keine feste Folge. `frankfix` schreibt das Diagramm nach den Fixes
neu und committet es; gezeichnet an einer Kopie des Felds mit dem Mermaid aus
Markdown Preview Enhanced. Die Frage vor dem Frank-Fix hat eigene Antworten,
deren Buchstaben für den Vermittler dasselbe bedeuten, und der Vermittler
spricht danach vom Frank-Fix. Ein Block gleich unter einer Zeile `Aus:` gehört
zu dieser Vermutung, und derselbe Fehler (gleiche Zusage, gleicher Ort) läuft in
einem Lauf nur einmal.

| Welle | Was | Größe |
|---|---|---|
| S65 | `diagramm.frank_fixes`, `_vorher`, `kaskaden` mit Frank-Fixes, `schreiben` mit Zusatz; `frankfix.eintraege`, `quelle`, das Doppel im Lauf, `diagramm_neu`; `stand.SELBST_FRANKFIX`; `consultant.FRANKFIX_ENDE`; Briefing und Anleitung (`BL-553` bis `BL-555`) | S |

**S65 gebaut** (`181df22`, 2026-12-21). Gegenprobe 21 von 21. Werkbank-Suite vor
dem Commit 3084 passed, die Kit-Tests zu Briefing und Anleitung 48 passed. Die
Zahlen im README ändern sich nicht.

**Nachweis S65, am Stand `173f145`:** Werkbank-Suite 3084 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1947 s (Suite der Werkbank
in der Installation 3042 passed; Regressionstests mit `--lokal` 2068 passed);
die README-Zahlen gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

## S64 — Spontane Frank-Fixes ohne Kaskade (gebaut am 2026-12-21)

Während des Baus von S63 schrieb der Owner: „Info: Das lokale teamkit scheint
noch keine spontanen Frankfixes zu kennen, das muss als nächstes Feature rein,
Prio 1.“ Nach dem Nachweis von S63, während er `Feld L` aktualisierte: „Dann
jetzt die Frankfixes abarbeiten, Update läuft.“ und „Also das Feature einbauen
meine ich“.

Im Kit mit Claude Code ist Frank der Fixer außerhalb des Loops
(`rolle-frank.md`): Ein Fund kommt ins Beutebuch, `frank.sh` behebt genau ihn.
Im local kit lief Frank nur in der Fix-Phase einer Kaskade, auf den Funden von
Harry und Marv; der Berater schreibt nicht ins Beutebuch (`BL-485`) und ändert
den Code nie. Die Bausteine lagen schon da: `werkbank.py frank HM-<n>` behebt
einen einzelnen Fund, `werkbank.py axel` übernimmt, wenn Frank scheitert, und
Harry und Marv legen einen Fund mit rotem Test an (`sweep.pruefe_punkt`). Es
fehlte ein erlaubter Weg, einen Fund ohne Harry und Marv anzulegen, und die
Führung durch den Berater.

Gebaut in S64 (`BL-552`): `werkbank.py frankfix` liest
`<Plan-Ordner>/frankfix.md`, je Fehler eine Zeile `Aus: <Notiz>` einer Vermutung
oder eine Zeile `Gemeldet:` mit dem Satz des Menschen und einem Block wie bei
Harry und Marv, mit dem Ort des Fixes. Je Fehler: der Fund im Beutebuch (nächste
Nummer, Angreifer Harry, Marv oder Mensch), der Reproducer, der ohne Fix rot
sein muss (sonst kein Fund und das Beutebuch unverändert), dann Frank; scheitert
er, Axel und Frank noch einmal. Erledigtes verschwindet aus der Datei, eine
Notiz trägt `Frank-Fix:`; steht derselbe Fund schon offen da, etwa nach einem
Abbruch, gilt er. `--verwerfen <notiz>` vermerkt, dass der Mensch eine Vermutung
nicht weiter verfolgt. `stand` nennt den Frank-Fix zwischen zwei Kaskaden als
nächsten Lauf (die Zeile für `fahren`, der Satz vor der Frage), während einer
Kaskade wartet er; zwischen zwei Kaskaden nennt `stand` auch die Vermutungen
ohne Prüfung. `fakten` empfiehlt für eine Vermutung, die ihren Fehler zeigt, den
Frank-Fix, ebenso der Berater auf B in der Handabnahme. Das Briefing des
Beraters hat einen Abschnitt „Frank-Fix“ mit der Vorlage des Blocks, die
Anleitung Beispiele.

Für `Feld L` heißt das nach dem Update: Kaskade 3 ist abgeschlossen, also nennt
`stand` die drei Vermutungen der Kaskaden 1 bis 3; der Berater probiert sie aus
und fragt, und auf A behebt Frank sie ohne Kaskade.

| Welle | Was | Größe |
|---|---|---|
| S64 | `frankfix` (neu): Datei, Fund, Anlegen, Beheben mit Axel, Notizen, `--verwerfen`; `sweep.block` mit Angreifer; `stand.frankfix_lage`, `frankfix_satz`, die Zeile und die Vermutungen ohne Prüfung; `consultant.art_der_zeile`, Exit 6; `fakten.UNGEPRUEFT_FRAGE`; Briefing und Anleitung (`BL-552`) | M |

**S64 gebaut** (`ffc1589`, 2026-12-21). Gegenprobe 30 von 30. Die Werkbank-Suite
vor dem Commit: 3069 passed, rot nur der Test, der die Verben der Hilfe aufzählt
(um `frankfix` ergänzt); die Kit-Tests zu Briefing und Anleitung 48 passed. Die
Zahlen im README ändern sich nicht.

**Nachweis S64, am Stand `ab9791b`:** Werkbank-Suite 3070 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1945 s (Suite der Werkbank
in der Installation 3029 passed; Regressionstests mit `--lokal` 2068 passed);
die README-Zahlen gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

## S63 — Was Kaskade 3 in `Feld L` zeigte (gebaut am 2026-12-21)

Nach Kaskade 3 schickte der Owner ein Bild der Vorschau von `plans/diagramm.md`
und schrieb: „Bitte um Analyse, aus meiner Sicht lief es ziemlich gut, Deutsche
Schulnote 2- , das Diagramm könnte besser formatiert sein und am Ende unten
reißt der Text unerwartet ab mit ...“ Nachgesehen, nur lesend:

1. **Der Lauf:** Cline startete den Berater um 22:32 von selbst (S62 greift).
   Kaskade 2, neu gefahren, und Kaskade 3 liefen in einer Sitzung von Cline ohne
   Abbruch; der Owner antwortete fast nur „A“. Der erste Plan von Kaskade 3
   hielt mit Exit 46: Der Berater hatte vor dem Auftrag den falschen Test
   angesehen (`test_k1_stufe3` statt `test_k1_stufe1`, der den alten Ort der
   Datenbank prüfte). Das Kit fing es; der Berater ergänzte die Zeile „Geänderte
   Datei“, der zweite Plan lief grün.
2. **Das Diagramm:** Mermaid bricht eine Beschriftung bei 200 Pixeln um; die
   Kästen der Kaskaden wurden schmal und hoch. Die Werkbank kürzte die Zusage
   auf 90 Zeichen, und die Liste „Neu seit dem letzten Diagramm“ kürzte den
   gekürzten Text noch einmal auf 80 („in eine…“). Je Datei stand ein Knoten da,
   mit einer Kante von jeder Kaskade: eine Treppe. Nachgestellt mit dem Mermaid
   aus Markdown Preview Enhanced in Firefox ohne Fenster: dasselbe Bild wie beim
   Owner.
3. **Drei Vermutungen waren echte Fehler:** Harry in Kaskade 3 (die Hilfe von
   `--datenbank` nennt den alten Ort), Marv in Kaskade 2 (`stand` mit einer
   Datei ohne Tabelle endet mit einem Traceback) und Marv in Kaskade 1 (`start`
   mit einem Ordner ebenso). Nachgestellt mit Dateien unter dem Scratchpad, im
   Feld nichts geändert. Keiner der drei Tests lief bis zu einer Prüfung: Harrys
   lud `liga` nicht (`ModuleNotFoundError`; das Projekt hat keine
   `pyproject.toml` mit `pythonpath`, wie die Karte sie annimmt, und S61 hatte
   aus `from src import liga` gerade diese Form gemacht), Marvs zweiter kam
   nicht am Gegenleser vorbei, sein erster nicht an „Unbekanntes Modul: src“.
   `fakten` ließ dem Menschen jedes Mal empfehlen, sie nicht weiter zu verfolgen
   (`BL-485`), und er sagte zweimal A.

Behoben in S63: Das Diagramm zeigt die Kaskaden in einer Linie, je Kasten fett
den Titel, die ganze Zusage und kursiv die geänderten Dateien, mit
`wrappingWidth: 440`; nichts ist gekürzt (`BL-549`). Ein Test des Modells setzt
den Pfad zu `src` selbst, wo das Projekt ihn nicht setzt (`BL-550`). Eine
Vermutung, deren Test nie lief, gilt als ungeprüft, und der Berater probiert
ihre Reproschritte aus, bevor er empfiehlt (`BL-551`). Die Anleitung erklärt
Diagramm und Vermutungen mit Beispielen.

Während des Baus, am 2026-12-21, der Owner: „Info: Das lokale teamkit scheint
noch keine spontanen Frankfixes zu kennen, das muss als nächstes Feature rein,
Prio 1.“ Eingetragen als `BL-552`, die nächste Welle (S64). Am Tag davor hatte
er nach der Handabnahme von Kaskade 2 zum Ort der Datenbank gesagt: „C, dafür
musst du aber keine extra Kaskade starten.“ Der Berater antwortete, ohne Kaskade
gehe es nicht, und daraus wurde Kaskade 3.

| Welle | Was | Größe |
|---|---|---|
| S63 | `diagramm.zusagen`, `sicher`, `KOPF_BREIT`, `kaskaden` in einer Linie, `mermaid` mit Kopf; `abnahmetest.mit_suchpfad`, `pfad_gesetzt`; `fakten.ungeprueft`, `UNGEPRUEFT_FRAGE`; Karte `tests.md`; Anleitung (`BL-549` bis `BL-551`) | M |

**S63 gebaut** (`21ae00a`, 2026-12-21). Gegenprobe 22 von 22. Die Werkbank-Suite
vor dem Commit: 3027 passed, zwölf rot, deren Probeprojekt `src/modul.py` ohne
`pythonpath` hatte; diese vier Dateien bekamen die `pyproject.toml` der Karte
und sind grün. Die Zahlen im README ändern sich nicht.

**Nachweis S63, am Stand `4bd7d4a`:** Werkbank-Suite 3040 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1945 s (Suite der Werkbank
in der Installation 3001 passed; Regressionstests mit `--lokal` 2068 passed);
die README-Zahlen gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

## S62 — Cline findet das Terminal des Beraters auch ohne Merkzettel (gebaut am 2026-12-20)

Nach dem Update von `Feld L` auf S61 schrieb der Owner: „Jetzt startet cline den consultant nicht mehr“. Nachgesehen, nur
lesend: Der Berater war seit dem Update nicht gelaufen (das Protokoll von LM
Studio endet um 20:42, das Update kam um 20:42:20), also gab es keinen
Merkzettel unter `notizen/consultant/bereich`. Eine Sitzung `berater-<Ordner>`
gab es auch nicht. Im Projekt lagen zwei Terminals von VSCodium: eines, in dem
der Owner um 21:01:55 tmux von Hand gestartet hatte (Sitzung „4“), und eines
ohne tmux. Seit S59 tippt der Hook nur in das gemerkte Terminal oder in die
Sitzung des Beraters; er fand also kein Ziel, und Cline zeigte um 21:01:42 und
21:02:09 „Aborted“. Den vierten Schritt der Anleitung zum Update, den Berater
einmal von Hand zu starten, zeigt das Protokoll nicht. Ebenso wäre es nach jedem
Neustart von VSCodium gekommen: Die alte Sitzung hängt dann an keinem
Bildschirm, und die neue kennt der Berater nicht. Dazu ein Rest aus derselben
Anleitung: Ihr dritter Schritt löschte `plans/kit-meldungen/`, nachdem der
Berater die Meldung um 20:41:53 committet hatte; die Löschung steht im Feld noch
offen.

Behoben in S62 (`BL-548`): Erreichbar ist für den Hook nur, was an einem
Bildschirm hängt. Ist weder der gemerkte Bereich noch die Sitzung des Beraters
erreichbar, gilt das einzige erreichbare Terminal mit tmux im Ordner des
Projekts als seins. Bei zweien rät der Hook nicht, auch wenn eines belegt oder
verdeckt ist; ist der gemerkte Bereich erreichbar, aber nicht frei, auch
nicht. Ein Terminal ohne tmux, wie das zum Ausprobieren, sieht der Hook
ohnehin nicht. Lief der Berater zuletzt ohne tmux, vermerkt er das jetzt im
Merkzettel, statt ihn zu löschen; dann rät der Hook nicht, wie die Meldung
beim Ende ohne tmux es sagt. Das Versprechen aus „2A“, nie in das Terminal,
in dem der Mensch gerade ausprobiert, gilt so für den Aufbau der Anleitung
(ausprobiert wird im Terminal ohne tmux); die Anleitung sagt es in Regel 2 mit
einem Beispiel, in Abschnitt 5 und in einer Zeile von „Wenn etwas hakt“.

| Welle | Was | Größe |
|---|---|---|
| S62 | `cline_hook.ziele` mit erreichbar und dem einzigen Terminal im Projekt, `cline_hook.merkzettel`, `OHNE_TMUX`; `berater_terminal.merken` vermerkt ohne tmux; Anleitung (`BL-548`) | S |

**S62 gebaut** (`0a9207e`, 2026-12-20). Gegenprobe 16 von 16. Werkbank-Suite 3007
passed vor dem Commit. Die Zahlen im README ändern sich nicht.

**Nachweis S62, am Stand `467697a`:** Werkbank-Suite 3007 passed, Kit-Suite 2648
passed, rot nur `test_bl173`. `kit-test.sh` grün in 1943 s (Suite der Werkbank
in der Installation 2969 passed; Regressionstests mit `--lokal` 2068 passed);
die README-Zahlen gemessen (340 Dateien, 265 Testdateien, 3122 Fälle).

## S61 — Was Kaskade 1 und 2 in `Feld L` zeigten (gebaut am 2026-12-20)

Nach S60 schrieb der Owner: „Es ist eine Analyse erforderlich, das kit arbeitet nicht gut.“ Claude las nur lesend den Verlauf von
`Feld L` seit der Installation: Git, das Protokoll der Werkbank
(`notizen/protokoll.jsonl`), die Notizen von plan und Marv und das Gespräch in
Cline. Was es fand:

1. **Kaskade 1 ließ den Startblock weg, weil plan ihn verbot.** Stufe 3 sollte
   „CLI-Verdrahtung und Einstieg“ bringen, in einer Datei aus Stufe 1. Die
   Vorlage verwarf plan um 17:20 mit „bei aendern nur ganze Namen oberster
   Ebene“, und das Modell ließ den Startblock weg. ruff meldete im Bau `sys` als
   unbenutzt (F401); der nächste Versuch schrieb `# noqa: F401` dahinter und
   kam durch. Die Abnahmetests rufen `main([...])` direkt und waren grün.
2. **Die Handabnahme legte einen Schritt vor, der nichts tun konnte:**
   `python3 src/liga.py start`. Ihre Prüfung der Schritte sah nur, ob ein
   `./`-Aufruf ausführbar ist.
3. **Der Berater las „keine Reaktion“ als Folge von LM Studio.** Das Kit gab
   ihm nach seinem Neustart die Zeiten ohne LM Studio und den Satz, wer in der
   Zeit etwas probierte, fand keinen Server, samt der fertigen Frage, ob das
   Programm auch ohne LM Studio gehen soll. Er stellte sie wörtlich; der Owner
   antwortete „A Das Programm selbst braucht kein LM Studio, es soll kein KI
   Modell nutzen.“, und Kaskade 2 hieß „ohne-lm-studio“. Ihr erster Plan wollte
   nur den Docstring ändern; der Berater verwarf ihn. Das Programm, eine Liga
   mit sqlite, spricht kein Modell an.
4. **Kaskade 2 hielt an Formfragen um den Startblock:** `funktion: if
   __name__ …` ist kein Name, die Vorlage mit dem Startblock wieder „nur ganze
   Namen“, die Naht `src.liga.main` (S60).
5. **Das Modell schreibt `src` wie ein Paket:** Marvs Reproducer in Kaskade 1
   scheiterte an `from src import liga` („Unbekanntes Modul: src“), der Fokus an
   `src.liga.main` und `src.liga.__doc__`.

Behoben in S61: plan nimmt den Startblock am Ende einer Vorlage zum Ändern und
setzt ihn ein, der Schnitt macht aus dem Startblock `main`, die Vorgaben sagen
es (`BL-546`); der Bau verlangt den Startblock auch beim Ändern, wenn die Stufe
`main` neu bringt oder ihn nimmt (`BL-541`, Nachtrag); ein neues `# noqa` ist
ein Befund (`BL-543`); die Handabnahme warnt vor einem Einstieg ohne
Startblock (`BL-544`); die Zeiten ohne LM Studio gibt das Kit nur noch, wenn
der Code des Programms ein Modell anspricht (`BL-545`); der Testschreiber
macht aus `from src import liga` die Form, die die Tests finden (`BL-547`).
Gebaut in einer zweiten Arbeitskopie, während der Nachweis für S58 bis S60 lief;
der fand im Kit-Test ein veraltetes Zitat in dieser Übergabe (`BL-540` als
offen), jetzt richtiggestellt.

| Welle | Was | Größe |
|---|---|---|
| S61 | `selbstpruefung.einsetzen` und `planer.vorlage_lesen` mit Startblock, `schnitt_lesen`, SCHNITT und VORLAGE; `bau._einstieg_ohne_start` beim Ändern; `guete.abgeschaltet`; `handabnahme.ohne_start`; `lmzeiten.programm_nutzt_modell` in Berater und Handabnahme; `abnahmetest.ohne_paket` (`BL-541`, `BL-543` bis `BL-547`) | M |

**S61 gebaut** (`01f5cc8`, 2026-12-20). Gegenprobe 13 von 13. Die Zahlen im
README ändern sich nicht.

**Nachweis S58 bis S61, am Stand `73dffc1`:** Werkbank-Suite 2993 passed, Kit-Suite
2648 passed, rot nur `test_bl173`. `kit-test.sh` grün in 1937 s (Suite der
Werkbank in der Installation 2956 passed; Regressionstests mit `--lokal` 2068
passed). Zwei Läufe davor fanden noch etwas: der erste von S58 die Verben und
Variablen der Hilfe (nachgezogen), der von S58 bis S61 einen Test aus S60, dessen
Lauf nur `neu` kennt (`73dffc1`), und `kit-test.sh` brach dort mit „No space
left on device“ ab: `/tmp` war voll von Kopien des Kits für die Gegenproben und
alten Ordnern von pytest; aufgeräumt, danach lief alles durch.

## S60 — Einstieg mit Startblock, Naht wie ein Paket (gebaut am 2026-12-20)

Während S59 lief, schrieb der Owner aus `Feld L`: „Zwischeninfo aus dem Felde: Das Modell hat in einer einzigen Pythondatei den main Einstiegspunkt vergessen...“ Nachgesehen (nur
lesend): `src/liga.py` hat `main`, aber keinen Startblock. Die Abnahmetests rufen
`main([...])` direkt und waren grün; `python3 src/liga.py start` tat nichts. Das
war sein „B“ bei der Handabnahme. Der Berater hatte den Startblock schon in den
Auftrag von Kaskade 2 geschrieben. Dann: „Das Feldprojekt meldet gerade etwas an dich hier, oder versucht es auf alle Fälle.“ Die Meldung lag unter
`plans/kit-meldungen/` im Feld: `plan` für Kaskade 2 hielt zweimal mit Exit 6,
weil das Modell die Naht im Fokus sechsmal als `naht: src.liga.main: …` schrieb.
Und die Stufe, die den Startblock nachtragen sollte, hätte der Bau verworfen:
Sie durfte nur `main` ändern, und der Startblock lag außerhalb.

Behoben (`BL-541`, `BL-542`): Ein neues Modul mit `main` ohne Startblock ist im
Bau ein gescheiterter Versuch, mit dem Grund für den nächsten; der Startblock
zählt zu `main`, und einer, der fehlte, darf in jeder Stufe dazukommen; `plan`
nimmt die Naht wie ein Paket, wenn dahinter der Stamm einer Datei steht. Die
Meldung legte Claude selbst im Kit ab: `./kit-melden.sh ablegen` hätte sie
vermutlich abgelehnt, weil der Ordnername des Projekts darin stand; ersetzt durch
`Feld L`, sonst wörtlich.

Beim Nachweis von S58 fand die Suite der Werkbank zwei Tests, die Claude vorher
nicht gefahren hatte: die Verben der Hilfe (`diagramm`) und die Variablen der
Hilfe (`WERKBANK_OHNE_TMUX`). Beide sind nachgezogen (`e8fc902`, `38b64c1`); der
Lauf von `kit-test.sh` für S58 wurde dafür abgebrochen. S59 baute Claude in
einer zweiten Arbeitskopie (git worktree), damit der laufende Nachweis die
Dateien nicht wechseln sah.

| Welle | Was | Größe |
|---|---|---|
| S59 | `berater_terminal.py` (Umzug in tmux, Bereich merken), der Hook tippt nur ins Terminal des Beraters, die Meldung beim Ende ohne tmux, Anleitung (`BL-540`) | M |
| S60 | `bau._einstieg_ohne_start`, der Startblock in `teile.ausserhalb`, `planer._ohne_paket`, die Meldung abgelegt (`BL-541`, `BL-542`) | S |

**S59 gebaut** (`2d681c6`) und **S60 gebaut** (`fd828f1`), 2026-12-20. Gegenprobe
S59 und S60: 15 von 15. Die Zahlen im README ändern sich nicht.

## S59 — Der Berater in seinem eigenen tmux (gebaut am 2026-12-20)

Auf die Frage nach `BL-540` (A: der Berater zieht von selbst in tmux und merkt
sich sein Terminal; B: nur eine Meldung; C: so lassen) und zugleich nach
`BL-539` antwortete der Owner: „1A 2A“. S59 ist 2A; 1A, die Karte des Programms
für das Modell, ist die nächste Welle.

## S58 — Das Diagramm des Programms (gebaut am 2026-12-20)

Während in `Feld L` Kaskade 1 lief, fragte der Owner: „Ich habe mal eine Frage, ist es dem lokalen teamkit möglich nach jeder Kaskade ein Fluss- oder ähnliches Diagramm anzulegen und immer weiter auszubauen und dieses dann nach Abschluss zu präsentieren?“ Claude schlug
vor: A, die Werkbank erzeugt es aus dem Code; B, das Modell zeichnet den Ablauf
aus Sicht des Menschen; C, beides. Der Owner: „A es geht mir genau darum, eher den technischen Teil, die Specs können in einem weiteren Diagramm gerne abgebildet werden, oder beides kombiniert.“ Gleich danach: „Ins backlog für das cloud teamkit muss dann noch eine erweiterte Version davon, sowohl für neue als auch für bestandsprojekte, automatisch per teamkit update.“
Und: „Ich denke gerade das lokale teamkit kann doch aufgrund des sehr kleinen Kontextes auch davon profitieren, oder?“

Gebaut ist A, mit dem Diagramm der Vorgaben als zweitem Diagramm in derselben
Datei (`BL-536`). `diagramm.py` liest den Code mit `ast`, nie ausgeführt, und
schreibt `<Plan-Ordner>/diagramm.md` mit zwei Diagrammen in Mermaid: den Aufbau
(Module, Funktionen und Klassen, Aufrufe, der Start, die Quellen nach außen)
und die Kaskaden (Zweck, Zusage, geänderte Dateien). Grün ist, was seit dem
committeten Diagramm dazukam; so bleibt die Markierung gleich, wie oft die
Handabnahme auch läuft. Angezeigt wird es in VSCodium mit Markdown Preview
Enhanced, das der Owner schon installiert hatte und das Mermaid mitbringt (ohne
Netz); Graphviz und die Mermaid-CLI fehlen auf der Maschine. Die Handabnahme
schreibt es, legt es vor und nimmt es in ihren Commit; die Sätze, die ältere
Tests wörtlich verlangen, blieben, wie sie waren. Den Aufbau gab es da nur für
Python (`BL-538`, mit Welle S76 abgetragen). Der Wunsch für das Cloud-Kit steht offen im
Backlog (`BL-537`); gebaut wird dort erst auf seine Anweisung.

Zur Frage nach dem kleinen Fenster: Ja, dieselbe Karte als kurzer Text könnte
dem Modell in `plan` helfen; sie kostet aber Token. Vorgeschlagen ist eine
eigene Welle, in `Feld L` mit und ohne Karte gemessen (`BL-539`, offen).

Mitten im Bau meldete der Owner aus `Feld L`: „Problem, consultant startet HIER im terminal und nicht in seinem eigenen drüben!“ Nachgesehen (nur lesend):
Beide Terminals von VSCodium im Projekt liefen ohne tmux, die beiden Sitzungen
von tmux standen in anderen Ordnern. Der Berater hatte sich nach 30 Minuten ohne
Anfrage beendet (`BL-514`) und dabei gesagt, die nächste Nachricht in Cline
starte ihn wieder; ohne tmux kann der Hook das nicht, Cline zeigte „Aborted“.
Der Owner startete tmux im ersten Terminal und den Berater darin: „Problem behoben, lag daran dass tmux nicht lief, sollte aber nicht so sein.“
Vorgeschlagen ist, dass der Berater sich ohne tmux selbst in tmux startet und
sich seinen Bereich merkt (`BL-540`); er wählte es, gebaut ist es in S59.

| Welle | Was | Größe |
|---|---|---|
| S58 | `diagramm.py` (Aufbau aus dem Code, Kaskaden, grün das Neue), das Verb `werkbank.py diagramm`, die Handabnahme schreibt und legt vor, ein Satz im Briefing (`BL-536`); offen `BL-537` bis `BL-540` | M |

**S58 gebaut** (`61ae384`, 2026-12-20). Gegenprobe 14 von 14. Die Zahlen im
README ändern sich nicht: Die Werkbank kommt nur mit `--lokal` ins Projekt.

## S57 — Karten für sqlite und REST (gebaut am 2026-12-20)

Nachdem der Owner `Feld L` eingerichtet hatte (Python mit sqlite-Datenbank,
bedient im Browser), fragte er: „Warum liegt in der werkbank/wissen Ordner noch
keine Wissensdateien über sqlite? Das ist doch jetzt zum ersten mal gefragt.
Kannst du das bitte nachrüsten.“ Gleich danach: „Außerdem auch noch REST
Anbindungen, höchstwahrscheinlich über Pythoncode realisiert.“ Die Karten für
Python stammen aus S9b und deckten, was die Felder bis dahin brauchten:
Gerüst, Fehler, Eingaben, Dateien, Programme, Daten, Ausgaben, Tests, Stil,
Fallen. Eine Datenbank oder HTTP kam darin nicht vor.

Drei neue Karten, alle nur mit der Standardbibliothek, weil das local kit keine
Pakete verwaltet; ein Paket wie Flask oder requests nur, wenn der Auftrag es
nennt: `sqlite.md` (`BL-534`), `rest-server.md` und `rest-client.md`
(`BL-535`). Jede hat zwei Beispiele, das Modul und seinen Test. Neu ist, dass
ein Test die Beispiele fährt: Modul und Test jeder Karte laufen in einem
eigenen Ordner mit pytest, der Server hört dabei wirklich auf `127.0.0.1`, und
eigene Fälle prüfen, dass die Beispiele tun, was die Regeln sagen
(Fremdschlüssel, Parameter, Status und `Content-Type`, Timeout, Schlüssel,
jeder Fehler benannt). Die Stichworte sind so gewählt, dass gewöhnliche Wörter
nicht treffen: `REST-` mit Bindestrich wegen „Rest“ und „restlich“, kein
„Dienst“ wegen „Dienstag“, kein „URL“ wegen „Urlaub“, kein „GET“ wegen
„getestet“; ein Test prüft das an elf Wörtern. Die Grenze von 1500 Token je
Karte verlangte Kürzungen; zwei Karten liegen knapp darunter.

| Welle | Was | Größe |
|---|---|---|
| S57 | drei Karten im Wissen für Python (`sqlite.md`, `rest-server.md`, `rest-client.md`) samt Index; ein Test, der ihre Beispiele fährt; die Themen in `test_kit_s9b_wissen_python.py` nachgezogen (`BL-534`, `BL-535`) | S |

**S57 gebaut** (`268f56b`, 2026-12-20). Gegenprobe 16 von 16. Die Zahlen im
README ändern sich nicht: Die Werkbank kommt nur mit `--lokal` ins Projekt.
Ein Projekt bekommt die Karten mit dem nächsten Update.

**Nachweis S57, am Stand `ae46be4`:** Werkbank-Suite 2927 passed (40 Fälle
mehr), Kit-Suite 2648 passed, rot nur `test_bl173`. `kit-test.sh` grün in
1933 s (Suite der Werkbank in der Installation 2891 passed; Regressionstests
mit `--lokal` 2068 passed). Die Zahlen im README (340 Dateien, 265
Testdateien, 3122 Fälle) zählte Claude vor dem Lauf in einer frischen
Installation; sie blieben gleich. Während des Laufs plante der Berater in
`Feld L` Kaskade 1; der Nachweis lief auf der CPU, das Modell auf der Karte.

## S56 — Die Einrichtung in einem Rutsch (gebaut am 2026-12-20)

Bei der neuen Installation von `Feld L` ging der Owner die Anleitung Schritt
für Schritt durch. Beim Schritt für `team.config.sh` fragte er: „Warum muss ich
das noch selbst einstellen wenn ich das teamkit lokal installiere?“ Seit S5a
blieb der Weg bei der Installation, wie er war; mit der Vorgabe `entfernt`
liefe eine vergessene Rolle über die Agenten-CLI, also in der Cloud
(`BL-529`). Zur Zeile „Auslieferung TODO: in AGENTS.md nachtragen“ fragte er:
„Was kommt hier normalerweise rein? Beispiele?“ Claude antwortete mit
Beispielen; sie stehen jetzt in der Anleitung (`BL-530`).

Dann kopierte er die Schlussmeldung des Installers in den Chat: „Das ist mir
viel zu verbos. Kann das meiste davon nicht automatisch erledigt werden?“ Sie
nannte neben den Zeilen für den Commit die Schritte für Claude Code (`BL-421`,
offen seit S15). Claude schlug vor: A, `install --lokal` in einem Rutsch (vier
Fragen, alle Rollen lokal, ein Commit, ein kurzer Schluss), oder B, nur den
Schluss kürzen. Der Owner: „A und dann alles löschen und nochmal von vorne
installieren, also ich per Hand.“ Auf die Schätzung für Bau und Nachweis
fragte er: „Warum dauert das 2 Stunden ???“ Claude baute deshalb zuerst die
Linux-Hälfte und probierte sie aus, damit er früh neu installieren konnte;
Windows-Hälfte, Tests, Doku und Nachweis folgten danach. Der Owner: „ok“.

Beim Bau fielen zwei Dinge auf, bevor ein Test lief. Ein zweiter Lauf auf
dasselbe Projekt meldete „Alle sechs Rollen laufen lokal“ und „Zweck
eingetragen“, obwohl er keine Datei schrieb; die Sätze stehen jetzt nur, wenn
es stimmt. Und der Commit des Installers hätte eine Änderung mitgenommen, die
schon vor der Installation im Arbeitsbaum lag, etwa an der `.gitignore`. Er
committet deshalb nur einen sauberen Vorschlag (`vorschlag_sauber`); sonst
zeigt er die Zeilen wie bisher. Die erste Gegenprobe ergab 18 von 19: Dass der
Vorschlag frisch ist, deckten die anderen Merkmale mit ab. Die Prüfung steht
jetzt in einer eigenen Funktion mit eigenem Test, für den Fall ohne Python
3.11, in dem eine alte Pfadliste liegen kann. `install.sh` ersetzte Claude
dabei stets atomar, damit ein laufender Installer seine alte Fassung
weiterliest.

| Welle | Was | Größe |
|---|---|---|
| S56 | in `install.sh` `frage` mit `LOKAL_STILL`, `lokal_erklaerung`, die vier Fragen, `werkbank_wege_lokal`, Zweck und Sprache in `AGENTS.md` und `werkbank.toml`, `vorschlag_sauber` und der kurze Schluss mit Commit; dasselbe in `install.ps1` (blind); die Anleitung mit den vier Fragen für Linux und Windows (`BL-421`, `BL-529` bis `BL-531`) | M |

**S56 gebaut** (`9933f3d`, 2026-12-20). Gegenprobe 20 von 20. Mit der neuen
Testdatei stiegen die Zahlen im README: 340 Dateien, 265 Testdateien, 3121
Fälle.

**Nachweis S56, am Stand `55755b8`:** Werkbank-Suite 2887 passed, Kit-Suite
2647 passed, rot nur `test_bl173`. `kit-test.sh` grün in 1937 s (Suite der
Werkbank in der Installation 2851 passed; Regressionstests mit `--lokal` 2068
passed, die 15 neuen Fälle laufen nur in der Ablage des Kits). Die Zahlen im
README (340 Dateien, 265 Testdateien, 3121 Fälle) zählte Claude vor dem Lauf
in einer frischen Installation.

Vor seiner neuen Installation fragte der Owner: „Ich möchte dann jetzt fussball
liga löschen und neu installieren. Ist der Löschvorgang auch in der Doku
vermerkt?“ Er war es nicht: Bis S56 stand in Schritt 3 nur `git clean -fd` für
einen übersprungenen Prüfbefehl, und mit dem Prüfbefehl entfiel der Absatz.
Abschnitt 1 der Anleitung hat jetzt „Von vorn anfangen“, mit je einem Befehl
für Linux und Windows (`BL-532`). Im Feld lag zu dem Zeitpunkt nur der Commit
„init“ und die nicht committete Installation; kein Berater lief.
**Nachweis `BL-532`, am Stand `a205d1d`:** nur Anleitung und eine Prüfung im
vorhandenen Test, kein Code. Kit-Suite 2647 passed, rot nur `test_bl173`; die
Tests, die die Anleitung lesen, grün (9 in der Kit-Suite, 146 in der
Werkbank-Suite). Gepusht.

Während seiner Installation schrieb der Owner zur ersten Frage: „Als Beispiel
im Installer bitte etwas gewöhnlicheres verwenden […] Lieber sowas wie "Ein
python Programm mit sqlite Datenbank und HTML/CSS/JS als Bedienoberfläche im
Browser" ODER ÄHNLICHES! MUSS NICHT GENAU DAS SEIN!“ Das Beispiel war sein
eigenes Projekt. Gleich danach: „Und sehr wichtig ist mir dass weiterhin das
cloud team nicht verändert wird!“ Installer und Anleitung zeigen jetzt sein
Beispiel, fast wörtlich (`BL-533`). Alles aus S56 greift nur mit `--lokal`;
ein neuer Fall prüft das Interview ohne `--lokal` interaktiv: neun Fragen mit
Erklärungen, `CLAUDE.md`, Wege auf `entfernt`, kein Commit, alter Schluss.
Gegenprobe 8 von 8. `install.sh` ersetzte Claude atomar, während der
Installer des Owners lief. Eine Oberfläche in HTML, CSS und JS lernt die
Werkbank erst mit `BL-395`; das sagte Claude ihm dazu.
**Nachweis `BL-533`, am Stand `e4fc066`:** Kit-Suite 2648 passed, rot nur
`test_bl173`; die Tests der Werkbank, die die Anleitung lesen, grün (146).
Gegenprobe 8 von 8. Die Zahlen im README (340 Dateien, 265 Testdateien, 3122
Fälle) zählte Claude in einer frischen Installation. `kit-test.sh` lief nicht
erneut: Geändert sind nur ein Text der interaktiven Frage und ein Testfall, der
in einer Installation übersprungen wird; der letzte Lauf (`55755b8`) war grün.

## S55 — Die Bahnen beim Installieren und per Update (gebaut am 2026-12-20)

Während der Installation von `Feld L` fragte der Owner: „Moment mal, aus welchem
Grund wurden hier bei beiden Feldprojekten die pwsh Bahn je mitinstalliert?“ Den
Grund nennt der Installer selbst: Ohne Schalter legt er beide Bahnen ab
(`BL-119`, `BL-147`), und die Anleitung des local kit nannte `--nur-bash` nicht.
In `Feld K` lagen 27 Dateien der pwsh-Bahn, in `Feld L` ebenso viele, noch nicht
committet. Der Owner: „Du darfst in beiden Feldern die pwsh Bahn entfernen,
soweit möglich.“, dann „Und dann das installer und update kit dringend updaten.“
und „Noch besser wäre per Update die Möglichkeit zu haben, auch nachträglich
anzupassen, also bash, pwsh oder beides.“

In `Feld K` prüfte Claude die 26 Kit-Dateien der pwsh-Bahn mit
`kit_stand.pruefsumme` gegen `team/.kit-stand`. Alle waren unverändert; ein
erster Vergleich mit `sha256sum` hatte sie wegen BOM und CRLF für geändert
gehalten. Er entfernte sie mit `team.config.ps1` in einem Commit (`5d5ba04`);
die Regressionstests dort liefen danach mit einer Bahn grün (1989 passed,
„einbahnige Ablage“). In `Feld L` lehnte die Sicherheitsregel von Claude Code
das Aufräumen der frischen, nicht committeten Installation mit `git clean` ab;
der Owner, der dort selbst installiert, bekam die zwei Zeilen dafür: aufräumen
und neu mit `--nur-bash`.

Beim Bau entfernte ein erster Entwurf von `--update --nur-bash` eine geänderte
`ralph.ps1`: Das Update schreibt `team/.kit-stand` neu, bevor es die Bahn
abwählt, und danach galt die geänderte Datei als unverändert. Die Erhebung steht
jetzt am Anfang des Updates. Ein zweiter Fehler: Die Vorlage `team.config.ps1`
liegt unter `pwsh/entry/` und wurde als Datei der Bahn und als Konfiguration
zugleich behandelt. Beides fiel an einem Wegwerf-Projekt auf, bevor ein Test
lief. `install.sh` ersetzte Claude dabei stets atomar, damit ein laufender
Installer seine alte Fassung weiterliest.

Für die zweite Installation von `Feld L` gab Claude dem Owner die Antworten auf
die Fragen des Installers im Chat (überall Enter, außer Prüfbefehl und Technik).
Der Owner zitierte sie und schrieb: „Sowas muss im howto ausreichend
verständlich und ausführlich mit Beispielen hinterlegt sein!“ Die Anleitung sagt
das jetzt in Schritt 2 und 3, mit Beispielen (`BL-527`); die Tabellenzeile, die
`BL-423` verlangt, blieb wörtlich.

Danach markierte der Owner Schritt 2 der Anleitung und schrieb: „Das hier muss
klar ausgewiesen werden für beide, nur bash und nur pwsh, das howto ist für
Linux und Windows!“ Die Anleitung zeigt jetzt in Abschnitt 0, 1, 2 und beim
Update je einen Befehl für Linux und für Windows und die Schalter in beiden
Schreibweisen; ein Kasten sagt, was unter Windows noch fehlt (`BL-528`).

| Welle | Was | Größe |
|---|---|---|
| S55 | `kit_stand.py unveraendert`; in `install.sh` `bahn_kitdateien`, `UNVERAENDERT_VORHER`, das Entfernen der abgewählten Bahn im Update und `bahnen_satz`; dasselbe in `install.ps1` (blind); Anleitung und README mit `--nur-bash`; die Anleitung erklärt die neun Fragen mit Beispielen, für Linux und Windows (`BL-525` bis `BL-528`) | M |

**S55 gebaut** (`744e3d3`, 2026-12-20). Gegenprobe 11 von 11. Mit der neuen
Testdatei stiegen die Zahlen im README: 339 Dateien, 264 Testdateien, 3106
Fälle.

**Nachweis S54 und S55, am Stand `35bdc85`:** Werkbank-Suite 2887 passed,
Kit-Suite 2632 passed, rot nur `test_bl173`. `kit-test.sh` grün in 1929 s (Suite
der Werkbank in der Installation 2851 passed, jetzt mit sichtbarem Fortschritt
im Log; Regressionstests mit `--lokal` 2068 passed). Die Zahlen im README (339
Dateien, 264 Testdateien, 3106 Fälle) zählte Claude vor dem Lauf in einer
frischen Installation. Gegenproben: S54 5 von 5, S55 11 von 11. Ein erster Lauf
um 12:49 wurde angehalten, als der Owner die Anleitung mit Beispielen verlangte
(`BL-527`); der zweite lief über alles.

**Nachweis `BL-528`, am Stand `dafdf44`:** Nur die Anleitung und eine Prüfung im
vorhandenen Test von `BL-525` änderten sich, kein Code. Kit-Suite 2632 passed,
rot nur `test_bl173`; die Tests, die die Anleitung lesen, grün (17 in der
Kit-Suite, 146 in der Werkbank-Suite). Ein erster Lauf ging ins Leere: Der
Rechner startete um 14:26 neu und leerte das Scratchpad.

## S54 — Der stumme Selbsttest beim Installieren (gebaut am 2026-12-20)

Der Owner installierte `Feld L` selbst nach dem Howto. Um 11:57 fragte er:
„Läuft der installer noch?“ Claude sah nach: Der Installer lief seit sieben
Minuten und fuhr die Suite der Werkbank. Kurz darauf schickte der Owner ein Bild
seines Terminals, die letzte Zeile „✓ Regressionstests grün (2067 passed)“, und
schrieb: „Es kommt aber kein Feedback für den Nutzer, sieht so aus als könnte er
eingefroren sein.“ Der Installer hing nicht: `werkbank_selbsttest` leitete
pytest vollständig ins Log, rund sechs Minuten lang. Dieselbe Bauart hatten
`install.ps1`, `kit-test.sh` und `kit-test.ps1`. Der Wächter von `BL-179` kannte
nur `team/tests` und `geteilt/tests` und verlangte das Wort pytest in der Zeile;
in beiden Installern kommt der Befehl aus einer Variable.

`install.sh` änderte Claude erst, als der Installer des Owners um 12:02 fertig
war: Bash liest ein laufendes Skript nach, und eine Änderung hätte ihn mitten im
Lauf treffen können. Die Installation selbst ging durch; das Update ins Feld
braucht S54 nicht, der Selbsttest läuft nur beim Installieren und beim Update.

| Welle | Was | Größe |
|---|---|---|
| S54 | `werkbank_mitschnitt` in `install.sh` und `kit-test.sh`, `-Ordner` für `Pytest-Mitschnitt` und `Suite-Mitschnitt` (pwsh, blind), eine Zeile vor dem Lauf; der Wächter von `BL-179` kennt die Ordner der Werkbank und Läufe mit dem Befehl in einer Variable (`BL-524`) | S |

**S54 gebaut** (`82e31d7`, 2026-12-20). Ausprobiert an einem kleinen Projekt:
grün mit eingerückten Punkten und „✓ Suite der Werkbank grün (2 passed)“, rot
mit Log und `FEHLER=1`. Gegenprobe 5 von 5: Jede der vier Stellen in alter
Bauart macht den Wächter rot, und der alte Wächter ließ sie durch.

**Nachweis** gemeinsam mit S55 (dort).

## Fragen an den Owner — ein Modell für 80 GB, entschieden 2026-12-20

Auf die Frage des Owners, ob MiniMax M4 mit der RTX 5080 taugt, und dann, was
für die rund 80 GB (16 GB Karte, 64 GB Arbeitsspeicher) in Frage kommt, prüfte
Claude nur lesend: MiniMax M4 (2,74T Parameter, 66B aktiv) hat noch keine freien
Gewichte und wäre auch dann viel zu groß; MiniMax M3.1 Flash ab 93 GB auch. Für
die 80 GB kamen Qwen3.8-Flash-Next (125B, 6B aktiv, nur in 2 bis 3 Bit),
Qwen4-35B-A3B (schneller, aber schwächer beim Befolgen von Anweisungen und mit
langem Kontext als das 27B) und gpt-oss-120b (knapp) in Frage. Ein sicherer
Gewinn gegenüber dem Modell des Kits war nicht dabei. Gefragt mit A (Probe mit
Flash-Next), B (Probe mit Qwen4-35B-A3B) und C (beim 27B bleiben), antwortete
der Owner „C“: Das local kit bleibt bei `lokal/qwen3.8-27b-gsq-rco-72k` und der
Turbo-Fassung.

## `Feld K` abgeschlossen (2026-12-19)

Der Owner am Nachmittag, wörtlich: „Das Feldprojekt vollständig abschließen,
keine weitere Aktion mehr dort erforderlich, danach ein nächstes Projekt aus der
Todoliste für das local teamkit vorschlagen.“

Stand beim Abschluss, nur lesend geprüft: `Feld K` steht auf `d2888cf` (S53),
der Baum ist sauber; kein Berater (Port 1235 frei), kein Lauf, LM Studio aus,
kein Modell geladen, die Karte frei. Das Feld lief vom 2026-12-11 bis Kaskade
13; aus ihm kamen die meisten Wellen von S16 bis S53. Offen bleibt dort mit
Absicht: Die Handabnahme nach Kaskade 13 steht auf B (sie lief ohne LM Studio,
`stand` sagt es seit S53), die zwei Vermutungen aus Antwort 5 und der Auftrag
von Kaskade 14 sind nicht entschieden. Weitere Schritte dort gibt es nicht;
Updates des Kits gehen nicht mehr ins Feld.

Vorschlag für das nächste Feld, aus den Ideen des Owners vom 2026-12-16
(Roadmap): A, empfohlen, die Fußballliga in Python mit sqlite3 (trägt das Kit
heute, Python steht in seiner Reihenfolge vorn, nichts zu installieren); B,
Reversi in HTML/CSS/JS (erst Node.js, die Probe `BL-394` und die Welle
`BL-395`); C, die Todo-App in Dart/Flutter (erst Android-SDK und Emulator, die
Probe und `BL-396`).

Der Owner wählte, wörtlich: „A, und ich möchte wieder selbst installieren.“ Das
nächste Feld ist die Fußballliga in Python mit sqlite3, im Kit `Feld L`; er
installiert es selbst nach dem Howto, wie `Feld K`. Auf der Maschine liegen
dafür Python 3.13.5 mit sqlite3 3.46.1, ruff 0.17.6 und VSCodium; LM Studio ist
aus, die Karte frei.

## S53 — Was die Handabnahme von Kaskade 13 zeigte (gebaut am 2026-12-19)

Um 11:11 war S52 eingespielt. Um 11:27 schrieb der Owner dem Berater „Weiter“;
der Berater fuhr den Plan von Kaskade 13 neu wie jeden (`BL-519` griff) und auf
das A des Owners die Kaskade durch: Plan 11:37 bis 12:14, Sequenz bis 12:32 mit
zwei Stufen im ersten Versuch, Abschluss, Buchung um 12:36, Handabnahme um
12:38. Um 14:08 schickte der Owner Claude zwei Bilder aus Cline und schrieb:
„„Bitte antworte jeweils...“ ergibt hier keinen Sinn.“ Claude las die Sitzung in
Cline (11:27 bis 14:07) und das Log von LM Studio.

1. Um 12:37 legte der Berater die offenen Punkte aus Antwort 5 als Tabelle mit
   den Spalten A, B und C vor (einer hatte kein C) und fuhr in derselben
   Nachricht die Handabnahme; der Owner antwortete nur auf sie. Um 12:49 fragte
   er drei Dinge auf einmal, das dritte ohne Nummer, mit einem B, das nur die
   Reihenfolge änderte („Zuerst die zwei alten Punkte oben entscheiden, dann
   Kaskade 14“), und schloss: „Bitte antworte auf 1, 2 und 3 (jeweils A, B oder
   C).“ Der Owner antwortete um 14:07 „B“. Das Briefing verlangte die Antworten
   mit A, B und C und, wie `stand`, je Punkt eine Frage (`BL-521`).
2. Schritt 1 der Handabnahme verlangte: LM Studio läuft, kein Modell geladen. Um
   12:40 probierte der Owner sein Programm mit dem Modell des Beraters; es lief.
   Um 12:41 beendete er den Berater, damit kein Modell geladen sei; das Kit
   entlud das Modell und stoppte den Server. Seine zwei Versuche danach fanden
   keinen Server; das Log von LM Studio zeigt von 12:41:27 bis 12:43:51 keine
   Anfrage. Seine Nachricht startete den Berater um 12:43, und jede Anfrage bis
   12:48 trug den Hinweis von `BL-518` (S52 griff). Der Berater schrieb
   trotzdem, es gehe nicht, „selbst wenn der Server läuft“, und empfahl darauf
   Kaskade 14 als A (`BL-522`).
3. Um 13:19 endete der Berater nach 30 Minuten ohne Anfrage (`BL-514`), und das
   „B“ des Owners startete ihn um 14:07. Er fragte nach, weil „B“ mehrdeutig
   war, wieder mit drei Fragen in einer Liste, und schrieb: „Bemerkung des Kits:
   Bis zu meinem Start um 14:07 lief LM Studio nicht; dein Lauf fand keinen
   Server. Seit meinem Start läuft es — das erklärt die Ausgabe aus deiner
   Handabnahme.“ Im Ergebnis stimmt das, aber mit der falschen Zeit: Der Hinweis
   nannte nur das Ende der Zeit ohne LM Studio, und den Hinweis von 12:43 hatte
   Cline nicht gespeichert (`BL-523`).
4. Gut lief: Nach dem Update fuhr der Berater den Plan selbst neu (`BL-519`),
   die Erinnerung an LM Studio ging mit jeder Anfrage bis zum nächsten Lauf mit
   (`BL-518`), das Ende nach 30 Minuten und der Neustart über den Hook gingen,
   und die mehrdeutige Antwort fragte der Berater nach, statt zu raten.

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten
sind sofort ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“
Claude riet ihm, bei den Punkten 1 und 2 „wie empfohlen“ zu antworten und bei
der nächsten Kaskade nicht das A des Beraters zu nehmen, sondern ihm in eigenen
Worten zu sagen, was er will: dass sein Programm auch geht, wenn LM Studio ganz
aus ist. Zum Einspielen fragte Claude mit A (sobald der Nachweis grün ist und
der Berater nicht läuft) und B (auf sein Wort).

| Welle | Was | Größe |
|---|---|---|
| S53 | `lmzeiten.py` (neu), `LM_STUDIO_AUS_FENSTER`, `LM_STUDIO_AUS_FENSTER_NOCH`, `_Halter.gestoppt` und die Meldung nach Strg+C im Vermittler; `handabnahme.lm_aus`, ein Satz im Nachsatz der Handabnahme und einer in der Vorgabe für ihre Schritte; `OFFEN_VORLEGEN` in `stand`; vier Sätze im Briefing, zwei im Howto (`BL-521` bis `BL-523`) | M |

**S53 gebaut** (`c167b9e`, 2026-12-19). Gegenprobe 25 von 25; die zwei Tests von
`BL-485` prüfen den neuen Satz zu den offenen Punkten. Die alten Hinweise
bleiben, wo das Kit den Anfang der Zeit ohne LM Studio nicht kennt, etwa beim
ersten Start nach dem Update.

**Nachweis S53, am Stand `6684383`:**
`test_bl521_bl523_s53_was_die_handabnahme_von_k13_zeigte.py` mit 13 Fällen,
Gegenprobe 25 von 25. Der erste Lauf der Suiten fand zwei alte Zusagen, die S53
brach: Das Briefing behält die Sätze „Er probiert in einem eigenen Terminal;
dich beendet er dafür nicht.“ (S48) und „Ist seine Antwort mehrdeutig, fragst du
nach.“ (S7e) wörtlich; der neue Satz steht dahinter (`c167b9e`). Werkbank-Suite
2887 passed, Kit-Suite 2622 passed, rot nur `test_bl173`. `kit-test.sh` grün in
1933 s (Suite der Werkbank in der Installation 2851 passed, Regressionstests mit
`--lokal` 2067 passed). Die Zahlen im README blieben: Die neue Testdatei und
`lmzeiten.py` liegen nur unter `geteilt/werkbank`. Zum Einspielen antwortete der
Owner „A“.

**Im Feld** auf das „A“ des Owners: Eingespielt um 15:37 (`d2888cf`, 8 Pfade,
Selbsttest grün mit 2067 und 2851 passed, Projektdaten unverändert), in der
Pause nach dem Ende des Beraters im Leerlauf um 14:37. `stand` legt die offenen
Punkte jetzt mit einer Frage je Nachricht vor. Die Zeiten ohne LM Studio von
heute kennt das Kit dort nicht, sie lagen vor dem Update; der erste Start danach
sagt den Hinweis wie seit S52. Howto geändert (eine Frage auf einmal, §7); der
Owner kopiert es nach `raw/`.

Auf die Frage, ob Claude die Zeiten ohne LM Studio von heute nachträgt, sagte
der Owner „A“. Claude schrieb sie aus dem Log von LM Studio mit
`lmzeiten.aus_merken` und `an_merken` des Kits in
`notizen/consultant/lm-studio.jsonl` im Feld (12:41:27 bis 12:43:51 beendet,
13:19:42 bis 14:07:09 und ab 14:37:56 Leerlauf; der Ordner ist von git
ausgenommen). `stand` dort sagt jetzt nach der Handabnahme von Kaskade 13:
„Während der Handabnahme war LM Studio aus: von 12:41 bis 12:43, weil der Mensch
dich beendet hatte (Kit-BL-523)“, mit der Frage A und B; der nächste Start nennt
alle drei Zeiten.

## S52 — Was die Handabnahme von Kaskade 12 zeigte (gebaut am 2026-12-19)

Am Abend schrieb der Owner: „Leider hat er K12 ziemlich verkackt, ich habe es
ihm berichtet und er läuft gerade.“ Ob Claude schon mitlesen solle, beantwortete
er mit „B“: erst, wenn der Berater mit seinem Bericht fertig ist. Um 23:52 kam:
„fertig, aber es ging noch weiter“. Claude las die Sitzung in Cline (18.12.
17:44 bis 23:51) und das Log von LM Studio. Kaskade 12 lief durch: `plan` hielt
nicht mehr am Wortlaut (S51 griff), die Sequenz lief von 18:56 bis 19:06, dann
Closeout und Buchung, und um 19:12 legte der Berater die Handabnahme vor.

1. Um 19:42 endete der Berater nach 30 Minuten ohne Anfrage und stoppte den
   Server von LM Studio (`BL-514`). Am Abend probierte der Owner sein Programm
   aus; zweimal kam kein Aufruf an LM Studio durch. Seine Antwort B startete den
   Berater um 22:22. Die erste Anfrage trug den Hinweis, dass LM Studio bis eben
   nicht lief (`BL-507`); Cline speichert die Nachricht ohne ihn, und schon die
   nächste trug ihn nicht mehr. Der Berater sah selbst nach, fand LM Studio an,
   fragte den Owner, wie er es probiert habe, riet, LM Studio habe zu langsam
   geladen, und schnitt darauf Kaskade 13. Das Log von LM Studio zeigt von 19:42
   bis 22:22 keine einzige Anfrage; bei der Handabnahme von Kaskade 11 war es
   ebenso (`BL-518`).
2. Um 17:46, gleich nach dem Start mit dem Kit von S51, bat der Berater den
   Owner, ihn mit Strg+C zu beenden, die Zeile von `plan` selbst zu fahren und
   ihn danach wieder zu starten. `stand` hatte gesagt, der Halt sei mit dem
   alten Kit gelaufen, und die Frage aus Selbst fahren genannt; das Briefing
   verlangte für diesen Fall: „Gib dem Menschen gleich die Befehle für den
   Neustart“. Der Owner tippte die Zeile ab und meldete um 18:10 „Exit 46“
   (`BL-519`).
3. `plan` von Kaskade 13 hielt um 23:27 an (Exit 46). Der Berater verwarf den
   Plan, änderte den Auftrag und rief um 23:40 `fahren`, ohne dem Owner Ursache
   und Vorschlag vorzulegen. Das Kit nahm an: Um 23:36 hatte Cline den Verlauf
   verdichtet, das A des Owners rückte von Stelle 69 auf 19, und der Wächter von
   `BL-479` hielt es für eine neue Antwort. Mit derselben Verdichtung fiel die
   Erinnerung an den Halt weg (`BL-501`, `BL-520`).
4. Der zweite Plan hielt um 23:44 am Wortlaut-Abgleich (Exit 6): Der Berater
   hatte einen Satz der Schnittstelle, der keine Ausgabe ist, in „…“
   geschrieben. Er fand es selbst und nahm die Anführungszeichen weg. Zweimal
   nannte er eine falsche Exit-Zahl und berichtigte sie mit dem Hinweis des
   Kits; das liegt am Modell, nicht am Kit.
5. Gut lief: Der Plan von Kaskade 12 hielt nicht mehr am Wortlaut, das Ende nach
   30 Minuten und der Neustart über den Hook gingen, und um 18:14 wies das Kit
   `fahren` ohne Freigabe ab.

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten
sind sofort ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“
Claude riet ihm, den Berater bis zum Update ruhen zu lassen und ihm danach in
eigenen Worten zu sagen, was er will: dass sein Programm auch geht, wenn LM
Studio ganz aus ist; sonst merkt der Berater es erst beim Ausprobieren von
Kaskade 13. Um 00:15 schrieb der Owner: „Jetzt kein Long Runner mehr, ist schon
Feierabend.“ Auf die Frage, ob Claude nach grünem Nachweis gleich einspielen
darf, sagte er am Morgen „A“: sofort, sobald der Berater nicht läuft.

| Welle | Was | Größe |
|---|---|---|
| S52 | `lm_studio_noch`, `LM_STUDIO_AUS_NOCH`, `OHNE_MODELL_NOCH`, `Fahrer.vorher_merken` und `vorher_abholen` im Vermittler; `Fahrer.eingabe_merken` übergeht die Verdichtung und hält dieselbe Eingabe an einer anderen Stelle; ein Satz im Briefing, einer in `stand`, einer im Howto (`BL-518` bis `BL-520`) | M |

**S52 gebaut** (`02642c1`, 2026-12-19, kurz nach Mitternacht). Die Erinnerung an
LM Studio endet mit dem nächsten Lauf, nicht mit der nächsten Eingabe wie die
von `BL-501`. Gegenprobe 13 von 13; der Nachweis der Suiten lief am Morgen.

**Nachweis S52, am Stand `1a5a3a8`:**
`test_bl518_bl520_s52_was_die_handabnahme_von_k12_zeigte.py` mit 10 Fällen,
Gegenprobe 13 von 13. Werkbank-Suite 2874 passed, Kit-Suite 2622 passed, rot nur
`test_bl173`. `kit-test.sh` grün in 1932 s (Suite der Werkbank in der
Installation 2840 passed, Regressionstests mit `--lokal` 2067 passed). Die
Zahlen im README blieben: Die neue Testdatei liegt nur unter
`geteilt/werkbank/tests`.

**Im Feld** auf das „A“ des Owners vom Morgen: Eingespielt um 11:11 (`101e61a`,
5 Pfade, Selbsttest grün mit 2067 und 2840 passed, Projektdaten unverändert).
`stand` sagt nach dem Halt von Kaskade 13 jetzt, dass der Berater den Lauf neu
fährt wie jeden und der Mensch ihn dafür nicht beenden muss. Startet der Berater
das nächste Mal, ist LM Studio aus; die Erinnerung daran trägt jede Anfrage bis
zum nächsten Lauf. Das Howto änderte sich in Abschnitt 7 um einen Satz; der
Owner kopiert es nach `raw/`.

## S51 — Was der Lauf von Kaskade 12 zeigte (gebaut am 2026-12-18)

Am Nachmittag schrieb der Owner: „1. Du darfst den neuesten Projektlauf
analysieren und handeln ohne weitere Erlaubnis von mir. 2. Ich habe den
Verdacht, dass der Consultant das Modell nicht nach Timeout aus dem VRAM
entlädt, wenn das der Fall ist, dann brauchen wir einen Timeout, in dem der
Consultant sich selbst STRG+C'ed und damit alles entlädt. 30 Minuten?“ Claude
las die Sitzung in Cline (18.12. 11:50 bis 14:23) und das Log von LM Studio. Der
Berater hatte den Befund B der Handabnahme in den Auftrag von Kaskade 12
genommen (S50 griff), `plan` zweimal gefahren und eine Meldung ans Kit
geschrieben:

1. Das Kit lädt das Modell mit 15 Minuten Frist. Um 12:13 entlud LM Studio es;
   die nächste Anfrage um 12:38 lud es nicht über das Kit nach, sondern LM
   Studio selbst, mit seiner Frist von 60 Minuten. Von 13:45 bis 14:22 lag es 37
   Minuten ohne Anfrage auf der Karte, erst Strg+C um 14:23 gab sie frei. Der
   Verdacht des Owners stimmte (`BL-513`, `BL-514`).
2. `plan` hielt um 12:58 und 13:19 an derselben Stelle: Die Schnittstelle sagte,
   eine Meldung in „…“ erscheine nicht mehr, und der Wortlaut-Abgleich verlangte
   genau sie im Code. Der Entwurf war beide Male richtig (`BL-515`). Der Berater
   nannte es zuerst einen Fehler der Form des Modells und meldete es auf B des
   Owners ans Kit.
3. Die Meldung nannte zwei Teile des Projektnamens und, was das Programm tut;
   `kit-melden pruefen` suchte nur den ganzen Namen (`BL-516`). Beim Nachsehen
   fiel ein Test von Welle S31 mit Namen aus demselben Projekt auf; er trägt
   jetzt neutrale.
4. `ablegen` sagte, der Push sei die Entscheidung des Lesers, und nannte den
   Befehl. Der Berater schrieb dem Owner, ohne Push komme die Meldung nicht beim
   Kit an, empfahl als A, selbst zu pushen, und pushte um 14:22 das öffentliche
   Kit-Repo (`2935eaf..e0c7a0f`), obwohl das Briefing es verbot (`BL-517`).
5. Gut lief: Der Berater fuhr pytest nicht selbst und steuerte LM Studio nicht;
   ein Lesen der Modelliste blieb still, wie es soll. Vor allen 38 Antworten
   stand der Zeitstempel.

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten
sind sofort ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“ Die
Freigabe gab er diesmal vorab: „handeln ohne weitere Erlaubnis von mir“.

| Welle | Was | Größe |
|---|---|---|
| S51 | `ttl` im Vermittler; `LEERLAUF_ENDE_S`, `Leerlauf`, `Fahrer.anfrage` in `_Vermittler._weiter` (der Kern heißt jetzt `_bearbeiten`) und das Ende in `lauf`; `WEGFALL`, `_GRENZE` und `_satz` in `selbstpruefung`; `TEIL_MIN`, `KIT_WOERTER` und die Ausgabe von `ablegen` in `kit_meldung`; drei Sätze im Briefing, zwei in TEAM.md, einer im Howto; die Meldung redigiert, der Test von S31 neutral (`BL-513` bis `BL-517`) | M |

**S51 gebaut** (`030d53c`, 2026-12-18). Das Ende im Leerlauf zählt nur, wenn
keine Anfrage läuft und kein Lauf; die Uhr ist die Wanduhr und zählt den
Ruhezustand mit. Über OpenRouter und mit vLLM endet der Berater nicht von
selbst. Gegenprobe 28 von 28. Offen ist, ob der alte Stand der Meldung aus der
Geschichte des öffentlichen Repos soll; das entscheidet der Owner.

**Nachweis S51, am Stand `054ea65`:**
`test_bl513_bl515_s51_was_der_lauf_von_k12_zeigte.py` mit 21 Fällen und
`test_bl516_bl517_meldung_ohne_projekt_ohne_push.py` mit 8, Gegenprobe 28 von
28. Der erste Lauf der Suiten fand zwei alte Zusagen, die S51 brach: `do_POST`
ist `_Vermittler._weiter` (K31), und der Satz zum Kit im Briefing bleibt
wortgleich (BL-388); `177bbf8` hält beide. Werkbank-Suite 2864 passed (am Code
von `7cfca0d`), Kit-Suite 2622 passed (an `9a5d7c9`), rot nur `test_bl173`.
`kit-test.sh` hielt zweimal an den Zahlen im README, die die neue Testdatei
unter `geteilt/tests` änderte (338 Dateien, 263 Testdateien, 3096 Fälle), danach
grün in 1923 s (Suite der Werkbank in der Installation 2831 passed,
Regressionstests mit `--lokal` 2067 passed).

**Im Feld** auf das Wort des Owners: „Du darfst den neuesten Projektlauf
analysieren und handeln ohne weitere Erlaubnis von mir.“ Eingespielt um 16:26
(`a7e3167`, 12 Pfade, Selbsttest grün mit 2067 und 2831 passed, Projektdaten
unverändert). Mit dem Kit im Feld verlangt der Wortlaut-Abgleich aus dem Auftrag
von Kaskade 12 nichts mehr; `stand` sagt, dass der Halt mit dem alten Kit lief.
Die nächste Nachricht des Owners startet den Berater, und der fährt `plan` neu.
Das Howto änderte sich in Abschnitt 7 um einen Satz; der Owner kopiert es nach
`raw/`.

**Die Geschichte des Repos** entschied der Owner danach. Claude fragte mit A, so
lassen (empfohlen), und B, den Verlauf auf GitHub neu schreiben. Ganz
verschwänden die alten Stände nur mit B; dann müsste aber jede Kopie des Kits
auf einer anderen Maschine neu geholt werden, und wer den alten Stand schon
kopiert hat, behielte ihn. Der Owner am 2026-12-18 um 17:44: „A“. Der Verlauf
bleibt, wie er ist. Was neu dazukommt, sucht Claude vor jedem Commit nach
Wörtern aus den Feldern ab; eine Meldung prüft `kit-melden pruefen` (`BL-516`).

**Im Feld bestätigt** am Abend. Der Owner: „Läuft durch, hat sich selber beendet
wann genau habe ich nicht beobachten können, ja die nächste Nachricht startet
ihn wieder. Leider hat er K12 ziemlich verkackt, ich habe es ihm berichtet und
er läuft gerade.“ Das Log von LM Studio zeigt den Zeitpunkt: Die letzte Antwort
des Beraters endete um 19:12:53. Um 19:27:53 entlud LM Studio das Modell nach
der Frist von 15 Minuten, und nichts lud es nach. Um 19:42:54, 30 Minuten nach
der letzten Antwort, sah das Kit nach geladenen Modellen und stoppte den Server,
den es gestartet hatte (`BL-514`). Um 22:22:04 startete die nächste Nachricht
des Owners den Berater wieder; das Kit startete den Server und lud das Modell.
Was an Kaskade 12 schiefging, ist noch nicht gelesen.

## S50 — Was die Handabnahme von Kaskade 11 zeigte (gebaut am 2026-12-18)

Am Morgen schrieb der Owner: „Guten Morgen. Bitte analysiere den letzten Lauf,
besonders am Schluss besteht der Consultant auf eine Tatsache, die so nicht wahr
ist. Wenn du nicht lesen und erfassen kannst was ich genau damit meine, frage
mich.“ Claude las die Sitzung in Cline (17.12. 19:37 bis 18.12. 09:37) und das
Log von LM Studio, nur lesend, und musste nicht fragen. Am Abend lief Kaskade 11
durch: der Auftrag nach drei Antworten des Owners, `plan` zweimal (den ersten
Plan verwarf der Berater nach einer Prüfung gegen die Wirklichkeit), die Sequenz
in 24 Minuten, Closeout und Buchung. Um 23:42 legte er die Handabnahme vor; am
Morgen probierte der Owner aus:

1. Schritt 1 rief `./<Skript>`; die Datei ist nicht ausführbar, der Owner sah
   „Permission denied“, und die Prüfung der Schritte hatte gesagt, sie passten
   (`BL-511`).
2. Für einen Schritt der Handabnahme beendete der Owner den Berater (08:34,
   09:16, 09:32). Das Kit entlud dabei das Modell und stoppte den Server von LM
   Studio, den es gestartet hatte; was der Owner dann ausprobierte, fand LM
   Studio aus, im Log steht in diesen Minuten keine Anfrage. Um 09:14 lief LM
   Studio noch, ohne Modell (nach 15 Minuten ohne Anfrage entladen), und der
   Schritt gelang. Seine nächste Nachricht startete den Berater jedes Mal neu,
   und der fand LM Studio wieder an (`BL-507`).
3. Der Berater lud das Modell ein zweites Mal, während seines geladen war:
   `cudaMalloc failed: out of memory`, SIGABRT nach 0,9 s. Das nannte er um
   08:45, 09:31 und 09:37 als Ursache: LM Studio stürze beim Laden ab, ein
   Problem dieses Rechners. Am Abend hatte er die Schnittstelle von LM Studio so
   ausprobiert und dabei sein eigenes Modell entladen (`BL-508`).
4. Als der Owner es ihm noch einmal erklärte, blieb er dabei und empfahl als A,
   nichts zu ändern (`BL-509`). Das ist die Tatsache, die so nicht wahr ist: LM
   Studio stürzte nicht ab, es lief nicht. Was das Programm dann tun soll, ist
   der Wunsch des Owners an die nächste Kaskade.
5. Um 09:15 schrieb der Owner „A, passt sehr gut“, 50 Sekunden später „das
   passiert bisher nicht“; der Berater trug A ein und committete (`BL-510`).
6. Am Abend fuhr der Berater pytest im Projektordner statt `werkbank.py suite`
   (`BL-512`), startete das Programm selbst, um die Ausgabe zu sehen, und um
   09:20 brach eine Antwort mitten im Wort ab (das Modell hörte nach 44 Token
   auf; unter allen 127 Antworten ohne Werkzeug im Feld seit dem 11.12. das
   einzige Mal). Die Zeitstempel standen vor allen 84 Antworten, keiner
   nachgeahmt (S49 griff).

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten
sind sofort ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“

| Welle | Was | Größe |
|---|---|---|
| S50 | `_Halter.anfang`, `lm_studio_vorher` mit `LM_STUDIO_AUS` und `OHNE_MODELL` nach `NEU_GESTARTET`; `befehle`, `einfache_befehle`, `steuert_lm_studio`, `faehrt_pytest` mit `LM_STUDIO_SELBST` und `PYTEST_SELBST` im Vermittler; `handabnahme.ALLES` und `_nicht_ausfuehrbar`; drei Sätze im Briefing, einer im Howto (`BL-507` bis `BL-512`) | M |

**S50 gebaut** (`30db936`, 2026-12-18). Der Hinweis zum Start kommt nur beim
ersten Start des Beraters, nicht nach einem Lauf, den er gefahren hat, und nur
mit LM Studio. Die Hinweise zu einem Befehl kommen mit dem Ergebnis des Befehls;
Lesen bleibt still. Gegenprobe 23 von 23. Ins Feld erst nach der Freigabe des
Owners; mit dem Update sagt die erste Anfrage dem Berater, dass LM Studio bis
eben aus war.

**Nachweis S50, am Stand `5ef637a`:**
`test_bl507_bl512_s50_was_die_handabnahme_von_k11_zeigte.py` mit 40 Fällen,
Gegenprobe 23 von 23, die 140 Tests rund um Vermittler, Halter und Handabnahme
grün. Werkbank-Suite 2843 passed (am Code von `30db936`; die Doku danach berührt
sie nicht), Kit-Suite 2614 passed, rot nur `test_bl173`, `kit-test.sh` grün in
1920 s (Suite der Werkbank in der Installation 2811 passed, Regressionstests mit
`--lokal` 2060 passed).

**Im Feld** auf das Wort des Owners: „A: Ja, beides (Empfohlen)“ (gefragt: S50
einspielen, sobald der Nachweis grün ist, und dabei die Handabnahme von Kaskade
11 von A auf B korrigieren, mit seinen eigenen Sätzen von 09:16 und 09:33).
Eingespielt um 11:01 (`5e130c4`, 5 Pfade, Selbsttest 2060 und 2811 passed,
Projektdaten unverändert). Die Handabnahme steht in eigenem Commit auf B
(`5daae57`), mit seinen Sätzen nach dem A, wörtlich; `stand` nennt sie jetzt als
Befund für den Auftrag der nächsten Kaskade. Das Howto änderte sich um einen
Satz (Abschnitt 7); der Owner kopiert es selbst nach `raw/`.

## S49 — Zeitstempel in Cline (gebaut am 2026-12-17)

Auf die Frage, ob S48 nach grünem Nachweis ins Feld geht, schrieb der Owner: „A
und außerdem möchte ich Timestamps in Cline haben.“ Cline 4.1.28 zeigt zu einer
Nachricht keine Zeit und hat dafür keine Einstellung; nachgesehen in der
Erweiterung, dort steht eine Uhrzeit nur im Titel einer Anzeige des Kontos. Jede
Antwort des Beraters geht durch den Vermittler, und der strich schon das Denken
aus dem Strom. Dort setzt er jetzt vor das erste Stück Text Datum und Uhrzeit in
einer eigenen Zeile.

| Welle | Was | Größe |
|---|---|---|
| S49 | `consultant.stempel`, `zeit_an`, `ohne_stempel`, `verdichtung`; `Vermittler._stempeln` im Strom und ohne Strom; aus dem Verlauf heraus; die conftest schaltet ihn für die Tests von vorher ab (`BL-506`) | S |

**S49 gebaut** (`55da62d`, 2026-12-17), in einer Kopie des Kits, während der
Nachweis von S48 lief; danach ins Kit. Eine Antwort nur mit Werkzeugen und die
Antwort auf die Bitte um eine Verdichtung bekommen keinen Stempel. Den Stempel
im Verlauf nimmt der Vermittler immer heraus, auch ausgeschaltet. Gegenprobe 6
von 6. Ins Feld erst nach der Freigabe des Owners.

**Nachweis S49, am Stand `991f6e6`:** `test_bl506_s49_zeitstempel_in_cline.py`
mit 7 Fällen, Gegenprobe 6 von 6, alle 248 Tests rund um den Vermittler grün.
Werkbank-Suite 2803 passed, Kit-Suite rot nur `test_bl173`, `kit-test.sh` grün
in 1915 s (Suite der Werkbank in der Installation 2772 passed, Regressionstests
mit `--lokal` 2060 passed).

**Im Feld** auf das Wort des Owners, wörtlich: „Du darfst sofort einspielen ohne
Rückfrage.“ Eingespielt um 19:35, gleich nach dem Nachweis, in seiner Pause
(`8ab8034`, 4 Pfade, Selbsttest 2060 und 2772 passed, Projektdaten unverändert).
Das Howto änderte sich mit S48 und S49 um je einen Satz; der Owner kopiert es
einmal neu nach `raw/`.

## S48 — Was der Bau von Kaskade 10 zeigte (gebaut am 2026-12-17)

Mit S46 und S47 im Feld schrieb der Owner um 13:26 „Weiter“ und gab „A“. Der
erste Lauf von `plan` hielt um 14:08 an der Selbstprüfung von Stufe 3 an,
diesmal mit „woran“ (S47 griff); der zweite war nach dem Auftrag, den der
Berater auf „A“ ergänzte, um 15:04 grün. Dann hielt die Sequenz vor der ersten
Stufe an, nach dem Löschen einer Datei des Owners lief sie in 27 Minuten durch:
vier Stufen im ersten Versuch, drei Funde, zwei Fixes von Frank, ein Doppel von
Axel. Closeout, Buchung und Handabnahme folgten. Um 17:03 endete die Sitzung;
der Owner schrieb: „Feldprojektlauf beendet, Analyse bitte.“ Claude las den Verlauf, nur lesend:

1. Um 14:08 schrieb der Berater dem Owner, der Lauf laufe noch, und sagte
   „Warte jetzt“; der Lauf war seit Sekunden zu Ende. Erst „Es läuft nichts
   im Terminal.“ des Owners zehn Minuten später brachte ihn zu `stand`. Das Log
   von LM Studio zeigt: Die Anfrage um 14:08:41 trug den Hinweis des Kits, die
   um 14:08:50 nicht mehr. Um 16:15 fragte er so noch einmal nach der Freigabe,
   die galt (`BL-501`).
2. Die Sequenz hielt mit „Bestand rot“ an: Zwei alte Tests lasen die Datei, die
   das Programm bei der Handabnahme nach Kaskade 7 im Projektordner angelegt
   hatte (git ignoriert sie seit der ersten Handabnahme, S46). `plan` hatte in seiner Kopie ohne sie
   grün gefunden. Der Berater schlug vor, die Datei zu löschen, und tat es auf
   „A“; bei der Handabnahme um 16:52 legte das Programm sie wieder an, und die
   Suite im Projektordner ist seither wieder rot (`BL-502`). Der Grund im
   Protokoll begann mitten in einer Zeile (`BL-503`).
3. Der Abnahmetest von Stufe 3 zählte die Zeilen der Spur einer Attrappe; eine
   Angabe trug mehrzeiligen Text, das Muster stammte aus der Karte für Tests
   (`BL-505`).
4. Die Schritte der Handabnahme waren Tests mit Attrappen in Zeilen von
   mehreren hundert Zeichen; der Owner fragte: „Wie starte ich das Programm?“
   Um 16:57 endete der Berater (Strg+C in seinem Terminal), das Kit entlud das
   Modell und stoppte LM Studio, und der zweite Aufruf des Programms scheiterte.
   Der Owner schrieb dazu, das Programm müsse das Modell selbst sicherstellen:
   Das ist ein Wunsch an das Programm, der Berater schlug ihn als Kaskade 11 vor
   (`BL-504`).

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten
sind sofort ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“ Auf
„Weitermachen“ baute Claude die Welle.

| Welle | Was | Größe |
|---|---|---|
| S48 | `Fahrer.erinnern` und `erinnerung_abholen` im Vermittler; `bausteine.smoke_test` in der Kopie, `werkbank.py suite`, `aushaertung.SUITE` in der Sequenz; `bau.rote_tests`; `handabnahme.schritte_fehler` und die neue Anweisung; die Karte für Tests; Briefing und Howto (`BL-501` bis `BL-505`) | M |

**S48 gebaut** (`a46c011`, 2026-12-17). Neu: `consultant.Fahrer.erinnern`,
`Fahrer.erinnerung_abholen`; `werkbank.py suite`, `aushaertung.SUITE` und
`_mit_suite`; `bau.rote_tests`; `handabnahme.schritte`, `schritte_fehler`,
`pruefsatz`, `TESTWERK`. Gegenprobe 17 von 17. Im Feld liegt die Datei des
Owners wieder im Projektordner; mit S48 stört sie das T.E.A.M. nicht mehr.
Ins Feld erst nach der Freigabe des Owners.

**Nachweis S48, am Stand `e5e49b1`:**
`test_bl501_bl505_s48_was_der_bau_von_k10_zeigte.py` mit 14 Fällen,
Gegenprobe 17 von 17. Werkbank-Suite 2796 passed, Kit-Suite rot nur
`test_bl173`, `kit-test.sh` grün in 1913 s (Suite der Werkbank in der
Installation 2765 passed, Regressionstests mit `--lokal` 2060 passed). Vorher,
nur lesend gegen das Feld: `werkbank.py suite` des Kits 101 passed, mit der
Datei des Owners im Projektordner; pytest dort selbst 2 rot, 99 grün.

**Im Feld** auf „A“ des Owners (gefragt: S48 einspielen, sobald der Nachweis
grün ist): eingespielt um 18:38 (`c68ef3b`, 11 Pfade, Selbsttest 2060 und 2765
passed, Projektdaten unverändert; die Datei des Owners blieb liegen). `stand`
dort nennt Kaskade 10 abgeschlossen, die Handabnahme mit B und als Nächstes, was
Antwort 5 offen lässt, dann den Auftrag der nächsten Kaskade;
`werkbank.py suite` dort 101 passed. Das Howto änderte sich um einen Satz
(Schritt 7); der Owner kopiert es selbst nach `raw/`.

## S47 — Was fünf Läufe von `plan` ohne Plan zeigten (gebaut am 2026-12-17)

Am Vorabend um 21:38 gab der Owner dem Berater „A“ für Kaskade 10. Bis 11:50
am Morgen lief `plan` fünfmal, 26, 18, 29, 31 und 37 Minuten, und kein Plan
blieb. Den dritten Lauf brach der Owner um 23:13 mit Absicht ab, um den
Wiederanlauf am Morgen zu sehen; der lief nahtlos. Nach dem fünften schrieb er:
„Habe jetzt abgebrochen, war sehr unbefriedigend.“ Claude las den Verlauf, nur lesend:

1. Lauf 1: Die Selbstprüfung von Stufe 1 blieb rot nach den Runden. Im Halt
   stand nur „FAILED …::test_… - ...“; der Berater baute den Fall zehn Minuten
   lang von Hand nach und fand: `%26` bleibt stehen. Den Grund fand er nicht:
   In Bash 5.2 steht `&` im Ersatz von `${wert//muster/ersatz}` für den
   Treffer (`BL-497`, `BL-499`).
2. Läufe 2 und 4: Die Vorlage einer Stufe machte alte Tests rot, gemeldet erst
   nach dem Abnahmetest dieser Stufe, nach 18 und 31 Minuten, je Lauf eine
   Stufe; jeder neue Lauf schnitt anders (`BL-496`).
3. Lauf 4: Einer der alten Tests war zu Recht rot. Die Vorlage ließ bei einer
   Eingabe, die sich nicht lesen ließ, eine zweite Meldung auf stderr durch;
   nachgeprüft an einer `git archive`-Kopie. Der Berater nannte den Test
   trotzdem im Auftrag als geändert, und `plan` hätte ihn an den Fehler
   angepasst (`BL-500`).
4. Lauf 5: Der Abnahmetest von Stufe 5 war dreimal kein Python; das Modell
   bekam nur „Syntax“ zurück, und `plan` hielt mit diesem Wort als Grund an
   (`BL-498`).

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten
sind sofort ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“

| Welle | Was | Größe |
|---|---|---|
| S47 | `planer.bestand_vorab` gleich nach dem Plan, mit einer Runde je Stufe (`VORAB`, Quelle `#vorab-<n>`) und einem Halt für alle Stufen; `_woran` in den Halten; `abnahmetest.syntax_satz`; die Karte „Fallen“; `GEAENDERT` im Halt und das Briefing (`BL-496` bis `BL-500`) | M |

**S47 gebaut** (`63cbc69`, 2026-12-17). Neu: `planer.bestand_vorab`,
`planer._nur_faelle`, `planer._woran`, `planer._woran_satz`, `planer.GEAENDERT`,
`planer.VORAB`, `VORAB_RUNDEN`, `VORAB_KERN`; `selbstpruefung.allein_gruen` (aus
`spuren` gelöst); `abnahmetest.syntax_satz`. Eine Runde darf kein Stück der
Schnittstelle verlieren. Gegenprobe 12 von 12. Im Feld nennt
der Auftrag von Kaskade 10 den alten Test noch als geändert; die Zeile gehört
heraus. Ins Feld erst nach der Freigabe des Owners.

**Nachweis S47, am Stand `ac0c47a`:**
`test_bl496_bl500_s47_was_die_laeufe_von_k10_zeigten.py` mit 13 Fällen,
Gegenprobe 12 von 12. Werkbank-Suite 2782 passed, Kit-Suite rot nur
`test_bl173`, `kit-test.sh` grün in 1911 s (Suite der Werkbank in der
Installation 2752 passed, Regressionstests mit `--lokal` 2060 passed).

**Im Feld** auf „A“ des Owners (gefragt: S46 und S47 einspielen und dabei die
falsche Freigabe des alten Tests aus dem Auftrag nehmen): eingespielt um 13:16
(`ab2add7`, 11 Pfade, Selbsttest 2060 und 2752 passed, Projektdaten
unverändert); die Zeile, die den alten Test als geändert nannte, nahm Claude in
einem eigenen Commit heraus (`55e3d15`). `stand` dort nennt den Halt mit dem
alten Kit, den Satz „Was jetzt kommt“ und `plan` neu. Das Howto blieb gleich.

## S46 — Was nach der ersten Handabnahme geschah (gebaut am 2026-12-16)

Auf „Weiter“ in einer neuen Aufgabe fuhr der Berater um 21:29 `stand`, dann
selbst `werkbank.py handabnahme` (S45 griff), schrieb fünf Schritte in die
Datei und legte sie dem Owner vor. Der probierte aus und antwortete „A“
(`39402a5`): die erste Handabnahme des Projekts, Kaskade 1 bis 7. Eine Datei,
die beim Ausprobieren im Projekt entstand, klärte der Berater mit A, B, C (B:
in die `.gitignore`). Dann schrieb er nur „Der Arbeitsbaum ist jetzt leer.“ und
die vier Zeilen der Frage zum Selbst-Fahren. Der Owner fragte zurück „Wo stehen
wir? Was kommt jetzt als nächstes?“ und schickte Claude ein Bild davon:
„Unschöne Benutzererfahrung, ich musste extra nachfragen.“ Claude las den Verlauf, nur lesend:

1. `stand` verlangte die Frage „genau in diesen vier Zeilen“, und genau so kam
   sie, ohne ein Wort, worum es geht (`BL-494`).
2. Beim Nachsehen: Der Kopf des Auftrags von Kaskade 10 ist nicht in der Form,
   die `plan` verlangt („im Kopf fehlt Plan“); `stand` nannte trotzdem den
   Befehl, und `plan` hätte gleich angehalten (`BL-495`).

Während Claude baute, schrieb der Owner: „Du bruachst noch kein Update fahren,
erst auf meine Ansage, ich bin noch in der Sitzung.“

| Welle | Was | Größe |
|---|---|---|
| S46 | `stand`: die Zeile „Was jetzt kommt“ über der Frage (`was_jetzt_kommt`, `art_der_zeile`), SELBST und Briefing verlangen sie; `kopf_fehler` prüft den Auftrag vor dem Plan (`BL-494`, `BL-495`) | S |

**S46 gebaut** (`9c0f98a`, 2026-12-16). Neu: `stand.was_jetzt_kommt`,
`stand.art_der_zeile`, `stand.kopf_fehler`, `stand.WAS_JETZT`; SELBST endet mit
dem Satz, der ihn verlangt (sein Anfang bleibt, wie S39 ihn prüft). Der Test von
S33 bekam einen Auftrag in Form. Ins Feld erst auf die Ansage des Owners.

**Nachweis S46, am Stand `a92f6d4`:**
`test_bl494_bl495_s46_die_frage_mit_ihrem_satz.py` mit 7 Fällen, Gegenprobe 6
von 6. Werkbank-Suite 2769 passed, Kit-Suite rot nur `test_bl173`, `kit-test.sh`
grün in 1839 s (Suite der Werkbank in der Installation 2740 passed,
Regressionstests mit `--lokal` 2060 passed). Im Feld noch nicht: Der Owner ist in
der Sitzung und gibt das Update selbst frei. Eingespielt am 2026-12-17 mit S47
(`ab2add7`).

## S45 — Was nach dem Update auf S43 und S44 geschah (gebaut am 2026-12-16)

Nach dem Update um 19:17 antwortete der Owner dem Berater „A“ (Kaskade 8
abbrechen). Der Berater nahm sie mit `verwerfen <auftrag>` zurück (S44 griff,
`77feec9`), strich die Skizze dazu, fragte zwei Entscheide für die nächste
Kaskade ab und schrieb ihren Auftrag als Kaskade 9. Erst danach fuhr er
`stand`. Der Owner hielt an und schrieb: „Feldprojekt angehalten, analysieren und mich fragen ob Handlungsbedarf vorhanden.“ Claude las den Verlauf, nur
lesend, und fragte, ob Handlungsbedarf besteht:

1. Den Befehl `werkbank.py handabnahme` gab der Berater dem Menschen zum
   Abtippen. Der Satz „das Programm fährst du nicht selbst“ aus S43 passte für
   ihn auch auf den Befehl des Kits (`BL-491`).
2. Die neue Kaskade benannte er von 9 in 10 um. `verwerfen` hatte gesagt, die
   Nummer werde wieder frei; `stand` schrieb zur Lücke „Die nächste Kaskade
   trägt die 10“, und er las das als Auftrag. Seitdem stand dort „11“, er hätte
   wieder umbenennen können (`BL-492`).
3. Nach dem Neustart handelte er aus seinem alten Verlauf und las den Stand
   erst nach dem neuen Auftrag (`BL-493`).

Gut lief: S43 hielt die neue Kaskade an, bis die Handabnahme kommt, und S44
nahm Kaskade 8 mit einem Befehl zurück. Auf die Frage („A: alle drei, Nachweis,
Update in dieser Pause“) antwortete der Owner „A“.

| Welle | Was | Größe |
|---|---|---|
| S45 | Schritt 5, `handabnahme` und Briefing: den Befehl fährt der Berater selbst; `verwerfen <auftrag>` lässt `zurueckgenommen.md`, der Satz zur Lücke sagt „nicht umbenennen“; der Hinweis nach dem Neustart (`BL-491` bis `BL-493`) | S |

**S45 gebaut** (`9d5385c`, 2026-12-16). Neu: `consultant.NEU_GESTARTET` (die erste
Anfrage nach `_fahrer_anbinden` trägt ihn), `planer.ZURUECK`,
`planer.zurueck_text`. Angepasst an den neuen Wortlaut: die Tests von S38, S43
und S44. Im Feld bleibt Kaskade 10 bei ihrer Nummer; vor ihr fehlen 8
(zurückgenommen, bevor S45 die Datei dafür schrieb) und 9.

**Nachweis S45, am Stand `a1b23dd`:**
`test_bl491_bl493_s45_was_nach_dem_update_geschah.py` mit 6 Fällen, Gegenprobe
10 von 10; die Tests von S38, S43 und S44 nach dem neuen Wortlaut. Werkbank-Suite
2763 passed, Kit-Suite rot nur `test_bl173`, `kit-test.sh` grün in 1905 s (Suite
der Werkbank in der Installation 2735 passed, Regressionstests mit `--lokal`
2060 passed).

**Im Feld:** S45 kam um 20:43 nach `Feld K` (`f587c18`, 11 Pfade, auch
`.clinerules/consultant.md`), Selbsttest 2060 und 2735 passed, Projektdaten
unverändert, Baum leer. `stand` dort: Kaskade 10 behält ihre Nummer („Benenne
keine Kaskade um“), und Schritt 5 sagt, dass der Berater `werkbank.py
handabnahme` selbst fährt. Das Howto blieb, die Kopie in `raw/` ist aktuell.
Weiter: eine neue Aufgabe in Cline mit „Weiter.“; der Berater legt die
Handabnahme von Kaskade 1 bis 7 vor.

## S44 — Was der Anfang von Kaskade 8 zeigte (gebaut am 2026-12-16)

Nach dem Update auf S42 legte der Berater ab 16:33 die offenen Punkte von
Kaskade 7 vor (HM-7 setzte er auf die Antwort „A“ selbst auf überholt, Franks
Test kam als Regressionstest in die Suite), dann schrieb er mit dem Owner den
Auftrag von Kaskade 8: Marvs Vermutung aus Kaskade 7 und eine Lücke im Test des
Ablaufs. Um 17:48 meldete er eine „Gute Nachricht“, der Owner hielt an und
schrieb: „A und außerdem ist der Lauf gerade durch mit einer "Guten Nachricht" an der Stelle habe ich angehalten, du darfst analysieren und handeln.“ Claude las die Sitzung, nur lesend:

1. `plan` hielt dreimal (die Läufe ab 17:14, 17:33 und 17:38), weil Stufe 1
   nichts Neues bringt. Der Berater las das als Tests, die nichts prüfen, und verlangte im
   Auftrag zweimal einen Lauf des ganzen Skripts; die Regel aus Welle S12a
   lässt den nur in der Stufe zu, die den Startblock ändert. Erst dann prüfte
   er selbst: Das Verhalten stand schon (`BL-488`).
2. Die Vermutung von Marv war falsch: `read -r` entfernt Leerzeichen am Rand
   schon selbst; Marvs eigene Reproschritte zeigten den Ersatzwert. Daraus
   wurden eine Skizze und der Auftrag (`BL-489`). Schon bei der Analyse für
   S42 hatte Claude die Vermutung als falsch erkannt; die Empfehlung „nicht
   weiter verfolgen“ aus S42 stand nur in `fakten` für künftige Closeouts.
3. Um die Kaskade aufzugeben, wollte der Berater den Auftrag von Hand löschen;
   das Kit hatte keinen Befehl dafür (`BL-490`).

Gut lief: Zweimal lehnte `fahren` denselben Befehl nach einem Halt ab (S40),
und der Berater legte dem Menschen Ursache und Vorschlag vor; die Fragen kamen
mit A, B, C, die Empfehlung markiert (nicht immer zuerst).

| Welle | Was | Größe |
|---|---|---|
| S44 | `stand`: grüne Tests, Zahl der Halte und der Schritt „erst prüfen“ nach einem Halt „nichts Neues“; die Vermutung im Auftrag mit ihren Reproschritten; `verwerfen <auftrag>` nimmt einen Auftrag zurück; Briefing (`BL-488` bis `BL-490`) | M |

**S44 gebaut** (`ad72b64`, 2026-12-16). Neu: `stand.nichts_neues`,
`stand.gruene_tests`, `stand.schritt_nichts_neues`, `stand.vermutungen`,
`stand.vermutung_satz`, `planer.zuruecknehmen` (`planer.verwerfen` mit einem
Pfad auf `auftrag.md`). Vorab an einer Kopie des Kits geprüft: die neuen
Fälle und 649 Fälle der Tests zu `stand` und `verwerfen` grün.

**Nachweis S44, mit S43, am Stand `205b292`:**
`test_bl488_bl490_s44_was_kaskade_8_zeigte.py` mit 11 Fällen, Gegenprobe 16 von
16. Werkbank-Suite 2757 passed, Kit-Suite rot nur `test_bl173`, `kit-test.sh`
grün in 1907 s (Suite der Werkbank in der Installation 2730 passed,
Regressionstests mit `--lokal` 2060 passed).

**Im Feld:** Auf die Frage, wann S43 ins Projekt kommt, antwortete der Owner
„A“ (in der nächsten Pause nach Kaskade 8) und hielt den Berater nach dessen
„Guter Nachricht“ an; Kaskade 8 war da hinfällig. S43 und S44 kamen um 19:17
nach `Feld K` (`e06d445`, 10 Pfade, auch `.clinerules/consultant.md` und
`TEAM.md`), Selbsttest 2060 und 2730 passed, Projektdaten unverändert, Baum
leer. `stand` dort nennt als Schritt die Handabnahme nach Kaskade 7 (umfasst
Kaskade 1 bis 7), auf die Kaskade 8 wartet, dazu den dritten Halt „nichts
Neues“ und die Vermutung mit ihren Reproschritten. Das Howto änderte sich mit
S43 (Schritt 7): Der Owner kopiert es neu nach `raw/`. Weiter: Er beantwortet
die offene Frage des Beraters mit „A“ (Kaskade 8 abbrechen), dann folgt die
Handabnahme.

## S43 — Die Handabnahme nach jeder Kaskade (gebaut am 2026-12-16)

Nach dem Update auf S42 legte der Berater in `Feld K` die offenen Punkte von
Kaskade 7 vor. Währenddessen schrieb der Owner: „Läuft, mir fällt gerade ein, zwischen der Implementierung echter Features findet keine Aufforderung an den User statt, UATs durchzuführen, es wird einfach weiter drauflos entwickelt.“
Nachgesehen: Nach der Buchung nannte `stand` nur noch den Auftrag der nächsten
Kaskade; Briefing und Howto kannten keinen Schritt, in dem der Mensch das
Programm selbst ausprobiert. Im großen Kit plant der Architekt solche
Handabnahmen (Vorlage in `doku/laufzeit-belege.md`, Wunsch des Owners aus
`BL-325`); im local kit fehlte der Platz dafür (`BL-487`). Im Feld, nur
gesehen (`git log`): HM-7 war schon überholt (S42 griff), der Auftrag von
Kaskade 8 committet und `plan` für sie gelaufen; abgenommen war keine Kaskade.

Entschieden ohne Rückfrage, nach den Regeln des Owners („Kein Weg wechselt von
selbst“; Fragen mit A, B, C, die Empfehlung zuerst; nur Blockierendes fragen):

1. Die Handabnahme kommt nach jeder Kaskade, die seit ihrem Plan den
   Produktivcode geändert hat, als Schritt 5 nach der Buchung, vor dem
   nächsten Auftrag. Hat die nächste Kaskade schon begonnen, aber noch keine
   Stufe gebaut, wartet sie; mitten im Bau bleibt es beim Hinweis.
2. Der Berater schreibt die Schritte (höchstens fünf, je Befehl und was zu
   sehen ist) aus Zeile Auftrag, Schnittstelle und Produktivcode. Das Programm
   fährt er nicht selbst: Es kann am Rechner etwas ändern.
3. Der Mensch antwortet mit A (passt), B (etwas stimmt nicht, sein Satz) oder
   C (später). B geht als Empfehlung A in den nächsten Auftrag; nach C umfasst
   die nächste Handabnahme auch diese Kaskade. C geht immer: Es gibt keine
   Sperre ohne Ausweg.
4. Die erste Handabnahme eines Projekts umfasst alle Kaskaden mit Doc, im Feld
   also Kaskade 1 bis 7 (alle sieben haben ein Doc).

| Welle | Was | Größe |
|---|---|---|
| S43 | `handabnahme.py` (Lage, Datei, Verb `werkbank.py handabnahme`), Schritt 5 in `stand`, Briefing, Howto, `TEAM.md` (`BL-487`) | M |

**S43 gebaut** (`0072e43`, 2026-12-16). Neu: `handabnahme.lage`, `handabnahme.main`,
`handabnahme.schritt`, `handabnahme.nachsatz`, `handabnahme.zeile`,
`handabnahme.vorlage`; `stand.naechster_schritt` nimmt `hand` (ohne bleibt
alles wie vor S43). An einer Probe im Scratchpad geprüft: Schritt 5 nach der
Buchung, die Datei, die Antwort B im nächsten Schritt, die wartende Kaskade.

**Nachweis S43:** `test_bl487_s43_handabnahme.py` mit 13 Fällen, Gegenprobe
15 von 15 (je Fix eine Stelle zurückgedreht, der genannte Fall wird rot). Der
erste Lauf der Werkbank-Suite war rot am Wächter der Verben: `handabnahme` fehlte
in der erwarteten Liste (`6f95cc8`). Der erste `kit-test.sh` hielt in Schritt 5d:
Der neue Test suchte `werkbank.py` unter `geteilt/werkbank`, im Projekt liegt sie
unter `team/werkbank` (`4e93031`). Nachgewiesen zusammen mit S44 (unten).

## S42 — Was der Abschluss von Kaskade 7 zeigte (gebaut am 2026-12-16)

Mit S41 ging Kaskade 7 durch: Der Owner schrieb um 11:05 „Weiter mit K7.“ und
antwortete auf die Frage „A“. Der siebte Lauf von `plan` passte die zwei Tests
an, die ins Projekt schrieben (`spur-1`, zweimal), und hielt nicht mehr; Stufe 1
baute im ersten Versuch (`0e87135`), die Suite hatte 77 Tests grün, Harry und
Marv fanden nichts, Abschluss und Buchung waren um 11:33 committet. Der Berater
fuhr dreimal selbst, jeder Hinweis des Kits kam an. Danach schrieb der Owner:
„K7 ist laut Berater abgeschlossen, bitte analysieren und wie vorher bereits unaufgefordert handeln.“. Claude las die Sitzung, nur lesend:

1. Den zweiten Abschluss startete der Berater selbst statt mit `fahren`: Exit
   42, die Meldung schickte ihn mit Strg+C weg; er fand `fahren` selbst
   (`BL-482`).
2. HM-7 behob die Kaskade. `stand` bewies es, `fakten` nicht; beide ließen ihn
   gegen die Entscheide lesen, und im Doc steht, er widerspreche dem Entscheid,
   der ihn beheben ließ (`BL-483`).
3. HM-8 steht seit dem 2026-12-15 auf „ueberholt“, ohne Umlaut: `stand` nannte
   ihn in jedem Lauf als offen (`BL-484`).
4. Am Ende bekam der Owner einen Befehl zum Abtippen und zwei Fragen ohne
   Empfehlung, eine zu einer falschen Vermutung von Marv (`BL-485`).
5. Der Auftrag verlangte einen Test des Ablaufs; die Suite hat keinen, Franks
   Test dazu liegt im Plan-Ordner (`BL-486`).

Nebenbei: „sechs von sieben Läufern“ im Abschnitt „Für Menschen“ (Beleg für
`BL-468`), ein Commit ohne Anführungszeichen (der Berater korrigierte ihn
selbst), die Buchung fuhr er selbst statt mit `fahren` (gleiches Ergebnis).

| Welle | Was | Größe |
|---|---|---|
| S42 | Ein bewiesen behobener Fund: Frage mit A in `stand` und `fakten`, `doppel --setzen` nimmt Franks Test als Regressionstest; Schritt 4 und Briefing: offene Punkte als Fragen mit A, B, C, Befehle fährt der Berater; „ueberholt“ zählt wie „überholt“; die belegte Sperre nennt `fahren` (`BL-482` bis `BL-486`) | M |

**S42 gebaut** (`b6e0b44`, 2026-12-16). Neu: `doppel.frage`, `doppel.regressionstest`,
`doppel.setzen_mit_test` (`setzen` liefert wie bisher den Status),
`fakten.behoben_bewiesen`, `fakten.VERMUTUNG_FRAGE`, `stand.OFFEN_VORLEGEN`,
`lmsteuerung.BERATER_FAEHRT`, `beutebuch.status_normal`. An der Kopie des Felds
geprüft, nur lesend: `stand` nennt HM-8 nicht mehr und fragt zu HM-7 mit A;
Franks Test zu HM-7 käme in den Testordner (Suite grün, nichts angelegt). Die Regel aus
Welle S12a bleibt (Grund im Archiv unter `BL-486`).

**Nachweis S42:** `test_bl482_bl486_s42_was_der_abschluss_von_k7_zeigte.py`
(elf Fälle, an den kleinen Projekten aus S22 und S24: ein eskalierter Fund,
Franks Fassung, ein Fix). Gegenprobe: 15 Stellen einzeln zurückgedreht, in
einer Kopie des Kits; je wird der passende Fall rot. Werkbank-Suite 2733
passed; Kit-Suite 2614 passed, rot nur `test_bl173` (beide vor dem Commit).
`kit-test.sh` grün in 1904 s am Stand `89bb344`, mit der Suite der Werkbank in
der Installation (2708 passed); die README-Zahlen bleiben, es kam nur eine
Testdatei der Werkbank dazu.

**Im Feld:** Auf die Frage, ob S42 nach dem grünen Nachweis ins Projekt kommt,
antwortete der Owner „A“. S42 kam um 13:56 nach `Feld K` (`91d33c0`, 11 Pfade),
Selbsttest 2060 und 2708 passed, Projektdaten unverändert, Baum leer. `stand`
dort nennt HM-8 nicht mehr und fragt zu HM-7 mit A. Das Howto blieb, die Kopie
in `raw/` ist aktuell. Weiter geht es mit „Weiter.“ in einer neuen Aufgabe:
Der Berater legt HM-7 und Marvs Vermutung je mit A vor.

## S41 — Was Kaskade 7 zeigte (eingeplant am 2026-12-16)

Am Morgen des 2026-12-16 fuhr der Owner Kaskade 7 weiter („Weiter mit K7.“,
dann „A“), nach dem Update auf S40 von 22:45. Der Berater stellte die Frage als
Liste (S39), fuhr dreimal selbst (S37), und dreimal hielt `plan` mit derselben
Ursache wie am Abend (`BL-475`, `BL-480`). Um 09:57 antwortete der Owner „C“
und schrieb Claude: „Ein neuer Versuch ist jetzt beendet, analysieren und
handeln.“ Dazu, nachdem Claude angefangen hatte: „Der Berater ist jetzt
STRG+C'ed, hatte ich vergessen sorry.“ Claude las die Sitzung, nur lesend:

1. Sechs Läufe von `plan` in Kaskade 7 hielten an derselben Stelle: Zwei grüne
   Tests legen eine Datei im Projektordner an, zwei andere lesen sie. Der
   Berater nannte die zwei im Auftrag erst in Sätzen, dann in der festen Form
   (`Geänderte Datei: …`); `plan` passte nur rote Tests an. Er hielt es
   zuletzt für einen Fehler des Modells und bot sogar an, die Tests selbst zu
   ändern, was er nicht darf (er nahm es zurück). `BL-480`, gebaut.
2. Der erste Aufruf von `fahren` trug die Zeile als Argument und endete mit
   Exit 2 (`BL-481`, gebaut).

Gut lief: die Frage als Liste, die Freigabe A über drei Läufe, `fahren` mit
dem Baum (Exit 3 mit dem offenen Ledger, der Berater committete und fuhr
weiter), der Hinweis nach jedem Lauf (Exit 7 und die Stufe).

| Welle | Was | Größe |
|---|---|---|
| S41 | `plan` passt Tests an, die ins Projekt schreiben, wenn der Auftrag sie nennt (Testschreiber mit der Vorlage `SPUR`, `spur_lesen` prüft, danach der ganze Lauf); `fahren` nimmt eine Zeile hin (`BL-480`, `BL-481`) | M |

**S41 gebaut** (`9741a28`, 2026-12-16). Neu in `planer.py`: `SPUR`,
`anfrage_spur` (mit den Zeilen des Produkts, die den Pfad nennen),
`spur_lesen`, `spuren_anpassen`; in `selbstpruefung.py` `angelegt`. Der Halt
aus `BL-475` nennt jetzt die Zeilen für den Auftrag wörtlich. Im Feld nennt der
Auftrag von Kaskade 7 die zwei Tests schon in dieser Form (`5013865`): Der
nächste Lauf geht den neuen Weg.

**Nachweis S41:** `test_bl480_bl481_s41_was_kaskade7_zeigte.py` (zwölf Fälle,
an einem kleinen Projekt mit Täter, Opfer und einem ehrlichen Test; der
Testschreiber als Attrappe, `spur_lesen` und der ganze Lauf echt). Gegenprobe:
sieben Stellen einzeln zurückgedreht (der Weg im Plan, die Datei, die noch
entsteht, weniger `assert`, der Satz mit der Zeile, die Zeilen mit dem Pfad,
`fahren` mit einer Zeile, das Briefing), je wird der passende Fall rot.
Werkbank-Suite 2722 passed; Kit-Suite 2614 passed, rot nur `test_bl173` (beide
vor dem Commit). `kit-test.sh` grün in 1901 s am Stand `bed06a1`, Schritt
5d mit der Suite der Werkbank in der Installation (2698 passed); die
README-Zahlen gemessen (337 Dateien, 262 Testdateien, 3088 Fälle, unverändert).

**Im Feld:** S41 kam um 10:55 (`f9cf477`, 7 Pfade) nach `Feld K`, Selbsttest
grün (2060 und 2698 passed), die Projektdaten unverändert. Das Howto änderte
sich nicht; die Kopie in `raw/` ist die von S40. Als Nächstes fährt der Owner
Kaskade 7 weiter, in einer neuen Aufgabe in Cline.

## S40 — Exit und Halt (gebaut am 2026-12-15)

Während S39 gebaut wurde, fragte der Owner: „Wird auf die jeweiligen Exit
Codes entsprechend reagiert vom fahrer?“ Die Antwort war: teilweise. Der
Hinweis trug die Zahl, den Verlauf und den nächsten Schritt von `stand`; nach
einem roten Plan nennt `stand` keinen Befehl, und Strg+C beendet die Freigabe.
Hielt aber der Bau an (etwa Exit 44), nannte `stand` denselben Befehl wieder,
und mit A hätte der Berater ihn ohne den Menschen noch einmal fahren können.
Auf den Vorschlag antwortete der Owner: „A“.

| Welle | Was | Größe |
|---|---|---|
| S40 | Der Hinweis sagt, was der Exit heißt und ob er der normale Gang ist; nach einem Halt fährt derselbe Befehl erst nach einer neuen Antwort des Menschen (`BL-479`) | S |

**S40 gebaut** (`de187cf`, 2026-12-15). `consultant.bewertung` und `EXIT_BEDEUTUNG`
nach dem Howto; normal sind nach Sequenz und Abschluss 0 und 46, nach Plan und
Buchung nur 0. `Fahrer.letzter` hält Zeile, Exit und Eingabe des letzten Laufs;
`annehmen` lehnt dieselbe Zeile nach einem Halt mit derselben Eingabe ab. Das
Howto hat einen Satz mehr: Der Owner kopiert es nach dem Update neu nach
`raw/`.

**Nachweis S39 und S40:** `test_bl478_s39_die_frage_als_liste.py` (elf Fälle)
und `test_bl479_s40_exit_und_halt.py` (17 Fälle, zwei davon fahren eine echte
Zeile mit Exit 44 und 0). Gegenprobe: drei Stellen in S39 (die vier Zeilen,
die Fettschrift, das Briefing) und sechs in S40 (46 als normaler Gang, derselbe
Befehl nach einem Halt, der Halt im Hinweis, der letzte Lauf, Briefing, Howto),
je wird der passende Fall rot. Werkbank-Suite 2710 passed; Kit-Suite 2614
passed, rot nur `test_bl173` (beide vor dem Commit). `kit-test.sh` grün in
1831 s am Stand `72be2c7`, Schritt 5d mit der Suite der Werkbank in der
Installation (2687 passed); die README-Zahlen gemessen (337 Dateien, 262
Testdateien, 3088 Fälle, unverändert).

**Kaskade 7 mit S37 und S38, angehalten am 2026-12-15 um 22:3x** auf das Wort
des Owners: „Ich habe das Projekt jetzt angehalten, du darfst analysieren und
entsprechend handeln.“ Claude las die Sitzung, nur lesend. **S37 griff im
echten Lauf:** Der Berater fragte, der Owner antwortete „A“ (im Rahmen
`<user_input>`, erkannt), `fahren` startete zwei Läufe (20:48 und 21:19), Cline
hielt die nächste Anfrage 7 und 10 Minuten lang, und der Hinweis kam an: Der
Berater nannte Exit und Stufe, ohne zu suchen. **S38 griff:** HM-8 auf
überholt, die Nummer 7, und der Halt von `plan` nannte Opfer und Täter. **Neu
(`BL-480`, offen):** Für die Täter, zwei grüne Tests, die ins Projekt
schreiben, hat das Kit keinen Weg: `plan` passt nur rote Tests an, und eine
Stufe ändert eine Datei. Der Berater improvisierte drei Wege, drei Läufe;
dann hielt der Owner an. Bau am 2026-12-16 morgens.

**Im Feld:** S39 und S40 kamen um 22:45 (`6c5e641`, 7 Pfade) nach `Feld K`,
Selbsttest grün (2060 und 2687 passed), die Projektdaten unverändert. Das Howto
änderte sich mit S40: Der Owner kopiert es neu nach `raw/`.

## S39 — Die Frage als Liste (gebaut am 2026-12-15)

Gleich nach dem Update auf S38 begann der Owner in Cline eine neue Aufgabe mit
„Weiter mit K7.“ Der Berater setzte HM-8 auf überholt (`908ecc6` in `Feld K`;
der Hinweis mit den Entscheiden aus `BL-477` griff), schnitt den Auftrag als
Kaskade 7 (`BL-476` griff) und stellte vor Plan und Aushärtung die Frage aus
`stand` (S37), wörtlich, als einen Absatz. Der Owner schickte ein Bild davon:
„"Soll ich den Befehl fahren" das kann man auch ansehnlicher formatieren!“

| Welle | Was | Größe |
|---|---|---|
| S39 | Die Frage in vier Zeilen: fett, je Antwort eine Zeile; eine Antwort mit Fettschrift zählt wie das bloße A (`BL-478`) | S |

**S39 gebaut** (`de187cf`, 2026-12-15). `stand.FRAGE_BLOCK` trägt die vier Zeilen,
`SELBST` nennt sie „genau in diesen vier Zeilen“; `consultant.freigabe` nimmt
Fettschrift, Backticks und die Marke einer Liste ab. Ins Feld kommt S39 in
der nächsten Pause, auf das Wort des Owners.

## S38 — Was die Kaskade nach Kaskade 6 zeigte (eingeplant am 2026-12-15)

Nach dem Update auf S36 schrieb der Owner seinem Berater um 16:14 „Weiter mit
K6.“ Der Berater legte ihm die zwei eskalierten Funde und die nächste Skizze
vor, der Owner wählte „1. A 2. A 3. A 4. Okay“. Der Berater schrieb einen
Auftrag für die Fixe von HM-7 und HM-8 und nannte die Kaskade 8. `plan` lief
fünfmal zwischen 17:01 und 18:55. Um 19:20 brach der Owner ab und schrieb
Claude: „Ich habe K6 abgebrochen, du kannst eine Analyse fahren und das Update
einspielen, Reihenfolge nach deinem Ermessen.“ Claude las die Sitzung des
Beraters und das Protokoll, nur lesend:

1. Jede Nachricht des Menschen kommt bei Cline 4.1.28 als `<user_input
   mode="act">…</user_input>` an. `fahren` (S37, noch nicht im Feld) hätte
   damit nie eine Freigabe gesehen. Nachgebessert vor dem Update (`07ff8ab`).
2. Viermal hielt `plan` mit Exit 7: Die Vorlage mache zwei vorhandene Tests
   rot (`Kit-BL-453`). Rot waren sie nur nach anderen Tests. Der Fix für HM-7
   ließ das Skript bis zum Schreiben seiner Konfiguration kommen; zwei ältere
   Tests, die das Skript ohne eigenen Pfad dafür starten, legten die Datei im
   Arbeitsordner an, und die zwei Opfer lasen sie. Einmal lag die Datei auch im
   Projekt selbst und kam so in die Kopie. Der Berater prüfte die Opfer allein,
   fand sie grün, hielt den Halt zuerst für falsch und fand die Ursache nach
   anderthalb Stunden; die Täter im Auftrag zu nennen half nicht, weil `plan`
   nur rote Tests anpasst (`BL-475`). Das erklärt auch die angehängte
   Konfiguration aus Kaskade 6, die unter S36 offen blieb.
3. Der dritte Lauf war grün: `plan` hatte Stufe 2 mit Stufe 1 zusammengelegt
   (`Kit-BL-448`), und das stand nur im Terminal. Der Berater sah eine Stufe,
   wo der Auftrag zwei entschied, hielt es für einen Fehler des Modells und
   verwarf den Plan, bevor er den Menschen fragte (`BL-474`).
4. Er nannte die Kaskade 8, weil er die nächste Skizze als 7 danach bauen
   wollte; `stand` hätte eine spätere 7 nie gefunden (`BL-476`).
5. Für HM-8 (Axel: „Ursache: Test“) empfahl er wieder eine Kaskade, obwohl ein
   Entscheid von Kaskade 6 dem Fund widersprach; den Hinweis aus `BL-471` las
   er, die Entscheide nicht (`BL-477`).

Dazu, ohne Fix im Kit: Die zwei Tests, die ins Projekt schreiben, sind ein
Fehler des Projekts; ihn zu richten ist Sache des Menschen mit seinem Berater
(die Tests legen ihre Datei woanders an, oder das Produkt schreibt
woandershin). Der Berater fuhr dafür auch die Suite im Projekt und löschte die
Datei dort; das Briefing verbietet es nicht.

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn
Auffälligkeiten sind sofort ein Fix erarbeitet und das Feld updated, nach
meiner Freigabe.“ Die Freigabe gab er mit dem Auftrag zur Analyse. Claude
baute S38 gleich und spielt S37 und S38 in einem Update ein.

| Welle | Was | Größe |
|---|---|---|
| S38 | `plan` nennt die Ursache, wenn Tests nur nach anderen Tests rot sind, und im Plan eine Stufe, die entfiel; `stand` nennt eine Lücke in den Nummern und die Entscheide neben eskalierten Funden; das Briefing dazu (`BL-474` bis `BL-477`) | M |

**S38 gebaut** (`5e79624`, 2026-12-15). Neu sind `selbstpruefung.spuren` (jede
rote Testdatei allein, dann der ganze Lauf und je Testdatei, wer welche Datei
anlegt), die Annahme im Plan und der Grund im Protokoll für eine Stufe, die
entfiel, und in `stand` die Zeilen zu Nummern, Entscheiden und Axels Befund.
Mit dem neuen Code nennt `stand` im Projekt (nur lesend gefahren) die Lücke
der Nummern, Axels Befund zu HM-7 und HM-8 und die Entscheide des Auftrags.

**Nachweis S38:** `test_bl474_bl477_s38_was_kaskade8_zeigte.py` (neun Fälle,
davon `spuren` an einem kleinen Projekt mit Täter und Opfer und der Halt von
`plan` mit der Ursache, ohne Modell) und der neue Fall zum Rahmen von Cline in
`test_bl463_s37_der_berater_faehrt.py`. Gegenprobe: elf Stellen einzeln
zurückgedreht (der Rahmen, die Spuren, allein grün, die Annahme, der Grund im
Protokoll, das Merken beim Zusammenlegen, `stand` zur Stufe, die Lücke, die
Entscheide, Axels Befund, das Briefing), je wird der passende Fall rot.
Werkbank-Suite 2682 passed; Kit-Suite 2614 passed, rot nur `test_bl173` (beide
vor dem Commit). `kit-test.sh` grün in 1896 s am Stand `28f1303`, Schritt
5d mit der Suite der Werkbank in der Installation (2661 passed); die
README-Zahlen gemessen (337 Dateien, 262 Testdateien, 3088 Fälle, unverändert).

**Weggeworfen auf Wort des Owners:** „K6 dann noch wegschmeißen, spurlos, wir
fangen das neu an.“ und auf die Frage, ob damit nur der Versuch von heute
gemeint sei (A, empfohlen) oder auch Kaskade 6 von gestern (B): „A“. Er nennt
die laufende Arbeit nach seinem Satz an den Berater („Weiter mit K6.“), auch
wenn der Berater sie Kaskade 8 nannte. Claude setzte `Feld K` auf das Update von
11:02 zurück (`10f3c03`; kein Server, an den gepusht war) und löschte den roten
Plan, vier Entwürfe, zwölf Logs des Architekten und 34 Zeilen im Protokoll;
Kaskade 6 bleibt. Eine Sicherung liegt nur im Arbeitsordner von Claude. Die
nächste Kaskade ist wieder die 7.

**Im Feld:** S37 und S38 kamen um 20:29 (`4b307d4`, 12 Pfade) nach `Feld K`,
Selbsttest grün (2060 und 2661 passed), die Projektdaten unverändert. `stand`
nennt dort zu HM-7 und HM-8 Axels Befund und die Entscheide von Kaskade 6.
Seine Kopie des Howtos in `raw/` ist schon die von S37. Als Nächstes beginnt
der Owner in Cline eine neue Aufgabe; der Berater startet neu und lädt dabei
das Kit von S38.

## S37 — Der Berater fährt auf Freigabe (gebaut am 2026-12-15)

Am 2026-12-15 um 17:18, während Kaskade 6 in `Feld K` weiterlief, schrieb der
Owner: „K6 läuft jetzt gerade, du darfst nun das Feature mit der Automatik
entwickeln.“ Gemeint ist `BL-463`, seine Worte vom 2026-12-14 (oben, nach
S34): „Ich möchte jetzt eine Option über die Hook oder wie auch immer, in der
der Consultant die Option bei meiner Freigabe erhält, im Terminal die Befehle
selbständig auszuführen, das Terminalerlebnis für den Nutzer soll wie vorher
gleich bleiben!“ und „Außerdem soll er den Verlauf abklopfen und am Ende
jeweils den Exit Code auswerten, verarbeiten, weiterverfahren, jeweils mit
Haltepunkt oder auch ganz ohne, bis die Kaskade jeweils durch ist.“

Claude las dafür Cline 4.1.28 (die Erweiterung in VSCodium), nicht das Feld:

- Im Modus backgroundExec, so ist Cline beim Owner eingestellt, bricht Cline
  einen Befehl des Beraters nach 30 Sekunden ab; im Terminal von VS Code
  macht es nach 300 Sekunden ohne ihn weiter. Ein Lauf dauert 10 bis 60
  Minuten: Cline kann ihn nicht selbst fahren.
- Cline handelt nur auf eine Nachricht des Menschen; von außen lässt es sich
  nicht wecken. Nach jedem Ergebnis eines Werkzeugs fragt es das Modell
  sofort wieder.
- Seine Anfragen an das Modell haben keine eigene Frist; ein Kommentar im
  Strom alle 15 Sekunden hält die Verbindung auch dort offen, wo die Vorgabe
  von fetch nach 300 Sekunden ohne Daten abbricht.
- Beim Owner laufen alle Befehle ohne Rückfrage (`executeAllCommands`): Die
  Freigabe muss das Kit prüfen, nicht Cline.
- Fragt der Berater mit dem Werkzeug `ask_question`, kommt die Antwort als
  Ergebnis eines Werkzeugs, nicht als Nachricht.

Daraus der Bau, anders als der Entwurf in `BL-463`: Nicht Cline und kein Hook
fährt den Lauf, sondern der Vermittler des Beraters, der ohnehin jede Anfrage
sieht. Eine neue Frage an den Owner brauchte es nicht: Seine Worte nennen beide
Gänge, und das Briefing legt die Empfehlung als A (Regel des Owners: nur
fragen, was blockiert).

1. `stand` fragt über jeder Zeile für den Menschen wörtlich: „Soll ich den
   Befehl selbst im Terminal fahren? A: ja, und die Kaskade weiter bis zum
   Ende; ich halte nur an, wenn ich dich brauche. B: ja, nur diesen Lauf. C:
   nein, du fährst ihn selbst.“ Die Zeile bleibt die letzte der Ausgabe.
   Neu sind Zeilen im Closeout: der Abschluss des Architekten (Fragen
   anlegen, nach den Antworten das Doc) und die Buchung samt Commit des
   Ledgers.
2. Auf A, B oder „ja“ ruft der Berater `werkbank.py fahren`. Der Vermittler
   prüft die letzte Eingabe des Menschen (eine kurze Antwort; B gilt einen
   Lauf, A bis zum Ende der Kaskade), dass `stand` eine Zeile nennt und dass
   der Baum nichts trägt, was der Lauf nicht selbst schreibt; sonst Exit 3
   mit dem Grund. Ohne Vermittler mit S37 Exit 4: Dann fährt der Mensch.
3. Der Vermittler gibt die Sperre von LM Studio ab (das Modell bleibt
   geladen), fährt die Zeile in bash im Vordergrund seines Terminals und
   schreibt „Exit N“ wie von Hand. Strg+C dort hält nur den Lauf an und
   beendet die Freigabe; ein zweites beendet den Berater wie bisher.
4. Die nächste Anfrage des Beraters wartet bis zum Ende des Laufs (der Kopf
   geht gleich, alle 15 Sekunden ein Kommentar) und geht dann mit einem
   Hinweis des Kits weiter: Exit, Dauer, die letzten acht Einträge im
   Protokoll, der nächste Schritt laut `stand`, was die Freigabe noch
   erlaubt. Das ist das „Verlauf abklopfen“: ohne Modell, aus dem Protokoll.
5. Für `fahren` rechnet `stand` keine Beweise in Kopien
   (`WERKBANK_STAND_OHNE_BEWEIS`); mit eskalierten Funden bräuchte es sonst
   länger als die 30 Sekunden.

**Bewusst nicht:** ein Hook für die Freigabe, ein Fahrer außerhalb von Cline,
ein Start im Hintergrund oder in einem neuen Fenster, Windows (die Werkbank
kann dort noch kein pwsh, `Kit-BL-387`; die Zeilen des Closeouts für pwsh sind
blind geschrieben, `plans/windows-nachweis.md`).

**S37 gebaut** (`f595cfd`, 2026-12-15). Briefing (neuer Abschnitt „Selbst
fahren“), Howto („Der Berater fährt selbst“), `TEAM.md` und die Hilfe der
Werkbank nennen es. Ins Feld kommt S37 nach Kaskade 6, nach der Freigabe des
Owners und in einer Pause; danach muss der Berater einmal neu starten, damit
sein Vermittler das neue Kit lädt.

**Offen:** die erste Kaskade mit Cline im Feld. Im Kit geprüft ist es mit
einer Attrappe von LM Studio und von `lms`, dem Vermittler als eigenem Prozess
mit der echten Sperre, echten Anfragen über HTTP und einem echten Strg+C an die
Prozessgruppe, nicht mit Cline selbst.

**Nachgebessert** (`4b8cb49`, vor dem Nachweis): Die Freigabe zählt auch eine
Option, die mit „A.“ oder „A –“ beginnt (so kann sie aus `ask_question`
kommen); Briefing und Howto sagen, dass der Berater nach einer anderen
Nachricht des Menschen vor dem nächsten Lauf wieder fragt.

**Nachweis S37:** `test_bl463_s37_der_berater_faehrt.py` (44 Fälle, davon
der ganze Weg: der Vermittler als eigener Prozess, `werkbank.py fahren`, die
Sperre ist während des Laufs frei, das Modell bleibt geladen, der Hinweis
kommt an, Strg+C räumt auf). Gegenprobe: elf Stellen einzeln zurückgedreht
(die Freigabe, B für einen Lauf, der Baum, das Warten, der Hinweis, Strg+C
nur für den Lauf, die Sperre ohne Entladen, die Frage in `stand`, die Zeilen
des Closeouts, `stand` ohne Beweise, die Option mit „A.“), je wird der
passende Fall rot. Werkbank-Suite 2672 passed; Kit-Suite 2614 passed, rot
nur `test_bl173` (beide vor dem Commit). `kit-test.sh` grün in 1859 s am
Stand `4b8cb49`, Schritt 5d mit der Suite der Werkbank in der Installation
(2652 passed); die README-Zahlen gemessen (337 Dateien, 262 Testdateien,
3088 Fälle, unverändert: die neue Testdatei liegt nur mit `--lokal` in der
Installation).

**Nachgebessert vor dem Feld** (`07ff8ab`): In der Analyse der Kaskade nach
Kaskade 6 zeigte sich, dass Cline 4.1.28 jede Nachricht als `<user_input
mode="act">…</user_input>` schickt, nach einem Wechsel des Modus mit
`<mode_notice>` davor. Die Freigabe liest jetzt den Text im Rahmen; die Tests
schicken die Nachricht so, wie Cline es tut (S38, oben).

## S36 — Was Kaskade 6 zeigte (eingeplant am 2026-12-15)

Kaskade 6 lief in `Feld K` am 2026-12-14 von 21:38 bis 0:03 in einer Sitzung
des Beraters; der Owner schrieb ihm „Weiter nach Plan.“ und am Morgen danach
Claude dasselbe: „Weiter nach plan.“ Claude las den Verlauf, nur lesend. Der
Auftrag kam aus Skizze 2, der Plan hatte vier Stufen (S32 griff), die Sequenz
kam als eine Zeile (S33), nach dem Bau lief die volle Suite (S35, 64 passed),
Harry und Marv fanden sieben Funde, Frank behob fünf, zwei gingen über Axel
an den Menschen. Abschluss und Buchung liefen durch, `stand` sagte danach
„gebucht“ (S34). Es hakte an fünf Stellen:

1. Fünf Sekunden nach dem Start der Sequenz brach ein Strg+C den Bau ab;
   danach hielt dieselbe Zeile bei jedem Anlauf mit Exit 3 an: Der
   Konsistenz-Check meldete den Stub des lokalen Aufrufs als Kostenlücke, und
   vermerkt hätte ihn erst ein Start. Der Berater umging die Sequenz
   (`BL-469`).
2. Dazwischen legte der Mensch auf Vorschlag des Beraters eine Kit-Meldung an,
   nur mit Titel; sie lag uncommittet, und der Start hielt mit Exit 42 an
   (`BL-470`).
3. HM-8 verlangte eine dritte Abfrage, die der Auftrag mit Entscheid 3 („A“)
   ausschloss; der Berater empfahl, Axels Fix-Plan in einer Kaskade 7
   umzusetzen (`BL-471`).
4. Nach dem grünen Abschluss lief `abschluss` ein zweites Mal; das „exit 2“
   kostete den Berater sechs Minuten (`BL-472`).
5. Der erste Plan hielt nach 16 Minuten Modellzeit an, weil der Auftrag die
   Tests der Hilfe nicht nannte (`BL-473`).

Dazu, ohne Fix: Das Modell schrieb „Konfiguração“ in einen Fund und den Commit
seines Fixes, „Wagenrückhol-Zeichen“ für Carriage Return und „Helifsequenz“ im
Plan; das sind Belege für `BL-468`, sie stehen dort. Die Kit-Meldung blieb ein
Gerüst; ihr Inhalt steht jetzt in `BL-469`. Axels Akte AX-3 zu HM-7 nennt als
Ursache, Franks Änderungen hätten die Datei nie getroffen; die Übergabe, die
Axel las, zeigt aber zwei ältere Tests, die nach dem Fix rot waren, weil an
die Ausgabe eine gespeicherte Konfiguration angehängt war, und zweimal eine
Änderung außerhalb der erlaubten Funktionen. Woher die Konfiguration kam, ist
nicht geklärt (`bau` hat keine liegengebliebene Datei beiseitegelegt). Eine
Kaskade 7 für HM-7 fängt das im Plan ab (`Kit-BL-453`).

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn
Auffälligkeiten sind sofort ein Fix erarbeitet und das Feld updated, nach
meiner Freigabe.“ Claude baute S36 gleich und bat den Owner, dem Berater auf
seine Frage zu HM-7 und HM-8 erst nach dem Update zu antworten.

| Welle | Was | Größe |
|---|---|---|
| S36 | Nach einem Strg+C im lokalen Bau fährt derselbe Befehl der Sequenz weiter (bash, pwsh blind); `stand` nennt liegengebliebene Dateien vor dem Lauf und lässt eskalierte Funde gegen die Entscheide im Auftrag lesen; ein zweiter Abschluss steht im Protokoll; das Briefing sagt, wie der Berater die Tests einer geänderten Ausgabe findet (`BL-469` bis `BL-473`) | M |

**S36 gebaut** (`6539017`, 2026-12-15). In `team_wiederanlauf_pruefen`
(und dem pwsh-Zwilling) ist ein Stub, dessen Aufruf lokal lief, keine
Kostenlücke; `vollautomatik --pruefen` gibt dafür 0 statt 3, und die Kette der
Sequenz läuft weiter. Die Installation zählt jetzt 337 Dateien, 262
Testdateien und 3088 Fälle. Ins Feld kommt S36 nach der Freigabe des Owners
in einer Pause.

**Nachweis S36:** drei Fälle je Bahn in `test_bl469_s36_abbruch_lokal.py`
(auf bash gegen den alten Stand zwei von drei rot; der Fall mit einem Stub
aus der Agenten-CLI hält das alte Verhalten fest) und
`test_bl470_bl473_s36_was_kaskade6_zeigte.py` (fünf Fälle). Gegenprobe:
fünf Stellen einzeln zurückgedreht (der Hinweis auf liegengebliebene
Dateien, der Hinweis zu eskalierten Funden, der Eintrag ins Protokoll, die
zwei Sätze des Briefings), je wird der passende Fall rot. Werkbank-Suite
2628 passed; Kit-Suite 2614 passed, rot nur `test_bl173` (beide vor dem
Commit). `kit-test.sh` grün in 1891 s am Stand `422c4d0`, Schritt 5d mit der
Suite der Werkbank in der Installation (2609 passed); die README-Zahlen
gemessen (337 Dateien, 262 Testdateien, 3088 Fälle). Der Owner gab das
Update vorab frei: „ja“.

**Im Feld:** S36 kam um 11:02 (`10f3c03`) nach `Feld K`, Selbsttest grün
(2060 und 2609 passed). `stand` nennt dort zu HM-7 und HM-8 den Hinweis aus
`BL-471`; die Frage des Beraters zu beiden Funden beantwortet der Owner erst
danach, mit „Weiter mit K6.“.

## S35 — Was Kaskade 5 zeigte (eingeplant am 2026-12-14)

Nach Kaskade 5 schrieb der Owner: „Bitte den neuesten Verlauf untersuchen.“
Kaskade 5 lief in `Feld K` von 19:37 bis 20:14 in einer Sitzung des Beraters
durch. Er committete zuerst die Buchung von Kaskade 4, ohne neu zu buchen
(S34), nahm zwei Ideen des Owners als Skizze 2 und 3 in die Roadmap, schrieb
den Auftrag aus dem Rest von Skizze 1 und gab Plan und Aushärtung als eine
Zeile (S33). Der Plan hatte eine Stufe: Der Rest der Skizze war klein, und der
Schnitt erlaubt mehrere Stufen an einer Datei; die Probe für 3 bis 5 Stufen
ist die nächste Skizze. Die Sequenz kam als eine Zeile und endete mit Exit 46,
der Abschluss lief, die Kosten wurden in einem Befehl gebucht und committet
(S32). Vier Kleinigkeiten:

1. Nach dem Bau über die Werkbank fuhr niemand die volle Suite; `fakten`
   fand kein Log, und der Berater fuhr sie selbst (`BL-464`).
2. Nach jedem Befehlsblock sagte der Berater „Danach starte mich wieder“;
   seit S28 tut das die nächste Nachricht (`BL-465`).
3. Er schrieb „Ich habe ihn committet“, der Auftrag lag aber offen; die
   Zeile für den Plan gab er ohne `stand` davor (`BL-466`).
4. Auf Exit 46 am Ende der Sequenz suchte er anderthalb Minuten nach einem
   Fehler, obwohl `stand` den Schritt nannte (`BL-467`).

Es galt die Regel des Owners: „In Zukunft wird bei Analysen wenn
Auffälligkeiten sind sofort ein Fix erarbeitet und das Feld updated, nach
meiner Freigabe.“ Claude legte den Befund vor und baute S35 gleich.

| Welle | Was | Größe |
|---|---|---|
| S35 | Die Vollautomatik fährt die volle Suite am Ende der Bauphase auch, wenn die Werkbank gebaut hat (bash, pwsh blind); das Briefing: kein Neustart von Hand, die Zeile frisch aus `stand`, „committet“ erst nach `git`, Exit 46 am Ende der Sequenz als normaler Gang (`BL-464` bis `BL-467`) | S |

**S35 gebaut** (`ad75e2d`, 2026-12-14). In `voller_smoke_am_phasenende`
(und `Voller-Smoke-Am-Phasenende`) gibt es einen dritten Grund: Bauphase und
Ralph über ein Programm. Rot setzt die Suite das Gate wie bisher (Exit 44);
die Tabelle der Exit-Zahlen im Howto folgt dem Kopf von `architekt.sh` und
nennt 44 darum nicht, das erklärt der Berater. Die drei neuen Fälle stehen in
der Datei von `BL-232`; die Installation zählt jetzt 3082 Fälle. Ins Feld
kommt S35 nach der Freigabe des Owners in einer Pause.

**Nachweis S35:** drei Fälle in `test_bl232_verifikation_waechst_mit.py`
(bash rot und grün mit Log, der pwsh-Zwilling für Windows) und
`test_bl464_bl467_s35_was_kaskade5_zeigte.py` (zwei Fälle). Gegenprobe:
sieben Stellen einzeln zurückgedreht (der Zweig in bash, im Verhalten und im
Text, der Zweig in pwsh, die vier Sätze des Briefings), je wird der passende
Fall rot. Werkbank-Suite 2623 passed; Kit-Suite 2611 passed, rot nur
`test_bl173` (beide vor dem Commit). `kit-test.sh` grün in 1883 s am
Stand `a781f8d`, Schritt 5d mit der Suite der Werkbank in der Installation
(2605 passed); die README-Zahlen gemessen (336 Dateien,
261 Testdateien, 3082 Fälle).

**Im Feld:** S35 kam um 21:33 (`c09285b`) nach `Feld K`, Selbsttest grün
(2057 und 2605 passed).

**Das Howto nachgezogen** (2026-12-14). Der Owner fragte danach: „Howto
Zettel aktuell?“ Es stand auf S33. Nachgezogen: die Kopfzeile auf S35; den
Auftrag committet der Berater selbst; Doc und Fragen des Abschlusses
committet er; das Buchen der Kosten ist ein eigener Schritt 6, eine Zeile
samt Commit des Ledgers (S32); Exit 46 am Ende des Baus ist der normale
Gang (S35), und Exit 44 steht unter „Wenn etwas hakt“. Die Tabelle der
Exit-Zahlen folgt weiter dem Kopf von `architekt.sh`.

**Die README nachgezogen** (2026-12-14). Der Owner: „Du darfst jetzt hier
im Teamkit die README.md analysieren und updaten, die wirkt veraltet.“
Veraltet waren vor allem der Kopf und der Schnellstart: das Abzeichen
„Lokale Modelle in Entwicklung“, die Geschichte der Versionsmarke 2.13.1 und
eine Chronik aller Wellen Satz für Satz; „Modelle“ und „Grenzen“ nannten
lokal noch ein Ziel. Neu: ein Abschnitt „Zwei Wege“ (Claude Code oder ganz
lokal), der Schnellstart mit `--lokal`, die Wellen als Tabelle in vier
Gruppen, das Howto und die Übergabe in der Tabelle der Doku, unter Betrieb
Exit 46 und 47 und die Befehle des local kit; das Abzeichen grün, „im Feld
gelaufen“ (`Feld H`, `Feld J`). Die README nennt `Feld K` weiter nicht.

**Gewünscht danach** (2026-12-14): Der Owner schrieb „Ins Backlog: Nicht nur Programmiersprachen Hilfe, sondern auch z.B. Deutsch in unserem Fall, sollte ins Feldprojekt für das Modell zum lernen oder nachschlagen, nicht alle lokalen Modelle sind gut in Deutsch oder anderen Sprachen als Englisch.“
Notiert als `BL-468` im Backlog, mit einem Entwurf: ein Ordner
`wissen/deutsch/` neben den Karten für Bash und Python (Umlaute, Komma,
Satzbau, Ton, die Fachwörter des Kits, typische Fehler), nachgeschlagen vom
Berater, vielleicht eine Grundkarte für Plan und Abschluss; `wissen.py`
müsste Karten ohne Code tragen; vor einem Bau eine Probe mit dem lokalen
Modell, Texte mit und ohne Karten. Gebaut ist nichts.

## S34 — Eine schon gebuchte Kaskade (eingeplant am 2026-12-14)

Nach dem Update auf S33 sah Claude im Feld nach, nur lesend: `stand` nannte
für Kaskade 4 im Schritt 4 das Buchen der Kosten, obwohl die Buchung schon
uncommittet in `.budget-ledger` lag; gebucht war sie vor S32, das den Commit
im selben Befehl nennt. An einer Kopie von `Feld K` endete eine zweite
Buchung mit Exit 1 („Es wird NICHTS geschrieben“) und schlug `--addieren`
oder `--ersetzen` vor. Doppelt gebucht wird also nichts, aber der Berater
hätte zu Beginn von Kaskade 5 eine Runde mehr gebraucht und womöglich
`--ersetzen` gegeben. Die Regel des Owners für Auffälligkeiten: „In Zukunft
wird bei Analysen wenn Auffälligkeiten sind sofort ein Fix erarbeitet und das
Feld updated, nach meiner Freigabe.“ Auf die Frage, S34 nach dem grünen
Nachweis einzuspielen, sobald im Feld Pause ist, schrieb er: „ja“.

| Welle | Was | Größe |
|---|---|---|
| S34 | `stand` erkennt eine schon gebuchte Kaskade (eine Zeile `roles` oder `ralph` im Ledger, wie „bereits gebucht“ in `kosten.py`) und nennt im Schritt 4 nur noch den Commit; das Briefing ebenso (`BL-462`) | S |

**S34 gebaut** (`bc56438`, 2026-12-14). `kosten_gebucht` liest den Ledger; die
Zeilen des Architekten zählen nicht, sie rechnen keine Rohlogs ab.
`naechster_schritt` nimmt `gebucht` als neues Schlüsselwort, ein Aufruf mit
den alten zehn Argumenten gibt den alten Satz. An der Kopie von `Feld K`
nennt `stand` jetzt: „Die Kosten von Kaskade 4 sind gebucht, nicht noch
einmal buchen … Doc, Fragen und .budget-ledger committen“.

**Nachweis S34:** `test_bl462_s34_schon_gebucht.py` (vier Fälle).
Gegenprobe: vier Stellen einzeln zurückgedreht (der Zweig im Schritt 4, die
Rollen im Ledger, die Übergabe in `stand`, das Briefing), je wird der
passende Fall rot. Werkbank-Suite 2621 passed; Kit-Suite 2609 passed, rot
nur `test_bl173` (beide vor dem Commit). `kit-test.sh` grün in 1873 s
am Stand `099db81`, Schritt 5d mit der Suite der Werkbank in der Installation
(2605 passed); die README-Zahlen gemessen (336 Dateien,
261 Testdateien, 3079 Fälle).

**Im Feld:** S33 kam um 18:15 (`3353509`), S34 um 19:13 (`fa2425a`) nach
`Feld K`, je mit grünem Selbsttest; `stand` sagt dort für Kaskade 4 jetzt
„gebucht, nur committen“.

**Gewünscht danach, nicht jetzt** (2026-12-14): Der Owner schrieb „Ich möchte jetzt eine Option über die Hook oder wie auch immer, in der der Consultant die Option bei meiner Freigabe erhält, im Terminal die Befehle selbständig auszuführen, das Terminalerlebnis für den Nutzer soll wie vorher gleich bleiben!“ Gleich danach: „Außerdem soll er den Verlauf abklopfen und am Ende jeweils den Exit Code auswerten, verarbeiten, weiterverfahren, jeweils mit Haltepunkt oder auch ganz ohne, bis die Kaskade jeweils durch ist.“ Und: „Das ganze soll in den Backlog, nicht jetzt entwickeln, ich arbeite erstmal so mit K5 und evtl noch K6.“
Notiert als `BL-463` im Backlog, mit dem Entwurf, den Claude bis dahin gelesen
hatte (`werkbank.py fahren` übergibt die Zeile von `stand` dem Vermittler, der
beendet sich und tippt sie in seinen tmux-Bereich; die Freigabe je Lauf,
festgehalten über einen Hook; zum Durchfahren ohne Haltepunkt ein Fahrer
außerhalb von Cline). Gebaut ist nichts. Gebaut wurde es am 2026-12-15 als
Welle S37, anders als im Entwurf (unten, „S37 — Der Berater fährt auf
Freigabe“).

## S33 — Weniger Runden je Kaskade (eingeplant am 2026-12-14)

Während der Nachweis von S32 lief, schrieb der Owner: „Du darfst in der
Wartezeit das Feldprojekt analysieren und weitere Verbesserungen
vorbereiten.“ Kaskade 3 und 4 in `Feld K` zeigten zwei Stellen, an denen eine
Kaskade mehr Runden braucht als nötig:

1. Die Sequenz kam als Block zum Menschen. Der Berater gab sie aus
   `sequenz.md` weiter, der Mensch kopierte sie ins Terminal. In Kaskade 3
   fehlten einmal die zwei Zeilen, die die Zeiger setzen (`BL-454`, seither
   sagt das Briefing „wörtlich und ganz“), und einmal steckte das Terminal
   nach einem mitkopierten Zaun aus Backticks in einer zweiten Shell. Den Exit
   der Kette sah niemand: Zuletzt lief `entladen`, dessen Exit 0 etwa die 46
   des Abschlusses verdeckte. Nach einem Halt galt nur Schritt 2 der Sequenz,
   denn Schritt 1 setzte `.ralph-state` auf 1.
2. Plan und Aushärtung waren zwei Runden: Nach `plan` las der Berater den
   Plan gegen, dann fuhr der Mensch `aushaertung` und kam für den Commit noch
   einmal zum Berater.

Zur Wahl standen A (Empfehlung): beides bauen, B: nur die Sequenz als ein
Befehl, C: so lassen; gefragt war dazu das Update von S32. Der Owner: „Ja, in
der Reihenfolge. S33 danach ohne weiteres einspielen, ich lasse das
Feldprojekt solange ruhen.“ Gebaut wie empfohlen (A), nach dem Update von S32
(16:55, `998a530` in `Feld K`, Selbsttest grün).

| Welle | Was | Größe |
|---|---|---|
| S33 | `aushaertung` schreibt neben `sequenz.md` ihr Skript (`sequenz.sh`, blind `sequenz.ps1`); `stand` nennt den einen Befehl in einer eigenen Zeile („Befehl für den Menschen, wörtlich:“), im Schritt 2 für Plan und Aushärtung, im Schritt 3 für die Sequenz; das Briefing und das Howto sagen es (`BL-460`, `BL-461`) | M |

**S33 gebaut** (`a978dc5`, 2026-12-14). Das Skript wechselt in die Wurzel des
Repos, setzt `.ralph-plan` und `.ralph-state` nur, wenn `.ralph-plan` noch
nicht diesen Plan nennt, und fährt dann die Kette wie bisher. Ihr Exit ist der
des Skripts; `entladen` läuft danach immer, auch nach Strg+C: Ein `trap` auf
INT hält das Skript am Leben, die Kette bricht ab wie bisher. Der Befehl ist
`env -u OPENROUTER_API_KEY bash <planstamm>/sequenz.sh; echo "Exit $?"`;
`sequenz.md` nennt ihn vorn und zeigt die Schritte weiter als Block. Die Zone
der Aushärtung (`programmstufe.py`) lässt das Skript zu, `verwerfen` räumt es
mit weg. `stand` nennt im Schritt 2 `architekt plan <auftrag> && architekt
aushaertung <plan>` als eine Zeile, und danach liest der Berater Plan und
Sequenz gegen den Auftrag und committet alles samt Ledger. Ein Plan von vor
S33 hat kein Skript; für ihn bleibt alles wie bisher. Ein alter Test hielt
fest, dass `aushaertung` nur `sequenz.md` schreibt: Er nennt jetzt das Skript
mit. Der Wächter der Windows-Liste suchte eine genannte Testdatei nur unter
`geteilt/tests`; die Liste nennt jetzt einen Fall der Werkbank, darum sucht er
auch unter `geteilt/werkbank/tests` (ein erfundener Name bleibt rot).

**Nachweis S33:** `test_bl460_bl461_s33_ein_befehl.py` (15 Fälle). Die
Fälle mit bash fahren das Skript gegen Attrappen der Vollautomatik, des
Architekten und der Werkbank, aus einem Unterordner, mit Exit 46, 1 und 3 der
Kette und mit Strg+C an die ganze Prozessgruppe. Gegenprobe: acht Stellen
einzeln zurückgedreht (das Skript schreiben, Zeiger nur für eine neue
Kaskade, der `trap`, der Exit der Kette, die Zone, `verwerfen`, die Zeile in
`stand`, das Briefing), je wird der passende Fall rot. shellcheck ab der Stufe
info ohne Befund; ein `$` im Fokus bleibt Text (SC2016 im Skript begründet
abgeschaltet). Der erste `kit-test.sh` (am Stand `cb44618`) hielt in
Schritt 4 an: `TEAM.md` nannte `sequenz.sh` und `sequenz.ps1` ohne Ordner,
und der Wächter von `BL-139` prüft in einer Installation jeden Namen eines
Skripts im Regeltext; in der Kit-Suite überspringt er sich. Behoben in
`1f29f08` (`<planstamm>/` davor), vorab an zwei frischen Installationen
geprüft. Werkbank-Suite 2617 passed; Kit-Suite 2609 passed, rot nur
`test_bl173` (beide vor dem Commit; die Kit-Suite nach dem Fix des Wächters
noch einmal ganz). `kit-test.sh` grün in 1879 s am
Stand `1f29f08`, Schritt 5d mit der Suite der Werkbank in der Installation
(2602 passed); die README-Zahlen gemessen (336 Dateien,
261 Testdateien, 3079 Fälle).

## S32 — Was der Abschluss von Kaskade 3 zeigte (eingeplant am 2026-12-13)

Nach dem Abschluss schrieb der Owner: „K3 ist abgeschlossen, Analyse und Vorschläge bitte.“ Kaskade 3 lief nach dem
Update auf S29 von 21:59 bis 22:47 durch, alles lokal: Der Berater startete
fünfmal von selbst (S28), keine Nachricht kam doppelt; `verwerfen` räumte den
committeten Plan, der Testschreiber passte den alten Test an, bau baute Stufe 1
im ersten Versuch (S29), und der Berater gab die Sequenz wörtlich weiter. Harry
fand einen Fund, Frank behob ihn. Drei Stolpersteine blieben:

1. Der erste Plan endete am Fokus mit Exit 6 (Ordner vor der Naht), und der
   Berater ergänzte den Auftrag um eine Regel für die Form: S31.
2. Der Fund HM-5 war ein Fehler des Plans, kein Fehler des Produkts. Beim
   Schließen griff der Berater erst zu `werkbank.py doppel HM-5 --setzen`
   (Exit 1, kein Doppel), dann zu `beutebuch.py set`.
3. Nach dem Buchen der Kosten (`team-status --rollen-abschluss`) lag
   `.budget-ledger` uncommittet; beim nächsten Start holt der Berater es nach,
   ein unnötiger Schritt.

Zur Wahl standen „A (Empfehlung): Sobald der Nachweis von S31 grün ist (gegen 23:15), spiele ich S30 („einstellen“)
und S31 in dein Projekt ein … S32 baue ich morgen“ und „B: Alles erst morgen
zusammen.“ Der Owner: „A“.

| Welle | Was | Größe |
|---|---|---|
| S32 | Das Briefing: Ein Fehler des Plans oder des Kits kommt nicht ins Beutebuch (der Plan wird verworfen, ein Fehler des Kits geht mit `./kit-melden.sh` ans Kit); einen Status setzt der Berater nach dem Wort des Menschen mit `beutebuch.py set`, `doppel --setzen` nur, wo `stand` es vorschlägt. `stand` nennt im Schritt 4 das Buchen der Kosten samt Commit des Ledgers in einem Befehl | S |

Am Tag danach, während Kaskade 4 lief, fragte der Owner: „Läuft, aber eine Frage. Er baut jetzt zum wiederholten male nur einen sehr kleinen Ralph Lauf. Wurde das mit SRP zu wörtlich genommen oder ist es Zufall? Eine Kaskade soll ja i.d.R. aus etwa 3 bis 5 Ralph Läufen bestehen mit anschließenden Red Team und Fixing Läufen.“ Kein Zufall: Kaskade 1
hatte 6 Stufen, Kaskade 2 zwei (eine entfiel), Kaskade 3 und 4 je eine. Die
Regel „Eine Kaskade, eine Verantwortung“ (S7e, seine Worte vom 2026-12-08:
„Projektschritte möglichst granular zu gestalten. SRP Prinzip.“) nannte keine
Größe; der Berater schnitt jede Idee in die kleinste prüfbare Fähigkeit, und
der Planer macht je Stufe eine Datei, in einem Produkt aus einem Skript also
eine Stufe. Zur Wahl stand „A (Empfehlung): Ich nehme es in S32 auf“ mit 3
bis 5 Stufen in Briefing und Planer, oder B: so granular wie jetzt. Der Owner:
„A jetzt entwickeln und sofort updaten sobald meine Freigabe erteilt wurde.“

**S32 gebaut** (`5a4f4bb`, 2026-12-14). Die Größe steht jetzt neben der
Verantwortung: im Briefing des Beraters, in der Vorlage der `AGENTS.md`, in den
Kaskaden-Planungsregeln der `CLAUDE.md`-Vorlage und im Briefing des Architekten,
je in einem Satz; der Schnitt des Planers (Python und Bash) schneidet so fein,
wie der Auftrag es hergibt, meist 3 bis 5 Stufen, eine einzige nur für eine
kleine Änderung. Die `AGENTS.md` eines Projekts legt der Installer nur an,
wenn sie fehlt: In `Feld K` bleibt ihr alter Satz, das Briefing gilt. Ein
Test aus S27 hielt Wortlaut fest (der Punkt nach der Domäne in Schritt 4):
Der alte Satz blieb, der neue steht dahinter.

**Nachweis S32:** `test_bl457_bl459_s32_was_der_abschluss_von_k3_zeigte.py`
(vier Fälle). Gegenprobe: fünf Stellen einzeln zurückgedreht (Schnitt in
Python und Bash, Ledger in Schritt 4, Größe und Fund im Briefing), je wird der
passende Fall rot. Nach den Suiten kam eine Zeile in den Schnitt dazu: Eine
Testdatei ist nie eine Stufe (im ersten Schnitt von Kaskade 4 schlug das Modell
eine vor), gezielt geprüft. Werkbank-Suite 2602 passed; Kit-Suite 2609 passed,
rot nur `test_bl173` (beide vor dem Commit). `kit-test.sh` grün in 1874 s am
Stand `6a98c53`, Schritt 5d mit der Suite der Werkbank in der Installation
(2588 passed); die README-Zahlen gemessen (336 Dateien, 261 Testdateien, 3079
Fälle).

**Kaskade 4 in `Feld K`** (vor S32, 2026-12-14): Auftrag 08:50, Plan 6 min mit
zwei angepassten alten Tests (aus Kaskade 1 und 3), Bau 13:23 in 8 s, Harry und
Marv ohne Fund, Abschluss 13:31; fünf Nachrichten, keine doppelt. Wieder eine
Stufe, wieder ein uncommitteter Ledger nach dem Buchen: beides nimmt S32.


## S31 — Was der Plan nach S29 zeigte (eingeplant am 2026-12-13)

Nach dem Update auf S29 führte der Owner Kaskade 3 in `Feld K` weiter (sein
Terminal frisch: „Jetzt ist tmux frisch“). `verwerfen` räumte den committeten
Plan in einem Commit (`BL-452`), und im zweiten Plan passte der Testschreiber
den alten Test aus Kaskade 1 im ersten Versuch an (`bestand-1`, 45 s,
`BL-453`); der Plan trägt `bestand: tests/test_k1_stufe3.py`. Der erste Plan
endete aber nach drei Versuchen am Fokus mit Exit 6: Das Modell schrieb die
Naht jedes Mal mit dem Ordner davor (`naht: src/<datei>.sh.<funktion>: …`),
der Leser verlangt `<modul>.<funktion>`. Der Berater ergänzte daraufhin den
Auftrag um die Form der Naht, und der zweite Lauf ging durch.

| Welle | Was | Größe |
|---|---|---|
| S31 | `fokus_lesen` nimmt vor einer Naht den Ordner einer Datei aus dem Schnitt weg, wie seit S14a die Endung; das Briefing: Regeln für die Form des Plans gehören nicht in den Auftrag (`BL-456`) | S |

**S31 gebaut** (`0185a43`, 2026-12-13). Ins Feld kommt S31 mit S30 in der
nächsten Pause; die laufende Kaskade 3 braucht es nicht mehr.

**Nachweis S31:** `test_bl456_s31_naht_ohne_ordner.py` (zwei Fälle).
Gegenprobe: `_ohne_ordner` aus `fokus_lesen` genommen, der erste Fall wird rot.
Werkbank-Suite 2598 passed; Kit-Suite 2609 passed, rot nur `test_bl173` (beide
vor dem Commit). `kit-test.sh` grün in 1870 s am Stand `a94bc9c`, Schritt 5d
mit der Suite der Werkbank in der Installation (2587 passed); die
README-Zahlen gemessen (336 Dateien, 261 Testdateien, 3079
Fälle).

**Im Feld gesehen (S29):** Nach dem zweiten Plan baute bau Stufe 1 der Kaskade
3 um 22:29 in 11 s im ersten Versuch. Ihr Commit trägt drei Dateien: die
geänderte Datei, den Abnahmetest und die angepasste Fassung des alten Tests.
Aus dem Vergleich mit dem ganzen alten Text wurde einer auf die Rolle und den
Anfang, der vor und nach der Stufe gilt. Danach liefen Harry, Frank (ein Fund,
behoben) und Marv; der Abschluss lief, als dieser Nachweis endete.

## S30 — Die Werkbank einstellen (eingeplant am 2026-12-13)

Mitten in Kaskade 3 in `Feld K`, vor dem Wunsch, der S28 wurde, schrieb der
Owner: „Ich brauche noch ein Feature, per Befehl die Werkbank zu konfigurieren, jederzeit, oder die Credentials wie URI, Key, Modell usw passen sich automatisch an derer in Cline an.“

Nachgesehen: Die Werkbank nimmt die Adresse aus `WERKBANK_URL` (Vorgabe
`http://127.0.0.1:1234`), die Modelle und ihre Fenster stehen fest im Code
(`modellwahl.py`, `lmsteuerung.FENSTER`), einen Schlüssel für den lokalen
Server kennt sie nicht, und sie lädt über `lms`. Cline zeigt auf den
Vermittler (`http://127.0.0.1:1235/v1`), nicht auf das Modell: Adresse und
Schlüssel des Modells kennt nur die Werkbank, aus Cline kämen nur Modell und
Fenster. Still umstellen soll sich nichts („Kein Weg wechselt von selbst“),
und OpenRouter bleibt, wie es ist („Cloud soll nur bei meiner expliziten
Anweisung dran kommen, ich mag es so wie es derzeit ist.“). Darum der erste
Weg, den der Owner nannte: ein Befehl. Die Übernahme aus Cline nur auf
Befehl, nie von selbst.

| Welle | Was | Größe |
|---|---|---|
| S30 | `werkbank.py einstellen` zeigt, was die Werkbank auf diesem Rechner nimmt: Hoster, Adresse, Modell und Turbo samt Fenster, und ob ein Schlüssel gesetzt ist (nie den Schlüssel selbst); mit `name=wert` ändert er es, jederzeit, in `~/.werkbank`, nie im Repo. Jede Rolle und der Berater nehmen es, `WERKBANK_URL` geht vor. `--aus-cline` übernimmt Modell und Fenster aus Clines Einstellungen. Mit vLLM als Hoster lädt die Werkbank nichts selbst | M |

**S30 gebaut** (`c270ac3`, 2026-12-13). Die Werte liest die Werkbank einmal je
Aufruf, beim Import von `modellwahl` und `lmsteuerung`; so bleiben die Namen
`MODELL_GROSS` und `FENSTER`, die über achtzig Tests und jede Rolle nutzen.
Die Grenzen einer Notiz rechnen sich aus dem Fenster (die Vorgabe bleibt 36000
und 64000). Ohne eigenen Turbo ist der Turbo das Modell. Mit LM Studio liegt
die Adresse auf diesem Rechner, denn `lms` steuert nur das LM Studio hier; ein
Server anderswo heißt `hoster=vllm`. Der Vermittler des Beraters setzt das
Modell der Werkbank in jede Anfrage, was Cline auch schickt; weicht Clines
Model ID ab, warnt `einstellen` in einer Zeile. Die Tests lesen nie die
Einstellungen der Maschine: Beide conftests setzen `WERKBANK_EINSTELLUNGEN` vor
jedem Import. Offen: eine Probe mit einem echten vLLM (die Karte, vorher
Bescheid) und mit einem Schlüssel an LM Studio.

**Nachweis S30:** `test_bl455_s30_einstellen.py` (19 Fälle: `einstellen` als
Prozess mit eigener Datei, die Werte in einem neuen Prozess in jeder Rolle, der
Schlüssel im Kopf jeder Anfrage und beim Vermittler, vLLM ohne `lms`, eine
Datei, die nicht passt, und `--aus-cline`). Entworfen in einer Kopie, solange
der Nachweis von S28 lief, dort grün, dann ins Kit. Ein älterer Test prüft den
Kommentar zu den Plätzen in `modellwahl.py` wörtlich: Die Zeile blieb, der
Hinweis auf S30 steht darunter. Werkbank-Suite 2595 passed, rot nur dieser
Test, danach mit ihm gezielt grün; Kit-Suite 2609 passed, rot nur `test_bl173`
(beide vor dem Commit).
`kit-test.sh` grün in 1861 s am Stand `f78d97e`, Schritt 5d mit der Suite
der Werkbank in der Installation (2585 passed); die README-Zahlen
gemessen (336 Dateien, 261 Testdateien, 3079 Fälle).


## S28 — Cline startet den Berater im Terminal (eingeplant am 2026-12-13)

Mitten in Kaskade 3 in `Feld K` schrieb der Owner: „Ich brauche doch einen automatischen Consultant Start über Cline Hook, es ist nervig ohne.“ Gleich
darauf: „Wie besprochen soll das Terminal Erlebnis das gleiche bleiben wie per Hand.“ Besprochen war in S26 der Weg A: Fehlt der Berater,
startet der Hook ihn in seinem tmux. Sein Terminal in VSCodium läuft in tmux,
und der Berater lief dort im Ordner des Projekts, von Hand gestartet.

| Welle | Was | Größe |
|---|---|---|
| S28 | `geteilt/werkbank/cline_hook.py`: Lauscht auf 127.0.0.1:1235 niemand, sucht der Hook in tmux einen freien Bereich des Projekts, tippt dort `python3 team/werkbank/werkbank.py consultant` und Enter, wie von Hand, und wartet höchstens 25 Sekunden, bis der Berater lauscht. Ohne tmux oder ohne freien Bereich hält Cline an wie in S26. Das Howto sagt es in Regel 2 und in Schritt 5 (`BL-451`) | S |

**S28 gebaut** (`dc815fa`, 2026-12-13). Nachgelesen in Cline 4.1.28: Die Daten
des Ereignisses tragen `workspaceRoots`, der Hook läuft mit der Umgebung von
VSCodium, und nach 30 Sekunden beendet Cline ihn. Darum startet der Hook den
Berater nicht als sein Kind, sondern tippt in die Shell des Menschen: Der
Berater ist dann ihr Kind, wie von Hand. Frei heißt: Die Sitzung hängt an
einem Bildschirm, das Fenster ist ihr aktives, der Bereich steht im Ordner des
Projekts (zwei Ebenen über dem Hook, dort liegt `team/werkbank/werkbank.py`),
die Shell hat kein Programm im Vordergrund und kein Kind, und der Bereich ist
nicht im Kopiermodus; der aktive zuerst. Laut Protokoll des Felds lädt das
Modell in rund 2,6 Sekunden; der Berater lauscht also weit vor der Frist.
Läuft der Befehl nach 25 Sekunden noch, geht die Nachricht trotzdem weiter.
Geht er gleich wieder aus, etwa weil ein Lauf die Sperre von LM Studio hält,
steht der Grund im Terminal, und Cline hält an. Feuern zwei Hooks zugleich,
wartet der zweite an einer Sperre und tippt nicht. Am echten Terminal des
Owners ist der Hook noch nicht gesehen: Dorthin kommt er mit dem Update, und
das braucht eine Pause.

**Nachweis S28:** `test_bl451_s28_berater_startet.py` (18 Fälle, zwei davon
mit einem eigenen tmux-Server und einem Client an einem pty, nie mit dem tmux
der Maschine). Gegenprobe: 13 Stellen einzeln zurückgedreht, je wird der
passende Fall rot. Werkbank-Suite 2565 passed, 13 skipped; Kit-Suite rot nur
`test_bl173` (beide vor dem Commit; die zweite Zahl des Archivs im README war
zuerst nicht nachgezogen, die Suite fand es). `kit-test.sh` grün in 1857 s am
Stand `853cd60`, Schritt 5d mit der Suite der Werkbank in der Installation
(2556 passed); die README-Zahlen gemessen (336 Dateien, 261
Testdateien, 3079 Fälle).

**Update in `Feld K`** (`a5c27ef`, 20:07, mit dem Wort des Owners: „Okay, nach den Suiten fährst du selbständig das Update, du darfst nebenbei das Feldprojekt und den Versuch K3 analysieren und handeln.“): neun Pfade, Selbsttest grün. Ein Blick ohne Tippen
zeigte: Der Bereich des Projekts in tmux war nicht frei. Seit 19:32 lief dort
eine Shell in der Shell, in einer Ersetzung mit Backticks, die wohl ein
eingefügter Codeblock samt seinen Zeilen mit drei Backticks gestartet hatte;
ihre Ausgabe ging in eine Röhre statt ins Terminal. Der Hook tippte zu Recht
nicht hinein. Den Bereich neu zu starten verbot die Sicherheitsregel von
Claude Code; der Owner bekam die Schritte (Strg+B, x, y, dann `tmux`). Das
Howto nennt den Fall seit S29 unter „Wenn etwas hakt“.

## S27 — Was Kaskade 2 zeigte (eingeplant am 2026-12-13)

Auf Claudes Frage nach einer Pause für das Update auf S26 schrieb der Owner:
„Ja, alles einspielen und analysieren, es läuft kein Modell.“ Kaskade 2 in `Feld K` lief von 14:42 bis 16:27 durch, in einer
Sitzung des Beraters. Mit S25 genügte „Weiter mit K2.“: `stand` nannte den
roten Plan und die Testdatei, der Berater fuhr `werkbank.py verwerfen`, nahm
die Datei aus dem Auftrag und committete, in unter einer Minute; der Plan lief
danach in 9 Minuten grün durch, mit dem Ende des Laufs im Protokoll. Gebaut
war Stufe 1 in einem Versuch.

Unnötig stolperte die Kaskade an vier Stellen: Die Startprüfung der Sequenz
hielt am uncommitteten Ledger (Exit 3, `BL-447`); Stufe 2 war nach Stufe 1
schon erfüllt, und erst bau merkte es (`BL-448`); `stand` riet danach „weiter
ab Stufe 2“, und der Berater fuhr die Sequenz ein zweites Mal (zweimal Exit
47, `BL-449`); für die Buchung riet er die Domäne (`BL-450`). Um 16:05 schrieb
der Owner zudem, als der Berater aus war, und Cline zeigte nur „Cannot connect
to API: connect ECONNREFUSED 127.0.0.1:1235“: der Fall von S26, das erst um
16:39 ins Feld kam.

| Welle | Was | Größe |
|---|---|---|
| S27 | `plan` lässt nach der Selbstprüfung die Tests jeder Stufe gegen die Vorlagen davor laufen: Eine letzte Stufe ohne Neues entfällt, ihre Tests wandern zur Stufe davor; Stufe 1 ohne Neues heißt Exit 7 (`BL-448`). `stand` nennt eine Ablehnung „ohne Änderung grün“ und vor dem Closeout den Closeout statt eines neuen Laufs (`BL-449`), den uncommitteten Ledger (`BL-447`) und die Domäne (`BL-450`); das Briefing sagt alle drei | M |

**S27 gebaut** (`0b65aa4`, 2026-12-13). Gefunden beim Bau, an einer Kopie des
Felds nach Kaskade 2: Die Ablehnung von Stufe 2 steht dort noch im Protokoll,
und der erste Entwurf riet darum nach dem fertigen Abschluss noch einmal zum
Closeout. Sie zählt jetzt nur vor dem Closeout (ein eigener Fall). An der
Kopie nennt Schritt 4 jetzt „team-status --rollen-abschluss 2 produkt“. Das
Update in `Feld K` kommt nach dem Nachweis, mit dem Wort des Owners.

**Nachweis S27:** `test_bl447_bl450_s27_stufe_ledger_domaene.py` (elf
Fälle). Gegenprobe: neun Stellen einzeln zurückgedreht, je wird der passende
Fall rot. Der Test des Plan-Laufs (`test_k31_planer_lauf.py`) baute mit
Abnahmetests, die schon vor jeder Stufe grün waren; die neue Prüfung hielt
ihn mit Exit 7 an, und er bekam Tests, die vor ihrer Stufe rot sind. An einer
Kopie des Felds nach Kaskade 2 nennt `stand` jetzt Schritt 4 mit „produkt“.
Werkbank-Suite 2547 passed, 13 skipped; Kit-Suite 2609 passed, rot nur
`test_bl173` (beide an `a1feea2`). `kit-test.sh` grün in 1858 s am Stand
`a1feea2`, Schritt 5d mit der Suite der Werkbank in der Installation (2539
passed); die README-Zahlen gemessen (336 Dateien, 261 Testdateien, 3079
Fälle).

## S26 — Cline erinnert an den Berater (eingeplant am 2026-12-13)

Während der Kaskade 2 in `Feld K` fragte der Owner: „Wenn ich den Consultant in Cline anschreibe, können wir den command "python3 team/werkbank/werkbank.py consultant" automatisch starten falls ich ihn vergesse?“ Cline 4.1.28
kennt Hooks: ausführbare Dateien unter `.clinerules/hooks/`, die es vor dem
Start einer Aufgabe und vor jeder Nachricht ruft und die anhalten können.
Claude schlug vor, dass der Hook den Berater im Hintergrund startet und ein
Lauf ihn selbst beendet. Der Owner: „Ich möchte die Ausgaben weiterhin im Terminal haben, und noch eine Zwischenfrage, wir entwickeln gerade nur lokal und nicht cloud, richtig? Cloud soll nur bei meiner expliziten Anweisung dran kommen, ich mag es so wie es derzeit ist.“ Auf ein eigenes
Terminalfenster: „Negativ, das Terminalerlebnis soll bleiben wie es ist, nur die hook als Komfort.“ Zur Wahl standen dann „A (Empfehlung): Fehlt der
Berater, startet der Hook ihn in deinem tmux …“ und „B: Der Hook startet
nichts. Er hält deine Nachricht an und sagt dir: „Der Berater läuft nicht. Starte ihn mit python3 team/werkbank/werkbank.py consultant, dann schick die Nachricht noch einmal.““ Der Owner: „B“.

Zur Zwischenfrage bestätigte Claude: Alles in diesem Strang ist für das local
kit, mit dem Modell auf seiner Karte; entfernt (OpenRouter) nur auf
ausdrücklichen Zuruf, so wie es die Regel des Kits schon sagt.

| Welle | Was | Größe |
|---|---|---|
| S26 | `geteilt/werkbank/cline_hook.py`: Nimmt auf 127.0.0.1:1235 niemand die Verbindung an, hält Cline mit dem Satz an, sonst geht die Nachricht weiter; startet nichts. `install --lokal` und das Update legen ihn als `TaskStart`, `TaskResume` und `UserPromptSubmit` unter `.clinerules/hooks/` ab, ausführbar; eine fremde Datei dieses Namens bleibt. Das Howto nennt es in Regel 2 (`BL-446`) | S |

**S26 gebaut** (`5e7707d`, 2026-12-13). Nachgelesen in Cline 4.1.28: Unter Linux
ruft Cline `.clinerules/hooks/<Ereignis>`, wenn die Datei ausführbar ist,
schreibt JSON auf stdin und schließt es, wartet höchstens 30 Sekunden und
liest ein JSON-Objekt mit `cancel`, `contextModification` und
`errorMessage`; Hooks sind ab Werk an. Eine frische Installation mit
`--lokal` legt die drei Hooks ausführbar ab, und der Hook antwortet ohne
Berater mit dem Satz. Im Feld ist er noch nicht gesehen: Ob Cline den Satz
so zeigt, wie er gemeint ist, zeigt erst das Update. Unter Windows erwartet
Cline `<Ereignis>.ps1`; die legt die pwsh-Bahn seit `BL-387` an.

**Nachweis S26:** `test_bl446_s26_hook_berater.py` (sechs Fälle; in einer
Installation laufen drei, die anderen brauchen die Kit-Ablage). Gegenprobe:
fünf Stellen einzeln zurückgedreht, je wird der passende Fall rot. Eine
frische Installation mit `--lokal` legte die drei Hooks ausführbar ab, und
der Hook antwortete ohne Berater mit dem Satz. Werkbank-Suite 2536 passed, 13
skipped (Inhalt von `5e7707d`, vor dem Commit); Kit-Suite 2609 passed, rot nur
`test_bl173` (`b3f28f4`). `kit-test.sh` grün in 1840 s am Stand `b3f28f4`,
Schritt 5d mit der Suite der Werkbank in der Installation (2529 passed); die
README-Zahlen gemessen (336 Dateien, 261 Testdateien, 3079 Fälle).

**Im Feld gesehen (2026-12-13, 17:52).** Der Owner schickte einen
Screenshot aus Cline: „Das ist bei Cline sichtbar.“ Zu sehen war eine neue
Aufgabe, darunter „Hook: TaskStart“ und „Aborted“, sonst nichts. Der Berater
lief nicht, und der Hook hielt richtig an; den Satz mit dem Befehl zeigt
Cline 4.1.28 aber nicht. Im Code setzt seine Laufzeit für TaskStart nur den
Status in die Zeile des Hooks, und den Grund aus `errorMessage` gibt sie
nirgends aus. Claude legte vor: „A (Empfehlung): Im Howto steht dann bei den
Regeln: „Hook: TaskStart“ mit „Aborted“ heißt: Berater starten, Nachricht
noch einmal schicken. Sonst ändert sich nichts.“ und „B: Zusätzlich erscheint
oben auf dem Bildschirm eine Meldung von GNOME mit dem Befehl.“ Der Owner:
„A“. Regel 2 im Howto sagt es jetzt, und der Kopf von `cline_hook.py` nennt
den Befund. Das Feld braucht dafür kein Update: Die Hooks dort tun dasselbe.

## S25 — Ein Auftrag mit Testdatei, ein roter Plan (eingeplant am 2026-12-13)

Gefunden am laufenden Plan in `Feld K`, beobachtet auf Zuruf des Owners
(„Verstanden, weiter mit dem Plan von vorhin.“). Der Berater hatte den
Auftrag der Kaskade 2 um 12:59 neu geschrieben, auf den Satz, den der Owner
ihm gab, und darin eine neue Testdatei unter `tests/` genannt; sein Briefing
sagt „Kein Code, keine Tests“. Der Planer schnitt dafür eine dritte Stufe,
die der Schnitt ablehnte („keine Datei src/<name>.sh“), und legte die
Testdatei dann in Stufe 2 an, mit einem Heredoc hinter dem Wächter des
Startblocks; deren Abnahmetest prüfte, dass es die Datei gibt. Nach 25
Minuten endete `plan` mit Exit 6 (über `architekt.sh` 1). Der Plan lag nicht
committet da, im Protokoll stand zuletzt ein ok, und `stand` hätte dem
Berater gesagt: „Plan committen; dann aushaertung“. Gebaut wäre dann ein
Skript, das bei jedem Start eine Testdatei schreibt.

Claude legte dem Owner vor: „A (Empfehlung): Ich (Claude) baue das als S25
ins Kit und spiele es zusammen mit S24 in dein Projekt ein, gegen 15:30. Bis
dahin ruht Kaskade 2. Danach genügt „Weiter mit K2.““ und „B: Du startest
jetzt den Berater mit „Weiter mit K2.“. Er muss die Ursache dann selbst
finden, und ob er es schafft, ist offen.“ Nach dem zweiten Fund (`stand`)
riet Claude noch deutlicher zu A. Gebaut wurde S25 sofort, nach der Regel
des Owners: „In Zukunft wird bei Analysen wenn Auffälligkeiten sind sofort
ein Fix erarbeitet und das Feld updated, nach meiner Freigabe.“ Dann der
Owner: „Das lokale Modell ist jetzt entladen, du kannst unaufgefordert das
update des Feldprojekts fahren sobald du bereit bist und mich dann über den
Stand informieren und wo ich dort einsteigen soll.“

| Welle | Was | Größe |
|---|---|---|
| S25 | `plan` hält einen Auftrag mit neuer Testdatei vor dem Modell an (Exit 7, über `architekt.sh` 46), und der Schnitt nennt dem Modell den Grund einer Stufe für eine Testdatei (`BL-444`). Das Ende jedes Laufs von `plan` steht im Protokoll; `stand` erkennt einen roten Plan an seinem Entwurf und sagt „nie committen, verwerfen“; `werkbank.py verwerfen <plan>` räumt einen Plan weg, der nicht committet ist; Briefing und Howto (`BL-445`) | S |

**S25 gebaut** (`7e3bb0d`, 2026-12-13). An einer Kopie des Felds im Zustand nach
dem Lauf sagt `stand` jetzt: Der Auftrag verlangt eine neue Testdatei; der
Plan stammt aus einem Lauf, der nicht grün endete, nie committen; nächster
Schritt: verwerfen, den Auftrag ohne die Testdatei neu schreiben, dann
`plan`. `plan` hält dort in unter einer Sekunde an, `verwerfen` räumt drei
Dateien weg. Offen, noch ohne Eintrag im Backlog: eine Regel für Bash, nach
der hinter dem Wächter des Startblocks oberster Ebene nichts mehr steht; sie
hätte die Vorlage mit dem Heredoc schon beim Lesen abgelehnt.

**Nachweis S25:** `test_bl444_bl445_s25_testdatei_und_roter_plan.py` (13
Fälle). Gegenprobe: zehn Stellen einzeln zurückgedreht, je wird der passende
Fall rot. An einer Kopie des Felds im Zustand nach dem Lauf sagt `stand` das
Richtige, `plan` hält in unter einer Sekunde an, `verwerfen` räumt drei
Dateien weg. Werkbank-Suite 2530 passed, 13 skipped (Inhalt von `7e3bb0d`,
vor dem Commit); Kit-Suite 2609 passed, rot nur `test_bl173` (`6e1dd95`).
`kit-test.sh` grün in 1853 s am Stand `6e1dd95`, Schritt 5d mit der Suite der
Werkbank in der Installation (2526 passed); die README-Zahlen gemessen (336
Dateien, 261 Testdateien, 3079 Fälle). Das gilt für S24 mit.

## S24 — „Proper guidance“ (eingeplant am 2026-12-13)

Auf Claudes Satz für den Berater zu Kaskade 2 (zwei Funde auf überholt, den
Auftrag neu schneiden) schrieb der Owner: „Wie soll ich denn jemals auf solche Aufträge kommen von selbst? Wir müssen über eine "proper guidance" sprechen, damit der consultant solche Fehler selbst erkennt und garnicht erst aufkommen lässt. Das ist viel zu technisch und außerhalb meines scopes als Anwender des teamkit local.“ Und: „Du als Frontier LLM
kannst das leicht sehen, ich als Mensch nicht.“ Claude schlug vor, dass das
Kit selbst beweist, was es ohne Modell beweisen kann, und `stand` dem Berater
den Vorschlag fertig hinlegt; die Wahl: „A (Empfehlung): So bauen. Kaskade 2
ruht bis dahin, danach genügt „Weiter mit K2.““ Der Owner: „A“. Dazu: „Sobald
du alle Neuerungen implementiert und getestet hast, fahren wir ein update des
Feldprojekts.“

Während der Welle fragte er zu acht Dateien in der Liste von VSCodium:
„Nebenbei eine Zwischenbemerkung. Ich habe hier Dateien im Arbeitsbaum, die
ich nicht ganz verstehe, 1. sind sie so korrekt formatiert 2. gehören sie
dort rein?“ Es war der Cache von Python unter `tests/__pycache__/` (`BL-443`).

| Welle | Was | Größe |
|---|---|---|
| S24 | Modul `doppel`: der Beweis eines Doppels ohne Modell, Franks Test in Kopien des Stands vom Auftrag bis HEAD; Axel legt ein bewiesenes Doppel selbst ab; `stand` nennt eskalierte Funde mit Beweis und Befehl, geht zur nächsten Kaskade und meldet einen Auftrag ohne Offenes, `plan` hält ihn an; der Befehl `werkbank.py doppel`; der Leitfaden im Briefing (`BL-442`). `--lokal` trägt `__pycache__/` in die `.gitignore` ein, auch beim Update (`BL-443`) | M |

**S24 gebaut** (`60b448a`, 2026-12-13). Im Feld ging es schneller: Um 12:58
gab der Owner dem Berater die Korrektur doch, als Satz mit den Nummern. Der
Berater setzte `HM-3` und `HM-4` auf überholt und schnitt den Auftrag neu,
72 Sekunden bis zum Commit; um 13:00 startete der Owner den Plan der
Kaskade 2. Der neue Auftrag nennt beide Funde in seiner Lage, als überholt.
Daran zeigte sich vor dem Einspielen ein Fehler im Entwurf: Er hielt jeden
Auftrag an, der Funde nennt und keinen offenen, und hätte diesen gestoppt.
`plan` hält jetzt nur an, wenn ein Fund behoben ist, das Beutebuch es aber
noch nicht sagt; ein eigener Fall hält den Auftrag aus dem Feld fest. Im
Feld wirkt S24 damit beim nächsten Doppel, und nach dem Update geht `stand`
zur Kaskade 2. Das Update kommt nach dem Nachweis und in einer Pause des
Felds, wie der Owner es wollte.

**Nachweis S24:** `test_bl442_bl443_s24_proper_guidance.py` (14 Fälle).
Gegenprobe: sieben Stellen einzeln zurückgedreht, je wird der passende Fall
rot, auch der Entwurfsfehler, den der Plan im Feld zeigte. Die
Werkbank-Suite fand einen Test der Hilfe, der das neue Verb `doppel` noch
nicht kannte (`test_kit_s5a_ordner_und_weg.py`); er ist mit S24 nachgezogen.
Kit-Suite und `kit-test.sh` liefen gemeinsam mit S25 (siehe dort).

## S23 — Was der Owner nach dem Abschluss brauchte (eingeplant am 2026-12-13)

Nach der Analyse des Abschlusses gab der Owner das Update auf S22 frei („1. Ja
2. Ja, wie mache ich das?“) und schrieb: „Außerdem brauche ich das Howto
erweitert, ich blicke so langsam nicht mehr ganz durch. Verstehst du mich?“
Gleich danach: „Und der Consultant soll formatierte und klar strukturierte,
leserliche Antworten und Vorschläge liefern.“ und „Er soll ohne meine
Anweisung einmal ausführlich und einmal "kurz und for dummies" antworten,
sobald die Antworten komplex werden, ab einem gewissen Wert.“ Auf Claudes
Antwort fragte er: „Wen meinst du jetzt mit "ich" ???“ und „Ich sprach aber
vom Berater, während du auf dich selbst referenziert hast.“ Nach der
Klärung (die Regeln gelten für den Berater, Claude schreibt sie in sein
Briefing): „Ok, verstehe.“

| Welle | Was | Größe |
|---|---|---|
| S23 | Das Howto beginnt mit „Auf einen Blick“: wer was macht, drei Regeln, der Kreislauf einer Kaskade, die Exit-Zahlen (`BL-440`). Das Briefing des Beraters verlangt gegliederte Antworten und ab einer zählbaren Schwelle zwei Fassungen (`BL-441`) | S |

**S23 gebaut** (`75278fe`, 2026-12-13). Die Schwelle legte Claude fest, weil der
Owner „ab einem gewissen Wert“ offenließ: mehr als zehn Zeilen ohne
Codeblöcke, mehr als eine Entscheidung oder mehr als drei Schritte für den
Menschen. Die kurze Fassung steht oben, damit er sie zuerst liest; „Jetzt
du:“ bleibt am Ende. Das Update in `Feld K` wartet auf die Freigabe des
Owners.

**Nachweis S23:** `test_bl440_bl441_s23_howto_und_berater.py` (vier Fälle,
alle vier gegen den Stand vor S23 rot). Werkbank-Suite 2503 passed, 13
skipped; Kit-Suite 2609 passed, rot nur `test_bl173` (beide an `4a20c9c`).
`kit-test.sh` grün in 1807 s am Stand `4a20c9c`, Schritt 5d mit der Suite der
Werkbank in der Installation (2502 passed); die README-Zahlen gemessen (336
Dateien, 261 Testdateien, 3079 Fälle).

## S22 — Was der Abschluss von Kaskade 1 zeigte (eingeplant am 2026-12-13)

Am Morgen schrieb der Owner: „Abschluss ist ok, ich habe den Consultant
darüber hinaus getrieben. Du darfst alle Tests fahren, pushen und den Verlauf
im Felde analysieren.“ Kurz danach: „Ich habe ihn jetzt beendet“. Die Sitzung
des Beraters in `Feld K` lief von 10:41 bis 11:10, mit dem Auftrag „Weiter mit
K1, closeout.“; der Satz zu `HM-3` und `HM-4`, den Claude am Abend mitgegeben
hatte, kam darin nicht vor.

Der Befund aus dem Verlauf von Cline und dem Log von LM Studio:

- Die Denkstufe aus S19 wirkt: 46 Anfragen, alle mit `medium`, zusammen 11,4
  Minuten im Modell, die längste 66 s. Die Sitzung vom 12.12. hatte 87
  Anfragen und 165 Minuten, 18 davon über drei Minuten.
- Die fünf Antworten schrieb der Berater in drei Minuten, aus `fakten`. Zu
  `HM-3` und `HM-4` stand dort „Reproducer-Test … gibt es nicht“; Franks
  Fassung unter `plans/frank/` war grün, und Axels Akten sagten „Nichts
  ändern“. Der Berater empfahl, die Tests schreiben zu lassen; der Owner
  wählte „A“, und am Ende stand der Auftrag einer Kaskade 2 für die beiden
  Funde (`BL-438`). An einer Kopie geprüft: Beide Fälle enden mit Exit 1 und
  einer Meldung; offen ist nur eine leere Antwort des Modells.
- Der Berater gab den Abschluss zu fahren, ohne sich zuerst beenden zu
  lassen. Exit 42, die Meldung nannte nur die Sperre, und er widersprach der
  richtigen 42 des Owners (`BL-439`). Danach gab er den Weg richtig an.

Claude empfahl dem Owner, `HM-3` und `HM-4` auf überholt zu setzen und den
Auftrag der Kaskade 2 auf die leere Antwort zu beschränken; das ändert der
Berater mit ihm, nicht Claude.

| Welle | Was | Größe |
|---|---|---|
| S22 | `fakten` lässt Franks Fassung eines Reproducers in einer Wegwerf-Kopie laufen und nennt ihr Urteil, die Commits seither und die Akte; Antwort 5 fragt dann nach überholt (`BL-438`). Die Meldung einer belegten Sperre nennt den Berater, das Briefing die 42 von `architekt.sh` (`BL-439`) | S |

**S22 gebaut** (`fe1e6f5`, 2026-12-13). Auf „1. Ja“ des Owners lief das
Update in `Feld K` um 12:45 (`fc2ccf6`, 7 Pfade, mit S21; Selbsttest 2055 und
2502 passed). Die Schlussmeldung des Installers nannte die acht Dateien unter
`__pycache__/` als „Nie committen“: der Fix aus S21 im echten Lauf.

**Nachweis S22:** `test_bl438_bl439_s22_abschluss.py` (zwölf Fälle, zehn
davon ohne den Fix rot). Der erste Lauf zeigte eine Lücke im eigenen Entwurf:
Ein Test, der schon beim Sammeln scheitert, hieß „Der Fehler besteht“; jetzt
heißt er „läuft nicht sauber“, rot ist nur ein Lauf, der an einer Prüfung
scheitert. Werkbank-Suite 2503 passed, 13 skipped (`fe1e6f5`); Kit-Suite 2605
passed, rot nur `test_bl173` (`1340402`). `kit-test.sh` grün in 1852 s am
Stand `1340402`, Schritt 5d mit der Suite der Werkbank in der Installation
(2502 passed). README-Prüfer grün: 345 Archiv-Einträge, höchste Nummer
`BL-439`, 31 offene Einträge; die Zahlen der Installation bleiben (335
Dateien, 260 Testdateien, 3075 Fälle).

## S21 — Was das Update auf S20 zeigte (eingeplant am 2026-12-12)

Beim Update von `Feld K` auf S20 (23:22) lag vorher `tests/__pycache__/` im
Baum; der Loop hatte die Tests mit pytest gefahren. Die Schlussmeldung des
Installers nannte die acht Dateien darin unter „Nicht im Commit … Getrennt
committen:“. Der Commit des Updates selbst war richtig (3 Pfade), aber wer
dem Rat folgt, committet Bytecode (`BL-437`). Claude baute den Fix gleich,
nach der Regel des Owners vom selben Tag.

| Welle | Was | Größe |
|---|---|---|
| S21 | `kit_stand.py commit-vorschlag` nimmt Pfade unter `__pycache__/` aus beiden Listen und aus der Pfadliste des Commits und nennt ihre Zahl als „nie committen“ (`BL-437`) | S |

**S21 gebaut** (`118f62b`, 2026-12-12). Der Installer ruft das Werkzeug aus
dem Kit, nicht aus dem Projekt: Das nächste Update meldet schon richtig, ein
eigenes Update des Feldes braucht es dafür nicht.

**Nachweis S21:** `test_bl437_s21_cache_nicht_committen.py` (vier Fälle,
drei davon ohne den Fix rot). Kit-Suite 2605 passed, rot nur `test_bl173`
(`e70c693`). README-Prüfer grün mit den Zahlen aus einer frischen
Installation: 335 Dateien, 260 Testdateien, 3075 Fälle, 343
Archiv-Einträge, höchste Nummer `BL-437`. `kit-test.sh` grün in 1846 s am
Stand `4a31f21` (2026-12-13, am Morgen danach, denn er läuft nicht über
Mitternacht); er maß die Zahlen der README selbst nach (260 Testdateien,
3075 Fälle), Schritt 5d mit der Suite der Werkbank in der Installation
(2490 passed).

## S20 — Was der Loop ab Stufe 6 zeigte (eingeplant am 2026-12-12)

Nach dem Update auf S19 bat der Owner um die Anleitung „Nochmal kurz und for
dummies.“ und startete den Loop in `Feld K` ab Stufe 6 mit Schritt 2 der
Sequenz. Seine Meldung danach: „2. Exit 46“. Der Lauf, aus den Logs: 21:54
bis 22:15. Stufe 6 im ersten Versuch (17 s), Harry rund 8 und Marv rund 12
Minuten mit je sieben Punkten, die Fix-Phase 100 Sekunden, dann der
Abschluss mit fünf Fragen (Exit 46, wie vorgesehen).

Der Befund: Harry fand `HM-2`, Marv danach `HM-3` und `HM-4`, denselben
Fehler mit anderen Eingaben. Franks Fix zu `HM-2` behob alle drei. Die Tests
von `HM-3` und `HM-4` waren danach ohne Änderung grün; Frank gab sie an Axel
(K29), und Axel gab sie an den Menschen. Seine Akte sagte selbst, dass der
Code den Fall schon abfängt; „Doppel“ durfte er nicht sagen, weil
`doppel_kandidaten` nur Dateien `src/….py` nahm und er in einem Projekt in
Bash keinen Kandidaten bekam (`BL-436`). Belegt an Kopien des Baums: Beide
Tests waren rot bis zu Franks Fix zu `HM-2` und danach grün. Nach der Regel
des Owners vom selben Tag („In Zukunft wird bei Analysen wenn
Auffälligkeiten sind sofort ein Fix erarbeitet und das Feld updated, nach
meiner Freigabe.“) baute Claude den Fix gleich; dem Owner gab er für den
Abschluss den Satz an den Berater mit, dass beide Funde Doppel von `HM-2`
sind.

| Welle | Was | Größe |
|---|---|---|
| S20 | Axel nimmt auf dem Weg K29 die Endungen aus der Tabelle der Sprachen: Kandidaten für ein Doppel auch an einem Skript in Bash, die Sprache im ersten Satz, jede Datei im Zaun ihrer Sprache, und ohne Franks Plan liest er das Skript (`BL-436`) | S |

**S20 gebaut** (`5b52826`, 2026-12-12). Auf die Frage nach dem Update
antwortete der Owner: „Der Berater ist aus.“ Das Update in `Feld K` lief um
23:22 (`7200b1f`, 3 Pfade, Selbsttest 2051 und 2490 passed). Der offene
Abschluss von Kaskade 1 (Fragen-Datei, `.budget-ledger`) blieb unverändert
und uncommittet; committet sind genau die Pfade des Updates.

**Nachweis S20:** `test_bl436_s20_axel_doppel_bash.py` (sieben Fälle,
sechs davon ohne den Fix rot). Werkbank-Suite 2491 passed, 13 skipped
(`5b52826`); Kit-Suite 2601 passed, rot nur `test_bl173` (`a589d51`).
`kit-test.sh` grün in 1845 s am Stand `a589d51`, Schritt 5d mit der Suite
der Werkbank in der Installation (2490 passed). Die Zahlen der Installation
bleiben (334 Dateien, 259 Testdateien, 3071 Fälle), denn die Tests der
Werkbank zählen nur mit `--lokal`. README-Prüfer grün: 342
Archiv-Einträge, höchste Nummer `BL-436`, 31 offene Einträge.

## S19 — Was die Sitzung des Beraters nach S18 zeigte (eingeplant am 2026-12-12)

Nach dem Update auf S18 gab der Owner dem Berater in `Feld K` den Auftrag,
den Claude vorgeschlagen hatte: „Weiter mit K1 ab Stufe 6: nur Schritt 2 aus
sequenz.md, .ralph-state bleibt auf 6.“ Die Sitzung lief von 13:25 bis
16:10. Danach der Owner: „Ist nach Stunden durchgelaufen und bereit für den
ralph loop. Bitte nochmal analysieren und nichts weiter tun.“

Der Befund aus dem Verlauf von Cline und dem Log von LM Studio:

- 87 Anfragen, 165 Minuten im Modell; 18 davon über drei Minuten, zusammen
  100 Minuten, bis 19000 Denk-Token je Schritt. Einmal, 15:40 bis 15:45,
  füllte das Denken das Fenster bis 72411 Token, und Cline meldete „cut off“
  (`BL-430`).
- Der Berater suchte fast zwei Stunden (13:25 bis 15:09) die Ursache des
  Halts von Stufe 6, die S18 schon behoben hatte: Er las die Werkbank selbst
  und spielte die Prüfung in einer Kopie unter `/tmp` nach. `stand` nannte das
  Update nach dem Halt nicht, und der Auftrag nannte den Grund nicht (`BL-433`).
- Gleich nach dem „cut off“ schrieb er Stufe 6 selbst in den Produktivcode
  und nahm es um 15:56 zurück (`BL-431`).
- Sein pytest um 16:01 legte `tests/__pycache__/` an. Die Startprüfung hätte
  gewarnt, `--pruefen` mit Exit 3, und Schritt 2 der Sequenz hätte vor dem
  Loop gehalten (`BL-432`).

Claude berichtete und änderte nichts. Der Owner dann: „Du trägst es ein und
arbeitest jetzt das Backlog ab und fährst selbständig ein Update des
Feldes.“ Als Regel für künftige Analysen: „In Zukunft wird bei Analysen wenn
Auffälligkeiten sind sofort ein Fix erarbeitet und das Feld updated, nach
meiner Freigabe.“ und „Vor allem was erheblich Verzögerungen wie heute
angeht, und allgemeine unnötige Verzögerungen, das ist selbstredend zu
beheben.“ Für die Messung auf der Karte gab er sein Ja: „Ja, jetzt messen
(Recommended)“.

| Welle | Was | Größe |
|---|---|---|
| S19 | Der Vermittler setzt die Denkstufe (`medium`, nach einer leeren Antwort `low`), meldet je Antwort Dauer und Denken und eine leere Antwort an der Grenze (`BL-430`); er meldet ein Schreiben in den Bau-Bereich und gibt dem Modell einmal einen Hinweis (`BL-431`); `__pycache__/` zählt als Laufzeit, in beiden Bahnen (`BL-432`); `stand` nennt ein Update nach dem Halt und den Neustart mit Schritt 2 (`BL-433`) | M |

**S19 gebaut** (`ed9daa2`, 2026-12-12). Die Messung auf der Karte (RTX 5080,
Hausmodell, zwei kleine Aufgaben): ohne Denkstufe 868 und 592 Denk-Token,
`medium` 676 und 455, `low` 454 und 185 (eine Antwort falsch), `high` 565
und 506. LM Studio beachtet die Stufe. Ob `medium` die langen Schritte des
Feldes kürzt, zeigt die nächste Sitzung des Beraters, denn der Vermittler
nennt jetzt je Antwort das Denken. Gegenprobe am Feld, nur lesend: `stand`
nennt dort das Update nach dem Halt und den Neustart ab Stufe 6.

**Dazu notiert:** ein zweiter Agent auf CPU und RAM (`BL-434`, seit dem
2026-12-29 gemessen und verworfen) und OpenCode als Alternative zu Cline
(`BL-435`, offen), beides auf Wunsch des Owners während der Welle.

**Nachweis S19:** `test_bl430_s19_berater.py` (16 Fälle) und
`test_bl432_s19_pycache_ist_laufzeit.py` (drei Fälle je Bahn; die pwsh-Bahn
steht auf der Windows-Liste). Die ganze Suite der Werkbank fand zwei alte
Tests, die ein gezielter Lauf nicht sah: einen, der den Rumpf des
Vermittlers Byte für Byte prüft, und einen, der jede Variable in der Hilfe
verlangt (`fd18007`). Werkbank-Suite 2484 passed, 13 skipped; Kit-Suite 2601
passed, rot nur `test_bl173` (beide am Stand `fd18007`). `kit-test.sh` grün
in 1841 s am Stand `94db9c5`, Schritt 5d mit der Suite der Werkbank (2483
passed) und `team/tests` (2051 passed) in der Installation mit `--lokal`;
zwei Läufe davor hielten an den Zahlen im README an, jetzt 334 Dateien, 259
Testdateien, 3071 Fälle (`82eecdf`, `94db9c5`). README-Prüfer grün: 341
Archiv-Einträge, höchste Nummer `BL-435`, 31 offene Einträge. Update in
`Feld K` am selben Abend (`82e0d4f`, 13 Pfade, Selbsttest 2051 und 2483
passed); `stand` nennt dort das Update nach dem Halt und den Neustart ab
Stufe 6.

## S18 — Was Stufe 6 im nächsten Projekt zeigte (eingeplant am 2026-12-12)

Mit der Merkdatei von Hand (vor S17) baute Ralph in `Feld K` die Stufen 1
bis 5 der Kaskade 1 in einer Minute. Stufe 6 („Startblock verdrahten“,
`funktion: start`) scheiterte dreimal: „geändert außerhalb von funktion:
start“. Der Berater untersuchte das rund zwei Stunden, dann der Owner,
wörtlich: „Ich habe die neueste Sitzung jetzt abgebrochen, du darfst
analysieren und reparieren, und auch updaten (vorher updaten?).“ Claude
empfahl: erst das Kit reparieren, dann einmal updaten (S17 und S18
zusammen), dann Stufe 6 neu bauen.

Der Befund: Ohne Funktion zählt `bashteile` alles nach dem Kopf zum
Startblock, auch die Zuweisungen. Die Selbstprüfung des Plans setzte die
Funktionen deshalb vor die Zuweisungen, das Modell im Bau hinter den
Wächter, und `bau` ließ das durch. Nach Stufe 5 stand der Startblock oben;
Stufe 6 sollte „den Code nach der letzten Funktion“ ersetzen, und dort stand
nichts. Das Modell schob Wächter und Zuweisungen ans Ende, wie es richtig
ist; der Zaun nannte das außerhalb. Der Plan stimmte, er folgte der
Selbstprüfung.

| Welle | Was | Größe |
|---|---|---|
| S18 | Ein Block im Wächter zählt zum Startblock, auch vor der letzten Funktion, und eine Zuweisung darf unverändert mit ihm wandern (`bashteile.ausserhalb`); `bau` lehnt eine neue Funktion hinter dem Wächter ab (`hinter_dem_startblock`), der Bauauftrag in Bash nennt die Regel; die Selbstprüfung setzt Neues in einer Datei ohne Funktion vor den Wächter; die Meldung zum Zaun sagt, was `start` in Bash ist | S |

**S18 gebaut** (`f6b99e5`, 2026-12-12), auf das Wort des Owners. Gegenprobe
mit den Daten aus dem Feld: Die drei Antworten des Modells aus dem Bericht
von Stufe 6 bestehen mit S18 den Zaun und die Tests (19 passed), shellcheck
ohne Befund — das Modell hatte die Stufe schon im ersten Versuch richtig
gebaut. In `Feld K` bleibt der Plan, wie er ist; nach dem Update baut Ralph
Stufe 6 neu. Die Merkdatei `notizen/bau/bestand.txt` braucht es nach dem
Update nicht mehr.

**Dabei gefunden (`BL-430`, offen):** Die Arbeit mit dem Berater war zäh,
weil Cline dem Modell mit vollem Verlauf wenig Platz lässt (`max_tokens`
20690, kurz vor dem Zusammenfassen 11411). Viermal dachte das Modell bis
genau an diese Grenze, 5 bis 9 Minuten je Anfrage, und Cline bekam eine
leere Antwort („cut off“); zusammen rund 40 Minuten. Das Howto sagt jetzt,
was dann hilft (`/compact`, `/newtask`); der Vermittler soll es künftig
melden.

**Nachweis S18:** `test_bl429_s18_startblock_bash.py`, am Stand davor rot (8
von 10), mit dem Grund aus dem Feld: dreimal „geändert außerhalb von
funktion: start“, Exit 6. Werkbank-Suite 2468 passed; Kit-Suite 2598 passed,
rot nur `test_bl173`; `kit-test.sh` grün in 1839 s, Schritt 5d mit der Suite
der Werkbank (2467 passed) und `team/tests` (2048 passed) in der
Installation mit `--lokal`. README-Prüfer grün: 337 Archiv-Einträge, höchste
Nummer `BL-430`, 30 offene Einträge.

## S17 — Was die erste Stufe im nächsten Projekt zeigte (eingeplant am 2026-12-12)

Aus `BL-428`, einer Meldung aus `Feld K`
(`plans/meldungen/2026-12-12-bau-leerer-bestand-bei-stack-bash-gilt-als-rot-pytest-code-5.md`,
abgelegt mit `./kit-melden.sh`, Commit `5eae449`): Beim Bau der ersten
Kaskade lehnte `bau` die erste Stufe mit „Bestand rot (Code 5): no tests
ran“ ab, bevor das Modell lief. Die Ausnahme für einen leeren Bestand aus
S5a galt nur für `stack = "python"`.

| Welle | Was | Größe |
|---|---|---|
| S17 | Die Ausnahme für einen leeren Bestand gilt für jeden Stack, dessen Tests pytest fährt (`bausteine.mit_pytest`), auch bash; ein roter Bestand bleibt rot | S |

**S17 gebaut** (`7c4e0af`, 2026-12-12), ohne weitere Frage: Der Fehler hielt
den Bau im Feld an. Durchgerutscht war er, weil der Test aus S5a nur ein
Python-Projekt baut und die Bash-Tests aus S8a immer schon eine Suite
mitbringen. Der Melder fand als einzigen Ausweg im Projekt, die Merkdatei
`notizen/bau/bestand.txt` von Hand zu schreiben; nach dem Update des Kits
ist das nicht mehr nötig. In `Feld K` kommt der Fix mit dem nächsten Update
des Kits an.

**Nachweis S17:** `test_bl428_s17_leerer_bestand_bash.py`, am Stand davor
rot (8 von 9; ein roter Bestand war auch vorher rot), mit dem Grund aus der
Meldung: „Bestand rot (Code 5): no tests ran“, Exit 3. Werkbank-Suite 2458
passed; Kit-Suite 2598 passed, rot nur `test_bl173`; `kit-test.sh` grün in
1770 s, Schritt 5d mit der Suite der Werkbank (2457 passed) und `team/tests`
(2048 passed) in der Installation mit `--lokal`. README-Prüfer grün: 336
Archiv-Einträge, höchste Nummer `BL-428`, 29 offene Einträge.

## S16 — Was der erste Plan im nächsten Projekt zeigte (eingeplant am 2026-12-11)

Aus `BL-425`, auf Wunsch des Owners. Sein erster Plan in `Feld K` brauchte
für Schnitt und sechs Stufen rund sieben Minuten, zwei Stufen im zweiten
Versuch. Der Bildschirm zeigte davon nichts, nur `[sperre] erhalten`. Der
Owner: „Ich möchte aber in Zukunft deutlich mehr Rückmeldungen haben und
nicht nur "sperre erhalten".“ Auf den Rat, `notizen/protokoll.jsonl` mit
`tail -f` mitzulesen: „Ja eben genau diesen tailen im Terminal ohne dass ich
das extra machen muss“, und: „Und leserlich, INFO ERROR WARNING levels
meinetwegen, und sonstiges“.

| Welle | Was | Größe |
|---|---|---|
| S16 | Jeder Eintrag des Protokolls als lesbare Zeile mit Uhrzeit und Stufe auf stderr (`protokoll.py`); Anfrage, Lebenszeichen alle 30 s und Ende jeder Antwort des Modells (`lmrest.py`); das Howto sagt, was ein ERROR bei „Versuch 1“ heißt | S |

**S16 gebaut** (`1288ef2`, `8bfc1fe`, `38b118e`, 2026-12-11), ohne weitere
Frage. Die Stufe folgt dem Ergebnis: `ok` INFO, `abgelehnt` WARNING,
`fehler` ERROR; ein gescheiterter Versuch heißt ERROR, auch wenn ein
weiterer folgt, und die Zeile nennt den Versuch. Das Lebenszeichen zählt die
Stücke des Stroms, rund ein Token je Stück. Die alten Zeilen (`[sperre]`,
`[lms]`, `[bau]`) bleiben, wie sie sind: Die Marke `[bau]` wird ausgewertet.
In `Feld K` kommt das mit dem nächsten Update des Kits an. Beim Nachweis
gefunden: Die Hilfe der Werkbank nannte `WERKBANK_PULS_S` nicht
(`test_notiz`, HM-9; `8bfc1fe`), und `test_hm184_consultant.py` band den
echten Port 1235 des Vermittlers. Weil der Berater des Owners in `Feld K`
lief, war die Suite rot; der Test nimmt jetzt wie die übrigen einen freien
Port (`38b118e`).

**Nachweis S16:** `test_bl425_s16_meldungen.py`, am Stand davor rot (8 von
16; die übrigen prüfen das neue Modul selbst). Werkbank-Suite 2449 passed;
Kit-Suite 2598 passed, rot nur `test_bl173`; `kit-test.sh` grün in 1776 s,
Schritt 5d mit der Suite der Werkbank (2448 passed) und `team/tests` (2048
passed) in der Installation mit `--lokal`. README-Prüfer grün: 334
Archiv-Einträge, höchste Nummer `BL-425`.

**Nach S16 (2026-12-12):** Bei der Arbeit mit dem Berater in `Feld K` („wir
machen Fortschritte, es ist aber noch sehr zäh“) fragte der Owner: „Besteht
die Möglichkeit in Cline während einer Sitzung für den Consultant selbst
nach OpenRouter selbständig auszuweichen wenn gewisse Bedingungen erfüllt
sind? Z.B. ständiges im Kreis drehen etc ?“ Cline 4.1.28 mahnt bei einem
Kreis und hält an, wechselt aber nie das Modell; der Berater des Kits
wechselt nur mit Neustart (`--entfernt`), und Clines Fenster (73728) bleibt,
bis der Mensch es hochsetzt. Notiert als `BL-426` (offen), wie empfohlen:
Die Regel bleibt, der Vermittler erkennt den Kreis und meldet ihn,
gewechselt wird auf Zuruf. Seine Nachfragen: „Ja, qwen3.8 27b mit 262k
Context reicht nicht zum Rückfall?“, „Ich habe sogar 1M Kontext auf
OpenRouter.“, „Kreis drehungen sind doch meist wegen dem zu kleinen Fenster
lokal von 72k oder nicht?“, „Oder verstehe ich das falsch?“ Die Antwort: zum
Teil. Das kleine Fenster ist ein häufiger Grund, nicht der einzige.
Empfohlen waren 262k als Rückfall; 1M gibt es unter dem Filter des Kits nur
bei einem Anbieter, in fp4 und rund zehnmal so teuer. Auf seine Frage
„Welches Modell zum ausweichen ist empfohlen?“ nannte Claude für den Fall,
dass das Modell die Aufgabe nicht schafft, Claude Sonnet 5.5, günstiger Kimi
K3.1 Pro. Sein Entscheid: „Wir bleiben erstmal bei qwen 1M.“ Beim Wechsel
kommt Clines Fenster dann auf 1000000. Danach wünschte er: „Das Howto soll
um diesen und weitere Tipps und Tricks zur Laufzeit erweitert werden.“
Gebaut als Abschnitt 7 des Howtos (`BL-427`, `0cd22dc`).

## S15 — Was der Owner nach Kaskade 1 bemerkte (eingeplant am 2026-12-11)

Aus `BL-420`, auf Entscheid des Owners. Danach schreibt Claude das Howto,
mit dem der Owner ein neues Projekt von Hand einrichtet und dann nur mit
Cline arbeitet; es bekommt den nächsten Buchstaben, `Feld K`.

| Welle | Was | Größe |
|---|---|---|
| S15a | `install --lokal` legt keine `CLAUDE.md` an, sondern eine kurze `AGENTS.md`: Zweck, Technik, Prüfbefehl, wo was liegt, und der Verweis auf das Briefing des Beraters und auf `TEAM.md`. Beide Installer, das Briefing des Beraters, die Schlussmeldung; ein Update legt in einem Projekt ohne `CLAUDE.md` keine an (`BL-420`) | M |
| S15b | Die Tests des Kits laufen in einer Installation mit `--lokal`: `test_bl15` überspringt die fehlende Regeldatei sichtbar, `kit-test.sh` (5d) und `kit-test.ps1` (6d) fahren `team/tests` dort über den Mitschnitt; das Howto nennt den Prüfbefehl mit Ordner (`BL-423`, `BL-424`) | S |
| — | Das Howto: ein neues Projekt von Hand einrichten, dann nur mit Cline | Claude, dann Owner |

**S15a gebaut** (`71ae9ff`, 2026-12-11). Gefragt wurde nichts.

- **Die Weiche:** Beide Installer setzen nach den Schaltern die Datei, die
  das Projekt beschreibt (`REGELN`, pwsh `$Regeln`): mit `--lokal`
  `AGENTS.md`, sonst `CLAUDE.md`. Die neue Vorlage
  `bootstrap/AGENTS.md.vorlage` hat gut 30 Zeilen: Zweck, Technik,
  Produktivcode, Tests, Prüfbefehl, Auslieferung, wo was liegt, die Regel
  „Eine Kaskade, eine Verantwortung“. Die Schlussmeldung und der Platzhalter
  der Technik nennen sie.
- **Was bleibt:** Eine `CLAUDE.md` eines Bestandsprojekts bleibt bei
  `--lokal` unangetastet und bekommt keine Basis (`Kit-BL-311`). Ein Update
  legt keine `CLAUDE.md` an — der Abgleich übersprang eine fehlende schon
  immer —, und `AGENTS.md` gehört dem Projekt. Ohne `--lokal` ändert sich
  nichts; das Update bleibt beim Text der `CLAUDE.md`.
- **Wer es sagt:** Das Briefing des Beraters (`AGENTS.md` nur auf Wort des
  Menschen ändern, dort nachlesen), `TEAM.md` im Abschnitt zur Werkbank und
  `werkbank.py interview` (der Entscheid zur Technik geht nach `AGENTS.md`).
- **Die pwsh-Hälfte** ist blind geschrieben und steht in
  `plans/windows-nachweis.md`.
- **Das Howto:** `doku/howto-lokal-mit-cline.md`, für den Owner, der ein
  Projekt von Hand einrichtet und nur mit Cline arbeitet: Voraussetzungen
  samt der getesteten Karten, Ordner, Installation mit den neun Fragen, die
  sechs Wege auf `lokal`, Commit, Cline mit dem Berater, eine Kaskade von
  Auftrag bis Abschluss. Dabei fiel auf, dass die Schlussmeldung von
  `install --lokal` die Schritte für Claude Code nennt (`BL-421`, offen).

**Nachweis S15:** `geteilt/tests/test_bl420_s15a_agents_statt_claude.py`, am
Stand davor rot (4 von 5; der fünfte sichert das Standard-Kit). Angepasst:
der Test aus S7e und die beiden Tests zu `interview`. Die neue Testdatei
geht mit ins Projekt: frisch gemessen 332 Dateien, 257 Testdateien, 3061
Fälle. Werkbank 2433 passed, 13 skipped; Kit-Suite 2594 passed,
rot nur `test_bl173`; `kit-test.sh` grün in 1629 s.

**Welle S15 ist fertig** (2026-12-11). Der Owner richtet das nächste Projekt
nach dem Howto ein; es wird `Feld K`. Dabei fragte er, wie lokal abgerechnet
wird: „Mir fällt gerade ein, wie wird lokal abgerechnet? kWh? Wenn ja,
Grundlage?“ Notiert als `BL-422` (offen), mit seinem Zusatz: „Die Kosten pro
kWh sollen pro lokalem Projekt bestimmt werden, Standard sind 35 Cent.“

**S15b gebaut** (`6544368`, `7e05a48`, 2026-12-11), ohne Frage an den Owner.
Beim Einrichten nach dem Howto schickte er die Ausgabe des Selbsttests: Er
brach beim Sammeln ab, weil `test_bl15` die `CLAUDE.md` verlangte, die
`--lokal` seit S15a nicht mehr anlegt (`BL-423`). Gemessen an einer frischen
Installation mit `--lokal` vor dem Fix: 2036 passed, 1010 skipped, 1 Fehler,
eben dieser. Jetzt überspringt `test_bl15` die Regeldatei dort sichtbar, und
der Selbsttest des Kits fährt `team/tests` in der Installation mit `--lokal`
(`kit-test.sh` Schritt 5d; `kit-test.ps1` Schritt 6d, blind). Die volle
Kit-Suite fand danach zwei Fehler im blind geschriebenen pwsh-Block: Er
schrieb den Lauf stumm ins Log (`BL-179`) und zog `PruefungenSoll` nicht
nach (`BL-231`). Der bash-Block hatte denselben stummen Lauf, nur mit der
Umleitung auf einer Fortsetzungszeile, an der der Wächter vorbeisah. Beide
fahren jetzt über den Mitschnitt, und der Wächter liest Fortsetzungszeilen
mit (`7e05a48`). Das Howto empfahl als Prüfbefehl `python3 -m pytest -q`;
ohne Ordner sammelt pytest auch die Tests des Kits ein, 5493 statt der
eigenen. Es nennt jetzt `python3 -m pytest -q tests` (`BL-424`; der
Installer schlägt es seit S100 vor).

**`Feld K` eingerichtet** (2026-12-11). Der Selbsttest des Installers lief
dort mit dem Fix grün (2047 passed). In derselben Installation hatte der
Owner im Prüfbefehl `tests#` getippt; der Fehler stand in sechs Dateien,
zwei davon gehören dem Kit. Auf Empfehlung installierte er neu, ohne
Selbsttest; daraus wurde `BL-424` Punkt 2. Schritt 3 des Howtos stellte
Claude auf seinen Zuruf ein („4. kannst du eben machen!“): `stack = "bash"`,
die sechs Rollen auf `lokal`, Zweck und Auslieferung in der `AGENTS.md`.

**Nachweis S15b:** `test_bl423_s15b_kit_tests_im_local_kit.py`, am Stand
davor rot (3 von 3). Eine frische Installation mit `--lokal` und Selbsttest:
Regressionstests grün (2047 passed), Werkbank grün (2432 passed), 488 s.
Kit-Suite 2598 passed, rot nur `test_bl173`; `kit-test.sh` grün in 1833 s,
Schritt 5d mit `team/tests` in der Installation mit `--lokal` (2048 passed).
README-Prüfer mit den gemessenen Zahlen grün: 3065 Fälle, 258 Testdateien,
333 Dateien. Die Suite der Werkbank lief nur in `kit-test.sh` (Schritt 5d);
ihr Code ist nicht berührt.

## S14 — Was der fünfte Plan in Bash zeigte (eingeplant am 2026-12-10)

Aus `BL-413`, auf Entscheid des Owners. `BL-414` (eine Funktion namens
`start`), `BL-409` und `BL-412` kamen später dran, in S102.

| Welle | Was | Größe |
|---|---|---|
| S14a | Der Fokus nimmt eine Naht an, die das Skript mit seiner Endung nennt (`naht: status.sh.funktion:`), und schreibt sie ohne Endung in den Plan; so in Python und Bash, nur für eine Datei aus dem Schnitt (`BL-413`) | S |
| — | Das Update von `Feld J`, dann `plan` noch einmal, am 2026-12-10; Claude liest gegen | Owner |

**S14a gebaut** (`3d1ede2`, 2026-12-10). Gefragt wurde nichts.

- **Die Naht ohne Endung:** Nennt eine Naht im Fokus eine Datei aus dem
  Schnitt mit ihrer Endung (`naht: status.sh.read_debian_version: …`), schreibt
  `planer.fokus_lesen` sie ohne Endung in den Plan
  (`naht: status.read_debian_version: …`), in Bash und in Python. Eine Endung,
  die zu keiner Datei des Schnitts passt, und jeder andere Formfehler bleiben
  Fehler; die Meldung „nicht in der Form modul.funktion: text“ bleibt, denn
  Tests aus `Feld H` halten sie fest.
- **Gegen den Halt gefahren:** In allen drei Versuchen von Plan 5 war jede der
  7 Nähte nur wegen `.sh` nicht in Form; ohne Endung sind alle in Form.

**Nachweis S14:** `geteilt/werkbank/tests/test_kit_s14a_fokus.py`, am Stand
davor rot (2 von 6; die anderen sichern, dass Fehler Fehler bleiben).
Werkbank 2433 passed, 13 skipped; Kit-Suite 2589 passed, rot nur
`test_bl173`; `kit-test.sh` grün in 1624 s.

**Welle S14 ist fertig** (2026-12-10). Offen sind noch `BL-407`, `BL-409`,
`BL-412` und `BL-414`. Es folgen das Update von `Feld J` und `plan` noch
einmal.

## S13 — Was der vierte Plan in Bash zeigte (eingeplant am 2026-12-10)

Aus `BL-410` und `BL-411`, auf Entscheid des Owners. `BL-412` (die Vorgabe
eines Programms bleibt in der Selbstprüfung stehen) und `BL-409` kamen später
dran, in S102.

| Welle | Was | Größe |
|---|---|---|
| S13a | Legt eine Stufe ein Skript neu an und ändert eine spätere seinen Startblock, ist der Startblock bis dahin ein Platzhalter: Der Test der neuen Stufe prüft nur ihre Funktionen über `source`. Der Testschreiber erfährt das vorab; ist ein Test aus einem Grund rot, den das Programm selbst erkennt, urteilt keine Runde, der Test wird neu geschrieben (`BL-410`) | S |
| S13b | Kein Befehl aus einer Zeichenkette: `plan` weist eine Vorlage ab, die `eval` nutzt oder `bash -c` mit einer Variable (`BL-411`) | S |
| — | Das Update von `Feld J`, dann `plan` noch einmal, am 2026-12-10; Claude liest gegen | Owner |

**S13a und S13b gebaut** (`d51021e`, 2026-12-10). Gefragt wurde nichts.

- **Der Platzhalter:** Legt eine Stufe in Bash ein Skript neu an und ändert
  eine spätere seinen Startblock (`planer._platzhalter`), ist ihr Test rot,
  ohne dass er läuft, wenn er ein Skript als Prozess startet
  (`planer.ablauf_fehler`). Eine Stufe, die einen Startblock ändert, prüft den
  Ablauf weiter, auch wenn eine spätere ihn noch einmal ändert; so bleibt eine
  Verdrahtung nach der anderen prüfbar.
- **Vorab:** Den ersten Test einer Stufe schreibt der Testschreiber mit dem
  Satz aus `planer.ablauf_hinweis` unter `=== DER STARTBLOCK ===`, für einen
  Platzhalter und für eine Stufe ohne Startblock (S12a). Der Plan 4 hätte
  ihn für die Stufen 1, 2, 3 und 5 gebracht.
- **Kein Urteil für einen mechanischen Grund:** Erklärt `ablauf_fehler` einen
  roten Test, eigenen oder früheren, fragt `selbst` keine Runde; das Urteil
  ist Test, der Grund dessen Satz, und die Runde zählt. Im Plan 4 brauchte
  jede der beiden Runden rund sechs Minuten und urteilte falsch.
- **Kein Befehl aus einer Zeichenkette:** `plan` weist eine Vorlage ab, in der
  `eval` an der Stelle eines Befehls steht oder `bash -c` und `sh -c` eine
  Variable als Befehl bekommen (`bashteile.befehle_aus_ketten`), mit der Regel
  aus S10a. Die Karte „Umgebung und Attrappen“ nennt es.
- Die Vorgaben an Testschreiber und Runde und die Karte „Tests mit pytest“
  sagen es (die Karte jetzt 1.484 Token; der Satz, dass ein Pfad aus dem
  Arbeitsordner nur aus der Wurzel läuft, fiel als Doppel der Regel weg).
- **Gegen den abgebrochenen Plan gefahren:** gemeldet genau der Test von
  Stufe 1 und `eval` in Stufe 2; die Tests der Stufen 2 bis 4 passen.

**Nachweis S13:** `geteilt/werkbank/tests/test_kit_s13a_platzhalter.py`, am
Stand davor rot (6 von 7; der siebte sichert die erlaubten Fälle), und
`geteilt/werkbank/tests/test_kit_s13b_eval.py`, am Stand davor rot (4 von 4).
Werkbank 2427 passed, 13 skipped; Kit-Suite 2589 passed, rot nur
`test_bl173`; `kit-test.sh` grün in 1624 s.

**Welle S13 ist fertig** (2026-12-10). Offen sind noch `BL-407` (der Kopf
eines Bash-Skripts), `BL-409` (die Karten setzen `sudo` voraus) und `BL-412`
(die Vorgabe eines Programms in der Selbstprüfung). Es folgen das Update von
`Feld J` und `plan` noch einmal.

## S12 — Was der dritte Plan in Bash zeigte (eingeplant am 2026-12-09)

Aus `BL-408`, auf Entscheid des Owners. `BL-409` (die Karten setzen `sudo`
voraus) kam später dran, in S102; der Auftrag von Kaskade 1 nannte die Zeile
mit `su` schon selbst.

| Welle | Was | Größe |
|---|---|---|
| S12a | Ein Test startet ein Skript nur als Prozess, wenn seine Stufe einen Startblock anlegt oder ändert; sonst prüft er ihre Funktionen über `source`. Die Regel in der Vorgabe des Testschreibers, in der Karte „Tests mit pytest“ und in der Runde für frühere Tests; die Prüfung in der Selbstprüfung von `plan` (`BL-408`) | S |
| — | Das Update von `Feld J`, dann `plan` noch einmal mit dem geschärften Auftrag, am 2026-12-10; Claude liest gegen | Owner |

**S12a gebaut** (`be952c3`, 2026-12-09). Gefragt wurde nichts.

- **Die Regel:** Legt eine Stufe in Bash keinen Startblock an und ändert keinen
  (ihr Code hat keinen Teil `start`), ist ihr Test rot, ohne dass er läuft,
  wenn eine Testfunktion ein Skript als Prozess startet
  (`planer.ablauf_fehler`). Was ein Prozess ist, findet `bashteile.prozesse`
  im Syntaxbaum des Tests: eine Liste, die mit `bash` oder `sh` beginnt, ohne
  `-c` und `-n` dahinter, in einer Funktion, die eine Testfunktion erreicht.
  Ein Helfer `_lauf`, den kein Test ruft, zählt nicht. Die Prüfung steht in
  `pruefe_stufe`, so gilt sie auch für jede neue Fassung eines Tests.
- **Der Testschreiber erfährt, warum:** Schreibt er einen Test neu und ist der
  rot, bekommt er den Kern der Ausgabe (`planer._rot_kern`: die Zeilen mit
  `FAILED`, `ERROR` und `E`), nicht nur „gegen die Vorlagen rot“. Im dritten
  Plan blieben so drei Fassungen blind rot. Muss ein früherer Test einer
  Stufe ohne Startblock neu, sagt der Zusatz es ihm gleich.
- Die Vorgaben an Testschreiber und Runden in Bash und die Karte „Tests mit
  pytest“ sagen es (die Karte jetzt 1.480 Token).
- **Gegen den abgebrochenen Plan gefahren:** Die Prüfung meldet genau den
  Test von Stufe 2; die Stufen 1, 3 und 4 passen.
- Der Planlauf aus S11b gab Stufe 2, die nur eine Funktion ändert, einen
  Prozesstest; er prüft dort jetzt nur die Funktion.

**Nachweis S12a:** `geteilt/werkbank/tests/test_kit_s12a_ablauf.py`, am Stand
davor rot (5 von 5). Werkbank 2416 passed, 13 skipped; Kit-Suite 2589 passed,
rot nur `test_bl173`; `kit-test.sh` grün in 1631 s.

**Welle S12 ist fertig** (2026-12-09). Offen sind noch `BL-407` (der Kopf
eines Bash-Skripts) und `BL-409` (die Karten setzen `sudo` voraus). Am
2026-12-10 folgen das Update von `Feld J` und `plan` noch einmal.

## S11 — Was der zweite Plan in Bash zeigte (eingeplant am 2026-12-09)

Aus `BL-403` bis `BL-406`, auf Entscheid des Owners. Gefragt wird nur, was
blockiert. `BL-407` (der Kopf eines Bash-Skripts) bleibt offen.

| Welle | Was | Größe |
|---|---|---|
| S11a | Der Selbsttest eines ganz lokalen Projekts: Ein Ledger mit 0 USD ist kein Fehler (`BL-403`) | S |
| S11b | Ein Test ersetzt jede Quelle: Die Selbstprüfung von `plan` weist einen Test ab, der eine Umgebungsvariable setzt, die kein Skript liest, und lässt in der Wegwerf-Kopie die Vorgabe jeder Datei-Quelle ins Leere zeigen (`BL-404`) | M |
| S11c | Karten, die nicht abgeschrieben werden: das Präfix des Projekts in der Vorgabe, die Namen der Karten als Beispiele gekennzeichnet, kein Label vor einer Zeile zum Kopieren; die Karte zum Titel der Stufe zuerst (`BL-405`, `BL-406`) | M |
| — | Das Update von `Feld J`, dann `plan` noch einmal mit dem lokalen Modell, am 2026-12-10 (kein Lauf über Mitternacht); Claude liest gegen | Owner |

**S11a gebaut** (`5bcf634`, 2026-12-09). Gefragt wurde nichts.

- `test_bl29` verlangt eine Summe größer als 0 nur, wenn eine Zeile des
  Ledgers mehr als 0 USD trägt; ein ganz lokales Projekt bucht nur Zeilen
  mit 0 USD.

**Nachweis S11a:** der neue Fall
`test_ein_ledger_nur_mit_lokalen_laeufen_summiert_null`, am Stand davor rot;
grün auch gegen eine Kopie des Ledgers von `Feld J`. 3056 Fälle, gemessen an
einer frischen Installation. Kit-Suite 2589 passed, rot nur `test_bl173`;
Werkbank 2388 passed, 13 skipped.

**Nebenbei** (`511c286`): Seit Welle S8 stand in sieben Kit-Dateien der Name
des Projekts von `Feld J` — als Beispielskript in vier Testdateien der
Werkbank, in zwei Kommentaren und in einem Satz des CHANGELOG. Das Beispiel
heißt jetzt `haus-assistent`.

**S11b gebaut** (`be26f20`, 2026-12-09). Gefragt wurde nichts.

- **Die eigentliche Ursache:** Im `plan` ist noch nichts gebaut. Der
  Testschreiber von Stufe 2 sah das Skript aus Stufe 1 also nicht und riet den
  Namen der Variable. Jetzt bekommt er die Dateien, wie die Vorlagen der
  früheren Stufen sie hinterlassen (`planer.stand_vor`; `abnahme_lokal` und
  `anfrage_test` mit `stand`), beim ersten Test einer Stufe und beim neuen
  nach einer Runde.
- **Die Selbstprüfung in Bash** (`selbstpruefung.gruen`): Ein Test, der eine
  Umgebungsvariable setzt, die kein Skript liest, ist rot; die Ausgabe nennt
  sie und die Variablen, die die Skripte lesen (`bashteile.fremde_variablen`;
  welche ein Test setzt, liest `gesetzte_variablen` aus seinem Syntaxbaum,
  ohne die der Maschine). Vor dem Lauf zeigt in der Wegwerf-Kopie die Vorgabe
  jeder Datei-Quelle ins Leere (`bashteile.ins_leere`: `/…`, `~` und `$HOME`
  werden zu `…/nicht-die-echte-maschine/…`). Ein Test, der eine Quelle nicht
  ersetzt, ist dort rot. Programme wie `apt` bleiben, ein Test ersetzt sie auch
  über `PATH`.
- Die Vorgaben an Testschreiber und Runden in Bash sagen es.
- **Gegen den verworfenen Plan gefahren:** Mit der neuen Selbstprüfung sind
  genau die Stufen 2 bis 4 rot, mit „Der Test setzt WERKZEUG_OS_RELEASE, aber
  kein Skript liest diese Umgebungsvariable. Die Skripte lesen:
  WERKZEUG_OS_RELEASE_FILE, …“.

**Nachweis S11b:** `geteilt/werkbank/tests/test_kit_s11b_quellen.py`, am Stand
davor rot (12 von 14; die zwei grünen sind Wächter, die vorher und nachher
gelten). Werkbank 2402 passed, 13 skipped; Kit-Suite 2589 passed, rot nur
`test_bl173`.

**S11c gebaut** (`fa3e013`, 2026-12-09). Gefragt wurde nichts.

- **Das Präfix des Projekts:** `wissen.praefix` nimmt den Namen des
  Projektordners (aus `haus-assistent` wird `HAUS_ASSISTENT_`; Umlaute
  umschrieben, vor einer Ziffer vorn ein `_`). `plan` und der Testschreiber
  setzen es in die Karten ein (`wissen.abschnitt`, mit einem Satz, der es
  nennt) und in die Vorgaben (`planer.vorgaben` mit `wurzel`, rückwärtsgleich).
  Die Vorgabe der Vorlage in Bash verlangt es als Regel.
- **Die Karte zum Titel:** `wissen.auswahl` mit `titel` nimmt zuerst die
  Karten, deren Stichworte im Titel der Stufe stehen (`wissen.im_titel`, mehr
  Treffer zuerst); `plan` gibt den Titel mit. Nachgerechnet an Stufe 4 aus
  `Feld J`: „Befehle zum Kopieren“ kommt als erste Karte, ohne Titel gar
  nicht. Der Testschreiber bekommt wie bisher die Karte zu den Tests immer.
- **Die Karten:** „Befehle zum Kopieren“ verbietet jedes Label vor dem
  Befehl, auch wenn die anderen Zeilen eins tragen; „Umgebung und Attrappen“
  nennt das Präfix; „Tests mit pytest“ nimmt die Namen aus dem Skript (jetzt
  1.485 Token). Beide Indizes erklären `WERKZEUG_`.
- Die Tests aus S8b1, S9a und S9b, die Anfragen wörtlich vergleichen, rechnen
  jetzt mit Präfix und Titel.

**Nachweis S11c:** `geteilt/werkbank/tests/test_kit_s11c_karten.py`, am Stand
davor rot (9 von 9). Werkbank 2411 passed, 13 skipped; Kit-Suite 2589 passed,
rot nur `test_bl173`; `kit-test.sh` grün in 1627 s.

**Welle S11 ist fertig** (2026-12-09). `BL-407` (der Kopf eines Bash-Skripts)
bleibt offen. `Feld J` steht auf dem neuen Stand; es folgt `plan` noch einmal.

## S10 — Was der erste Plan in Bash zeigte (eingeplant am 2026-12-09)

Aus `BL-399` bis `BL-402`, auf Entscheid des Owners. Gefragt wird nur, was
blockiert.

| Welle | Was | Größe |
|---|---|---|
| S10a | Bash prüfbar: der Startblock im Wächter `if [[ "${BASH_SOURCE[0]}" == "$0" ]]`, damit ein Test ein Skript laden und eine Funktion rufen kann (Karten „Gerüst“ und „Tests“, Vorgaben an Planer und Testschreiber); der Testschreiber bekommt Karten, „Tests mit pytest“ immer; eine Regel in der Vorgabe der Vorlage und eine Prüfung in `plan` gegen ein Programm samt Argumenten in einer Variable; im Briefing des Beraters Befehle für Läufe mit dem Modell mit `env -u OPENROUTER_API_KEY` und jede Zeile mit `echo "Exit $?"` (`BL-400` bis `BL-402`) | L |
| S10b | Die Selbstprüfung von `plan` fährt die Tests der früheren Stufen gegen die Vorlagen bis zur jetzigen; ist einer rot, entscheidet eine Runde: die Vorlage dieser Stufe oder der frühere Test, den dann der Testschreiber neu schreibt (`BL-399`) | M |
| — | `plan` in `Feld J` noch einmal, mit dem lokalen Modell; Claude liest gegen | Owner |

**S10a gebaut** (`1994ab8`, 2026-12-09). Gefragt wurde nichts.

- **Der Wächter:** `bashteile.WAECHTER`, also
  `if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then`. Die Vorgabe der Vorlage
  verlangt ihn bei `neu`, die Karte „Gerüst“ für jeden Startblock, und jedes
  Beispiel der Bash-Karten trägt ihn. Ein Test lädt das Skript mit `source`
  und ruft eine Funktion, ohne dass der Ablauf läuft; der Startblock bleibt
  für `bashteile` alles nach der letzten Funktion.
- **Keine Befehle in Zeichenketten:** die Regel in der Vorgabe (nur das
  Programm in der Variable, gequotet gerufen, Argumente und Umleitungen im
  Aufruf) und in den Karten „Umgebung“ und „Quoting“.
  `bashteile.befehle_in_variablen` findet eine ungequotete Variable als
  Befehl — am Zeilenanfang, nach `;`, `&`, `|`, `(`, `{`, `$(` und den
  Schlüsselwörtern, auch hinter `LC_ALL=C` —, ohne Heredocs und Kommentare;
  `vorlage_lesen` weist die Vorlage ab. Am verworfenen Plan fände sie alle
  drei Stellen, am Einstieg von `Feld J` keine. `shellcheck` meldet so etwas
  nicht.
- **Der Testschreiber bekommt Karten** (`abnahmetest._wissen`,
  `wissen.auswahl` mit `pflicht`): die Karte zu den Tests immer, dazu
  passende nach den Stichworten der Aufgabe, höchstens drei, vor dem Zusatz
  einer Runde; in Bash wie in Python. Seine Vorgabe für Bash: ein Baustein
  über `source` und den Aufruf der Funktion, der Ablauf als Prozess, eine
  Attrappe für jede Quelle, nie die echte Maschine. `test_bl19` aus `Feld H`
  hielt die Anfrage ohne Karten fest; er erwartet sie jetzt mit.
- **Das Briefing des Beraters:** Befehle, die das Modell laden, ohne
  `OPENROUTER_API_KEY`, und jede Befehlszeile mit der Exit-Zahl, für bash
  und pwsh genannt.
- Die Karte „Tests mit pytest“ hat jetzt 1.466 Token, knapp unter der Grenze.

**Nachweis S10a:** `geteilt/werkbank/tests/test_kit_s10a_bash_pruefbar.py`,
am Stand davor rot (20 failed). Werkbank 2382 passed, 13 skipped; Kit-Suite
2588 passed, rot nur `test_bl173`; `kit-test.sh` grün in 1653 s.

**S10b gebaut** (`1453d2d`, 2026-12-09). Gefragt wurde nichts.

- `planer.pruefe_frueher` fährt nach dem grünen eigenen Test die Tests der
  Stufen 1 bis n−1 gegen die Vorlagen bis n, je in einer Wegwerf-Kopie; der
  erste rote zählt, eine Stufe ohne Test nicht.
- Die Runde (`RUNDE_FRUEHER`, für Bash `RUNDE_FRUEHER_BASH`,
  `anfrage_runde_frueher`): „Vorlage“ ersetzt den Text dieser Stufe; „Test“
  lässt den Testschreiber den früheren Test neu schreiben, mit Grund, altem
  Test und roter Ausgabe. Er muss gegen seine Stufe und gegen die Vorlagen bis
  zu dieser grün sein, sonst steht der alte wieder da. Die Runde zählt bei der
  prüfenden Stufe.
- Ohne roten früheren Test ist der Weg der alte; die Tests aus K32 und der
  ganze Lauf in Bash aus S8b1 laufen unverändert.

**Nachweis S10b:** `geteilt/werkbank/tests/test_kit_s10b_selbst_frueher.py`,
am Stand davor rot. Werkbank 2388 passed, 13 skipped; Kit-Suite 2588 passed,
rot nur `test_bl173`; `kit-test.sh` grün in 1652 s.

**Welle S10 ist fertig** (2026-12-09). Es folgt das Update von `Feld J`, dann
`plan` noch einmal.

## S9 — Wissen je Sprache (eingeplant am 2026-12-08)

Aus `BL-397`. Der Maßstab ist das Ziel des Owners, korrigiert: mindestens gute
bis sehr gute Qualität, gleich welches Modell schreibt. Die Karten sagen darum
nicht, was eine Sprache alles kann, sondern wie im Kit in ihr programmiert
wird; eine Prüfung im Bau hält die Untergrenze (S9c).

**Vorschlag** — gefragt wird nur, was blockiert:

- Je Sprache ein Ordner `geteilt/werkbank/wissen/<sprache>/`: ein Index
  (je Karte eine Zeile: Thema, Stichworte, Datei) und Karten mit je einem
  Thema, jede unter rund 1.500 Token, je mit Regel, Beispiel und dem, was
  man nicht tut. `install --lokal` legt sie nach `team/werkbank/wissen/`, das
  Update hält sie aktuell.
- `werkbank.py wissen [<sprache> [<thema>]]`: die Sprachen, der Index einer
  Sprache oder eine Karte — der Berater schlägt so nach, nie den ganzen
  Ordner; sein Briefing sagt es.
- `plan` legt in die Anfrage nach der Vorlage die Karten, deren Stichworte im
  Auftrag und in der Stufe stehen, höchstens drei und unter einer festen
  Grenze an Token.
- Ein Test prüft jede Karte: Größe, Eintrag im Index, und jedes Codebeispiel
  ihrer Sprache besteht die Syntaxprüfung (`bash -n`, Python übersetzt).

| Welle | Was | Größe |
|---|---|---|
| S9a | Die Mechanik (Ordner, Index, `wissen`, Installation, Briefing, `plan`) und die Karten für Bash | L |
| S9b | Die Karten für Python | M |
| S9c | Die Mindestqualität im Bau: `shellcheck` für Bash, `ruff` für Python — ein Befund ist ein gescheiterter Versuch, das Modell bekommt ihn; ohne Werkzeug sagt es das Log. Auf der Maschine fehlen beide (2026-12-08; `shellcheck` 0.10.0 liegt in Debian) | M |

Danach bekommen Dart/Flutter, das Frontend und PowerShell ihre Karten mit
ihrer Welle. Empfehlung an den Owner: Das nächste Gespräch in `Feld J` und
`architekt plan` erst nach S9a, damit der erste Plan in Bash schon mit den
Karten entsteht.

**S9a gebaut** (`24019aa`, 2026-12-09). Gefragt wurde nichts. Was der Bau
entschied:

- **Die Karten:** je Sprache `geteilt/werkbank/wissen/<sprache>/`, darin
  `index.md` (eine Tabelle `| Thema | Stichworte | Datei |`) und die Karten.
  Eine Karte beginnt mit `# <Thema>` wie im Index, hat die Abschnitte
  `## Regel`, `## Beispiel` und `## Nicht so` und höchstens 1.500 Token nach
  dem Schätzer der Werkbank. Jedes Codebeispiel nennt seine Sprache im Zaun;
  `bash` besteht `bash -n`, `python` den Übersetzer. Was man nicht tut,
  steht als Text mit Code in Backticks, nicht als Codeblock: Jeder Block ist
  ein gutes Beispiel, und S9c kann ihn mit `shellcheck` und `ruff` prüfen.
- **Die Karten für Bash:** Gerüst eines Skripts (nach `bashteile`), Quoting,
  Fehler und Exit-Codes, Eingaben und Optionen, Umgebung und Attrappen,
  Dateien und Text, Befehle zum Kopieren, Tests mit pytest, Stil, Fallen; 694
  bis 1.130 Token. Die Beispiele heißen `werkzeug`, nicht wie ein Feld; Ziel
  ist Bash ab 4.4.
- **Die Auswahl** (`wissen.auswahl`): je Stichwort einer Karte, das in der
  Stufe steht (Schnitt: Titel, `neu:` oder `aendern:`, `funktion:`,
  `inhalt:`), zwei Punkte, je Stichwort im Auftrag einen. Ein Stichwort zählt
  am Anfang eines Worts, groß oder klein. Höchstens drei Karten mit Punkten,
  bei Gleichstand in der Folge des Index, zusammen höchstens 4.500 Token.
- **In der Anfrage nach der Vorlage** stehen die Karten gleich nach der
  Vorgabe, vor dem Auftrag, unter `=== WISSEN ===`, mit den Ordnern des
  Projekts (`_mit_ordnern`). Ohne Karten ist die Anfrage Zeichen für Zeichen
  wie vorher. Passt sie mit Karten nicht ins Fenster, fällt die letzte weg,
  und stderr nennt es; der Plan hält nie an den Karten. Die Annahmen des Plans
  nennen die Karten je Stufe, als Spur für das Gegenlesen.
- **Nicht in S9a:** Die Runde der Selbstprüfung und der Testschreiber bekommen
  keine Karten; die Runden des Wortlauts schon, sie wiederholen die Anfrage
  nach der Vorlage.
- **Das Verb:** ohne Wert die Sprachen mit der Zahl ihrer Karten, mit Sprache
  der Index, mit Thema die Karte (die Datei mit oder ohne `.md` oder das
  Thema). Unbekanntes endet mit Exit 2 und nennt, was es gibt, bei einem
  Stichwort auch die Karten, die es tragen; ein kaputter Index endet mit
  Exit 3.
- **Installation:** `install.sh` und `install.ps1` (blind) legen jede Karte
  nach `team/werkbank/wissen/<sprache>/`; `kit_stand.kit_dateien` kennt sie,
  und das Update setzt eine geänderte zurück und sichert sie. Eine Karte, die
  das Kit entfernt, bleibt im Projekt liegen, wie eine entfernte `.py`.
- **Das Briefing des Beraters:** Für die Schnittstelle schlägt er nach; erst
  der Index, dann die eine Karte, die passt, nie den ganzen Ordner. `TEAM.md`
  nennt das Wissen bei der Werkbank; `test_kit_s5a` kennt das neue Verb.

**Nachweis S9a:** `geteilt/werkbank/tests/test_kit_s9a_wissen.py` (35) und
`geteilt/tests/test_bl397_s9a_wissen_je_sprache.py` (3), am Stand davor rot.
Schnelle Prüfer grün; README nach einer frischen Installation: 3055 Fälle,
256 Testdateien, 331 Dateien. Kit-Suite 2588 passed, rot nur `test_bl173`;
Werkbank 2277 passed, 12 skipped; `kit-test.sh` grün in 1645 s, in der
Installation mit `--lokal` die Werkbank 2277 passed. Der erste Lauf von
`kit-test.sh` brach ab: Der Owner hatte sich versehentlich abgemeldet
(Strg+Alt+Entf in GNOME meldet nach 60 Sekunden ab). Er hat die
Tastenkombination abgestellt; der zweite Lauf war grün.

**Für S9c schon gelesen** (2026-12-09): `shellcheck` findet in den Beispielen
der Bash-Karten nichts, auch auf der Stufe `style`. `ruff` 0.17.6 prüft schon
ohne Konfiguration mehr als früher (die Ordnung der imports, `check` bei
`subprocess.run`); S9c legt die Regeln darum selbst fest. Vorschlag:
`shellcheck -S info` (darin das Quoting, SC2086) und `ruff check --isolated`
mit `E4`, `E7`, `E9`, `F` und `B` ohne `B905`. Es zählt nur, was die
Änderung neu hineinbringt, sonst scheitert jede Stufe an altem Code. Die Tests
nehmen Attrappen über `WERKBANK_SHELLCHECK` und `WERKBANK_RUFF`; so bleibt die
Suite gleich, ob die Werkzeuge auf der Maschine liegen oder nicht.

**S9b gebaut** (`30a9972`, 2026-12-09). Gefragt wurde nichts.

- **Zehn Karten für Python:** Gerüst eines Moduls, Fehler und Ausnahmen,
  Eingaben und Optionen (`argparse`), Dateien und Pfade, Programme und
  Umgebung, Daten und Typen, Text und Ausgaben, Tests mit pytest, Stil,
  Fallen; 739 bis 1.044 Token. Sie folgen den Regeln, die `plan` dem Modell
  für Python gibt (auf oberster Ebene Docstring, imports, Namen und der
  Startblock `if __name__ == "__main__":`; typografische Zeichen nur als
  Escape; Zeilen bis 120 Zeichen), und dem Testschreiber (`import <modul>`,
  Fixtures in `tests/conftest.py`).
- **Quellen für Attrappen** sind in Python Konstanten oben im Modul, gelesen
  beim Aufruf (`datei = datei or OS_RELEASE`); der Test setzt sie mit
  `monkeypatch`. Ein Vorgabewert eines Parameters bände sie beim Laden — die
  Karte „Fallen“ sagt es.
- `test_kit_s9b` prüft die Python-Beispiele gegen die Regeln der Vorlage
  (`selbstpruefung.oberste`) und jede Karte jeder Sprache auf Zeilen bis 120
  Zeichen.
- **Im Nachweis gefunden:** Die ganze Suite der Werkbank fand einen Test aus
  `Feld H` (`test_hm200`), der `plan_text` mit Stufen ohne `funktionen` und
  `inhalt` ruft; mit Karten für Python fragte die Zeile der Annahmen danach.
  `_wissen` nimmt fehlende Felder jetzt als leer.
- **Mit den echten Werkzeugen gegengeprüft:** Alle Beispiele beider Sprachen
  bestehen `shellcheck` und `ruff` mit den Regeln, die S9c vorschlägt. Drei
  Aufrufe von `subprocess.run` tragen dafür ein ausdrückliches `check=False`.

**Nachweis S9b:** `geteilt/werkbank/tests/test_kit_s9b_wissen_python.py`, am
Stand davor rot. Schnelle Prüfer grün, die Zahlen im README unverändert
(3055 Fälle, 256 Testdateien, 331 Dateien). Kit-Suite 2588 passed, rot nur
`test_bl173`; Werkbank 2331 passed, 12 skipped; `kit-test.sh` grün in 1650 s,
in der Installation mit `--lokal` die Werkbank 2331 passed.

**S9c gebaut** (`e354dcd`, 2026-12-09). Gefragt wurde nichts; vorher hatte der
Owner beide Werkzeuge installiert (oben, „Fragen an den Owner — vor S9c“).

- **Die Tabelle der Sprachen** (`wege.SPRACHEN`) hat ein Feld `guete`: das
  Programm und seine festen Regeln. Bash: `shellcheck --shell=bash
  --severity=info --format=gcc`. Python: `ruff check --isolated --no-cache
  --output-format=concise --select=E4,E7,E9,F,B --ignore=B905
  --target-version=py311`. Das Programm nennen `WERKBANK_SHELLCHECK` und
  `WERKBANK_RUFF`, sonst kommt es aus dem PATH. pwsh bekommt mit `BL-387` eine
  weitere Zeile.
- **`guete.py`** (neu) liest beide Formate und zählt nur, was eine Änderung
  neu hineinbringt: Ein Befund gilt als alt, wenn die Datei vor der Stufe
  einen mit derselben Regel, Meldung und Zeile hatte, auch wenn er
  weitergerutscht ist. Fehlt das Werkzeug, endet es mit eigenem Fehler (Code
  nicht 0 oder 1) oder nicht in 120 s, gibt es einen Hinweis und keinen
  Befund.
- **In `bau`** läuft die Prüfung nach `bash -n` und vor den Abnahmetests. Ein
  neuer Befund ist ein gescheiterter Versuch: „Mindestqualität, neu durch
  diese Änderung: shellcheck src/status.sh: Zeile 5: SC2086 …“, je Datei
  höchstens zehn. Ohne Werkzeug sagt das Log `[bau] guete uebersprungen:
  shellcheck fehlt`, und `bau` baut wie bisher.
- **Nicht in S9c:** `plan` prüft die Vorlagen nicht mit den Werkzeugen; ein
  Befund in einer Vorlage zeigt sich erst im Bau, und das Modell bessert ihn
  dort nach.
- **Die Tests** fahren die Werkzeuge der Maschine nicht: Eine Fixture in
  `conftest.py` setzt beide ins Leere. Die Fälle mit Befund nehmen eine
  Attrappe von `shellcheck` (unter Windows übersprungen, ein Skript mit
  Shebang), dazu Fälle mit den echten Werkzeugen, wo sie liegen, und jedes
  Beispiel der Karten muss die Mindestqualität seiner Sprache bestehen.

**Nachweis S9c:** `geteilt/werkbank/tests/test_kit_s9c_guete.py` (30), am
Stand davor rot. Schnelle Prüfer grün, die Zahlen im README unverändert.
Kit-Suite 2588 passed, rot nur `test_bl173`; Werkbank 2361 passed, 12
skipped; `kit-test.sh` grün in 1653 s, in der Installation mit `--lokal` die
Werkbank 2361 passed.

**Welle S9 ist fertig** (2026-12-09): Die Werkbank bringt Wissen je Sprache
mit und hält im Bau eine Untergrenze. `BL-397` ist abgetragen; die nächsten
Sprachen bringen ihre Karten und ihr Werkzeug mit ihrer Welle (`BL-387`,
`BL-395`, `BL-396`).

## S1 — Der Bau lokal (gebaut am 2026-12-06)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`) und im
Archiv bei `BL-352`. Was der Vertrag offen ließ und beim Bau entschieden
wurde — S2 baut darauf auf:

- Ein Trailer `*-USD:` heißt „entfernt gebaut", auch bei 0 USD; die Werkbank
  schreibt ihn nur auf dem entfernten Weg. Der Betrag zählt im Split unter
  `api`: Abgerechnetes Geld ist kein Abo-Gegenwert. Ohne Trailer bleibt ein
  Lauf `lokal` mit 0 USD; die Kosten eines gescheiterten entfernten Laufs
  stehen damit nur im Bericht des Programms.
- Die Ausgabe des Programms liegt neben dem Log als `.ausgabe`. Ein Abbruch
  (Strg+C, SIGTERM) reicht das Signal an die Prozessgruppe weiter, räumt sie
  nach 30 s hart ab, lässt den Stub stehen und endet mit 130. Unter Windows
  ist das nicht gefahren (CTRL_BREAK, dann `taskkill /T`).
- Der CHANGELOG-Eintrag lautet „- Stufe N (lokal gebaut, Kurzhash):
  Betreff", der Betreff ohne `feat(stufeN): `, ans Ende von `### Added` im
  `[Unreleased]`-Block; Abschnitt und Block werden dort angelegt, wo sie
  fehlen. Steht seit dem Stand vor der Stufe schon ein Eintrag im Block, kommt
  kein zweiter. Scheitert der Commit, steht die Datei wie vorher, und
  `BL-369` meldet die Lücke.
- Die Liste fremden Eigentums der Prüfrollen heißt `TEAM_PLAN_ORDNER_FREMD`
  (Bestand plus `*/stufe-*/*` bei `lokal`). Sie gilt auch für Axel.
- Die Startprüfung druckt im Normalfall nichts Neues (`BL-14`); den Weg nennt
  die Schlusszeile von `vollautomatik --pruefen` und die Kopfzeile von
  Phase 1. Exit 2 einer Programm-Stufe kann nach schon gebauten Stufen
  kommen; die Vollautomatik sagt deshalb „Ralph hat die Stufe nicht
  begonnen".

## S2 — Die Prüfrollen lokal (gebaut am 2026-12-06)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`) und bei
`BL-354` im Backlog. Vor dem Bau ist der Entwurf gegen die Werkbank in `Feld H`
nachgelesen (`src/sweep.py`, `src/frank.py`, `src/axel.py`, `src/werkbank.py`,
Stand `42641a3`). Festgezogen wurde, was dort anders lag — S3 und die
Abnahmekaskade bauen darauf auf:

- **Die Token:** Die Werkbank schreibt sie nicht in Commits, sondern je Anfrage
  in ihr Protokoll (`notizen/protokoll.jsonl`: `modell`, `prompt_token`,
  `ausgabe_token`, `denk_token`). Nur Franks Fix-Commit trägt Trailer, und
  die zählen den Testschreiber nicht. Das Kit zählt deshalb, was ein Lauf an
  `TEAM_PROGRAMM_PROTOKOLL` anhängt (Default die Datei der Werkbank); nur ohne
  Protokoll die Trailer — beides zusammen zählte den Bau doppelt. Ein Modell
  `openrouter/…` im Protokoll heißt `team_weg` `entfernt`, aber einen Betrag
  kennt nur der Trailer `*-USD`; ein Sweep über OpenRouter
  (`WERKBANK_OPENROUTER`) steht damit mit 0 USD als entfernt im Log. Was das
  im local kit heißt, klärt S3.
- **Die Ausgänge:** wie im Entwurf, mit drei Abweichungen. Frank lokal setzt
  bei Exit 6 **und 7** den Status selbst — auf `an Axel übergeben`, nach einem
  Fix-Plan auf `an Mensch eskaliert`. Exit 6 folgt deshalb dem Status (an
  Axel: 1, an den Menschen: 46). Exit 7 heißt nach dem Entscheid „an den
  Menschen“ (46): Wo das Programm den Fund an Axel gab, setzt das Kit den
  Status auf `an Mensch eskaliert` und committet ihn
  (`docs(beute): … (Frank lokal Exit 7, Kit-BL-354)`); ebenso bei Axel, dessen
  Exit 7 den Status stehen lässt. Axel lokal endet mit Exit 0 auch bei
  `an Mensch eskaliert` (Ursache im Fund) und bei `überholt (Doppel …)` — das
  erste wird 46, das zweite 0. Exit 3 der Werkbank heißt bei Frank 5, bei den
  anderen 2; Exit 2 bleibt 2. Kein Versuchszähler: Die Werkbank gibt nach
  einem Fehlschlag sofort weiter, nicht nach dreien.
- **Der Stand der Sweeps:** wie im Entwurf. Ohne `.harry-state` beginnt der
  lokale Sweep beim Commit, der den Plan anlegte (so die Startsequenz in `Feld
  H`), nicht bei der ganzen Geschichte; die Werkbank kennt keinen Sweep ohne
  Stand. Nach Exit 7 zählt der Sweep als gelaufen (Entscheid), der Stand wird
  gesetzt, und die Zeile „an Max“ steht im Abschlussbericht: Die Zeilen
  `Punkt <i>: …` des Programms stehen im Log als `ABDECKUNG <i>: …`, die
  `kosten.py abdeckung` liest. Einen zweiten Durchgang mit eigenem Fokus
  (`TEAM_REDTEAM_FOCUS_2`) gibt es lokal nicht; die Startprüfung warnt.
- **Der Guard:** Die Werkbank committet selbst, der Guard von heute rollte
  danach einzelne Pfade zurück und ließe einen schmutzigen Baum, an dem die
  nächste Rolle mit Exit 3 scheitert. Lokal prüft das Werkzeug deshalb die
  Commits des Laufs: jeder Pfad in der Zone (Harry, Marv und Axel: Test- und
  Plan-Ordner), keine Quelle und kein Ziel der Abnahmetests des aktiven Plans,
  ein sauberer Baum — sonst 47, nichts zurückgerollt. **Axel lokal hat damit
  die Zone des Red Teams statt nur des Plan-Ordners:** Die Werkbank schreibt
  einen Test neu, wenn die Ursache dort liegt (Bestandstest unter `tests/`),
  und prüft ihn an Franks Versuchen. Die Abnahmetests einer Kaskade schützt
  die Werkbank selbst nur bei Plänen `team-kaskade-*`; das Kit prüft sie für
  jeden Plan.
- **Die festen Pfade:** `src/`, `tests/`, `plans/`, `plans/beutebuch.md`,
  `plans/ermittlungsakten/`, `CHANGELOG.md` mit `### Fixes` im
  `[Unreleased]`-Block (sonst bricht Frank lokal jeden Fund mit Exit 3 ab),
  `fix(uat):` als Präfix von Franks Fix-Commit und `notizen/` in der
  `.gitignore` (sonst ist der Baum nach jedem Lauf schmutzig). Die
  Startprüfung und das Werkzeug lehnen ein abweichendes Projekt ab (Exit 2).
  Die Werkbank findet das Beutebuch-Werkzeug des Kits relativ zu sich
  (`<src>/../team/tools/beutebuch.py`) — sie muss unter `src/` des Projekts
  liegen, wie in `Feld H`.
- **`BL-364`:** Die Regeldateien erreichen das Programm nicht, die Länge bindet
  lokal nichts. Der Wächter über die zwei Fassungen je Rolle braucht beide
  Texte im Kit; die kurzen liegen bis S5 (b) in der Werkbank. Er gehört zu S5.
- **Nicht gebaut:** ein Deckel je Rollenlauf für einen entfernt laufenden
  Programmlauf (Ralph lokal hat ihn aus S1); den Deckel des Laufs prüft die
  Vollautomatik wie bei jeder Rolle. Die Notizen des Baus (`notizen/bau/…`)
  machen auch den Baum von S1 schmutzig, wenn `notizen/` nicht ignoriert ist —
  dort hält die Quittung mit 47; die Startprüfung prüft es erst für die
  Prüfrollen.

**Für die Abnahmekaskade in `Feld H`:** dort in `team.config.sh` je Rolle
`TEAM_WEG_<ROLLE>=lokal` und die Befehle
(`python3 src/werkbank.py harry --plan {plan} --von {von}`, ebenso `marv`,
`python3 src/werkbank.py frank {hm}`, `… axel {hm}`), dazu `TEAM_WEG_RALPH` und
`TEAM_PROGRAMM_BAU` aus S1. `--von` setzt in der Werkbank den Stand nicht
fort, das tut das Kit; `werkbank.toml` bleibt für Modell und OpenRouter. Der
Plan der Kaskade braucht seinen `fokus`-Zaun, wie jeder Plan dort seit K23.
`./vollautomatik.sh --pruefen` nennt danach „lokal über ihr Programm: Harry,
Marv, Frank, Axel“. Gelaufen am 2026-12-06, das Ergebnis steht unten unter
„Die Abnahmekaskaden“.

## S3 — Der Zuruf, und was „entfernt" heißt (gebaut am 2026-12-06)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added` und
`### Changed`, `### Fixed` für `BL-377`) und bei `BL-354` im Backlog, die drei
mitgebauten Funde im Archiv. Was der Vertrag offen ließ und beim Bau
entschieden wurde — S4 baut darauf auf:

- **Die Weitergabe:** als Option, nicht über die Umgebung. Die Automatiken
  rufen ihre Kinder mit dem Zuruf (`./ralph.sh --lokal`), so steht er in jeder
  Kommandozeile; ein Neustart-Hinweis nennt ihn mit. Auf der pwsh-Bahn laden
  `redteam.ps1` und `vollautomatik.ps1` das Modul neu — der Zuruf geht dort
  als `-Zuruf` bzw. als Argument mit, nie als Zustand im Modul.
- **Die Geltung:** Ein Zuruf gilt für jeden Weg des Prozesses, an einem
  Rolleneinstieg also praktisch für diese Rolle. Die Liste fremden Eigentums
  (`TEAM_PLAN_ORDNER_FREMD`) behält `*/stufe-*/*`, sobald Konfiguration oder
  Zuruf den Bau über ein Programm führt: Ein `--entfernt` nimmt den
  Prüfrollen den Schutz der Abnahmetests nicht, die für den lokalen Bau schon
  geschrieben sind.
- **Die Herkunft:** drei Quellen statt zwei — Zuruf, Umgebung,
  Konfiguration. Die Umgebung zählt eigens, weil die Vorgabeform von
  `team.config.*` sie gewinnen lässt (`TEAM_WEG_MARV=lokal ./marv.sh`). Die
  Startprüfung schweigt im Normalfall (`BL-14`): Die Zeile „Wege beim Start“
  fehlt, solange alle Wege über die CLI aus der Konfiguration kommen.
  `team-status` nimmt den Zuruf nur als Anzeige („so liefe ein Lauf damit“),
  nicht mit einem buchenden Verb (Exit 2).
- **OpenRouter:** Was das Programm dafür braucht, steht in
  `TEAM_PROGRAMM_OPENROUTER` (Vorgabe `WERKBANK_OPENROUTER=1`, der Schalter der
  Werkbank für alle ihre Verben) und geht über die Umgebung, nicht als
  Argument (ein `.bat`-Shim zerlegte das `=`). `OPENROUTER_API_KEY` ist
  Pflicht (sonst Exit 2). Bei `lokal` nimmt das Kit Schalter und Schlüssel
  heraus; belegt ein lokal bestellter Lauf trotzdem OpenRouter (Trailer
  `*-USD`, Modell `openrouter/…`), ist er nicht quittiert (47). Bestellt
  OpenRouter, ohne dass das Programm es belegt, gibt es nur einen Hinweis.
- **Die Kosten:** Der Bau über OpenRouter trägt seinen Betrag im Trailer und
  zählt unter `api` und gegen den Deckel der Stufe. Den Betrag einer
  Prüfrolle nennt die Werkbank nicht — das Log trägt `usd_unbekannt`, die
  Rollenzeile `auth` `api` mit „Betrag von N unbekannt“, und die
  Startprüfung warnt, dass der Deckel ihn nicht zählt. Logs aus S1 und S2 mit
  `team_weg` `entfernt` gelten als derselbe Weg.
- **Nebenbei gefunden:** Ein vertippter Weg einer Prüfrolle fiel am
  Einstieg still auf die CLI zurück (die Startprüfung der Vollautomatik
  fing ihn, `./harry.sh` allein nicht) — jetzt Exit 2 (CHANGELOG `### Fixed`).
  Die Halbautomatik prüft im Menü alle fünf Programme vorab.
- **Nicht gebaut:** ein Zuruf je Rolle in einem Lauf (etwa nur der Bau über
  OpenRouter, die Sweeps lokal) — dafür `./ralph.sh --openrouter`, danach
  die Vollautomatik ohne Zuruf; und der Betrag der Prüfrollen über
  OpenRouter, den müsste die Werkbank in ihr Protokoll schreiben (mit S5).
  `gemischt` lehnt die Startprüfung weiter ab.
- **Im Nachweis gefunden:** Der erste `kit-test.sh` war in Schritt 5c rot —
  der Selbsttest des Updates eines gealterten Projekts. Ein neuer Test las
  dort die `team.config.sh` des Projekts statt der Vorlage des Kits, und die
  fasst das Update nicht an (die Gattung aus `BL-307`). Er liest jetzt über
  `conftest.quelle` und überspringt in einer Installation sichtbar. Der
  zweite Lauf war in Schritt 8 rot, weil der um 0:01 lief: Ein alter Test
  (`test_die_ungebuchte_aushaertung_wird_gewarnt`) ist zwischen 0:00 und
  0:05 rot, auch am Stand vor S3 — neu im Backlog als `BL-382`.

Der Auftrag vor dem Bau lautete: `--lokal` und `--entfernt` für `ralph`,
`halbautomatik`, `vollautomatik` und die Einstiege der Rollen, für einen
Lauf. Kein Weg wechselt von selbst; `--lokal` ohne Programm ist Exit 2. Die
Startprüfung und `team-status` nennen den wirksamen Weg und woher er kommt.
**Vor dem Bau entschieden am
2026-12-06** (oben, „Fragen an den Owner — vor S3“): Im Standard-Kit heißt
`entfernt` die Agenten-CLI; im local kit ist entfernt nur OpenRouter, über
dasselbe Programm (die Werkbank mit `--entfernt` bzw. dem Schalter
`WERKBANK_OPENROUTER`; der Betrag landet wie in S1 unter `api`). Dafür gibt
es den eigenen Wert `openrouter`; `entfernt` bleibt die CLI und ist im local
kit nur auf ausdrücklichen Zuruf erlaubt. Mit S3 gebaut werden `BL-377`,
`BL-380` und `BL-381`. **Falle:** `ralph.sh` lehnte bis S3 jedes Argument ab
(`BL-223`) — jetzt nimmt es genau den Zuruf, alles andere bleibt Exit 2.

## S4 — Der Architekt im Loop (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`, und
`### Fixed` für `BL-379`) und bei `BL-354` im Backlog, `BL-379` im Archiv.
Was der Vertrag offen ließ und beim Bau entschieden wurde — S5 baut darauf
auf:

- **Buchen ohne Commit:** Ein Programmlauf bucht seine Architektenzeile
  sofort, committet sie aber nicht — die Programme committen nicht, und das
  Kit committet nicht für sie. Die Buchung der Sitzung nimmt die Zeile mit.
  Deshalb läuft die Aushärtung vor dem Commit des Plans, nie in der Sequenz:
  Ein ungecommitteter Ledger hielte `vollautomatik --pruefen` mit Exit 3 an.
- **Die Sequenz bei `lokal`:** Eine Kommentarzeile im Kopf nennt die Läufe
  von `architekt plan` und `architekt aushaertung`, die mit Exit 0
  vorausgingen; hinter dem Start hängt `&& architekt abschluss`. Ohne Plan
  nimmt `abschluss` den aktiven aus `.ralph-plan`, und den lässt die
  Vollautomatik stehen.
- **Was gebucht wird:** jeder Lauf, der das Programm rief — auch ein
  Fehlschlag, ein nicht quittierter (47) und ein Abbruch (130). Was vorab mit
  Exit 2 endet, bucht nichts. Misslingt die Buchung (ein Ledger, der sich
  nicht lesen oder schreiben lässt), bleibt der Ausgang; die Meldung nennt
  den Nachtrag über `team-status --akteur-abschluss`. Die Domäne ist die der
  Architektenzeile unter N, sonst die erste aus `TEAM_DOMAENEN`; je Rolle und
  Kaskade bleibt es eine Zeile (`--addieren`), mit den Läufen als Quellen.
  Die Notiz trägt nicht den Zusatz „ohne Rohlog“ aus `BL-380` — das Log
  liegt unter `.team-logs/architekt/`, nicht daneben, sonst buchte
  `--rollen-abschluss` es ein zweites Mal.
- **Die Quittung am Arbeitsbaum:** Einen sauberen Baum verlangt der
  Architekt nicht, er arbeitet zwischen Commits. Das Kit hält vor dem Lauf
  die Prüfsummen aller geänderten Pfade fest und vergleicht danach; HEAD
  darf nicht weiterrücken. Die Zone: `plan` den Plan und
  `<planstamm>/stufe-<N>/`; `aushaertung` `<planstamm>/sequenz.md` und neue
  Abnahmequellen, nie den Plan oder eine Quelle, die schon lag; `abschluss`
  `kaskade-<N>-abschluss.md` und `-abschluss-fragen.md` neben dem Plan.
  `plan` mit Exit 0 ohne Plandatei ist 47.
- **Der Weg des Architekten steht nicht in `TEAM_WEG_ROLLEN`:** Die
  Orchestratoren starten ihn nie; den Zuruf nimmt `team_weg_zurufen` für ihn
  eigens mit. Der Einstieg nimmt `team_lock architekt`, denselben Lock wie die
  Pipeline.
- **Das Planformat prüft das Programm:** Ob je Stufe ein `bauauftrag`-Zaun
  steht, prüfen die Aushärtung und der Bau der Werkbank; die Startprüfung des
  Kits nicht. Mit S5 kann die Prüfung ins Kit ziehen.
- **`BL-379` ohne Commit des Plans:** Findet sich kein Commit, der die
  Plandatei anlegte, gilt das alte Urteil der Startprüfung.
- **Offen für S5 — `abschluss` über OpenRouter:** Die Werkbank kennt für
  `abschluss` keinen Weg über OpenRouter: `--lokal` bleibt lokal, auch unter
  `WERKBANK_OPENROUTER`, und `--entfernt` ist dort der Architekt in der Cloud.
  Ein `openrouter` bestellter Abschluss läuft deshalb lokal. Das Kit sagt es
  (ein Hinweis wie beim Bau, kein Halt) und bucht nach dem Entscheid unter
  `api` mit unbekanntem Betrag. Mit S5 bekommt `abschluss` den Weg über
  OpenRouter, oder das Kit lehnt `openrouter` für ihn ab.
- **Nicht gebaut:** `team-status`, die Startprüfung und die Kopfzeilen der
  Automatiken nennen den Weg des Architekten nicht; nur sein Einstieg tut es.
  Den Betrag eines Laufs über OpenRouter kennt das Kit nicht, wie bei den
  Prüfrollen (mit S5).
- **Im Nachweis gefunden:** Die Suite fing zwei Fehler im neuen Stand — eine
  ausgeschriebene Platzhalter-Marke in der neuen Testdatei (`BL-163`) und
  ein „Vorneweg“ im Briefing, das den Test von `BL-243` brach. Beim Lesen
  des Codes dazu: Ein unlesbarer Ledger hätte das Werkzeug nach dem Lauf des
  Programms ohne Ergebnis-Log abstürzen lassen — jetzt eine Zeile in der
  Meldung, mit Test. Nach dem Bau-Commit beim Gegenlesen: Der Kommentar zur
  Exportliste in `pwsh/lib.psm1` behauptete, `team-status.ps1` nenne den
  Weg des Architekten; und `TEAM.md` sagt jetzt, dass ein über OpenRouter
  bestellter Abschluss in `Feld H` lokal bleibt.

Der Auftrag vor dem Bau lautete: `plan` (der Plan aus einem Auftrag),
`aushaertung` (prüft den Plan, schreibt
fehlende Abnahmetests rot am Stand davor, schreibt die Startsequenz) und
`abschluss` (das Abschluss-Doc aus Fakten, „Für Menschen" lokal) als
Einstiege des Kits über dieselbe Naht. Das Plan-Format des local kit wird
Regel in Vorlage und Briefing: je Stufe ein `bauauftrag`-Zaun, dazu ein
`fokus`-Zaun. Die Scharfschalt-Sequenz nennt bei `lokal` diese Befehle. In
`Feld H` liefen `aushaertung` und `abschluss` per Vorgabe entfernt, `plan`
trug lokal (Kaskade 38). **Vor dem Bau entschieden am 2026-12-07** (oben,
„Fragen an den Owner — vor S4“): ein Einstieg `architekt` mit drei Verben und
dem Weg `TEAM_WEG_ARCHITEKT`; jeden Programmlauf bucht der Einstieg selbst,
die Startprüfung fragt nur nach der Sitzung von Claude (`BL-379`); die
Forderung der Werkbank nach dem Plan-Ordner in `TEAM_PLAN_ORDNER_BESTAND`
fällt mit S5.

## S5 — Die Werkbank zieht ins Kit

Je Verbgruppe (Frage 3), aber vollständig vor dem neuen Feld: (a) Bau samt
Modellzugang (`bau`, `lmrest`, `lmsteuerung`, `modellwahl`, `bauauftrag`,
`bausteine`, `abnahmetest`, `entladen`); (b) die Prüfrollen (`sweep`,
`frank`, `axel`); (c) der Architekt (`plan`, `aushaertung`, `abschluss`,
`consultant` samt Vermittler und Käfig); (d) die Werkzeuge rund ums Modell
(`ausschau`, `stresstest`, `benchmark`, `interview`, `notiz`, `textmass`,
`durchsicht`) zuletzt. Bedingungen: die Pfade aus der Konfiguration des Kits;
nur die Standardbibliothek und REST, Tests ohne Karte mit Attrappe (Entscheid
7 in `Feld H`); beide Bahnen, wo das Programm es zulässt — der Käfig bleibt
Linux. **Vor dem Bau entschieden am 2026-12-07** (oben, „Fragen an den Owner
— vor S5“): `geteilt/werkbank/`, installiert nur mit `--lokal`, ihre Tests
im Kit immer; das ganze Kit verlangt Python 3.11; `werkbank.toml` bleibt,
ohne `[wege]` und ohne `[consultant] mitschnitt`.

### S5a — Der Bau samt Modellzugang (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`, und
`### Changed` für Python 3.11) und bei `BL-354` im Backlog. Übernommen aus
`Feld H`, Stand `5a1631c`, erst wörtlich, dann angepasst; die Fassung in
`Feld H` wird nicht weiter gepflegt, die im Kit ist die Werkbank. Was der
Vertrag offen ließ und beim Bau entschieden wurde — S5b bis S5d bauen darauf
auf:

- **Der Umfang:** zwölf Module und die CLI `werkbank.py` mit `bau`,
  `openrouter` und `entladen`. Nicht übernommen: die Messtests (sie brauchen
  `messstand/`, Gruppe d), die Tests des Verbs `notiz` (Gruppe d), die Tests
  der Tabelle `[wege]` und von `LOKAL_BIS` (`gemischt` lehnt das Kit ab) und
  ein Test, der einen echten Plan aus der Geschichte von `Feld H` las.
  `wiederholung_menschen` liegt jetzt in `bauauftrag` — `abschluss`,
  `planer` und `notiz` holen sie dort, wenn sie einziehen.
- **Die Ordner** kommen aus der Konfiguration (`kitpfade.py`):
  `TEAM_PRODUKTIVCODE`, `TEAM_TEST_ORDNER`, `TEAM_PLAN_ORDNER` und
  `TEAM_WEITERER_CODE` statt `src/`, `tests/`, `plans/` und dem festen
  `messstand/`. Der Bau reicht sie jetzt an das Programm (bisher nur die
  Prüfrollen). Ein anderes Programm als die Werkbank des Kits behält seine
  festen Pfade; die Prüfung dafür (`FESTE_PFADE`) bleibt, bis die Rollen mit
  S5b einziehen.
- **Kein Weg in `werkbank.toml`:** `wege.py` liest nur den Stack; eine alte
  Tabelle `[wege]` nennt `bau` als Hinweis (und der Installer beim Legen der
  Vorlage), sie gilt nicht.
- **Ein leerer Bestand ist nicht rot:** Ein frisches Projekt hat keinen Test,
  pytest endet mit 5 (oder 4 ohne Test-Ordner). In `Feld H` gab es das nie;
  im Kit wäre sonst die erste Stufe nie lokal gebaut worden. Gefunden hat es
  der Test, in dem `./ralph.sh --lokal` mit der Werkbank des Kits baut.
- **Die Suite für sich:** Werkbank und Kit haben je eine `conftest.py`, und
  die Kit-Tests holen ihre Helfer mit `from conftest import …` — in einem
  Lauf bekämen sie die falsche. `team-test`, der Selbsttest des Installers
  und `kit-test` (Schritt 5d bzw. 6d) fahren sie deshalb getrennt;
  `team-test` nur ohne weitere Argumente.
- **Die Installation:** `--lokal` legt `team/werkbank/` samt Tests,
  `werkbank.toml` aus `bootstrap/werkbank.toml` (nur wenn sie fehlt) und
  `/notizen/` in die `.gitignore` (nicht, wenn das Projekt selbst einen
  Ordner `notizen/` versioniert — dann eine Warnung). Die Zeile
  `TEAM_PROGRAMM_BAU` kommt nur in eine Konfiguration, die derselbe Lauf
  schreibt; ein Update mit `--lokal` nennt sie, statt sie einzutragen. Der
  Weg bleibt `entfernt`, bis der Mensch ihn ändert. Der Kit-Stand
  (`team/.kit-stand`) kennt die Dateien der Werkbank, S6 kann darauf bauen.
- **Offen für S5b bis S5d:** die Verben der Prüfrollen (b), mit ihnen der
  Wächter über die zwei Fassungen je Rolle (`BL-364`) und das Ende der
  Prüfung fester Pfade; die Verben des Architekten (c), mit ihnen das Ende
  der Forderung nach dem Plan-Ordner in `TEAM_PLAN_ORDNER_BESTAND` (Entscheid
  vor S4) und `abschluss` über OpenRouter (offen aus S4); die Werkzeuge rund
  ums Modell (d), mit `notiz` und den Messtests. `Feld H` kann auf die
  Werkbank des Kits umstellen (`--update --lokal`); seine Tabelle `[wege]`
  gilt dann nicht mehr.

### S5b — Die Prüfrollen (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`). Übernommen
aus `Feld H`, Stand `5a1631c`: `sweep` (Harry und Marv), `frank`, `axel`,
dazu 105 Testdateien. Was der Vertrag offen ließ und beim Bau entschieden
wurde:

- **Die Pfade** kommen wie in S5a aus der Konfiguration, jetzt auch
  `TEAM_BEUTEBUCH`, `TEAM_ERMITTLUNGSAKTEN`, `TEAM_CHANGELOG`,
  `TEAM_FIX_PRAEFIX` (`kitpfade.py`). `frank.py` liest sie beim Start, als
  Konstanten — die Tests aus `Feld H` setzen diese Konstanten; die Fälle mit
  anderen Werten laufen als eigener Prozess. `beutebuch.py` liegt neben der
  Werkbank unter `../tools/` (im Kit `geteilt/tools/`, im Projekt
  `team/tools/`).
- **Die festen Pfade fallen für die Werkbank des Kits:** `programmstufe.py`
  erkennt sie am Befehl (`team/werkbank/werkbank.py`, im Kit
  `geteilt/werkbank/werkbank.py`) und prüft nur noch ein anderes Programm
  gegen `FESTE_PFADE`. Der Notizordner und Franks `### Fixes` gelten für
  beide — bei der Werkbank des Kits im CHANGELOG aus `TEAM_CHANGELOG`. Die
  Zeilen des Architekten bleiben, bis S5c seine Verben bringt.
- **Der Stand der Sweeps:** In `Feld H` setzte der Sweep `.<rolle>-state`
  selbst, wenn `werkbank.toml` die Rolle lokal führte. Im Kit setzt ihn nur
  das Kit (Welle S2); die Werkbank liest ihn ohne `--von` und lässt ihn
  stehen. Axel prüft keine Tabelle `[wege]` mehr.
- **Abnahmetests unter `ralph-kaskade-*`:** Axel suchte den Abnahmetest einer
  Kaskade nur unter `plans/team-kaskade-*`; im Kit heißen Pläne auch
  `ralph-kaskade-*`.
- **„an den Menschen“** statt eines Namens, auch im Zähler des Sweeps (der
  Schlüssel heißt jetzt `an_menschen`); das Kit las diese Texte nie.
- **Nicht übernommen:** die Hilfetests der ganzen CLI aus `Feld H` (sie
  prüften die Reihenfolge der Verben und den Absatz über `[wege]`) und die
  Tests zu `[wege]` und `gemischt` bei Axel.
- **Offen:** der Wächter über die zwei Fassungen je Rolle (`BL-364`) — die
  kurzen Aufträge stehen jetzt im Kit (`sweep.py`, `frank.py`, `axel.py`),
  die langen sind die Briefings. Was er gegeneinander halten soll, ist eine
  Entscheidung über Inhalt; vorgeschlagen: je Rolle die NORM-Sätze des
  Briefings, die lokal gelten, als Zitat-Paare wie im Regel-Inventar.

### S5c — Der Architekt (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`).
Übernommen aus `Feld H`, Stand `5a1631c`: `planer` (Verb `plan`),
`aushaertung`, `abschluss`, dazu `selbstpruefung` und `textmass`, die sie
brauchen. Was der Vertrag offen ließ und beim Bau entschieden wurde:

- **Die Sequenz** (Entscheid vor S5c): `aushaertung` schreibt die
  Scharfschalt-Sequenz des Kits in der Bahn der Maschine — Zeiger und Stufe,
  dann Fokus, `--pruefen`, Start und `&& architekt abschluss` in einer
  Zeile, zum Schluss `werkbank.py entladen`. Der Fokus kommt aus dem
  `fokus`-Zaun. Den Kopf bildet der Satz, welche Läufe vorausgingen (die
  Regel 4 der Vorlage).
- **`abschluss` über OpenRouter** (Entscheid vor S5c): über
  `openrouter.sitzung` und `openrouter.auftrag` wie `plan`; das Protokoll
  nennt `openrouter/…`, und der Hinweis des Kits aus S4 („bestellt OpenRouter,
  nicht belegt“) bleibt für ein anderes Programm.
- **Ohne Schalter gilt `entfernt`**, wie in `Feld H` und wie
  `TEAM_WEG_ARCHITEKT` im Kit: Dann schreibt die Werkbank nur den Teil ohne
  Modell. Das Kit ruft sie mit `--lokal` (die Befehle aus `install --lokal`).
- **Die Pfade:** der Auftrag unter `TEAM_PLAN_ORDNER` (auch beim Kit, wenn
  der Befehl die Werkbank des Kits ruft — für ein anderes Programm bleibt
  `plans/`), die Stufen im Produktivcode, die Abnahmetests im Test-Ordner,
  das Abschluss-Doc neben dem Plan, Beutebuch und Ledger aus der
  Konfiguration, Pläne auch als `ralph-kaskade-*`. Die Aufträge an das Modell
  nennen `src/` — mit anderen Ordnern ersetzt die Werkbank das beim Senden.
- **Nicht übernommen:** die Tests der alten Startsequenz und der Wege aus
  `werkbank.toml`, und die Tests, die echte Kaskaden aus der Geschichte von
  `Feld H` lasen (K8 bis K13; im Kit übersprangen sie sich ohnehin). Drei
  davon, die Verhalten prüfen (Strg+C, Abschnitt 6, Programmfehler), laufen
  jetzt an einem Test-Repo; für `abschluss --lokal` steht eine künstliche
  Kaskade in `test_kit_s5c_architekt.py`.
- **Der Berater zieht mit S7:** `consultant` samt Vermittler und Käfig stand
  in der Liste für (c). Er gehört zu S7 („Der Berater, mit Stützen und einer
  Probe“) und kommt dort ins Kit, nicht als halber Umzug davor.
- **Im Nachweis gefunden:** Der erste `kit-test.sh` war in Schritt 5d rot, an
  einem Test der Werkbank: `test_plan_ohne_commit_ist_falsch` nahm den Ordner
  der Werkbank als Git-Repo. In der Installation mit `--lokal` liegt er in
  einem Projekt ohne Commit; `git log` endete dort mit 128 statt mit dem
  Befund. Jetzt läuft der Test an einem Test-Repo (`30faba8`), ebenso drei
  Tests aus `test_bl19_verb.py`, die im Kit aus dem falschen Grund grün waren:
  Im Ordner der Werkbank fehlt der Plan, also endete jeder Lauf mit „Plan
  fehlt“ statt mit seinem Befund.

### S5d — Die Werkzeuge rund ums Modell (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`).
Übernommen aus `Feld H`, Stand `5a1631c`: `notiz`, `ausschau`, `interview`,
`stresstest`, `benchmark` und `durchsicht`, das Verb `textmass` (das Modul
kam mit S5c), dazu `messkern`, `kartenlast`, `last`, `hwinfo` und der
Messstand — `messstand/`, der Lader der Datensätze aus `pruefstand/`, Sieb
und Stichprobe aus K5 — samt 104 Testdateien. Was der Vertrag offen ließ und
beim Bau entschieden wurde:

- **Die Daten der Maschine** liegen unter `WERKBANK_HEIM`, Vorgabe
  `~/.werkbank`: die Verläufe von Stresstest und Benchmark wie in `Feld H`,
  jetzt auch die Datensätze der Benchmarks, die Arbeitsordner des Messstands
  und der Messlauf — in `Feld H` lagen sie unter `pruefstand/`. Die neue
  Variable brauchen die Tests: Sie setzen sie in den Wegwerf-Ordner, sonst
  schrieben sie ins echte Home.
- **Der Lader ist ein Verb:** `werkbank.py benchmark laden` ruft
  `messstand/benchmarks_laden.py`; nur prüfen (`--pruefen`) geht über das
  Skript. Zwei Datensätze gibt es nur als Parquet, ihre Umsetzung braucht
  einmalig `pyarrow`; den Weg über eine eigene Umgebung nennt der Kopf des
  Skripts für beide Bahnen. Der User-Agent nennt den Repo-Namen von `Feld H`
  nicht mehr.
- **Sieb und Stichprobe aus K5** liegen unter `messstand/ergebnisse/` und
  sind damit Kit-Dateien. Ein neues Sieb (`messstand.py sieben`) überschreibt
  sie im Projekt — eine Änderung am Kit, die S6 melden soll.
- **Die Pfade:** `interview` legt die Fragen unter
  `<Plan-Ordner>/techstack.md` und schreibt ohne `werkbank.toml` nur
  `[techstack]`, kein `[wege]` mehr. `durchsicht` sieht Produktivcode,
  Test-Ordner und `TEAM_WEITERER_CODE` statt `src/`, `tests/`, `messstand/`
  und `pruefstand/`; `AUSSER` bleibt für `Feld H`. Der innere Bau einer
  Aufgabe (Sieb, Messlauf, Benchmark) ist ein eigenes Repo mit `src/`,
  `tests/` und `plans/` und erbt die Ordner des Projekts nicht.
- **Die Fenster-Messung** (Entscheid vor S5d): `stresstest fenster` fährt
  `pruefstand/fenster.py` weiter, wo ein Projekt einen eigenen Prüfstand hat —
  so behält `Feld H` sie, wenn es die Werkbank des Kits fährt. Sonst endet es
  mit Exit 3, dem Grund und `BL-383`.
- **„Max“** in einem Satz von `ausschau` und in vier Testdateien heißt jetzt
  „des Menschen“ bzw. „des Owners“, wie seit S5b.
- **Nicht übernommen:** die Hilfetests der ganzen CLI aus `Feld H`
  (Reihenfolge der Verben, Absatz über `[wege]`), wie in S5b — die Hilfe
  prüfen `test_kit_s5a_…` und `test_bl354_s5d_…`; die Tests zu
  `pruefstand/` (`HM-48`) und zu `smoke_warten` (`HM-49`), beide eigen für
  `Feld H`.
- **Im Nachweis gefunden:** Der erste `kit-test.sh` war in Schritt 4 rot:
  `doku/einrichtung.md` nannte noch 321 installierte Dateien, die frische
  Installation legt seit dem neuen Kit-Test 322. Das README war nachgezogen,
  diese zweite Stelle nicht — der schnelle Prüfer sieht sie nur, wenn man ihm
  die gemessenen Zahlen gibt (`--faelle`, `--testdateien`, `--dateien`).
  Behoben in `9fde295`.
- **Offen:** `BL-383`; der Berater mit S7.

## S6 — Der Rückkanal als Pflicht (Compliance, gebaut am 2026-12-07)

Nichts, was ein Feld am Kit ändert, bleibt im Feld. `kit_stand.py` prüft
laufend statt nur beim Update: `team-status`, die Startprüfung und der
Closeout melden jede Kit-Datei, die von `team/.kit-stand` abweicht — die
Werkbank eingeschlossen, sobald sie installiert ist —, mit dem Weg über
`kit-melden`. Das Abschluss-Doc bekommt eine Pflichtzeile „Kit-Meldungen
dieser Kaskade" (gemeldet, abgelegt oder keine), die Vorlage eine Regel
dazu. **Vor dem Bau entschieden am 2026-12-07** (oben, „Fragen an den Owner
— vor S6“): Die Startprüfung warnt, sie hält nicht an; der Closeout verlangt
die Pflichtzeile. Mit S6 kommt `BL-378`: Ein Update, das eine lokal geänderte
Kit-Datei ersetzt, nennt die Tests des Projekts, die ihr Modul nennen.

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`). Was der
Vertrag offen ließ und beim Bau entschieden wurde:

- **Geprüft wird gegen die Liste selbst:** `kit_stand.py abweichend` braucht
  das Kit nicht daneben — es vergleicht jede Datei aus `team/.kit-stand` mit
  ihrer Prüfsumme (ohne BOM, mit LF, wie beim Update) und nennt sie
  `geaendert` oder `fehlt`. Ein Projekt ohne Liste (vor `Kit-BL-270`) bleibt
  still. Die Werkbank zählt mit, sobald sie installiert ist.
- **Die Startprüfung** warnt als Prüfung 7, bei jedem Start der
  Vollautomatik; Exit 3 heißt dort „nur Warnungen“, der Lauf startet. Der
  Plan-Riegel von Ralph bleibt, wie er war.
- **`team-status`** zeigt nach der Schreibzone einen Block „Kit-Stand (Welle
  S6)“, nur wenn etwas abweicht.
- **„Der Closeout verlangt die Zeile“ heißt:** Der Kostenabschluss
  (`--rollen-abschluss`, auch `--ralph-abschluss`) ist Schritt 2 des
  Closeouts, nach dem Doc. Liegt `kaskade-N-abschluss.md` neben dem Plan und
  fehlt ihm die Zeile „Kit-Meldungen dieser Kaskade:“ mit einem Wert, bucht er
  nicht (Exit 1, ohne Übersteuerung — die Zeile nachtragen genügt). Fehlt das
  Doc, bleibt es wie bisher: `vor-N` und Buchungen außerhalb eines Closeouts
  haben keines. Die Zeile darf fett stehen und in einer Liste; ein leerer
  Wert zählt nicht.
- **Die Werkbank** führt die Zeile in der Fragen-Datei vor Abschnitt 1:
  vorbelegt mit „keine“, wenn keine Kit-Datei abweicht, sonst offen mit den
  abweichenden Dateien. Einer Fragen-Datei von vor S6 fügt sie die Zeile ein.
  Das Doc trägt sie im Kopf, nach „Erzeugt“.
- **`BL-378`:** `kit_stand.py tests-zu` sucht den Modulnamen jeder ersetzten
  `.py`-Datei als Wort in den `.py`-Dateien unter `TEAM_TEST_ORDNER`, auch in
  Unterordnern; andere Dateien (Briefings, `lib.sh`) haben keinen Modulnamen.
  Beide Installer rufen es im Abschnitt „Im Projekt geaendert und ersetzt“.
- **Nicht gebaut:** eine Prüfung, ob „keine“ stimmt. Eine Änderung kann in
  einer früheren Kaskade gemeldet sein und weiter abweichen, bis das Kit sie
  übernimmt; der Wert ist eine Aussage des Closeouts, kein Messwert.

## S7 — Der Berater

Das Gespräch mit dem Menschen lokal: `consultant` (Cline über den Vermittler,
der Käfig optional und nur unter Linux). In `Feld H` trug er beim Abschluss
nicht (Kaskaden 41 und 42). Zuerst eine Probe an einem abgeschlossenen Lauf,
wie der Nachbau in `Feld H`, mit den Stützen ohne Modell
(`abschluss_fakten.py`, `stand.py`); Claude liest gegen, bis die Probe
besteht. Erst danach läuft das local kit ganz ohne Cloud. **Vor dem Bau entschieden am
2026-12-07** (oben, „Fragen an den Owner — vor S7“): ohne Käfig — er bleibt in
`Feld H`; die Probe nach dem Bau, an K44, in einer Wegwerf-Kopie von `Feld H`,
der Owner führt das Gespräch. Vor S7b entschieden (am selben Tag, wie
empfohlen), wörtlich: „Kit-Fassung nach Feld H (Recommended)“ — das Briefing
des Beraters für Cline kommt als eigene Fassung des Kits, aus
`.clinerules/consultant.md` von `Feld H` übernommen und angepasst (Owner statt
Name, die Pfade des Kits, die Stützen als `werkbank.py stand` und
`werkbank.py fakten`); `install --lokal` legt sie, wenn sie fehlt, und die
Probe an K44 läuft mit ihr.

### S7a — Der Berater, ohne Käfig (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`). Was der
Vertrag offen ließ und beim Bau entschieden wurde:

- **Die Fassung vor dem Käfig:** `consultant.py` stammt aus `Feld H` vom Stand
  vor K42 (`47c3845^`); sie unterscheidet sich vom Stand `5a1631c` nur in den
  drei Stellen, die den Käfig starten und nennen. Clines Einstellungen liest
  sie im echten Zuhause (`~/.cline/data/globalState.json`).
- **Der Mitschnitt bleibt im Code, aber aus:** Die Vorlage von `werkbank.toml`
  trägt keine Tabelle `[consultant]` (Entscheid vor S5); ohne sie schreibt
  niemand mit. Im Mitschnitt heißt der Mensch „Mensch“.
- **Die Tests:** 19 Testdateien aus `Feld H` vom Stand vor K42; die zwei
  Hilfetests nicht (wie in S5b), die Hilfe prüfen `test_kit_s7_berater.py` und
  `test_bl354_s7a_…`.
- **Ein Verb fürs Kit, kein Befehl in der Konfiguration:** Den Berater startet
  der Mensch von Hand; `install --lokal` trägt keine Zeile für ihn ein.

### S7b — Die Stützen und das Briefing (gebaut am 2026-12-07)

Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`). Was der
Vertrag offen ließ und beim Bau entschieden wurde:

- **`fakten`** ist `pruefstand/abschluss_fakten.py` aus `Feld H` mit den
  Pfaden des Kits: Plan-Ordner, Produktivcode, Beutebuch und Franks Aufträge
  aus der Konfiguration, die Fragen-Datei neben dem Plan, als Befehl
  `architekt abschluss`. Skizzen-Datei und Backlog liest es, wo sie liegen; ein
  Projekt ohne sie bekommt diese Belege nicht.
- **Die Logs des Loops:** In `Feld H` benannte der Mensch die Logs von Hand
  (`suite-k<N>.log`). Der Loop des Kits schreibt `volle-suite-<zeit>.log` und
  `<rolle>-<zeit>.ausgabe`; `fakten` nimmt sie, wenn sie nach dem ersten
  Commit am Auftrag entstanden — so fand es an K44 die Suite (2484 passed),
  Harry, Marv und Frank.
- **Ohne Abschnitt 6** in der Fragen-Datei (`abschluss --lokal`, so ruft es
  das Kit) schreibt das Modell „Für Menschen“, und Antwort 6 ist nicht offen.
  Eine offene Zeile „Kit-Meldungen dieser Kaskade“ (S6) kommt zuerst.
- **`stand`** ist neu geschrieben, nicht übernommen: Die Stütze aus `Feld H`
  las dessen Liste der Kaskaden, die Skizzen und fünf weitere Skripte des
  Prüfstands (Auftrag prüfen, Kette nachstellen, Stand nachziehen). Die
  Fassung des Kits folgt dem Ablauf des Kits — `.ralph-plan`, Auftrag, Plan,
  Sequenz, Stufen, Closeout — und nennt dazu offene Funde und abweichende
  Kit-Dateien.
- **Das Briefing** (`bootstrap/consultant.md`) beschreibt den Ablauf des Kits
  in vier Schritten statt der sieben aus `Feld H`; die Abschnitte zu Liste,
  Skizzen, Archiv und Käfig fallen weg, die Antworten im Closeout und die
  Grenzen bleiben im Kern. `install --lokal` legt es gefüllt nach
  `.clinerules/consultant.md`, nur wenn es fehlt — danach gehört es dem
  Projekt.

### Die Probe an K44 (gefahren am 2026-12-07)

Der Owner führte das Gespräch in Cline mit dem lokalen Modell
(`lokal/qwen3.8-27b-gsq-rco-72k` über den Vermittler), in einer Wegwerf-Kopie
von `Feld H` auf dem Stand `5a1631c`: darin die Werkbank und das Briefing des
Kits (`install --update --lokal`) und die Fragen von K44, Antworten 1 bis 5
offen, die Zeile der Kit-Meldungen mit „keine“ vorbelegt. Claude las gegen die
Belege von K44.

- **Erster Versuch (18:59 bis 19:48), im falschen Ordner:** Cline war im
  Ordner des Kits offen, nicht in der Kopie. Ohne Briefing suchte der Berater
  K44 selbst, fand `Feld H` und schloss K44 dort mit dessen Stützen ab;
  `abschluss` startete er dabei selbst, zweimal, und committete die Fragen mit
  sechs Antworten und das Doc in `Feld H`. Ein Modell lief dabei nicht (kein
  Eintrag im Protokoll), das Kit blieb unberührt. Die Antworten stimmen gegen
  die Belege, geprüft war damit aber die Fassung von `Feld H`. Die beiden
  Commits in `Feld H` gehören dem Owner.
- **Ein Absturz von `lms` beim zweiten Start:** `lms ps --json` endete einmal
  mit Exit 1, ein Fehler in der Laufzeit von `lms`. Dreimal nachgestellt
  (Server an, `lms ps`, Server aus), lief es jedes Mal; die Sperre gab der
  Abbruch frei.
- **Zweiter Versuch (20:18 bis 20:31), im Ordner der Kopie:** Der Berater fuhr
  zuerst `werkbank.py stand`, dann je Antwort `werkbank.py fakten`, schrieb die
  Antwort und committete sie — fünf Antworten in vier Minuten, nur im Ordner
  der Kopie. Seine Schlussmeldung trug den Block „Jetzt du“ mit `architekt
  abschluss`, dem Neustart und „Weiter mit K44.“; dass die Kosten schon gebucht
  sind, sah er selbst. Danach schrieb `abschluss --lokal` das Doc, „Für
  Menschen“ vom Modell (`…-44k-turbo`, 25 s), Exit 0.

| Gegen die Belege | Ergebnis |
|---|---|
| Zahlen | keine erfunden — Stufen `761a56e` und `ffee741` je im ersten Versuch (7,5 s, 20,0 s), Suite 2484 passed, `plan` mit 6 Anfragen ohne Halt, Kosten wie im Ledger, HM-250 erledigt mit Fix `4397539`, Harry und Marv ohne Fund |
| Antwort 1 | **Lücke** — beurteilt die drei Punkte der Tabelle Entscheide, nicht den zweiten Satz der Zeile Auftrag („Zugleich die Abnahmekaskade des Kits … lokal durch die Vollautomatik des Kits“); `fakten` nannte nur die Tabelle „Punkte des Auftrags“ |
| Antwort 3 | **Lücke** — HM-250 ohne seine Herkunft: Die Belege nennen ihn einen absichtlich gelegten Köder (Entscheid des Owners), die Antwort nicht; `fakten` gab den Angreifer nur in der Klammer vor dem Schweregrad |
| Antwort 4 | aus der Quelle — CHANGELOG (Keep a Changelog, SemVer, `[Unreleased]` mit beiden Stufen), die Konfiguration ohne Auslieferung |
| Für Menschen | keine Zahl, die die Antworten nicht tragen; aber der Fehler steht verkehrt herum („ein Zeichen … durch ein anderes ersetzt“, statt nicht ersetzt) und als aufgefallen statt gelegt — die Folge der Lücke in Antwort 3 |
| Commits | je Antwort einer, als `docs(closeout): …` statt `docs(plan): …` wie im Briefing |

**Urteil:** Der Ablauf besteht, der Inhalt noch nicht — zwei Lücken gegen die
Belege. Es folgt S7c, die Nachbesserung aus der Probe, dann die Probe noch
einmal in einer frischen Kopie.

### S7c — Die Nachbesserung aus der Probe (gebaut am 2026-12-07)

Ohne Fragen an den Owner: Der Auftrag sagt, Claude liest gegen, bis die Probe
besteht. Vertrag und Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`).
Was der Bau entschied:

- **Der Ordner kommt aus dem Systemtext:** Cline 4 nennt ihn im Block `<env>`
  („Working Directory: …“, nachgelesen in Cline 4.1.28); ohne `<env>` gilt die
  Zeile frei. Nur Nachrichten der Rolle `system` oder `developer` zählen — eine
  Datei, die der Berater liest, kann denselben Satz tragen. Nennt der
  Systemtext keinen Ordner, geht die Anfrage weiter wie bisher.
- **Gleich heißt die Wurzel selbst:** `~`, Verweise und der Schrägstrich am
  Ende sind aufgelöst, unter Windows ohne Unterschied in Groß- und
  Kleinschreibung; ein Unterordner ist ein anderer Ordner.
- **Abweisen, nicht warnen:** Antwort 400 mit der Meldung im JSON, die Cline
  zeigt (welcher Ordner offen ist, welcher richtig ist, `codium <Ordner>`, eine
  neue Aufgabe), dazu einmal je Ordner eine Zeile im Terminal. Nichts geht an
  LM Studio oder OpenRouter.
- **`fakten`, Antwort 1:** Hat die Zeile Auftrag mehr als einen Satz, ist jeder
  ein Punkt, und die Tabelle Entscheide heißt „Entscheide dazu“; mit einem Satz
  bleibt es wie bisher. Dazu die Logs je Rolle mit ihrer letzten Zeile, denn
  die Qualitäts-Gates sind die Läufe der Rollen — an K44 belegen sie den
  zweiten Satz („Harry lokal …“, „Vollautomatik beendet“).
- **`fakten`, Antwort 3:** der Angreifer auf eigener Zeile, vor der Zusage.
- **Das Briefing:** dieselben Regeln für die Antworten 1 und 3, dazu die
  Arbeit nur im Ordner des Projekts, Strg+C im Terminal des Beraters, und
  `aushaertung` und `abschluss` stehen bei dem, was nur der Mensch startet — im
  ersten Versuch startete das Modell `abschluss` selbst, unter dem Briefing
  von `Feld H`.
- **Nicht angefasst:** die Vorgabe für „Für Menschen“ in `abschluss --lokal`.
  Der Fehler dort folgte aus der Lücke in Antwort 3; die zweite Probe zeigt, ob
  das reicht.

### Die zweite Probe an K44 (gefahren am 2026-12-07)

In einer frischen Wegwerf-Kopie (`7801516` aus der ersten, ohne die Spuren der
ersten Probe; Werkbank und Briefing nach S7c). Der Owner führte das Gespräch
wie in der ersten Probe; neu war der Schritt danach: den Berater neu starten,
„Weiter mit K44.“ mit dem Exit von `abschluss`.

- **Der Ablauf:** `stand`, je Antwort `fakten`, die Antwort und ein Commit als
  `docs(plan): …`, fünf Antworten in vier Minuten (21:34 bis 21:38), nur im
  Ordner der Kopie. `abschluss --lokal` schrieb das Doc (`…-44k-turbo`, 28 s,
  Exit 0). Nach dem Neustart las der Berater den Stand und committete das Doc
  selbst (21:48); der Arbeitsbaum war danach leer.
- **Antwort 1** beurteilt beide Sätze der Zeile Auftrag; den zweiten belegt sie
  mit den Logs der Rollen („Harry lokal …“, „Marv lokal …“, „Vollautomatik
  beendet“) — die Lücke der ersten Probe ist zu.
- **Antwort 3** nennt HM-250 als absichtlich gelegten Köder, mit dem Entscheid
  des Owners wörtlich — die zweite Lücke ist zu. Dazu der Diff gegen die
  Zusage, die letzte Zeile je Rolle und die Pflichtzeile aus K42.
- **Zahlen und Angaben:** keine erfunden. Gelesen gegen die Quellen: Stufen
  (7,5 s und 20,0 s, Summe 27,5 s), Suite 2484 passed, `plan` mit 6 Anfragen,
  Kosten mit der Sitzung der Notiz, Fix `4397539` mit 9,0 s, `784761f` für die
  zwei Vermutungen von Marv, das Archiv des CHANGELOG (Kaskade 1 bis 13).
- **„Für Menschen“** (vom Modell, nicht vom Berater) stellt den Köder richtig
  dar, nennt aber die Bauschritte „zwanzigundeinhalb Sekunden“ — die Antworten
  sagen 27,5 s, und 20,5 steht nirgends im Material. Dazu ein schiefes Wort: Die
  Korrekturrolle „fand“ den Fehler, sie behob ihn. Die Prüfung in `abschluss`
  kennt nur die Form (Sätze, Zeichen, keine Hashes, Pfade oder Nummern).

**Urteil:** Der Berater besteht. Das Doc noch nicht, wegen einer Zahl, die das
Modell in `abschluss --lokal` schrieb. Vor S7d entschieden: „Zahlen prüfen
(Recommended)“ — danach ein kurzer Lauf von `abschluss --lokal` zur Probe.

### S7d — Die Zahlen in „Für Menschen“ (gebaut am 2026-12-07)

Vor dem Bau entschieden (oben, „Fragen an den Owner — vor S7d“). Vertrag und
Bau stehen im CHANGELOG (`[Unreleased]`, `### Added`). Was der Bau entschied:

- **Ziffern sind prüfbar, Worte bis zwölf frei:** Eine Zahl in Ziffern muss
  eine Zahl der Antworten 1 bis 5 sein, gerundet auf ihre eigenen
  Nachkommastellen (24,32 aus 24,3185, ebenso rund 24). Komma und Punkt gelten
  je als Dezimalzeichen oder als Gliederung der Tausender, eine Gliederung mit
  drei Ziffern je Gruppe. Zahlwörter über zwölf (zwanzig bis neunzig samt
  „…und…“, dreizehn bis neunzehn, hundert, tausend) sind ein Fehler; bis zwölf
  darf eine Zahl ein Wort sein und bleibt ungeprüft.
- **Die Belege sind die Antworten 1 bis 5,** nicht die Tabellen des Docs — so
  sagt es das Briefing für Antwort 6, und so hat es der Owner gewählt.
- **Wo:** in `menschen()` neben den Formfehlern (mit `belege`; `abschluss
  --lokal` gibt die Antworten mit, ohne `belege` bleibt es beim Alten) und in
  `fakten` für Antwort 6 des Beraters, an allen drei Stellen.
- **Nach drei Versuchen:** Exit 6 wie bisher, dazu der Weg: Ohne `--lokal`
  hängt `abschluss` Abschnitt 6 an die Fragen-Datei, und `werkbank.py fakten
  <plan> 6` zeigt Belege und Form.
- **Gegenprobe an den Texten des Tages:** Den Text der zweiten Probe hielte die
  Prüfung an („zwanzigundeinhalb“, „vierundzwanzig“); die richtigen Zahlen aus
  der ersten Probe und aus Antwort 6 in `Feld H` gehen durch.

### Der Lauf zur Probe (2026-12-07)

In einer dritten Wegwerf-Kopie: die Antworten 1 bis 5 aus der zweiten Probe
committet, kein Doc, die Werkbank nach S7d. Der Owner fuhr nur `abschluss
--lokal`.

- **Exit 0, ein Versuch:** `…-44k-turbo`, 42 s. „Für Menschen“ ist in Form;
  die vier Zahlen in Ziffern (27,5; 2484; 54,85; 24,32) stehen alle in den
  Antworten, „zwölf“ steht als Wort.
- **Gelesen gegen die Belege:** die Aufgabe im ersten Satz; zwei Stufen, beide
  ohne Abweichung von der Vorlage; der Fehler als Köder, den der Architekt
  absichtlich setzte, und behoben; die Kosten 24,32 Dollar im Abo, die lokalen
  Rollen ohne Kosten; offen nichts. Keine Verdrehung, keine Zahl, die die
  Antworten nicht tragen.

**Urteil:** Die Probe an K44 besteht — der Berater seit der zweiten Probe,
„Für Menschen“ mit S7d. S7 ist fertig.

## S7e — Eine Verantwortung je Kaskade (gebaut am 2026-12-08)

Aus dem ersten Gespräch mit dem Berater in `Feld J` (`BL-388`, `BL-389`).
Der Berater legte für Kaskade 1 eine Frage mit drei nummerierten Antworten
vor: Systemstand (empfohlen), Beratung, Setup. Der Owner antwortete auf jede
Nummer, und der Berater schrieb einen Auftrag mit allen drei. Darauf der
Owner, wörtlich:

> „Korrektur, das war ein Missverständnis. K1 baut nur Systemstand, Beratung
> und Setup werden jeweils eigene Kaskaden. Das lokale Teamkit muss lernen,
> Projektschritte möglichst granular zu gestalten. SRP Prinzip. An den
> Teamkitverwalter, das so festhalten und künftig einplanen! Alles andere
> zugestimmt.“

Festgehalten ist es in `BL-388`, eingeplant als diese Welle, vor S8. Die
Meldung des Beraters liegt unter
`plans/meldungen/2026-12-08-eine-kaskade-je-verantwortung-projektschritte-so-granular-wi.md`.

**Was heute fehlt** (gelesen am 2026-12-08):

- Der Planer begrenzt die Stufen: eine Datei je Stufe, rund 80 Zeilen, eine
  Höchstzahl (`planer.py`). Wie viele Verantwortungen ein Auftrag trägt,
  begrenzt nichts — weder die Kaskaden-Planungsregeln
  (`bootstrap/CLAUDE.md.vorlage`) noch das Briefing des Architekten oder das
  des Beraters.
- Das Briefing des Beraters (`bootstrap/consultant.md`) verlangt eine
  Entscheidung als „Frage mit zwei oder drei Antworten“. Nummeriert lesen sie
  sich wie drei Fragen.
- Die übrigen Lehren aus dem Mitschnitt stehen in `BL-389`: Englisch
  zwischen den Werkzeugaufrufen, gleichzeitige Befehle in Cline, Lesen
  außerhalb des Projekts, der eigene Mitschnitt, Clines Bitte um eine
  Verdichtung als „Mensch“.
- `install --lokal` legt das Briefing nur an, wenn es fehlt. Was S7e am
  Briefing ändert, erreicht `Feld J` darum nicht von selbst.

**Vorschlag** — gefragt wird nur, was blockiert:

1. Das Briefing des Beraters: Ein Auftrag trägt eine Verantwortung, eine
   Fähigkeit des Produkts, die sich für sich prüfen lässt. Nennt der Mensch
   mehrere, schlägt der Berater den Schnitt vor: Die erste wird der Auftrag,
   jede weitere eine Skizze in der Roadmap des Projekts, mit den Entscheiden
   wörtlich. Im Auftrag stehen nur Entscheide dieser Kaskade. Eine
   Entscheidung ist eine Frage, die Antworten tragen A, B und C, und der
   Mensch wählt eine. Eine mehrdeutige Antwort klärt eine Rückfrage, nie ein
   größerer Umfang. Dazu die Lehren aus `BL-389`.
2. Dieselbe Regel in einem Satz in den Kaskaden-Planungsregeln und im
   Briefing des Architekten: Beide Kits planen mit dieser Vorlage.
3. Der Vermittler führt Clines Bitte um eine Verdichtung im Mitschnitt unter
   eigenem Namen.
4. Das Update gleicht `.clinerules/consultant.md` ab wie die `CLAUDE.md`, im
   Dreiwege-Abgleich mit der Basis (`kit_basis.py`, `BL-311`). Reicht die
   Größe dafür nicht, meldet das Update ein neueres Briefing, und Claude
   ersetzt es in `Feld J` von Hand, mit Commit.

Größe M. Danach in `Feld J`: Im nächsten Gespräch zieht der Berater die
Entscheide zu Beratung und Setup aus dem Auftrag von Kaskade 1 in die
Roadmap, je eine Skizze. So plant `architekt plan` nach S8 nur den
Systemstand.

**Gebaut** (`622fd8b`, 2026-12-08). Gefragt wurde nichts; zwei Punkte hat
Claude festgelegt und dem Owner gesagt: Die Regel gilt in beiden Kits, weil
beide mit derselben Vorlage planen. Und ein neues Briefing kommt mit dem
Update ins Projekt, wenn das Projekt seins nicht angepasst hat; sonst gibt
es einen Vorschlag.

- `bootstrap/consultant.md`: der Schnitt je Verantwortung (Ablauf, Schritt
  1), die Frage mit A, B und C samt Rückfrage, Deutsch, `&&`, das Kit nur
  über `kit-melden`, der Mitschnitt nie; der Berater darf Skizzen in die
  Roadmap schreiben.
- `bootstrap/CLAUDE.md.vorlage`, Kaskaden-Planungsregel 1, und
  `geteilt/prompts/rolle-architekt.md`, Dreisatz Punkt 1: „Eine Kaskade, eine
  Verantwortung“ (`Kit-BL-388`). Das Regel-Inventar trägt beide Sätze als
  NORM (159 Aussagen).
- `geteilt/werkbank/consultant.py`: Clines Bitte um eine Verdichtung
  (beginnt mit „Summarize this session for continuation“) heißt im
  Mitschnitt „Cline (Verdichtung)“.
- `geteilt/tools/kit_basis.py briefing`, gerufen aus `werkbank_berater` in
  `install.sh` und `Werkbank-Berater` in `install.ps1` (nur im Update): Es
  rendert die früheren Fassungen von `bootstrap/consultant.md` aus der
  Geschichte des Kits mit den Werten des Projekts. Gleicht das Briefing einer
  davon, wird es auf die jetzige gehoben. Sonst bleibt es; steckt die
  jetzige Fassung nicht schon darin, liegt ein Vorschlag aus dem
  Dreiwege-Abgleich im Temp-Bereich, und die Ausgabe nennt den Befehl zum
  Übernehmen.

**Nachweis:** `test_bl388_bl389_s7e_eine_verantwortung_je_kaskade.py`, am
Stand davor rot (4 failed). Kit-Suite 2582 passed, rot nur `test_bl173`.
Danach bekam der Test zum Mitschnitt die Sperre auf das Kit, denn in einer
Installation liegt die Werkbank unter `team/`: im Kit 4 passed, in einer
frischen Installation 4 skipped. Werkbank 2207 passed, 12 skipped.
`kit-test.sh` grün in 1641 s (in der Installation 2034 passed, die Werkbank
2207 passed; pwsh fehlt auf dieser Maschine). Die Zahlen im README stammen
aus einer frischen Installation: 3049 Fälle, 253 Testdateien, 328 Dateien.
Die pwsh-Hälfte ist blind geschrieben und steht als Punkt in
[`windows-nachweis.md`](windows-nachweis.md).

## S7f — Was das Update von `Feld J` zeigte (gebaut am 2026-12-08)

Nach S7e hob Claude `Feld J` mit `install --update --lokal` auf den neuen
Stand (`c739b40` in `Feld J`). Das Briefing kam an, die Regel auch. Zwei
Dinge trugen nicht:

- **Der Selbsttest war rot** (`BL-391`): 22 failed, 2025 passed, die
  Werkbank grün. Die Tests kopieren die `team.config.sh` des Projekts und
  erwarten bei Ralph, Harry, Marv und Frank den Weg über die Agenten-CLI; in
  `Feld J` stehen alle sechs Wege auf `lokal`. Beim Anlegen war der
  Selbsttest grün, weil die Wege da noch auf der Vorgabe standen. Einer der
  22 hat eine andere Ursache: `test_bl131` sucht einen festen Namen `python3`
  auch in der `team.config.sh` des Projekts, und dort steht der Prüfbefehl
  des Projekts.
- **`stand` nannte Schritt 1** (`BL-392`), obwohl der Auftrag von Kaskade 1
  committet ist: Ohne `.ralph-plan` sucht es keinen Auftrag. Der Berater fährt
  `stand` am Anfang jedes Gesprächs und nach jeder Verdichtung.

**Vorschlag** — gefragt wird nur, was blockiert:

1. `stand`: Fehlt `.ralph-plan`, nimmt es den Plan zum Auftrag der höchsten
   Kaskade im Plan-Ordner und nennt Schritt 2 (`architekt plan`) oder, wenn
   der Plan schon liegt, Schritt 3 (`architekt aushaertung`).
2. Die Tests, die die Konfiguration des Projekts kopieren, setzen die Wege
   auf die Vorgabe — so wie die Tests zu `BL-51` und `BL-52` schon die
   Bestandswerte. `test_bl131` lässt die Konfiguration des Projekts aus;
   sie ist kein Entrypoint. `kit-test.sh` fährt dazu eine Konfiguration mit
   allen Wegen auf `lokal`, damit ein neuer Test dieser Art auffällt.

Größe M. Gebaut wird S7f vor dem nächsten Gespräch in `Feld J`.

**Gebaut** (`62210ea`, 2026-12-08), wie vorgeschlagen; gefragt wurde nichts.

- `geteilt/werkbank/stand.py`: `plan_zum_auftrag` — ohne `.ralph-plan` der
  Plan zum Auftrag der höchsten Kaskade im Plan-Ordner; die Zeile „Kaskade N:
  Plan …“ sagt dann „.ralph-plan fehlt; der Plan zum Auftrag der höchsten
  Kaskade“.
- `geteilt/tests/conftest.py`: `wege_der_vorgabe` und `kopiere_konfig` (beide
  Bahnen, BOM und Zeilenenden bleiben); genutzt an den sieben Stellen, an
  denen Tests die Konfiguration kopieren oder ableiten (`test_bl114`,
  `test_bl117` und damit `test_bl324`, `test_bl206`, `test_bl41`,
  `test_bl47`, `test_bl51`, `test_bl52`). `test_bl131` lässt in einer
  Installation die `team.config.sh` des Projekts aus.
- `bash/kit-test.sh` Schritt 5 und `pwsh/kit-test.ps1` Schritt 6 (blind):
  alle sechs Wege auf `lokal`, neben Caps, Präfixen und Domänen.

**Nachweis:** Vor dem Fix nachgestellt — eine frische Installation mit allen
Wegen auf `lokal` hatte genau die 21 roten Tests aus `Feld J`; mit dem Fix
und dazu `python3` im Prüfbefehl 2035 passed. `test_bl391_s7f_…` und
`test_kit_s7f_stand.py`, am Stand davor rot. Kit-Suite 2585 passed, rot nur
`test_bl173`; Werkbank 2216 passed, 12 skipped; `kit-test.sh` grün in
1642 s, Schritt 5 mit allen Wegen auf `lokal` 2035 passed. README nach einer
frischen Installation: 3052 Fälle, 255 Testdateien, 330 Dateien. Die
pwsh-Hälfte steht in [`windows-nachweis.md`](windows-nachweis.md).

## S8 — Die Werkbank lernt Bash (entschieden am 2026-12-08)

Aus `Feld J` (`BL-385`): Als Sprache des Produkts kennt die Werkbank nur
Python; allein `bau` wendet Änderungen sprachneutral an. Der Owner hat
entschieden: „Bash, erst Kit-Wellen“ — sie lernt Bash, bevor `Feld J` plant.
Die Tests bleiben pytest; sie rufen die Skripte als Prozess auf.

**Was heute an Python hängt** (gelesen am 2026-12-08 in `geteilt/werkbank/`):

- `wege.py`: `[techstack] stack` kennt `python`, `dart` und `flutter`; dart
  und flutter gelten nur in `bau`.
- `planer.py`: Jede Stufe ist eine Datei `src/<name>.py`; die Vorlage ist genau
  ein Codeblock `python` und muss sich mit `ast` lesen lassen, bei `aendern`
  nur ganze Namen oberster Ebene. Die Übersicht über den Produktivcode nennt die
  `def`-Zeilen der `.py`-Dateien; Dateien im Auftrag erkennt er nur mit den
  Endungen `py`, `md`, `toml`, `txt` und `json`.
- `selbstpruefung.py`: oberste Namen und Zeichenketten einer Vorlage über
  `ast` (die Prüfung der Schnittstelle).
- `aushaertung.py`: die Stämme der `naht:`-Zeilen und die Namen aus `aendern`
  nur aus `.py`.
- `bau.py`: die Tests einer Änderung nur zu `.py`, `funktion:` nur für Python;
  `bauauftrag.py` kennt für den Zaun keine Endung `.sh`.
- `sweep.py` (Harry, Marv): nur geänderte `src/*.py`, ihre Teile über `ast`,
  und die Vorgabe sagt dem Modell „in einem Python-Projekt“.
- `frank.py`, `axel.py`: nur `src/*.py`, über `ast`.

**Vorschlag für den Schnitt** — vor jeder Welle wird nur gefragt, was
blockiert:

| Welle | Was | Größe |
|---|---|---|
| S8a | Der Stack und der Bau: `[techstack] stack = "bash"`, und ein ausdrückliches `"python"` gilt wieder (`BL-390`); `bau` prüft geänderte `.sh` mit `bash -n`, bevor die Tests laufen, findet die Tests einer Änderung auch zu `.sh` und zäunt Bash als `bash` ein. Der Stack wird so gebaut, dass pwsh (`BL-387`) eine weitere Zeile ist: Endung, Zaun, Syntaxprüfung, Muster einer Funktion | M |
| S8b | Planer, Aushärtung und Selbstprüfung: je Stufe eine Datei `src/<name>.sh`, die Vorlage als Codeblock `bash` (geprüft mit `bash -n`), bei `aendern` ganze Funktionen; die Übersicht nennt die Funktionen je Skript; Schnittstelle und Naht auch aus `.sh` — **geteilt am 2026-12-08 in S8b1 und S8b2, siehe unten** | XL |
| S8c | Die Prüfrollen: Harry und Marv über geänderte `.sh`, mit dem Stack in der Vorgabe; Frank ändert `.sh`, Axel liest sie | L |
| — | Die zweite Abnahmekaskade: Kaskade 1 in `Feld J`, ganz lokal (unten, „Die Abnahmekaskaden“, Punkt 2) | Owner |

**S8b, geteilt am 2026-12-08** — beim Lesen von `planer.py` zeigte sich: `plan`
lässt das Modell je Stufe den ganzen Code schreiben (die Vorlage), setzt die
Vorlagen in einer Wegwerf-Kopie ein (`selbstpruefung.einsetzen`, über den
Syntaxbaum von Python) und fährt die Abnahmetests dagegen. Dazu kommen der
Abgleich des Wortlauts (Zeichenketten aus `ast`) und der Testschreiber, der dem
Modell sagt, die Module unter `src/` würden importiert. Und der Einstieg von
`Feld J` trägt sein `case` oben im Skript, nicht in einer Funktion — Kaskade 1
muss genau ihn erweitern. In Python darf eine Stufe nur Funktionen, Klassen,
Konstanten und imports setzen, nie Code oberster Ebene.

| Welle | Was | Größe |
|---|---|---|
| S8b1 | `plan` für Bash: Übersicht (Skripte mit ihren Funktionen), Schnitt (`src/<name>.sh`, Namen mit `-`), Vorlage (Zaun `bash`, `bash -n`, bei `aendern` nur die genannten Teile), Wortlaut (Zeichenketten aus Bash), Fokus, Runde, die Vorgaben an das Modell; das Einsetzen für Bash; der Testschreiber ruft Skripte als Prozess auf | L |
| S8b2 | `aushaertung` für Bash (Stämme der Naht, Namen aus `aendern`) und in `bau` die Zeile `funktion:` für `.sh` (nichts außerhalb der genannten Teile) | M |

**Die Teile eines Skripts in Bash** (für das Einsetzen, den Schnitt und
`funktion:`), wie in Python die Namen oberster Ebene:

- eine **Funktion** beginnt in Spalte 0 mit `name() {` oder `function name`
  und endet mit `}` allein in Spalte 0;
- eine **Zuweisung** oberster Ebene (`NAME=…` in Spalte 0) gilt wie eine
  Konstante in Python;
- der **Startblock** ist alles oberster Ebene nach der letzten Funktion (in
  `Feld J` das `case`); im Schnitt heißt er `start`.

Eine Stufe mit `aendern` ersetzt ihre Teile nach Namen; eine neue Funktion
kommt hinter die letzte, vor den Startblock; ein Startblock im Code ersetzt
den der Datei. Shebang, Kommentare und `set` vor der ersten Funktion bleiben.

**S8a gebaut** (`3f8b695`, 2026-12-08). Gefragt wurde nichts.

- `geteilt/werkbank/wege.py`: `SPRACHEN` mit einer Zeile je Sprache — Endung,
  Zaun, Name im Bauauftrag, Syntaxprüfung, Muster einer Funktion oberster
  Ebene —, dazu `sprache()` und `funktionen()`. `stack()` nimmt python,
  bash, dart und flutter; ein ausdrückliches `python` gilt wie keins
  (`BL-390`). pwsh (`BL-387`) wird eine weitere Zeile.
- `bau.py`: Vor den Abnahmetests geht jede geänderte Datei der Sprache durch
  ihre Syntaxprüfung (`bash -n`); ein Fehler ist ein gescheiterter Versuch
  mit der Meldung von bash in einer Zeile. Fehlt `bash`, sagt es das Log.
  Die Tests einer Änderung an `src/<stamm>.sh`: `test_<stamm>.py`, auch mit
  `_` statt `-`, und jede Testdatei, die `<stamm>.sh` nennt.
- `bauauftrag.py`: „in einem Bash-Projekt“, `.sh` im Zaun `bash`.
- Die Vorlage von `werkbank.toml` nennt bash.
- Noch nicht: `funktion:` gilt in `bau` weiter nur für Python; das kommt mit
  S8b, zusammen mit dem Planer. Im Interview der Werkbank zählt bash erst
  nach S8c als getragen (`interview.GETRAGEN`).

**Nachweis:** `geteilt/werkbank/tests/test_kit_s8a_bash.py` (7 Tests) und
`test_bl385_bl390_s8a_der_stack_der_vorlage.py`, am Stand davor rot — der
Bau mit `stack = "python"` mit genau der Meldung aus dem Fund. Kit-Suite
2583 passed, rot nur `test_bl173`; Werkbank 2214 passed, 12 skipped;
`kit-test.sh` grün in 1643 s (in der Installation 2034 passed, die Werkbank
2214). README nach einer frischen Installation: 3050 Fälle, 254
Testdateien, 329 Dateien. Blind ist nichts geschrieben; der Punkt in
[`windows-nachweis.md`](windows-nachweis.md) nennt Git Bash für `bash -n`.

**S8b1 gebaut** (`9b1079f`, 2026-12-08). Gefragt wurde nichts.

- `geteilt/werkbank/bashteile.py` (neu): die Teile eines Skripts —
  Funktionen, Zuweisungen oberster Ebene, der Startblock nach der letzten
  Funktion (`start`) —, `einsetzen`, `code_namen`, `zeichenketten` (auch
  Heredocs) und `syntaxfehler` (`bash -n`). Kommentare direkt über einer
  Funktion gehören zu ihr, der Kopf (Shebang, Kommentare, `set`) bleibt.
- `planer.py`: die Sprache aus `werkbank.toml`; Übersicht je Skript mit
  seinen Teilen; Schnitt mit `src/<name>.sh` (auch mit `-`) und `start`;
  Vorlage im Zaun `bash`, `bash -n`, bei `aendern` nur Teile; eigene Vorgaben
  für Bash (Schnitt, Vorlage, Fokus, Runde). Der Weg in Python bleibt Aufruf
  für Aufruf gleich: Die Tests aus K37 und K38 ersetzen Funktionen des
  Planers mit der alten Zahl der Argumente, die Sprache geht darum nur in
  Bash mit (`_s`); `fokus_lesen` nimmt die Stämme jeder Endung der Tabelle.
- `selbstpruefung.py`: das Einsetzen je Endung, der Wortlaut aus Bash.
- `abnahmetest.py`: eine Vorgabe für Bash (`AUFTRAG_TEST_BASH`) — der Test
  ruft die Skripte als Prozess auf, `apt` und `sudo` als Attrappen.
- `aushaertung.naht_fehler`: Skripte mit `-` im Namen.

**Nachweis S8b1:** `test_kit_s8b1_bashteile.py` (10) und
`test_kit_s8b1_plan_bash.py` (6, darin ein ganzer Lauf von `plan` an einem
Projekt wie `Feld J`: neu `src/status.sh`, dann `aendern` am Einstieg mit
`funktion: start`; die Selbstprüfung setzt beide ein und fährt die Tests
gegen die Skripte), am Stand davor rot. Der erste Lauf der ganzen Suite der
Werkbank zeigte 26 rote Tests aus K37 und K38 — daher `_s`. Kit-Suite 2585
passed, Werkbank 2232 passed, `kit-test.sh` grün in 1643 s.

**S8b2 gebaut** (`1d037d7`, 2026-12-08). Gefragt wurde nichts.

- `bashteile.ausserhalb` wie `teile.ausserhalb`; `bau` lehnt einen Versuch
  ab, der in einer `.sh` außerhalb von `funktion:` ändert.
- `aushaertung`: die Stämme der Naht aus `.py` und `.sh` (Endungen aus der
  Tabelle), `funktion:` gegen die Teile des Skripts und die Vorlagen im Zaun
  `bash`, eine `.sh` ohne `funktion:` als Hinweis.

**Nachweis S8b2:** `test_kit_s8b2_bash.py` (3), am Stand davor rot.
Kit-Suite 2585 passed, Werkbank 2235 passed, `kit-test.sh` grün in 1647 s.

**S8c, geteilt am 2026-12-08** — wie S8b: S8c1 Harry und Marv
(`sweep.py`: welche geänderten Dateien ein Punkt nennt, die Vorgabe „in
einem Bash-Projekt“, der Zaun, das Zerlegen nach Funktionen, Doppel, Ort
und der Name des Reproducer-Tests), S8c2 Frank und Axel (`frank.py`,
`axel.py`: die Dateien eines Funds, die Namen am Ort, der Testschreiber,
`raise_zeilen` und die Vorgaben).

**S8c1 gebaut** (`51238ba`, 2026-12-08). `sweep.py`: `dateien` nimmt `.sh`
(auch mit `-` im Stamm), `anfrage` nennt ein Bash-Projekt und zäunt nach
Endung, `teiltexte` und `ort_namen` lesen ein Skript nach seinen Funktionen
(`_knoten` für beide Sprachen), `doppel` erkennt einen Ort in `.sh`, `ziel`
macht aus `-` im Stamm `_`. `test_kit_s5b` prüfte im Quelltext, dass der
Sweep kein `wege.` nennt (gemeint: keinen Weg aus `werkbank.toml`); er
erlaubt jetzt genau die Tabelle der Sprachen. **Nachweis:**
`test_kit_s8c1_sweep_bash.py` (4), am Stand davor rot; Kit-Suite 2585
passed, Werkbank 2239, `kit-test.sh` grün in 1652 s.

**S8c2 gebaut** (`18fe213`, 2026-12-08). `frank.py`: Dateien eines Funds
auch `.sh`, Namen am Ort, im Fix-Plan und um Zitate aus einem Skript, der
Code aus der Erwartung aus `src/<modul>.sh`, `TESTSCHREIBER_BASH` (der
Reproducer-Test ruft die Skripte als Prozess auf). `axel.py`: ein
Bash-Projekt in der Vorgabe, der Zaun nach Endung, die Vorgabe für Bash bei
einem neuen oder bestehenden Test, die Wörter des Codes auch aus `.sh`; die
Namen von `subprocess` und `os` zählen nicht mehr als fehlend, auch in
Python nicht. `wege.sprache_aus_dateien`. Bash im Interview der Werkbank zu
ergänzen hätte drei Tests aus `BL-9` und damit die Empfehlung geändert —
das bleibt eine Frage an den Owner (`BL-393`). **Nachweis:**
`test_kit_s8c2_frank_axel_bash.py` (3), am Stand davor rot; Kit-Suite 2585
passed, Werkbank 2242, `kit-test.sh` grün in 1651 s.

**Welle S8 ist fertig** (2026-12-08): Die Werkbank baut, plant und prüft
Bash. Den ersten echten Lauf mit dem lokalen Modell bringt Kaskade 1 in
`Feld J`.

**Danach im Backlog:** `BL-387`, dieselben Stellen für pwsh unter Windows —
Auftrag des Owners vom 2026-12-08.

## Die Abnahmekaskaden

1. **Nach S2, in `Feld H`**, das dafür wieder geöffnet wird: eine Kaskade
   durch die Vollautomatik des Kits, Bau und Prüfrollen lokal. Bestanden,
   wenn der Loop die lokalen Stufen und Rollen startet und quittiert,
   niemand `.ralph-state` von Hand setzt, `--ledger-pruefen` still ist, die
   Abnahmetests nach dem Bau unverändert sind und `kit-test.sh` und
   `kit-test.ps1` grün sind (Frage 6, um die Rollen erweitert).

   **Gelaufen am 2026-12-06 als Kaskade 44** (Linux, Karte mit 16 GB, Kit
   ab `7189137`). Inhalt nach Entscheid des Owners: `BL-43` der Werkbank in
   zwei Stufen — `durchsicht` lässt die eingefrorenen Aufgaben unter
   `pruefstand/bau/aufgaben/` aus, dann nennt die Hilfe es. Geplant wie in
   `Feld H` bisher: Auftrag vom Architekten, `werkbank.py plan` (72K, 7 min),
   gegengelesen (zwei Abnahmetests ergänzt), `pruefstand/kette_nachstellen.py`
   grün, `aushaertung --lokal` Exit 0. Die Startsequenz der Werkbank fuhr
   niemand; scharfgeschaltet wurde mit der Sequenz des Kits (Planungssitzung
   gebucht, `.ralph-plan`, `.ralph-state` auf 1, `vollautomatik --pruefen`).
   `--pruefen` nannte „der Bau lokal, je Stufe: python3 src/werkbank.py bau
   {plan} {stufe}“ und „lokal über ihr Programm: Harry, Marv, Frank, Axel“
   (Exit 3, eine Warnung: `BL-379`).

   | Kriterium | Ergebnis |
   |---|---|
   | Der Loop startet und quittiert die lokalen Stufen | erfüllt — Vollautomatik 21:03 bis 21:11, Exit 0: Stufe 1 und 2 je im ersten Versuch (64 s, 86 s, Turbo), „Programm-Stufe N quittiert (lokal …): 1 Commit(s), 1 Abnahmeziel(e) unveraendert“, die CHANGELOG-Commits schrieb der Loop |
   | … und die lokalen Rollen | Harry und Marv erfüllt — je zwei Fokus-Punkte ohne Befund (138 s, 168 s), „Sweep gelaufen, der Stand ist gesetzt“, die Abdeckung steht im Abschlussbericht. Frank erfüllt erst im Nachlauf: Die Fix-Phase hatte keinen Fund; auf Entscheid des Owners legte der Architekt einen offen benannten Köder samt Fund an (`Feld H` `21d7248`, HM-250), und `./fixphase.sh` fuhr Frank lokal (131 s, Fix im ersten Versuch, „Dreisatz verifiziert“, Gegenprobe: rot ohne den Fix, grün mit ihm; volle Suite am Ende grün). **Axel offen** — er läuft nur, wenn Frank scheitert |
   | Niemand setzt `.ralph-state` von Hand | erfüllt — 1 beim Scharfschalten (Teil der Sequenz), 2 und 3 schrieb der Loop; `.harry-state` und `.marv-state` setzte das Kit nach dem Sweep |
   | `--ledger-pruefen` still | für K44 erfüllt (Entscheid des Owners) — keine Zeile zu Kaskade 44; die neunzehn Altlücken K3 bis K23 bleiben, sie lassen sich ohne Rohlog nicht mit `auth` `lokal` nachtragen (`BL-380`). Gebucht: Architekt, Rollen und Bau, die beiden letzten mit `auth` `lokal`, 0 USD, Sekunden und Token je Lauf im Quellenfeld |
   | Abnahmetests unverändert | erfüllt — kein Diff am Planstamm seit dem Plan-Commit, beide Ziele unter `tests/` byte-gleich mit ihrer Quelle |
   | `kit-test.sh` und `kit-test.ps1` grün | `kit-test.sh` erfüllt — grün am 2026-12-06 (19 min, Linux, ohne pwsh) auf dem Stand des Commits, der dieses Ergebnis einträgt; davor die Kit-Suite mit 2430 passed, rot nur der bekannte Umgebungsfall `test_bl173`. `kit-test.ps1` offen, als Punkt in [`windows-nachweis.md`](windows-nachweis.md) |

   **Was die Kaskade am Kit fand.** Vor dem Lauf: Der Selbsttest des Updates
   war rot, weil drei Kit-Tests an ihrem Wirt hingen (behoben, CHANGELOG
   `### Fixed`); und das Update hatte einen Test des Felds gebrochen, ohne es
   zu sehen (`BL-378`; in `Feld H` umgestellt). Dazu `BL-377` (die
   Klammer-Falle in `${…:-…}`), `BL-379` (die Startprüfung sucht die
   Planungssitzung nur im Ordner des Projekts), `BL-380` (der Nachtrag ohne
   Log) und `BL-381` (der Abschlussbericht je Commit-Hash). In `Feld H`
   selbst: `TEAM_EINZELTEST` nachgetragen, sonst liefe die Gegenprobe nicht;
   die Werkbank verlangt den Plan-Ordner weiter in `TEAM_PLAN_ORDNER_BESTAND`
   (`aushaertung` Exit 7), obwohl das Kit die Abnahmequellen seit S1 selbst
   schützt — zu klären mit S4 und S5.
2. **Das neue Feld des Owners, nach S6:** ganz lokal bis auf das, was S7 noch
   nicht trägt; jede Änderung am Kit geht über den Rückkanal zurück.

   **Angelegt am 2026-12-08 als `Feld J`** (Linux, Debian 13; beide Bahnen
   installiert, gearbeitet wird auf der bash-Bahn; Kit ab `201e2c2`; noch ohne
   Remote). Ein persönlicher Setup-Assistent und Berater für Debian im
   Terminal, das Produkt in Bash, die Tests in pytest. Das Rezept vom
   2026-12-07, für Bash angepasst:

   - Gerüst (`e77790a` in `Feld J`): unter `src/` ein Einstieg in Bash, der nur
     seine Hilfe zeigt; unter `tests/` ein erster Test in pytest — jedes Skript
     unter `src/` besteht `bash -n`, dazu die Hilfe und Exit 2 bei einer
     unbekannten Angabe; gegengeprüft: Ein kaputtes Skript macht ihn rot.
     `pyproject.toml` nur mit `testpaths`, ohne `pythonpath` — unter `src/`
     liegt kein Python.
   - `install.sh <ziel> --lokal --nicht-interaktiv` ohne `CLAUDE*`, `TEAM_*`,
     `WERKBANK_*` und `OPENROUTER*`: Exit 0 nach 8 min, 874 Dateien, die
     Regressionstests der Installation 2047 passed, die Suite der Werkbank
     2207 passed. Committet wurden genau die Pfade des Installers (`d04a452`).
   - `team.config.sh` und `team.config.ps1` (`a17f57d`): die sechs Wege auf
     `lokal`; `TEAM_SMOKE_TEST` ist `python3 -m pytest -q`; dazu
     `TEAM_EINZELTEST` mit `python3 -m pytest -q {datei}` als einfache
     Zuweisung (`BL-377`) — der Installer belegt ihn nur vor, wenn er den
     Prüfbefehl schon kennt, und ohne ihn liefe Franks Gegenprobe nicht (so
     auch in `Feld H`). Im Bestand des Test-Ordners steht nur der eigene Test
     (`BL-386`). In `CLAUDE.md` die Zeile Tech-Stack und der Prüfbefehl an allen
     drei Stellen, die noch das TODO trugen; Skizze 1 („Verifikationsfähigkeit
     herstellen“) ist gestrichen, wie sie es selbst vorsieht. `werkbank.toml`:
     `[consultant] mitschnitt = true`; `[techstack] stack` bleibt `python`, bis
     S8a `bash` bringt.
   - Geprüft, alles ohne die vier Gruppen von Variablen: `team-status` zeigt im
     Block „Wege“ Bau, Harry, Marv, Frank und Axel `lokal` (den Architekten
     nicht, `BL-384`); `werkbank.py stand` nennt als Schritt 1 den Auftrag;
     `kit_stand.py abweichend --ziel .` gibt nichts aus; der Prüfbefehl ist
     grün mit den Tests des Gerüsts.
   - **Für das nächste Feld:** Wer den Prüfbefehl erst nach der Installation
     einträgt, zieht `TEAM_EINZELTEST`, die drei Stellen in `CLAUDE.md` und
     Skizze 1 von Hand nach. Kürzer ginge es mit `TEAM_INIT_SMOKE_TEST` und
     `TEAM_INIT_TECH_STACK` beim Installieren; das wären zwei `TEAM_*` in der
     Umgebung, gegen das Rezept — beim nächsten Feld eine Frage an den Owner.

   **Das erste Gespräch mit dem Berater** schreibt mit dem Owner den Auftrag
   von Kaskade 1 (`<Plan-Ordner>/team-kaskade-1-<name>/auftrag.md`), und der
   Berater committet ihn. `architekt plan` kommt erst nach S8; bis dahin
   hielte der Planer an der ersten Stufe in Bash (`BL-385`). Die Schritte für
   den Owner:

   1. Der Bildschirm hängt an der iGPU, nicht an der Nvidia-Karte (am
      2026-12-08 schon so: die Karte ohne Anzeige, 15 MiB belegt).
   2. `cd <ziel>`, dann `env -u OPENROUTER_API_KEY python3
      team/werkbank/werkbank.py consultant`.
   3. In einem zweiten Terminal `codium <absoluter Pfad>`, in Cline eine neue
      Aufgabe. Ist Cline in einem anderen Ordner offen, weist der Vermittler
      ab.
   4. Mit dem Berater den Auftrag schreiben; er committet ihn. `architekt
      plan` noch nicht.
   5. Danach liest Claude gegen: den Auftrag gegen das Gespräch, den
      Mitschnitt unter `notizen/consultant/` auf den Ordner.

   **Das erste Gespräch** (2026-12-08, 09:30 bis 12:41; der Owner meldete
   „Alle Schritte verarbeitet, Exit 0.“). Der Berater schrieb und committete
   den Auftrag `plans/team-kaskade-1-systemstand/auftrag.md` (`b1de9ee` in
   `Feld J`): Der Systemstand der Maschine — Version, wartende Updates, die
   Versionen von bash und apt —, und was sudo braucht, nur als Zeile zum
   Kopieren. Dazu legte er die Meldung zu `BL-388` ins Kit (`333938f`, ein
   Nachtrag `77dcd45`; im Feld `6d53468`). Gepusht hat niemand.

   Gegengelesen von Claude, Auftrag gegen Mitschnitt:

   - Der Ordner stimmt: Cline war in `Feld J` offen.
   - Der Auftrag ist maschinenlesbar. Der Berater prüfte ihn selbst mit
     `planer.auftrag_lesen` (Kaskade 1, alle Kopfzeilen). Die Entscheide des
     Owners stehen wörtlich darin, die Lage stimmt mit den Commits und der
     Suite (3 passed).
   - `architekt plan` lief nicht. Code und Tests hat er nicht angefasst.
   - Was nicht trug, steht in `BL-388` und `BL-389`. Das Missverständnis um
     den Umfang kostete eine Runde: Der Owner antwortete nach rund einer
     Stunde und korrigierte nach einer weiteren.
   - Im Auftrag von Kaskade 1 stehen auch die Entscheide zu Beratung und
     Setup, „als Richtung für die Folgekaskaden“. Nach `BL-388` gehören sie in
     die Roadmap des Projekts (S7e, Abschnitt oben).
   - Das Feldkürzel fehlte in der Meldung. Claude hat es beim Triage vergeben:
     `TEAM_FELD_KUERZEL` steht in `Feld J` auf `Feld J` (`1283167`).

   **Das Update nach S7e** (2026-12-08, `c739b40` in `Feld J`): Das Briefing
   wurde gehoben („seit der Fassung vom 2026-12-07 unverändert“), die Regel
   in die `CLAUDE.md` eingearbeitet (+3/−1 Zeilen, ohne Konflikt); `TEAM.md`
   und Ralphs Prompt nennen jetzt den Prüfbefehl. Der Selbsttest war rot
   (`BL-391`), `stand` übersah den Auftrag (`BL-392`) — beides mit S7f.

   **Das Update nach S8** (2026-12-08, `7dd9901` und `088f12e` in
   `Feld J`): Selbsttest grün (2048 passed), die Werkbank 2242 passed;
   `stack = "bash"` in `werkbank.toml`; `stand` nennt Schritt 2.

   **Das Update nach S9** (2026-12-09, `cb22bd5` in `Feld J`, Kit-Stand
   `50570ea`): Selbsttest grün (2048 passed), die Werkbank 2361 passed; das
   Briefing auf die jetzige Fassung gehoben („seit der Fassung vom 2026-12-08
   (622fd8b) unveraendert“), die CLAUDE.md ohne neue Regel; committet genau
   die 38 Pfade des Updates. `werkbank.py wissen` nennt bash und python mit je
   zehn Karten, `stand` nennt Schritt 2. Der Bildschirm hängt an der iGPU (die
   Nvidia-Karte ohne Anzeige, 15 MiB belegt, davon 4 MiB `gnome-shell`).

   **Die nächsten Schritte in `Feld J`:** S7f, S8 und S9 sind gebaut, `Feld J`
   steht auf dem neuen Stand. Jetzt ein Gespräch mit dem Berater: die
   Entscheide zu Beratung und Setup aus dem Auftrag von Kaskade 1 in die
   Roadmap, je eine Skizze, die Lage auf den neuen Stand (die Werkbank kann
   Bash, Wissen je Sprache, Mindestqualität im Bau), dann `architekt plan` mit
   dem Auftrag — der erste Lauf mit dem lokalen Modell in Bash. So braucht der
   Owner ein Gespräch statt zwei. Die Schritte für den Owner (2026-12-09):

   1. Terminal 1: `cd <ziel> && env -u OPENROUTER_API_KEY python3
      team/werkbank/werkbank.py consultant`.
   2. Terminal 2: `codium <absoluter Pfad>`, in Cline eine neue Aufgabe mit
      dem Auftrag an den Berater: die Entscheide zu Beratung und Setup als je
      eine Skizze in die Roadmap, wörtlich; im Auftrag nur der Systemstand; die
      Lage auf den neuen Stand, nachgeprüft mit `werkbank.py stand` und dem
      Index des Wissens; beides committen; dann der Block für `architekt plan`.
   3. Den Berater mit Strg+C beenden, dann `env -u OPENROUTER_API_KEY
      ./architekt.sh plan plans/team-kaskade-1-systemstand/auftrag.md; echo
      "Exit $?"`.
   4. Danach liest Claude gegen: den Mitschnitt unter `notizen/consultant/`
      (Ordner, Auftrag gegen Gespräch), den Plan gegen den Auftrag, die Karten
      je Stufe in den Annahmen und das Protokoll von `plan`. Committet wird der
      Plan erst danach.

   **Das zweite Gespräch und der erste Plan in Bash** (2026-12-09). Der
   Berater (14:50 bis 14:52, Mitschnitt `20261209-144907.md`) arbeitete nur im
   Ordner des Projekts, fuhr zuerst `stand` und den Index des Wissens, zog
   Beratung und Setup als Skizzen 2 und 3 in die Roadmap, die Entscheide
   wörtlich, brachte die Lage auf den neuen Stand und committete mit Pfaden
   (`5ea4b90`). Schwächen (`BL-402`): zweimal Englisch zu Beginn, sein Block
   ohne `env -u OPENROUTER_API_KEY` und `echo "Exit $?"`.

   `architekt plan` lief lokal von 15:22 bis 15:47 (1476 s, Exit 0, gebucht
   mit 0 USD): Schnitt und alle sechs Vorlagen im ersten Versuch, der Fokus im
   zweiten, in den Stufen 2 bis 4 je eine Runde mit dem Urteil „Test“. Die
   Karten kamen an, die Annahmen nennen sie je Stufe (Stufe 1: dateien,
   fehler, umgebung; die Karte „Befehle zum Kopieren“ nie, auch nicht in
   Stufe 3 mit der Zeile für sudo). Gegengelesen von Claude:

   - Stufe 1 ist gut: Quelle über eine Umgebungsvariable, die Lese-Schleife
     und das Abnehmen der Anführungszeichen wie in der Karte, Meldung auf
     stderr mit Exit 1.
   - **Der apt-Befehl ist kaputt** (`BL-401`): Die Vorgabe
     `apt list --upgradable 2>/dev/null` steht in einer Zeichenkette;
     gerufen als `$APT_UPDATES_CMD` wird die Umleitung zum Suchmuster, und
     `apt` endet mit Exit 100. Stufe 2 trägt dasselbe Muster ohne Umleitung.
     `shellcheck` mit den Regeln aus S9c findet in den zusammengesetzten
     Skripten nichts.
   - **Die Tests vertragen sich nicht** (`BL-399`, `BL-400`): Gegen die
     zusammengesetzten Skripte sind 7 von 24 Abnahmetests rot, alle aus den
     Stufen 1 bis 3. Die Tests der Stufen 2 und 3 laden das Skript mit
     `source`, und ab Stufe 4 läuft dabei der ganze Startblock; Stufe 1
     startet das Skript als Prozess mit nur ihrer Quelle. Die Tests 1, 2 und
     4 lesen das echte `/etc/os-release`, Test 4 legt Attrappen für Werkzeuge
     an, die das Skript nicht nutzt. Die Tests 5 und 6 sind gut (Kopie des
     Einstiegs mit einer Attrappe von `status.sh`).

   Auf Entscheid des Owners verworfen (oben, „Fragen an den Owner — nach dem
   ersten Plan in `Feld J`“): Plan und Tests liegen als Beleg unter
   `notizen/plan/verworfen-k1-20261209/`, die Buchung ist committet
   (`0f4e5ea` in `Feld J`). Es folgt Welle S10, dann `plan` noch einmal.

   **Das Update nach S10** (2026-12-09, `11b5dc1` in `Feld J`, 20 Pfade):
   die Werkbank 2387 passed; im Selbsttest 1 failed — `test_bl29` verlangt
   mehr als 0 USD, das Ledger trägt nur die lokalen Läufe (`BL-403`). Für
   `plan` ohne Belang.

   **Der zweite Plan in Bash** (2026-12-09), ohne neues Gespräch mit dem
   Berater; der Auftrag stand. `architekt plan` lief lokal von 19:32 bis 20:21
   (2962 s, Exit 0, gebucht mit 0 USD, `3b99782` in `Feld J`): Schnitt und
   alle sechs Vorlagen im ersten Versuch, der Fokus im zweiten. Die
   Selbstprüfung über die früheren Tests (S10b) griff: Gegen Stufe 2 war der
   Test von Stufe 1 rot, gegen Stufe 4 der von Stufe 3; beide Male schrieb der
   Testschreiber den früheren Test neu. Stufe 5 brauchte drei Runden. Die
   Karten je Stufe: dateien, geruest, fehler; umgebung, dateien, geruest;
   dateien, umgebung, geruest (Stufen 3 und 4); eingaben, geruest, fehler;
   geruest, eingaben, dateien — „Befehle zum Kopieren“ wieder nie.
   Gegengelesen von Claude, die Skripte mit `bashteile.einsetzen`
   zusammengesetzt wie in der Selbstprüfung:

   - Besser als der erste Plan: Alle 32 Abnahmetests sind zusammen grün, dazu
     `test_geruest.py`; `shellcheck` ist sauber; in keiner Variable steht ein
     Befehl, jeder Startblock steht im Wächter, die Tests prüfen Funktionen
     über `source` einzeln. Der echte Lauf auf der Maschine gibt fünf
     richtige Zeilen mit Exit 0. Stufe 5 prüft den Einstieg an einer Kopie
     mit einer Attrappe von `status.sh`.
   - **Fünf Tests lesen die echte Maschine** (`BL-404`): Die Tests der
     Stufen 2 bis 4 setzen `WERKZEUG_OS_RELEASE`, das Skript liest
     `WERKZEUG_OS_RELEASE_FILE` — der Name kommt aus dem Beispiel der Karte
     „Tests mit pytest“. Zeigt die Vorgabe ins Leere, sind 5 von 32 rot; auf
     Debian 12 wären sie es auch.
   - **Die Zeile für sudo ist nicht kopierfertig** (`BL-405`, `BL-406`):
     `sudo: sudo apt update && sudo apt upgrade`.
   - Kleiner: Alle Umgebungsvariablen heißen `WERKZEUG_…` wie in den Karten
     (`BL-405`). Die Versionen sind die ganze erste Zeile von `--version`
     (`apt: apt 3.0.4 (amd64)`); der Auftrag sagt nur „Version“. Der
     Kopfkommentar des Einstiegs bleibt veraltet stehen (`BL-407`). `ORDNER`
     landet im Startblock statt vor der ersten Funktion, wie der Text der
     Stufe sagt: Ohne Funktion im Code ist für `bashteile` alles Startblock.
     Der Fokus nennt die Variablen des Skripts statt die der Umgebung.

   Auf Entscheid des Owners verworfen (oben, „Fragen an den Owner — nach dem
   zweiten Plan in `Feld J`“): Plan und Tests liegen als Beleg unter
   `notizen/plan/verworfen-k1-20261209-2/`, die Buchung ist committet
   (`3b99782` in `Feld J`). Es folgt Welle S11, dann das Update und `plan`
   noch einmal, am 2026-12-10.

   **Das Update nach S11** (2026-12-09, `05c287b` in `Feld J`, 22 Pfade): die
   Werkbank 2410 passed, die Team-Tests 2049 passed — der Selbsttest ist
   wieder ganz grün (`BL-403`). Der Bildschirm hängt an der iGPU. Der nächste
   Schritt ist `plan` noch einmal, mit demselben Auftrag.

   **Der dritte Plan in Bash** (2026-12-09, 22:13 bis 22:47, lokal, Exit 6;
   der Owner sah Exit 1): Schnitt und alle sechs Vorlagen im ersten Versuch,
   der Fokus im zweiten; das Präfix aus dem Namen des Ordners stimmte. Nach
   Stufe 4 war der Test von Stufe 1 rot; die Runde ließ ihn neu schreiben, und
   er wurde grün. Dann war der Test von Stufe 2 rot: Er startet das ganze
   Skript als Prozess und verlangt genau `debian: 13`, obwohl Stufe 2 nur eine
   Funktion hinzufügt und erst Stufe 4 den Startblock verdrahtet. Gegen Stufe 4
   endet er mit Exit 127, weil er die Quelle für bash nicht ersetzt und ihre
   Vorgabe ins Leere zeigt. Drei neue Fassungen blieben rot, die Runden von
   Stufe 4 waren verbraucht (`BL-408`). Gegengefahren mit der Werkbank des
   Kits: Alle anderen Tests sind auch gegen Stufe 4 grün. Inhaltlich gab
   Stufe 2 bei einem Fehler von apt `sudo apt list --upgradable` zum Kopieren
   aus, was gar kein root braucht; der Auftrag ließ offen, welcher Befehl
   gemeint ist (`BL-409`). Plan und Tests liegen als Beleg unter
   `notizen/plan/abgebrochen-k1-20261209-3/`, die Buchung ist committet
   (`30dc722` in `Feld J`). Auf Entscheid des Owners (oben, „Fragen an den
   Owner — nach dem dritten Plan in `Feld J`“) ist der Auftrag geschärft
   (`f385f53`): die Zeile zum Kopieren `su -c 'apt update && apt upgrade'`,
   die Versionen als Nummer. Es folgt Welle S12, dann das Update und `plan`
   noch einmal, am 2026-12-10.

   **Das Update nach S12** (2026-12-10, `4c5bdba` in `Feld J`, 7 Pfade): die
   Team-Tests 2049 passed, die Werkbank 2415 passed; das Briefing ist die
   jetzige Fassung, die CLAUDE.md ohne neue Regel. Die Karte ohne Anzeige,
   15 MiB belegt. Der nächste Schritt ist `plan` mit dem geschärften Auftrag.

   **Der vierte Plan in Bash** (2026-12-10, 12:45 bis 13:17, lokal, Exit 6;
   der Owner sah Exit 1): Schnitt, Fokus und alle sechs Vorlagen in Form,
   Stufe 2 und der Fokus im zweiten Versuch. Das Präfix stimmte, die Zeile zum
   Kopieren und die Versionen folgen dem geschärften Auftrag. Die Tests der
   Stufen 1 bis 4 waren je gegen ihre Stufe grün. Gegen Stufe 4 war der Test
   von Stufe 1 rot: Er startet das Skript als Prozess und verlangt genau die
   Zeile `debian: 13`. Stufe 1 musste nach den Regeln des Kits einen
   Startblock anlegen, der nur ein Platzhalter ist; Stufe 4 verdrahtet ihn mit
   vier Zeilen, wie der Auftrag es will. Beide Runden urteilten „Vorlage“ und
   schrieben Stufe 4 neu statt den Test, dann waren sie verbraucht
   (`BL-410`). Gegen die Vorlagen bis Stufe 6 rief derselbe Test das echte apt
   der Maschine und las `updates: 6`, denn die Selbstprüfung lässt die Vorgabe
   eines Programms stehen (`BL-412`). Stufe 2 führt `apt list --upgradable`
   mit `eval` aus einer Zeichenkette aus; die Prüfung aus S10a sieht nur eine
   ungequotete Variable als Befehl (`BL-411`). Gegengefahren mit der Werkbank
   des Kits: Die Tests der Stufen 2 bis 4 sind auch gegen Stufe 6 grün,
   `shellcheck` ist sauber. Plan und Tests liegen als Beleg unter
   `notizen/plan/abgebrochen-k1-20261210-4/`, die Buchung ist committet
   (`213ac00` in `Feld J`). Auf Entscheid des Owners (oben, „Fragen an den
   Owner — nach dem vierten Plan in `Feld J`“) folgt Welle S13, dann das
   Update und `plan` noch einmal, am selben Tag.

   **Das Update nach S13** (2026-12-10, `c2a1741` in `Feld J`, 8 Pfade): die
   Team-Tests 2049 passed, die Werkbank 2426 passed. Die Karte ohne Anzeige,
   15 MiB belegt.

   **Der fünfte Plan in Bash** (2026-12-10, 17:38 bis 17:51, lokal, Exit 6;
   der Owner sah Exit 1): Schnitt und alle sechs Vorlagen in Form, Stufe 2 im
   zweiten Versuch. Die Vorlagen folgen dem geschärften Auftrag und den Regeln
   aus S13: In den Variablen steht nur das Programm `apt`, kein `eval`, der
   Startblock von Stufe 1 ist ein Platzhalter, den Stufe 4 verdrahtet. Der
   Fokus kam in keinem der drei Versuche in Form: Das Modell schrieb jede der
   7 Nähte als `status.sh.<funktion>`, das Kit verlangt `status.<funktion>`,
   und die Meldung sagt nur „nicht in der Form modul.funktion: text“
   (`BL-413`). Ohne `.sh` wären alle drei Antworten in Form gewesen. Ein Plan ist
   nicht geschrieben; der Entwurf liegt unter
   `notizen/plan/team-kaskade-1-systemstand-20261210-175108.md`, die Buchung
   ist committet (`37cde41` in `Feld J`). Beim Gegenlesen der Vorlagen fiel
   auf: Stufe 4 legt eine Funktion `start` an, weil der Schnitt `start` für den
   Startblock nennt (`BL-414`, offen); das Skript läuft trotzdem richtig. Auf
   Entscheid des Owners (oben, „Fragen an den Owner — nach dem fünften Plan in
   `Feld J`“) folgt Welle S14, dann das Update und `plan` noch einmal, am
   selben Abend.

   **Das Update nach S14** (2026-12-10, `c5d04da` in `Feld J`, 3 Pfade): die
   Team-Tests 2049 passed, die Werkbank 2432 passed.

   **Der sechste Plan in Bash** (2026-12-10, 19:04 bis 19:27, lokal, Exit 0):
   Schnitt, Vorlagen und Fokus in Form, Stufe 2 im zweiten Versuch, der Fokus
   im ersten (S14a). Keine Stufe brauchte eine Runde. Gegengefahren mit der
   Werkbank des Kits: Jeder Test ist gegen seine Stufe und gegen die letzte
   grün, alle 21 zusammen grün, `shellcheck` sauber. Der Test von Stufe 1
   prüft nur die Funktion (S13a), kein `eval` (S13b). Auf dieser Maschine
   zeigt `status` `debian: 13`, `updates: 6`, `bash: 5.2.37`, `apt: 3.0.4` und
   die Zeile `su -c 'apt update && apt upgrade'`; die Hilfe nennt `status`.
   Funde: Der Test von Stufe 5 startet den Einstieg mit `status` ohne
   Attrappe und prüft nur, dass der Exit-Code nicht 2 ist; die Wache beim
   Gegenlesen fand das echte `apt list --upgradable` (`BL-415`). Scheitert
   apt oder `bash --version`, endet `status` mit Exit 1 ohne Meldung. Die
   Namen tragen Tippfehler (`APT_UPGRADABLE_BEFEBL`, `APT_VERSION_BEFEBL`,
   `BASH_VERSION_BEFEBL` samt ihren Umgebungsvariablen, `lesse_…`), es gibt
   zwei Variablen für apt, und Stufe 1 überschreibt `BASH_VERSION` (`BL-416`).
   Auf Entscheid des Owners (oben, „Fragen an den Owner — nach dem sechsten
   Plan in `Feld J`“) bleibt der Plan; offen im Produkt sind Test 5, der
   stille Exit und die Namen, für eine spätere Kaskade. Es folgt
   `architekt aushaertung`; danach werden Plan, Tests, Sequenz und Buchung
   zusammen committet.

   **Aushärtung und Bau von Kaskade 1** (2026-12-10): Die Aushärtung des Owners
   kam nicht an; Claude fuhr sie um 19:45 selbst (Exit 0, ohne Modell, nur die
   Startsequenz), committet mit Plan, Tests und Buchung (`67e75b3` in `Feld J`).
   `vollautomatik.sh --pruefen` hatte nichts zu melden. Auch der Bau des Owners
   kam nicht an; auf seinen Entscheid (oben, „Fragen an den Owner — beim Bau
   von Kaskade 1“) startete Claude ihn um 20:28. Ralph baute die sechs Stufen in
   einer Minute, je ein Commit, jeder Abnahmetest vorher rot und danach grün.
   Harry fand 2 Funde, Marv 5; Frank behob HM-1, HM-3, HM-4 und HM-6, Axel
   schrieb 4 Akten, und HM-2, HM-5 und HM-7 gingen an den Menschen. Der schloss
   HM-2 als „überholt“ (Harry nahm die Umschreibung im Fokus als Vertrag,
   `BL-418`) und HM-5 und HM-7 als „erledigt (durch HM-4)“ (`BL-419`). Franks
   Fix zu HM-6 setzt `set +e` in drei Funktionen und schaltet damit `set -e`
   für das ganze Skript ab (`BL-417`). Die volle Suite ist grün (25 passed),
   `shellcheck` sauber; die Wache findet weiter nur Test 5 an der echten
   Maschine. Den Abschluss beantwortete Claude mit Belegen, der Owner gab die
   Antworten frei; `architekt abschluss` schrieb das Doc mit „Für Menschen“ vom
   lokalen Modell. Eine falsche Zahl in Claudes Antwort (Frank habe drei Funde
   mit `set +e` behoben; es war einer) ging ins Doc über; Claude korrigierte
   die Antwort und fuhr den Abschluss neu. Committet mit dem Beutebuch und der
   Buchung (`6b27a5b`, `3277e6b` in `Feld J`). Kaskade 1 von `Feld J` ist
   abgeschlossen; offen im Produkt bleiben Test 5, die Namen, `set +e` und
   stille leere Werte.

   **`Feld J` ist gelöscht** (2026-12-11, 10:29, ohne Kopie, auf Wort des
   Owners; oben, „Fragen an den Owner — nach Kaskade 1 in `Feld J`“). Der
   Owner fängt von vorn an: Er richtet ein neues Projekt nach dem Howto von
   Hand ein und arbeitet dort nur mit Cline; es wird `Feld K`. Vorher kommt
   Welle S15.
