# T.E.A.M. in {{PROJEKTNAME}} — Bedienung

Dieses Projekt wird von einem **Team aus KI-Rollen** vorangetrieben, das du als
*Stakeholder* steuerst. Diese Datei ist für **dich**, den Menschen.
Die Regeln für die KI-Rollen stehen in [`CLAUDE.md`](CLAUDE.md).

**Neu hier?** Erst die Warnung direkt darunter — sie ist die teuerste des
Kits. Dann [Worum es überhaupt geht](#worum-es-überhaupt-geht) und das
[Glossar](#glossar--die-begriffe-in-einem-satz); danach ergibt der Rest sich
von selbst. Später mal einen neueren Kit-Stand holen? →
[Auf eine neue Kit-Version heben](#auf-eine-neue-kit-version-heben).

---

## ⚠️ Zuerst: committen

**Bevor du irgendeine Rolle startest, muss der Baum sauber sein.**

```bash
git add -A && git commit -m "chore: T.E.A.M. eingerichtet"
```

Lag vorher schon eigene Arbeit uncommittet im Baum, nimm stattdessen die zwei
Zeilen, die der Installer am Ende gedruckt hat: Sie committen genau seine
Dateien und nennen, was draußen bleibt (`Kit-BL-318`). Dasselbe druckt jedes
Update.

Der Read-Only-Guard prüft nach jedem Sweep, ob eine Rolle außerhalb ihrer
erlaubten Pfade geschrieben hat — und setzt Verletzer zurück. **Uncommittete
Dateien außerhalb der Whitelist sehen für ihn genauso aus wie ein Regelbruch.**
Im Ursprungsprojekt hat ein Guard-Lauf einmal die gesamte frisch gebaute
Team-Infrastruktur gelöscht, weil sie noch nicht committet war.

Der Rollback ist heute chirurgisch (er trifft nur die konkret gelisteten Pfade),
aber die Regel bleibt: **erst committen, dann starten.**

## ⚠️ Und danach: währenddessen nichts von Hand schreiben

**Während ein Lauf läuft, gehört Handarbeit nicht in diesen Arbeitsbaum.**
Der Guard merkt sich den Baumzustand beim **Rollenstart**. Was danach
entsteht, gilt für ihn als Werk der Rolle — und wird beim nächsten Rollback
zurückgenommen, **auch wenn du es committet hast**. Muss währenddessen etwas
geschrieben werden (Kit-Meldung, Notiz), dann in einem zweiten Klon, oder
warte den Lauf ab.

Der Abschnitt darüber regelt den Zeitpunkt **davor** und deckt diesen Fall
nicht ab: Ein Commit schützt nur, was **vor** dem Rollenstart lag. Wirksam ist
*vorher*, nicht *sofort*.

**Für `raw/` und `Clippings/` gilt dasselbe, nur ohne Verlust.** Dort legst du
Rohmaterial für das T.E.A.M. ab — **vor** dem Lauf. Die Ordner sind nicht
versioniert, und kein Guard, kein Rollback fasst sie an: Dein Material geht nie
verloren. Aber jeder Rollenlauf vergleicht sie mit seinem Startstand und meldet
jede Änderung als Übergriff. Was du währenddessen ablegst — auch ein
Web-Clipping —, steht dann in dieser Meldung (`Kit-BL-263`). Nur `.obsidian/`
ist davon ausgenommen: Obsidian darf dort jederzeit schreiben, das T.E.A.M.
ignoriert den Ordner komplett.

---

## Worum es überhaupt geht

Du kannst eine KI bitten, ein Feature zu bauen. Das funktioniert — bis das
Projekt groß genug ist, dass „bau mal" nicht mehr reicht. Dann passieren drei
Dinge: Die KI baut Dinge vorweg, die noch niemand entschieden hat. Sie findet
ihre eigenen Fehler nicht, weil sie ihren eigenen Code für richtig hält. Und
niemand weiß hinterher, was das gekostet hat.

Das T.E.A.M. beantwortet genau diese drei Punkte — mit **Arbeitsteilung statt
einer allmächtigen Instanz**:

- **Geplant wird vor dem Bauen.** Eine **Kaskade** ist ein Bauabschnitt, der
  vorher in nummerierte **Stufen** zerlegt wurde. Der Bau-Loop arbeitet sie
  stur der Reihe nach ab und darf **nichts vorwegnehmen**. Das klingt
  bürokratisch und ist der Kern: Es macht den Fortschritt prüfbar und den
  Abbruch billig.
- **Finder ≠ Fixer.** Wer einen Fehler sucht, darf ihn nicht beheben. Das Red
  Team (Harry, Marv) kommt **read-only** ins Projekt — es kann gar nicht
  „schnell mal reparieren" und damit den Fund verwischen. Ein Fund wird
  aufgeschrieben und **übergeben**. Wer prüft, was er selbst gebaut hat, findet
  vorhersehbar wenig.
- **Jeder Lauf kostet Geld, also wird es gezählt.** Budget-Deckel brechen
  Ausreißer ab, und nach jedem Lauf wandern die tatsächlichen Kosten in eine
  committete Datei. Ohne diesen Schritt ist der Verbrauch nach zwei Wochen
  blind.

**Deine Rolle dabei:** Du entscheidest Richtung und Prioritäten, gibst
Kaskaden frei und schaltest sie scharf. Bauen, Angreifen, Fixen und Ermitteln
machen die KI-Rollen. Deshalb *„Toll, Ein Anderer Macht's"* — mit voller
Absicht.

---

## Glossar — die Begriffe in einem Satz

Diese Wörter tauchen überall auf; hier stehen sie einmal an einem Ort.

| Begriff | Bedeutung |
|---|---|
| **Stakeholder** | Du. Der Mensch, der Richtung, Prioritäten und Freigaben bestimmt. |
| **Kaskade** | Ein geplanter Bauabschnitt, zerlegt in nummerierte Stufen. Die Einheit, in der hier gearbeitet und abgerechnet wird. |
| **Stufe** | Ein Schritt einer Kaskade — ein Commit, ein grüner Smoke-Test. |
| **Aushärten** | Eine lose Skizze in einen festen Plan mit Stufennummern und Deckel überführen. Macht der Architekt, erst auf deine Freigabe. |
| **Scharfschalten** | Den Zeiger `.ralph-plan` auf den fertigen Plan setzen, damit der Loop ihn baut. Bleibt **deine** Handarbeit. |
| **Promise** | Die Quittung einer Rolle am Ende ihrer Arbeit (`<promise>STUFE_N_COMPLETE</promise>`). Fehlt sie, gilt die Stufe als unfertig. |
| **Sweep** | Ein Durchlauf des Red Teams: Harry und Marv suchen Schwachstellen, ohne etwas zu ändern. |
| **Fund** | Eine entdeckte Schwachstelle, dokumentiert mit Reproschritten. Trägt eine Nummer (`HM-7`). |
| **Beutebuch** | Die Datei, in der alle Funde stehen — samt Status, wer gerade dran ist. Das Übergabeprotokoll zwischen den Rollen. |
| **Ermittlungsakte** | Axels Bericht zu einem harten Fall: Ursache plus Fix-Plan (`AX-3`). Er denkt, Frank tippt. |
| **Guard** | Die Schutzmechanik, die nach jedem Lauf prüft, ob eine read-only Rolle doch geschrieben hat — und das zurücksetzt. |
| **Cap** | Ein Budget-Deckel in USD. **Soft-Cap** warnt, **Hard-Cap** bricht ab. |
| **Ledger** | Die committete Kostendatei (`.budget-ledger`). Die maschinelle Wahrheit darüber, was gelaufen ist. |
| **Closeout** | Der Pflichtabschluss nach jedem Lauf: Protokoll schreiben, Kosten buchen. Ohne ihn sind die Kosten blind. |
| **Backlog** | Kleinkram und Schulden, die keine eigene Kaskade rechtfertigen. |

---

## Die sechs Rollen

| Rolle | Was sie tut | Produktivcode? |
|---|---|---|
| **Der Architekt** | plant Kaskaden, setzt Caps, macht den Closeout | nur im Ausnahmefall |
| **Ralph** | Bau-Loop, arbeitet den Plan Stufe für Stufe ab | ja |
| **Frank** | Ad-hoc-Fixes außerhalb des Loops | ja |
| **Harry** | Red Team Security — greift an, fixt nicht | **nein** (Guard) |
| **Marv** | Red Team Chaos — bricht Dinge, fixt nicht | **nein** (Guard) |
| **Axel** | Forensiker für harte Fälle, starkes Modell | **nein** (Guard) |

**Finder ≠ Fixer**: Wer einen Fehler findet, behebt ihn nicht selbst. Übergabe
läuft über das Beutebuch ([`{{PLAN_ORDNER}}/beutebuch.md`]({{PLAN_ORDNER}}/beutebuch.md)).

### Welches Modell arbeitet wo

Die Skripte kennen **keine Modellnamen**, sondern zwei Stufen — du kannst sie
pro Lauf überschreiben, ohne irgendetwas neu zu installieren:

| Stufe | Variable | Default | Wer darauf läuft |
|---|---|---|---|
| schwach | `TEAM_MODEL_LOOP` | `sonnet` | Ralph, Harry, Marv, Frank |
| stark | `TEAM_MODEL_STRONG` | `opus` | Axel — und deine Architekten-Sitzung |

```bash
TEAM_MODEL_LOOP=opus {{RUF}}vollautomatik{{ENDUNG}}     # eine Kaskade auf der starken Stufe
```

Die Defaults sind **Defaults, keine Voraussetzung**. Vorausgesetzt sind
Fähigkeiten: eine große Regeldatei tragen (`CLAUDE.md` wird bei jedem
Rollenaufruf geladen), Werkzeuge zuverlässig aufrufen, das `<promise>`-Protokoll
bis zum Ende eines langen Laufs durchhalten, Auflagen einhalten, die niemand
erzwingt, und ohne Rückfragen arbeiten — es sitzt niemand daneben. Heute
erfüllen das Sonnet und Opus über Claude Code; das Kit ist so gebaut, dass sich
das austauschen lässt (Hintergrund: `README.md`, Abschnitt **Modelle**).

**Kosten sind der Grund für die Trennung.** Die schwache Stufe trägt die Masse
der Aufrufe. Wer sie hochdreht, dreht die Rechnung mit hoch — deshalb steht der
Kontostand in `{{RUF}}team-status{{ENDUNG}} --budget` und nicht im Kleingedruckten.

**Welche Rolle stark läuft, folgt einer Frage** (`Kit-BL-219`): *Hat die
Ausgabe dieser Rolle ein maschinelles Netz?* Ralphs Code prüft der Smoke-Test,
Franks Fix die Gegenprobe, einen Fund des Red Teams Franks Nachprüfung. Den
Plan des Architekten prüft keine Maschine — deshalb läuft er stark, und wird
er teuer, stuft man ihn nicht herunter, sondern lässt ihn kürzer laufen.

> **T.E.A.M. international** — für Projekte auf Englisch oder Italienisch bleiben
> die Initialen **T-E-A-M** zwingend erhalten, ebenso die selbstironische Pointe
> („die Arbeit macht — mit voller Absicht — ein anderer"):
> - 🇬🇧 **Thankfully, Everyone (but me) Achieves More** — dreht das bekannte
>   Motivationsposter „Together Everyone Achieves More" ironisch um.
> - 🇮🇹 **Tanto, Ecco, Altri (lo fanno)… Ma certo!** — „Ach, sieh an, andere
>   machen's… aber sicher!"; das achselzuckende *„Tanto…"* spiegelt das ironische
>   deutsche „Toll".

---

## Der Ablauf einer Kaskade

### 1. Planen — Claude-Sitzung in diesem Ordner, starkes Modell

> Du bist unser Architekt, lies `team/prompts/rolle-architekt.md`.

Er schreibt eine Skizze in
[`{{PLAN_ORDNER}}/roadmap-skizzen.md`]({{PLAN_ORDNER}}/roadmap-skizzen.md),
härtet sie auf deine Freigabe zu `{{PLAN_ORDNER}}/team-kaskade-N-….md` aus und
gibt dir am Ende eine **kopierfertige Scharfschalt-Sequenz**. Du musst nichts
selbst zusammensuchen.

### 2. Scharfschalten

```bash
echo {{PLAN_ORDNER}}/team-kaskade-N-….md > .ralph-plan
```

Diese Zeiger-Datei ist die **einzige** Quelle für Plan-Pfad, `RALPH_CAP` und
`BUDGET_EMPFEHLUNG_USD`. Ein veralteter Zeiger ist die häufigste Ursache für
einen stillen Fehlstart.

### 3. Laufen lassen

```bash
{{RUF}}vollautomatik{{ENDUNG}}
```

Fährt die ganze Kaskade: Ralph baut → Red Team greift an → Frank fixt →
Axel knackt die harten Fälle → Abschlussbericht. Der Deckel für den Lauf
liegt bei 50 USD; `TEAM_BUDGET_USD` übersteuert ihn, eine
`BUDGET_EMPFEHLUNG_USD` im Plan hebt ihn an.

**Vor dem ersten Token prüft sie den Start** (`Kit-BL-330`, `Kit-BL-333`,
`Kit-BL-336`) und hält mit Exit `2` an, wenn etwas fehlt — kein Lauf
gestartet, nichts gekostet: Der aktive Plan muss committet sein, und für die
Sweeps braucht sie einen Red-Team-Fokus (`TEAM_REDTEAM_FOCUS`; die Sequenz
des Architekten setzt ihn — sweepen Harry und Marv lokal, steht er statt
dessen im `fokus`-Zaun des Plans, `Kit-BL-354`). Bewusst ohne Fokus startest
du mit `TEAM_REDTEAM_OHNE_FOKUS=1`. Einen schmutzigen Arbeitsbaum und eine
ungebuchte Planungssitzung meldet sie, ohne anzuhalten, und wiederholt die
Meldung im Abschlussbericht. Nach einer Pause übernimmt sie den Fokus des
unterbrochenen Laufs.

Dieselbe Prüfung ohne Start: `{{RUF}}vollautomatik{{ENDUNG}} --pruefen` —
kein Lauf-Log, keine Rolle; Exit `0` nichts zu melden, `3` Warnungen, `2`
ein Start hielte an. Die Sequenz des Architekten nutzt sie als
Konsistenz-Check, mit demselben Fokus wie der Start.

Vorsichtiger, Schritt für Schritt mit Halt bei dir:

```bash
{{RUF}}halbautomatik{{ENDUNG}}          # zeigt den empfohlenen nächsten Schritt
{{RUF}}halbautomatik{{ENDUNG}} ralph    # nur diesen einen Schritt
```

Liegen nur Funde an — nach einer Handabnahme, zwischen zwei Kaskaden —,
fährt `{{RUF}}fixphase{{ENDUNG}}` allein die Fix-Phase: Frank fixt, Axel
übernimmt die harten Fälle, mit demselben Deckel und derselben Bremse wie
die Vollautomatik, aber ohne Bau und ohne bezahlte Sweeps (`Kit-BL-241`).

### 4. Closeout — Pflicht, nicht Kür

Gebrauchsform, nicht kopierfertig: Für `<…>` und `[…]` setzt du deine Werte
ein — die fertige Fassung gibt dir der Architekt im Closeout aus.

```bash
{{RUF}}team-status{{ENDUNG}} --rollen-abschluss <N> <domaene> ["<notiz-rollen>"] ["<notiz-bau>"]
{{PYTHON}} team/tools/kosten.py sitzung-messen --projekt . --buchen <domaene> --kaskade <N>
```

**Der zweite Befehl misst und bucht in einem Aufruf** (`Kit-BL-356`). Im Abo
gibt es keinen Konsolenwert — gemessen wird aus dem Sitzungstranskript, nicht
geschätzt. Betrag, Transkript-Kennung und Fenster verlassen das Werkzeug
nicht, niemand schreibt sie ab. So bucht der Architekt auch seine
Planungssitzung, bevor er dir die Scharfschalt-Sequenz ausgibt. Ohne
`--buchen` misst das Werkzeug nur.

Das Werkzeug eicht sich an den abgerechneten Läufen deines Projekts. **Ob
gebucht wird, sagt die Schlusszeile:** `Buchen: …` oder „NICHT buchen" mit dem
Grund — eine ungeeichte Preistabelle oder Token eines Modells ohne Preis (Exit
`2`, `Kit-BL-334`); dann bucht auch `--buchen` nichts. Gemessen wird die **letzte**
Sitzung; liegen mehrere vor, sagt es das und nennt `--alle` (`Kit-BL-186`).
Am Ende druckt es eine fertige Zeile `Buchen: …` — übernimm sie **vollständig**,
samt `--transkript` und `--bis`: Die Buchung misst damit dieselben Antworten
nach und legt Token und Transkript-Kennung in die Ledger-Zeile (`Kit-BL-247`).
Läuft die Sitzung danach weiter, nennt die nächste Messung das schon Gebuchte
und druckt nur den **Zuwachs** (`Kit-BL-252`); dasselbe Stück zweimal zu
buchen, lehnt die Buchung ab (`Kit-BL-116`). Subagenten einer Sitzung zählen
mit (`Kit-BL-305`). Von Hand buchst du mit
`{{RUF}}team-status{{ENDUNG}} --architekt-abschluss <USD> <domaene> "<notiz>"`.

**Vor dem Abschluss die Lücken suchen:**
`{{PYTHON}} team/tools/kosten.py sitzungen-pruefen` hält jede Sitzung der
Transkript-Ablage gegen das Ledger — Rollen-Läufe ausgenommen — und nennt,
was **nicht gebucht** ist oder nach seiner Buchung **weiterlief** (Exit `3`).
Bis hierher ging das nur von Hand, und im Feld fehlten so 273,83 USD in einem
einzigen Closeout (`Kit-BL-279`). „Läuft noch" gilt nur der Sitzung, aus der
gefragt wird; mit `--kaskade N` fragt es, ob die jüngste Sitzung unter Kaskade
N gebucht ist — der Riegel vor dem Commit der Scharfschalt-Sequenz
(`Kit-BL-332`).

Die Zeile `Architekt (Churn-Proxy)`
im Kontostand ist **keine** Messung: Sie rechnet Zeilen-Churn mal Eichfaktor und
misst damit die Größe des Diffs, nicht die Arbeit. Im Feld lag sie 35 % zu
niedrig (`Kit-BL-141`).

Der zweite Befehl bucht als **Abo-Gegenwert** (`auth = abo`) — das ist die
Vorbelegung, weil im Abo kein Geld fließt und die Zeile `real via API
abgerechnet` im Kontostand genau das behaupten würde. Hast du **wirklich** über
einen API-Key gearbeitet, buchst du von Hand und hängst `--auth api` an. Die Erfolgsmeldung nennt
die Achse, die sie gebucht hat (`… angelegt: 16.3990 USD (abo)`) — lies sie,
statt sie zu überblättern: Im Feld sind so 16,3990 USD in die falsche Spalte
gewandert, und aufgefallen ist es erst beim Nachlesen der Ledger-Zeile
(`Kit-BL-143`).

Der erste Befehl schließt **beide** Kostenquellen des Laufs ab und schreibt
dafür **zwei** Ledger-Zeilen: `roles` für Harry/Marv/Frank/Axel und `ralph`
für die Baukosten. Die Rohlogs werden dabei archiviert, damit der Kontostand
sie nicht ein zweites Mal zählt. Jede Zeile bekommt ihren **eigenen** Text:
Der dritte Parameter beschriftet die Rollen-Zeile, der vierte die Bau-Zeile.
Lässt du den vierten weg, wird die Bau-Notiz aus dem Plannamen abgeleitet
(`K22 doku-konsolidierung`) — **nicht** von deinem Rollen-Text kopiert. Grund:
Beim Abschluss denkst du an die Sweeps, und genau dieser Text stand im Feld
zweimal über Ralphs Baustufen.

**Wenn für Kaskade und Rolle schon eine Zeile steht, brechen beide Befehle
ab** und nennen Alt-, Neu- und Summenwert. Dann entscheidest du:
`--addieren` (es lief noch etwas nach bzw. du arbeitest in einer zweiten
Sitzung an derselben Kaskade) oder `--ersetzen` (die Altzeile war eine
Fehlmessung). Nichts wird stillschweigend überschrieben — im Feld sind so
5,5515 USD spurlos aus einem Ledger verschwunden.

Buchst du für eine **andere** als die aktive Kaskade, hänge `--kaskade <N>`
an: Ohne den Schalter nimmt das Werkzeug die Nummer aus `.ralph-plan`, und
die zeigt nach einem Closeout noch auf die **vorige** Kaskade.

**Warum das nicht optional ist:** Der Architekt läuft interaktiv, außerhalb der
Kostenlogs. Ohne diesen Schritt bleibt seine Sitzung strukturell unerfasst — im
Ursprungsprojekt waren das real rund 16 USD pro Session. Der Kostenabschluss
gehört **nach** den Lauf, niemals in eine Loop-Stufe.

> ### Die Regel für jede interaktive Sitzung
>
> **Jede interaktive Sitzung bucht genau einmal — zweimal zählt doppelt,
> keinmal ist unwiederbringlich verloren** (`Kit-BL-116`, `Kit-BL-165`).
>
> Die beiden Hälften zeigen in **entgegengesetzte** Richtungen, und einzeln
> führt jede in einen Fehler. Wer nur die erste kennt, bucht aus Vorsicht
> seltener — und verliert Sitzungen.
>
> - **Nicht zweimal.** Zwei Closeouts in derselben Sitzung messen **dasselbe**
>   Transkript ein zweites Mal; der erste Betrag wandert erneut ins Ledger.
>   Dafür gibt es `--addieren`/`--ersetzen` oben: Der zweite Aufruf bricht ab
>   und lässt **dich** entscheiden.
> - **Und nicht keinmal.** `sitzung-messen` liest das **zuletzt geänderte**
>   Transkript, also die *laufende* Sitzung — nicht das Projekt als Ganzes.
>   Eine Sitzung, die nicht bucht, wird deshalb **nie** gemessen: Ihr
>   Transkript ist eine eigene Datei, die keine spätere Messung je anfasst.
>   Die Kosten sind nicht „später fällig", sie sind **weg**.
>
> **Der häufigste Fall, und er entsteht aus einem Rat dieses Kits:** Nach
> einem gebuchten Closeout beginnst du für die nächste Kaskade eine **neue**
> Sitzung. Planst du darin K(N+1), bucht diese Sitzung selbst nichts — und
> beim Closeout von K(N+1) wird nur *dessen* Transkript gemessen. Die gesamte
> Planungsarbeit fällt aus dem Ledger.
>
> **Also:** Eine Planungssitzung ohne Closeout bucht ihre Kosten selbst, mit
> `sitzung-messen --projekt . --buchen <domaene> --kaskade <N+1>`.
> Was trotzdem durchrutscht, findet `sitzungen-pruefen` (`Kit-BL-279`).

**Was `<domaene>` ist:** der Arbeitsstrang, auf den die Kosten gebucht werden —
bei den meisten Projekten schlicht `produkt`. **Dieses Projekt führt genau eine
Domäne**, solange du in `{{KONFIG}}` nichts anderes einträgst. Mehrere sind
nur sinnvoll, wenn *dieses* Projekt fachlich getrennte Stränge hat (etwa
`backend frontend`). Eine eigene Domäne für die Arbeit am T.E.A.M. brauchst du
**nicht**: Am Team wird hier nicht entwickelt — was dir am Team auffällt, geht
über `{{RUF}}kit-melden{{ENDUNG}}` ins Kit-Repo zurück und wird dort verbucht.

**Wenn nach dem Closeout noch eine Rolle lief** (z. B. ein Frank-Fix), bricht ein
zweiter `--rollen-abschluss` ab, statt die erste Buchung zu überschreiben, und
nennt Alt-, Neu- und Summenwert. Den Nachlauf buchst du mit
`--rollen-abschluss <N> <domaene> "" --addieren` dazu; `--ersetzen` gibt es für
den Fall, dass die alte Zeile schlicht falsch war.

**Prüfen statt glauben:**

```bash
{{RUF}}team-status{{ENDUNG}} --ledger-pruefen
```

Sagt dir, ob für jede Kaskade alles gebucht ist: fehlt eine Zeile je Quelle
(`ralph`/`roles`/`architekt`), liegen unarchivierte Logs herum, obwohl die
Kaskade schon abgeschlossen ist, **liegen Logs herum, die älter sind als die
laufende Kaskade** (dann wurde ein früherer Durchgang gebaut und nie
abgeschlossen — im Feld lagen so 33,89 USD ungebucht in den Logordnern, ohne
dass irgendetwas rot wurde), und — die eigentliche Probe — **ergeben die
archivierten Rohlogs mehr, als im Ledger steht?** Diese letzte Frage stellt die
Gegenkennzahl aus einer **anderen** Quelle als das Ledger selbst. Genau daran
hakte es dreimal: Die schwersten Kostenfehler des Kits (`Kit-BL-1`, `Kit-BL-4`, `Kit-BL-5`)
sind alle **nicht** durch ein Werkzeug aufgefallen, sondern dadurch, dass ein
Mensch den Bericht neben das Ledger hielt. Exit `4` heißt Warnbefunde, `0`
sauber. Warnungen laufen bei jedem `--budget` ungefragt mit.

**Die Architekt-Zeile in `--budget` liest du an ihrer Beschriftung**, nicht aus
dem Gedächtnis: Sie gilt für **eine** Kaskade (`Architekt K3 …`), während jede
andere Zeile des Blocks lebenslang kumuliert, und sie sagt selbst, ob sie im
`Gesamt` schon steckt. `geschätzt` heißt „nicht im Gesamt enthalten" (der Wert
ist eine Live-Schätzung, keine Ledger-Zeile) — sobald du sie per
`--architekt-abschluss` gebucht hast, springt sie auf `echt, im Gesamt
enthalten` und darf **nicht** noch einmal draufgerechnet werden.

```bash
{{PYTHON}} team/tools/zitat_lint.py
```

Meldet Plandateien, die einen **erledigten** Backlog-Eintrag noch als offene
Frage zitieren — der Fall, der sonst erst auffällt, wenn dir jemand einen
Kandidaten vorlegt, den es nicht mehr gibt. Exit `3` = Befunde, kein Blocker.

Der Architekt schreibt außerdem ein `{{PLAN_ORDNER}}/kaskade-N-abschluss.md`.
Der Terminal-Abschlussbericht ist flüchtig; das Protokoll bleibt im Git.

**Schneidest du eine Version, bleiben im neuen `[Unreleased]`-Block die leeren
Überschriften stehen** (`### Added`, `### Changed`, `### Fixes`; `Kit-BL-369`).
Ralph und Frank tragen dort ein — finden sie eine Überschrift nur unter der
alten Version, landet ihr Eintrag dort. Im Feld traf das drei von fünf Fixen
und sechs von sieben Stufen, und in den nächsten Versionsnotizen fehlten sie.
Der Abschlussbericht der Vollautomatik nennt jeden solchen Eintrag.

---

## Befehle im Überblick

| Bash-Bahn (Linux · WSL) | pwsh-Bahn (Windows ohne WSL) | Wirkung |
|---|---|---|
| `./vollautomatik.sh` | `.\vollautomatik.cmd` | ganze Kaskade automatisch |
| `./vollautomatik.sh --pruefen` | `.\vollautomatik.cmd --pruefen` | nur die Startprüfung, ohne Start — der Konsistenz-Check der Sequenz |
| `./vollautomatik.sh --lokal` | `.\vollautomatik.cmd --lokal` | der Weg für **diesen** Lauf, statt der Konfiguration: `--lokal`, `--openrouter` oder `--entfernt` — an jedem Einstieg einer Rolle, an Halb- und Vollautomatik, Fix-Phase und `team-status` (`Kit-BL-354`) |
| `./halbautomatik.sh [rolle]` | `.\halbautomatik.cmd [rolle]` | ein Schritt, Entscheidung bei dir |
| `./fixphase.sh` | `.\fixphase.cmd` | nur die Fix-Phase (Frank ↔ Axel) mit Deckel, Bremse und Bericht |
| `./team-status.sh` | `.\team-status.cmd` | Pipeline, Beutebuch, Kaskadenstand |
| `./team-status.sh --watch` | `.\team-status.cmd --watch` | **dasselbe live**, Refresh alle 5 s · `Strg+C` beendet |
| `./team-status.sh --budget` | `.\team-status.cmd --budget` | Kontostand, API vs. Abo getrennt |
| `./team-test.sh` | `.\team-test.cmd` | Regressionstests der **Team-Infrastruktur** |
| `{{PYTHON}} team/tools/beutebuch.py list` | *(gleich)* | alle Funde mit Status |
| `{{PYTHON}} team/tools/protokolle.py ablegen` | *(gleich)* | die Sitzungsprotokolle dieses Projekts nach `.team-protokolle/` holen — nicht versioniert, keine Rolle liest dort von sich aus (`Kit-BL-242`). `kosten.py sitzung-messen --buchen` tut es selbst; Claude Code löscht seine eigenen Protokolle nach 30 Tagen (`Kit-BL-398`) |
| `{{PYTHON}} team/tools/prozesse.py pruefen` | *(gleich)* | Waisen-Kandidaten unter den Prozessen dieses Projekts, mit Begründung — räumt nichts ab (`Kit-BL-278`) |
| `{{PYTHON}} team/tools/steuerzeichen.py pruefen` | *(gleich)* | Steuerzeichen in den geänderten Dateien, mit Datei:Zeile — ein `\b`, das auf dem Weg in die Datei zum Byte 0x08 wurde. `--seit <commit>` prüft, was die Commits seither neu bringen (ein Byte, das schon vorher dastand, nur als Hinweis, `Kit-BL-365`), `--versioniert` alles (`Kit-BL-327`) |
| `{{PYTHON}} team/tools/changelog.py pruefen --seit <commit>` | *(gleich)* | stehen die CHANGELOG-Einträge seit `<commit>` im `[Unreleased]`-Block, nicht unter einer Version? Frank und Ralph fragen es nach jeder Quittung, der Abschlussbericht für den ganzen Lauf (`Kit-BL-369`) |
| `{{PYTHON}} team/tools/gegenprobe.py pruefen --datei <test> --start <commit> --befehl "<einzeltest>"` | *(gleich)* | Franks Gegenprobe: der Reproducer `<test>` in zwei eigenen Arbeitsbäumen — mit dem Fix (HEAD) muss er grün sein, am Stand `<commit>` ohne den Fix rot; Exit 3 heißt, er ist schon ohne den Fix grün. Frank fährt das nach jedem Fix selbst, wenn `TEAM_EINZELTEST` gesetzt ist (`Kit-BL-351`) |
| `{{PYTHON}} team/tools/programmstufe.py fahren --plan <plan> --stufe <N> --befehl "<programm>" --log <datei>` | *(gleich)* | baut eine Stufe mit dem Programm statt der CLI und prüft die Quittung — so ruft es Ralph bei `TEAM_WEG_RALPH=lokal`. Exit 0 quittiert, 47 nicht, 2 vorab abgelehnt (das Programm lief nicht); `changelog --log <datei>` trägt die quittierte Stufe in den `[Unreleased]`-Block ein (`Kit-BL-352`) |
| `{{PYTHON}} team/tools/programmstufe.py rolle --rolle <rolle> --befehl "<programm>" --log <datei> …` | *(gleich)* | fährt Harry, Marv, Frank oder Axel mit ihrem Programm statt der CLI, prüft am Diff und bildet den Ausgang ab — so rufen es die Einstiege bei `TEAM_WEG_<ROLLE>=lokal`. `--hilfe` zeigt die Tabelle der Ausgänge (`Kit-BL-354`) |
| `{{PYTHON}} team/tools/konsolenprobe.py pruefen --befehl "<smoke>"` | *(gleich)* | nur unter Windows: der Smoke-Test einmal in einer eigenen Konsole mit eingeschaltetem Strg+C, wie in deinem Terminal — die Rollen erben eine Konsole, die Strg+C ignoriert. Die pwsh-Vollautomatik fährt das am Ende selbst (`Kit-BL-353`) |
| `{{RUF}}kit-melden{{ENDUNG}} neu --titel "…"` | *(gleich, mit `.cmd`)* | Fund **am T.E.A.M. selbst** melden — siehe unten |

Jeder Befehl hier und jedes Werkzeug unter `team/tools/` nennt mit `--hilfe`
(auch `--help`, `-h`) seinen Gebrauch und tut dann nichts weiter — auch hinter
einem Verb, das schreiben würde (`Kit-BL-223`, `Kit-BL-329`).

> **Das Monitoring ist schon da.** `--watch` zeichnet denselben Block alle 5 s
> neu — Pipeline, Beutebuch, Kaskadenstand, laufende Sperre. Es steht hier,
> weil es zwei Kaskaden lang nur im Kommentarkopf des Skripts stand und ein
> Stakeholder daraufhin fragte, ob ihm ein Update fehle. **Es fehlte nichts,
> es war nur nicht auffindbar** (`Kit-BL-183`).
>
> Was `--watch` **nicht** kann: eine Zeilenspur mitschreiben. Es zeichnet neu,
> hängt nicht an — was einmal durchgelaufen ist, ist weg. Wer den Verlauf
> braucht, liest das Lauf-Log unter `.team-logs/` mit (`tail -f` bzw.
> `Get-Content -Wait`).

**Welche Spalte für dich gilt:** die linke, wenn du unter Linux oder in einer
WSL-Distro arbeitest; die rechte, wenn du Windows **ohne** WSL benutzt. Nicht
das Betriebssystem entscheidet, sondern die Shell — WSL ist Windows und steht
trotzdem links.

**Fehlt eine der beiden Spalten in deinem Projekt?** Wenn hier keine `.cmd`-
und `.ps1`-Dateien liegen (oder umgekehrt keine `.sh`), ist diese Bahn bei der
Installation ausdrücklich **abgewählt** worden (`--nur-bash` / `--nur-pwsh`).
Das ist kein Defekt, und ein `--update` ändert daran nichts: Es **hält** die
Bahn, die hier liegt (`Kit-BL-147`). Zurückholen musst du sie **ausdrücklich**
— das macht das Projekt wieder vollständig, samt der fehlenden Konfiguration:

```bash
bash <kit-pfad>/bash/install.sh . --update --beide-bahnen
```

```powershell
pwsh -File <kit-pfad>\pwsh\install.ps1 . -Update -BeideBahnen
```

Beide Spalten tun dasselbe — es sind zwei Schreibweisen, kein Funktionsunterschied.
Die letzte Zeile steht bewusst als *(gleich)* da: Die Werkzeuge sind Python und
werden auf beiden Wegen identisch aufgerufen.

`{{RUF}}team-test{{ENDUNG}}` prüft **nicht** dein Projekt. Dein Testbefehl ist:
`{{SMOKE_TEST}}`

> **Regel: Der Smoke-Test darf keine Umgebung setzen, die die Doku nicht nennt.**
> Jeder Befehl, den deine Doku einem Menschen nennt, muss in der Verifikation
> buchstabengetreu vorkommen — gleiche Argumente, gleiche Umgebung, kein
> zusätzliches `PYTHONPATH`, kein stilles `cd`. Sonst passiert, was im Feld
> passiert ist: Der dokumentierte Startbefehl war kaputt, der Smoke-Test meldete
> grün, und gefunden hat es niemand aus dem Team — sondern der Mensch, als er
> das Produkt zum ersten Mal selbst startete.

---

## Wenn der Fehler am Team liegt, nicht an deinem Projekt

Manchmal ist der Fehler nicht deiner. Erkennungsmerkmal: Er steckt in `team/`,
in einem Entrypoint hier in der Wurzel oder in einer Regel aus
`CLAUDE.md`/`TEAM.md` — **nicht** in deinem Produktivcode. Dann trifft er jede
weitere Installation, und dieses Projekt repariert ihn bei jedem `--update`
aufs Neue.

```
{{RUF}}kit-melden{{ENDUNG}} neu --titel "Kurz, was schiefging"
```

Das legt einen Entwurf unter `{{PLAN_ORDNER}}/kit-meldungen/` an. Ausfüllen,
dann:

```
{{RUF}}kit-melden{{ENDUNG}} pruefen                # Exit 4 = bitte ansehen
{{RUF}}kit-melden{{ENDUNG}} ablegen <datei>        # Kit liegt daneben — kein gh nötig
{{RUF}}kit-melden{{ENDUNG}} senden <datei>         # Pull Request — fragt vorher
```

**Welchen der beiden Wege du nimmst, hängt davon ab, wem das Kit gehört:**

| Du bist | Weg | Warum |
|---|---|---|
| **fremder Kit-Nutzer** | `senden` — Pull Request | Du hast keine Schreibrechte am Kit; der PR ist dein Weg hinein |
| **Owner des Kits** | `ablegen` **plus** eine `BL-n`-Zeile im Kit-Backlog | Ein PR gegen dein eigenes Repo hieße, deine eigene Meldung zu reviewen und zu mergen. Ohne die Unterscheidung erzeugt jedes deiner Feldprojekte Zweige, PRs und Issues am eigenen Repo — eine Vorgangs-Historie, die keine Vorgänge abbildet (`Kit-BL-187`) |

`senden` erkennt den Owner am GitHub-Konto, bricht ab und nennt den richtigen
Weg — du musst es nicht wissen, bevor du tippst.

**`ablegen` committet, aber pusht nicht** (`Kit-BL-168`). Owner zu sein löst die
Frage der **Zuständigkeit**, nicht die der **Veröffentlichung**: Das Kit-Repo
ist öffentlich, und deine Meldung ist beim Lesen einer privaten Codebasis
entstanden. Angekommen ist sie mit dem Commit: Der Maintainer liest sie im
Kit. Pushen tut sie der Maintainer, wenn er den Text gelesen hat; ein Berater
oder eine Rolle pusht das Kit nie und schlägt es auch nicht vor (`Kit-BL-517`). Eine
`BL-`Nummer steht bewusst nicht in der Datei — die vergibt der Maintainer beim
Triage.

**Drei Dinge, die du wissen solltest:**

- **Deine Meldung wird öffentlich.** `pruefen` sucht deshalb absolute Pfade,
  Konto- und Rechnernamen, Schlüssel — und den **Namen dieses Projekts**, auch
  jeden Teil davon ab fünf Zeichen, mitten im Wort ebenso (`Kit-BL-516`). Das
  Kit führt seine Feldbelege unter Kürzeln (`Feld A` …) statt unter Namen; für den
  Beleg zählt die *Lage* eines Projekts (Plattform, Bahn, Greenfield oder
  Bestand), nicht sein Name. `senden` geht über Befunde nur hinweg, wenn du es
  ausdrücklich sagst.
- **Senden ist deine Entscheidung, nicht die einer Rolle.** Der Architekt und
  Frank dürfen eine Meldung *schreiben* — das steht in ihren Briefings. Senden
  darf nur ein Mensch: Ein Pull Request wirkt nach außen und lässt sich nicht
  zurückholen.
- **Kein `gh` installiert?** Dann gibt `senden` einen vorbefüllten Issue-Link
  aus; ein Browser und ein GitHub-Konto genügen. Die Meldung bleibt in jedem
  Fall als Datei liegen.

**Trag den Fund außerdem in `{{PLAN_ORDNER}}/backlog.md` ein** und setz den
Status auf „ans Kit gemeldet (…)". Sonst weiß niemand, ob der Rückkanal wirklich
bedient wurde — und ein lokaler Fix hat eine Verfallszeit: Er endet beim
nächsten `--update`.

---

## Exit-Codes — was sie bedeuten

| Code | Bedeutung | Was tun |
|---|---|---|
| `0` | durchgelaufen | Closeout machen |
| `1` | **echter Fehler** | Log lesen, Ursache beheben |
| `2` | **kein Lauf gestartet** — falsche Option, zwei verschiedene Zurufe, oder die Startprüfung hat angehalten: Plan nicht committet, kein Red-Team-Fokus oder (lokal) kein `fokus`-Zaun im Plan, ein Weg ohne Programm, ein unbekannter Weg, Pfade, die nicht zum Programm passen, über OpenRouter ohne Schlüssel (`Kit-BL-333`, `Kit-BL-336`, `Kit-BL-354`); ebenso eine lokale Rolle, die vorab abgelehnt hat | nichts gekostet. Die Meldung nennt den Weiterweg (Commit-Befehl, `TEAM_REDTEAM_FOCUS` setzen oder `TEAM_REDTEAM_OHNE_FOKUS=1`, den Zaun anlegen, den Wert angleichen), dann erneut starten. |
| `3` | nichts zu tun | normal, kein Fehler |
| `42` | **Session-Limit**, **Abo-Anmeldung abgelaufen** oder **Wiederanlauf nach einem Abbruch** — Lauf pausiert | **kein Fehler.** Kein Datenverlust, State steht. Beim Limit später erneut starten; bei abgelaufener Anmeldung erst neu anmelden (`claude` starten, `/login`); nach einem abgebrochenen Rollenaufruf erst die liegengebliebenen Änderungen sichten (committen oder verwerfen) — die Zeile darüber sagt, welcher Fall vorliegt. |
| `43` | **Stufe fertig, Quittung fehlt** | **Nicht neu bauen.** Erst prüfen: hat die Rolle committet, ist der Smoke-Test grün? Wenn ja: von Hand quittieren (`echo <nächste Stufe> > .ralph-state`) und weiterlaufen lassen. |
| `44` | **Lauf durch, aber das Gate ist rot** — die Suite war am Ende nicht grün (`Kit-BL-256`) | **Nicht als fertig behandeln.** Der Bericht nennt die erste rote Meldung. Den roten Baum reparieren; ist er grün, die Gate-Datei löschen, die der Bericht nennt. |
| `46` | **Fund an den Menschen eskaliert** (`frank`, `Kit-BL-372`; lokal auch `axel`, `Kit-BL-354`) — sein Fix braucht einen Entscheid oder einen Lauf, den nur du liefern kannst, oder der Test war schon ohne Fix grün (`Kit-BL-351` — das fährt das Kit nach jedem Fix selbst nach, wenn `TEAM_EINZELTEST` gesetzt ist); lokal auch, wenn die Antwort des Modells auch in Teilen ohne Form blieb (Exit 7 des Programms). Ebenso **der Architekt über sein Programm** (`architekt`, Welle S4): Plan, Aushärtung oder Abschluss sind offen (Exit 7 des Programms) | Die Zeile `Stand` des Funds nennt, was fehlt. Beim Architekten steht die Meldung des Programms über der Zeile, beim Abschluss die Fragen-Datei. Liefern oder entscheiden, dann den Fund wieder auf `an Frank übergeben` setzen. Die Vollautomatik hält dafür nicht an; ihr Abschlussbericht nennt den Fund. |
| `45` | **Arbeit fertig, aber Steuerzeichen im Ergebnis** (`Kit-BL-327`) | **Nicht neu bauen** — Stufe bzw. Fund ist schon quittiert. Die genannten Stellen reparieren (das Byte durch sein Escape ersetzen, mit dem Werkzeug zum Bearbeiten von Dateien), committen, erneut starten. Gehört ein Zeichen absichtlich hinein: `<pfad> steuerzeichen-erlaubt` in `.gitattributes`. |
| `47` | **Stufe über das Programm nicht quittiert** (bei `TEAM_WEG_RALPH` `lokal` oder `openrouter`, `Kit-BL-352`) — das Programm endete nicht mit Exit 0 und einem Commit, ließ den Baum schmutzig, hat die Abnahmetests verändert oder lief lokal bestellt doch über OpenRouter. Ebenso eine **Prüfrolle, die über ihr Programm läuft** (`Kit-BL-354`): Sie hat außerhalb ihrer Zone committet, Abnahmetests angefasst, den Baum schmutzig gelassen oder die Frist gerissen. Und **der Architekt über sein Programm** (Welle S4): Es hat committet, außerhalb seiner Zone geschrieben, eine vorhandene Abnahmequelle oder den Plan geändert, oder `plan` endete ohne Plan | Den Bericht des Programms lesen (über der Zeile und im Log der Stufe unter `.ralph-logs/`, bei einer Rolle unter `.team-logs/`). Nichts ist zurückgerollt, `.ralph-state` und die Stände der Sweeps stehen. Dann entscheiden: die Stufe von Hand bauen, sie für einen Lauf über OpenRouter bauen lassen (`{{RUF}}ralph{{ENDUNG}} --openrouter`, bei einer Rolle ebenso) oder den Plan ändern und neu starten. |
| `130` | **abgebrochen**, mit Strg+C | denselben Befehl noch einmal: Er fährt ab der Stufe weiter, an der er stand. Endet er mit `42`, liegt halbe Arbeit im Baum: siehe dort. |

`42` ist die häufigste Verwechslung: Das ist kein Absturz, sondern eine saubere
Pause. Nichts ist verloren, der Lauf setzt beim nächsten Start fort.

**Eine abgelaufene Abo-Anmeldung hält den Lauf an, statt auf die API
auszuweichen** (`Kit-BL-316`). Liegt ein API-Schlüssel bereit, fährt das Team
einen gescheiterten Abo-Aufruf einmal über die API nach — bei einem Limit oder
Netzfehler ist das richtig, denn der nächste Aufruf versucht es wieder im Abo.
Eine abgelaufene Anmeldung geht aber nicht von selbst vorüber: Im Feld lief so
der Rest eines Laufs über die API, rund 12,5 USD für ein Neu-Anmelden.

**Nach einem abgebrochenen Lauf sichtest du, bevor es weitergeht**
(`Kit-BL-326`). Endet ein Lauf, während eine Rolle arbeitet — Fenster zu,
Neustart —, liegt ihre halbe Arbeit im Arbeitsbaum, und ihr Guard lief nie zu
Ende. Startest du dieselbe Zeile neu, hält der Lauf vor der ersten Rolle mit
`42` an und nennt Rolle, Sitzung und Pfade: Was taugt, committest du, den Rest
verwirfst du, dann startest du erneut. Ohne die Pause übernähme die nächste
Rolle die Änderungen ungeprüft. Ist der Baum sauber, geht es mit einem Hinweis
weiter. Die Kosten des abgebrochenen Aufrufs sind unbekannt, nicht null: Sein
Stub im Log-Ordner trägt die Sitzungskennung, über die
`kosten.py sitzung-messen` sie aus dem Transkript misst.

**Lehnt das Modell einen Aufruf über seine Schutzregeln ab**, steht im Log
`API Error: … safeguards flagged this message … [cyber]`. Das trifft vor allem
Harry und Marv, deren Arbeit Angriffswege sind. Der Aufruf läuft dann einmal
über die API (wenn ein Schlüssel bereitliegt) und wird so benannt; der
Abschlussbericht zählt solche Fallbacks mit Grund und Betrag. Prüft dein Red
Team regelmäßig Sicherheitscode, nennt die Fehlermeldung selbst einen Weg:
Anthropic bietet ein *Cyber Verification Program* an, das diese
Unterbrechungen für legitime Sicherheitsarbeit verringern soll.

`43` ist die zweite: Die Rolle hat ihre Sitzung beendet, ohne zu quittieren —
meist, weil sie auf einen Hintergrund-Task wartete. Headless hält die CLI die
Sitzung dafür höchstens zehn Minuten offen und stoppt den Task dann
(`Kit-BL-337`). Das Log meldet trotzdem Erfolg. **Die Arbeit ist
in diesem Fall meistens fertig**; ein Neustart wirft sie weg und zahlt sie noch
einmal (im Feld viermal passiert, zusammen 19,47 USD). Die Meldung des Loops
nennt die zwei Prüfungen, die vorher zu machen sind.

Meist erledigt der Loop sie selbst: Seine **Selbstprüfung** sieht nach Arbeit,
Test und grünem Smoke-Test und quittiert die Stufe, wenn alles stimmt. Läuft
der Testlauf der Rolle beim Sitzungsende noch, **wartet** sie auf ihn — bis
`TEAM_SMOKE_TEST_TIMEOUT` — und misst danach selbst (`Kit-BL-315`).
`TEAM_SELBSTPRUEFUNG_WARTEN=<Sekunden>` vor dem Aufruf ändert die Frist, `0`
schaltet das Warten ab. Fehlt dem Smoke-Test ein Paket wie `pytest-xdist`,
sagt sie das, statt einen roten Baum zu melden (`Kit-BL-320`).

---

## Wo was liegt

```
{{KONFIG}}          ALLE Projektwerte — der einzige Ort zum Ändern
CLAUDE.md               Regeln für die KI-Rollen (geltendes Recht)
{{PLAN_ORDNER}}/        Kaskaden-Pläne, Beutebuch, Ermittlungsakten, Roadmap
raw/ Clippings/         Dein Rohmaterial — nur du legst ab, das T.E.A.M. liest nur
.obsidian/              Obsidians Arbeitsfläche — das T.E.A.M. ignoriert sie komplett
team/                   Team-Infrastruktur (lib, tools, prompts, tests)
.budget-ledger          Kostenbasis — committet, nicht ignorieren
.ralph-plan             Zeiger auf den aktiven Plan
.ralph-state            nächste zu bauende Stufe
```

**Einen Wert ändern?** Immer in `{{KONFIG}}`. Er wirkt sofort in allen
Rollen, ohne Neuinstallation.

### Zog das Team in eine gewachsene Codebasis ein?

Zwei Werte in `{{KONFIG}}` tragen dann Gewicht, die im neuen Projekt leer
bleiben dürfen:

| Wert | Wozu |
|---|---|
| `TEAM_WEITERER_CODE` | Code außerhalb von `{{PRODUKTIVCODE}}`, der mitgeprüft werden soll: Einstiegspunkt in der Wurzel, Build-/Deploy-Skripte. Was hier nicht steht, greift das Red Team **nie** an — und ein sauberer Sweep sieht trotzdem aus wie ein sauberes Projekt (`Kit-BL-52`). |
| `TEAM_TEST_ORDNER_BESTAND` / `TEAM_PLAN_ORDNER_BESTAND` | Was beim Einzug schon in den beiden Schreibordnern lag. Der Guard schlägt dort **nicht** an — Harry, Marv und Axel dürfen dort schreiben und löschen. Die Einträge werden den Rollen im Prompt als fremdes Eigentum genannt: neue Dateien anlegen ja, Bestehendes anfassen nein (`Kit-BL-51`). |

Der Installer füllt beides beim Einzug und warnt, wenn Plan- oder Test-Ordner
belegt sind. **Die harte Variante** bleibt der eigene, leere Plan-Ordner
(`team-plans/`): Dann ist die Grenze Mechanik statt Prompt-Auflage.

### Zeigt dein Programm erst im Lauf, was es tut?

Ein Spiel, eine App im Emulator, eine Oberfläche: Der Smoke-Test prüft dort nur,
was statisch prüfbar ist. Dann trag in `{{KONFIG}}` bei `TEAM_LAUFZEIT_BELEG`
in einem Satz ein, **wo** das laufende Programm seine Belege schreibt (etwa das
Log der Engine oder `adb logcat -s <Tag>`). Ab dann bauen die Rollen
Logzeilen samt Auswerteregel ein, das Red Team sucht Behauptungen ohne Beleg,
und der Architekt belegt die Abnahme aus dem Log (`Kit-BL-325`). **Du
beobachtest und berätst** — Look and Feel und Entscheidungen; Werte abzulesen
und mitzuschreiben ist nicht mehr deine Arbeit. Eine Handabnahme bekommst du
als kopierfertigen Block mit einer Frage je Zeile. Das Verfahren steht im
Kit-Repo unter `doku/laufzeit-belege.md`.

Steht die **Auswerteregel** fest, trag ihren Pfad bei
`TEAM_LAUFZEIT_AUSWERTUNG` und das Präfix ihrer Logzeilen bei
`TEAM_LAUFZEIT_PRAEFIX` ein (`Kit-BL-375`): Ändert ein Fix eine solche
Logzeile und lässt die Regel liegen, sagt Franks Quittung es dir.

### Lässt sich eine einzelne Testdatei fahren?

`TEAM_EINZELTEST` in `{{KONFIG}}` ist der Befehl für **eine** Testdatei;
`{datei}` steht für ihren Pfad (`Kit-BL-351`). Mit ihm prüft das Kit nach
jedem Fix von Frank selbst, was sein Dreisatz verlangt: Der Reproducer ist mit
dem Fix grün und **ohne ihn rot** — gefahren in zwei eigenen Arbeitsbäumen, dein
Arbeitsbaum bleibt unberührt. Ist er ohne den Fix schon grün, prüft er nichts,
was der Fix geändert hat; dann kommt der Fund mit Exit 46 zu dir, und Franks
Commits bleiben stehen, bis du entscheidest. Fährt dein Smoke-Test pytest, hat
der Installer den Wert vorbelegt. Leer läuft die Gegenprobe nicht, und Frank
sagt es bei jedem Fix.

### Baut ein Programm die Stufen?

Ein lokales Modell baut oft nicht über die Agenten-CLI, sondern über ein
eigenes Programm. Dann trag in `{{KONFIG}}` `TEAM_WEG_RALPH` auf `lokal` und bei
`TEAM_PROGRAMM_BAU` den Befehl ein; `{plan}` und `{stufe}` stehen für Plan und
Stufe (`Kit-BL-352`). Ab dann ruft der Loop je Stufe das Programm statt Ralph.
Quittiert ist die Stufe, wenn das Programm mit Exit 0 endet, mindestens einen
Commit gemacht hat, den Baum sauber lässt und die **Abnahmetests unverändert**
lässt. Die schreibt der Architekt vor dem Bau unter
`<planstamm>/stufe-<N>/<ziel>` — der Planstamm ist der Pfad der Plandatei ohne
`.md`. Ein Promise gibt es nicht. Jeder andere Ausgang hält den Loop mit Exit
47 an, ohne Rückfall auf die CLI und ohne Rollback (siehe Exit-Codes).

Den CHANGELOG-Eintrag der Stufe schreibt der Loop selbst, in einem eigenen
Commit `docs(stufe<N>): CHANGELOG`. Im Ledger steht die Bauzeile mit 0 USD und
`auth` `lokal`; Sekunden und Token stehen im Quellenfeld. Baut das Programm
über OpenRouter (Weg `openrouter`, unten), zählt sein Betrag wie bei der CLI
unter `api`, mit demselben Deckel je Stufe. `TEAM_PROGRAMM_BAU_FRIST` (Default 10800 s)
schützt den Loop vor einem hängenden Programm. Harry, Marv und Axel sehen die
Abnahmetests im Plan-Ordner als fremdes Eigentum. `{{RUF}}vollautomatik{{ENDUNG}} --pruefen`
nennt den Weg, über den gebaut wird.

### Die Werkbank des Kits (install --lokal)?

Das Kit bringt seine eigene Werkbank mit (Skizze H, Welle S5a): ein Programm, das
dem lokalen Modell kleine, feste Aufträge gibt und das Ergebnis selbst prüft. Sie
kommt nur mit `install --lokal` (pwsh `-Lokal`) ins Projekt, nach
`team/werkbank/`. Dazu legt der Installer `werkbank.toml` in die Wurzel, wenn
sie fehlt, trägt `/notizen/` in die `.gitignore` ein und setzt in einer frisch
geschriebenen `{{KONFIG}}` die Befehle des Baus, der Prüfrollen und des
Architekten auf die Werkbank (Wellen S5a bis S5c). Statt der `CLAUDE.md` legt
er eine kurze `AGENTS.md` an (`Kit-BL-420`, Welle S15a): Zweck, Technik,
Prüfbefehl und wo was liegt. Cline liest sie von selbst; die Regeln für
Claude Code braucht das local kit nicht, die Rollen tragen ihre Vorgaben in
der Werkbank. Eine `CLAUDE.md`, die schon da ist, bleibt, wie sie ist.

Die Befehle in der `{{KONFIG}}`:

```bash
TEAM_PROGRAMM_BAU="$TEAM_PYTHON team/werkbank/werkbank.py bau {plan} {stufe}"
TEAM_PROGRAMM_HARRY="$TEAM_PYTHON team/werkbank/werkbank.py harry --plan {plan} --von {von}"
TEAM_PROGRAMM_MARV="$TEAM_PYTHON team/werkbank/werkbank.py marv --plan {plan} --von {von}"
TEAM_PROGRAMM_FRANK="$TEAM_PYTHON team/werkbank/werkbank.py frank {hm}"
TEAM_PROGRAMM_AXEL="$TEAM_PYTHON team/werkbank/werkbank.py axel {hm}"
TEAM_PROGRAMM_PLAN="$TEAM_PYTHON team/werkbank/werkbank.py plan {auftrag}"
TEAM_PROGRAMM_AUSHAERTUNG="$TEAM_PYTHON team/werkbank/werkbank.py aushaertung {plan} --lokal"
TEAM_PROGRAMM_ABSCHLUSS="$TEAM_PYTHON team/werkbank/werkbank.py abschluss {plan} --lokal"
```

- **Den Weg wählst du:** `TEAM_WEG_RALPH` und `TEAM_WEG_<ROLLE>` bleiben, wie
  sie sind. Für einen Lauf rufst du `--lokal` zu, für alle setzt du den Weg in
  `{{KONFIG}}` auf `lokal`. Die
  Werkbank liest keinen Weg — eine Tabelle `[wege]` in `werkbank.toml` gilt
  nicht, und `bau` nennt sie als Hinweis.
- **Was die Stufe tragen muss:** genau einen `bauauftrag`-Zaun — `aendern:` oder
  `neu:` je Datei, `lesen:`, `abnahme:` je Ziel unter dem Test-Ordner — und
  den Abnahmetest unter `<planstamm>/stufe-<N>/`. Die Ordner nimmt die Werkbank
  aus `{{KONFIG}}` (`TEAM_PRODUKTIVCODE`, `TEAM_TEST_ORDNER`,
  `TEAM_PLAN_ORDNER`, `TEAM_WEITERER_CODE`).
- **Was sie braucht:** LM Studio mit seinem Server (`WERKBANK_URL`, Vorgabe
  `http://127.0.0.1:1234`) und `lms` im PATH; über OpenRouter
  `OPENROUTER_API_KEY` und das Modell aus `werkbank.toml`. Die übrigen
  Einstellungen nennt `{{PYTHON}} team/werkbank/werkbank.py --hilfe`.
- **Modell und Karte** (Welle S96): Was LM Studio gerade geladen hat und mit
  welchem Fenster, zeigen `werkbank.py einstellen` und `stand`; ein größeres
  Fenster nutzt die Werkbank ganz. Sie lädt ihr Modell ohne den Teil für
  Bilder und mit bis zu drei Plätzen: `plan`, Harry und Marv fragen im Voraus,
  was sie gleich brauchen, und kommen zu demselben Ergebnis. Passt es nicht
  auf die Karte, lädt sie kleiner; `WERKBANK_ZUGLEICH=1` schaltet es ab. Ein
  Modell, das du in LM Studio geladen hast, nimmt sie nur auf Befehl:
  `werkbank.py einstellen --laufendes`.
- **Ein frisches Projekt** hat noch keinen Test: Die Werkbank baut trotzdem,
  die Abnahmetests der ersten Stufe sind dann die ersten Tests.
- **Der Architekt über die Werkbank** (`TEAM_WEG_ARCHITEKT` auf `lokal`):
  `aushaertung` schreibt die Scharfschalt-Sequenz des Kits nach
  `<planstamm>/sequenz.md` (Zeiger, `--pruefen`, Start, dann `&& architekt
  abschluss`) und daneben dasselbe als Skript (`<planstamm>/sequenz.sh`,
  unter Windows `<planstamm>/sequenz.ps1`): Den einen Befehl dafür nennt `{{PYTHON}}
  team/werkbank/werkbank.py stand`, sein Exit ist der der Kette, und nach
  einem Halt fährt er ab der Stufe des Loops weiter (`Kit-BL-460`).
  `abschluss` legt das Abschluss-Doc neben den Plan und fragt mit
  dem Weg `openrouter` OpenRouter. Ohne `--lokal` schreiben beide nur den Teil
  ohne Modell und lassen den Rest dir oder Claude.
- **Die Werkzeuge rund ums Modell** (Welle S5d) laufen nur auf deinen Befehl:
  `notiz`, `textmass`, `ausschau` (neue Modelle), `interview` (Techstack,
  Fragen unter `<Plan-Ordner>/techstack.md`), `stresstest` (die Maschine unter
  Last), `benchmark kurz|lang` (Modelle vergleichen, mit dem Messstand unter
  `team/werkbank/messstand/`) und `durchsicht` (alte Namen, Funktionen ohne
  Aufruf im Produktivcode). Die Daten der Maschine — Verläufe und die
  Datensätze der Benchmarks, einmal geladen mit `benchmark laden` — liegen
  unter `~/.werkbank/`, nie im Projekt. Die Fenster-Messung (`stresstest
  fenster`) bringt das Kit nicht mit.
- **Der Berater** (Welle S7a): `consultant` lädt das 72k, startet einen
  Vermittler auf `127.0.0.1:1235` und nennt die Einstellungen für Cline (OpenAI
  Compatible); mit `--entfernt` reicht der Vermittler an OpenRouter weiter.
  Vergisst der Berater bei einer langen Nachricht die kurze Fassung („TL;DR“),
  holt der Vermittler sie nach, und ein Bild, das nicht auf die Karte passt,
  macht er vorher kleiner (beides seit Welle S131).
  Einen Käfig bringt das Kit nicht mit: Cline sieht, was dein Editor sieht.
  Ende mit Strg+C. Sein Briefing für Cline legt `install --lokal` nach
  `.clinerules/consultant.md`, wenn es fehlt — danach gehört es dir. Zwei
  Stützen ohne Modell führen ihn (Welle S7b): `werkbank.py stand` sagt, wo die
  Kaskade steht und was als Nächstes kommt; `werkbank.py fakten <plan>` zeigt
  im Closeout die Belege der nächsten offenen Antwort. Auf deine Freigabe
  fährt der Berater die Zeile von `stand` selbst (Welle S37):
  `werkbank.py fahren` bittet seinen Vermittler, sie in dessen Terminal zu
  fahren, wie von Hand; vorher fragt er dich mit A (die Kaskade durch), B (ein
  Lauf) oder C (du fährst selbst). Nach der Buchung kommt die Handabnahme
  (Welle S43): Hat die Kaskade den Produktivcode geändert, schreibt er mit
  `werkbank.py handabnahme` kurze Schritte, und das Kit macht daraus deinen
  Leitfaden (Welle S118). Er liegt immer in `notizen/leitfaden.md`, geht im
  Editor von selbst auf, und `{{PYTHON}} team/werkbank/werkbank.py leitfaden`
  holt ihn jederzeit wieder. Du probierst aus, was gebaut ist, und antwortest
  mit A (passt), B (etwas stimmt nicht) oder C (später), bevor die nächste
  Kaskade beginnt.
- **Das Wissen je Sprache** (Welle S9a): kurze Karten unter
  `team/werkbank/wissen/<sprache>/`, die festlegen, wie das Projekt in seiner
  Sprache programmiert — je Thema eine Karte mit Regel, geprüftem Beispiel und
  dem, was man nicht tut. `{{PYTHON}} team/werkbank/werkbank.py wissen <sprache>`
  zeigt den Index, mit einem Thema dahinter die Karte. `plan` gibt dem Modell
  je Stufe bis zu drei passende Karten mit und nennt sie im Plan unter
  „Annahmen“; der Testschreiber bekommt immer die Karte zu den Tests. Karten gibt es für Bash, Python, JavaScript,
  PHP, Flutter (Dart) und PowerShell, dazu für die deutsche Sprache (`wissen deutsch`, Welle S130): Texte im Programm
  und auf einer Website, Zahlen, Antworten, Rechtschreibung, Grammatik und Stil. Der Berater liest sie, bevor er Texte
  in den Auftrag schreibt, und `plan` gibt jeder Stufe, in der jemand etwas liest, eine davon mit. Läuft das Programm im
  Browser, gibt es dazu, was der schon mitbringt (`wissen web`, Welle S131), nach MDN, der Referenz für das Web: Menüs
  und Dialoge, Formulare, Anordnung, hell und dunkel, Bewegung, Zeichenfläche, Ton und mehr, alles ohne Pakete. Eine
  Stufe, die davon handelt, bekommt eine davon statt ihrer dritten Karte. Das Update hält alle Karten aktuell.
- **Entwürfe für eine Website** (Welle S132): Soll eine Website neu entstehen oder anders aussehen, holt der Berater
  einen Spezialisten dazu, mit `werkbank.py spezialist`: ein Modell, das Entwürfe zeichnet. Das Hausmodell schreibt ihm
  drei ausführliche Aufträge, es malt drei Entwürfe, und du siehst sie nach rund drei Minuten im Browser. Nenn deinem
  Berater eine Nummer, auch mit einem Wunsch dazu („die 2, aber in Grün“); die Kaskade baut danach. Verschriebene Wörter
  im Bild stören nicht, die Texte nimmt die Kaskade aus dem Auftrag. Bekommt so eine fertige Seite ein neues Aussehen,
  entfallen alte Testfälle, die nur den bisherigen Stil wörtlich verlangten, und der Plan nennt ihre Zahl. Alles läuft auf dieser Maschine, mit ComfyUI im
  Ordner `~/ComfyUI`; das Update des Kits fasst ihn nie an. Es braucht eine NVIDIA-Karte ab 16 GB, 32 GB Arbeitsspeicher
  und rund 27 GB Platz, bisher nur unter Linux. Einmal einrichten, mit Rückfrage vor dem Download:
  `{{PYTHON}} team/werkbank/werkbank.py spezialist einrichten`. Selbst zeichnen, wenn der Berater zu ist:
  `{{PYTHON}} team/werkbank/werkbank.py spezialist comfyui` öffnet ComfyUI mit demselben Ablauf im Browser, Ende mit
  Strg+C. Eigene Modelle kommen in die Ordner darin, etwa `~/ComfyUI/models/checkpoints/`.
- **Die Mindestqualität im Bau** (Welle S9c): Vor den Abnahmetests prüft
  `bau` jede geänderte Datei mit `shellcheck` (Bash) oder `ruff` (Python),
  mit festen Regeln der Werkbank; JavaScript prüft die Werkbank selbst
  (`jsguete`, Welle S75e), ebenso PHP (`phpguete`, Welle S84a), PowerShell (`pwshguete`,
  Welle S110) und Dart, dort zusammen mit `dart analyze` (`dartguete`, Welle S92). Es zählt
  nur, was die Änderung neu hineinbringt; ein neuer Befund ist ein gescheiterter Versuch, und
  das Modell bekommt ihn. Fehlt das Werkzeug, baut `bau` wie bisher, und das Log sagt es.
- **In Flutter läuft die App nach jeder Stufe** (Welle S92a): Gibt ein Widget über einen
  Rückruf mehr mit als bisher, ließe sich die Seite, die ihn übergibt, bis zu ihrer
  eigenen Stufe nicht übersetzen. `bau` zieht die eine Zeile dann selbst nach, mit dem
  Kommentar `/* neuer Wert, noch ungenutzt */`; der Commit der Stufe trägt auch diese
  Datei. Nach der Stufe der Seite steht der Kommentar nirgends mehr.
- **Das Kit bedient selbst, was gebaut ist** (Wellen S90 und S93), als ersten Schritt
  von Harry und nach jedem Frank-Fix, ohne Modell. In PHP ruft es jede Seite auf, mit
  extremen Eingaben und ohne Datenbank. Eine Seite in JavaScript lädt es wie ein Browser,
  drückt jeden Knopf und füllt jedes Formular aus; es merkt auch, wenn beim Laden etwas
  verschwindet, ein Knopf nichts tut, Abschicken die Seite neu lädt (Welle S105), ein leeres
  Formular trotzdem etwas speichert oder nach dem Umbau fehlt, was der Mensch gespeichert
  hatte (Welle S106).
  Eine App in Flutter bedient es auf unsichtbaren
  Handys, auch bevor sie ihre Daten geladen hat und mit Daten, die sie nicht lesen kann;
  es merkt auch, wenn die Seite nicht zeigt, was sich geändert hat, und wenn ein schneller
  Doppelklick auf einem langsamen Handy etwas doppelt einträgt. Je Ursache entsteht
  ein Fund mit einem Test des Kits. All das tut es schon in `plan`, an den
  Vorlagen, bevor etwas gebaut ist: Was nicht stimmt, schreibt das Modell gleich neu.
  Von Hand: `{{PYTHON}} team/werkbank/werkbank.py absturzprobe`. Der Berater bekommt das
  Ergebnis in Stücken, denn Cline beendet jeden seiner Befehle nach 30 Sekunden (Exit 7:
  läuft noch, derselbe Befehl noch einmal).
- **Ihre Tests** laufen nach den Team-Tests, in einem eigenen Lauf:
  `{{RUF}}team-test{{ENDUNG}}` ohne weitere Argumente fährt beide; einzeln
  `{{PYTHON}} -m pytest team/werkbank/tests`.
- **Das Update** frischt eine vorhandene Werkbank auf; `werkbank.toml` fasst es
  nicht an. Ein späteres `--update --lokal` holt die Werkbank nach — die
  Befehle trägst du dann selbst in `{{KONFIG}}` ein; das Update nennt dir die,
  die noch fehlen.

### Laufen auch die Prüfrollen über ein Programm?

Harry, Marv, Frank und Axel können ebenso lokal laufen, je über ihr Programm
(`Kit-BL-354`) — in `Feld H` die Verben `harry`, `marv`, `frank` und `axel`
einer Werkbank. Dann trag in `{{KONFIG}}` `TEAM_WEG_<ROLLE>` auf `lokal` und
bei `TEAM_PROGRAMM_<ROLLE>` den Befehl ein: für Harry und Marv mit `{plan}`
und `{von}` (der aktive Plan und der Commit seit dem letzten Sweep), für Frank
und Axel mit `{hm}` (der Fund). Der Einstieg der Rolle ruft dann das Programm
statt der CLI, die Vollautomatik und die Fix-Phase rufen die Einstiege wie
bisher. Das Programm schreibt Fundblock, Fix, CHANGELOG-Eintrag, Status und
Akte und committet selbst; das Kit prüft danach am Diff.

- **Der Fokus** eines lokalen Sweeps steht im Plan, in genau einem
  `fokus`-Zaun (Zeilen `naht:`, `bewusst:`, `marv:`), nicht in
  `TEAM_REDTEAM_FOCUS`. Die Startprüfung verlangt den Zaun.
- **Den Stand** (`.harry-state`, `.marv-state`) führt das Kit: Es übergibt
  `{von}` und setzt ihn nach einem gelaufenen Sweep selbst.
- **Die Grenzen:** Harry, Marv und Axel committen nur in Test- und
  Plan-Ordner, keine Rolle ändert die Abnahmetests des Plans, und der Baum ist
  danach sauber. Sonst hält der Lauf mit Exit 47 an — ohne Rollback, denn das
  Programm hat schon committet. Bei Frank folgt nach Exit 0 der Dreisatz wie
  bei der CLI.
- **Wer weitergibt:** Scheitert Franks Fix, gibt das Programm den Fund selbst
  an Axel (nach einem Fix-Plan an dich) — es gibt keinen Versuchszähler. Exit 7
  des Programms („auch in Teilen ohne Antwort“, bei Axel auch eine Akte, die
  zweimal nicht in Form war) heißt bei Frank und Axel: Der Fund geht an dich
  (Exit 46, die Fix-Phase nimmt den nächsten). Bei Harry und Marv zählt der
  Sweep als gelaufen, der Abschlussbericht nennt den Punkt.
  Erreicht das Programm das Modell nicht, pausiert der Lauf (Exit 42).
- **Die Pfade:** Die Werkbank des Kits (unten, `install --lokal`) nimmt die
  Ordner und Dateien aus `{{KONFIG}}` (`TEAM_PRODUKTIVCODE`, `TEAM_TEST_ORDNER`,
  `TEAM_PLAN_ORDNER`, `TEAM_BEUTEBUCH`, `TEAM_ERMITTLUNGSAKTEN`,
  `TEAM_CHANGELOG`, `TEAM_FIX_PRAEFIX`). Sie braucht `### Fixes` im
  `[Unreleased]`-Block des CHANGELOG und schreibt ihre Notizen nach `notizen/`
  — das gehört in die `.gitignore`. Ein anderes Programm mit festen Pfaden
  (wie die Werkbank aus `Feld H`: `src/`, `tests/`, `plans/beutebuch.md`,
  `fix(uat):`) prüft das Kit gegen diese Werte; weicht das Projekt ab,
  startet die Rolle nicht (Exit 2).
- **Kosten:** Die Token stehen im Protokoll des Programms
  (`TEAM_PROGRAMM_PROTOKOLL`, die Werkbank: `notizen/protokoll.jsonl`); die
  Zeile der Rollen im Ledger trägt `auth` `lokal`, je Lauf Rolle, Sekunden und
  Token im Quellenfeld. `TEAM_PROGRAMM_ROLLEN_FRIST` (Default 10800 s) schützt
  den Lauf vor einem hängenden Programm.

### Plant ein Programm?

Auch der Architekt kann über ein Programm laufen (`Kit-BL-354`, Welle S4) — in
`Feld H` die Verben `plan`, `aushaertung` und `abschluss` einer Werkbank. Dann
trag in `{{KONFIG}}` `TEAM_WEG_ARCHITEKT` auf `lokal` und je Verb den Befehl
ein: `TEAM_PROGRAMM_PLAN` mit `{auftrag}`, `TEAM_PROGRAMM_AUSHAERTUNG` und
`TEAM_PROGRAMM_ABSCHLUSS` mit `{plan}`. Gerufen wird jedes Verb von Hand:

```bash
{{RUF}}architekt{{ENDUNG}} plan plans/team-kaskade-8-teiler/auftrag.md   # Plan und Abnahmetests
{{RUF}}architekt{{ENDUNG}} aushaertung plans/team-kaskade-8-teiler.md    # fehlende Tests, Startsequenz
{{RUF}}architekt{{ENDUNG}} abschluss                                     # Abschluss-Doc des aktiven Plans
```

- **Der Weg `entfernt`** (Vorgabe) ist Claude in deiner Sitzung: Dort planst
  du wie bisher, und der Einstieg lehnt ab (Exit 2). Für einen Lauf rufst du
  `--lokal` oder `--openrouter` zu.
- **Die Programme committen nicht.** Das Kit prüft am Arbeitsbaum, was sie
  schrieben: `plan` den Plan und die Abnahmetests unter dem Planstamm,
  `aushaertung` die Startsequenz und fehlende Abnahmetests — keine vorhandene
  Abnahmequelle, nicht den Plan —, `abschluss` das Abschluss-Doc und seine
  Fragen. Was danebenliegt, ein Commit oder ein Lauf ohne Plan hält mit Exit 47
  an, ohne Rollback. Gegenlesen und committen bleibt bei Claude oder dir.
- **Exit 7 des Programms heißt offen** (Exit 46): Der Plan, die Aushärtung oder
  die Fragen des Abschlusses brauchen dich; die Meldung des Programms steht
  darüber. Die Werkbank aus `Feld H` verlangt bei `aushaertung` auch den
  Plan-Ordner in `TEAM_PLAN_ORDNER_BESTAND`; die Werkbank des Kits nicht.
- **Kosten:** Jeden Lauf bucht der Einstieg sofort als Architektenzeile unter
  Kaskade N — lokal 0 USD mit `auth` `lokal`, über OpenRouter `api` mit
  unbekanntem Betrag; Verb, Sekunden und Token stehen im Quellenfeld. Nennt
  ein über OpenRouter bestellter Lauf keinen Lauf über OpenRouter, sagt das
  Kit es in einem Hinweis: In `Feld H` bleibt `abschluss` lokal. Die
  Zeile ist nicht committet: Die Buchung der Planungssitzung nimmt sie mit.
  Deshalb läuft die Aushärtung vor dem Commit des Plans, nie in der
  Scharfschalt-Sequenz. Die Startprüfung fragt weiter nur nach der Sitzung von
  Claude — gebucht ist sie, wenn unter N eine Architektenzeile mit einem
  Transkript steht, das nach dem Commit des Plans endet, gleich aus welchem
  Ordner (`Kit-BL-379`).
- **Feste Pfade und Fristen** wie bei den Prüfrollen: Die Werkbank liest den
  Auftrag nur unter `plans/team-kaskade-<N>-<name>/auftrag.md`;
  `TEAM_PROGRAMM_ROLLEN_FRIST` und `TEAM_PROGRAMM_PROTOKOLL` gelten auch hier.
  Die Logs liegen unter `.team-logs/architekt/`.

### Ein Lauf auf einem anderen Weg?

Den Weg stellt `{{KONFIG}}` je Rolle ein; für **einen** Lauf rufst du ihn
zu, statt die Datei zu ändern (`Kit-BL-354`):

```bash
{{RUF}}vollautomatik{{ENDUNG}} --lokal        # jede Rolle über ihr Programm, lokal
{{RUF}}ralph{{ENDUNG}} --openrouter           # dasselbe Programm über OpenRouter
{{RUF}}frank{{ENDUNG}} --entfernt             # die Agenten-CLI
```

Das gilt an jedem Einstieg einer Rolle, am Architekten, an Halb- und
Vollautomatik, an der Fix-Phase und an `team-status` (dort zeigt es die Wege,
die ein solcher Lauf nähme); die Automatiken reichen den Zuruf an jede Rolle
weiter. **Kein Weg
wechselt von selbst:** Ein Programm-Weg ohne Programm, zwei verschiedene
Zurufe oder ein unbekannter Wert enden mit Exit 2, bevor etwas läuft — nie mit
einem Rückfall. Die Startprüfung (Zeile „Wege beim Start“), die Kopfzeilen und
`team-status` (Abschnitt „Wege“) nennen den wirksamen Weg und woher er kommt:
Zuruf, Umgebung oder Konfiguration.

- **`openrouter`** ist „entfernt“ im lokalen Kit, nur für Ausnahmen: dasselbe
  Programm, aber über OpenRouter. Das Kit setzt ihm dafür
  `TEAM_PROGRAMM_OPENROUTER` in die Umgebung (Vorgabe `WERKBANK_OPENROUTER=1`)
  und verlangt `OPENROUTER_API_KEY`. Der Betrag zählt unter `api` und gegen
  den Deckel; den Betrag einer Prüfrolle nennt die Werkbank nicht — die Zeile
  im Ledger sagt dann „Betrag unbekannt“, und die Startprüfung warnt davor.
- **`lokal`** nimmt dem Programm diesen Schalter und den Schlüssel heraus. Läuft
  ein lokal bestellter Lauf trotzdem über OpenRouter, ist er nicht quittiert
  (Exit 47).
- **`entfernt`** bleibt die Agenten-CLI. Steht eine Rolle auf `lokal`, läuft sie
  über die CLI nur auf ausdrücklichen Zuruf.

Ein lokal gebauter Lauf ohne Rohlog — etwa aus der Zeit vor der Programm-Stufe —
lässt sich mit `{{RUF}}team-status{{ENDUNG}} --akteur-abschluss ralph lokal 0
<domaene> --kaskade <N>` nachtragen (`Kit-BL-380`).

---

## Auf eine neue Kit-Version heben

Das T.E.A.M. wird weiterentwickelt. So holst du dir einen neueren Stand — der
Kit-Pfad ist der Ordner, aus dem installiert wurde (typisch
`~/Projects/team-kit`):

```bash
# Linux und WSL
git add -A && git commit -m "chore: vor Kit-Update"   # erst committen!
bash <kit-pfad>/bash/install.sh . --update
```

```powershell
# Windows ohne WSL
git add -A; git commit -m "chore: vor Kit-Update"     # erst committen!
pwsh -File <kit-pfad>\pwsh\install.ps1 . -Update
```

**`--update` ersetzt nur die Infrastruktur** — Entrypoints, `{{LIB}}`,
die Werkzeuge, die Rollen-Briefings, die Team-Tests. **Die Bahn wechselt es
nicht**: Was einbahnig ist, bleibt einbahnig (`Kit-BL-147`). **Nicht ersetzt
werden** deine Projektdaten: deine Konfiguration (`team.config.*` — je Bahn
eine), `CLAUDE.md`, `CHANGELOG.md`, `.budget-ledger`, `.ralph-state` und der
ganze Plan-Ordner. Der Lauf listet am Ende beides auf.

> ⚠ **Nimm niemals `--force`.** Das ist kein Update: Es leert das Ledger
> (Kostenhistorie weg), setzt `.ralph-state` auf 1 zurück (Kaskadenstand weg)
> und ersetzt das Beutebuch durch die leere Vorlage (**alle Funde weg**).
> `--force` ist nur für eine kaputte **Erst**installation gedacht.

**Neues aus der Kit-Fassung trägt das Update selbst nach** (`Kit-BL-311`). Es
merkt sich in `team/.kit-basis/`, wie die Kit-Seite von `.gitignore`,
Konfiguration und `CLAUDE.md` beim letzten Mal aussah. Was seither neu ist,
trägt es ein: eine `.gitignore`-Zeile, einen Konfigurationswert mit seinem
Vorgabewert, eine neue Regel in der `CLAUDE.md`. Was damals schon da war und
bei dir fehlt, hast du bewusst entfernt — das meldet es nur. Eine
`.gitignore`-Zeile, die die Kit-Fassung nicht mehr trägt, nimmt es aus dem
Kit-Block, solange sie dort unverändert steht (`Kit-BL-367`). Die `CLAUDE.md`
geht durch einen Dreiwege-Abgleich: Deine Anpassungen bleiben, die alte Fassung
liegt unter `backups/update-<zeit>/`, und `git diff -- CLAUDE.md` zeigt, was
dazukam. Ersetzt wird keine dieser Dateien, nur ergänzt.

**Der Schritt, den nur du machen kannst: Konflikte auflösen.** Hast du an einer
Stelle der `CLAUDE.md` selbst etwas geändert, die auch die Kit-Fassung geändert
hat, übernimmt das Update **nichts**. Es legt einen Vorschlag mit
Konfliktmarken in den Temp-Bereich und nennt den Befehl, ihn zu übernehmen:

```
! CLAUDE.md: 1 Stelle(n) haben Kit-Fassung und Projekt beide geaendert — uebernommen wird nichts (Kit-BL-311).
    Vorschlag mit den Regeln der jetzigen Kit-Fassung, 1 Stelle(n) mit Konfliktmarken:
      …/team-kit-abgleich-…/CLAUDE.md.vorschlag
```

Beim Auflösen gilt: **deine** Projekt-Spezifika und eigenen Regeln behalten,
geänderte oder neue **Kit-Regeln übernehmen.** Hast du den Vorschlag
übernommen, merkt das nächste Update es selbst (`Kit-BL-344`): Eine Stelle,
die du bewusst anders entschieden hast, kommt nicht wieder, und neue Regeln
trägt es wieder selbst ein. Sofort geht es mit dem Befehl, den der Vorschlag
darunter nennt (`kit_basis.py schreiben --claude …`). Überspringst du das, läuft die
Mechanik der Doku davon — die Skripte können dann etwas, wovon die Regeln
nichts wissen. Genau daran ist im Feld schon einmal die halbe Kostenerfassung
gescheitert. Dasselbe gilt beim **ersten** Update eines Projekts, das älter ist
als dieser Abgleich: Dann gibt es noch keine Basis, sie wird aus der Geschichte
des Kits geschätzt, und es gibt nur einen Vorschlag, keinen Schreibzugriff.

**Was du an Kit-Dateien geändert hast, geht nicht mehr still verloren**
(`Kit-BL-270`). Das Update merkt sich in `team/.kit-stand`, was es geschrieben
hat. Weicht eine Kit-Datei beim nächsten Update davon ab — eine Ausnahme im
Briefing einer Rolle, ein eigener Wächter in der Bibliothek —, sichert es sie
unter `backups/update-<zeit>/` und nennt sie, bevor es sie ersetzt. Die
Sicherung ist ein Netz, kein Ablageort: Eine Anpassung, die bleiben muss,
gehört ans Kit gemeldet (`{{RUF}}kit-melden{{ENDUNG}}`), sonst holst du sie nach
jedem Update von Hand zurück.

**Seit Skizze H, Welle S6 fällt sie schon vorher auf:** Die Startprüfung und
`{{RUF}}team-status{{ENDUNG}}` nennen jede Kit-Datei, die von `team/.kit-stand`
abweicht, mit dem Weg über `kit-melden` — sie halten nicht an. Der Closeout
verlangt im Abschluss-Doc die Zeile **Kit-Meldungen dieser Kaskade:** gemeldet
(Datei), abgelegt (Datei) oder keine; ohne sie bucht der Kostenabschluss
(`--rollen-abschluss`) nicht. Ersetzt ein Update eine geänderte `.py`-Datei,
nennt es die Tests unter `{{TEST_ORDNER}}`, die ihr Modul nennen
(`Kit-BL-378`) — fahre sie vor dem nächsten Lauf.

Was sich zwischen den Versionen geändert hat, steht im `CHANGELOG.md` **des
Kit-Repos** (nicht in deinem — deiner gehört deinem Projekt).

---

## Wenn etwas schiefgeht

| Symptom | Ursache | Abhilfe |
|---|---|---|
| `FEHLER: Kein aktiver Plan gesetzt` | `.ralph-plan` fehlt oder zeigt ins Leere | Zeiger setzen (Schritt 2) |
| `Stufe N liegt über RALPH_CAP` | Kaskade fertig | nächste planen |
| Lauf stoppt mit Exit 1 nach einer Stufe | Budget-Cap gesprengt | Commit prüfen, `echo N+1 > .ralph-state`, mit höherem Deckel fortsetzen |
| Guard meldet Verletzung | Rolle schrieb außerhalb ihrer Pfade — **oder** es lag etwas Uncommittetes herum | oben nachlesen |
| `Kein Fund … nichts zu tun` (Exit 3) | Beutebuch leer | normal |
| Unter Windows: Werkzeuge und Suite ein Vielfaches langsamer, Rollen reißen ihre Fristen | Jeder Python-Start dauert über eine halbe Sekunde. Bekannte Ursachen: AMD Software führt `python.exe` als Spiel (`Kit-BL-361`), der Virenscan je Start (`Kit-BL-232`) | `Measure-Command { {{PYTHON}} -c pass }` und `Get-Process RadeonSoftware` prüfen; AMD Software beenden, ihre Autostart-Aufgaben `StartCN` und `StartDVR` abschalten oder nur den Treiber installieren |

**Budget-Caps nicht zu tief ansetzen.** Ein zu tiefer Pro-Fall-Cap wirft
bezahlte, plausible Arbeit per Rollback weg und **vervielfacht** die Kosten,
statt zu sparen. Lieber großzügig starten und nachjustieren.

**Token-Sparregeln (optional, ab Werk aus).** Sie senken die Kosten, können
aber die **Arbeitsqualität** beschneiden — besonders bei Axel, der für die
Root-Cause-Analyse **tief lesen können muss**. Nur aktivieren, wenn das Budget
es erzwingt, und Axel möglichst **ausnehmen**. Dazu trägst du sie in die
`CLAUDE.md` deines Projekts ein; erst dort gelten sie:

- Dateien nur einmal pro Stufe/Fall lesen (Ausnahme: Axel darf nachlesen).
- Bei großen Dateien mit `offset`/`limit` gezielt lesen statt komplett.
- Antworten knapp halten, wenn nicht ausdrücklich mehr gefragt ist.

**Der API-Key gehört nicht in dein Shell-Profil — das ist der teuerste stille
Fehler.** Ein exportierter `ANTHROPIC_API_KEY` hat **Vorrang vor dem
Abo-Login** („takes precedence"-Warnung der CLI). Der Lauf funktioniert dann
tadellos — er wird nur komplett über die API abgerechnet statt übers Abo. Im
Feld lief so ein **~13,8-USD-Leerlauf-Lauf** vollständig über API, weil ein
`.bashrc`-Key das Design still aushebelte. Der Key gehört **nie** per `export`
in `.bashrc` & Co., sondern in `~/.config/claude-team/api-key` (eine Zeile,
`chmod 600`).

**Wie er dorthin kommt — der Handweg zuerst, weil er immer geht** (drei
Zeilen, keine Voraussetzung):

```
install -m 600 -D /dev/null ~/.config/claude-team/api-key
read -rs -p "API-Key: " k && printf '%s\n' "$k" > ~/.config/claude-team/api-key
unset k
```

Auf der pwsh-Bahn liegt die Datei unter `%APPDATA%\claude-team\api-key`;
`Read-Host -AsSecureString` und `Set-Content` tun dasselbe.

Es gibt dafür auch ein Skript, aber **der Installer legt es nicht ins
Projekt** — es ist ausdrücklich ein Beispiel und keine Kit-Mechanik. Wer das
Kit-Repo lokal liegen hat (der Pfad steht in `team.config.*` als
`TEAM_KIT_PFAD`), findet es unter `<kit>/bash/scripts/team-auth-setup.sh`
bzw. `<kit>/pwsh/scripts/team-auth-setup.ps1`.

> **Warum das hier so ausführlich steht** (`Kit-BL-164`): Diese Zeile nannte
> lange nur den Skriptnamen — ein Skript, das es im Projekt nicht gibt und
> dessen Fundort nirgends stand. Wer den Key hinterlegen will und das Werkzeug
> nicht findet, greift mit einiger Wahrscheinlichkeit zu genau dem `export`,
> vor dem der Absatz zwei Zeilen darüber warnt. **Ein Dokument, das ein
> Werkzeug nennt, das der Leser nicht hat, muss den Weg ohne dieses Werkzeug
> zeigen.**

Zwei Tücken dabei: Das Team entfernt den Key im Abo-Modus zwar aktiv aus der
Prozess-Umgebung und warnt einmal pro Lauf auf stderr — aber **bereits offene
Terminals und IDE-Prozesse behalten einen geerbten Key** bis `unset` oder
Neustart (Env-Vererbung).

**Guard-Experimente nur in einem Wegwerf-Repo**, nie hier.

---

*Eingerichtet mit dem T.E.A.M.-Starterkit. Warum das Kit so gebaut ist, steht
in `doku/anhang-a.md` — im **Kit-Repo**, nicht in diesem Projekt.*
