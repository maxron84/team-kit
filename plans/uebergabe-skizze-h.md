# Übergabe 2026-12-06 — der Strang von Skizze H

**Bauauftrag.** Geschrieben am 2026-12-06 auf der Linux-Maschine, nach dem
zweiten Windows-Lauf. Gebaut wird weiter dort; die Windows-Maschine prüft
danach. Grundlage ist Skizze H in [`roadmap-skizzen.md`](roadmap-skizzen.md),
deren acht Fragen der Owner am 2026-12-03 entschieden hat, dazu die Einträge
`BL-352`, `BL-354`, `BL-340` (Teil B), `BL-247` (Punkt 4) und, später im
Strang, `BL-364`. Diese Datei zerlegt den Strang in Wellen und legt den
Vertrag der ersten fest. Der letzte Bau-Commit des Strangs löscht sie; als
Beleg bleiben Archiv, CHANGELOG und Commits.

**Vorbedingung — erfüllt am 2026-12-06:** Vor dem Bau lief die Suite der
Werkbank einmal unter Windows (Frage 7). Unter Linux ist sie grün (2473
passed, 12 skipped, die zwölf sind die Windows-Fälle), unter Windows nach
einem Fix in den Tests des Käfigs ebenso (2471 passed, 14 skipped). Der Fix
liegt in `Feld H` als `2445a71` auf `bf7c439` und ändert nur `tests/`.
Befund und Beleg stehen in [`windows-nachweis.md`](windows-nachweis.md) und
unter Frage 7. Gebaut wird ab Welle S1.

**Vor S1, auf der Linux-Maschine — erledigt am 2026-12-06.** Der Klon von
`Feld H` ist nachgezogen (`git pull --rebase`, ohne Konflikt): Der lokale
Commit mit dem Ledger liegt jetzt als `42641a3` auf `2445a71`. Gepusht ist er
nicht; das entscheidet der Owner. Die Gegenprobe zum Fix ist grün: Die vier
Testdateien des Käfigs laufen mit `-rs` ohne einen Skip (35 passed), die
ganze Suite mit 2473 passed und 12 skipped (die Windows-Fälle), in 64 s. Den
abgehakten Punkt in [`windows-nachweis.md`](windows-nachweis.md) hat S1
abgeräumt.

## Stand beim Schreiben

- **Die Werkbank** (in `Feld H`, Stand `bf7c439` auf `origin`, `237c5f7`
  lokal mit gleichem `src/` und `tests/`), Verb `bau`:
  `python src/werkbank.py bau <plan> <stufe> [--trocken] [--entfernt]`,
  gerufen in der Wurzel des Git-Repos. Sie liest den Bauauftrag der Stufe aus
  dem Plan (Schlüssel `aendern`, `neu`, `lesen`, `abnahme`, mindestens eine
  Abnahme) und den Stack aus `werkbank.toml`. Die Quelle jeder Abnahme liegt
  unter `<planstamm>/stufe-<N>/<ziel>`, ihr Ziel ist `<ziel>` im Repo.
  **Exit 0** heißt: ein Commit `feat(stufe<N>): <titel>` mit den Trailern
  `Werkbank-Plan`, `Werkbank-Modell`, `Werkbank-Versuche`,
  `Werkbank-Sekunden` und `Werkbank-Token: prompt P, ausgabe A, denken D`,
  auf dem entfernten Weg dazu `Werkbank-USD`. Sonst 1 (Programmfehler),
  2 (Aufruf), 3 (abgelehnt, vor dem Modell), 4 (Server nicht erreichbar),
  6 (an den Menschen übergeben, Baum zurückgesetzt, Bericht geschrieben),
  7 (zu lang, ebenso), 130 (abgebrochen). `bau` fasst `.ralph-state` nicht
  an. Entfernt baut sie mit `--entfernt` oder bei gesetztem
  `WERKBANK_OPENROUTER`.
- **Das Kit:** Jeder Rollenaufruf geht durch `team_claude()` (`bash/lib.sh`)
  und `Team-ClaudeSchreiben` (`pwsh/lib.psm1`). Ralph ruft ihn je Stufe in
  `bash/entry/ralph.sh` (dort `team_claude ralph …`) und
  `pwsh/entry/ralph.ps1`. Der Aufruf schreibt erst einen Stub nach
  `.ralph-logs/stufe-<N>-<zeit>.json` (`team_versuch: "abgebrochen"`), die
  Ausgabe in eine Nebendatei, und erst der Abschluss ersetzt den Stub
  (`BL-326`, `BL-337`). Gebucht wird Ralph beim Closeout:
  `team-status --rollen-abschluss` ruft `kosten.py ralph-abschluss`, das
  `total_cost_usd` aller `*.json` in `.ralph-logs` summiert und die Token aus
  `modelUsage` ins Quellenfeld schreibt (`BL-247`); ein Stub zählt dabei
  nicht als Kostenbeleg (`BL-46`, `BL-326`). Eine lokal gebaute Stufe
  hinterlässt heute kein Log. `--ledger-pruefen` meldet eine nummerierte
  Kaskade mit roles- und ohne ralph-Zeile als Warnung (Kit-BL-4-Muster,
  Exit 4) — in `Feld H` neunzehnmal, für die Kaskaden 3 bis 23 (Frage 6).
- **Was es schon gibt und wiederverwendet wird:** Einen konfigurierten Befehl
  mit Platzhalter und Frist fährt `gegenprobe.py` (`_fahren`: eigene
  Prozessgruppe, unter Windows `taskkill /T`, Ausgabe in eine Datei statt
  einer Pipe, `BL-347`); die Windows-Regel für die Shell steht einmal in
  `smoke_warten._fuer_die_shell` (`BL-345`). Muster für die Leseschutz-Zone
  der Prüfrollen: `TEAM_PLAN_ORDNER_BESTAND` (Präfixe und `fnmatch`,
  `BL-237`). Startprüfung: `startpruefung.py` (`BL-330`, `BL-333`,
  `BL-336`). Belegte Ausgänge: Ralph 0, 1, 2, 42, 43, 45; Frank 46; die
  Vollautomatik 44.

## Reihenfolge

Entschieden (Frage 2): zuerst die Programm-Stufe, ausgewählt über die
Vorgabe je Rolle und nur für den Bau; danach der Zuruf; die Auswahl je Stufe
zuletzt. Die Abnahme als Phase (Frage 5) ist derselbe Baustein und kommt
direkt danach. Der ausdrückliche Rückfall (Frage 1) hängt an keiner dieser
Stellen und ändert den bezahlten Weg; er kommt zuletzt.

| Welle | Was | Einträge | Größe |
|---|---|---|---|
| S1 | Die Programm-Stufe im Bau: Vorgabe je Rolle, nur Ralph — **gebaut 2026-12-06** | `BL-352` (1–3), `BL-354` Ebene 1, `BL-247` (4) | L |
| S2 | Der Zuruf: `--lokal`, `--entfernt` für einen Lauf | `BL-354` Ebene 3 | M |
| S3 | Die Abnahme als Phase: ein Programm am Ende der Vollautomatik | `BL-340` Teil B, erste Stufe | M |
| S4 | Der Rückfall vom Abo auf die API wird ausdrücklich | Frage 1 | M |
| — | Die Abnahmekaskade in `Feld H` (Frage 6) | — | Owner |

**Nicht in dieser Übergabe:** `gemischt` (die Auswahl je Stufe), der Umzug
der Verbgruppe `bau` nach `geteilt/tools/` (Frage 3), die Prüfrollen lokal
(Frage 4, mit `BL-364`), danach `BL-358`. Jede bekommt ihre Übergabe, wenn die
Abnahmekaskade gelaufen ist.

**Die Abnahmekaskade** läuft nach S2, nicht schon nach S1: Der Weg nach einer
gescheiterten lokalen Stufe ist laut Skizze, sie auf Zuruf entfernt zu
wiederholen, und das gehört in die Abnahme. S3 und S4 brauchen sie nicht.

## Fragen an den Owner — entschieden 2026-12-06

Nur was S1 blockiert; daneben die Empfehlung. Alles andere ist ohne
Entscheidung baubar. **Der Owner hat am 2026-12-06 alle drei wie empfohlen
entschieden** („alles wie empfohlen"): Exit 47, den Eintrag schreibt der
Loop, `auth` heißt `lokal`. Die Empfehlungen unten sind damit Auftrag.

| Frage | Empfehlung, entschieden |
|---|---|
| Welcher Ausgang, wenn eine Programm-Stufe nicht quittiert ist (Exit ≠ 0, kein Commit, verändertes Abnahmeziel)? | ein neuer Exit 47 für Ralph: Der Loop hält an, `.ralph-state` bleibt, der Bericht des Programms steht im Log und auf der Konsole, kein Rückfall, kein Rollback; die Vollautomatik stoppt mit eigener Zeile. Exit 1 hieße „Fehler", und das hat im Feld zum Neubau statt zum Nachsehen geführt (`BL-41`). |
| `BL-369` verlangt je Stufe einen Eintrag im `[Unreleased]`-Block. Wer schreibt ihn bei einer Programm-Stufe? | der Loop: nach der Quittung der Betreff des Programm-Commits unter `### Added`, mit Vermerk „lokal gebaut", in einem eigenen Commit `docs(stufe<N>): CHANGELOG`. Das Programm kennt den Block nicht, und ohne Eintrag fehlte die Stufe in den Versionsnotizen. |
| Wie heißt „lokal" im Ledger? | das Feld `auth` der ralph-Zeile: `lokal`, wenn alle Logs der Buchung lokal waren, sonst bleibt es beim heutigen Wert, und die Notiz nennt „davon N Stufe(n) lokal". Das Quellenfeld trägt je lokaler Stufe `weg`, Sekunden und Token. |

---

## S1 — Die Programm-Stufe im Bau

**Gebaut am 2026-12-06** auf der Linux-Maschine, nach dem Vertrag unten.
`BL-352` ist im Archiv, `BL-354` steht auf `teilweise`, `BL-247` hat Punkt 4.
Die pwsh-Hälfte ist blind geschrieben; ihre fünf Punkte stehen in
[`windows-nachweis.md`](windows-nachweis.md). Was der Vertrag offen ließ und
beim Bau entschieden wurde — S2 baut darauf auf:

- Ein Trailer `*-USD:` heißt „entfernt gebaut", auch bei 0 USD. Die Werkbank
  schreibt ihn nur auf dem entfernten Weg. Der Betrag zählt im Split unter
  `api`: Abgerechnetes Geld ist kein Abo-Gegenwert.
- Ohne Trailer bleibt ein Lauf `lokal` mit 0 USD. Die Kosten eines
  gescheiterten entfernten Laufs stehen damit nur im Bericht des Programms.
- Die Ausgabe des Programms liegt neben dem Log als `.ausgabe`. Ein Abbruch
  (Strg+C, SIGTERM) reicht das Signal an die Prozessgruppe weiter, räumt sie
  nach 30 s hart ab, lässt den Stub stehen und endet mit 130. Unter Windows
  ist das nicht gefahren (CTRL_BREAK, dann `taskkill /T`).
- Der CHANGELOG-Eintrag lautet „- Stufe N (lokal gebaut, Kurzhash):
  Betreff", der Betreff ohne `feat(stufeN): `. Er steht ans Ende von `### Added` im
  `[Unreleased]`-Block, Abschnitt und Block werden dort angelegt, wo sie
  fehlen. Steht seit dem Stand vor der Stufe schon ein Eintrag im Block,
  kommt kein zweiter dazu. Scheitert der Commit, steht die Datei wieder wie
  vorher, und `BL-369` meldet die Lücke.
- Die abgeleitete Liste heißt `TEAM_PLAN_ORDNER_FREMD`. Sie gilt auch für Axel,
  dessen einzige Schreibzone der Plan-Ordner ist; der Prompt nennt die
  Abnahmetests in einem eigenen Satz.
- Die Startprüfung druckt im Normalfall nichts Neues: Eine Zeile, die immer
  kommt, ist keine (`BL-14`, ein Test hält das wörtlich). Den Weg nennt die
  Schlusszeile von `vollautomatik --pruefen` und die Kopfzeile von Phase 1.
- Exit 2 einer Programm-Stufe kann nach schon gebauten Stufen kommen. Die
  Vollautomatik sagt deshalb „Ralph hat die Stufe nicht begonnen".

**Vertrag (Skizze H, entschieden):** Ist der Bau auf `lokal` gestellt, ruft
der Loop je Stufe statt `team_claude()` ein konfiguriertes Programm. Exit 0
und mindestens ein neuer Commit sind die Quittung; ein Promise gibt es nicht.
Jeder andere Ausgang hält den Loop an, ohne Rückfall. Die Abnahmetests
schreibt der Architekt vorher; das Kit prüft nach dem Lauf am Diff, dass das
Programm sie nicht verändert hat. Die Bauzeile im Ledger ist eine
ralph-Zeile mit 0 USD und der Kennung `lokal`; Sekunden und Token stehen im
Quellenfeld.

**Konfiguration** (beide Vorlagen, `team.config.sh` und `team.config.ps1`,
auf pwsh exportiert):

- `TEAM_WEG_RALPH` — `entfernt` (Default, wie heute) oder `lokal`. Andere
  Werte lehnt die Startprüfung ab; `gemischt` mit dem Hinweis, dass es später
  kommt.
- `TEAM_PROGRAMM_BAU` — der Befehl, `{plan}` und `{stufe}` werden ersetzt.
  Leer per Default. Für die Werkbank etwa
  `python <pfad>/src/werkbank.py bau {plan} {stufe}`.
- `TEAM_PROGRAMM_BAU_FRIST` — Sekunden, Default 10800. Die Werkbank hat eigene
  Fristen; diese schützt den Loop vor einem hängenden Programm.

Die Namen legt fest, wer zuerst baut (Skizze H, Verhältnis zu Skizze F).
`TEAM_WEG_<ROLLE>` hält Platz für die übrigen Rollen frei.

**Wo:**

- neu `geteilt/tools/programmstufe.py` (installiert nach `team/tools/`),
  Verb `fahren` — die ganze Prüfung, bahnfrei;
- `bash/entry/ralph.sh`, `pwsh/entry/ralph.ps1` — die Weiche vor
  `team_claude ralph …`, der neue Ausgang;
- `bash/entry/vollautomatik.sh`, `pwsh/entry/vollautomatik.ps1` — Phase 1
  kennt den neuen Ausgang;
- `geteilt/tools/kosten.py` — lokale Logs lesen und buchen;
- `geteilt/tools/startpruefung.py` — die Konfiguration prüfen;
- Vorlagen, Installer (`install.sh`, `install.ps1`), `doku/`, README,
  `bootstrap/TEAM.md`, `bootstrap/CLAUDE.md.vorlage`,
  `geteilt/prompts/rolle-architekt.md`, CHANGELOG.

**Bauen:**

1. `programmstufe.py fahren --plan P --stufe N --befehl B --log DATEI
   [--frist S]`:
   - Vorab, ohne Aufruf (Exit 2): Der Befehl trägt `{plan}` und `{stufe}`;
     unter `<planstamm>/stufe-<N>/` liegt mindestens eine Abnahmequelle; der
     Baum ist sauber bis auf Laufzeitartefakte — die Werkbank lehnt einen
     schmutzigen Baum selbst ab und setzt nach einem Fehlschlag mit
     `reset --hard` zurück, fremde Arbeit darin wäre verloren. Der
     Planstamm ist der Pfad der Plandatei ohne `.md`.
   - Stub nach `DATEI` wie in `team_claude_schreiben`
     (`team_versuch: "abgebrochen"`, Rolle `ralph`, Start), damit
     `team_wiederanlauf_pruefen` einen abgebrochenen Lauf findet (`BL-326`).
   - Den Befehl fahren wie `gegenprobe._fahren`, die Ausgabe in eine
     Nebendatei neben `DATEI`, die **nicht** auf `.json` endet, und laufend
     auf die Konsole. Wanduhrzeit messen.
   - Quittung bei Exit 0: HEAD ist weitergerückt; der Baum ist sauber;
     keiner der neuen Commits ändert etwas unter `<planstamm>/stufe-<N>/`;
     jede Quelle `<planstamm>/stufe-<N>/<ziel>` steht im HEAD byte-gleich
     unter `<ziel>`. Fällt eine Bedingung, ist die Stufe nicht quittiert.
   - Ergebnis nach `DATEI`, im Format eines CLI-Ergebnisses, damit die Leser
     in `kosten.py` es nehmen: `type: result`, `subtype` (`success` oder
     `error`), `total_cost_usd: 0`, `duration_ms`, `num_turns: 0`, `result`
     (die letzten Zeilen des Programms), dazu `team_weg: "lokal"` und
     `team_programm` (Befehl, Exit, Commits, Abnahmeziele). Trägt der
     Commit Trailer `*-Modell:` und `*-Token: prompt P, ausgabe A[, denken
     D]`, kommen sie als `modelUsage` dazu; trägt er `*-USD:` über 0, baute
     das Programm entfernt — dann `total_cost_usd` mit diesem Betrag und
     `team_weg: "entfernt"`.
   - Exit 0 quittiert, 47 nicht quittiert (mit Grund und den letzten Zeilen
     des Programms auf stderr), 2 Bedienfehler.
   - `--hilfe`, Eintrag in `HINTER_DEM_VERB` (`test_bl329`).
2. **Ralph**, beide Bahnen: Bei `lokal` vor der Stufe `team_raw_begin` und die
   Stash-Zählung wie heute, dann `programmstufe.py fahren`. Exit 0:
   `.ralph-state` weiter, der CHANGELOG-Eintrag (oben entschieden), dann
   `stufe_steuerzeichen_halt` wie bei einer quittierten Stufe. Exit 47:
   anhalten mit Exit 47, `.ralph-state` bleibt. Exit 2: Exit 2. Das
   Budget prüft der lokale Weg nicht (0 USD); der entfernte Weg des Programms
   geht durch dieselbe Prüfung wie heute.
3. **Vollautomatik**, Phase 1: 47 ist ein eigener Ausgang mit eigener Zeile
   („lokale Stufe nicht quittiert, der Mensch entscheidet — Bericht im
   Log"), Exit 47, kein Gate.
4. **`kosten.py`:** Ein Log mit `team_weg` zählt in `summe` mit seinem
   Betrag; `log_tokens` nimmt sein `modelUsage`. Ein Modell aus einem
   lokalen Log ist keine Lücke der Preistabelle (kein Eichalarm).
   `ralph-abschluss` setzt `auth` und Notiz wie oben entschieden und
   schreibt `weg` und Sekunden ins Quellenfeld. `--ledger-pruefen` findet
   die Zeile ohne Änderung an P1.
5. **Startprüfung:** `TEAM_WEG_RALPH` unbekannt oder `lokal` ohne Befehl:
   Exit 2 vor jedem Start, auch bei `ralph` allein. `vollautomatik
   --pruefen` nennt den Weg des Baus.
6. **Leseschutz der Abnahmequellen** (`BL-352` (3)): Solange der Bau
   `lokal` ist, nimmt das Kit `*/stufe-*/*` in die Liste, aus der Prompt
   und Konsistenz-Check der Prüfrollen ihr fremdes Eigentum bilden — Harry
   und Marv sehen die Quellen dann als fremd, der Hinweis aus `BL-237`
   schweigt. `TEAM_PLAN_ORDNER_BESTAND` selbst bleibt unverändert: Er hält
   fest, was beim Einzug schon da war, und das Update meldet ihn so
   (`BL-51`). Eine Guard-Sperre bleibt verworfen.
7. **Regeln für den Architekten** (Vorlage und Briefing): Ist der Bau
   `lokal`, liegen die Abnahmetests jeder Stufe vor dem Bau unter
   `<planstamm>/stufe-<N>/<ziel>`, rot am Stand vor der Stufe; was die Stufe
   sonst trägt, verlangt das Programm. Dazu eine Zeile, was Exit 47 heißt
   und wie es weitergeht (Bericht lesen; die Stufe von Hand, auf Zuruf
   entfernt oder nach Planänderung wiederholen).

**Fallen:**

- `kosten.py` liest jedes `*.json` der Log-Ordner mit mehreren Verben
  (`summe`, `turns`, `modelle`, `abdeckung`, `fallbacks`, `verweigert`). Jedes
  braucht einen Fall mit einem lokalen Log, und `normalisieren` darf es nie
  bekommen.
- Der Stub muss vor dem Programm stehen und erst durch das Ergebnis ersetzt
  werden; die Ausgabe des Programms endet nicht auf `.json`.
- Die Werkbank setzt ihren Baum bei 6 und 7 selbst zurück, bei einem
  Abschuss nicht: Danach greift `BL-326`.
- Der Befehl läuft unter Windows durch `_fuer_die_shell`; die Werkbank
  nimmt `{plan}` auch mit `\`.
- Die Regeln für den Architekten stehen in `rolle-architekt.md` und, wo sie
  für jede Sitzung gelten, in `bootstrap/CLAUDE.md.vorlage`; jede neue
  NORM-Zeile der Vorlage braucht ihr Zitat im Regel-Inventar
  (`kit-regelinventar.py`). Die Briefings von Ralph, Frank, Harry und Marv
  stehen bei 45 von 45 Zeilen (`test_stufe90_briefings.py`); S1 braucht
  keines davon zu ändern — für eine Programm-Stufe wird Ralph nicht gerufen.
- Das neue Werkzeug ändert die Dateizahl einer Installation: README und
  `doku/einrichtung.md` an einer frischen Installation nachmessen.
- Neue Werte: Konfig-Abgleich (`test_bl200`), Export und Stolperdraht der
  pwsh-Bahn (`test_bl275`, `test_bl328`).

**Tests** (eine neue Datei, Bahnen als Tupel `("bash", "pwsh")`, mit einem
Attrappen-Programm in Python, das committet wie die Werkbank):

- quittiert: Exit 0 mit Commit und Trailern → Ralph Exit 0, `.ralph-state`
  weiter, der Log mit `team_weg: "lokal"`, der CHANGELOG-Eintrag;
- nicht quittiert: Exit 6, Exit 0 ohne Commit, ein Commit, der eine Quelle
  ändert, ein Ziel, das von seiner Quelle abweicht, ein schmutziger Baum →
  je Exit 47, `.ralph-state` unverändert, der Grund in der Meldung;
- vorab: `lokal` ohne Befehl, Befehl ohne Platzhalter, Stufe ohne
  Abnahmequelle → Exit 2, das Programm lief nicht;
- `entfernt` ruft weiter die CLI-Attrappe (der Weg von heute);
- Closeout: die ralph-Zeile mit 0 USD, `auth` `lokal`, Sekunden und Token im
  Quellenfeld; `--ledger-pruefen` still;
- Vollautomatik: Phase 1 mit Exit 47 stoppt mit ihrer Zeile.

Gegen den Stand vor S1 rot (zweiter Arbeitsbaum per
`git worktree add --detach`).

**Windows:** Die `[pwsh]`-Fälle der neuen Datei und `kit-test.ps1` kommen als
Punkte in [`windows-nachweis.md`](windows-nachweis.md).

## S2 — Der Zuruf

`--lokal` und `--entfernt` für `ralph`, `halbautomatik` und `vollautomatik`
ersetzen `TEAM_WEG_RALPH` für diesen einen Lauf. Kein Weg wechselt von
selbst: `--lokal` ohne Programm ist Exit 2, und ein gescheiterter lokaler
Lauf wird nie entfernt wiederholt, nur auf einen neuen Zuruf. Die
Startprüfung und `team-status` nennen den wirksamen Weg und woher er kommt
(Vorgabe oder Zuruf). **Falle:** `ralph.sh` nimmt bisher kein Argument und
lehnt jedes ab (`BL-223`, `team_argumente_pruefen`); die Hilfe aller drei
Einstiege zieht mit.

## S3 — Die Abnahme als Phase

Die erste Stufe aus `BL-340` Teil B: `TEAM_ABNAHME_PROGRAMM`, leer per
Default, ein Befehl nach dem Muster von `TEAM_ZIELSTAND_PRUEFUNG`. Die
Vollautomatik fährt ihn am Ende eines Laufs ohne Modell, mit Frist, über
denselben Läufer wie S1 (ein zweites Verb in `programmstufe.py`). Exit 0 ist
grün; sonst setzt er das Gate wie die volle Suite am Ende der Fix-Phase
(`BL-341`), und der Abschlussbericht nennt Exit und die letzten Zeilen des
Berichts. Eine lesende Rolle, die danach urteilt, kommt erst mit einem
Feldfall.

## S4 — Der Rückfall wird ausdrücklich

Entschieden (Frage 1): Der Rückfall vom Abo auf die API bleibt, wird aber
ausdrücklich. Ein neuer Wert, etwa `TEAM_API_RUECKFALL` (`ja` oder `nein`).
`team-auth-setup` fragt einmal danach, wenn es einen API-Schlüssel
einrichtet, und schreibt die Antwort. Fehlt der Wert, gilt `ja` — so
behalten Bestandsinstallationen den Rückfall, ohne dass das Update etwas
eintragen muss. Bei `nein` pausiert die Rolle dort, wo heute der Rückfall
greift, mit Exit 42 und nennt den Wert. **Falle:** Die Entscheidung für den
Rückfall fällt in `team_claude()` und seinem pwsh-Gegenstück, und zwar aus
mehr als einem Grund — das Kontingent, und seit dem Feldfall vom 2026-10-09
auch eine Ablehnung durch die Schutzregeln; vor dem Bau jede Stelle auf
beiden Bahnen finden. `BL-316` regelt schon, dass eine abgelaufene Anmeldung
keinen Rückfall auslöst.

## Die Abnahmekaskade (Frage 6)

Nach S2, in `Feld H`, das dafür wieder geöffnet wird: das Kit dort
aktualisieren (es nimmt den lokalen Fix an `smoke_warten.py` heraus, seit
`BL-363` ohne Verlust), `TEAM_WEG_RALPH=lokal` und `TEAM_PROGRAMM_BAU` auf
die Werkbank, eine Kaskade mit Programm-Stufen in der Vollautomatik.
Bestanden, wenn der Loop die lokalen Stufen startet und quittiert, niemand
`.ralph-state` von Hand setzt, `--ledger-pruefen` still ist, die
Abnahmetests nach dem Bau unverändert sind und `kit-test.sh` und
`kit-test.ps1` grün sind.
