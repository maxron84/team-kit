# Roadmap-Skizzen — T.E.A.M.-Starterkit

Ungehärtete Stränge für die Weiterentwicklung **des Kits selbst**. Ziel, grober
Umfang, Bezug, offene Fragen — **ohne** Stufennummern, **ohne** Cap
(Kaskaden-Planungsregel 1).

> **Nicht verwechseln:** `bootstrap/roadmap-skizzen.md` ist die **Vorlage**, die
> der Installer in Zielprojekte kopiert. Diese Datei hier ist die Roadmap des
> Kits. `install.sh` liest ausschließlich aus `bootstrap/` — dieser Ordner
> landet in keiner Installation.

**Quelle der meisten Stränge:** das Feldprojekt
`~/Source/Feld A`, Kaskade 1 (2026-08-01). Dort ist das Kit
zum ersten Mal scharf über eine volle Kaskade gelaufen, und genau dort fielen die
Fehler auf, die kein Kit-Test finden konnte.

---

## ~~Skizze A: Das Kit kann sich selbst nicht prüfen~~ — gebaut 2026-08-01

Als `kit-test.sh` umgesetzt (Architekt-Ausnahme, Backlog `BL-6`). Der Strang
lief **nicht** über eine Kaskade: Es war ein Skript und ein Gegenbeweis, keine
mehrstufige Arbeit.

**Was entschieden wurde:** „Installieren und dort prüfen" statt
layout-agnostischer Tests — das prüft den Installer gleich mit und lässt die
Tests dort laufen, wo sie gelten (damals 149, Stand 2.6.0 **280**). Die
Fehlschläge von `pytest team/tests` **im Kit-Repo** bleiben bestehen und sind
**erwartet** — damals 17, Stand 2.6.0 **21** von 280.

**Offen geblieben:** Ob der Lauf zusätzlich in einen Git-Hook gehört, oder ob
die Regel „vor jedem Push" reicht. Bisher reicht sie — es gibt genau einen
Menschen im Prozess. *(Die Regel hieß bis 2026-08-16 „vor jedem Release";
das Kit veröffentlicht keine Releases mehr, ausgeliefert wird der Quellstand.)*

---

## ~~Skizze B: Die Kostenerfassung ist strukturell unvollständig~~ — gebaut 2026-08-01

`BL-4` und `BL-5` behoben (Architekt-Ausnahme nach Franks Dreisatz), je mit
Regressionstest und gefahrener Gegenprobe.

**Die beiden Entscheide, die offen waren:**

1. **`BL-4`** — *eigener Verb oder Erweiterung?* Beides: `kosten.py
   ralph-abschluss` als eigener Verb mit eigener `ralph`-Ledgerzeile, aber
   `./team-status.sh --rollen-abschluss` ruft beide Verben. **Eine**
   Bedienhandlung, **zwei** Zeilen. Eine Sammelzeile hätte die Trennung
   Bau ↔ Sweep/Fix gekostet — und genau an dieser Kennzahl fiel im Feld
   überhaupt auf, dass Ralph fehlte.
2. **`BL-5`** — *addieren, abbrechen oder erkennen?* Abbrechen als Default,
   `--addieren` und `--ersetzen` als ausdrückliche Wege. Begründung: Der Wert
   entsteht aus **disjunkten** Log-Mengen (jeder Abschluss archiviert, was er
   zählte), dafür ist Addieren die richtige Verknüpfung. Automatisch addiert
   wird trotzdem nicht — **ohne** `--archivieren` zählen zwei Aufrufe dieselben
   Logs, dann wäre Addieren eine Doppelbuchung. Die Unterscheidung gehört dem
   Menschen, nicht einer Heuristik.

**Offen geblieben:** Ein Ledger-Konsistenzcheck (`--ledger-pruefen`), der
Lücken meldet, statt sie erst im nächsten Closeout auffallen zu lassen. Wäre
das Werkzeug gewesen, das `BL-4` gefunden hätte, statt eines aufmerksamen
Menschen beim Abgleich zweier Dokumente. **Nächster Kandidat für eine echte
Kaskade** — siehe Skizze D.

---

## ~~Skizze C: Der Rückkanal Feld → Kit ist Handarbeit~~ — geregelt 2026-08-01

Bewusst **als Konvention, nicht als Werkzeug** gelöst: Das Kit hat jetzt ein
eigenes `plans/backlog.md`, und drei Stellen sagen, wohin ein Kit-Fund gehört —
die Backlog-Vorlage `bootstrap/backlog.md`, das Architekten-Briefing und der
Statuswert „ans Kit gemeldet".

**Warum kein Werkzeug:** Bei einem Menschen und zwei Repos wäre jede
Automatisierung teurer als das Problem. Das ändert sich ab dem dritten
Feldprojekt — dann neu bewerten.

**Neu bewertet 2026-08-23 (`BL-153`) — die Antwort hat sich gedreht.** Mit
`Feld D` ist der Auslöser gefallen, und beim Nachlesen kam ein Grund dazu, den
die Skizze nicht kannte: Die Konvention nannte `~/Source/team-kit`, also die
Ablage **einer** Maschine, und das installierte Projekt wusste nirgends, wo das
Kit liegt. Die Rechnung „ein Mensch, zwei Repos" stimmte auch nur, solange
**derselbe** Mensch beide hat — für einen fremden Nutzer war sie nie richtig,
und der hat obendrein kein Schreibrecht. Gebaut als `kit_meldung.py` mit
`kit-melden.sh`/`.cmd`, mit der Trennung „der Loop schreibt, der Mensch sendet"
und einer Redaktionsprüfung, die auch den **Projektnamen** sucht. Der
GitHub-Weg (Fork, Zweig, eine Datei unter `plans/meldungen/`, PR) ist gebaut,
aber **nicht abgenommen**: `kit-test.sh` kann keinen echten PR anlegen.

---

## ~~Skizze D: Das Ledger prüft seine eigene Vollständigkeit nicht~~ — gebaut 2026-08-01

Als `kosten.py ledger-pruefen` / `./team-status.sh --ledger-pruefen` umgesetzt
(Architekten-Handarbeit nach Franks Dreisatz, Release 2.4.0). Der Strang lief
**nicht** über eine Kaskade — im Kit-Repo ist kein Team installiert, Ralph kann
hier nichts bauen (Stakeholder-Entscheid 2026-08-01: bleibt so).

**Die drei offenen Fragen, beantwortet:**

1. *Woher weiß das Werkzeug, dass eine Kaskade abgeschlossen ist?* Aus dem
   **Ledger**, nicht aus `.ralph-state`. Eine Kaskade gilt als abgeschlossen,
   sobald sie eine `ralph`- oder `roles`-Zeile trägt. `.ralph-state` ist ein
   Bauzeiger und wird von `--force` zurückgesetzt; der Archiv-Ordner — der
   ursprüngliche Kandidat — schied an einer harten Randbedingung aus, siehe
   unten.
2. *Warnung oder Exit ≠ 0?* **Beides, getrennt.** Exit `4` bei Warnbefunden
   (`1` bleibt dem Bedienfehler), aber **kein** hartes Gate im Closeout: Eine
   Kaskade mit legitim fehlender Zeile dürfte sonst nicht abschließen, und ein
   Gate, das man regelmäßig umgehen muss, wird umgangen. Stattdessen läuft die
   Prüfung bei jedem `--budget` ungefragt mit — sichtbar, aber nicht blockend.
   Zwei Schweregrade: `warnung` (sehr wahrscheinlich verlorenes Geld) und
   `hinweis` (kann legitim sein). Ein Werkzeug, das bei jedem Lauf rot ist,
   erzieht zum Wegsehen.
3. *Kaskade oder Handarbeit?* Handarbeit — siehe oben.

**Die Randbedingung, die der Entwurf nicht kannte — und was sie geändert hat:**
Die Skizze wollte je Kaskade prüfen, ob eine Zeile kleiner ist als *ihre*
archivierten Rohlogs. Das ist mit der heutigen Ablage **nicht ehrlich
beantwortbar**: Log-Dateinamen tragen keine Kaskadennummer
(`stufe-<n>-<ts>.json`, `harry-<ts>.json`), und das Archiv ist **ein** flacher
Ordner je Quelle. Zuordnen ließe sich nur über mtime-Fenster — also raten, und
in der Kostenmechanik wird nicht geraten. Ein Archiv je Kaskade
(`archiv/kaskade-<n>/`) wäre der saubere Weg gewesen, hätte aber `lauf_kosten()`
in `vollautomatik.sh` gebrochen: Das globbt `.ralph-logs/archiv`
**nicht-rekursiv** und misst den Pro-Lauf-Deckel damit auch gegen Geld, das
eine Abschluss-Stufe *innerhalb* des Laufs schon weggeräumt hat (`BL-55`).
**Entscheid:** Der Rohlog-Vergleich läuft je **Quelle** statt je Kaskade —
Archivordner und Ledger-Rolle entsprechen einander eindeutig, ohne jede
Zuordnung. `BL-4` und `BL-5` hätte er beide gefunden; beide sind mit ihren
echten Feldzahlen als Regressionstest hinterlegt.

**Offen geblieben:** Ein Archiv je Kaskade bliebe die genauere Lösung und würde
den Vergleich kaskadenscharf machen. Der Preis ist eine Änderung an der
Pro-Lauf-Durchsetzung (`lauf_kosten` müsste rekursiv globben, ohne `BL-55`
wieder aufzureißen) — das ist echte Werkzeugarbeit mit Testbedarf und wäre der
nächste Kandidat, **falls** je ein Team im Kit-Repo läuft.

---

> **Die drei folgenden Stränge sind offen** (Entscheid des Owners, 2026-09-03).
> Sie stehen seit demselben Tag als Abzeichen im README-Kopf — `Agenten-CLI`,
> `Sprachen`, `Binary` —, und sie stehen dort in **Orange**: gewollt, nicht
> abgenommen. Ein Abzeichen ohne Strang wäre eine Ankündigung ohne Adresse;
> hier ist die Adresse. Gebaut ist an allen dreien **nichts**.

## Skizze E: Gepackte Auslieferung — das Kit ohne Bordmittel-Kette

**Ziel.** Eine Fassung, die weniger von der Zielmaschine verlangt als heute
(`git`, `bash` ≥ 4 bzw. PowerShell ≥ 7, `python3`). Anlass ist nicht
Bequemlichkeit, sondern der Belegstand: macOS scheitert heute an der
Bordmittel-`bash` (3.2), und jede Einrichtung, die eine Kette prüfen muss, hat
eine Stelle, an der sie abbricht — `kit-einrichten.sh` existiert genau deshalb.

**Grober Umfang.** Kandidat ist **ausschließlich der Python-Teil**
(`geteilt/tools/`): Ledger, Beutebuch, Kostenrechnung, Meldungswerkzeug. Das
ist die einzige Abhängigkeit, die das Kit mitbringt und die ein Projekt nicht
ohnehin hat. **Nicht** Kandidat ist die Orchestrierung — sie *ist* die Shell;
ein „Binary", das `bash` ersetzt, wäre ein anderes Produkt.

**Bezug.** `BL-190` (Sperre ohne `flock`) ist derselbe Gedanke eine Etage
tiefer: eine Bedingung zu einer Bevorzugung machen, statt sie vorauszusetzen.

**Offene Fragen — vor dem Bauen zu entscheiden:**

1. *Was gewinnt man wirklich?* `python3` fehlt auf kaum einer
   Entwicklermaschine. Wird hier eine Hürde beseitigt oder eine gefühlte?
2. *Der Grundsatz dagegen.* Heute liegt **jede** Datei im Zielprojekt lesbar
   daneben — das trägt den Read-Only-Guard, den Diff als Prüfeinheit und die
   Nachvollziehbarkeit des Ledgers. Ein undurchsichtiges Binary im
   `team/`-Namensraum widerspricht dem. Beilegen statt ersetzen?
3. *Wer baut die Artefakte?* Drei Plattformen, drei Bauläufe, drei Signaturen
   — das ist eine Freigabe-Kette, die das Kit heute nicht hat (es
   veröffentlicht keine Releases, ausgeliefert wird der Quellstand).
4. *Die Gegenprobe, die den Strang erst gültig macht:* `kit-test.sh` grün auf
   einer Maschine **ohne** `python3` — sonst ist die Zusicherung nicht geprüft,
   sondern behauptet.

---

## Skizze F: Die zweite Agenten-CLI — Codex neben Claude Code

**Ziel.** Das Kit ist modellagnostisch und **nicht** CLI-agnostisch; das steht
so unter *Grenzen* und in `anhang-a.md`, A.11. Der Strang macht daraus einen
Beleg statt einer Absichtserklärung: dieselbe Kaskade über **zwei** CLIs.

**Warum die zweite und nicht „irgendeine".** Solange es genau einen Weg gibt,
ist die Behauptung „die Bindung hängt an *einer* Funktion" unwiderlegt und
unbelegt zugleich. Erst der zweite Weg zeigt, ob `team_claude()` wirklich die
einzige Stelle ist — oder ob die Annahme an Dutzenden Stellen mitläuft.

**Grober Umfang.** Vier Verträge muss ein Zweitweg mitbringen, und sie sind in
A.11 benannt: das **Ergebnis-JSON** (`is_error`, `subtype`, `total_cost_usd`),
der **Auth-Fallback** (A.3), die **429-Behandlung** (A.8) und der
**`--permission-mode`**, an dem die Read-Only-Rollen hängen (A.5). Dazu die
Preistabelle in `kosten.py`: Sie rechnet heute Claude-Modelle, und ein zweiter
Anbieter bringt eigene Modellnamen und eigene Preise mit — `TEAM_PREISE`
(`BL-211`) ist dafür der vorhandene Hebel.

**Offene Fragen:**

1. *Wo endet `TEAM_CLAUDE_BIN`?* Der Name stammt aus `BL-173` und meint heute
   „die Agenten-CLI". Zwei CLIs brauchen entweder zwei Variablen oder eine
   neutrale (`TEAM_AGENT_CLI`) plus eine **Bahn-Kennung**, welche Aufrufform
   gilt. Umbenennen heißt: Konfigurationsvorlagen, Installer, beide
   Bibliotheken, Regel-Inventar — und Bestandsprojekte behalten ihren Namen.
   Dieselbe Lage wie `BL-202`, und dort war die Antwort **Toleranz**, nicht
   Umbenennung.
2. *Kostenmechanik.* Meldet die zweite CLI überhaupt einen Preis je Aufruf?
   Tut sie es nicht, ist der Ersatzzettel der Normalfall statt der Ausnahme —
   und `sitzung-messen` müsste die Lücke schließen, nicht der Aufruf.
3. *Abnahmekriterium.* Dasselbe wie für einen Modellwechsel (A.11): eine
   vollständige Kaskade im Feld, `kit-test.sh` grün, Guard-Wirksamkeit gegen
   die neue Bindung **erneut** verifiziert, und die Rate der Exit-`43`-Fälle
   als Kennzahl. Eine grüne Suite belegt hier gar nichts — sie ruft die CLI
   nicht auf.

---

## Skizze G: Eine englische Fassung des Kits

**Ziel.** Das Kit ist durchgehend deutsch — Doku, `TEAM.md`,
Regeldatei-Vorlage, **Rollen-Briefings**, Auftragstexte und jede
Werkzeugmeldung. Für ein
englischsprachiges Team ist das heute keine Sprachbarriere in der Doku, sondern
im **Betrieb**: Die Prompts, mit denen die Rollen arbeiten, sind deutsch.

**Grober Umfang — und die ehrliche Reihenfolge der Arbeit.** Die Prosa ist der
kleinere Teil. Der größere sind die **Kopplungen**, die das Kit sich selbst
gegeben hat:

- `doku/regel-inventar.md` zitiert jede Regel **wörtlich**;
  `geteilt/kit-regelinventar.py` prüft die Zitate zeichengenau (`kit-test.sh`
  Stufe 9). Eine übersetzte Regel ist dort ein Befund, kein Fortschritt.
- `geteilt/tools/zitat_lint.py` prüft Plandateien gegen Backlog-Zitate.
- Die Regressionsfälle greifen an vielen Stellen auf **deutsche
  Zeichenketten** zu — Promise-Marker sind sprachfrei, Meldungstexte nicht.
- Die 45-Zeilen-Grenze der Briefings gilt weiter: Englisch ist meist kürzer,
  aber „meist" ist keine Zusicherung. Jede übersetzte Fassung muss die Grenze
  einzeln belegen.

**Was in jeder Fassung unverändert bleibt:** der Name `T.E.A.M.` samt der
Initialen und der selbstironischen Pointe. Die Auflösungen stehen in
`bootstrap/TEAM.md` — 🇬🇧 *Thankfully, Everyone (but me) Achieves More*.

**Offene Fragen:**

1. *Zwei Bäume oder ein Baum mit zwei Sprachdateien?* Zwei Bäume driften
   auseinander — dieselbe Gattung wie die Doppelbahn, und dort kostet der
   Gleichstand einen eigenen Selbsttest-Schritt. Ein Baum mit Sprachdateien
   verlangt, dass **jeder** Meldungstext durch eine Nachschlagestelle geht;
   das ist ein Umbau an jeder Zeile, die heute etwas ausgibt.
2. *Wie weit reicht die Übersetzung?* Nur die installierten Teile (Briefings,
   `TEAM.md`, `CLAUDE.md`-Vorlage, Werkzeugmeldungen) — oder auch Backlog,
   Archiv und Anhang A? Der Backlog **ist** die Feldlehre; er ist die größte
   Textmasse und der geringste Nutzen für den Anwender.
3. *Wer prüft die Übersetzung fachlich?* Die Feldlehren tragen ihre
   Genauigkeit im Wortlaut; eine glatte, aber ungenaue Übersetzung ist
   schlimmer als keine. Dieselbe Sorge, aus der `CONTRIBUTING.md` die
   Redaktionsregel hat.

---

> **Offen seit 2026-10-28** (Triage, Auftrag des Owners). Anders als E bis G
> steht dieser Strang nicht als Abzeichen im README-Kopf. Er trägt `BL-352` und
> `BL-354`, dazu als Teile `BL-247` Punkt 4 und `BL-340` Teil B. Gebaut ist
> **nichts**; alle vier bleiben offen, bis der Strang gebaut ist.
>
> **Nachgezogen und entschieden am 2026-12-03:** `Feld H` ist nach 42
> Kaskaden abgeschlossen. Der Owner hat am selben Tag die Überführung ins Kit
> begonnen und die Fragen 1 bis 8 entschieden, jede wie vorgeschlagen. Gebaut
> ist im Kit nichts; der Bau kommt nach der Triage und den beiden offenen
> Übergaben (Frage 8).

## Skizze I: team-kit cloud lite — der Cloud-Weg mit entlasteten Modellen

**Ziel.** Der Owner am 2026-12-18, wörtlich: „Wollen wir ein sogenanntes
team-kit cloud lite entwickeln mit einer Werkbank, um schwächere Modelle zu
steuern? Als Referenz schlage ich vor Sonnet und Haiku statt Opus und Fable.“
Auf die Rückfrage: „Dieser Vorschlag soll den bisherigen Cloud approach als
Vorlage nutzen, nicht das lokale teamkit, capisce?“ und „Also, meine Idee war,
wie beim cloud teamkit zu entwickeln aber die Modelle durch die Werkbank zu
entlasen so dass auch schwächere eine Chance bekommen.“ Entwickelt wird also
wie auf dem Weg mit Claude Code: der Architekt, die Rollen Ralph, Harry, Marv,
Frank und Axel, der Loop, die Kaskaden. Neu ist eine Werkbank, die den
Modellen abnimmt, was ein Programm sicher kann; die Modelle bekommen nur noch
kleine, klare Aufträge. Dann sollen Sonnet 5.5 und Haiku 5.5 tragen, wo heute
Opus und Fable tragen: weil die Last kleiner ist, nicht weil die Modelle
stärker wären. Vorlage ist der Cloud-Weg, nicht das local kit.

**Entscheid.** Gefragt, ob zuerst eine Probe läuft oder der Strang erst als
Skizze kommt, wählte der Owner „B“: erst als Skizze in die Roadmap, gebaut
nach dem laufenden Projekt des local kit. Diese Fassung bestätigte er: „Ich
denke das passt, ja.“ Bis zum Bau läuft nichts in der Cloud. (Die Skizze steht
vor Skizze H, weil deren Wellen am Ende dieser Datei weiterwachsen.)

**Was die Werkbank abnimmt.** Anhang A.11 nennt sechs Dinge, die ein Modell
auf dem Weg mit Claude Code heute durchhalten muss. Jedes davon kann ein
Programm tragen:

| Was das Modell heute trägt (A.11) | Was die Werkbank stattdessen tut |
|---|---|
| bei jedem Aufruf eine Regeldatei von rund 40 KB | gibt jeder Rolle nur die kleinen Karten, die ihre Stufe braucht |
| Werkzeuge über viele Schritte zuverlässig aufrufen | fährt Tests, Prüfungen und Commits selbst; das Modell schreibt die Änderung |
| das `<promise>`-Protokoll bis zum Ende einhalten | prüft das Ergebnis selbst: Abnahmetests grün, ein neuer Commit |
| Auflagen befolgen, die technisch nicht erzwungen sind | erzwingt sie mit Prüfungen vor dem Commit |
| ohne Rückfragen headless arbeiten | ein Programm wie `stand` nennt den nächsten Schritt |
| eine Stufe samt ihrer Tests zu Ende bringen | die Abnahmetests stehen vor dem Bau fest und sind rot; das Programm prüft sie |

**Was es heute gibt.**

- Zwei Modellstufen statt Modellnamen (A.11): `TEAM_MODEL_LOOP` (Vorgabe
  Sonnet: Ralph, Harry, Marv, Frank) und `TEAM_MODEL_STRONG` (Vorgabe Opus:
  Axel und die Architekten-Sitzung; für Axel auch Fable). Haiku und Sonnet
  sind damit heute eine Einstellung, nur ohne Entlastung.
- Die Kostenerfassung kennt Haiku 5.5 schon, mit dem Preis nach der Länge der
  Eingabe (`BL-371`).
- Der Read-Only-Guard (A.4) hängt an Git und einer Whitelist, nicht an der
  Einsicht der Rolle: Das ist der Grund, warum mit schwächeren Modellen
  überhaupt experimentiert werden darf (A.11).
- Die Werkbank des local kit (Skizze H) zeigt, dass Entlastung trägt: In `Feld
  H` liefen mit einem lokalen Modell 17 von 18 Stufen im ersten Versuch durch.
  Ihre Bausteine sind die Vorlage für die Entlastung, nicht ihr Weg ohne
  Claude Code.
- Preise je Million Token bei Anthropic, Eingabe und Ausgabe (Stand 2026-11):
  Haiku 5.5 0,10 und 0,50 USD (bis 100K Token Eingabe), Sonnet 5.5 2 und 10,
  Opus 5.5 4 und 20, Fable 5.2 8 und 40.

**Grober Umfang.**

1. Die Rollen auf dem Weg mit Claude Code bekommen kleinere Aufträge: je Stufe
   ein enger Auftrag mit roten Abnahmetests, den Kontext schneidet die
   Werkbank (Karten statt der ganzen Regeldatei).
2. Programme zwischen den Schritten: Was heute die Rolle selbst tut (Tests
   fahren, Mindestqualität prüfen, committen, den Stand lesen), tut ein
   Programm und gibt der Rolle das Ergebnis.
3. Die Modellstufen: Haiku 5.5 für die schwache (Ralph, Harry, Marv, Frank),
   Sonnet 5.5 für die starke (Axel, Architekt), eingewechselt von unten nach
   oben (A.11): zuerst die schwache Stufe.
4. Die Kosten je Kaskade gemessen und neben die des Weges mit Opus und Fable
   gestellt.

**Offene Fragen:**

1. *Wie viel Entlastung braucht welches Modell?* Messen statt annehmen:
   dieselbe Kaskade mit Opus und Fable (Referenz), mit Sonnet und Haiku ohne
   Entlastung, dann mit. Es zählt der Preis je fertiger Kaskade, nicht je
   Aufruf.
2. *Wo sitzt die Werkbank?* Als Programme, die der Loop zwischen den Rollen
   ruft, als Werkzeuge, die die Rollen selbst rufen, oder beides?
3. *Bleibt das Promise-Protokoll?* Prüft ein Programm das Ergebnis, kann die
   Quittung am Programm hängen statt am Promise.
4. *Ein eigenes Kit oder ein Profil?* Eine eigene Installation „cloud lite“
   oder ein Profil im großen Kit, das Modellstufen und Entlastung zusammen
   setzt.

**Abnahme.** Der Prüfmaßstab für einen Modellwechsel aus A.11: `kit-test.sh`
grün, der Guard gegen die neue Bindung erneut verifiziert, eine vollständige
Kaskade im Feld; als Kennzahlen die Rate der Exit-`43`-Fälle und
Guard-Verletzungen je Kaskade und die Kosten je Kaskade neben denen mit Opus
und Fable.

---

## Skizze H: Jede Rolle lokal oder entfernt — die Wahl des Wegs

**Ziel.** Die Auflage des Owners aus `BL-354`, wörtlich: „… welche Rolle wird
100% lokal und umgekehrt, oder auch nur 50% nach ermessen des Architekten, oder
auch auf Zuruf des Benutzers spontan". Dazu der Nachtrag: Entfernte Modelle nur
auf ausdrückliche Anweisung des Benutzers; scheitert eine lokale Rolle,
übergibt sie an den Menschen, statt auszuweichen. Das Ziel „lokal, von unten
nach oben" (README, A.11) bekommt damit einen Schalter statt eines Stichtags.

**Der Feldbeleg.** `Feld H`, Kaskade 3: Eine Stufe trug statt eines Promise
einen Bauauftrag. Ein Programm im Projekt ließ ein lokales Modell mit
32K-Fenster bauen (zuletzt 72K, siehe „Bei Abschluss“) — Auftrag samt roter Abnahmetests, Änderung, Smoke-Test,
Commit — und traf im ersten Versuch; der Rest der Kaskade lief wie immer. Drei
Nähte gingen von Hand (`BL-352`): Start und Quittung des Baus, Kosten ohne
USD, eine Abnahmequelle ohne Schutz.

**Bei Abschluss.** `Feld H` lief 42 Kaskaden bis zum 2026-12-03, ab dem
2026-11-17 nur unter Linux. Gebaut ist dort ein Programm **neben** dem Kit,
die Werkbank — mit rund 12.600 Zeilen Python und 550 Testdateien in `Feld H`
größer als der ganze Python-Teil des Kits (rund 10.600 Zeilen, 207
Testdateien). Sie gibt dem Modell kleine, feste Aufträge und prüft das
Ergebnis selbst. Ralph, Frank, Harry, Marv und Axel laufen lokal auf einer
Grafikkarte mit 16 GB, auch den Plan schreibt ein lokales Modell aus einem
Auftrag; in den Kaskaden 40 und 42 liefen 17 von 18 Stufen im ersten Versuch
durch. Nicht getragen hat ein lokaler Berater, der mit dem Menschen das
Gespräch des Architekten führt: Seine Abschlüsse der Kaskaden 41 und 42
musste der entfernte Architekt korrigieren. Bei diesem blieben Vorbereitung und Gegenlesen, und er trug 96 %
von rund 1760 USD Abo-Gegenwert; lokale Läufe kosten in USD nichts. Am Kit
änderte das Feld nur `smoke_warten.py` (2026-10-31, gemeldet, triagiert als
`BL-363`); das nächste Update nähme den Fix wieder heraus.

**Was es heute gibt.** Jeder automatische Aufruf hängt an einer Stelle:
`team_claude()` (in pwsh `Team-ClaudeSchreiben`). Davor stehen zwei
Modellnamen (`TEAM_MODEL_LOOP`, `TEAM_MODEL_STRONG`) und **ein** Anbieter: Abo
zuerst, die API als automatischer Rückfall (Entscheid 2026-07-10), seit
`BL-316` nicht mehr nach einer abgelaufenen Anmeldung. Eingerichtet wird er von
`team-auth-setup`, das sich selbst „ein Beispiel, keine Kit-Mechanik" nennt.
Der Architekt ist die Sitzung des Menschen; ihr Modell wählt der Mensch, nicht
das Kit. (Überholt am 2026-12-06: Ziel ist der Architekt im Loop und der
Berater lokal, siehe unten. Der Architekt im Loop ist seit dem 2026-12-07
gebaut, Welle S4.)

**Grober Umfang — drei Ebenen derselben Wahl:**

1. **Je Rolle**, als Vorgabe in `team.config.*`: `entfernt` (wie heute, der
   Standard), `lokal` oder `gemischt` — dann wählt der Architekt je Stufe. Das
   sind die drei Fälle der Auflage: ganz lokal, umgekehrt, nach Ermessen des
   Architekten.
2. **Je Stufe im Plan**, wo die Vorgabe `gemischt` sagt: der Bauauftrag aus
   `Feld H`, die **Programm-Stufe**. Der Loop ruft für diese Stufe statt
   `team_claude()` ein Programm. Exit 0 plus ein neuer Commit ist die Quittung,
   jeder andere Exit hält den Loop mit dem Bericht des Programms an. Ein
   Promise braucht es nicht; das Programm weiß selbst, ob die Tests grün sind.
   Dafür schreibt der Architekt die Abnahmetests vorher.
3. **Auf Zuruf**: eine Option der Startbefehle, die die Vorgabe für einen Lauf
   ersetzt. (Gebaut am 2026-12-06 mit Welle S3: `--lokal`, `--openrouter`,
   `--entfernt`.)

**Die Regel dazwischen:** Kein Weg wechselt von selbst. Entfernt läuft eine
Rolle nur, wenn der Mensch es eingestellt (`entfernt`, `gemischt`) oder
zugerufen hat; scheitert eine lokale Stufe, hält der Loop an. So wird „nur
ausdrücklich" eine Eigenschaft der Auflösung statt eines Satzes im Prompt.
Dazu aus `Feld H` ein Entscheid des Owners vom 2026-10-27: Ein Auftrag, der
nicht ins Fenster passt, wird erst vermieden, dann von einem Werkzeug ohne
Modell erledigt, dann dem Menschen vorgelegt — laut abgelehnt, nie still
gekürzt. Maßstab ist die Karte mit 16 GB.

**Was die Programm-Stufe außerdem braucht** — die drei Nähte aus `BL-352`:

- **Kosten.** Die Bauzeile bleibt eine `ralph`-Zeile, mit 0 USD **und** der
  Kennung „lokal" — ohne Kennung gäbe die Null die Kosten falsch wieder.
  Sekunden und Token kommen in das Quellenfeld, das `BL-247` Schritt 1 schon
  schreibt. Dann findet `--ledger-pruefen` seine Zeile; heute meldet es den
  richtigen Zustand als Warnung (Exit 4). Das ist `BL-247` Punkt 4, ohne
  Pauschale.
- **Abnahmequelle.** Die roten Tests des Auftrags darf das Programm nicht
  ändern. Das prüft das Kit nach dem Lauf am Diff, nicht der Prompt. Für Harry
  und Marv genügt bis dahin ein Muster in `TEAM_PLAN_ORDNER_BESTAND`
  (`*/stufe-*/tests/*`); eine Guard-Sperre im Planordner bräuchte eine
  Entscheidung gegen `BL-51`.
- **Scheitern.** Kein Rückfall. Der Loop hält an, der Bericht steht im Log, und
  der Mensch entscheidet — etwa, die Stufe auf Zuruf entfernt zu wiederholen.

**Einrichtung je Anbieter.** Die Programm-Stufe spricht mit dem Modell über
eine Schnittstelle, nicht über die Agenten-CLI. Spricht sie ein Format, das
auch entfernte Anbieter anbieten (das OpenAI-kompatible), ist „entfernt" für
sie nur eine andere Adresse mit Schlüssel. Ein Einrichtungsskript je Anbieter
legt Adresse, Modell und Schlüssel ab, wie heute `team-auth-setup` den
Anthropic-Schlüssel. **Abo oder API:** Ein Abo lässt sich bei den großen
Anbietern nach heutigem Stand nur über deren eigene CLI nutzen (Claude Code,
Codex). Ein Abo-Weg führt darum zu Skizze F, die API zur Programm-Stufe. Vor
dem Bau je Anbieter nachsehen.

**Eine Phase ohne Modell** (`BL-340` Teil B) ist derselbe Baustein, nur ganz
ohne Modell: ein konfiguriertes Programm als Schritt, Exit-Code und Bericht als
Ergebnis, danach urteilt eine günstige Rolle nur lesend. Die kleinste erste
Stufe ist ein Konfigurationsplatz nach dem Muster von
`TEAM_ZIELSTAND_PRUEFUNG`, den die Vollautomatik am Ende fährt.

**Verhältnis zu Skizze F.** F fragt, ob eine **zweite CLI** an derselben Stelle
steckt, und nennt vier Verträge: Ergebnis-JSON, Auth-Rückfall, 429-Behandlung,
`--permission-mode`. Für die Programm-Stufe gelten sie anders: Die Quittung ist
Exit-Code und Commit, einen Rückfall gibt es nicht, ein lokales Modell kennt
kein Kontingent, und das Modell hat keine Shell — das Programm schreibt. Beide
Stränge brauchen dieselbe Weiche vor `team_claude()`. Wer zuerst baut, legt
ihren Namen fest; Frage 1 aus F (`TEAM_CLAUDE_BIN` oder ein neutraler Name)
gilt für beide.

**Fragen vor dem Bau — entschieden am 2026-12-03.** Bei jeder Frage steht die
Antwort aus `Feld H`; die Fragen 7 und 8 kamen mit dem Abschluss des Felds
dazu. Der Owner hat alle acht wie vorgeschlagen entschieden.

1. *Betrifft „nur ausdrücklich" auch den Rückfall vom Abo auf die API?* Beide
   Wege sind entfernt, und der Rückfall war gewollt. Aber er kostet Geld, ohne
   zu fragen: In `BL-316` rund 12,5 USD für Stunden, in denen eine
   Neuanmeldung gereicht hätte; bei einer Ablehnung durch die Schutzregeln half
   er. *Feld H:* nicht berührt. **Entschieden:** Er bleibt, wird aber
   ausdrücklich — das Einrichtungsskript fragt einmal danach;
   Bestandsinstallationen behalten ihn.
2. *Welche Ebene zuerst?* *Feld H:* Alle drei sind dort gebaut. Gelaufen sind
   zuletzt nur die Vorgabe je Rolle — Ralph, Frank, Harry, Marv und Axel
   `lokal`, der Architekt entfernt — und der Zuruf für einen entfernten Bau;
   die Auswahl je Stufe bei `gemischt` wurde gebaut und nicht gebraucht.
   **Entschieden:** zuerst die Programm-Stufe, die `BL-352` schließt,
   ausgewählt über die Vorgabe je Rolle und nur für den Bau; danach der
   Zuruf, die Auswahl je Stufe zuletzt — statt „je Stufe zuerst", wie am
   2026-10-28 vorgeschlagen.
3. *Wessen Programm?* Die Werkbank wird ein lokaler Teil des Kits (Entscheid
   des Owners). *Feld H:* Sie ruft `team_claude()` nicht, sondern ersetzt
   Einstiege des Kits durch eigene Verben, für Frank statt `fixphase`, ebenso
   für Harry, Marv und Axel. **Entschieden:** Der erste Bau ruft sie als
   **konfiguriertes** Programm. Was danach nach `geteilt/tools/` zieht,
   wird je Verbgruppe entschieden, bei ihrer Größe nicht in einem Schritt:
   zuerst der Bau samt Modellzugang und Ledgerzeile, die Werkzeuge rund ums
   Modell (Ausschau, Stresstest, Benchmark) zuletzt.
4. *Was heißt „lokal" für die Prüfrollen?* Harry, Marv und Frank arbeiten mit
   Shell und Werkzeugen der CLI. Ein lokales Modell ohne Shell braucht für sie
   eine eigene Werkbank: Das Kit schneidet den Code zu, das Modell antwortet
   mit Funden oder einer Änderung. *Feld H:* Genau das hat die Werkbank, für
   Frank, Harry, Marv und Axel. Fehlalarme kamen vor, und Franks
   Testschreiber schafft große Funde nicht. Die Regeldateien des Kits passen
   nicht in ein 32K-Fenster (Meldung vom 2026-11-02, `BL-364`; nachgemessen
   am 2026-12-06: `CLAUDE.md` rund 17.000 Token, die Auftragsgrenze ist
   57.344 beim 72K und 28.672 beim Turbo, 32K gibt es nicht mehr); lokal braucht jede Rolle
   einen eigenen kurzen Auftrag, also zwei Texte je Rolle, die gleich bleiben
   müssen. **Entschieden:** im Kit zuerst nur der Bau, die Prüfrollen über
   dieselbe Naht nach seiner Abnahme. (Überholt am 2026-12-06: Die Prüfrollen
   folgen dem Bau direkt, siehe unten.)
5. *Abnahme als Phase oder Rolle?* Die Frage aus `BL-340` Teil B, mit dem
   Konfigurationsplatz als erster Stufe. *Feld H:* nicht entschieden.
   **Entschieden:** als Phase, ohne neue Rolle — derselbe Baustein wie die
   Programm-Stufe (Programm, Exit-Code, Bericht), also im selben Strang; eine
   siebte Rolle steht mit `BL-358` schon zur Frage.
6. *Abnahmekriterium.* Nach A.11: eine Kaskade im Feld, deren lokale
   Stufe der Loop startet und quittiert; kein Handgriff an `.ralph-state`;
   `--ledger-pruefen` still; die Abnahmetests nach dem Bau unverändert;
   `kit-test.sh` und `kit-test.ps1` grün. *Feld H:* nicht erreicht. Jede
   lokale Baukette startet dort der Mensch, und die Kette setzt
   `.ralph-state` selbst; `--ledger-pruefen` meldet für die Kaskaden 3 bis 23
   neunzehn Warnungen über die fehlende ralph-Zeile. Neu dazu die Frage, in
   welchem Feld die Abnahmekaskade läuft, seit `Feld H` abgeschlossen ist.
   **Entschieden:** das Kriterium wie oben; die Abnahmekaskade läuft einmal
   in `Feld H`, das dafür wieder geöffnet wird — Werkbank, Modell und Karte
   stehen dort bereit. **Gelaufen am 2026-12-06** nach Welle S2, als
   Kaskade 44 in `Feld H` (`BL-43` der Werkbank, zwei Stufen): Der Loop des
   Kits startete und quittierte beide lokalen Stufen im ersten Versuch und
   zählte `.ralph-state` selbst weiter; Harry und Marv sweepten lokal ohne
   Befund, und den Stand setzte das Kit. Frank lief erst im Nachlauf, an
   einem offen benannten Köder des Architekten (Entscheid des Owners), mit
   Dreisatz und Gegenprobe. Die Abnahmetests blieben unverändert.
   `--ledger-pruefen` meldet zu Kaskade 44 nichts; die neunzehn Warnungen
   von oben bleiben, weil sich ein lokaler Bau ohne Rohlog nicht mit der
   Kennung `lokal` nachtragen lässt (`BL-380`). Nach dem Entscheid des Owners
   gilt das Kriterium für die Abnahmekaskade damit als erfüllt. Offen sind
   Axel im echten Lauf und `kit-test.ps1` (Punkt in
   [`windows-nachweis.md`](windows-nachweis.md)). Ergebnis und Belege stehen
   in der [Übergabe](uebergabe-skizze-h.md) unter „Die Abnahmekaskaden“.
7. *Windows.* Das Kit hat zwei Bahnen; `Feld H` lief ab dem 2026-11-17 nur
   unter Linux. Der Käfig, in dem der lokale Berater laufen kann, braucht
   bubblewrap und Wayland; der Owner hat ihn am 2026-12-03 optional gemacht,
   gewählt wird je Lauf. **Entschieden:** Die Weiche kommt wie jede
   Kit-Änderung auf beide Bahnen, das Programm ist Python und bahnfrei. Vor dem Bau läuft
   die Suite der Werkbank einmal unter Windows; der Käfig bleibt Linux und
   optional. **Stand 2026-12-06:** Unter Linux ist die Suite grün — 2473
   passed, 12 skipped in 55 s (Python 3.13.5, Stand `237c5f7`); die zwölf
   sind die Windows-Fälle. Unter Windows ist sie am selben Tag grün, nach
   einem Fix in den Tests des Käfigs (`Feld H` `2445a71`; Entscheid des
   Owners: vor dem Bau): 2471 passed, 14 skipped in 122 s (Python 3.12.10,
   Windows 11). Die zwölf Windows-Fälle laufen dort und sind grün.
   Übersprungen sind elf Fälle des Käfigs, die sein Linux-System brauchen
   („Käfig nur unter Linux (…)"), und drei mit „Symlink nicht anlegbar"
   (Entwicklermodus aus). Der erste Lauf war rot, mit zwölf Fällen des
   Käfigs und keinem von `bau`; Befund und Beleg stehen in
   [`windows-nachweis.md`](windows-nachweis.md).
8. *Reihenfolge im Kit.* Am 2026-12-03 warten 19 Meldungen ohne Triage
   (`test_bl267` ist ihretwegen rot; acht stammen aus `Feld H`), die
   ungebauten Wellen der Übergaben zu `BL-328` bis `BL-357` und `BL-358`.
   Die Übergaben fassen dieselben Stellen an wie dieser Strang: `kosten.py`,
   die Startprüfung, den CLI-Aufruf (`BL-337`) und die Buchung beim
   Scharfschalten (`BL-356`). Erst nach ihrer Welle C ist `kit-test.ps1`
   unter Windows wieder ein Signal, und Frage 6 verlangt es grün.
   **Entschieden:** erst die Triage, dann die Übergaben, dann dieser Strang; `BL-358` danach,
   damit die neue Rolle die Wahl des Wegs von Anfang an hat. **Triagiert am
   selben Tag:** `BL-359` bis `BL-376`. Vierzehn davon gehören vor diesen
   Strang, weil sie eine seiner Stellen oder die Zeilen einer Welle davor
   anfassen; `BL-364` gehört in ihn, zum Schritt „Prüfrollen lokal" (Frage 4).
   Die Zuordnung stand in der Übergabe zu `BL-359` bis `BL-376`; seit
   2026-12-05 sind alle vierzehn gebaut und die Übergabe gelöscht.

**Offen aus `Feld H`** sind neun kleinere Punkte, keiner hält den Bau auf.
Drei betreffen das Kit: Franks Testschreiber (Frage 4), Modellserver auf
Rechnern im eigenen Netz (vom Owner erlaubt) und die Bindung der Werkbank an
einen einzigen lokalen Server (ein zweiter ist zurückgestellt). Die übrigen
sechs gehören zur Werkbank und ziehen mit ihr um.

**Gebaut, Stand 2026-12-07:** Welle S1, die Programm-Stufe im Bau — `BL-352`
(im Archiv), `BL-354` Ebene 1, `BL-247` Punkt 4. Welle S2, die Prüfrollen
lokal über dieselbe Naht — Harry, Marv, Frank und Axel bei
`TEAM_WEG_<ROLLE>=lokal` über ihr Programm (`BL-354`, `BL-364` zum Teil); was
der Vertrag gegen die Werkbank festzog, steht in der
[Übergabe](uebergabe-skizze-h.md). Am selben Tag lief die Abnahmekaskade
nach S2 in `Feld H` (Frage 6); sie fand fünf Fehler im Kit, `BL-377` bis
`BL-381`. Am selben Tag Welle S3, der Zuruf (Ebene 3): `--lokal`,
`--openrouter` oder `--entfernt` an jedem Einstieg setzt den Weg für einen
Lauf, die Automatiken reichen ihn an jede Rolle weiter, und Startprüfung,
Kopfzeilen und `team-status` nennen den Weg mit seiner Herkunft (Zuruf,
Umgebung, Konfiguration). „Entfernt“ heißt im local kit der eigene Weg
`openrouter`; lokal bestellt und über OpenRouter gelaufen hält mit 47 an.
Mitgebaut sind `BL-377`, `BL-380` und `BL-381` (im Archiv). Am 2026-12-07 Welle
S4, der Architekt im Loop: ein Einstieg `architekt` mit `plan`,
`aushaertung` und `abschluss` über dieselbe Naht, der Weg
`TEAM_WEG_ARCHITEKT` mit `entfernt` als Vorgabe (Claude in der Sitzung des
Menschen). Die Programme committen nicht; das Kit prüft am Arbeitsbaum die
Zone je Verb, und jeder Lauf bucht sich sofort unter Kaskade N. Das
Planformat des local kit — je Stufe ein `bauauftrag`-Zaun, dazu ein
`fokus`-Zaun — ist Regel in Vorlage und Briefing, und die
Scharfschalt-Sequenz nennt bei `lokal` die Befehle des Architekten.
Mitgebaut ist `BL-379` (im Archiv). Ebenfalls am 2026-12-07,
nach den Entscheiden vor S5: Python 3.11 als Mindeststand des ganzen Kits, dann
Welle S5a — die Werkbank zieht ein, zuerst ihr Bau samt Modellzugang. Sie liegt
unter `geteilt/werkbank/`, kommt mit `install --lokal` nach `team/werkbank/`,
nimmt die Ordner aus der Konfiguration und liest keinen Weg; `./ralph.sh
--lokal` baut damit eine Stufe. Danach Welle S5b: die Prüfrollen der Werkbank,
ebenso mit den Pfaden aus der Konfiguration; für sie fällt die Prüfung fester
Pfade weg. Dann Welle S5c: der Architekt der Werkbank —
`aushaertung` schreibt die Sequenz des Kits, `abschluss` läuft mit dem
Schalter über OpenRouter. Zuletzt Welle S5d: die Werkzeuge rund ums Modell
samt Messstand; die Daten der Maschine liegen unter `~/.werkbank/`, nie im
Repo, und die Fenster-Messung bleibt in `Feld H` (`BL-383`). Damit ist S5
gebaut. Danach Welle S6: der Rückkanal als Pflicht — Startprüfung und
`team-status` nennen eine geänderte Kit-Datei mit dem Weg über `kit-melden`,
der Closeout verlangt die Zeile „Kit-Meldungen dieser Kaskade“, und ein Update
nennt die Tests, die an einer ersetzten Datei hängen (`BL-378`).

**Neu entschieden am 2026-12-06 (Owner) — das local kit, ganz lokal.** Nach
S1, wörtlich: „Das lokale Teamkit soll 100% lokal laufen." — „Es soll alles
lokal laufen wie in dem Entwicklungsprojekt zuletzt abgeschlossen wurde" —
„Ein Ausfeilen des lokalen Teils soll ja hier auch noch stattfinden, bis wir
eine passende Lösung gefunden haben, ganz auf Cloud zu verzichten und wie
vorgesehen nur noch OpenRouter als Rückfall nehmen in Ausnahmefällen." —
„Außerdem habe ich bereits mindestens 1 interessantes Feldprojekt im Kopf,
welches die Weiterentwicklung erheblich vorantreiben sollte, sofern alles
hierhin wie bisher ordentlich zurückgespielt werden wird, was wir auf alle
Fälle über Compliance sicherstellen müssen."

Ziel ist damit der Stand von `Feld H` am Ende, im Kit: Plan, Aushärtung, Bau,
Harry, Marv, Frank, Axel und Abschluss laufen lokal über die Verben der
Werkbank, das Gespräch führt der Berater. Ausgefeilt wird hier, bis die Cloud
ganz entfällt; bis dahin liest Claude gegen. Entfernt heißt nur OpenRouter,
nur auf Zuruf, nie ein stiller Rückfall. Ein neues Feld beginnt erst, wenn
der Rückkanal als Pflicht steht. Überholt sind Frage 2 (erst nur der Bau),
Frage 4 (die Prüfrollen erst nach dessen Abnahme) und der Satz zum Architekten
unter „Was es heute gibt“; Frage 3 gilt in der Form, die Verben der Rollen
ziehen aber vor dem neuen Feld ins Kit. Den neuen Bauplan (S2 die Prüfrollen,
S3 der Zuruf, S4 der Architekt im Loop, S5 die Werkbank ins Kit, S6 der
Rückkanal, S7 der Berater) trägt [`uebergabe-skizze-h.md`](uebergabe-skizze-h.md).

Dazu der Owner am selben Tag: „Übrigens gibt es auch ein Qwen 38 Modell mit 262k Fenster in Aussicht.“ Und: „Das 262k ist auf einer anderen Maschine, dazu später mehr, wir programmieren erstmal gegen diese hier.“
Programmiert wird also gegen die Linux-Maschine mit der Karte von 16 GB (72K,
44K-Turbo, 128K für den Berater); die andere Maschine kommt später.

**Vor S3 entschieden am 2026-12-06 (Owner, wie empfohlen).** Zwei Fragen
blockierten den Zuruf (Ebene 3). Gewählt hat der Owner, wörtlich:
„openrouter eigener Wert (Recommended)“ und „377, 380, 381 in S3
(Recommended)“. Damit heißt „entfernt“ im local kit: ein eigener Weg
`openrouter` — dasselbe Programm über OpenRouter, der Betrag unter `api`.
`entfernt` bleibt die Agenten-CLI und läuft im local kit nur auf
ausdrücklichen Zuruf, nie als Rückfall; nach einem lokalen Fehlschlag (Exit
47) nennt das Kit `--openrouter` als Ausweg. Die Regel dazwischen gilt für
den neuen Wert wie für die anderen: Kein Weg wechselt von selbst. Mit S3
gebaut werden die drei Funde der Abnahmekaskade, die dieselben Stellen
anfassen — `BL-377` (Startprüfung), `BL-380` (`kosten.py`), `BL-381`
(`team-status`); `BL-379` folgt mit S4, `BL-378` mit S6.

**Vor S4 entschieden am 2026-12-07 (Owner, wie empfohlen).** Drei Fragen
blockierten den Architekten im Loop. Gewählt hat der Owner, wörtlich: „Ein
Einstieg architekt (Recommended)“, „Lauf bucht sich selbst (Recommended)“ und
„Mit S5 streichen (Recommended)“. Damit kommen `plan`, `aushaertung` und
`abschluss` als Verben eines Einstiegs `architekt` ins Kit, mit dem Weg
`TEAM_WEG_ARCHITEKT` (`entfernt` ist Claude in der Sitzung des Menschen, dazu
`lokal` und `openrouter`) und je Verb einem Befehl (`TEAM_PROGRAMM_PLAN`,
`TEAM_PROGRAMM_AUSHAERTUNG`, `TEAM_PROGRAMM_ABSCHLUSS`); die Programme
committen nicht, gegengelesen und committet wird wie in `Feld H`. Jeden
Programmlauf bucht der Einstieg selbst unter Kaskade N (Architektenzeile,
`auth` `lokal`, 0 USD, Sekunden und Token). Die Startprüfung fragt nur nach
der Sitzung von Claude und zählt dafür jede Architektenzeile der Kaskade N mit
einem Transkript, das nach dem Plan-Commit endet, gleich aus welchem Ordner;
eine Sitzung, die unter einer anderen Kaskade steht, schlägt sie nie zum
Buchen vor (`BL-379`). Die Forderung der Werkbank nach dem Plan-Ordner in
`TEAM_PLAN_ORDNER_BESTAND` fällt mit S5, wenn die Werkbank ins Kit zieht; bis
dahin trägt man ihn in `Feld H` von Hand ein.

**Vor S5 entschieden am 2026-12-07 (Owner).** Drei Fragen blockierten den
Umzug der Werkbank. Gewählt hat der Owner, wörtlich: „geteilt/werkbank/, nur
--lokal (Recommended)“, „Ganzes Kit auf 3.11“ und „werkbank.toml ohne [wege]
(Recommended)“. Damit liegt die Werkbank im Kit unter `geteilt/werkbank/` und
kommt nur mit `install --lokal` in ein Projekt; ihre Tests laufen im Kit
immer. Anders als empfohlen verlangt das ganze Kit Python 3.11, nicht nur das
local kit — die Werkbank braucht `tomllib`. Ihre Einstellungen (Modelle,
Server, OpenRouter-Modell, Schwellen) bleiben in `werkbank.toml`; die Tabelle
`[wege]` fällt, den Weg gibt nur das Kit, und `[consultant] mitschnitt` fällt
wie in `Feld H` vorgesehen.

**Vor S5c entschieden am 2026-12-07 (Owner, wie empfohlen).** Zwei Fragen
blockierten den Architekten der Werkbank im Kit. Gewählt hat der Owner,
wörtlich: „Die Sequenz des Kits (Recommended)“ und „Ja, wie plan
(Recommended)“. Damit schreibt `aushaertung` als Startsequenz die
Scharfschalt-Sequenz des Kits statt der Bau-Kette aus `Feld H`, und
`abschluss --lokal` läuft mit dem Schalter `WERKBANK_OPENROUTER` über
OpenRouter wie `plan` und `aushaertung` — der offene Punkt aus S4.

**Vor S5d entschieden am 2026-12-07 (Owner, wie empfohlen).** Zwei Fragen
blockierten die Werkzeuge rund ums Modell. Auf die erste fragte der Owner
zurück, wörtlich: „Erkläre mir mal die genauen Konsequenzen jeweils.“ Nach der
Erklärung wählte er, wörtlich: „Verstanden, deine Empfehlung.“ Die zweite kam
beim Lesen der Skripte auf; gewählt hat er, wörtlich: „Bleibt in Feld H
(Recommended)“. Damit ziehen alle Werkzeuge ins Kit — `ausschau`, `notiz`,
`interview`, `textmass`, `durchsicht`, `stresstest`, `benchmark` — samt
Messstand und den Ergebnissen aus K5, mit denen `benchmark` arbeitet. Die
Datensätze der Benchmarks lädt ein Lader je Maschine nach `~/.werkbank/`, nie
ins Kit-Repo. Die Fenster-Messung bleibt in `Feld H`: Sie braucht das
Python-Paket von LM Studio, läuft nur unter Windows und nur mit einem festen
Modell; ein Backlog-Eintrag hält die Messung über REST für jede Karte fest.

**Vor S6 entschieden am 2026-12-07 (Owner, wie empfohlen).** Zwei Fragen
blockierten den Rückkanal als Pflicht. Gewählt hat der Owner, wörtlich:
„Warnen, Closeout-Pflicht (Recommended)“ und „Betroffene Tests nennen
(Recommended)“. Damit nennen Startprüfung und `team-status` jede geänderte
Kit-Datei mit dem Weg über `kit-melden`, ohne anzuhalten, und der Closeout
verlangt im Abschluss-Doc die Zeile „Kit-Meldungen dieser Kaskade“. Ein
Update, das eine lokal geänderte Kit-Datei ersetzt, nennt die Tests des
Projekts, die ihr Modul nennen (`BL-378`).

**Vor S7 entschieden am 2026-12-07 (Owner).** Zwei Fragen blockierten den
Berater. Gewählt hat der Owner, wörtlich: „Ohne Käfig“ und „Nach dem Bau, an
K44 (Recommended)“. Damit kommen `consultant` mit dem Vermittler und die zwei
Stützen ohne Modell (`abschluss_fakten`, `stand`) ins Kit; anders als
empfohlen bleibt der Käfig in `Feld H`. Die Probe folgt nach dem Bau: Der
Berater schreibt in Cline mit dem lokalen Modell den Closeout von K44 neu, in
einer Wegwerf-Kopie von `Feld H`; der Owner führt das Gespräch, Claude liest
gegen.

**S7a gebaut, vor S7b entschieden am 2026-12-07 (Owner, wie empfohlen).**
Der Berater liegt mit dem Vermittler im Kit, ohne Käfig. Für sein Briefing in
Cline wählte der Owner, wörtlich: „Kit-Fassung nach Feld H (Recommended)“ —
eine eigene Fassung des Kits nach `.clinerules/consultant.md` aus `Feld H`,
mit den Pfaden des Kits und den Stützen als `werkbank.py stand` und
`werkbank.py fakten`; `install --lokal` legt sie, wenn sie fehlt.

**S7b gebaut am 2026-12-07.** Die Stützen des Beraters ohne Modell liegen im
Kit: `werkbank.py fakten` nach der Stütze aus `Feld H`, mit den Pfaden und
Logs des Kits; `werkbank.py stand` neu nach dem Ablauf des Kits. Das Briefing
für Cline legt `install --lokal` nach `.clinerules/consultant.md`. Ohne Modell
an K44 gefahren; die Probe mit dem lokalen Modell folgt.

**Probe an K44 gefahren am 2026-12-07.** Der Owner führte das Gespräch in Cline
mit dem lokalen Modell, in einer Wegwerf-Kopie von `Feld H` mit Werkbank und
Briefing des Kits; Claude las gegen. Der Ablauf besteht: `stand`, je Antwort
`fakten`, die Antwort und ein Commit, fünf Antworten in vier Minuten, nur im
Ordner des Projekts; `abschluss --lokal` schrieb das Doc, „Für Menschen“ vom
Modell. Keine Zahl ist erfunden. Der Inhalt hat zwei Lücken gegen die Belege:
Antwort 1 übergeht den zweiten Satz der Zeile Auftrag, Antwort 3 die Herkunft
eines Funds (ein gelegter Köder), und „Für Menschen“ erbt die zweite. Im ersten
Versuch war Cline im falschen Ordner offen; der Berater suchte K44 selbst und
schloss es in `Feld H` ab. Es folgt S7c: `fakten` nennt jeden Satz der Zeile
Auftrag und den Angreifer eines Funds auf eigener Zeile, der Vermittler hält
an, wenn Cline nicht im Projekt offen ist; danach die Probe noch einmal.

**S7c gebaut am 2026-12-07.** Die Nachbesserung aus der Probe liegt im Kit:
Der Vermittler weist ab, wenn Cline in einem anderen Ordner offen ist;
`fakten` nennt jeden Satz der Zeile Auftrag als Punkt und den Angreifer eines
Funds auf eigener Zeile; das Briefing sagt dasselbe und hält den Berater im
Ordner des Projekts. Es folgt die zweite Probe an K44, in einer frischen
Kopie.

**Zweite Probe an K44 gefahren, vor S7d entschieden am 2026-12-07 (Owner, wie
empfohlen).** Der Berater besteht: beide Sätze der Zeile Auftrag beurteilt, den
Köder genannt, keine Zahl erfunden, nur im Ordner des Projekts, das Doc nach
dem Neustart selbst committet. In „Für Menschen“, das in `abschluss --lokal`
das Modell schreibt, stand eine falsche Zahl (20,5 statt 27,5 Sekunden); die
Prüfung dort kennt nur die Form. Gewählt hat der Owner, wörtlich: „Zahlen
prüfen (Recommended)“ — `abschluss` prüft jede Zahl in „Für Menschen“ gegen die
Antworten 1 bis 5, Runden erlaubt, Zahlen über zwölf in Ziffern; passt eine
nicht, folgt ein neuer Versuch mit dem Fehler, nach drei bleibt der Abschnitt
offen. Danach ein kurzer Lauf von `abschluss --lokal` zur Probe.

**S7d gebaut am 2026-12-07.** `abschluss` prüft jede Zahl in „Für Menschen“
gegen die Antworten 1 bis 5, im Lauf des Modells wie in Antwort 6 des
Beraters; die Vorgabe für das Modell verlangt Zahlen über zwölf in Ziffern.
Es folgt der kurze Lauf von `abschluss --lokal` an K44.

**Probe an K44 bestanden am 2026-12-07; S7 ist fertig.** Im kurzen Lauf von
`abschluss --lokal` schrieb das Modell „Für Menschen“ im ersten Versuch, in
Form und jede Zahl aus den Antworten; der Berater bestand schon in der zweiten
Probe. Damit ist der Strang von Skizze H gebaut, S1 bis S7. Es folgt die
zweite Abnahmekaskade, das neue Feld des Owners, ganz lokal; danach im
Standard-Kit die Abnahme als Phase (`BL-340` Teil B), der ausdrückliche
Rückfall vom Abo auf die API (Frage 1), `gemischt` und `BL-358`.

**`Feld J` angelegt, vor S8 entschieden am 2026-12-08 (Owner).** Das neue Feld
für die zweite Abnahmekaskade ist angelegt, ganz lokal: ein Setup-Assistent für
Debian im Terminal. Zur Sprache wählte der Owner, wörtlich: „Shellscript“
(empfohlen war Python), zu den Tests „Bash + pytest (Recommended)“. Beim
Anlegen zeigte sich, dass die Werkbank als Sprache des Produkts nur Python
kennt (`BL-385`). Auf die Korrektur wählte der Owner, wörtlich: „Bash, erst
Kit-Wellen“ — Welle S8 lehrt die Werkbank Bash, bevor `Feld J` plant: S8a der
Stack und der Bau, S8b Planer und Aushärtung, S8c die Prüfrollen. Dazu kam der
Auftrag, wörtlich: „Außerdem noch alles für Windows vorbereiten, Werkbank soll
dort pwsh lernen, ins Backlog damit.“ (`BL-387`, nach S8). Repo privat und der
Mitschnitt des Beraters wie empfohlen. Bauplan und Rezept stehen in der
[Übergabe](uebergabe-skizze-h.md).

**Erstes Gespräch in `Feld J`, Auftrag des Owners an das Kit am 2026-12-08.**
Mit dem Berater entstand der Auftrag von Kaskade 1, nur der Systemstand. Zuvor
hatte der Berater alle drei Fähigkeiten in einen Auftrag geschrieben. Der Owner
korrigierte, wörtlich: „Korrektur, das war ein Missverständnis. K1 baut nur
Systemstand, Beratung und Setup werden jeweils eigene Kaskaden. Das lokale
Teamkit muss lernen, Projektschritte möglichst granular zu gestalten. SRP
Prinzip. An den Teamkitverwalter, das so festhalten und künftig einplanen!
Alles andere zugestimmt.“ Festgehalten in `BL-388`, eingeplant als Welle S7e,
vor S8: eine Verantwortung je Kaskade, jede weitere als Skizze in die Roadmap
des Projekts. Mit ihr kommen die Lehren aus dem Gegenlesen des Mitschnitts
(`BL-389`). S7e ist am selben Tag gebaut (`622fd8b`); beim Lesen für S8a kam
`BL-390` dazu (`bau` weist den Stack der eigenen Vorlage ab), S8a hat ihn
behoben (`3f8b695`): Die Werkbank kennt den Stack `bash` und prüft `.sh` mit
`bash -n`. Das Update von `Feld J` auf S7e brachte `BL-391` und `BL-392`;
Welle S7f hat beide am selben Tag behoben (`62210ea`). Danach S8b: `plan`, `aushaertung` und
`funktion:` in `bau` für Bash (`9b1079f`, `1d037d7`); es fehlen die
Prüfrollen (S8c). Am Abend war S8 fertig (`51238ba`, `18fe213`): Die
Werkbank baut, plant und prüft Bash. Danach legte der Owner die Reihenfolge
der Sprachen im lokalen Kit fest: PowerShell, ein Frontend in plain HTML,
CSS und JS, Dart/Flutter für Android-Apps, den Rest nicht — jede neue
Sprache erst nach einer Probe mit dem lokalen Modell (`BL-394` bis `BL-396`). Dazu
Welle S9 (`BL-397`, entschieden 2026-12-08): Wissen je Sprache als kurze Karten
für Berater und Planer, eigene Spickzettel auf Deutsch, Python und Bash
zuerst — damit, wörtlich, „Mindestens eine gute bis sehr gute
Programmierqualität“ gewährleistet ist, gleich welches Modell schreibt.

**S9a gebaut, vor S9c entschieden am 2026-12-09 (Owner, wie empfohlen).** Die
Werkbank bringt Wissen je Sprache mit (`24019aa`): je Sprache ein Ordner mit
Index und Karten, `werkbank.py wissen` für den Berater und bis zu drei
passende Karten in der Anfrage nach der Vorlage für den Planer; dazu zehn
Karten für Bash. Für S9c, die Mindestqualität im Bau, fehlten `shellcheck` und
`ruff`. Der Owner wählte, wörtlich: „Ja, mit apt (Recommended)“ und „Ja, mit
pipx (Recommended)“, und meldete: „shellcheck und ruff sind installiert“. Es
folgen S9b, die Karten für Python, und S9c.

**S9b gebaut am 2026-12-09.** Zehn Karten für Python (`30a9972`); `plan` gibt
damit auch in einem Python-Projekt die passenden Karten mit. Alle Beispiele
beider Sprachen bestehen `shellcheck` und `ruff`. Es folgt S9c, die
Mindestqualität im Bau.

**S9c gebaut am 2026-12-09; Welle S9 ist fertig.** Vor den Abnahmetests prüft
`bau` jede geänderte Datei mit `shellcheck` (Bash) oder `ruff` (Python), mit
festen Regeln der Werkbank (`e354dcd`). Es zählt nur, was eine Änderung neu
hineinbringt; ohne Werkzeug baut `bau` wie bisher, und das Log sagt es.
`BL-397` ist abgetragen. Es folgt die zweite Abnahmekaskade in `Feld J`: das
Update, das Gespräch mit dem Berater und der erste Lauf von `architekt plan`
in Bash.

**Der erste Plan in Bash, nach ihm entschieden am 2026-12-09 (Owner, wie
empfohlen).** In `Feld J` lief `architekt plan` lokal mit Exit 0, sechs Stufen
mit ihren Karten. Gegengelesen ließ er sich nicht bauen: Die Vorgabe des
apt-Befehls steckt in einer Zeichenkette (`apt` endet mit Exit 100), und ab
Stufe 4 sind 7 von 24 Abnahmetests rot, weil die Selbstprüfung je Stufe nur
deren eigenen Test fährt und die Tests in Bash den Startblock mitlaufen
lassen (`BL-399` bis `BL-402`). Der Owner wählte, wörtlich: „Kit verbessern,
neu planen (Recommended)“ — Welle S10, dann `plan` noch einmal.

**S10 gebaut am 2026-12-09.** Ein Skript in Bash lässt sich jetzt Funktion für
Funktion testen, weil der Startblock im Wächter steht; der Testschreiber
bekommt Karten; `plan` weist eine Variable als Befehl ab und fährt in der
Selbstprüfung auch die Tests der früheren Stufen (`1994ab8`, `1453d2d`).
`BL-399` bis `BL-402` sind abgetragen. Es folgt `plan` in `Feld J` noch
einmal.

**Der zweite Plan in Bash, nach ihm entschieden am 2026-12-09 (Owner, wie
empfohlen).** In `Feld J` lief `architekt plan` noch einmal lokal mit Exit 0.
Die Selbstprüfung über die früheren Tests griff zweimal; alle 32
Abnahmetests sind gegen die zusammengesetzten Skripte grün, `shellcheck` ist
sauber. Gegengelesen lesen aber fünf Tests die echte Maschine — sie ersetzen
die Quelle unter einem Namen, den der Testschreiber aus einer Karte abschrieb
—, und die Zeile zum Kopieren trägt ein Label (`BL-403` bis `BL-407`). Der
Owner wählte wieder, wörtlich: „Kit verbessern, neu planen (Recommended)“ —
Welle S11, dann `plan` noch einmal.

**S11 gebaut am 2026-12-09.** Der Selbsttest verträgt ein Ledger mit 0 USD
(`5bcf634`). Der Testschreiber sieht im Plan die Skripte der früheren Stufen,
und die Selbstprüfung in Bash weist einen Test ab, der eine Quelle nicht oder
unter falschem Namen ersetzt (`be26f20`). Die Karten tragen das Präfix des
Projekts, und die Karte zum Titel einer Stufe kommt zuerst (`fa3e013`).
`BL-403` bis `BL-406` sind abgetragen. Offen ist noch `BL-407`, der Kopf
eines Bash-Skripts. `Feld J` steht auf dem neuen Stand; es folgt `plan` noch
einmal.

**Der dritte Plan in Bash, nach ihm entschieden am 2026-12-09 (Owner, wie
empfohlen).** Der Lauf brach an Stufe 4 ab: Der Test einer Stufe, die nur eine
Funktion hinzufügt, startete das ganze Skript als Prozess und brach, als Stufe 4
den Ablauf verdrahtete (`BL-408`). Das Präfix des Projekts stimmte. Dabei
zeigte sich, dass die Karten `sudo` voraussetzen, der Nutzer aber root mit `su`
bekommt (`BL-409`). Der Owner wählte „Kit verbessern (S12), morgen planen
(Recommended)“ und schärfte den Auftrag: die Zeile zum Kopieren mit `su -c`, die
Versionen als Nummer.

**S12 gebaut am 2026-12-09.** Den Ablauf als Prozess prüft nur noch der Test der
Stufe, die den Startblock anlegt oder ändert; wer einen Test neu schreibt,
erfährt, warum der alte rot war (`be952c3`). `BL-408` ist abgetragen. Am 2026-12-10
folgen das Update von `Feld J` und `plan` noch einmal.

**Der vierte Plan in Bash, nach ihm entschieden am 2026-12-10 (Owner, wie
empfohlen).** Der Lauf brach wieder an Stufe 4 ab. Ein neues Skript bringt
immer einen Startblock mit; der Test von Stufe 1 prüfte diesen Platzhalter als
Prozess, und Stufe 4 verdrahtete ihn neu. Beide Runden schrieben Stufe 4 neu
statt den Test (`BL-410`). Dazu führte Stufe 2 apt mit `eval` aus einer
Zeichenkette aus (`BL-411`), und gegen Stufe 6 rief derselbe Test das echte apt
(`BL-412`, offen). Der Owner wählte „Kit verbessern (S13), heute neu planen
(Recommended)“.

**S13 gebaut am 2026-12-10.** Den Platzhalter-Startblock eines neuen Skripts
prüft der Test seiner Stufe nur über Funktionen, und der Testschreiber erfährt
es vorab; einen Grund, den das Programm selbst erkennt, urteilt keine Runde.
`plan` weist `eval` und `bash -c` mit einer Variable ab (`d51021e`). `BL-410` und
`BL-411` sind abgetragen. Es folgen das Update von `Feld J` und `plan` noch
einmal.

**Der fünfte Plan in Bash, nach ihm entschieden am 2026-12-10 (Owner, wie
empfohlen).** Schnitt und alle sechs Vorlagen kamen in Form und folgen den Regeln
aus S13. Der Fokus nicht: Das Modell schrieb jede Naht als `status.sh.<funktion>`,
das Kit verlangt `status.<funktion>` (`BL-413`). Dazu legte eine Stufe eine
Funktion `start` an, wie der Startblock im Schnitt heißt (`BL-414`, offen). Der
Owner wählte „Kit verbessern (S14), heute neu planen (Recommended)“.

**S14 gebaut am 2026-12-10.** Der Fokus schreibt eine Naht, die das Skript mit
seiner Endung nennt, ohne Endung in den Plan (`3d1ede2`). `BL-413` ist abgetragen.
Es folgen das Update von `Feld J` und `plan` noch einmal.

**Der sechste Plan in Bash, nach ihm entschieden am 2026-12-10 (Owner, wie
empfohlen).** Der erste Plan, der durchlief und grün ist: sechs Stufen, je ein
Test, keine Runde, und `status` zeigt auf der Maschine Version, Updates,
Werkzeuge und die Zeile mit `su -c`. Ein Test startet aber ein Skript ohne
Attrappe (`BL-415`), eine Stufe überschreibt `BASH_VERSION` (`BL-416`), und die
Namen tragen Tippfehler. Der Owner wählte „Plan behalten, aushärten
(Recommended)“; Namen und den Test richtet eine spätere Kaskade.

**Der Bau von Kaskade 1, entschieden am 2026-12-10 (Owner, wie empfohlen).**
Auf Wunsch des Owners startete Claude den Bau. Die sechs Stufen standen in
einer Minute, Harry und Marv fanden 7 Funde, Frank behob 4; drei gingen an den
Owner, der HM-2 als „überholt“ und HM-5 und HM-7 als „erledigt (durch HM-4)“
schloss. Kaskade 1 von `Feld J` ist abgeschlossen, ganz lokal, 0 USD: `status`
zeigt Version, Updates, Werkzeuge und die Zeile mit `su -c`. Die Fix-Phase
zeigte drei Lücken (`BL-417` bis `BL-419`).

**Nach Kaskade 1, entschieden am 2026-12-11 (Owner).** Der Owner ließ `Feld J`
löschen, ohne Kopie, und fängt von vorn an: Er richtet das nächste Projekt nach
einem Howto von Hand ein und arbeitet dort nur mit Cline. Vorher kommt Welle
S15: `install --lokal` legt keine `CLAUDE.md` mehr an, die im local kit niemand
liest, sondern eine kurze `AGENTS.md` (`BL-420`); sein Entscheid: „Keine
CLAUDE.md, Projekt in AGENTS.md“.

**S15 gebaut am 2026-12-11** (`71ae9ff`). `install --lokal` legt `AGENTS.md`
statt `CLAUDE.md` an, und das Howto für die Einrichtung von Hand steht in
`doku/howto-lokal-mit-cline.md`. `BL-420` ist abgetragen; offen ist die
Schlussmeldung von `install --lokal`, die noch die Schritte für Claude Code
nennt (`BL-421`).

**Strom je lokalem Lauf (2026-12-11):** Beim Einrichten nach dem Howto
fragte der Owner: „Mir fällt gerade ein, wie wird lokal abgerechnet? kWh?
Wenn ja, Grundlage?“ Lokal bucht das Kit kein Geld (`auth` `lokal`, Sekunden
und Token, S1); Strom misst nur der Benchmark, mit dem Preis aus
`werkbank.toml`. Sein Entscheid: „Verstanden. Notieren.“ Dazu: „Die Kosten
pro kWh sollen pro lokalem Projekt bestimmt werden, Standard sind 35 Cent.“
(`BL-422`, gebaut mit Welle S91).

**S15b gebaut am 2026-12-11** (`6544368`, `7e05a48`). Der Selbsttest des
Installers brach in einer Installation mit `--lokal` beim Sammeln ab: Ein
Test des Kits verlangte die `CLAUDE.md` (`BL-423`). Er überspringt sie dort
jetzt sichtbar, und der Selbsttest des Kits fährt die Tests des Kits auch in
der Installation mit `--lokal`, sichtbar über den Mitschnitt. Das Howto
nennt den Prüfbefehl mit dem Ordner der Tests (`BL-424`, teilweise).

**S16 gebaut am 2026-12-11** (`1288ef2`, `8bfc1fe`, `38b118e`). Beim ersten
Plan im nächsten Projekt zeigte der Bildschirm minutenlang nur `[sperre]
erhalten`. Jetzt meldet die Werkbank jeden Schritt als Zeile mit Uhrzeit und
Stufe (INFO, WARNING, ERROR), dazu Anfrage, Lebenszeichen und Ende jeder
Antwort des Modells (`BL-425`).

**Der Berater im Kreis (2026-12-12):** Bei der Arbeit mit dem Berater fragte
der Owner: „Besteht die Möglichkeit in Cline während einer Sitzung für den
Consultant selbst nach OpenRouter selbständig auszuweichen wenn gewisse
Bedingungen erfüllt sind? Z.B. ständiges im Kreis drehen etc ?“ Cline hält
bei einem Kreis an, wechselt aber nie das Modell; der Berater des Kits
wechselt nur mit Neustart und einem Wert in Cline von Hand. Auf die
Empfehlung (die Regel bleibt, der Vermittler erkennt den Kreis und meldet
ihn, gewechselt wird auf Zuruf): „Ja, qwen3.8 27b mit 262k Context reicht
nicht zum Rückfall?“ Zum Ziel des Wechsels entschied er: „Wir bleiben
erstmal bei qwen 1M.“ (`BL-426`, offen).

**S17 gebaut am 2026-12-12** (`7c4e0af`). Beim Bau der ersten Kaskade im
nächsten Projekt lehnte `bau` die erste Stufe ab, weil ein leerer Bestand
nur bei python als grün galt. Jetzt gilt das für jeden Stack, dessen Tests
pytest fährt (`BL-428`). Das Howto hat seit demselben Tag Tipps zur Laufzeit
(`BL-427`, `0cd22dc`).

**S18 gebaut am 2026-12-12** (`f6b99e5`). Stufe 6 der ersten Kaskade im
nächsten Projekt sollte den Startblock verdrahten; das Modell hatte die
Funktionen in den Stufen davor hinter ihn gehängt, und `bau` nannte jede
richtige Lösung eine Änderung außerhalb. Jetzt bleibt der Startblock in Bash
am Ende, und eine Stufe darf ihn dorthin schieben (`BL-429`). Dabei fiel
auf, dass der Berater mit vollem Verlauf leere Antworten bekommt, weil das
Modell bis an die Grenze denkt, die Cline ihm lässt (`BL-430`, offen).

**S19 gebaut am 2026-12-12** (`ed9daa2`). Nach dem Update lief der Berater im
nächsten Projekt fast drei Stunden: Ohne Denkstufe dachte das Modell je
Schritt bis 19000 Token, einmal bis zur leeren Antwort, und es suchte eine
Ursache, die das Update schon behoben hatte. Jetzt setzt der Vermittler eine
Denkstufe und meldet je Antwort, was das Modell tat (`BL-430`), er meldet ein
Schreiben in den Produktivcode (`BL-431`), ein Cache von Python hält die
Sequenz nicht mehr an (`BL-432`), und `stand` sagt, wenn nach einem Halt ein
Update kam (`BL-433`). Offen: OpenCode als Alternative zu Cline (`BL-435`);
ein zweiter Agent auf CPU und RAM (`BL-434`) ist seit dem 2026-12-29 verworfen.

**S20 gebaut am 2026-12-12** (`5b52826`). Im Loop danach fanden Harry und Marv
denselben Fehler dreimal; Franks Fix zum ersten behob alle drei, aber Axel
suchte ein Doppel nur in Python, und zwei Funde gingen an den Menschen. Jetzt
erkennt Axel ein Doppel auch in einem Projekt in Bash (`BL-436`).

**S21 gebaut am 2026-12-12** (`118f62b`). Beim Update auf S20 riet die
Schlussmeldung des Installers, einen Cache von Python zu committen; jetzt
nennt sie ihn nur noch als „nie committen“ (`BL-437`).

**S22 gebaut am 2026-12-13** (`fe1e6f5`). Im Abschluss der ersten Kaskade
im nächsten Projekt meldete `fakten` zu zwei Funden, ihr Test fehle; er lag
unter `plans/frank/` und war grün, und der Berater plante eine Kaskade für
zwei behobene Fehler. Jetzt nennt `fakten` Franks Test, sein Urteil und die
Akte (`BL-438`), und eine belegte Sperre nennt den Berater (`BL-439`). Die
Denkstufe aus S19 wirkte: 11 statt 165 Minuten im Modell.

**S23 gebaut am 2026-12-13** (`75278fe`). Der Owner verlor den Überblick;
das Howto beginnt jetzt mit einer Übersicht (`BL-440`), und der Berater
antwortet gegliedert, ab einer Schwelle zweimal: kurz und ausführlich
(`BL-441`).

**S24 gebaut am 2026-12-13** (`60b448a`). „Proper guidance“: Was nur ein
großes Modell sähe, beweist das Kit jetzt selbst und legt es dem Berater
hin; ein Doppel geht nicht mehr an den Menschen, und er antwortet nur noch
mit „ja“ oder A, B, C (`BL-442`). `--lokal` nimmt den Cache von Python aus
Git (`BL-443`).

**S25 gebaut am 2026-12-13** (`7e3bb0d`). Ein Auftrag mit neuer Testdatei
hält `plan` vor dem Modell an (`BL-444`), und einen Plan aus einem roten
Lauf nennt `stand` beim Namen, mit `werkbank.py verwerfen` (`BL-445`).

**S26 gebaut am 2026-12-13** (`5e7707d`). Läuft der Berater nicht, hält
Cline die Nachricht an und nennt den Befehl, der ihn startet; der Hook
startet selbst nichts, das Terminal bleibt, wie es ist (`BL-446`).

**S27 gebaut am 2026-12-13** (`0b65aa4`). Was Kaskade 2 im Feld unnötig
stolpern ließ: Eine Stufe ohne Neues fällt schon im Plan auf (`BL-448`),
und `stand` führt nach einer Ablehnung, beim Ledger und bei der Domäne
(`BL-447`, `BL-449`, `BL-450`).

**S28 gebaut am 2026-12-13** (`dc815fa`). Läuft der Berater nicht, tippt
der Hook den Befehl in das Terminal des Projekts in tmux, wie der Mensch
es von Hand täte; Ausgabe und Strg+C bleiben dort (`BL-451`).

**S29 gebaut am 2026-12-13** (`9e7eeb8`). Was Kaskade 3 zeigte: Ein alter
Test, den eine Stufe mit Absicht ändert, fällt schon im Plan auf und wird
angepasst, wenn der Auftrag ihn nennt (`BL-453`); `verwerfen` räumt einen
committeten Plan, solange nichts gebaut ist (`BL-452`); der Berater gibt
die Sequenz wörtlich weiter (`BL-454`).

**S30 gebaut am 2026-12-13** (`c270ac3`). Die Werkbank lässt sich je
Rechner einstellen: Hoster (LM Studio oder vLLM), Adresse, Schlüssel und
Modell samt Fenster, mit `werkbank.py einstellen`, jederzeit (`BL-455`).

**S31 gebaut am 2026-12-13** (`0185a43`). Eine Naht des Fokus mit dem Ordner
davor steht ohne ihn da, statt `plan` scheitern zu lassen (`BL-456`).

**S32 gebaut am 2026-12-14** (`5a4f4bb`). Eine Kaskade füllt meist 3 bis 5
Stufen, eine Verantwortung bleibt die Regel (`BL-457`); ein Fehler des Plans
ist kein Fund (`BL-458`); das Buchen der Kosten committet den Ledger mit
(`BL-459`).

**S33 gebaut am 2026-12-14** (`a978dc5`). Die Sequenz fährt der Mensch mit einem
Befehl, den `stand` nennt (`BL-460`); Plan und Aushärtung laufen in einer
Zeile (`BL-461`).

**S34 gebaut am 2026-12-14** (`bc56438`). Ist eine Kaskade schon gebucht, nennt
`stand` im Schritt 4 nur noch den Commit (`BL-462`).

**Gewünscht am 2026-12-14, nicht jetzt:** Der Berater startet die Läufe auf
Freigabe selbst im Terminal des Projekts und fährt die Kaskade durch, mit
Haltepunkt oder ganz ohne (`BL-463`, im Backlog mit den Worten des Owners und
einem Entwurf). Der Owner arbeitet erst mit Kaskade 5 und vielleicht 6 so weiter.

**S35 gebaut am 2026-12-14** (`ad75e2d`). Nach dem Bau der Werkbank läuft die
volle Suite (`BL-464`); das Briefing des Beraters nach Kaskade 5 (`BL-465` bis
`BL-467`).

**Gewünscht am 2026-12-14:** Karten für Deutsch im Projekt, in denen ein lokales
Modell Rechtschreibung, Grammatik und Ton nachschlägt, wie heute in den Karten
für Bash und Python das Programmieren (`BL-468`, im Backlog mit den Worten des
Owners und einem Entwurf). Vor einem Bau eine Probe mit dem lokalen Modell.

**S36 gebaut am 2026-12-15** (`6539017`). Nach einem Strg+C im Bau fährt derselbe
Befehl der Sequenz weiter (`BL-469`); `stand` nennt liegengebliebene Dateien
und lässt eskalierte Funde gegen die Entscheide lesen, ein zweiter Abschluss
steht im Protokoll, und das Briefing sagt, wie der Berater die Tests einer
geänderten Ausgabe findet (`BL-470` bis `BL-473`).

**S37 gebaut am 2026-12-15** (`f595cfd`), auf das Wort des Owners, während
Kaskade 6 lief: „K6 läuft jetzt gerade, du darfst nun das Feature mit der
Automatik entwickeln.“ Der Berater fährt auf Freigabe (`BL-463`): Er fragt vor
jedem Lauf mit A (die Kaskade durch), B (ein Lauf) oder C (der Mensch fährt),
und sein Vermittler fährt die Zeile aus `stand` im selben Terminal wie von
Hand; die nächste Anfrage des Beraters wartet bis zum Ende des Laufs und trägt
dann Exit, Verlauf und den nächsten Schritt.

**S38 gebaut am 2026-12-15** (`5e79624`), nach der Analyse der Kaskade, die der Owner
abbrach: `plan` nennt die Ursache, wenn Tests nur nach anderen Tests rot sind
(`BL-475`), eine Stufe, die entfiel, steht im Plan (`BL-474`), und `stand` nennt
eine Lücke in den Nummern (`BL-476`) und die Entscheide neben eskalierten
Funden (`BL-477`). Davor die Nachbesserung von S37: Die Freigabe liest den
Rahmen `<user_input>` von Cline.

**S39 gebaut am 2026-12-15** (`de187cf`): Die Frage zum Selbst-Fahren steht als
Liste, fett, je Antwort eine Zeile (`BL-478`), auf den Wunsch des Owners: „"Soll ich den Befehl fahren" das kann man auch ansehnlicher formatieren!“

**S40 gebaut am 2026-12-15** (`de187cf`): Der Fahrer sagt, was ein Exit heißt, und
fährt denselben Befehl nach einem Halt erst nach einer neuen Antwort (`BL-479`),
auf die Frage des Owners: „Wird auf die jeweiligen Exit Codes entsprechend reagiert vom fahrer?“

**S41 gebaut am 2026-12-16** (`9741a28`), nach zwei Halten in Kaskade 7: `plan`
passt Tests an, die ins Projekt schreiben, wenn der Auftrag sie nennt (`BL-480`), und
`werkbank.py fahren` nimmt eine mitgegebene Zeile hin (`BL-481`).

**S42 gebaut am 2026-12-16** (`b6e0b44`), nach dem Abschluss von Kaskade 7: Ein
bewiesen behobener Fund geht auf die Frage des Menschen auf überholt, und Franks Test
wird Regressionstest (`BL-483`, `BL-486`); am Ende fragt der Berater mit A, B, C
(`BL-485`); „ueberholt“ zählt wie „überholt“ (`BL-484`), und die belegte Sperre
nennt dem Berater `fahren` (`BL-482`).

**S43 gebaut am 2026-12-16** (`0072e43`), auf einen Wunsch des Owners nach
Kaskade 7: Nach jeder Kaskade, die den Produktivcode geändert hat, probiert der
Mensch aus, was gebaut ist, bevor die nächste beginnt (`BL-487`), mit A (passt),
B (etwas stimmt nicht) oder C (später).

**S44 gebaut am 2026-12-16** (`ad72b64`), nach dem Anfang von Kaskade 8: Meldet
`plan`, eine Stufe bringe nichts Neues, prüft der Berater zuerst, ob das Verhalten
schon steht (`BL-488`); eine Vermutung ohne roten Test prüft er, bevor ein
Auftrag auf ihr aufbaut (`BL-489`); `verwerfen` nimmt einen hinfälligen Auftrag
zurück (`BL-490`).

**S45 gebaut am 2026-12-16** (`9d5385c`), nach dem Update auf S43 und S44: Den
Befehl zum Ausprobieren fährt der Berater selbst (`BL-491`); eine zurückgenommene
Kaskade behält ihre Nummer, und keine wird umbenannt (`BL-492`); nach einem
Neustart liest er zuerst den Stand (`BL-493`). Entscheid des Owners: „A“.

**S46 gebaut am 2026-12-16** (`9c0f98a`), nach der ersten Handabnahme: Vor der
Frage zum Selbst-Fahren sagt der Berater, was jetzt kommt (`BL-494`); einen
Auftrag, den `plan` ablehnen würde, lässt `stand` vorher richten (`BL-495`).

**Ideen des Owners für die nächsten Felder des local kit** (2026-12-16), wörtlich:
„Ideen für weitere Feldprojekte: Reversi Game in HTML/CSS/JS; Datenbank für die
Simulation einer aktuellen Fußballliga von Spieltag 1 bis Ende, sqlite3 engine,
python3 für die Steuerung und Abfragen; Einfache Todoliste mit Speicher- und
Ladefunktion in Dart und Flutter mit Android Emulator“. Eingeordnet: Python mit
sqlite3 trägt das Kit heute. HTML/CSS/JS braucht Node.js auf der Maschine, die
Probe (`BL-394`) und die Welle `BL-395`; Dart/Flutter die Probe und `BL-396`,
dazu Android-SDK und Emulator, der Emulator ohne die Karte des Modells. Offen
ist die Frage an den Owner, ob HTML/CSS/JS vor PowerShell kommt, das die
Werkbank auf der Windows-Maschine lernt (`BL-387`). **Entschieden am selben
Abend (Owner), wörtlich:** „PowerShell ganz hinten dran, Windows Maschine.“
Die Reihenfolge der Sprachen ist damit: Python, Bash, HTML/CSS/JS, Dart/Flutter,
zuletzt PowerShell auf der Windows-Maschine.

**S47 gebaut am 2026-12-17** (`63cbc69`), nach fünf Läufen von `plan` ohne
Plan: `plan` prüft die alten Tests aller Stufen gleich nach dem Entwurf, mit
einer Runde je Stufe (`BL-496`); Halte sagen, woran (`BL-497`, `BL-498`);
die Karte „Fallen“ nennt `&` im Ersatz (`BL-499`); als geändert gilt ein
alter Test nur, wenn der Auftrag genau das verlangt (`BL-500`).

**S48 gebaut am 2026-12-17** (`a46c011`), nach dem Bau einer Kaskade: Den
Hinweis nach einem Lauf trägt jede Anfrage bis zur nächsten Eingabe
(`BL-501`); die Tests des T.E.A.M. sehen überall, was git kennt, auch im
Bau und in der vollen Suite (`BL-502`); „Bestand rot“ nennt vorn, was rot
ist (`BL-503`); die Handabnahme ruft das Programm, und das Kit prüft die
Schritte (`BL-504`); die Karte für Tests zeigt eine Attrappe mit einer
Zeile je Aufruf (`BL-505`).

**S49 gebaut am 2026-12-17** (`55da62d`), auf Wunsch des Owners: Vor jeder
Antwort des Beraters stehen Datum und Uhrzeit; das Modell sieht sie nicht
(`BL-506`).

**S50 gebaut am 2026-12-18** (`30db936`), nach der Handabnahme einer
Kaskade: Startet der Berater neu, sagt ihm das Kit, wie LM Studio bis eben
war (`BL-507`); LM Studio steuert nur das Kit (`BL-508`); was der Mensch von
seinem Lauf berichtet, ist die Tatsache (`BL-509`); die Antwort der
Handabnahme ist alles, was er danach schreibt (`BL-510`); die Prüfung der
Schritte erkennt ein Skript, das nicht startet (`BL-511`); pytest fährt der
Berater nur über `werkbank.py suite` (`BL-512`).

**S51 gebaut am 2026-12-18** (`030d53c`), nach dem Lauf danach: Nach 30
Minuten ohne Anfrage endet der Berater selbst, wie mit Strg+C (`BL-514`),
und lädt LM Studio nach, gilt die Frist des Kits (`BL-513`); was ein Auftrag
wegfallen lässt, verlangt der Wortlaut-Abgleich nicht (`BL-515`);
`kit-melden` findet Teile des Projektnamens (`BL-516`), und eine Meldung
pusht nur der Maintainer (`BL-517`).

**S52 gebaut am 2026-12-19** (`02642c1`), nach der Handabnahme danach: Wie
LM Studio vor dem Start war, sagt jede Anfrage bis zum nächsten Lauf
(`BL-518`); nach einem Update fährt der Berater den Lauf neu wie jeden
(`BL-519`); eine Verdichtung durch Cline macht aus einer alten Antwort keine
neue (`BL-520`).

**S53 gebaut am 2026-12-19** (`c167b9e`), nach der nächsten Handabnahme: Der
Berater stellt eine Frage je Nachricht (`BL-521`); ein Versuch, während LM
Studio aus war, wird keine Kaskade, der Berater fragt (`BL-522`); das Kit
merkt sich, von wann bis wann LM Studio aus war (`BL-523`).

**Das zweite Feld des local kit abgeschlossen am 2026-12-19**, auf das Wort
des Owners: „Das Feldprojekt vollständig abschließen, keine weitere Aktion
mehr dort erforderlich, danach ein nächstes Projekt aus der Todoliste für
das local teamkit vorschlagen.“ Vorgeschlagen aus seinen Ideen: A, die
Fußballliga in Python mit sqlite3 (empfohlen, trägt das Kit heute); B,
Reversi (erst Node.js, `BL-394`, `BL-395`); C, die Todo-App (erst
Android-SDK und Emulator, `BL-394`, `BL-396`).

Der Owner wählte am selben Tag, wörtlich: „A, und ich möchte wieder selbst
installieren.“ Das nächste Feld des local kit ist damit die Fußballliga in
Python mit sqlite3; er installiert es selbst nach dem Howto.

**Modell des local kit, entschieden am 2026-12-20:** Für die rund 80 GB der
Maschine (16 GB Karte, 64 GB Arbeitsspeicher) prüfte Claude MiniMax M4
(keine freien Gewichte, viel zu groß), Qwen3.8-Flash-Next, Qwen4-35B-A3B und
gpt-oss-120b; ein sicherer Gewinn gegenüber dem 27B war nicht dabei. Der
Owner wählte „C“: Das Kit bleibt beim 27B.

**S54 gebaut am 2026-12-20** (`82e31d7`), bei der Installation des nächsten
Feldes: Die Suite der Werkbank zeigt beim Installieren ihren Fortschritt,
und der Wächter für stumme Läufe sieht auch sie (`BL-524`).

**S55 gebaut am 2026-12-20** (`744e3d3`), auf Wunsch des Owners: Das local
kit installiert unter Linux nur die bash-Bahn, der Installer nennt am Ende
die Bahnen (`BL-525`), und ein Update stellt sie um: nur bash, nur pwsh oder
beide (`BL-526`); die Anleitung erklärt die Fragen des Installers mit
Beispielen (`BL-527`), für Linux und Windows (`BL-528`).

**S56 gebaut am 2026-12-20** (`9933f3d`), auf Wunsch des Owners: „Das ist mir
viel zu verbos. Kann das meiste davon nicht automatisch erledigt werden?“ Mit
`--lokal` fragt der Installer nur Zweck, Sprache, Technik und Auslieferung,
stellt alle sechs Rollen auf `lokal` (`BL-529`) und committet die Einrichtung
selbst; am Ende nennt er nur den Befehl für den Berater (`BL-531`, `BL-421`).
Die Anleitung erklärt die vier Fragen mit Beispielen, auch die Auslieferung
(`BL-530`), und wie man ein Projekt löscht, um von vorn anzufangen
(`BL-532`). Beim Zweck steht auf Wunsch des Owners ein gewöhnliches Beispiel
(`BL-533`). Sein Wort dazu: „Und sehr wichtig ist mir dass weiterhin das cloud
team nicht verändert wird!“ Ohne `--lokal` bleibt das Interview, wie es war;
ein Test prüft es.

**S57 gebaut am 2026-12-20** (`268f56b`), auf Wunsch des Owners: „Warum liegt in
der werkbank/wissen Ordner noch keine Wissensdateien über sqlite? Das ist doch
jetzt zum ersten mal gefragt. Kannst du das bitte nachrüsten.“ und „Außerdem
auch noch REST Anbindungen, höchstwahrscheinlich über Pythoncode realisiert.“
Das Wissen für Python hat drei Karten mehr: sqlite (`BL-534`), eine
REST-Schnittstelle anbieten und einen REST-Dienst abfragen (`BL-535`), alle nur
mit der Standardbibliothek; ein Test fährt ihre Beispiele.

**S58 gebaut am 2026-12-20** (`61ae384`), auf die Frage des Owners: „Ich habe mal eine Frage, ist es dem lokalen teamkit möglich nach jeder Kaskade ein Fluss- oder ähnliches Diagramm anzulegen und immer weiter auszubauen und dieses dann nach Abschluss zu präsentieren?“
Seine Wahl: „A es geht mir genau darum, eher den technischen Teil, die Specs können in einem weiteren Diagramm gerne abgebildet werden, oder beides kombiniert.“ Nach jeder Kaskade schreibt die Werkbank ein Diagramm aus
dem Code, den Aufbau und die Kaskaden, und die Handabnahme legt es vor
(`BL-536`). Dazu wünschte er: „Ins backlog für das cloud teamkit muss dann noch eine erweiterte Version davon, sowohl für neue als auch für bestandsprojekte, automatisch per teamkit update.“ Das steht offen im Backlog (`BL-537`),
ebenso der Aufbau für Bash (`BL-538`, mit Welle S76 abgetragen), seine Frage „Ich denke gerade das lokale teamkit kann doch aufgrund des sehr kleinen Kontextes auch davon profitieren, oder?“ (`BL-539`) und
der Berater ohne tmux (`BL-540`): „Problem behoben, lag daran dass tmux nicht lief, sollte aber nicht so sein.“

**S59 gebaut am 2026-12-20** (`2d681c6`), auf die Wahl des Owners „2A“ zu
`BL-540`: Der Berater zieht von selbst in tmux, im selben Terminal, merkt sich
sein Terminal, und Cline startet ihn nur dort neu.

**S60 gebaut am 2026-12-20** (`fd828f1`), aus dem Feld: „Zwischeninfo aus dem Felde: Das Modell hat in einer einzigen Pythondatei den main Einstiegspunkt vergessen...“ Ein neuer Einstieg
ohne Startblock scheitert jetzt im Bau, eine Stufe darf ihn nachtragen
(`BL-541`), und `plan` nimmt eine Naht, die das Modell wie ein Paket schreibt
(`BL-542`, aus einer Meldung des Felds). Offen als nächste Welle: die Karte des
Programms für das Modell (`BL-539`), auf die Wahl des Owners „1A“.

**S61 gebaut am 2026-12-20** (`01f5cc8`), auf das Wort des Owners: „Es ist eine Analyse erforderlich, das kit arbeitet nicht gut.“
Eine Analyse von Kaskade 1 und 2 im nächsten Feld fand fünf Ursachen; behoben
sind sie in `BL-541` (Nachtrag) und `BL-543` bis `BL-547`: der Startblock in
plan und Bau, `# noqa` als Befund, die Warnung in der Handabnahme, die Zeiten
ohne LM Studio nur bei einem Programm mit Modell und `src` wie ein Paket.

**S62 gebaut am 2026-12-20** (`0a9207e`), auf das Wort des Owners nach dem Update: „Jetzt startet cline den consultant nicht mehr“.
Der Hook von S59 tippte nur in das Terminal, das sich der Berater gemerkt hatte, und nach dem Update
gab es keins. Kennt Cline sein Terminal nicht oder hängt es an keinem Bildschirm mehr, gilt jetzt
das einzige Terminal mit tmux im Projekt als seins; bei zweien rät es nicht (`BL-548`).

**S63 gebaut am 2026-12-21** (`21ae00a`), auf das Wort des Owners nach Kaskade 3: „das Diagramm könnte besser formatiert sein und am Ende unten reißt der Text unerwartet ab mit ...“.
Die Kaskaden stehen im Diagramm in einer Linie, jeder Text ganz (`BL-549`). Die Analyse fand
mehr: Drei Vermutungen von Harry und Marv waren echte Fehler; ihre Tests luden das Programm nicht,
und das Kit ließ empfehlen, sie nicht weiter zu verfolgen. Ein Test des Modells setzt den Pfad
jetzt selbst (`BL-550`), und eine ungeprüfte Vermutung probiert der Berater aus (`BL-551`).
Als Nächstes, Prio 1, auf das Wort des Owners: „Info: Das lokale teamkit scheint noch keine
spontanen Frankfixes zu kennen, das muss als nächstes Feature rein, Prio 1.“ (`BL-552`).

**S64 gebaut am 2026-12-21** (`ffc1589`), auf dieses Wort des Owners und sein „Also das Feature einbauen meine ich“.
Ein Fehler, den der Mensch meldet oder den eine Vermutung zeigt, kommt mit seinem Satz in
`plans/frankfix.md`; `werkbank.py frankfix` legt den Fund mit rotem Test an und lässt Frank ihn
beheben, ohne Kaskade. Zwischen zwei Kaskaden nennt `stand` den Frank-Fix als nächsten Lauf und die
Vermutungen, die noch keiner geprüft hat (`BL-552`). Auf die Frage, ob der Frank-Fix genau wie die Fix-Phase
des Kits mit Claude Code arbeiten soll (A so lassen, B angleichen), der Owner: „A“.

**S65 gebaut am 2026-12-21** (`181df22`), nach dem ersten Frank-Fix im Feld, auf die Worte des Owners: „Ist das Diagramm jetzt zu 100% wie von mir erwartet befüllt und formatiert? Bzw wird es das?“, „Die Antwort muss schon Frankfix spezifisch sein und nicht einfach generisch "Kaskade"“ und „Und doppelten Fund kannst du auch gleich fixen“.
Jeder Frank-Fix steht als Kasten im Diagramm, das nach dem Fix neu entsteht (`BL-553`); die Frage
vor dem Lauf spricht vom Frank-Fix (`BL-554`); ein Fehler, der doppelt in der Datei steht, läuft
nur einmal (`BL-555`).

**S66 gebaut am 2026-12-21** (`a2fa0b0`), auf das Wort des Owners nach dem ersten Frank-Fix: „Analyse bitte und entsprechend handeln, anpassen.“
Der Commit je Fehler sagt, wie er ausging (`BL-556`); die Karte für Tests sagt, dass `main` nur
Texte bekommt (`BL-557`). Dazu notiert, nicht jetzt: das local kit auf einem Laptop mit 8 GB und nur
Windows (`BL-558`).

**S67 gebaut am 2026-12-21**, auf das Wort des Owners nach der Handabnahme von Kaskade 4: „Wenn du fertig bist mit deinem aktuellen Lauf darfst du das Feldprojekt erneut analysieren.“
Fragt ein Programm einen Dienst im Netz ab, steht seine echte Antwort im Auftrag, sonst hält `plan`
an (`BL-560`); eine Vermutung, die sich nicht zeigt, vermerkt der Berater selbst (`BL-561`);
`--verwerfen` geht über die Kommandozeile (`BL-562`). Dazu notiert: ein Diagramm des Kits selbst,
je Weg eine Datei (`BL-559`).

**Als Nächstes, Prio 1** (Owner, 2026-12-21): „Suchmaschine und REST API Dokus finden und nutzen hat als nächstes Prio 1, und zwar beides.“
Eine Suchmaschine für den Berater (`BL-563`) und die Doku eines Dienstes finden und nutzen, mit einer
Kontrolle der Namen nach `plan` (`BL-564`), als Welle S68. Offen ist, woher die Treffer kommen.

**S68 gebaut am 2026-12-21**, mit dem Entscheid des Owners zur Quelle: „B, DuckDuckGo, bei Unzufriedenheit im Feldtest weichen wir auf A aus, so notieren.“
Der Berater sucht mit `werkbank.py suche` (`BL-563`, offen der Feldtest) und liest die
Beispielantworten einer Doku mit `werkbank.py doku` (`BL-564`, Teil 1). Als Nächstes die Kontrolle
der Namen nach `plan` (`BL-564`, Teil 2, Welle S69).

**S69 gebaut am 2026-12-22**, auf das Wort des Owners nach Kaskade 5: „Analyse und Aktion bitte, ungefragt bis zum update.“
`plan` zählt einen zitierten Text, der bleibt, wie er ist, als da (`BL-565`); jeder neue Test wird
neu geschrieben, wenn seine Attrappe Felder erfindet, und Harry und Marv sehen die echte Antwort
(`BL-566`, damit `BL-564` ganz). Offen: ein Frank-Fix, der falsche Tests einer Kaskade anpassen darf
(`BL-567`, Entscheid des Owners).

**S70 gebaut am 2026-12-22**, auf den Entscheid des Owners zu `BL-567`: „A“.
Ein Frank-Fix passt auf Freigabe des Menschen einen alten Test an, den Axel als Ursache nennt; das Kit
prüft je Versuch, dass sich darin nur ändert, was der Fix rot macht (`BL-567`).

**Notiert am 2026-12-22**, auf das Wort des Owners: „Sobald wir mit cline zufrieden sind, planen wir opencode mit ein, ins backlog damit.“
OpenCode als Alternative zu Cline (`BL-435`) kommt in den Plan, sobald der Owner mit Cline zufrieden
ist; bis dahin bleibt Cline der Weg.

**S71 gebaut am 2026-12-22**, auf das Wort des Owners nach Kaskade 6: „K5 ist durch, bitte analysieren und handeln.“ (gemeint war K6)
Harry und Marv sehen je Punkt die offenen Funde mit der Stelle im Code und melden sie nicht noch einmal (`BL-568`);
die Belege des Closeouts nennen je Stufe die Fälle des Abnahmetests (`BL-569`). Offen: die leeren Antworten des Modells
(`BL-570`, beobachten).

**S72 gebaut am 2026-12-22**, auf die Notiz des Owners in Kaskade 7: „… das reicht wenn ich einmal A wähle für JA.“
Die Freigabe A gilt nach einem Halt weiter, bis derselbe Befehl dreimal hintereinander anhielt (`BL-571`);
`plan` kennt Platzhalter in {…} wie in <…>, auch im Code der Vorlagen (`BL-572`).

**Notiert am 2026-12-22**, auf das Wort des Owners: „Die Erkenntnisse werden ins teamkit zurückgespielt und das projekt entfernt, gleiches gilt für das […] projekt.“
Das zweite und das dritte Feld des local kit sind abgeschlossen und entfernt; was ihre letzte Analyse zeigte, steht im Backlog (`BL-573`).
Als Nächstes das Frontend in HTML, CSS und JS (`BL-395`), auf die Frage des Owners: „Ich denke als nächstes kommt das Frontend lastige dran oder was meinst du?“

**S73 gebaut am 2026-12-22**, auf das Wort des Owners: „Du darfst jetzt anfangen und der PC bleibt an.“
Harry und Marv sehen im Diff die geänderten Funktionen; ein Fund, der eine Änderung meldet, die es nicht gab, wird
eine Vermutung statt eines Frank-Fixes (`BL-573`). Als Nächstes die Probe für das Frontend (`BL-394`, `BL-395`).

**S74 gebaut am 2026-12-22**: die Probe einer neuen Sprache (`BL-394`, `werkbank.py probe`). Die erste, für HTML, CSS und JS:
zehn von zehn Aufgaben im ersten Versuch, zusammen 125 s. Damit folgt die Welle für das Frontend (`BL-395`).

**S75 gebaut am 2026-12-23**, auf das Wort des Owners: „Ich gehe jetzt schlafen und erwarte dass hier ohne Unterbrechung bis zum Ende weitergearbeitet wird.“
Das local kit trägt das Frontend in HTML, CSS und JavaScript (`BL-395`): der Stack `js`, die Brücke zu Node für die Tests,
Plan, Bau und alle Prüfrollen, neun Karten und eine eigene Mindestqualität. Als Nächstes ein Projekt im Feld damit; welches,
entscheidet der Owner.

**Notiert am 2026-12-23**, auf das Wort des Owners: „Ok, A.“ (A: Reversi als nächstes Projekt, er installiert es selbst und
antwortet auf Frage 2 mit `js`.) Das nächste Feld des local kit ist damit eine Seite im Browser: Reversi in HTML, CSS und
JavaScript. Die Probe lief schon (S74); den Installer mit `js` fuhr Claude vorher einmal so, wie der Owner ihn fährt: grün.

**S76 gebaut am 2026-12-23**, auf das Wort des Owners nach Kaskade 1 im ersten Projekt in JavaScript: „… vor allen Dingen ausrüsten für alle unterstützten Sprachen und Frameworks.“
Der Frank-Fix findet eine Notiz auch so, wie `fakten` sie nennt (`BL-574`); was über die Brücke zu Node hochkommt, zählt als Fehler des
Codes, nicht des Tests (`BL-575`); das Diagramm zeigt den Aufbau für Bash, JavaScript mit Seite und Stil, Dart und Flutter (`BL-538`).
Nachweis grün; das Update im Feld ist eingespielt.

**S77 gebaut am 2026-12-23**, auf das Wort des Owners nach Kaskade 2 im ersten Projekt in JavaScript: „Habe jetzt den Consultant beendet, bitte analysieren und handeln.“
Die Brücke zu Node trägt NaN, Infinity und undefined; was sie nicht tragen kann, liegt am Test (`BL-576`, `BL-577`). Nennt Axel den
Reproducer eines Funds selbst als Ursache, sagt das Kit den Weg, und der Beweis eines Doppels nimmt die Brücke von heute (`BL-578`).
Nach einem Halt sieht der Berater die Meldung aus dem Terminal (`BL-579`). In der Handabnahme darf der Mensch einfügen, was er
sieht, Text oder Bild (`BL-580`): „… es wäre daher auch nützlich einfach meine Sicht der Dinge zu pasten ob Bild oder Text.“
Ein Diagramm ohne Neues behält sein Grün (`BL-581`).
Nachweis grün; das Update im Feld ist eingespielt.

**PHP als weitere Sprache, eingeplant am 2026-12-23**, auf das Wort des Owners nach Kaskade 3 im ersten Projekt in JavaScript: „… vorher noch in den Backlog PHP als weitere Sprache einplanen.“
**Eingeordnet am selben Abend (Owner), wörtlich:** „PHP vor Dart Flutter, also im nächsten Projekt.“
Die Reihenfolge der Sprachen ist damit: Python, Bash, HTML/CSS/JS, PHP, Dart/Flutter, zuletzt PowerShell auf der Windows-Maschine
(`BL-582`). PHP kommt im nächsten Projekt; vorher kommt die Probe mit dem lokalen Modell.

**S78 gebaut am 2026-12-23**, auf das Wort des Owners nach Kaskade 3 und 4 im ersten Projekt in JavaScript: „PHP vor Dart Flutter, also im nächsten Projekt. Du darfst jetzt […] analysieren.“
Ohne Seite probiert der Mensch in der Handabnahme die Module in Node aus (`BL-583`). Ein Strich in der Zeile funktion
heißt keine Funktion (`BL-584`), und `wissen` kennt javascript (`BL-585`). Offen, warum ein Test neu geschrieben wird (`BL-586`).
Nachweis grün; das Update im Feld ist eingespielt.

**Nach S78, am 2026-12-23**, während Kaskade 5 im ersten Projekt in JavaScript, der Owner: „Läuft, mir ist aufgefallen dass nicht organisiert wird im source Ordner: […] Das sollte spätestens beim nächsten Update passieren.“
Das Kit legt bisher jede Datei direkt in `src/`. Welle S79 bringt Ordner nach Aufgabe (`src/logik/`,
`src/oberflaeche/`, `src/stil/`) und ordnet ein bestehendes Projekt beim Update einmal um (`BL-587`).

**S79 gebaut am 2026-12-24**, auf das Wort des Owners während Kaskade 5 (oben) und nach ihrer Analyse: Neue Dateien
in JavaScript liegen in Ordnern nach Aufgabe, und `werkbank.py ordnen` sortiert ein bestehendes Projekt einmal um,
zwischen zwei Kaskaden (`BL-587`). Berater, Plan, Marv und Testschreiber prüfen Spielstände so, wie das Programm sie
erzeugt (`BL-588`): Im ersten Projekt in JavaScript zeigte die Seite das Passen im echten Spiel nie, und die Tests
merkten es nicht. Nachweis grün; das Update im Feld ist eingespielt.

**S80 gebaut am 2026-12-24**, auf das Wort des Owners: „Du darfst updaten und nach Abschluss das PHP Training machen.“
Die Probe für PHP liegt bereit: zehn Aufgaben, geprüft mit `php -l` und Prüfskripten in PHP (`BL-582`). Ihr Lauf
mit dem lokalen Modell nach dem Update: zehn von zehn gelöst, acht im ersten Versuch; die Sprache trägt.

**S81 gebaut am 2026-12-24**, auf das Wort des Owners nach Kaskade 6 im ersten Projekt in JavaScript: „Es gab Probleme mit K6, bitte analysieren und handeln.“
Vier Läufe von plan hielten in zehn Stunden. `werkbank.py ordnen` ordnet jetzt auch vor dem Plan der nächsten
Kaskade und passt ihren Auftrag an (`BL-589`), der Testschreiber bekommt die Pfade des Projekts (`BL-590`) und
rechnet keine Stellung im Kopf nach (`BL-591`), und `stand` nennt den Grund eines Halts ganz (`BL-592`).
Nachweis grün; das Update im Feld ist eingespielt, `src/` dort in Ordnern.

**S82 gebaut am 2026-12-25**, auf das Wort des Owners nach dem zweiten Anlauf von Kaskade 6 im ersten Projekt in JavaScript: „Der Lauf lief an. Ich habe jetzt abgebrochen, es gab wieder Fehler, bitte analysieren und handeln und selbständig durchziehen bis zum Update, ich bin afk.“
Der Lauf von plan kam in 66 Minuten nicht über Stufe 3 hinaus. `starte` nimmt jetzt den Zustand, mit dem es beginnt,
damit ein Test mitten im Spiel anfängt (`BL-593`); der Testschreiber liest die Module der Stufe (`BL-594`) und die
vorhandenen Tests derselben Funktionen (`BL-599`); ein geänderter import lässt das Modul in der Selbstprüfung weiter
laden (`BL-597`); `stand` sagt nach einem Strg+C, was vorher schiefging (`BL-595`); die Notiz zu einer leeren Antwort
zeigt das Ende des Denkens (`BL-596`), und der Testschreiber denkt höchstens rund vier Minuten (`BL-598`). Die Probe
mit dem Modell in einer Kopie des Feldes: plan für Kaskade 6 grün nach 18 Minuten, jeder Test im ersten Versuch.
Nachweis grün; das Update im Feld ist eingespielt.

**S83 gebaut am 2026-12-25**, auf das Wort des Owners nach Kaskade 6 im ersten Projekt in JavaScript: „Du darfst die letzte Kaskade analysieren und das Projekt dann abschließen, alle noch verbliebenen Erkenntnisse ins Teamkit zurückspielen und dann das Projekt löschen. Wir besprechen dann was als nächstes dran kommt. So ausführen ohne weitere Rückfragen.“
Mit S82 lief Kaskade 6 durch: plan in 17 Minuten ohne leere Antwort, jede Stufe im ersten Versuch, Handabnahme
A. Die Belege des Abschlusses sagen jetzt, was seither zu einer Vermutung entschieden ist und dass ihre
vorgemerkte Nummer nicht der Fund mit derselben Nummer ist (`BL-600`); die Handabnahme verspricht einen seltenen
Zustand nicht nach „ein paar Zügen“ (`BL-601`). Danach ist das erste Projekt in JavaScript abgeschlossen und
gelöscht; als Nächstes steht nach dem Wort des Owners ein Projekt in PHP an (`BL-582`).
Nachweis grün.

**Entschieden am 2026-12-25**, für das nächste Projekt: Seiten, die PHP auf dem Server baut, mit einer Datenbank. Der Owner, wörtlich: „Ja genau aber mit MariaDb statt sqlite.“ Vorher baut das Kit PHP und MariaDB ein (`BL-582`), mit einer Probe gegen MariaDB.

**S84 gebaut am 2026-12-25**: Das Kit lernt PHP mit MariaDB (`BL-582`). Die Teile einer Datei liefert der
Tokenizer von PHP, die Tests rufen den Code über eine Brücke und bekommen je Test eine leere Datenbank auf
einem eigenen Server von MariaDB zum Wegwerfen; Seiten laden sie über den eingebauten Server von PHP. Plan,
Bau, Prüfrollen, Mindestqualität, Karten, Installer und Howto kennen PHP. Die Probe mit drei Aufgaben gegen
MariaDB: drei von drei gelöst.
Nachweis grün.

**S85 am 2026-12-25**: Die README ist vorn halb so lang, auf das Wort des Owners („… vor allem die README.md in der Front nochmals überarbeiten und einkürzen, soweit wie möglich so wenig wie nötig.“). Die Tabelle der Wellen ist weg; eine Welle steht ab jetzt im CHANGELOG und in der Übergabe, nicht mehr als Zeile in der README.

**S86 gebaut am 2026-12-26**: Das Kit legt die Datenbank zum Ausprobieren eines Projekts in PHP selbst an (`BL-602`), auf das Wort des Owners beim Anlegen des ersten Projekts in PHP: „3. Sollte in Zukunft das kit den user automatisch führen“. `werkbank.py datenbank` legt Datenbank, Benutzer und `einstellungen.ini` an; der Installer fährt den Befehl selbst, wenn ein Mensch ihn im Terminal fährt.
Nachweis grün.

**S86b am 2026-12-26**: Root bekommt kein Programm. Die erste Fassung von S86 rief für die Datenbank selbst `sudo mariadb`; der Owner: „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“ Jetzt bereitet `werkbank.py datenbank` alles ohne root vor und zeigt die eine Zeile, die der Mensch selbst als root tippt (`BL-603`). Dabei gefunden: Ein frisches Projekt bekam `/einstellungen.ini` nicht in `.gitignore` (`BL-604`).
Nachweis grün.

**S87 am 2026-12-26**: Was die zweite Kaskade des ersten Projekts in PHP zeigte. `plan` hielt dreimal nach je rund 12 Minuten am Wortlaut-Abgleich, obwohl der Entwurf stimmte: Die Texte standen im HTML einer Seite, das der Abgleich in PHP nicht sah (`BL-605`), und ein Beispiel mit „etwa“ verlangte er Zeichen für Zeichen (`BL-606`). Die Runden fragten die falsche Stufe (`BL-607`), `unberuehrter_code` las die Datei einer Stufe Zeichen für Zeichen (`BL-608`), und der Berater fuhr denselben Plan unverändert ein drittes Mal (`BL-609`). Die Probe vor dem Update fand im Fokus Nähte mit dem Ordner unter `src` davor (`BL-610`) und einen Test ohne `db=`, der über `einstellungen.ini` die Datenbank des Menschen geöffnet hätte (`BL-611`); und das lokale Modell verschrieb einen Namen der Schnittstelle achtmal in Folge, jetzt richtet das Kit ihn selbst (`BL-612`). Der Owner hielt das Projekt an: „Projekt angehalten, bitte analysieren und handeln.“
Nachweis grün.

**S88 am 2026-12-27**: Der Auftrag gilt vor einem Fund. Kaskade 2 des ersten Projekts in PHP lief nach S87 im ersten Anlauf durch; von fünf Funden widersprach einer dem Auftrag, und das Kit riet dem Menschen, dafür einen richtigen Abnahmetest umzuschreiben (`BL-613`). Axel hatte weder den Test noch den Auftrag gesehen (`BL-614`), Harry und Marv nicht, wer ihre Dateien benutzt (`BL-615`), der Berater beschrieb das Verhalten eines zurückgenommenen Fixes (`BL-616`), und `handabnahme` schwieg zu Schritten ohne Codeblock (`BL-617`). Der Owner auf die Frage, ob die Fixes ins Kit sollen: „Ja“.
Nachweis grün.

**S88a am 2026-12-27**: Zwei Test-Datenbanken zur selben Zeit löschten einander Zwischendateien in `/tmp` (`BL-618`). Gefunden beim Update nach S88: ein roter Test, der allein grün war. Dazu nannte die Vorlage der Verbindung in PHP den vollen Pfad des Rechners (`BL-619`), gefunden von Harry in der Probe zu S88.
Nachweis grün.

**S89 am 2026-12-27**: Das Kit versteckt keinen Fehler mehr, die Prüfrollen sind wieder schnell, und das Update dauert rund zwei statt vierzehn Minuten. Nach Kaskade 2 des ersten Projekts in PHP zeigte die Startseite ohne erreichbare Datenbank eine leere Liste, als wären alle Einträge weg; das Kit hatte es wegen eines alten Tests ohne `db=` selbst verlangt (`BL-620`), und nichts hielt so ein `catch` auf (`BL-621`). Mit den Aufrufern in jeder Anfrage dachte Harry doppelt so lang; jetzt stehen sie erst in der Gegenprobe eines Funds (`BL-622`). Der Selbsttest läuft im local kit auf mehrere Prozesse verteilt (`BL-623`). Die Probe mit dem echten Modell zeigte noch etwas: Ein gemeldeter Fehler, der nur „eine Meldung“ verlangt, bekam keinen Test und verschwand aus der Datei; jetzt gehört der genaue Text dazu (`BL-625`). Der Owner auf die Frage danach: „B, ja“.
Nachweis grün.

**Eingeplant am 2026-12-27**, während Welle S89, der Owner: „Ganz am Ende hinter pwsh in den Backlog, ein legacy analyse- und weiterentwicklungsfeldprojekt, ich denke da an eine Website, meine persönliche Website um genau zu sein.“ (`BL-624`). Die Reihenfolge der Felder ist damit: PHP (läuft), Dart/Flutter, PowerShell auf der Windows-Maschine, zuletzt eine bestehende Website mit altem Code.

**S90 am 2026-12-27**: Das Kit probiert selbst aus, was sonst erst der Mensch merkt. Beim Ausprobieren des ersten Projekts in PHP fand der Owner drei Fehler, die keine Prüfrolle gemeldet hatte, darunter zwei Abstürze; Frank behob sie schnell, aber nur für das gemeldete Beispiel. Jetzt ruft das Kit jede Seite selbst auf, mit extremen Eingaben und ohne Datenbank, als erster Schritt von Harry und nach jedem Frank-Fix; je Ursache ein Fund mit einem Test des Kits (`BL-627`). Eine neue Spalte kommt auch in der Datenbank an, die der Mensch schon hat (`BL-626`). Der Berater legt Erledigtes nicht noch einmal vor (`BL-628`) und stellt einen Fehler mit einem Befehl nach statt mit eigenen Skripten (`BL-629`). Unterwegs gefunden: ein Absturz in PHP zählte nicht als roter Test (`BL-630`), an vier Stellen kannte das Kit die Endung `php` nicht (`BL-631`), viele Seiten zugleich stritten um einen Port (`BL-632`), `plan` lehnte die Naht einer Seite ab (`BL-633`) und hielt an, wenn ein alter Test genau das ausschließt, was der Auftrag verlangt (`BL-634`). Der Owner: „Ohne weitere Nachfrage einschließlich update alles abarbeiten, so dass ich dann sofort im Projekt weitermachen kann.“
Nachweis grün.

**S90a am 2026-12-27**: Frank durfte eine Seite in PHP nicht ändern, wenn der Fund dazu eine Funktion nannte (`BL-635`). Gefunden gleich nach dem Update auf S90: In einer Kopie des ersten Projekts in PHP fuhr das lokale Modell schon die nächste Kaskade. Franks erster Versuch war richtig und wurde abgelehnt, Axel nannte denselben Fix, und der wurde wieder abgelehnt; am Ende stand der Fund beim Menschen. Mit der Korrektur behebt Frank ihn im ersten Versuch.
Nachweis grün.

**Eingeplant am 2026-12-27**, während Welle S90a, der Owner: „Randnotiz: Für pwsh im backlog merken wir uns vor einen boolschen algebra aufgabenplaner und -löser mit Lösungswegen (für Azubis Fachinfo) zu bauen.“ (`BL-636`). Die Reihenfolge der Felder ist damit: PHP (läuft), Dart/Flutter, PowerShell auf der Windows-Maschine mit diesem Projekt, zuletzt eine bestehende Website mit altem Code.

**S91 am 2026-12-27**: Was das erste Projekt in PHP am Schluss noch zeigte. Der Owner beendete es nach vier Kaskaden: „Ich mache hier nicht mehr weiter, der Consultant ist angehalten.“ Eine Kaskade beginnt nur noch nach der Frage, ob sie von selbst laufen soll (`BL-637`); ein Fehlalarm kommt nicht mehr durch die Gegenprobe (`BL-638`); das Kit sagt, was der Strom kostet (`BL-422`); die Zeilen für root gehen auch ohne `sudo`, und das Howto führt durch Installieren, Einrichten, Abschalten und Löschen von MariaDB (`BL-639`); eine Zahl gilt in jeder üblichen Schreibweise (`BL-640`); die Daten des Menschen sind vor jeder Kaskade gesichert (`BL-641`), und jeder Auftrag denkt daran, dass er schon welche hat (`BL-642`); dazu drei kleine Lücken (`BL-643`). Danach wird das Projekt samt seiner Datenbank gelöscht, auf Wort des Owners; als Nächstes kommen Dart und Flutter.
Nachweis grün.

**S92 am 2026-12-27**: Das local kit lernt Dart mit Flutter (`BL-396`). Frage 2 des Installers kennt `flutter`; das Kit legt das Gerüst der App an, das Modell plant, baut, prüft und repariert sie wie in den anderen Sprachen, und die Tests bedienen sie, ohne Handy und ohne Fenster. Der Mensch startet sie mit `werkbank.py app` im Browser; bis zu einem virtuellen Handy führt ihn `werkbank.py android` Schritt für Schritt. Vorher die Probe: zehn von zehn Aufgaben in Dart, und mit den Karten des Kits alle vier mit Oberfläche. In der Generalprobe baute das lokale Modell zwei kleine Apps, einen Einkaufszettel und eine Todoliste, und beide liefen im echten Browser ohne Fehler. Sieben der Lücken, die dabei auffielen, trafen auch andere Sprachen (`BL-644`, `BL-646` bis `BL-651`). Android selbst ist auf dieser Maschine nicht gefahren, dafür fehlt hier Android Studio. Damit bleibt aus der Reihenfolge des Owners nur PowerShell; als Nächstes das erste Projekt in Flutter, seine Todoliste mit Speichern und Laden.
Nachweis grün.

**S92a am 2026-12-27**: Was die zweite Kaskade der Generalprobe zeigte, ein Datum je Aufgabe (`BL-652` bis `BL-655`). Die App läuft jetzt nach jeder Stufe, auch wenn ein Eingabefeld mehr weitergibt als bisher; ein angepasster alter Test kann nichts mehr verschlucken; `plan` nennt dem Modell die Dateien, die es nur in den Beispielen der Karten gibt; und ein Test wählt im Kalender jeden Tag mit einem Aufruf. Derselbe Auftrag, an dem `plan` zuerst nach 34 Minuten anhielt, war danach in 22 Minuten fertig geplant, mit allen Tests.
Nachweis grün.

**S93 am 2026-12-28**: Das Kit bedient eine App in Flutter selbst, bevor der Mensch es tut (`BL-656` bis `BL-659`, `BL-661` bis `BL-673`, `BL-675` bis `BL-679`). Der Owner, vor der Nacht: „Du hast die Freigabe, über Mitternacht hinaus zu arbeiten, ich gehe jetzt schlafen und erwarte bis morgen früh Ergebnisse.“ Nach dem Bau und nach jedem Frank-Fix drückt es jeden Knopf und füllt jedes Feld, auf unsichtbaren Handys, auch bevor die App geladen hat und mit Daten, die sie nicht lesen kann. In drei der vier Apps, die das lokale Modell bis dahin gebaut hatte, fand es denselben Fehler, den keine Prüfrolle gemeldet hatte, und in der vierten den Absturz, an dem Frank zuvor gescheitert war. Was in Flutter noch nicht geht (Dateien, Erinnerungen, Fotos, Internet), sagt der Berater jetzt gleich; weitere Pakete stehen als `BL-660` im Backlog. Die dritte Kaskade der Probe, mehrere Listen in einer App, scheiterte zuerst nach 53 Minuten am Plan; mit allem, was daran auffiel, war er nach 26 Minuten fertig, jede Stufe im ersten Versuch. Beim Lesen dieses Plans fiel auf, dass das Modell das Wort „To-Do“ fast immer falsch schreibt; das Kit richtet es jetzt (`BL-667`). Gebaut war sie in drei Minuten, danach hielt ein Fehlalarm von Marv Frank und Axel auf: Sein Test drückte einen Knopf zum zweiten Mal, dessen Dialog schon zu war. So ein Test zählt nicht mehr (`BL-668`), und Axel kann denselben Test nicht noch einmal hinlegen, in keiner Sprache (`BL-669`). Zuletzt spielte Claude das erste Gespräch eines frisch eingerichteten Projekts durch, mit dem Satz des Owners: Der Berater fragt jetzt vor der ersten Kaskade, denkt an das Abhaken und geht auf den Emulator ein (`BL-671`). Und Frank bekommt wie alle anderen die Karte, die zu seinem Fund passt (`BL-672`). Den Auftrag aus diesem Gespräch plante Claude dann weiter: Im ersten Plan stürzte die App beim Laden ab, im zweiten ließ sich „Eintragen“ nie drücken. Seither bedient das Kit die App schon im Plan, bevor etwas gebaut ist, und merkt, wenn die Seite nicht zeigt, was sich geändert hat (`BL-675`, `BL-676`). Im dritten hätte ein schneller Doppelklick eine Aufgabe zweimal eingetragen, wenn das Handy langsam speichert; auch das findet es jetzt selbst (`BL-678`).
Nachweis grün.

**S94 am 2026-12-28**: Das virtuelle Handy stürzt nicht mehr ab, und der Berater sieht selbst nach, was dort los ist (`BL-680` bis `BL-682`, `BL-684`). Der Owner brachte seine erste App auf ein virtuelles Handy, als Erster überhaupt mit dem Kit: „Der Handyemulator stürzt beim laden der App sofort ab“. Schuld war weder er noch seine App: Flutter malt mit Impeller, und der Emulator von Google stürzt daran ab, wenn er ohne Grafikkarte rechnet. Nachgestellt auf einem unsichtbaren Handy war es nach zwei Sekunden tot; mit einer Zeile im Manifest der Fassung zum Ausprobieren lebt es. Bestehende Projekte bekommen sie mit dem Update. Dazu fragte er nach dem Tipp von Google, `android init` auszuführen: „Ist das im Teamkit Local verankert?“ Das Kit führt es nicht aus, weil es auch in das Cloud-Team eine Anleitung legte, und kann das Nützliche daran jetzt selbst: `werkbank.py handy` liest den Bildschirm und die Fehler der App vom Handy. Nebenbei bleibt der Datenbankserver der Tests in PHP nicht mehr liegen, wenn ein Lauf gleich nach seinem Start endet (`BL-684`). Streicht Flutter den Schalter eines Tages, sagt `BL-683`, was dann zu tun ist.
Nachweis grün.

**S95 am 2026-12-28**: Der Mensch sagt dem Berater, was ab jetzt gelten soll, und danach steht es in den Vorgaben des Projekts (`BL-686`). Der Owner, nach seiner ersten Kaskade: „Wie kann ich die Specs bearbeiten, hier als Beispiel zu Mobile First statt Web?“ und gleich darauf: „Ich möchte es einfach dem Berater sagen.“ Nachgespielt ging genau das schief: Der Berater erklärte ihm, was es heißt, und schrieb es nicht auf; in der nächsten Aufgabe in Cline wäre es vergessen gewesen. Jetzt trägt er es als Erstes in `AGENTS.md` ein, auch neben einem „Weiter.“, sagt in einem Satz, was dort steht, und fragt, ob die nächste Kaskade das Gebaute anpasst. Am selben Tag gab der Owner die gründliche Überarbeitung des ganzen Kits in Auftrag, auch für das Team mit Claude Code (`BL-687`), für die Nacht auf den 2026-12-29.
Nachweis grün.

**S96 am 2026-12-28**: Die Karte wartet nicht mehr (`BL-694`), und das Kit weiß, welches Modell mit welchem Fenster läuft (`BL-696`). Der erste Teil der Überarbeitung des ganzen Kits (`BL-687`). Der Owner hatte es am Rechner gesehen: „das scheint mir nicht mehr der Fall zu sein, kann mich aber auch täuschen“. Er täuschte sich nicht. Die Werkbank stellte eine Frage nach der anderen; jetzt sind es bis zu drei, und der Teil für Bilder liegt nur noch auf der Karte, wenn der Berater ein Bild ansieht. `plan` braucht für dieselbe Kaskade 7,1 statt 17,6 min, Bau und Prüfung 10,2 statt 17,4 min. Nebenbei schreibt `plan` die Prüfpunkte nicht mehr umsonst (`BL-693`).
Nachweis grün.

**S97 am 2026-12-28**: Die Stromkosten nennen den ganzen Rechner (`BL-695`): die Karte und den Prozessor gemessen, ohne Root-Rechte, den Rest gerechnet und so benannt, und gezählt wird die ganze Zeit eines Laufs, nicht nur die Antworten des Modells.
Nachweis grün.

**S98 am 2026-12-28**: Der dritte Block der Überarbeitung (`BL-687`): die fünf Funde aus dem ersten Projekt in Flutter (`BL-689` bis `BL-692`) und was die Durchsicht des lokalen Kits im Plan und im Bau fand (`BL-697`, `BL-698`). Ein Test sieht jetzt, wo etwas steht; sieht keiner, was ein Plan ändert, sagt das Kit es und nennt die Arbeit nicht mehr erledigt. Nach jeder Stufe läuft die ganze Suite einmal, statt zweimal davor und danach. Beleg mit dem lokalen Modell: Ein Umbau der Oberfläche, den `plan` bis dahin nach 507 s abwies, ist in 293 s geplant und in 324 s gebaut und geprüft, jede Stufe beim ersten Versuch. Offen: Ist ein Test schon vor der Kaskade rot, sagt es das Kit, reparieren kann es ihn nicht (`BL-699`).
Nachweis grün.

**S99 am 2026-12-28**: Der vierte Block der Überarbeitung (`BL-687`): schnellere Updates (`BL-685`) und was die Durchsicht des Installers und der Hälfte für Windows fand (`BL-700` bis `BL-703`). Ein Projekt prüft beim Update nur noch die Tests seiner Sprache; das ganze Update dauert in Python 120 s, in Flutter 210 s, vorher 259 s. Die Liste der Dateien des Kits ist vollständig, und was es nicht mehr gibt, nennt das Update, ohne es zu löschen.
Nachweis grün.

**S100 am 2026-12-28**: Der sechste Block der Überarbeitung (`BL-687`), das Team mit Claude Code, auf ausdrückliche Anweisung des Owners. Die Preise von Opus 5.6 und Sonnet 5.6 (`BL-704`), kürzere Regeln und Aufträge ohne Widersprüche (`BL-705`), der Aufruf der CLI und der Smoke-Test (`BL-706`, `BL-707`), fünf Fehler im Ablauf (`BL-708`), kein Test erreicht mehr die echte CLI (`BL-709`), dazu `BL-382`, `BL-384`, `BL-386`, `BL-398`, `BL-424` und `BL-674`. Bedienung und Ablauf einer Kaskade bleiben, wie sie waren.
Nachweis grün; mit echten Modellen ist nichts davon gefahren.

**S101 bis S104 am 2026-12-28**: Der siebte bis neunte Block der Überarbeitung (`BL-687`). Der Leittext des Beraters ist halb so lang und an nachgespielten Gesprächen mit der alten Fassung verglichen (`BL-710`). Dazu neun kleine Einträge: warum ein Test noch einmal geschrieben wird (`BL-586`), fünf Regeln für Bash aus dem ersten lokalen Projekt (`BL-412`, `BL-414` bis `BL-417`), Zeilen für root ohne sudo (`BL-409`) und zwei, die das Kit schon konnte (`BL-418`, `BL-419`). Die Anleitung fürs local kit beginnt ganz vorn und zählt fünf Schritte wie der Berater (`BL-711`), und je Weg zeigt ein Bild, wie das Kit arbeitet (`BL-559`). Nach einem Halt prüfen Harry und Marv nur noch, was offen ist (`BL-712`). Nachweis grün.

**S105 am 2026-12-29**: Der letzte Block der Überarbeitung (`BL-687`). Kleine neue Projekte in Python, Bash, JavaScript und PHP liefen mit dem echten Modell vom Wunsch bis zur abgenommenen Kaskade 1; was dabei auffiel, ist behoben (`BL-714`). In JavaScript kann das Kit jetzt auch Felder, Formulare, Tasten und Zeit prüfen (`BL-715`) und lädt und bedient jede Seite selbst, schon im Plan (`BL-722`), in PHP füllt es die Formulare schon aus dem Plan aus (`BL-718`, `BL-719`, `BL-721`). Was am fertigen Programm in Python erst von Hand auffiel, etwa der 31. Februar, fängt schon der Plan ab (`BL-723`). Ein Test, der schon vor der Kaskade rot ist, hat jetzt einen Weg (`BL-699`), und die Probe der App in Flutter nimmt ihre warmen Ordner wieder (`BL-713`). Nachweis grün.

**S106 am 2026-12-29**: Der Start einer Seite in JavaScript lässt sich umbauen (`BL-725`), was ein Programm im Browser sich merkt, hat Ordner, Karte und Regel (`BL-726`), ein Plan verliert an einem zweiten Fehler nichts mehr (`BL-727`), und die Seitenprobe schickt jedes Formular auch leer ab (`BL-728`), öffnet eine umgebaute Seite mit den Daten von vorher (`BL-729`), drei Stolpersteine für das Modell sind weg (`BL-730`), und bekommt eine Funktion einen Wert mehr, läuft bis zur letzten Stufe alles weiter (`BL-732`); alles gefunden in zwei Probeprojekten mit dem echten Modell. Damit ist die Überarbeitung des ganzen Kits (`BL-687`) zu Ende.

**S107 am 2026-12-29**: Eine kurze Nachlese aus der zweiten Kaskade in PHP: Zu jeder Seite führt ein Verweis, sonst ist es ein Fund, und ein Plan nennt nur behoben, was am Ende behoben ist (`BL-733`); Harry und Marv wissen, dass die Datenbank MariaDB ist (`BL-734`).

**Entschieden am 2026-12-29**, nach der Überarbeitung, der Owner auf drei Empfehlungen: „Ja, wie empfohlen.“ Einen zweiten Agenten auf CPU und RAM gibt es nicht (`BL-434`), ein Update nennt Dateien, die es im Kit nicht mehr gibt, und löscht sie nicht (`BL-700`), und das Modell zum Messen ist weg. Als Nächstes kommt PowerShell auf der Windows-Maschine (`BL-387`, `BL-636`).

**S108 am 2026-12-29**, auf der Windows-Maschine: der Nachweis unter Windows seit Welle S1. Die Suite des local kit läuft dort zum ersten Mal bis zum Ende (`BL-735`), vier Fehler, die nur Windows zeigt, sind behoben (`BL-736`), jede Meldung nennt den Namen von Python, den es dort gibt (`BL-737`), und auch die pwsh-Bahn verteilt ihre Tests (`BL-738`).

**S109 am 2026-12-29**, auf der Windows-Maschine: die Probe für PowerShell (`BL-387`, `werkbank.py probe pwsh`). Zehn von zwölf Aufgaben gelöst, acht im ersten Versuch; die Sprache trägt. Woran es scheiterte, war jedes Mal eine einzelne Zeile, die die Werkbank vorschreiben oder vorher finden kann. Als Nächstes lernt das Kit PowerShell.

**S110 bis S114 am 2026-12-29**, auf der Windows-Maschine: Das Kit lernt PowerShell (`BL-387`). Die Werkbank zerlegt, prüft und ruft Code in PowerShell (S110), Planer, Aushärtung, Bau, Prüfrollen, Diagramm und Handabnahme bauen darin (S111), zwölf Karten sagen dem Modell, wie (S112), und die Installer richten so ein Projekt ein (S113). Unter Windows fährt der Berater seine Läufe jetzt selbst, und Cline startet ihn wieder (S114). Dabei behoben: der letzte Schritt des großen Selbsttests unter Windows (`BL-739`) und ein Klon aus einem Ordner, dessen Pfad als Repo auf GitHub galt (`BL-740`).

**S115 am 2026-12-29**, auf der Windows-Maschine: Die erste Kaskade in PowerShell mit dem echten Modell lief durch, ein Programm für Geburtstage, vom ersten Satz bis zur Handabnahme in 47 Minuten; Harry und Marv fanden zwei echte Fehler, Frank behob beide. Was dabei am Kit auffiel, ist behoben (`BL-741`), und `BL-387` ist abgetragen. Als Nächstes kommt das Feldprojekt zur booleschen Algebra (`BL-636`).

**Eingeplant am 2026-12-28**, während Welle S95, der Owner: „außerdem noch ins backlog der Feldprojekte, hinter der website, soll ein Feldprojekt kommen in dem sich das Teamkit selbst weiterentwickelt, also genau das in diesem besagten Feldprojekt durchführen was wir hier tun.“ (`BL-688`). Die Reihenfolge der Felder ist damit: Dart/Flutter (abgeschlossen am 2026-12-28, zwei Kaskaden; was dabei auffiel, sind `BL-690` bis `BL-693`), PowerShell auf der Windows-Maschine mit den Aufgaben zur booleschen Algebra (`BL-387`, `BL-636`), eine bestehende Website mit altem Code (`BL-624`), zuletzt das Kit selbst.

**Eingeplant am 2026-12-29**, nach Welle S115, der Owner: „Hinten dran ins Feldprojekt Backlog bitte die Godot Engine einplanen, Thema noch nicht fest.“ (`BL-742`). Die Reihenfolge der Felder ist damit: PowerShell auf der Windows-Maschine mit den Aufgaben zur booleschen Algebra (`BL-636`), eine bestehende Website mit altem Code (`BL-624`), das Kit selbst (`BL-688`), zuletzt Godot. Bevor es so weit ist, lernt das Kit Godot, wie vorher Flutter: erst die Probe, dann die Sprache.

**S116 am 2026-12-29**, auf der Windows-Maschine: Was der zweite Lauf mit dem echten Modell zeigte (`BL-743`) und Strg+C unter Windows (`BL-744`). Eine Meldung des Menschen heißt nicht mehr Fehlalarm, nur weil ein alter Test das Falsche verlangt; eine Umgebungsvariable heißt, wie der Auftrag sie nennt; und nach Strg+C fährt derselbe Befehl weiter, auch wenn es genau zwischen Speichern und Quittung traf. Als Nächstes kommt das Feldprojekt zur booleschen Algebra (`BL-636`).

**Eingeplant am 2026-12-29**, nach Welle S116, der Owner: „Wenn wir alles fertig haben, muss die Doku aktuell gemacht werden, und alle Feldprojekte beschreiben (anonym) auch die im Enterprise Umfeld, wir sprechen noch darüber, ins Backlog damit.“ (`BL-747`). Das kommt nach allen Feldern, als Letztes überhaupt.

**Eingeplant am 2026-12-29**, nach Welle S116, der Owner: „Ins Backlog ganz am Ende, zunächst nur Linux.“ Gemeint sind Programme für den Desktop, die das local kit in Flutter baut (`BL-748`). Sie kommen nach allen Feldern und vor der Doku.

**S117 am 2026-12-30**, auf der Windows-Maschine: Was der erste Lauf des Feldprojekts in PowerShell (`BL-636`) am Kit zeigte (`BL-749` bis `BL-753`). Keine Eingabe beendet mehr ein Menü, ein echter Fund geht nicht mehr an einer langen Datei verloren, Frank bekommt nur Tests, die er erfüllen kann, und das Kit spielt die Schritte der Handabnahme vorher selbst durch. Das Feldprojekt läuft weiter.

**S118 am 2026-12-30**, auf der Windows-Maschine: Ein Leitfaden zum Ausprobieren, der immer am selben Ort liegt und von selbst aufgeht (`BL-754`), und zu einem gemeldeten Fehler fragt der Berater erst, ob Frank ihn gleich behebt (`BL-756`); beides auf Fragen des Owners während der zweiten Kaskade. Dazu das Diagramm unter Windows (`BL-755`) und was die Analyse dieser Kaskade zeigte (`BL-757` bis `BL-760`): Der Berater sucht nach dem Bau keinen Fund mehr, den es nicht gibt, und merkt, wenn eine Suche nichts finden konnte.

**Abgeschlossen am 2026-12-30: das Feldprojekt in PowerShell** (`BL-636`), nach zwei Kaskaden. Der Owner: „Projekt analysieren, noch fehlende Erkenntnisse ins Teamkit zurückspielen, abschließen und dann löschen, wir sind fertig mit Windows, weiter mit Linux.“ Die Reihenfolge ist damit: eine bestehende Website mit altem Code (`BL-624`), das Kit selbst (`BL-688`), Godot (`BL-742`), Flutter für den Desktop (`BL-748`), zuletzt die Doku (`BL-747`). Weiter geht es auf der Linux-Maschine; was sie zuerst tut, steht in der Übergabe.

**S119 am 2026-12-30**, auf der Linux-Maschine: Die Wellen S108 bis S118 liefen zum ersten Mal unter Linux. Elf Tests passten nicht mehr zum Kit (`BL-761`), am Programm lag keiner. Der Leitfaden geht in VSCodium auf; ohne Bildschirm behauptet das Kit das nicht mehr (`BL-762`). Als Nächstes kommt die bestehende Website (`BL-624`); eine Vorprobe zeigt, was das local kit für alten Code noch lernen muss.

**S120 am 2026-12-30**, auf der Linux-Maschine: Ein altes Projekt kommt mit ins neue (`BL-763`). Das Kit holt daraus das Produkt, Backlog, Pläne und Doku nach `legacy/`, und der Berater liest es in Stücken, die in sein Fenster passen; ohne Modell, ohne Netz. Neu in seinem Briefing: Namen, Kunden und Zahlen erfindet er nicht (`BL-764`). Anlass ist die Website (`BL-624`): Sie wird neu gebaut, die alte war selbst mit einem frühen Stand des Teams entstanden. Inhalte und Design klärt der Owner dort mit dem Berater; was dabei fehlt, kommt danach ins Kit (`BL-765`).

**S121 am 2026-12-31**, auf der Linux-Maschine: Was die ersten vier Kaskaden der Website (`BL-624`) unnötig aufhielt, alle an einem Tag gebaut. Der Plan hält nicht mehr an Links und an Texten an, die es gerade nicht geben soll (`BL-769`, `BL-770`), und sofort, wenn ein Text aus dem alten Projekt nur erwähnt ist (`BL-771`). Die Brücke sieht die ganze Seite (`BL-772`), das A des Menschen zählt sofort (`BL-773`), und Antworten trägt der Berater mit einem Befehl ein statt mit dem Editor (`BL-774`). Dazu zwei kleinere Umwege (`BL-775`, `BL-776`) und die beiden Punkte des Owners vom Vorabend: „TL;DR“, auch im Kit mit Claude Code (`BL-767`), und wer beim Holen des alten Projekts tippt (`BL-768`). Als Nächstes sieht sich das Kit eine fertige Seite im echten Browser an (`BL-777`): Am PC fehlt der Website das Menü, und kein Test, keine Rolle und kein Mensch hat es gemerkt.

**S122 am 2026-12-31**, auf der Linux-Maschine: Das Kit sieht sich jede Seite im echten Browser an (`BL-777`), so breit wie Handy, Tablet und PC, hell und dunkel, beim Planen, nach dem Bau und nach einem Frank-Fix; in Firefox, ohne Fenster, ohne Netz und ohne Modell. Anlass: Der Website (`BL-624`) fehlte nach vier Kaskaden am PC das Menü, und 94 grüne Tests, zwei Prüfer und zwei Handabnahmen gingen daran vorbei. Ob das Kit vor dem Bau auch Entwürfe zeigt (`BL-765`), entscheidet der Owner.

**S123 am 2026-12-31**, auf der Linux-Maschine: Meldet der Mensch einen Fehler, den die Probe des Kits selbst zeigt, nimmt Frank deren Test (`BL-780`); in `plans/frankfix.md` steht dafür nur eine Zeile `Probe: <Titel>`. Gefunden beim Nachlesen von S122: Sonst hätte das Modell einen Test zum Aussehen einer Seite schreiben sollen, und das kann es nicht. Dazu gehört, wer am Aussehen etwas richtet: im Plan nur eine Stufe mit dem Stil (`BL-781`), sonst Frank nach dem Bau; und hat Frank in der Kaskade alles behoben, sieht das Kit noch einmal hin (`BL-779`). Der erste Nachweis war rot und zeigte einen Fehler aus S122: Änderte sich am Netz des Rechners etwas, verlor der wartende Browser seinen Auftrag (`BL-782`).

**S124 am 2026-12-31**, auf der Linux-Maschine: Zum ersten Mal lief der Weg aus S122 und S123 mit dem Hausmodell, an einer Kopie von `Feld Q`. Auf einen Satz und zwei A waren alle vier Fehler der Seite in unter fünf Minuten behoben. Eine erfundene Kaskade 5, ein Knopf „Nach oben“, kam dagegen nicht durch den Plan: In der Brücke der Tests rollte die Seite nicht (`BL-786`), und wer über den roten Test urteilt, kannte sie nur halb (`BL-787`). Am geplanten Knopf schien der Text der Seite durch (`BL-785`), und er hätte die letzte Zeile verdeckt (`BL-788`). Dazu zwei Sätze des Beraters (`BL-783`, `BL-784`).

**S125 am 2026-12-31**, auf der Linux-Maschine: Der Owner vermisste in der Aufstellung des Stroms, was das Holen des alten Projekts kostete. Es steckte in den Gesprächen; jetzt steht es für sich, und die Aufstellung sagt, was sie nicht zählt (`BL-790`).

**S126 am 2026-12-31**, auf der Linux-Maschine: Der Knopf „Nach oben“ lief an der Kopie von `Feld Q` noch einmal mit dem Hausmodell, diesmal vom Plan bis zum Abschluss. Der Plan stand in 5 Minuten, jede Vorlage und jeder Test beim ersten Versuch. Dann schrieb das Modell in Stufe 2 schon mit, was Stufe 3 bringen sollte, und der Bau hielt an; jetzt erkennt er das und macht weiter (`BL-791`).

**S127 am 2027-01-01**, auf der Linux-Maschine: In `Feld Q` hielt eine Kaskade mit neuen Farben an, und jeder Weg führte im Kreis. Der Plan hatte zwei alte Tests übersehen, die nur den Stil lesen (`BL-792`); war schon eine Stufe gebaut, gab es keinen Weg weiter (`BL-793`), auch nicht mit Tests, die das Neue schon verlangten (`BL-794`). Nachgestellt und behoben an vier Kopien des Projekts mit dem Hausmodell.

**S128 am 2027-01-01**, auf der Linux-Maschine: In `Feld Q` zogen zwei Abschnitte auf eigene Seiten um, und der Plan hielt an, weil er sie zuerst von der alten Seite nahm. Jetzt entstehen erst die neuen Seiten (`BL-798`), und ein angepasster alter Test verlangt nur noch das Neue (`BL-796`). Nachgestellt an Kopien des Projekts mit dem Hausmodell, mit den zwei Entwürfen, an denen der Plan gehalten hatte, und dann als ganze Kaskade.

**S129 am 2027-01-01**, auf der Linux-Maschine: Warum der Berater in `Feld Q` den Lauf einer Kaskade nicht anbot: Er hatte `stand` mit `| head -12` gelesen, und die Frage steht am Ende. Kürzt er es wieder, schickt ihn ein Hinweis zurück (`BL-800`).

**S130 am 2027-01-01**, auf der Linux-Maschine: Sieben Karten für die deutsche Sprache (`BL-468`), auf Wunsch des Owners, denn nicht jedes lokale Modell ist darin gut. Gemessen mit dem Hausmodell an erfundenen Texten, je ohne und mit Karte; zwei Regeln, die sich widersprachen, und ein Beispiel, das es abschrieb, fielen erst dabei auf.

**S131 am 2027-01-01**, auf der Linux-Maschine: Fünfzehn Karten nach MDN (`BL-802`), auf Wunsch des Owners, denn im Web
soll allein der Browser Framework und Engine sein. Was in einer Karte fehlte, fand erst die Messung: Am dunklen Gerät
tat der erste Klick auf „Hell/Dunkel“ nichts, weil nur das Beispiel nach dem Gerät fragte und keine Regel es sagte. Dazu
drei Funde: die Lücke unter der Leiste (`BL-803`) und das TL;DR, das vor einer Frage fehlte (`BL-804`), beide aus
Kaskade 6 von `Feld Q`, und ein Bildschirmfoto in voller Größe, an dem das Modell abbrach (`BL-805`).

**S132 am 2027-01-01**, auf der Linux-Maschine: Der erste externe Spezialist (`BL-801`). Will jemand eine neue Website,
zeichnet ein eigenes Modell auf dem PC drei Entwürfe, der Mensch wählt im Browser einen, und der Berater hängt ihn in
Worten an den Auftrag; damit ist auch `BL-765` gebaut. Auf Wunsch des Owners liegt ComfyUI dafür in einem eigenen Ordner,
und weil es mehr als doppelt so schnell zeichnet wie das Programm der ersten Probe, nimmt das Kit nur noch ComfyUI; von
Hand geht es mit demselben. Die meisten Fehler fand erst der echte Berater an einer erfundenen Werkstatt, zuletzt einen,
der auch andere Seiten trifft: Auf dem Handy brach ein Wort mitten durch, weil eine Karte aus S131 dazu riet
(`BL-808`). Und ein neues Aussehen für eine fertige Seite blieb im Plan hängen, weil alte Tests wörtlich die alten
Farben verlangten (`BL-809`). Dazu zwei Lücken in den Karten für den Browser (`BL-806`).

**S133 am 2027-01-01**, auf der Linux-Maschine: Der Berater denkt nicht mehr minutenlang im Kreis (`BL-811`). In der Probe
für das Update eines Feldprojekts dachte er zweimal acht Minuten lang und antwortete leer; jetzt zählt das Kit mit, bricht
nach gut zwei Minuten ab und fragt gleich noch einmal, mit weniger Denken.

**S134 am 2027-01-02**, auf der Linux-Maschine: Ein Plan darf etwas wegfallen lassen (`BL-813`, `BL-820`). In einem
Feldprojekt ließ sich ein neues Aussehen zweimal nicht planen: Der Knopf für hell und dunkel ging von der Seite, bevor das
Skript aufhörte, ihn zu suchen. Jetzt stellt das Kit die Stufen selbst um (`BL-814`), löscht am Ende, was wegfällt, und
nennt bei einem Halt den Grund (`BL-815`). Das gewählte Aussehen kommt im Plan an, auch wenn der Auftrag den Entwurf nur
nennt (`BL-816`), und ein roter Plan wird nicht mehr gebaut (`BL-817`).

**S135 am 2027-01-02**, auf der Linux-Maschine: Der Mensch kann einen Entwurf abwandeln, „die 2, nur dunkel“, und ihn
fürs Handy sehen (`BL-823`). Jede Runde zeigt andere Richtungen, bis zu sechs auf einmal, und die früheren bleiben
liegen. Seiten mit wenig Text füllen jetzt das Bild (`BL-835`), nach einem verworfenen Plan weiß der Berater sofort
weiter (`BL-834`), und er bleibt keine Antwort mehr schuldig (`BL-837`).

**S136 am 2027-01-02**, auf der Linux-Maschine: Auch in einem neuen Gespräch weiß der Berater, welchen Entwurf der
Mensch gewählt hat, und lässt ihn vor dem Bau noch anders oder fürs Handy zeichnen (`BL-838`). Hält eine Kaskade gleich
beim Start an, nennt ihm das Kit den Grund (`BL-839`). Beides zeigte die Probe für das Update eines Feldprojekts.
