# Übergabe 2026-10-17 — `BL-328` bis `BL-343` bauen

**Bauauftrag.** Triagiert am 2026-10-17. Seit 2026-10-18 wird auf der
Linux-Maschine gebaut (Entscheid des Owners); die pwsh-Bahn prüft danach die
Bau-Maschine mit `pwsh -File pwsh/kit-test.ps1`. Diese Datei ist der Auftrag.
Der letzte Bau-Commit löscht sie; als Beleg bleiben Archiv, CHANGELOG und
Commits. **Seit 2026-12-03** gehen Einträge aus
[`uebergabe-bl359-bl376.md`](uebergabe-bl359-bl376.md) mit den Wellen 2, 4
und 5 dieser Datei, weil sie dieselben Zeilen anfassen (dort Spalte
„Zusammen mit"); wer eine dieser Wellen baut, nimmt sie mit.

## Stand beim Pull

- **Triage:** `BL-328` bis `BL-343` stehen in [`backlog.md`](backlog.md), je
  mit Hergang, Meldung, Befund der Triage und den Vorschlägen. Neu ist das
  Feldkürzel `Feld G` (README, Abschnitt Herkunft). Das README nennt
  20 offene Einträge, die höchste Nummer ist `BL-343`.
- **Gebaut am 2026-10-18:** `BL-326` und `BL-327` (mit den Korrekturen aus
  dem Nachtrag ihrer Übergabe: Prüfung in Frank und Ralph, eigener Ausgang 45,
  CLI-Aufruf als eine Funktion mit benanntem Abschlussschritt, Nebendatei
  `.jsonl`) und Welle 1 (`BL-328`, `BL-331`, `BL-338`, `BL-342`, `BL-343`).
  Ihre Abschnitte sind seit 2026-12-04 hier gestrichen; die Begründung steht
  im Archiv.
- **Gebaut am 2026-12-04, zweite Sitzung:** Welle 2 — `BL-339`, `BL-334`,
  `BL-332` (jetzt im Archiv) und `BL-329` für `kosten.py` und `kit-melden`
  (`teilweise`, die übrigen Werkzeuge sind der Folgepunkt) —, zusammen mit
  Welle H2 der Übergabe zu `BL-359` bis `BL-376` (`BL-371`, der Nachtrag zu
  `BL-329`). Ihre Abschnitte sind hier gestrichen; von `BL-329` steht der
  Folgepunkt. Die Preise sind an der Preisseite des Anbieters bestätigt
  (Stand 2026-12-04).
- **Gebaut am 2026-12-04, dritte Sitzung:** Welle 3 — die gemeinsame
  Startprüfung (`BL-330`, `BL-333`, `BL-336`) als
  `team/tools/startpruefung.py` für beide Bahnen —, zusammen mit Welle G der
  Übergabe zu `BL-344` bis `BL-357` (`BL-356`, dieselbe Buchung). Alle vier
  im Archiv, ihre Abschnitte hier gestrichen; die pwsh-Hälften stehen in
  [`windows-nachweis.md`](windows-nachweis.md). Offen ist aus Welle 3 nur der
  spätere Befehl `--pruefen` (Abschnitt unten). Der Beifang zum
  README-Abschnitt „Grenzen" ist mit erledigt.
- **Entschieden am 2026-12-04:** Der Owner hat jede Frage unten so
  entschieden, wie die Triage es empfohlen hat. Offen bleibt nur der spätere
  Befehl `--pruefen` (Startprüfung, „Später"); dazu gibt es keine Empfehlung.
- **Auf der Linux-Maschine geprüft:** Kit-Suite 1708 passed, 1 failed
  (`test_bl173`, der bekannte Umgebungsfall), 324 skipped. Ein früherer Lauf
  flackerte an `test_bl220` — das ist `BL-343`. Frische
  Installation: 2010 Fälle, 200 Testdateien, 265 Dateien. README-Wächter,
  `kit-regelinventar.py` und `test_bl267` grün.
- **Wie geprüft:** Jede Meldung am Code beider Bahnen. Nachgestellt nur auf
  der bash-Bahn, mit Wegwerf-Installationen, Stub-Rollen und
  Werkzeugaufrufen. pwsh ist dort nicht installiert: **Jede pwsh-Fundstelle
  unten ist gelesen, nicht gefahren.**
- **Zeilennummern** gelten für `f8e01c2`. Nach dem Bau von `BL-326` und
  `BL-327` verschieben sie sich; die Funktionsnamen bleiben.
- Die Testskizzen der Triage lagen in einem Sitzungsordner der
  Linux-Maschine und kommen nicht mit. Was sie zusichern, steht je Eintrag
  unter **Tests**.
- Das CLI-Verhalten zu `BL-332` und `BL-337` ist an Claude Code 2.1.296
  nachgesehen. Auf der Bau-Maschine `claude --version` notieren.

## Reihenfolge

| Welle | Einträge | Warum so |
|---|---|---|
| 0 | `BL-326`, `BL-327` | **gebaut 2026-10-18**. Startprüfung und `BL-337` setzen auf `BL-326` auf |
| 1 | `BL-328`, `BL-331`, `BL-338`, `BL-342`, `BL-343` | **gebaut 2026-10-18** |
| 2 | `BL-339`, `BL-334`, `BL-329`, `BL-332` | **gebaut 2026-12-04**, mit Welle H2 (`BL-371`); von `BL-329` bleibt der Folgepunkt. `--kaskade N` steht für Welle 3 bereit |
| 3 | `BL-330`, `BL-333`, `BL-336` | **gebaut 2026-12-04**, mit Welle G (`BL-356`); offen ist nur der spätere Befehl `--pruefen` |
| 4 | `BL-341`, `BL-335`, `BL-340` Teil A | Ende der Fix-Phase, Franks Briefing, Gegenlesen-Block des Architekten |
| 5 | `BL-337` | baut auf dem CLI-Aufruf aus `BL-326` auf; die Formatfrage vorher klären |
| — | `BL-340` Teil B | **nicht hier bauen:** steht seit 2026-10-28 in Skizze H (`roadmap-skizzen.md`, Frage 5); am 2026-12-03 entschieden — als Phase, gebaut im Strang der Skizze nach beiden Übergaben |

Größen: S sind `BL-330`, `BL-335` und `BL-340` Teil A. M sind `BL-333`,
`BL-336`, `BL-337` und `BL-341`.
Die Startprüfung als Ganzes ist L.

## Fragen an den Owner

**Entschieden am 2026-12-04: alle wie empfohlen.** Der Owner hat die Liste
mit „wie empfohlen" beantwortet; der Entscheid steht auch in der Statusspalte
jedes Eintrags in `backlog.md`. Alles, was hier nicht steht, ist ohne
Entscheidung baubar.

| Eintrag | Frage | Empfehlung der Triage = Entscheid |
|---|---|---|
| `BL-329` | Woher nimmt `kit-melden` seine Hilfe, und wie weit reicht der Fix? | Dateikopf wie bei den Entrypoints (`BL-223`); zuerst `kosten.py` und `kit-melden`, die übrigen Werkzeuge als Folgepunkt |
| `BL-330` | Ungebuchte Aushärtung beim Start: Warnung oder Abbruch? | Warnung, im Abschlussbericht wiederholt. Die Buchung lässt sich über den Transkriptpfad nachholen |
| `BL-333` | Was bricht ab? Stash über Prompt oder Mechanik? | nur der Plan bricht ab, übrige schmutzige Pfade warnen einmal; Stash: Satz in Regel 4 des Prompts und Zählung |
| `BL-335` | Was folgt bei „nicht mehr rot als `grep`"? Ralph mitziehen? | Frank schreibt den Test, der die Grenze festhält, sonst nennt er die Lücke im Fix-Bericht; Ralph zeilenneutral mit |
| `BL-336` | Abbruch beim Start statt Warnung? Name des Schalters? Lauf-Fokus für die Wiederaufnahme? | Abbruch mit Exit 2; `TEAM_REDTEAM_OHNE_FOKUS=1`; ja |
| `BL-337` | Format? Urteilsregel? Rohstrom? Prämisse aus `BL-41`? | `stream-json --verbose` mit Normalisierer; ein Promise in irgendeinem Ergebnis zählt, eine späte Fehlerantwort nach einem Ergebnis mit Promise löst keinen Fallback aus; Rohstrom als `.jsonl`, nie `*.json`; keine undokumentierten Umgebungsschalter der CLI; die Prämisse im selben Bau korrigieren, zeilenneutral in allen vier Briefings |
| `BL-340` B | Abnahme als Phase oder Rolle? | entschieden am 2026-12-03 (Skizze H, Frage 5): als Phase, ohne neue Rolle |
| `BL-341` | Den Satz aus `BL-256` zum Teil kippen? Auch das Ende der Bauphase messen? | ja, eng geschnitten; die Bauphase nicht |

---

## `BL-329` — der Folgepunkt: die übrigen Werkzeuge

**Gebaut am 2026-12-04** für `kosten.py` und `kit-melden` (Eintrag
`teilweise`, die Begründung steht in `backlog.md`). Offen ist der Folgepunkt
aus dem Entscheid: die Hilfe der übrigen Werkzeuge unter `team/tools/`, in
derselben Bauform — `--hilfe`, `--help` und `-h` mit Exit 0, ein
Bedienfehler mit 1 und einem Satz, nie ein Traceback. Was jedes Werkzeug
heute tut, ist nicht erhoben; `steuerzeichen.py` kann es schon (`BL-327`).

## Der spätere Befehl `--pruefen` — zur Entscheidung des Owners

Die Startprüfung ist gebaut (Welle 3). Als `./vollautomatik.sh --pruefen`
würde daraus der „Konsistenz-Check" der Scharfschalt-Sequenz
(`rolle-architekt.md`, Punkt 3 des Dreisatzes), der heute nirgends ein Befehl
ist: dieselbe Prüfung, ohne zu starten. Er ersetzte die still anhaltende
`&&`-Kette aus `BL-336`. **Stand 2026-12-04, dritte Sitzung:** Die Frage liegt
dem Owner mit Empfehlung vor (Bericht dieser Sitzung); gebaut wird erst nach
seinem Entscheid.

## `BL-335` — Franks Gegenprobe

**Wo:** `geteilt/prompts/rolle-frank.md:35-41`; `rolle-ralph.md:25` und
`:28` (dieselbe Formulierung) und `:36-41` (sein Absatz zum Zählen roter
Stellen); die Regel `bootstrap/CLAUDE.md.vorlage:432-436` und `:443-453`. Im
Regel-Inventar steht Frank nur mit `doku/regel-inventar.md:83-84`.

**Bauen** — Vorschlag der Triage, sechs statt sieben Zeilen, je höchstens
80 Zeichen, an einer Kopie gegen die Prüfmarken geprüft:

```
**Führt mein Fix einen zentralen Wert ein oder ändert ihn** (Konstante, Grenze,
Default, Schwellwert), fahre ich ihn probeweise auf **zwei fremde Werte**, höher
und niedriger, lasse je die Suite laufen und setze ihn **nachweislich zurück**.
Rot ist der Beleg (`Kit-BL-167`): Die Zahl roter Tests je Verstellung kommt in
den Commit-Text; ist sie nicht größer als die `grep`-Treffer nach Name und Wert,
hält kein Test den Wert fest. Im Feld: `grep` fünf, das Verstellen **sieben**.
```

- Was danach folgt (Test schreiben oder im Fix-Bericht nennen), entscheidet
  der Owner. Es muss in dieselben sechs Zeilen passen, sonst ist die Zeile
  für `BL-327` wieder weg.
- Ralph zeilenneutral in `:28`: „… niedrigeren — und je Wert die roten Tests
  der Suite gezählt habe. **Danach setze ich den Wert …**".
- Eine NORM-Zeile „Rot ist der Beleg" mit Träger `rolle-frank` ins
  Regel-Inventar, damit die nächste Straffung den Satz nicht wieder still
  streicht (so geschehen in `8c79d5a`).

**Fallen:**

- Zeilenlimit 45: `test_stufe90_briefings.py:84-91`, `test_bl165…:302-319`,
  `test_bl219…:115-120`.
- `test_bl49_regler_gegenprobe.py:41-65` verlangt in Frank **und** Ralph
  „zwei fremde Werte", „zurück", „Suite", „(probeweise) Verstellen" und
  „sieben". „Suite" steht heute nur im zu streichenden „Suite beide Male
  grün" — stumpf streichen macht `test_bl49` rot. Der Wortlaut der Meldung
  trägt weder „Suite" noch „sieben".
- Bei jeder Straffung erhalten: „Dreisatz" (`test_stufe90:38-45` und
  `:94-104`), „Eingaben aus echter Quelle" und „wie dokumentiert"
  (`test_bl219:118`), die Inventarzeilen `:83` und `:84`.
- Den Docstring `test_bl165…:290-296` mitziehen („Frank steht bewusst NICHT
  in dieser Liste"). Schreibweise `Kit-BL-167`, sonst schlägt `test_bl140`
  an.
- Archiv, Eintrag `BL-167`: Der Satz, Ralph und Frank zögen nach, stimmt
  für Frank nicht. Beim Abtragen richtigstellen.

**Tests:**

- `test_bl165…::test_die_briefings_kennen_das_kriterium` um
  `rolle-frank.md` erweitern. Heute rot.
- `test_bl49`: „beide Male grün" steht weder bei Frank noch bei Ralph.
  Heute rot an `frank:38` und `ralph:28`.
- Franks Absatz nennt die Einführung (Muster „zentralen Wert ein"). Heute
  rot.

## `BL-337` — mehrere Ergebnisse einer Sitzung

**Wo:**

- `team_claude` (`bash/lib.sh:712`), CLI-Aufrufe `:747`, `:823`
  (API-Fallback), `:856`, `:858` (429-Retry). pwsh: `Team-ClaudeSchreiben`
  (`pwsh/lib.psm1:2365-2393`, `$roh = & $Claude … --output-format json` in
  `:2387`), aufgerufen in `:2487`, `:2551` und `:2581`.
- Leser des einen Objekts: `team_promise_in` (`bash/lib.sh:955-965`,
  `pwsh/lib.psm1:722-729`), `team_result_meldet_erfolg` (`:1074` / `:799`),
  `team_result_is_error` (`:2273` / `:696`, daran hängt der Fallback),
  `team_result_auszug` (`bash/lib.sh:999`), `team_bewerte_ergebnis`
  (`bash/lib.sh:2292`, `pwsh/lib.psm1:706`). In `kosten.py` die
  Abdeckungszeilen (`:3836`), `permission_denials` (`:1553`, `:1586`), das
  Turn-Profil `turn_profil` (`:1321-1347`, Ausgabe `:3765-3767`; im Bericht
  `vollautomatik.sh:583`, `.ps1:715`) und `team_kein_zug`
  (`bash/lib.sh:932`, `pwsh/lib.psm1:926`).
- Die Prämisse aus `BL-41` („headless kein zweiter Gesprächszug"):
  `SMOKE_ZEILE` und `SMOKE_SUFFIX` (`bash/lib.sh:147`, `:168`;
  `pwsh/lib.psm1:364`, `:386`), `rolle-ralph.md:17`, `rolle-harry.md:24`,
  `rolle-marv.md:24`, `rolle-axel.md:16`, `team_quittung_fehlt_melden`
  (`bash/lib.sh:1098`, `pwsh/lib.psm1:2077`), `README.md:817`.

**Was die CLI tut** (2.1.296, aus `claude --help` und den Schema-Texten der
CLI, ohne Prompt): Im json-Modus schreibt sie am Ende genau ein Objekt, das
letzte Ergebnis. Mit `--verbose` schreibt sie ein Array aller Nachrichten,
mit `stream-json --verbose` JSONL. `total_cost_usd` und `modelUsage` laufen
kumulativ, `num_turns` und `usage` gelten je Turn. Im Print-Modus wartet die
CLI nach dem letzten Turn auf Hintergrund-Shells, bis zu zehn Minuten.

**Bauen** (nach `BL-326`, im Abschlussschritt des CLI-Aufrufs):

1. Ausgabe als `--output-format stream-json --verbose` in die Nebendatei aus
   `BL-326`; pwsh streamt, statt `$roh` zu sammeln.
2. Ein Normalisierer in `kosten.py`, neben `fehlergrund` (`:3781`), nach dem
   Muster von `BL-316`. Er liest drei Formen: JSONL (stream-json), das Array
   (json mit `--verbose`) und das Einzelobjekt (alte Form, Attrappen,
   `TEAM_DRY_RUN`). Er schreibt ein Objekt nach `$out`:
   - die kumulativen Felder aus dem letzten Ergebnis (`total_cost_usd`,
     `modelUsage`, `duration_api_ms`, `session_id`);
   - `num_turns` und `duration_ms` summiert;
   - eine Liste `team_ergebnisse` mit Index, `subtype`, `is_error`, Turns und
     dem Anfang von `result`;
   - einen Merker für die späte Antwort.

   Trägt `result` alle Ergebnistexte, bleiben die Leser unverändert. Sonst
   sucht `team_promise_in` in `team_ergebnisse`.
3. Turn-Profil: Turns summieren und die Stufe als „Antwort auf späte
   Hintergrundmeldung" ausweisen. Das Format „N Turns" bleibt.
4. Die Urteilsregel in `team_bewerte_ergebnis` nach Entscheid des Owners.
5. Die Prämisse aus `BL-41` korrigieren, wenn der Owner zustimmt. Der
   Hintergrund-Absatz bleibt in ralph, harry, marv und axel byte-gleich.

**Kleinste Vorstufe**, falls der Owner das Format vertagt (S, ohne
Formatwechsel): `result_index > 0` erkennen und im Turn-Profil und in der
Quittungsmeldung benennen.

**Fallen:**

- **Nur das Flag umzustellen richtet Schaden an.** bash: `json.load`
  scheitert, und `team_versuch_sichern` (`bash/lib.sh:634-655`)
  überschreibt die Ausgabe mit dem Ersatzzettel (`is_error`) — jeder Aufruf
  geht in den API-Fallback. pwsh: `Team-JsonLesen` (`:238-245`) liefert
  `$null`, ebenso. Der Normalisierer läuft vor `team_versuch_melden`.
- **Kumulative Felder nie summieren.** Sonst verdoppelt sich
  `TEAM_LAST_COST`, `team_budget_check` greift falsch, und das Ledger zählt
  doppelt.
- **Den Rohstrom nicht als `*.json` ablegen.** Mit `--verbose` trägt er jede
  Werkzeug-Ein- und Ausgabe. `team_log_dateien` (`:426-442`) globbt
  `*.json`, `logs_einsammeln` liest rekursiv samt Archiv (`:2975ff`).
- **Attrappen:** Elf Testdateien hängen eine über `TEAM_CLAUDE_BIN` ein,
  `test_bl41` über `PATH`. Alle geben ein Einzelobjekt aus, gleich welches
  Flag; dazu die `DRY_RUN`-Stubs (`bash/lib.sh:721-730`,
  `pwsh/lib.psm1:2467-2476`). Der Normalisierer nimmt diese Form an.
- `test_bl32_messung_und_lehren.py:97-121` prüft das Turn-Profil an
  Einzelobjekten und „87 Turns".
- Briefings: ralph, harry, marv und frank stehen auf 45 von 45
  (`test_stufe90_briefings.py:89`, `test_bl265:218-233`). Der
  Hintergrund-Absatz ist in ralph, harry, marv und axel byte-gleich
  (`test_bl265:135-152`). `SMOKE_ZEILE` und `SMOKE_SUFFIX` lauten in beiden
  Bahnen gleich (`test_bl112`, `test_bl265:116`).
- Keine undokumentierten Umgebungsschalter der CLI setzen. Im Binary stehen
  `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` und
  `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`; ihr Verhalten ist nicht
  zugesichert.

**Tests** (neue Datei, beide Bahnen über `schale`). Die Attrappe ist gebaut
wie `_stub` in `test_bl316:125-147` und bildet CLI 2.1.296 nach: bei `json`
nur Ergebnis 1 ohne Promise (`result_index` 1, `num_turns` 1,
`total_cost_usd` 1.1271); bei `json --verbose` das Array; bei
`stream-json --verbose` JSONL mit init, Ergebnis 0 (`STUFE_7_COMPLETE`,
23 Turns, 0.95) und Ergebnis 1.

- (a) `team_claude`, dann `team_promise_in STUFE_7_COMPLETE` → 0. Heute rot.
- (b) `TEAM_LAST_COST` bleibt 1.1271 und wird nicht 2.0771 — die Gegenprobe
  gegen Summieren. Heute grün, bleibt grün.
- (c) `kosten.py turns` meldet „24 Turns" und den Merker. Heute „1 Turns".
- (d) Über `ralph.*` wie `test_bl41:136-175`: Exit 0, `.ralph-state` auf
  N+1, keine Selbstprüfung auf stderr. Heute läuft die Selbstprüfung.
- (e) Nach Entscheid des Owners: Ergebnis 1 mit `is_error` → kein Fallback
  (Zähler der Attrappe 1). Heute 2.

## `BL-340` Teil A — zwei Sätze im Gegenlesen-Block

**Wo:** Gegenlesen-Block `rolle-architekt.md:344-357` (`BL-288`),
Gegenprobe `:348-349`. Der Reproducer darf nach `rolle-frank.md:15-21` auch
in einer Bestandsdatei liegen (`BL-216`). Mechanisch prüft das Kit nur, ob
er existiert (`team_reproducer_liegt_vor`, `bash/lib.sh:2041`,
`pwsh/lib.psm1:2029`); `beutebuch.py reproducer` (`:605-619`) verwirft den
`::Fall`-Teil (`DATEI_RE` `:100`).

**Bauen:** Zwei Sätze im Gegenlesen-Block. Die Gegenprobe gilt dem
Reproducer-Fall (Datei::Fall aus der Zeile „Reproducer-Test") und neuen
Fällen; ein angepasster Bestandstest darf vor dem Fix begründet grün sein.
Vor der Mutationsprobe muss die Suite am HEAD grün sein. `rolle-frank.md`
nicht anfassen (45 von 45).

**Fallen:** `test_bl219_abnahme_gegenlesen_zielstand.py:106-114` pinnt
„**Gegenprobe**", „**Mutationsprobe**", „Kit-BL-288" und „**jede** sichtbare
Zusage". `test_bl325_laufzeit_belege.py:132-143` pinnt „**Was ohne den
Menschen laufen kann, läuft ohne ihn:**"; die Regel-Zitate
`doku/regel-inventar.md:105-107` machen `kit-regelinventar.py` bei jeder
Umformulierung rot.

**Tests:** `test_bl219…::test_der_architekt_liest_mit_drei_proben_gegen`
erweitern: Das Briefing nennt den Reproducer-Fall als Gegenstand, den
begründet grünen Bestandstest und die grüne Suite am HEAD vor der
Mutationsprobe. Heute rot.

**Teil B, nicht bauen:** Eine Abnahme als Phase oder Rolle berührte eine
Phase nach Phase 4 (`vollautomatik.sh:473-562`, `.ps1:599-683`), den
Phasenzeiger, Allowlist und Whitelist, ein neues Briefing mit 45-Zeilen-Grenze,
die Rollenerkennung (`kosten.py:2314`), die Dateilisten der Installer,
`TEAM.md`, das Regel-Inventar und die Regel `rolle-architekt.md:384-387`
(`BL-325`). Erst eine Skizze, dann ein Entscheid des Owners. Die Skizze steht
seit 2026-10-28 als Teil von Skizze H; am 2026-12-03 entschieden: als Phase,
gebaut im Strang der Skizze.

## `BL-341` — gemessen wird auch nach dem letzten Fix

**Wo:**

- Franks Prompt: `bash/entry/frank.sh:110` (Smoke in Schritt 1),
  `:121-135` (Schritt 3, Doku im selben oder einem Folge-Commit),
  „Dreisatz verifiziert" `:192-210`; pwsh `frank.ps1:116`, `:127-142`,
  `:194-215`. Smoke-Text `bash/lib.sh:168`, `pwsh/lib.psm1:386`.
- Volle Suite am Phasenende: `vollautomatik.sh:316-341` (Bedingung `:322`,
  Logtext `:324`, Aufrufe `:427` und `:567`, Ende `:659-677`);
  `vollautomatik.ps1:421-444` (Bedingung `:426`, Logtext `:428`, Aufrufe
  `:528` und `:699`, Ende `:781-796`).
- Fixphase: `fixphase.sh:29`, `fixphase.ps1:35-38`.

**Bauen:**

- Beim Start der Fix-Phase den HEAD merken (nach `vollautomatik.sh:474`,
  `.ps1:597`). Am Ende (`:567`, `.ps1:699`) die volle Suite auch ohne
  `TEAM_SMOKE_TEST_SCHNELL` fahren, wenn `TEAM_SMOKE_TEST` gesetzt ist und
  sich der HEAD in der Fix-Phase bewegt hat. Rot setzt das Gate: Exit 44,
  die vorhandene Mechanik.
- Bedingung und Logtext anpassen (`:322`/`:324`, `.ps1:426`/`:428`): „die
  Stufen liefen mit …" stimmt ohne SCHNELL nicht.
- Den Parallellauf-Schutz `team_smoke_parallel_lauf` (`bash/lib.sh:1143`,
  `pwsh/lib.psm1:2090`) mitnehmen.
- Doku: `CLAUDE.md.vorlage:584-587`, die Kommentare in
  `team.config.sh:176-182` und `team.config.ps1` (erreichen nur
  Neuinstallationen, `BL-200`).
- Dazu die Prüfung aus `BL-327` aus `frank.*` und `ralph.*` rufen — siehe
  den Nachtrag in der Übergabe zu `BL-326`/`BL-327`.

**Fallen:**

- `test_bl232_verifikation_waechst_mit.py:185-191`
  (`ohne_schnellen_befehl_keine_zusatzrunde`, bash) bleibt mit der engen
  Fassung grün, weil der Stub nicht committet. Mit „immer" würde er rot.
- `test_bl232:162-183` schreibt „Volle Suite ROT am Ende der Bauphase" fest.
- `test_bl256:223-233` (Normalfall „Vollautomatik beendet.") bleibt
  unberührt; `:273-277` verlangt dieselben Merkmale auf beiden Bahnen.
- Wiederaufnahme in Phase 4 (`BL-217`): „HEAD seit Phasenstart" übersieht
  die Commits eines abgebrochenen Vorlaufs. Den Start-HEAD mit dem
  Phasenzeiger festhalten.

**Tests:**

- bash, Harness `_bash_projekt`: Der Frank-Stub committet beim ersten
  Aufruf `fix(uat): x (HM-1)` und `docs: y (HM-1)` und endet mit 0, danach
  mit 3. `TEAM_SMOKE_TEST=./voll.sh` endet mit 1, SCHNELL ist nicht gesetzt.
  `fixphase.sh` endet mit Exit 44 und „GATE ROT". Heute Exit 0.
- pwsh: derselbe Test über `_pwsh_projekt` und `frank.ps1`.
- Abgrenzung auf beiden Bahnen: Ohne Commit in der Fix-Phase läuft keine
  volle Suite. Den pwsh-Zwilling zu `test_bl232:185` gibt es heute nicht.

---

## Nachweis auf der Bau-Maschine

- `bash bash/kit-test.sh` **und** `pwsh -File pwsh/kit-test.ps1`. Fast jeder
  Eintrag fasst beide Bahnen an, und die pwsh-Hälfte ist bei der Triage nie
  gefahren.
- Dazu `python3 -m pytest geteilt/tests -q` im Kit selbst. Die Tests der
  Kit-Werkzeuge laufen nur dort (`BL-307`).
- Was die gebauten Wellen 2 und 3 auf Windows belegen müssen (`kit-melden`
  über die pwsh-Bahn, die Startprüfung in `vollautomatik.ps1` und
  `ralph.ps1`), steht samt Befehlen für die pwsh-Sitzung gesammelt in
  [`windows-nachweis.md`](windows-nachweis.md), je Eintrag ein Punkt zum
  Abhaken. Jede weitere Welle mit blind geschriebener pwsh-Hälfte trägt ihre
  Punkte dort ein. `kosten.py` ist ein geteiltes Werkzeug; seine Fälle laufen
  auf beiden Maschinen gleich.
- Jeder neue Test ist gegen den Stand vor seinem Fix **rot**.
- `CLAUDE*`-Variablen: Läuft die Suite aus einer Agentensitzung, erben die
  Tests `CLAUDECODE` und `CLAUDE_CODE_SESSION_ID`. Tests, die davon abhängen
  (`BL-330`, `BL-332`), setzen oder entfernen sie selbst.
- Die README-Zahlen nach allen Bauten an einer frischen Installation
  **messen**: Fälle, Testdateien, Dateien. Dann
  `python3 geteilt/kit-readme-pruefen.py --faelle N --testdateien N --dateien N`
  und `python3 geteilt/kit-regelinventar.py`.

## Danach

- Jeden Eintrag mit Begründung ins [Archiv](backlog-archiv.md) verschieben,
  Einträge in `CHANGELOG.md` unter `[Unreleased]` ergänzen und im README
  die Zahl der offenen Einträge nachziehen. Der README-Wächter rechnet nach.
- `BL-340` Teil B bleibt offen: entschieden am 2026-12-03 (als Phase), gebaut
  im Strang von Skizze H.
- Wird in Teilen gebaut, die erledigten Abschnitte hier streichen. Der
  letzte Bau-Commit löscht diese Datei und den Hinweis auf sie in
  `backlog.md`.
- Erst nach grünem Nachweis pushen.
