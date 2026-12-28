# Backlog — T.E.A.M.-Starterkit

Aufgaben am **Kit selbst**, die keine eigene Kaskade rechtfertigen: kleine
Verbesserungen, technische Schulden, Rückmeldungen aus Feldprojekten.

> **Nicht verwechseln:** `bootstrap/backlog.md` ist die **Vorlage** für
> Zielprojekte. Diese Datei ist der Backlog des Kits.

**Nummernraum**: `BL-n` ist historisch gewachsen und wird zwischen Ursprungs-
projekt, Kit und Feldprojekten geteilt. `BL-1`…`BL-5`
tragen hier dieselbe Bedeutung wie im Feldprojekt
`Feld A`, damit die Spur lesbar bleibt. Neue kit-eigene
Funde ab `BL-6`. Verweise auf den Backlog eines **anderen** Projekts werden
`Kit-BL-<N>` geschrieben (`BL-50`).

> **Feldbelege tragen Kürzel statt Namen** (`Feld A`…`Feld J`) —
> die Profiltabelle steht im [README](../README.md#herkunft).

> **Die Statusspalte beginnt mit einem Merkwort** (`BL-224`) — `offen`,
> `teilweise` oder `erledigt`, danach darf jede Prosa stehen. `offen` und
> `teilweise` zählen als offen. Der Grund ist eine Zahl: Das README nennt, wie
> viele Einträge offen sind, und `geteilt/kit-readme-pruefen.py` rechnet sie
> **hier** nach. Eine Zelle, die mit „Befund 1 erledigt …, Befund 2 bleibt
> offen" beginnt, ist für einen Leser klar und für einen Zähler nicht — der
> Wächter meldet sie deshalb namentlich als **unentscheidbar**, statt zu raten.

> **Abgetragene Einträge stehen im Archiv:**
> [`backlog-archiv.md`](backlog-archiv.md). Dort liegt die vollständige
> Begründung jedes erledigten Punktes — sie wird nachgeschlagen, nicht
> mitgelesen. Diese Datei trägt nur, woran noch Arbeit hängt (`BL-53`).

**Stand 2026-12-09 — Wissen je Sprache, Welle S9 fertig:** Die Werkbank bringt
Karten mit, die festlegen, wie ein Projekt in seiner Sprache programmiert;
Berater und Planer schlagen sie nach. Gebaut sind die Mechanik und je zehn
Karten für Bash und Python (S9a, S9b), dazu die Mindestqualität im Bau mit
`shellcheck` und `ruff` (S9c); beide hat der Owner dafür installiert.
`BL-397` ist abgetragen. Die nächsten Sprachen bringen ihre Karten und ihre
Mindestqualität mit ihrer Welle (`BL-387`, `BL-395`, `BL-396`). Offen bleibt
das Interview der Werkbank (`BL-393`). Beim Zusammenführen mit `origin` kam eine
Meldung aus `Feld B` herein: Die Agenten-CLI löscht ihre Sitzungsprotokolle
nach 30 Tagen, und ein später Closeout sieht die Lücke nicht (`BL-398`). Der erste Plan in Bash
in `Feld J` (Kaskade 1, lokal, Exit 0) ließ sich nicht bauen; der Owner hat
entschieden: „Kit verbessern, neu planen (Recommended)“ (`BL-399` bis
`BL-402`). Welle S10 hat alle vier am selben Tag gebaut; sie sind abgetragen.
Der zweite Plan lief durch, alle Tests zusammen grün; aber fünf lasen die echte
Maschine über einen Namen, den der Testschreiber aus einer Karte abschrieb, und
die Zeile zum Kopieren trug ein Label (`BL-404` bis `BL-406`). Dazu kamen ein
Selbsttest, der 0 USD im Ledger nicht verträgt (`BL-403`), und ein Kopf, den
keine Stufe ersetzen kann (`BL-407`). Der Owner wählte wieder: „Kit
verbessern, neu planen (Recommended)“ — Welle S11. Sie hat `BL-403` bis `BL-406` am
selben Tag gebaut; sie sind abgetragen, `BL-407` bleibt offen. Der dritte Plan
brach an Stufe 4 ab: Ein Test startete das Skript als Prozess, obwohl seine
Stufe den Ablauf nicht ändert (`BL-408`). Dabei kam heraus, dass die Karten
`sudo` voraussetzen (`BL-409`). Der Owner wählte: „Kit verbessern (S12),
morgen planen (Recommended)“. Welle S12 hat `BL-408` am selben Abend gebaut; er
ist abgetragen. Der vierte Plan brach wieder an Stufe 4 ab: Der Test von Stufe 1
prüfte einen Startblock, der nur ein Platzhalter ist, und die Runden schrieben
die falsche Seite neu (`BL-410`); dazu kam `eval` an der Prüfung aus S10a vorbei
(`BL-411`), und ein Test rief das echte apt (`BL-412`). Der Owner wählte: „Kit
verbessern (S13), heute neu planen (Recommended)“. Welle S13 hat `BL-410` und
`BL-411` am selben Tag gebaut; sie sind abgetragen, `BL-412` bleibt offen. Der fünfte
Plan hielt beim Fokus an: Jede Naht nannte das Skript mit `.sh` (`BL-413`); dazu
legte eine Stufe eine Funktion `start` an (`BL-414`). Der Owner wählte: „Kit
verbessern (S14), heute neu planen (Recommended)“. Welle S14 hat `BL-413` am
selben Abend gebaut; er ist abgetragen, `BL-414` bleibt offen. Der sechste Plan lief
durch und ist grün. Ein Test startet aber ein Skript ohne Attrappe, und die
Selbstprüfung merkt es nicht (`BL-415`), und eine Stufe überschreibt `BASH_VERSION`
(`BL-416`). Der Owner wählte: „Plan behalten, aushärten (Recommended)“. Der
Bau lief durch, und Kaskade 1 ist abgeschlossen. Dabei zeigten sich drei Lücken
der Fix-Phase: ein Fix mit `set +e` in einer Funktion (`BL-417`), ein Fund
gegen die Umschreibung im Fokus (`BL-418`) und zwei schon erledigte Funde,
die an den Menschen gingen (`BL-419`). Am 2026-12-11 ließ der Owner `Feld J`
löschen, um von vorn anzufangen, und bemerkte, dass `install --lokal` eine
`CLAUDE.md` anlegt, die niemand liest (`BL-420`); er wählte: „Keine CLAUDE.md,
Projekt in AGENTS.md“. Welle S15 hat `BL-420` am selben Tag gebaut; er ist
abgetragen. Beim Howto für die Einrichtung von Hand fiel auf, dass die
Schlussmeldung von `install --lokal` die Schritte für Claude Code nennt
(`BL-421`); Welle S56 hat das am 2026-12-20 behoben, er ist abgetragen.
Beim Einrichten nach dem Howto fragte der Owner, wie lokal
abgerechnet wird. Das Kit bucht dort kein Geld; Strom misst nur der
Benchmark. Sein Entscheid: „Verstanden. Notieren.“ Den Preis je kWh legt
jedes lokale Projekt fest, Vorgabe 35 Cent (`BL-422`, seit Welle S91
abgetragen). Beim Einrichten brach
der Selbsttest des Installers ab: Ein Test des Kits verlangte die `CLAUDE.md`,
die `--lokal` seit S15a nicht mehr anlegt (`BL-423`). Welle S15b hat ihn am
selben Tag behoben; er ist abgetragen. Der Installer nimmt jeden Prüfbefehl
still hin, auch einen ohne Ordner, der die Tests des Kits mit einsammelt
(`BL-424`); das Howto ist korrigiert, der Installer noch nicht. Beim ersten
Plan im nächsten Projekt zeigte der Bildschirm minutenlang nur `[sperre]
erhalten`; seit Welle S16 meldet die Werkbank jeden Schritt (`BL-425`,
abgetragen). Bei der Arbeit mit dem Berater fragte der Owner, ob er bei
einem Kreis selbst zu OpenRouter ausweichen kann. Cline wechselt das Modell
nie, und der Berater wechselt nur mit Neustart; die Regel bleibt: Der
Vermittler soll den Kreis erkennen und melden, gewechselt wird auf Zuruf
(`BL-426`). Auf seinen Wunsch hat das Howto seit demselben Tag Tipps zur
Laufzeit (`BL-427`, abgetragen). Aus dem Feld kam eine Meldung: Ein frisches
Projekt mit `stack = "bash"` kam nicht über die erste Stufe, weil ein leerer
Bestand nur bei python als grün galt; Welle S17 hat das am selben Tag
behoben (`BL-428`, abgetragen). Danach ließ das Modell im Bau die Funktionen
hinter den Startblock rutschen, und die Stufe, die ihn verdrahten sollte,
war nicht mehr zu bauen; Welle S18 hat das behoben (`BL-429`, abgetragen).
Dabei fiel auf, warum die Arbeit mit dem Berater zäh war: Mit vollem Verlauf
gibt Cline dem Modell wenig Platz, und es dachte mehrmals bis an die Grenze,
ohne Antwort (`BL-430`). Nach dem Update lief der Berater fast drei Stunden: Er
suchte eine Ursache, die das Update schon behoben hatte (`BL-433`), schrieb
nach einer leeren Antwort selbst in den Produktivcode (`BL-431`), und sein
pytest hätte die Sequenz vor dem Loop angehalten (`BL-432`). Welle S19 hat
das am selben Tag behoben (`BL-430` bis `BL-433`, abgetragen). Notiert sind
dazu ein zweiter Agent auf CPU und RAM (`BL-434`) und OpenCode als
Alternative zu Cline (`BL-435`). Im Loop danach gingen zwei Funde an den
Menschen, die Franks Fix zu einem dritten schon behoben hatte: Axel suchte
ein Doppel nur in Python; Welle S20 hat das am selben Tag behoben
(`BL-436`, abgetragen). Beim Update danach riet die Schlussmeldung des
Installers, einen Cache von Python zu committen; Welle S21 hat das am
selben Tag behoben (`BL-437`, abgetragen). Im Abschluss danach plante der
Berater auf unvollständige Belege hin eine Kaskade für zwei behobene Fehler
(`BL-438`) und ließ den Abschluss fahren, während er selbst die Sperre von
LM Studio hielt (`BL-439`); Welle S22 hat beides am 2026-12-13 behoben
(abgetragen). Danach wünschte der Owner eine Übersicht im Howto (`BL-440`)
und gegliederte Antworten des Beraters, ab einer Schwelle kurz und
ausführlich (`BL-441`); Welle S23 hat beides am selben Tag gebaut
(abgetragen). Danach der Owner: „Das ist viel zu technisch und außerhalb
meines scopes als Anwender des teamkit local.“ Welle S24 lässt das Kit
beweisen, was der Mensch nicht sehen kann (`BL-442`), und nimmt den Cache
von Python aus Git (`BL-443`); beides abgetragen. Am Plan der nächsten
Kaskade zeigte sich, dass ein Auftrag mit neuer Testdatei den Planer in die
Irre führt und `stand` einen roten Plan nicht erkannte; Welle S25 fängt
beides ab (`BL-444`, `BL-445`, abgetragen). Auf Wunsch des Owners erinnert
Cline an den Berater, wenn er nicht läuft; der Hook startet selbst nichts
(`BL-446`, Welle S26, abgetragen). Was Kaskade 2 im Feld unnötig stolpern
ließ, fängt Welle S27 ab (`BL-447` bis `BL-450`, abgetragen). Auf Wunsch des
Owners startet Cline den Berater im Terminal des Projekts, wenn er nicht
läuft, wie von Hand (`BL-451`, Welle S28, abgetragen). Was Kaskade 3 im
Feld zeigte, fängt Welle S29 ab: ein alter Test, den eine Stufe mit Absicht
ändert, ein committeter Plan, der veraltet ist, und die gekürzte Sequenz
(`BL-452` bis `BL-454`, abgetragen). Auf Wunsch des Owners lässt sich die
Werkbank je Rechner einstellen (`BL-455`, Welle S30, abgetragen). Eine Naht
mit dem Ordner davor hält `plan` nicht mehr an (`BL-456`, Welle S31, abgetragen).
Eine Kaskade füllt wieder 3 bis 5 Stufen (`BL-457` bis `BL-459`, Welle S32,
abgetragen). Die Sequenz, Plan und Aushärtung je als ein Befehl (`BL-460`,
`BL-461`, Welle S33, abgetragen). Eine schon gebuchte Kaskade bucht der Berater
nicht noch einmal (`BL-462`, Welle S34, abgetragen). Auf Wunsch des Owners fährt
der Berater die Läufe auf Freigabe selbst und die Kaskade durch (`BL-463`, Welle
S37, abgetragen). Was Kaskade 5 zeigte, fängt Welle S35 ab (`BL-464`
bis `BL-467`, abgetragen). Auf Wunsch des Owners notiert: Karten für Deutsch, in
denen ein lokales Modell Rechtschreibung, Grammatik und Ton nachschlägt (`BL-468`).
Was Kaskade 6 zeigte, fängt Welle S36 ab (`BL-469` bis `BL-473`, abgetragen).
Was die Kaskade danach zeigte, fängt Welle S38 ab (`BL-474` bis `BL-477`, abgetragen). Auf Wunsch des Owners
steht die Frage zum Selbst-Fahren als Liste (`BL-478`, Welle S39, abgetragen), und nach
einem Halt fährt derselbe Befehl erst nach seiner neuen Antwort (`BL-479`, Welle S40, abgetragen). Was
Kaskade 7 zeigte, fängt Welle S41 ab (`BL-480`, `BL-481`, abgetragen), was ihr
Abschluss zeigte, Welle S42 (`BL-482` bis `BL-486`, abgetragen). Auf Wunsch des Owners
probiert der Mensch nach jeder Kaskade aus, was gebaut ist, bevor die nächste beginnt
(`BL-487`, Welle S43, abgetragen). Was der Anfang der Kaskade danach zeigte, fängt Welle S44 ab
(`BL-488` bis `BL-490`, abgetragen), was nach dem Update geschah, Welle S45 (`BL-491` bis `BL-493`,
abgetragen), was nach der ersten Handabnahme geschah, Welle S46 (`BL-494`, `BL-495`, abgetragen), was fünf
Läufe von `plan` ohne Plan zeigten, Welle S47 (`BL-496` bis `BL-500`, abgetragen), was der Bau
einer Kaskade danach zeigte, Welle S48 (`BL-501` bis `BL-505`, abgetragen), Zeitstempel in Cline, Welle S49
(`BL-506`, abgetragen), was die Handabnahme danach zeigte, Welle S50 (`BL-507` bis `BL-512`, abgetragen), was
der Lauf danach zeigte, Welle S51 (`BL-513` bis `BL-517`, abgetragen), was die Handabnahme
danach zeigte, Welle S52 (`BL-518` bis `BL-520`, abgetragen), was die nächste Handabnahme zeigte,
Welle S53 (`BL-521` bis `BL-523`, abgetragen), der stumme Selbsttest beim
Installieren, Welle S54 (`BL-524`, abgetragen), die Bahnen beim
Installieren und per Update, Welle S55 (`BL-525` bis `BL-528`, abgetragen), die
Einrichtung in einem Rutsch, Welle S56 (`BL-421`, `BL-529` bis `BL-533`, abgetragen), die Karten für
sqlite und REST, Welle S57 (`BL-534`, `BL-535`, abgetragen), das Diagramm des Programms, Welle S58
(`BL-536`, abgetragen). Offen dazu: das Diagramm im Cloud-Kit (`BL-537`) und eine Karte für das
Modell (`BL-539`); der Aufbau für jede Sprache kam mit Welle S76 (`BL-538`, abgetragen). Der Berater zieht von selbst in tmux, Welle
S59 (`BL-540`, abgetragen); ein Einstieg ohne Startblock und eine Naht wie ein Paket, Welle S60
(`BL-541`, `BL-542`, abgetragen); was zwei Kaskaden im nächsten Feld zeigten, Welle S61
(`BL-543` bis `BL-547`, abgetragen); Cline findet das Terminal des Beraters auch ohne Merkzettel,
Welle S62 (`BL-548`, abgetragen); was Kaskade 3 im nächsten Feld zeigte, Welle S63 (`BL-549` bis
`BL-551`, abgetragen); spontane Frank-Fixes ohne Kaskade, Welle S64 (`BL-552`, abgetragen); der Frank-Fix
im Diagramm, mit eigener Frage und ohne Doppel, Welle S65 (`BL-553` bis `BL-555`, abgetragen); was der erste Frank-Fix
zeigte, Welle S66 (`BL-556`, `BL-557`, abgetragen); was Kaskade 4 und ihre Handabnahme zeigten, Welle S67
(`BL-560` bis `BL-562`, abgetragen). Offen: das local kit auf einem Laptop mit 8 GB
und nur Windows (`BL-558`) und ein Diagramm des Kits selbst, je Weg eine Datei (`BL-559`). Prio 1 des Owners:
eine Suche für den Berater und REST-Dokus finden und nutzen, gebaut mit Welle S68 und S69 (`BL-563`
teilweise, offen das Urteil nach dem Feldtest; `BL-564` abgetragen); was Kaskade 5 zeigte, Welle S69
(`BL-565`, `BL-566`, abgetragen); ein Frank-Fix passt auf Freigabe des Menschen einen Test an, der den
Fehler festschreibt, Welle S70 (`BL-567`, abgetragen); was Kaskade 6 zeigte, Welle S71 (`BL-568`, `BL-569`,
abgetragen); offen dazu die leeren Antworten des Modells (`BL-570`). Was Kaskade 7 zeigte, Welle S72: Auf Wunsch
des Owners gilt die Freigabe A auch nach einem Halt weiter, und `plan` kennt Platzhalter in {…} (`BL-571`, `BL-572`,
abgetragen). Am 2026-12-22 schloss der Owner das Feld ab und ließ es entfernen, ebenso das Feld davor; offen aus
der letzten Analyse ein Fund über eine Änderung, die es nicht gab, und sein Fix, gebaut mit Welle S73 (`BL-573`,
abgetragen). Die Probe einer neuen Sprache, Welle S74 (`BL-394`, abgetragen): Für HTML, CSS und JS löste das
lokale Modell zehn von zehn Aufgaben im ersten Versuch. Das Frontend, Welle S75 (`BL-395`, abgetragen): eine Seite in
HTML, CSS und JavaScript, die Tests über eine Brücke zu Node. Was die erste Kaskade des ersten Projekts damit zeigte,
Welle S76 (`BL-574`, `BL-575`, `BL-538`, abgetragen): Der Frank-Fix findet eine Notiz in jeder Form, die das Kit nennt,
was über die Brücke hochkommt, zählt als Fehler des Codes, und das Diagramm zeigt den Aufbau für jede Sprache.
Was die zweite Kaskade dort zeigte, Welle S77 (`BL-576` bis `BL-581`, abgetragen): NaN über die Brücke, der Weg, wenn der
Reproducer selbst die Ursache ist, die Meldung nach einem Halt, Text oder Bild in der Handabnahme und ein Diagramm, das
sein Grün behält. Nach Kaskade 3 dort plante der Owner am 2026-12-23 PHP als weitere Sprache ein (`BL-582`), als
nächste, vor Dart/Flutter, im nächsten Projekt; vorher kommt eine Probe. Was die Kaskaden 3 und 4 dort zeigten,
Welle S78 (`BL-583` bis `BL-585`, abgetragen): Ohne Seite probiert der Mensch die Module in Node aus, ein Strich
heißt keine Funktion, und `wissen` kennt javascript; offen dazu, warum ein Test neu geschrieben wird (`BL-586`).
Während Kaskade 5 dort bat der Owner, `src/` in Ordner zu ordnen, spätestens mit dem nächsten Update. Die Ordner und was
Kaskade 5 dort zeigte, Welle S79 (`BL-587`, `BL-588`, abgetragen): Neue Dateien legt der Plan in Ordner nach Aufgabe,
`werkbank.py ordnen` sortiert ein Projekt einmal um, und Spielstände prüfen Berater, Plan, Marv und Tests so, wie das
Programm sie erzeugt. Die Probe für PHP, Welle S80: zehn von zehn gelöst (`BL-582`). Was Kaskade 6 dort
zeigte, Welle S81 (`BL-589` bis `BL-592`, abgetragen): `ordnen` auch vor dem Plan der nächsten Kaskade, mit ihrem
Auftrag, die Pfade des Projekts für den Testschreiber, kein Kopfrechnen an Stellungen und der ganze Grund eines Halts
in `stand`. Was der zweite Anlauf von Kaskade 6 dort zeigte, Welle S82 (`BL-593` bis `BL-599`, abgetragen): Eine Naht
lässt einen Test mitten im Spiel beginnen, der Testschreiber liest die Module und die vorhandenen Tests der Stufe mit,
ein geänderter import lässt das Modul in der Selbstprüfung weiter laden, `stand` sagt, was vor einem Strg+C schiefging,
die Notiz zu einer leeren Antwort zeigt das Ende des Denkens, und der Testschreiber denkt höchstens rund vier Minuten.
Danach lief Kaskade 6 dort durch, und der Owner schloss das Projekt am 2026-12-25 ab und ließ es löschen. Was der
letzte Lauf zeigte, Welle S83 (`BL-600`, `BL-601`, abgetragen): Die Belege des Abschlusses sagen, was seither zu einer
Vermutung entschieden ist und dass ihre vorgemerkte Nummer nicht der Fund mit derselben Nummer ist, und die
Handabnahme verspricht einen seltenen Zustand nicht nach „ein paar Zügen“.
Danach entschied der Owner das nächste Projekt: Seiten, die PHP auf dem Server baut, mit einer Datenbank in
MariaDB („Ja genau aber mit MariaDb statt sqlite.“). Das Kit lernt es, Welle S84 (`BL-582`, abgetragen): die
Teile einer Datei mit dem Tokenizer von PHP, die Brücke mit einem Server von MariaDB zum Wegwerfen je Testlauf,
Seiten über den eingebauten Server von PHP, Plan, Bau, Prüfrollen, Mindestqualität, Karten, Installer und
Howto; die Probe bekam drei Aufgaben mit MariaDB, alle gelöst. Beim Anlegen des ersten Projekts damit stand der Mensch
vor zwei Befehlen zum Abtippen; der Owner: „3. Sollte in Zukunft das kit den user automatisch führen“. Welle S86 (`BL-602` bis `BL-604`, abgetragen):
`werkbank.py datenbank` bereitet die Datenbank zum Ausprobieren vor und zeigt die eine Zeile, die der Mensch selbst als
root tippt; root bekommt kein Programm (der Owner: „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“).
In der zweiten Kaskade dieses Projekts hielt `plan` dreimal am Wortlaut-Abgleich, der das HTML einer Seite in PHP nicht
sah; Welle S87 (`BL-605` bis `BL-612`, abgetragen) lässt ihn das HTML lesen, Beispiele mit „etwa“ auslassen und
fehlende Texte bei der Stufe ihrer Datei einfordern, und der Berater fährt einen solchen Halt nicht mehr unverändert neu;
ein Test ohne `db=` erreicht die Datenbank des Menschen nicht mehr, und einen knapp verschriebenen Namen der
Schnittstelle setzt das Kit selbst richtig. Ihre Prüfrollen meldeten fünf Funde; einer widersprach dem Auftrag,
und das Kit riet darauf, einen richtigen Test umzuschreiben. Welle S88 (`BL-613` bis `BL-617`, abgetragen):
Was der Auftrag wörtlich verlangt, geht vor einem Fund. Welle S88a (`BL-618` und `BL-619`,
abgetragen): Zwei Testläufe mit Datenbank zur selben Zeit stören sich nicht mehr, und die Vorlage der Verbindung
nennt keinen Pfad des Rechners.

**Stand 2026-12-08 — `Feld J` ist angelegt, sein erster Auftrag steht, die
Werkbank lernt Bash:** Das neue Feld des Owners für die zweite
Abnahmekaskade ist angelegt, ganz lokal: ein Setup-Assistent für Debian im
Terminal, das Produkt in Bash, die Tests in pytest. Beim Anlegen zeigte sich,
dass die Werkbank nur Python kennt (`BL-385`). Der Owner hat entschieden, dass sie Bash lernt, bevor `Feld J`
plant; der Bauplan (Welle S8) steht in der [Übergabe](uebergabe-skizze-h.md).
Dazu `BL-386`: Der Installer führt `__pycache__` als Bestand des
Test-Ordners. Auf Ansage des Owners kam `BL-387` dazu: Unter Windows soll die
Werkbank pwsh lernen, nach S8. Im ersten Gespräch mit dem Berater entstand
der Auftrag von Kaskade 1, nur der Systemstand. Dabei gab der Owner dem Kit
einen Auftrag: eine Verantwortung je Kaskade (`BL-388`). Das Gegenlesen des
Mitschnitts brachte Lehren für das Briefing des Beraters (`BL-389`). Beide
sind mit Welle S7e gebaut (2026-12-08) und abgetragen. Beim Lesen für S8a
kam `BL-390` dazu: `bau` wies den Stack der eigenen Vorlage ab. S8a hat ihn
behoben, und `BL-385` ist damit zum Teil gebaut (der Stack und der Bau). Das
Update von `Feld J` auf S7e brachte zwei weitere (`BL-391`: der Selbsttest
in einem ganz lokalen Projekt; `BL-392`: `stand` übersieht einen Auftrag
ohne Plan); beide hat Welle S7f am selben Tag behoben. Am Abend war Welle S8
fertig: Die Werkbank baut, plant und prüft Bash (`BL-385` abgetragen). Offen
bleiben das Interview der Werkbank (`BL-393`, Entscheid des Owners) und auf
seinen Entscheid eine Probe mit dem lokalen Modell vor jeder neuen Sprache
(`BL-394`), zuerst für PowerShell (`BL-387`). `BL-354` bleibt `teilweise`.

**Stand 2026-12-07, Fortsetzung — die Probe an K44 besteht, S7 ist fertig:**
Im kurzen Lauf von `abschluss --lokal` schrieb das Modell „Für Menschen“ im
ersten Versuch, in Form und jede Zahl aus den Antworten; der Berater bestand
in der zweiten Probe. Der Strang von Skizze H ist gebaut, S1 bis S7. Es folgt
die zweite Abnahmekaskade im neuen Feld des Owners. `BL-354` bleibt
`teilweise`; das Ergebnis steht in der [Übergabe](uebergabe-skizze-h.md).

**Stand 2026-12-07, Fortsetzung — Welle S7d ist gebaut, die Zahlen in „Für
Menschen“:** `abschluss` prüft jede Zahl in „Für Menschen“ gegen die Antworten
1 bis 5, im Lauf des Modells wie in Antwort 6 des Beraters. `kit-test.sh` ist
grün (2026-12-07, 1642 s, auf dem Stand von `6b6090a`). Es folgt der kurze
Lauf von `abschluss --lokal` zur Probe.

**Stand 2026-12-07, Fortsetzung — die zweite Probe an K44:** Der Berater
besteht; in „Für Menschen“, das in `abschluss --lokal` das Modell schreibt,
stand eine falsche Zahl. Vor S7d hat der Owner wie empfohlen entschieden:
„Zahlen prüfen (Recommended)“. Das Ergebnis steht in der
[Übergabe](uebergabe-skizze-h.md).

**Stand 2026-12-07, Fortsetzung — Welle S7c ist gebaut, die Nachbesserung
aus der Probe:** Der Vermittler weist ab, wenn Cline in einem anderen Ordner
offen ist; `werkbank.py fakten` nennt jeden Satz der Zeile Auftrag als Punkt
und den Angreifer eines Funds auf eigener Zeile; das Briefing sagt dasselbe.
`kit-test.sh` ist grün (2026-12-07, 1640 s, auf dem Stand von `0e512f5`). Es
folgt die zweite Probe an K44.

**Stand 2026-12-07, Fortsetzung — die Probe an K44:** Der Berater schrieb in
Cline mit dem lokalen Modell den Closeout von K44 neu, in einer Wegwerf-Kopie
von `Feld H`. Der Ablauf besteht, keine Zahl ist erfunden. Zwei Lücken gegen
die Belege (Antworten 1 und 3) und ein erster Versuch im falschen Ordner führen
zu S7c, danach folgt die Probe noch einmal. Das Ergebnis steht in der
[Übergabe](uebergabe-skizze-h.md).

**Stand 2026-12-07, Fortsetzung — Welle S7b ist gebaut, die Stützen des
Beraters und sein Briefing:** `werkbank.py fakten` zeigt im Closeout die Belege
der nächsten offenen Antwort, `werkbank.py stand` den Stand der Kaskade, beide
ohne Modell; das Briefing für Cline legt `install --lokal` nach
`.clinerules/consultant.md`. `kit-test.sh` ist grün (2026-12-07, 1637 s, auf
dem Stand von `c88f4cd`). Es folgt die Probe an K44 mit dem lokalen Modell.

**Stand 2026-12-07, Fortsetzung — Welle S7a ist gebaut, der Berater ohne
Käfig:** `consultant` liegt mit dem Vermittler in der Werkbank des Kits; der
Käfig bleibt in `Feld H` (Entscheid des Owners vor S7, anders als empfohlen).
`kit-test.sh` ist grün (2026-12-07, 1636 s, auf dem Stand von `b0adda2`). Es
folgen S7b — die Stützen ohne Modell und das Briefing des Beraters als eigene
Fassung des Kits (vor S7b wie empfohlen entschieden) — und die Probe an K44.

**Stand 2026-12-07, Fortsetzung — Welle S6 ist gebaut, der Rückkanal als
Pflicht:** Startprüfung und `team-status` nennen jede Kit-Datei, die von
`team/.kit-stand` abweicht, mit dem Weg über `kit-melden` und halten nicht an;
der Kostenabschluss bucht erst, wenn das Abschluss-Doc die Zeile
„Kit-Meldungen dieser Kaskade“ trägt. `BL-378` ist mitgebaut (im Archiv): Das
Update nennt die Tests, die an einer ersetzten Datei hängen. Offen bleibt S7,
der Berater. `kit-test.sh` ist grün (2026-12-07, 1619 s, auf dem Stand von
`142629f`).

**Stand 2026-12-07, Fortsetzung — Welle S5d ist gebaut, die Werkzeuge rund
ums Modell:** `notiz`, `textmass`, `ausschau`, `interview`, `stresstest`,
`benchmark` und `durchsicht` liegen samt Messstand in der Werkbank des Kits;
die Daten der Maschine liegen unter `~/.werkbank/`, nie im Projekt, und
`benchmark laden` lädt die Datensätze. Die Fenster-Messung bleibt in `Feld H`
— dafür kam `BL-383` dazu. Damit ist S5 gebaut; offen bleiben S6 und S7.
`kit-test.sh` ist grün (2026-12-07, 1618 s, auf dem Stand von `9fde295`). Vor
S6 hat der Owner zwei Fragen wie empfohlen entschieden: Eine geänderte
Kit-Datei wird gewarnt, nicht angehalten, und der Closeout verlangt die Zeile
„Kit-Meldungen dieser Kaskade“; für `BL-378` nennt das Update die Tests, die
das Modul einer ersetzten Datei nennen.

**Stand 2026-12-07, Fortsetzung — Welle S5c ist gebaut, der Architekt der
Werkbank:** `plan`, `aushaertung` und `abschluss` liegen in der Werkbank des
Kits; `aushaertung` schreibt die Sequenz des Kits, `abschluss` läuft mit dem
Schalter über OpenRouter (beides vor dem Bau wie empfohlen entschieden), die
Prüfung auf `TEAM_PLAN_ORDNER_BESTAND` ist weg. Der Berater zieht mit S7.
`kit-test.sh` ist grün (2026-12-07, 1489 s, auf dem Stand von `30faba8`). Vor
S5d hat der Owner zwei Fragen wie empfohlen entschieden: Alle Werkzeuge rund
ums Modell ziehen samt Messstand ein, die Datensätze liegen je Maschine unter
`~/.werkbank/`; die Fenster-Messung bleibt in `Feld H`.

**Stand 2026-12-07, Fortsetzung — Welle S5b ist gebaut, die Prüfrollen der
Werkbank:** `harry`, `marv`, `frank` und `axel` der Werkbank liegen im Kit und
nehmen ihre Pfade aus der Konfiguration; für eine Rolle, die die Werkbank des
Kits ruft, fällt die Prüfung fester Pfade weg. `install --lokal` trägt ihre
Befehle mit ein. Den Stand der Sweeps setzt weiter nur das Kit. Offen aus
`BL-364` bleibt der Wächter über die zwei Fassungen je Rolle.
`kit-test.sh` ist grün (2026-12-07, 1472 s, auf dem Stand von `ff59e46`). Vor
S5c hat der Owner zwei Fragen wie empfohlen entschieden: `aushaertung`
schreibt die Sequenz des Kits, und `abschluss` läuft mit dem Schalter über
OpenRouter.

**Stand 2026-12-07, Fortsetzung — Welle S5a ist gebaut, die Werkbank im Kit:**
Vor S5 hat der Owner drei Fragen entschieden: Die Werkbank liegt unter
`geteilt/werkbank/` und kommt nur mit `install --lokal` ins Projekt,
`werkbank.toml` bleibt ohne `[wege]`, und — anders als empfohlen — verlangt das
ganze Kit Python 3.11. Gebaut ist zuerst der Mindeststand (Installer,
`kit-einrichten`, `kit-test` beider Bahnen), dann die Verbgruppe (a) der
Werkbank, der Bau samt Modellzugang: übernommen aus `Feld H`, die Ordner aus
der Konfiguration, kein Weg in `werkbank.toml`, ein leerer Bestand ist nicht
rot. `install --lokal` legt sie nach `team/werkbank/`, und `./ralph.sh
--lokal` baut damit eine Stufe — im Test gegen eine Attrappe von LM Studio.
`BL-354` bleibt `teilweise` (S5b bis S7). Was der Vertrag offen ließ, steht in
der [Übergabe](uebergabe-skizze-h.md), die blind geschriebene pwsh-Hälfte in
[`windows-nachweis.md`](windows-nachweis.md).
`kit-test.sh` ist grün (2026-12-07, 1456 s, auf dem Stand von `4a7ffdd`), mit
dem neuen Schritt 5d für eine Installation mit `--lokal`; der Schritt davor,
Python 3.11, war es schon (1327 s, `2b0ea34`).

**Stand 2026-12-07 — Welle S4 ist gebaut, der Architekt im Loop:** Vor dem
Bau hat der Owner drei Fragen wie empfohlen entschieden: ein Einstieg
`architekt` mit drei Verben, jeder Programmlauf bucht sich selbst, und die
Forderung der Werkbank nach dem Plan-Ordner in `TEAM_PLAN_ORDNER_BESTAND`
fällt mit S5. Gebaut auf beiden Bahnen: `architekt plan <auftrag>`,
`aushaertung <plan>` und `abschluss [<plan>]` mit dem Weg
`TEAM_WEG_ARCHITEKT` — `entfernt` ist Claude in der Sitzung (Vorgabe, der
Einstieg lehnt ab), `lokal` und `openrouter` fahren das Programm aus
`TEAM_PROGRAMM_PLAN`, `_AUSHAERTUNG` oder `_ABSCHLUSS` über dieselbe Naht
wie die Rollen, mit dem Zuruf aus S3. Die Programme committen nicht; das
Kit prüft die Zone je Verb am Arbeitsbaum (sonst 47), und jeder Lauf bucht
sich sofort unter Kaskade N. Das Planformat des local kit und die Befehle
des Architekten in der Sequenz sind Regel in Vorlage und Briefing. Mitgebaut
ist `BL-379`, jetzt im Archiv; `BL-354` bleibt `teilweise` (S5 bis S7). Was
der Vertrag offen ließ, steht in der [Übergabe](uebergabe-skizze-h.md), die
blind geschriebene pwsh-Hälfte in [`windows-nachweis.md`](windows-nachweis.md).
`kit-test.sh` ist grün (2026-12-07, 1324 s, auf dem Stand von `c254bb5`);
`kit-test.ps1` steht als Punkt in [`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-06, Fortsetzung — Welle S3 ist gebaut, der Zuruf:** Vor dem
Bau hat der Owner zwei Fragen wie empfohlen entschieden: „Entfernt“ heißt im
local kit ein eigener Weg `openrouter` — dasselbe Programm über OpenRouter,
der Betrag unter `api` —, `entfernt` bleibt die Agenten-CLI; und S3 baut
`BL-377`, `BL-380` und `BL-381` mit, weil sie dieselben Stellen anfassen
(`BL-379` folgt mit S4, `BL-378` mit S6). Gebaut auf beiden Bahnen:
`--lokal`, `--openrouter` und `--entfernt` an Ralph, Harry, Marv, Frank,
Axel, Halb- und Vollautomatik, Fix-Phase und `team-status`, für einen Lauf;
die Automatiken reichen den Zuruf als Option weiter. Kein Weg wechselt von
selbst: zwei Zurufe, ein Programm-Weg ohne Programm und ein vertippter Weg
enden mit Exit 2, ein lokal bestellter Lauf über OpenRouter mit 47. Die
Startprüfung, die Kopfzeilen und `team-status` nennen jeden Weg mit seiner
Herkunft (Zuruf, Umgebung, Konfiguration). `BL-377`, `BL-380` und `BL-381`
stehen im Archiv; `BL-354` bleibt `teilweise` (S4 bis S7). Was der Vertrag
offen ließ, steht in der [Übergabe](uebergabe-skizze-h.md), die blind
geschriebene pwsh-Hälfte in [`windows-nachweis.md`](windows-nachweis.md).
Beim Nachweis kam ein kit-eigener Fund dazu, `BL-382`: `sitzungen-pruefen`
übersieht eine Sitzung vom Vortag, wenn das Ledger nur Zeilen von heute
trägt; der Test dazu ist zwischen 0:00 und 0:05 rot, auch am Stand vor S3.
`kit-test.sh` ist grün (2026-12-07, 1246 s); `kit-test.ps1` steht als Punkt
in [`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-06, Fortsetzung — die Abnahmekaskade nach S2 ist gelaufen:**
In `Feld H` lief Kaskade 44 durch die Vollautomatik des Kits, Bau und
Prüfrollen lokal über die Werkbank; Inhalt war `BL-43` der Werkbank in zwei
Stufen, wie der Owner entschied. Der Loop baute und quittierte beide Stufen
im ersten Versuch (64 s und 86 s), schrieb ihre CHANGELOG-Einträge und
zählte `.ralph-state` selbst weiter. Harry und Marv sweepten lokal nach dem
`fokus`-Zaun, ohne Befund; den Stand setzte das Kit. Weil die Fix-Phase
keinen Fund hatte, legte der Architekt auf Entscheid des Owners einen offen
benannten Köder samt Fund an: Frank lokal behob ihn über `./fixphase.sh` im
ersten Versuch, und die Gegenprobe des Kits bestätigte den Reproducer. Axel
lief nicht, weil Frank nicht scheiterte. Die Abnahmetests blieben
unverändert; gebucht ist alles mit `auth` `lokal` und 0 USD. `ledger-pruefen`
meldet zu K44 nichts, nur die neunzehn Altlücken K3 bis K23; das gilt nach
dem Entscheid des Owners als erfüllt, die Altlast steht als `BL-380`. Vorher
war das Update von `Feld H` rot, weil drei Kit-Tests an ihrem Wirt hingen;
behoben, im CHANGELOG unter `### Fixed`. Neu im Backlog sind fünf Funde der
Kaskade, `BL-377` bis `BL-381`; keiner hält den Strang auf. `kit-test.sh`
ist grün. Das Ergebnis gegen das Kriterium steht in der
[Übergabe](uebergabe-skizze-h.md) unter „Die Abnahmekaskaden“, `kit-test.ps1`
als Punkt in [`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-06, Fortsetzung — Welle S2 ist gebaut, die Prüfrollen
lokal:** Steht `TEAM_WEG_HARRY`, `_MARV`, `_FRANK` oder `_AXEL` auf `lokal`,
ruft der Einstieg der Rolle das Programm aus `TEAM_PROGRAMM_<ROLLE>` statt der
CLI (`programmstufe.py rolle`), über dieselbe Naht wie der Bau. Vorher ist der
Vertrag gegen die Werkbank in `Feld H` festgezogen: Die Token stehen in ihrem
Protokoll, nicht im Commit; Frank lokal gibt einen Fund bei Exit 6 und 7
selbst weiter; die Werkbank committet selbst, deshalb prüft das Kit am Diff und
hält bei einem Übergriff mit 47 an, statt zurückzurollen; ihre festen Pfade
prüft die Startprüfung. Die drei Entscheide vor S2 gelten, wie empfohlen. Die
Vollautomatik läuft mit allen Rollen lokal bis zum Abschlussbericht, mit
Attrappen auf der bash-Bahn; die pwsh-Hälfte ist blind geschrieben und steht
in [`windows-nachweis.md`](windows-nachweis.md). `BL-354` bleibt `teilweise`
(S3 bis S7 folgen), `BL-364` ist jetzt `teilweise`: Lokal binden die
Regeldateien nichts, der Wächter über die zwei Fassungen je Rolle kommt mit S5.
Es folgt die Abnahmekaskade in `Feld H` — vorher sagt Claude dem Owner
Bescheid, denn sie lädt das echte Modell.

**Stand 2026-12-06, Fortsetzung — das Ziel ist das local kit, ganz lokal:**
Nach S1 hat der Owner das Ziel des Strangs neu gesetzt: Das lokale Teamkit
läuft ganz lokal, wie `Feld H` zuletzt. Plan, Aushärtung, Bau, die Prüfrollen
und der Abschluss laufen über die Werkbank, das Gespräch führt der Berater.
Ausgefeilt wird hier im Kit, bis die Cloud ganz entfällt; entfernt heißt nur
OpenRouter, nur in Ausnahmefällen. Ein neues Feld des Owners beginnt, sobald
der Rückkanal als Pflicht steht. Der Wortlaut steht in Skizze H, der neue
Bauplan in der [Übergabe](uebergabe-skizze-h.md): S2 die Prüfrollen lokal,
S3 der Zuruf, S4 der Architekt im Loop, S5 die Werkbank ins Kit, S6 der
Rückkanal, S7 der Berater. Vor S2 stehen dort drei Fragen an den Owner. Die
32K aus `BL-364` und der Profilzeile von `Feld H` sind nachgemessen: Das
Hausmodell hat zuletzt 72K.

**Stand 2026-12-06, Fortsetzung — Welle S1 ist gebaut, die Programm-Stufe im
Bau:** Vor S1 lief auf der Linux-Maschine, was die
[Übergabe](uebergabe-skizze-h.md) verlangte. `Feld H` ist nachgezogen: Der
lokale Commit mit dem Ledger liegt jetzt auf `2445a71`, gepusht ist er nicht.
Die Gegenprobe zum Fix ist grün: die vier Testdateien des Käfigs mit 35 passed
ohne einen Skip, die ganze Suite mit 2473 passed und 12 skipped. Dann S1:
`BL-352` ist im Archiv, `BL-354` hat seine erste Ebene (`teilweise`), `BL-247`
seinen Punkt 4. Steht `TEAM_WEG_RALPH` auf `lokal`, baut je Stufe das Programm
aus `TEAM_PROGRAMM_BAU` (`team/tools/programmstufe.py`). Exit 0 und ein Commit
bei unveränderten Abnahmetests quittieren die Stufe, sonst hält der Loop mit
Exit 47 an. Den CHANGELOG-Eintrag schreibt der Loop, die Bauzeile trägt `auth`
`lokal`. Die pwsh-Hälfte ist blind geschrieben; ihre fünf Punkte stehen in
[`windows-nachweis.md`](windows-nachweis.md), der Punkt der Werkbank ist dort
abgeräumt. Es folgt S2, der Zuruf; die Abnahmekaskade in `Feld H` danach.

**Stand 2026-12-06, Fortsetzung — die Werkbank-Suite ist unter Windows
belegt:** Die Vorbedingung des Strangs ist erfüllt. Der erste Lauf unter
Windows war rot: Zwölf Fälle des Käfigs, den es nur unter Linux gibt, hatten
keine Weiche für Windows; `bau` traf keiner. Der Owner zog den Fix vor den
Bau. Er liegt in `Feld H` als `2445a71` und ändert nur `tests/`: Die Fälle
überspringen unter Windows mit Grund, unter Linux laufen sie wie bisher.
Danach ist die Suite unter Windows grün, 2471 passed und 14 skipped. Der
Punkt in [`windows-nachweis.md`](windows-nachweis.md) ist abgehakt, der Beleg
steht dort und in Skizze H unter Frage 7. Der Bau beginnt mit Welle S1 der
[Übergabe](uebergabe-skizze-h.md); davor stehen dort unter „Vor S1“ zwei
Schritte für die Linux-Maschine: `Feld H` nachziehen und die Gegenprobe zum
Fix.

**Stand 2026-12-06, Fortsetzung — der Strang von Skizze H beginnt unter
Windows:** Nach Triage, Übergaben und Windows-Lauf folgt der Strang (Skizze
H, Frage 8). Sein erster Schritt ist kein Bau: Frage 7 verlangt vorher die
Suite der Werkbank einmal unter Windows. Unter Linux ist sie am selben Tag
grün, 2473 passed und 12 skipped; die zwölf sind die Windows-Fälle, die erst
dort laufen. Der Punkt steht mit seinen Befehlen in
[`windows-nachweis.md`](windows-nachweis.md); die 13 abgehakten Punkte des
zweiten Laufs sind dort abgeräumt, ihre Belege stehen im Archiv. Weil die
Liste jetzt keinen Testfall des Kits nennt, verlangt ihr Test keinen mehr,
liest aber jede Nennung der Form `test_bl<N>…::fall`. Den Bauplan des Strangs
trägt [`uebergabe-skizze-h.md`](uebergabe-skizze-h.md): vier Wellen — S1
die Programm-Stufe im Bau (`BL-352`, `BL-354` Ebene 1, `BL-247` Punkt 4), S2
der Zuruf, S3 die Abnahme als Phase (`BL-340` Teil B), S4 der ausdrückliche
Rückfall —, danach die Abnahmekaskade in `Feld H`. Die drei Fragen, die S1
aufhielten, hat der Owner am selben Tag wie empfohlen entschieden: Eine
nicht quittierte Programm-Stufe endet mit Exit 47, ihren CHANGELOG-Eintrag
schreibt der Loop, und die Bauzeile im Ledger trägt `auth` `lokal`.

**Stand 2026-12-06 — der zweite Windows-Lauf ist vollständig:** Alle 13
Punkte in [`windows-nachweis.md`](windows-nachweis.md) sind auf der
Windows-Maschine belegt (Windows 11, pwsh 7.7.0), am Stand `2183ed4`; der
Hook schweigt. Die Befunde lagen alle in Tests oder im Selbsttest, keiner im
Kit, und sind vor dem Abhaken gefixt. Die Vorlage `FRANK_PWSH` hatte einfache
Klammern unter `str.format`. Die CLI-Attrappe aus `test_bl337` war ein
`.cmd`, das den mehrzeiligen Prompt abschnitt; sie ist jetzt eine `.ps1` wie
in `BL-117`. `test_bl362_370` hatte einen Testwert mit führendem `/`, den
Git Bash umschreibt. Der Parallellauf aus `test_bl341_360_376` überspringt
unter Git Bash und hat einen neuen pwsh-Zwilling für den bisher ungeprüften
Schutz in `vollautomatik.ps1`. Die Platzhaltersuche von `kit-test.ps1`
verglich mit `-match` ohne Rücksicht auf die Schreibweise; sie nutzt jetzt
`-cmatch`, der Wächter steht in `test_bl122`. `kit-test.ps1` und die
Kit-Suite sind grün. Die Belege stehen im Archiv, je Eintrag „Auf Windows
belegt", die Fallen dieses Laufs in der Liste. Die abgehakten Punkte räumt
die Bau-Maschine mit der nächsten Welle ab.

**Stand 2026-12-05, Fortsetzung — die Mechanik aus `BL-351` gebaut, die
Übergaben sind abgearbeitet:** Franks Gegenprobe ist Mechanik (Entscheid des
Owners vom selben Tag: ein neuer Wert `TEAM_EINZELTEST`, leer per Default, vom
Installer vorbelegt, wenn der Smoke-Test pytest fährt; grün ohne Fix geht über
Exit 46 an den Menschen). `BL-351` ist damit ganz im Archiv, und mit ihm ist
die letzte Übergabe gebaut und gelöscht — offen sind nur noch Einträge für den
Strang von Skizze H (`BL-340` Teil B, `BL-352`, `BL-354`, `BL-364`), `BL-358`
und die beiden mit Absicht halb gebauten (`BL-243`, `BL-247`). Es folgt der
Windows-Lauf für alle Pakete — Regeltexte, Fix-Phase, CLI-Aufruf und diese
Mechanik — nach [`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-05, Fortsetzung — Welle 5 mit H6 gebaut, der eine
CLI-Aufruf:** `BL-337`, `BL-362` und `BL-370` sind im Archiv, in einem Commit,
weil alle drei dieselbe Zeile in `team_claude_schreiben` und
`Team-ClaudeSchreiben` umbauen. Die CLI der Bau-Maschine ist 2.1.332 (in der
IDE gebündelt, nicht im `PATH`; nachgesehen war das Verhalten an 2.1.296). Die
Liste der Sitzungsvariablen ist an `env` der Bau-Sitzung gemessen — 17 Namen,
dieselben wie bei der Triage. `BL-370` ist einmal an der echten CLI belegt
(zwei Aufrufe mit haiku über das Abo, vom Owner freigegeben): ohne die
Variable kannte die Rolle ein Codewort aus der Auto-Memory, und ihr Transkript
trug den Index, über `team_claude` nicht; dieselbe Probe zeigt, dass die Rolle
ihre eigene Sitzungskennung bekommt (`BL-362`). Die Linux-Suite war vor dem
Bau grün bis auf `test_bl173`. Damit sind die Übergaben zu `BL-328` bis
`BL-343` und zu `BL-359` bis `BL-376` gebaut und gelöscht; aus ihnen bleiben
nur Einträge für den Strang von Skizze H (`BL-340` Teil B, `BL-364`). Es
folgt die Mechanik aus `BL-351` — vom Owner bestätigt: vor dem Windows-Lauf,
damit ihre pwsh-Hälfte mitgeprüft wird —, dann der Windows-Lauf für alle
Pakete. Die neuen pwsh-Hälften stehen in
[`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-05, Fortsetzung — Reihenfolge entschieden, die Regeltexte
gebaut:** Der Owner hat entschieden, wie es weitergeht: Welle 4, Welle E und
die Wellen H4 und H5 in einem Zug, weil sie Franks Briefing, das
Ausschlusskriterium und das Regel-Inventar teilen — erst die Regeltexte,
dann die Mechanik der Fix-Phase; danach Welle 5 mit H6 (der CLI-Aufruf).
Windows prüft erst nach allen dreien, in einem Lauf. Gebaut ist der erste
Teil: `BL-335` und `BL-368` (im Archiv), dazu die Regeltexte von `BL-340`
(Teil A), `BL-351`, `BL-353` und `BL-372` (alle vier `teilweise`, der Rest
kommt mit der Fix-Phase; Teil B von `BL-340` im Strang von Skizze H). Die
Linux-Suite war vor dem Bau grün bis auf den bekannten Umgebungsfall
`test_bl173`. **Zweiter Commit — Frank, Beutebuch, CHANGELOG:** `BL-369`
(`team/tools/changelog.py`), `BL-372` (Franks Exit 46, die Fix-Phase nimmt den
nächsten Fund) und `BL-374` (`set … --stand`) sind im Archiv, dazu Franks
Teil von `BL-351` (offen ist dort nur die Mechanik). Die erledigten Punkte
des Windows-Nachweises sind abgeräumt, die neuen pwsh-Hälften stehen in
[`windows-nachweis.md`](windows-nachweis.md). **Dritter Commit — das Ende
der Fix-Phase:** `BL-341` (die volle Suite nach dem letzten Fix), `BL-360`
(die Dauer im Bericht), `BL-376` (keine Rundenlimit-Warnung nach einem
regulären Ende) und `BL-353` (die Konsolenprobe der pwsh-Bahn) sind im
Archiv. `kit-test.sh` am zweiten Commit war rot: Drei neue Texttests
verlangten in einer einbahnigen Installation die Entrypoints der anderen
Bahn; sie überspringen jetzt sichtbar. **Vierter Commit:** `BL-375` (die
Auswerteregel zieht mit) ist im Archiv. Damit sind Welle 4, Welle H4 und
Welle H5 gebaut und Welle E bis auf die Mechanik aus `BL-351`, ein eigener
Schritt. Es folgen Welle 5 mit H6 (der CLI-Aufruf), dann der Windows-Lauf.

**Stand 2026-12-05 — der Windows-Nachweis ist vollständig:** Alle Punkte
in [`windows-nachweis.md`](windows-nachweis.md) sind auf der
Windows-Maschine belegt (Windows 11, pwsh 7.7.0); der Hook schweigt. Dabei
fiel ein Befund an, gefixt vor dem Abhaken: Die Probe `pruefe-windows.ps1`
las den Exit-Code nach einer vorzeitig beendeten Pipeline und hielt git und
Python für nicht lauffähig (Wächter in `test_bl122_native_exitcode.py`).
`BL-361` hat einen Nachtrag auf Entscheid des Owners: Die Probe nennt eine
laufende AMD Software auch bei schnellem Start beim Namen (im Archiv).
`kit-test.ps1` und die Kit-Suite sind am Stand des Nachtrags grün. Die
Belege stehen auch im Archiv, je Eintrag „Auf Windows belegt"; `Feld B`
kann auf den Zwei-Schritt-Weg umsteigen (`BL-345`). Die erledigten Punkte
räumt der nächste Commit ab, am einfachsten zusammen mit den Punkten der
nächsten Welle: Ohne neue Punkte muss der Test der Liste mit, er verlangt
mindestens einen genannten Testfall.

**Stand 2026-12-04, vierte Sitzung — `--pruefen`, Welle D, H3 und F und der
Folgepunkt von `BL-329` gebaut:** `vollautomatik --pruefen` (Entscheid des Owners) fährt die
Startprüfung ohne Start, ohne Lauf-Log und ohne einen Stub aus `BL-326` als
gesichtet zu vermerken; Exit wie `startpruefung.py`. Er ist der
Konsistenz-Check der Scharfschalt-Sequenz, jetzt hinter Budget und Fokus;
belegt im Archiv bei `BL-330`. Dazu `BL-344` (nach einer Handauflösung rückt
die Basis der CLAUDE.md vor), `BL-367` (`/backups/` und der Ersetzungsweg
im Update), `BL-355` (der Eingang des Kits, `geteilt/kit-eingang.py`, und der
Positivtest des Sendeteils), `BL-357` (die Feldspanne im Werkzeug, offen
geschrieben) und der Folgepunkt von `BL-329` (die Hilfe der übrigen Werkzeuge
unter `team/tools/`), alle jetzt im Archiv. Gegen GitHub ist das Eingangswerkzeug
noch nicht gelaufen — der erste echte Lauf ist ein Handgriff des Owners. Was
Windows belegen muss, steht in
[`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-04, dritte Sitzung, Fortsetzung — Welle 3 und Welle G
gebaut:** die gemeinsame Startprüfung (`BL-330`, `BL-333`, `BL-336`) als
Python-Werkzeug `team/tools/startpruefung.py` für beide Bahnen, dazu Ralphs
Plan-Riegel, sein Warnblock und die Stash-Zählung, und `BL-356` (der Architekt
bucht seine Aushärtung selbst mit `sitzung-messen --buchen`; keine
Platzhalter mehr in der Sequenz). Alle vier im Archiv. Offen bleibt aus der
Startprüfung allein der spätere Befehl `--pruefen` — er liegt dem Owner zur
Entscheidung vor. Die pwsh-Hälften sind geschrieben, nicht gefahren; ihre
Punkte stehen in [`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-04, dritte Sitzung — Welle C und Welle B gebaut:** `BL-347`
und `BL-348` (der Testharnisch von `test_bl326` und Schritt 2 beider
Selbsttests), `BL-349` und `BL-350` (beide `team-status.ps1`), alle jetzt im
Archiv. Damit ist `kit-test.ps1` auf Windows wieder ein Signal: Ein Rot dort
ist ein Befund, kein bekannter Harnischfehler mehr. Die pwsh-Hälften sind
geschrieben, nicht gefahren; ihre Punkte stehen in
[`windows-nachweis.md`](windows-nachweis.md).

**Stand 2026-12-04, Nachtrag — der Windows-Nachweis liegt gesammelt in
[`windows-nachweis.md`](windows-nachweis.md).** Was die Wellen A, H1, H7 und 2
nur blind schreiben konnten, steht dort mit den Befehlen für die
pwsh-Sitzung, je Eintrag ein Punkt zum Abhaken. Die drei Übergaben verweisen
darauf, statt es selbst zu tragen, denn jede löscht ihr letzter Bau-Commit. Startet
eine Claude-Code-Sitzung im Kit-Klon auf Windows, meldet ein
`SessionStart`-Hook aus `.claude/settings.json` die offenen Punkte, und Claude
legt die Befehle vor. Auf jedem anderen System schweigt er.

**Stand 2026-12-04, zweite Sitzung — Welle H7, Welle 2 und Welle H2 gebaut:**
`BL-361`, `BL-365`, `BL-366` und `BL-373` (H7), `BL-339`, `BL-334` und
`BL-332` (Welle 2) und `BL-371` (H2), alle jetzt im Archiv; `BL-329` ist
`teilweise` — `kosten.py` und `kit-melden` haben ihre Hilfe, die übrigen
Werkzeuge sind der Folgepunkt aus dem Entscheid. Die Preise für
`claude-haiku-5-5` sind an der Preisseite des Anbieters bestätigt, dazu
Fable und Mythos 5.2, die bis dahin still als 5 liefen. Die pwsh-Hälften —
die Messung des Python-Starts in `pruefe-windows.ps1`, Franks Feldfall über
`frank.ps1`, `kit-melden.ps1 --hilfe` — sind geschrieben, nicht gefahren;
was Windows nachweisen muss, steht in den beiden Übergaben unter
**Nachweis**.

**Stand 2026-12-04 — die Fragen der drei offenen Übergaben sind entschieden,
Welle A und Welle H1 gebaut.** Der Owner hat jede Frage aus den Übergaben zu
`BL-328` bis `BL-343`, zu `BL-344` bis `BL-357` und zu `BL-359` bis
`BL-376` so entschieden, wie die Triage es empfohlen hatte (alle drei sind seit
2026-12-05 gebaut und gelöscht); der Entscheid steht in den Übergaben und je Eintrag
in der Statusspalte. Offen bleibt allein, ob die gemeinsame Startprüfung
später ein eigener Befehl wird (`./vollautomatik.sh --pruefen`, Übergabe zu
`BL-328` bis `BL-343`) — dazu gab es keine Empfehlung. Gebaut auf der
Linux-Maschine, alles in `smoke_warten.py` und im Nachsatz der Rollen:
`BL-345`, `BL-346`, `BL-359` und `BL-363` (jetzt im Archiv) und Teil (3) von
`BL-360` (jetzt `teilweise`; Teil (4) kommt mit `BL-341`). Die pwsh-Hälften
sind geschrieben, nicht gefahren — was Windows nachweisen muss, steht in den
Übergaben unter **Nachweis**.

**Stand 2026-12-03 — Triage: 19 Meldungen vom 2026-10-29 bis 2026-11-25 lagen
ohne Nummer da** — acht aus `Feld H`, elf aus einem neuen Feld. Sie bekommen
`BL-359` bis `BL-376`. Die Meldung zu `kosten.py sitzung-messen --help` ist der
zweite Feldfall von `BL-329` und teilt dessen Nummer; die Meldung zu Ralphs
Added-Einträgen teilt die der Frank-Meldung derselben Bauart (`BL-369`). Die
Meldung „Suite über der Frist" trägt zwei eigenständige Befunde (`BL-359`,
`BL-360`) und als Nebenbefund den zweiten Feldfall von `BL-337`. Jede Meldung
ist am Code beider Bahnen nachgeprüft; acht Befunde sind auf der bash-Bahn in
Wegwerf-Repos mit den Kit-Werkzeugen nachgestellt, die Längen der Regeldateien
nachgemessen. pwsh ist auf der Triage-Maschine nicht installiert; die
pwsh-Fundstellen sind gelesen, nicht gefahren.

> **Ein neues Feldkürzel: `Feld I`** — Greenfield, Windows 11, einbahnig
> pwsh: Workflow-Definitionen (XML) einer Software für verwalteten
> Dateitransfer, dazu eine Prüfkette in Python; die Rollen erreichen das
> Zielsystem nicht, Laufzeitbelege kommen als Joblog eines Handlaufs. Acht
> Kaskaden bis zum 2026-11-25 (Stand der jüngsten Meldung), eine erste Version
> nach der zweiten Kaskade. Die Meldungen trugen kein Kürzel („vergibt der
> Maintainer", „bitte vergeben"). **Ein Feld, nicht zwei:** Die späteren
> Meldungen verweisen auf die früheren („dasselbe Projekt wie …"), die
> Fundnummern steigen über alle elf durch (`HM-1` bis `HM-62`), und beide
> Meldungen vom 2026-11-19 beschreiben dieselbe Vollautomatik mit sieben
> Baustufen. Auch nicht `Feld B`, das ebenfalls einbahnig pwsh läuft: Dort
> standen am 2026-10-26 rund vierzig Kaskaden in einem Bestand, hier beginnt
> eine frische Installation am 2026-10-29 bei `HM-1`. Von dort kommen `BL-367`
> bis `BL-376`. Die Profilzeile steht im [README](../README.md#herkunft).

> **`Feld H` ist abgeschlossen** — 42 Kaskaden bis zum 2026-12-03, ab dem
> 2026-11-17 nur unter Linux; den Stand trägt Skizze H
> ([`roadmap-skizzen.md`](roadmap-skizzen.md), „Bei Abschluss"). Seine acht
> Meldungen stammen vom 2026-10-29 bis 2026-11-02, ab der fünften Kaskade,
> noch auf Windows 11 mit der pwsh-Bahn. Vier berühren die Skizze: `BL-364` ist ihre Frage 4 (die
> Regeldateien passen nicht in ein 32K-Fenster); `BL-363` ist der lokale Fix an
> `smoke_warten.py`, den sie unter „Bei Abschluss" nennt — die einzige
> Kit-Datei, die das Feld geändert hat, und das Update für die Abnahmekaskade
> in `Feld H` (Frage 6) nähme ihn heraus; `BL-362` fasst den CLI-Aufruf in
> `team_claude()` an, vor den die Skizze ihre Weiche setzt; `BL-361` gehört vor
> den Windows-Lauf der Werkbank-Suite aus Frage 7.

**Was die Triage sortiert hat, nach Wirkung:**

- **Still falsch, ohne Signal:** `BL-369` (nach einem Versionsschnitt landen
  CHANGELOG-Einträge unter der alten Version — drei von fünf Fixen, sechs von
  sieben Stufen; keine Erfolgsprüfung liest den CHANGELOG), `BL-370` (die
  Auto-Memory des Architekten steht im Kontext jeder Rolle; ein Fund zitierte
  einen Entscheid, der in keinem versionierten Dokument stand), `BL-367`
  (`backups/` im gitignore-Fragment verschluckt jeden gleichnamigen Ordner in
  jeder Tiefe — nachgestellt —, und ein geänderter Fragmenteintrag erreicht
  kein Bestandsprojekt), `BL-375` (ein Fix ändert die Logzeile, die
  Auswerteregel bleibt — dreimal in einer Fix-Phase), `BL-374` (die
  Stand-Zeile verliert den bewusst offenen Rest — nachgestellt), `BL-371`
  (`claude-haiku-5-5` fehlt in der Preistabelle, sein Anteil fehlt still im
  Ledger).
- **Falscher Befund, der eine Rolle losschickt oder einen Lauf anhält:**
  `BL-359` (`smoke_warten.py warten` ohne Kennung meldet ein fremdes Grün,
  `start` stellt eine zweite Suite daneben — beides nachgestellt), `BL-365`
  (ein altes Steuerzeichen stoppt jeden weiteren Lauf als „Ergebnis dieses
  Laufs" — nachgestellt), `BL-363` (`-n` in den `addopts` macht die
  Umgebungsprobe aus `BL-320` blind — nachgestellt), `BL-372` (ein Fund, der
  den Menschen braucht, endet in drei Rollbacks und einer Ermittlung über
  9,61 USD oder in Exit 43), `BL-368` (ein Testlücken-Fund mit grünem
  Reproducer kann Franks Abnahme nicht bestehen).
- **Zeit ohne Grund:** `BL-360` (die Dauer der Suite erreicht weder Prompt
  noch Bericht — viermal zehn Minuten im Vordergrund, die 75-%-Warnung aus
  `BL-232` kam nie), `BL-361` (AMD Radeon Software bremst unter Windows jeden
  Python-Start; die Suite lief bis zum Zehnfachen).
- **Ein Risiko ohne beobachteten Schaden:** `BL-362` (Rollen erben die
  `CLAUDE*`-Variablen einer Claude-Code-Sitzung).
- **Anzeige, die zum Überlesen erzieht:** `BL-373` (der Hinweis aus `BL-289`
  trifft jeden regelkonformen Fund des Loop-Sweeps — nachgestellt), `BL-376`
  (die Rundenlimit-Warnung nach einem regulären Ende), `BL-366`
  (`schreibzone.py` hält das Beutebuch-Archiv für eine fremde Datei).
- **Eine Grenze, die das Kit nicht kennt:** `BL-364` (die Regeldateien sind
  für ein 32K-Fenster zu lang).
- **Zweite Feldfälle offener Einträge:** `BL-329` (neu dazu: ein fehlendes
  Transkript endet ebenfalls im Traceback) und `BL-337` (die CLI weckte eine
  headless Sitzung mit einer späten Benachrichtigung, die Ergebniszeile
  zählte nur den letzten Abschnitt). **Beifang:** `BL-357` hat eine vierte
  Stelle — auch `bootstrap/TEAM.md` nennt eine Spanne, die bei `Feld D`
  endet, und diese Datei wird in jedes Projekt installiert.

> **Vor die Überführung oder in ihren Strang.** Skizze H hat in Frage 8
> entschieden: erst die Triage, dann die Übergaben, dann der Strang. Danach
> gehören **vierzehn** der neuen Einträge vor die Überführung — sechs, weil sie
> eine Stelle des Strangs selbst anfassen (`BL-361`, `BL-362`, `BL-363`,
> `BL-369`, `BL-370`, `BL-371`), acht, weil sie Zeilen mit einer Welle der
> offenen Übergaben teilen, die ohnehin davor liegt (`BL-359`, `BL-360`,
> `BL-367`, `BL-368`, `BL-372`, `BL-374`, `BL-375`, `BL-376`). Drei hängen an
> keiner dieser Stellen und sind klein (`BL-365`, `BL-366`, `BL-373`); einer
> gehört in den Strang (`BL-364`, beim Schritt „Prüfrollen lokal" aus
> Frage 4). Wellen, Fundstellen, Fallen, Tests und die Fragen an den Owner
> standen in der Übergabe zu `BL-359` bis `BL-376`; ihr letzter Bau-Commit hat
> sie am 2026-12-05 gelöscht. Gebaut wird weiter auf der Linux-Maschine, die
> pwsh-Hälften prüft danach Windows.

**Stand 2026-11-24 — ein Vorschlag des Owners, keine Meldung: eine Rolle gegen
die kognitive Schuld des Menschen.** Er bekommt `BL-358`. Seit `BL-203`
verlangt das Kit, dass der Stakeholder den Diff lesen *könnte*; nichts hält
diese Fähigkeit instand, und der Normalbetrieb baut sie ab. Ausgearbeitet ist
ein Coach, der je Kaskade Fragen mit Anker im Code stellt, verfehlte Fragen
wieder vorlegt und ein Schuldkonto je Modul führt. Vor dem Bau stehen drei
Entscheidungen des Owners, eine Probe von Hand und eine Skizze; der Eintrag
steht deshalb in keiner Übergabe.

> **Die Meldungen, die hier als nicht triagiert standen, sind am 2026-12-03
> triagiert** (Abschnitt darüber, `BL-359` bis `BL-376`). Es waren 19, nicht
> 17: Zwei aus `Feld I` kamen am 2026-11-25 dazu, nach diesem Stand.
> `test_bl267` ist seither wieder grün.

**Stand 2026-10-29 — Nachzügler der Triage vom 2026-10-28: eine Meldung aus
`Feld B` vom 2026-10-26 lag ohne Nummer da.** Abgelegt wurde sie am selben
Tag, gepusht erst am 2026-10-29, nach der Triage; `test_bl267` nannte sie.
Sie bekommt `BL-356`, und ihr eigener Kopf bringt einen Beifang: `BL-357`.
Beide standen in der Übergabe zu `BL-344` bis `BL-357` (gebaut, am
2026-12-05 gelöscht); keiner brauchte für den Nachweis Windows.

> **Triagiert auf der Maschine von `Feld B`** (Windows 11, pwsh 7, Git Bash
> daneben). Am Code nachgeprüft und auf beiden Bahnen nachgestellt, mit
> Probeskripten in der Zeilenform des Briefings — und das präzisiert die
> Meldung: In bash ist die Zeile des Briefings schon ein Syntaxfehler, und
> eingefügt läuft die Zeile danach trotzdem.

- **Ein Weg, den es nicht gibt — und eine Bahn, die nach dem Fehler
  weiterfährt:** `BL-356` (die Scharfschalt-Sequenz verlangt Werte zum
  Abschreiben, die nur das Werkzeug kennt; in pwsh bricht schon der
  Platzhalter den ganzen Block ab, in bash fällt eingefügt nur die Buchung
  aus, und Zeiger, Check und Start laufen). Nah an `BL-330`, keine Dublette:
  Der prüft am Start, `BL-356` ist die Stelle davor.
- **Anzeige:** `BL-357` (die Meldungsvorlage von `kit-melden` nennt eine
  Spanne, die bei `Feld D` endet).

**Stand 2026-10-28 — Triage: zehn Meldungen vom 2026-10-26 bis
2026-10-28 lagen ohne Nummer da** — drei aus `Feld B`, zwei aus der
pwsh-Prüfung der Bauten vom 2026-10-18 auf der Windows-Maschine und fünf aus
einem neuen Feld. Sie bekommen `BL-344` bis `BL-354`. Der Nachtrag zu
`smoke_warten.py start` teilt die Nummer seiner Hauptmeldung (`BL-345`), der
Nachtrag „entfernte Modelle nur ausdrücklich" die seiner Bezugsmeldung
(`BL-354`), und Teil 3 der Meldung „Lokale Stufen im Team" ist der zweite
Feldfall von `BL-351`. Zwei Meldungen tragen je einen zweiten, eigenständigen
Befund; er bekommt eine eigene Nummer (`BL-348`, `BL-350`). Dazu kommt
`BL-355` aus einer Rückfrage des Owners in derselben Sitzung: Wird die
Mechanik für Pull Requests fremder Nutzer weiterverfolgt?

> **Diesmal auf Windows triagiert, mit beiden Bahnen.** Jede Meldung ist am
> Code nachgeprüft. Nachgestellt: die stumme Buchung und die Hilfe auf der
> pwsh-Bahn in einer Wegwerf-Installation mit beiden Bahnen, die Basis der
> CLAUDE.md und `warten` ohne Kennung synthetisch am Kit-Werkzeug.
> `smoke_warten.py start` unter `cmd.exe` und `test_bl326` waren schon am
> 2026-10-26 auf dieser Maschine nachgestellt, der Code ist seither
> unverändert. Die Strg+C-Behauptung aus `BL-353` ist an der laufenden Sitzung
> gemessen, rein lesend — und präzisiert die Meldung.

> **Ein neues Feldkürzel: `Feld H`** — Greenfield, Windows 11, beide Bahnen
> installiert, gearbeitet auf der pwsh-Bahn, Python: Das Produkt lässt ein
> lokales Sprachmodell (32K-Fenster) über einen lokalen Server arbeiten; ab
> der dritten Kaskade baut ein Programm im Produktivcode einzelne Stufen mit
> diesem Modell. Drei Kaskaden bis zum 2026-10-28, Planung ab dem 2026-10-26.
> Die Meldungen trugen noch kein Kürzel („vergibt der Maintainer"); von dort
> kommen `BL-349` bis `BL-354`. Die Profilzeile steht im
> [README](../README.md#herkunft).

**Was die Triage sortiert hat, nach Wirkung:**

- **Still falsch, ohne Signal:** `BL-344` (nach einer Handauflösung rückt die
  Basis der CLAUDE.md nie vor — nachgestellt: Schon **eine** bewusst anders
  formulierte Stelle hält danach jede neue Kit-Regel auf, die Datei bleibt bei
  jedem Update ganz unangetastet), `BL-349` (die pwsh-Bahn bucht jeden
  Closeout stumm; die Meldung mit der gebuchten Achse, die das Briefing lesen
  lässt, erscheint nie, und ein rotes Werkzeug mit Ausgabe endet dort mit
  Exit 0), `BL-351` (ein Red-Team-Fund stellt über Franks Fix einen
  Vertragswert um, den der Plan gemessen hat — zweimal im Feld, aufgefallen
  erst im Closeout).
- **Falscher Befund, der eine Rolle losschickt:** `BL-345` (`smoke_warten.py`
  meldet unter Windows ROT, ohne dass ein Test lief, wenn der Interpreterpfad
  relativ mit Schrägstrichen steht), `BL-353` (die Suite ist in jeder Rolle
  grün und im Terminal des Menschen rot — die Rolle erbt eine Konsole mit
  abgeschaltetem Strg+C), `BL-348` (ein roter Installer-Selbsttest heißt in
  Schritt 2 beider Selbsttests „nicht gefahren").
- **Geld ohne Grund:** `BL-346` (ein einziger fremder `smoke-*.log` hält
  `warten` ohne Kennung für immer bei 75; die Rolle wartet, bis Frist oder
  Budget erschöpft sind — der Ausgang, gegen den `BL-281` gebaut ist).
- **Kit-Selbsttest rot, ohne Fehler im Produktcode:** `BL-347` (`test_bl326`
  hängt unter Windows auf der bash-Bahn, weil `taskkill /T` den MSYS-Enkel der
  Attrappe nicht erreicht).
- **Anzeige:** `BL-350` (`team-status.cmd --hilfe` druckt drei Fehler; der
  Wächter aus `BL-229` sieht es nicht, weil der Rest der Zeile parst).
- **Ein Weg, den es nicht gibt, und die Auflage des Owners dazu:** `BL-352`
  (eine Stufe, die ein Programm statt eines Agenten baut, hat im Loop keinen
  Platz — drei Nähte von Hand), `BL-354` (jede Rolle jederzeit lokal oder
  entfernt; entfernte Modelle nur auf ausdrückliche Anweisung).
- **Ein Weg, der nie gelaufen ist:** `BL-355` (der Rückkanal für fremde
  Nutzer — null PRs, null Issues, null Forks seit Anlage des Repos; der
  Sendeteil hat keinen Positivtest, der Eingang keine Routine).

> **`BL-352` und `BL-354` sind ein Strang, kein Bau.** Der Owner hat die
> Endform entschieden: Die lokale Werkbank wird ein lokaler Teil des Kits.
> Das berührt `team_claude()` (heute der einzige Weg jeder Rolle), die
> Konfiguration, das Briefing des Architekten, die Startbefehle, das Ledger
> (`BL-247`, offener Punkt 4) und eine Phase ohne Modell (`BL-340` Teil B) —
> und es ist die Frage, die Skizze F für eine zweite CLI stellt, hier für ein
> lokales Modell. Vor dem Bau steht eine Skizze in `roadmap-skizzen.md`. Ohne
> sie baubar ist aus `BL-352` nichts; für seine dritte Naht gibt es schon
> heute einen Weg über die Konfiguration.

> **Gebaut wird weiter auf der Linux-Maschine.** Reihenfolge, Fundstellen,
> Fallen, Nachweis und die Fragen an den Owner standen in der Übergabe zu
> `BL-344` bis `BL-357`; ihr letzter Bau-Commit hat sie am 2026-12-05
> gelöscht, wie die zu `BL-328` bis `BL-343`. Fünf Einträge lassen
> sich auf der Bau-Maschine nicht nachweisen — `BL-345`, `BL-347`, `BL-349`,
> `BL-350` und `BL-353` brauchen Windows (`cmd.exe`, MSYS unter Windows, pwsh,
> die Windows-Konsole), dazu die pwsh-Hälfte von `BL-348`. Die
> Windows-Maschine fährt sie nach dem Bau.

**Stand 2026-10-17 — Triage: vierzehn Meldungen vom 2026-10-12 bis
2026-10-17 lagen ohne Nummer da**, zwölf aus einem neuen Feld und zwei aus
`Feld F`. Sie bekommen `BL-328` bis `BL-341`. Dazu kommen zwei Beifänge:
`BL-342` beim Nachstellen von `BL-328`, `BL-343` im Nachweislauf dieser
Triage. Jede Meldung ist am Code beider Bahnen nachgeprüft
und, wo es ging, auf der bash-Bahn nachgestellt. pwsh ist auf der
Triage-Maschine nicht installiert; die pwsh-Fundstellen sind gelesen, nicht
gefahren.

> **Ein neues Feldkürzel: `Feld G`** — Greenfield, Linux, bash-Bahn:
> Prüfwerkzeuge in Python über den Ausgaben einer Analyse-Werkzeugkette für
> Binärdateien; die Eingaben sind große Fremddaten.
> Sieben Kaskaden vom 2026-10-12 bis zum 2026-10-17, dann abgeschlossen. Seine
> Meldungen trugen noch kein Kürzel („noch keins vergeben"); von dort kommen
> `BL-328` bis `BL-339`. Die Profilzeile steht im
> [README](../README.md#herkunft).

**Was die Triage sortiert hat, nach Wirkung:**

- **Geld falsch gezählt oder ohne Spur:** `BL-339` (Sonnet 5.5 mit doppeltem
  Cache-Read-Satz — jede Messung eines Sonnet-5.5-Transkripts liegt 18 bis
  34 % zu hoch, und die Selbsteichung erklärt die Tabelle für geeicht),
  `BL-330` und `BL-332` (die Aushärtung ist beim Start ungebucht, und der
  Prüfer, der es sagen soll, hält sie 15 Minuten lang für die laufende
  Sitzung), `BL-334` (Exit 2 wegen Einträgen mit null Token, und das Briefing
  liest Exit 2 als „nicht buchen").
- **Still falsch, ohne Signal:** `BL-341` (die Vollautomatik meldet „beendet"
  auf einem roten HEAD), `BL-333` (acht Stufen auf einem Plan außerhalb von
  Git — danach gilt jedes Log des Laufs als älter als die Kaskade), `BL-337`
  (eine späte Hintergrundmeldung ersetzt das Ergebnis; Promise, Turns und
  Fehlerstatus hängen an der zweiten Antwort), `BL-342` (bei einem anderen
  Planordner findet das Beutebuch-Werkzeug still keinen Fund), `BL-336`
  (beide Sweeps ohne den Fokus des Plans).
- **Falscher Befund, der eine Rolle losschickt:** `BL-328` (die Kit-Suite ist
  im Rollenlauf rot und außerhalb grün), `BL-335` (Franks Briefing lässt die
  Gegenprobe eines neuen Werts aus und verlangt dabei eine grüne Suite),
  `BL-343` (ein Kit-Test flackert, weil die mtime eines Logs vor der
  Commit-Sekunde des Plans liegen kann).
- **Anzeige und Bedienung:** `BL-338` (der Abschlussbericht zitiert sich
  selbst), `BL-329` (`--help` endet mit Traceback oder antwortet still falsch),
  `BL-331` (das Architekten-Briefing widerspricht sich).
- **Eine Idee, keine Störung:** `BL-340` — ein Abnahme-Loop, in dem ein Skript
  wartet und eine günstige Rolle urteilt.

> **Drei Startfehler, eine Stelle.** `BL-330`, `BL-333` und `BL-336`
> beschreiben, was die Vollautomatik beim Start nicht prüft, und der
> Wiederanlauf aus `BL-326` sitzt an derselben Stelle. In `Feld G` lief der
> Bau drei Kaskaden hintereinander ohne gebuchte Aushärtung. Die vier bekommen
> eine gemeinsame Startprüfung; Reihenfolge und Exit-Code stehen in der
> Übergabe.

> **Zwei Korrekturen an der offenen Übergabe zu `BL-327`.** Die
> Steuerzeichen-Prüfung sollte an `team_guard_verify` hängen — das rufen nur
> Red Team und Axel, nicht Frank und Ralph, die das Zeichen schreiben
> (`BL-341` zeigt es im Feld). Und der Kit-Test über die eigenen Dateien würde
> mitinstalliert und urteilte dann über das ganze Feldprojekt, genau der
> Fehlermodus aus `BL-340`. Beides ist beim Bau am 2026-10-18 umgesetzt (im
> [Archiv](backlog-archiv.md) bei `BL-327`).

> **Gebaut wird seit 2026-10-18 auf der Linux-Maschine** (Entscheid des
> Owners); die pwsh-Bahn prüft danach die Bau-Maschine. Der Auftrag mit
> Reihenfolge, Fundstellen, Fallen, Nachweis und den Fragen an den Owner stand
> in der Übergabe zu `BL-328` bis `BL-343`; ihr letzter Bau-Commit hat sie am
> 2026-12-05 gelöscht.

**Stand 2026-10-12 — Triage: zwei Meldungen aus `Feld F` vom 2026-10-10 und
2026-10-11 lagen ohne Nummer da.** Sie bekommen `BL-326` und `BL-327`. Beide
trugen noch kein Kürzel („vergibt der Maintainer"); ihre Lage ist die von
`Feld F`.

- **Still falsch, ohne Signal:** `BL-327` (ein `\b` im regulären Ausdruck wird
  auf dem Weg in die Datei zum Backspace — die Zusicherung kann nie rot werden
  und besteht jede Probe des Teams), `BL-326` (ein abgebrochener Rollenaufruf
  hinterlässt halbe Arbeit, auf der der Wiederanlauf ungeprüft weiterbaut).
- **Geld ohne Spur:** ebenfalls `BL-326` — die Kosten des abgebrochenen
  Aufrufs fehlen im Ledger, und kein Prüfer zeigt die Lücke.

> **`BL-327` steckt auch im Kit.** Der Eintrag `BL-234` im
> [Archiv](backlog-archiv.md) trägt seit dem 2026-10-03 zweimal das Byte 0x08,
> wo `\b` stehen sollte — geschrieben in einer Fix-Sitzung am Kit, von keinem
> Wächter bemerkt. Die Meldung beschreibt also keine Eigenheit des
> Feldprojekts, sondern den Weg, auf dem Agenten Text in Dateien schreiben.

> **Gebaut am 2026-10-18** auf der Linux-Maschine, beide Bahnen geschrieben,
> die bash-Bahn nachgewiesen; die Begründungen stehen im
> [Archiv](backlog-archiv.md). Die Übergabe dazu ist mit dem Bau gelöscht.

**Stand 2026-10-09 — Triage: zwölf Meldungen vom 2026-09-25 bis 2026-10-09
lagen ohne Nummer da.** Sie bekommen `BL-315` bis `BL-325`; der Nachtrag vom
2026-10-09 (Ablehnung durch die Schutzregeln des Modells) teilt die Nummer
seiner Hauptmeldung (`BL-316`). Zwei Meldungen aus `Feld F` trugen noch kein
Kürzel („vergibt der Maintainer") — ihre Lage ist die von `Feld F`, und so
stehen sie hier.

> **Zwei davon sind älter, als ihre Ankunft vermuten lässt.** Die Meldungen
> vom 2026-09-25 (Exit 43, `BL-315`) und vom 2026-09-30 (abgelaufene
> Anmeldung, `BL-316`) wurden im Feld geschrieben und erst am 2026-10-08 ins
> Kit committet. Die Triage vom 2026-10-03 konnte sie nicht sehen;
> `BL-315` beschreibt deshalb einen Fall, für den `BL-281` inzwischen eine
> Antwort hat — der Eintrag sagt, was sie nicht abdeckt.

**Was die Triage sortiert hat, nach Wirkung:**

- **Echtes Geld ohne Grund:** `BL-316` (eine abgelaufene Anmeldung schickt
  den Rest des Laufs über die API, und die Zeile nennt „Timeout/Limit").
- **Still falsch, ohne Signal:** `BL-319` (ein Sweep meldet einen Punkt als
  geprüft, dessen Dateien er nie gelesen hat), `BL-324` (ein Fix unter
  `TEAM_WEITERER_CODE` läuft im Normalfall der Fixphase ohne Suite),
  `BL-317` (die Notiz jeder Sitzung außer der letzten verschwindet aus dem
  Ledger), `BL-318` (der Update-Commit trägt fremde Produktänderungen).
- **Falscher Befund, der einen Menschen losschickt:** `BL-320` (ein fehlendes
  Paket gilt als roter Baum), `BL-323` (der Update-Selbsttest ist rot, ohne
  dass etwas kaputt ist), `BL-322` (`warten` direkt nach `start` sagt „zuerst
  `start`").
- **Bedienung:** `BL-321` (der Kostenabschluss verlangt bei neuer
  Plan-Benennung `--kaskade` von Hand), `BL-315` (Exit 43, den die
  Selbstprüfung selbst auflösen könnte).
- **Ein Wunsch des Owners, keine Störung:** `BL-325` — was ein Programm erst im
  Lauf zeigt, soll aus dem Log belegt werden statt am Bildschirm abgelesen.

> **Am selben Tag abgetragen, alle elf**, in drei Wellen und vier Einzelzügen
> (Begründungen im [Archiv](backlog-archiv.md)). Wo eine Meldung eine schärfere
> Auflage vorschlug, hat zuerst das Kit den Schritt übernommen — Richtung
> „Programm statt Prompt": Die Selbstprüfung wartet selbst auf den verwaisten
> Testlauf (`BL-315`), die Installer messen, was sie geändert haben (`BL-318`),
> die Freigaben gelten für beide Shell-Werkzeuge und abgelehnte Lesebefehle
> werden gezählt (`BL-319`). Beifang: Die README-Zahlen lagen seit `BL-312`
> bis `BL-314` drei Testdateien hinter der Installation, und ein bestehender
> Test (`test_bl19`) schrieb das Fehlverhalten aus `BL-317` fest.

**Stand 2026-10-04 — das erste Update eines Bestandsprojekts mit
Prüfsummenliste (`Feld F`) endete mit rotem Selbsttest, ohne Defekt im
Projekt.** Zwei Bauarten (`BL-307`): Ein Werkzeug las die Kaskaden des
umgebenden Projekts statt der Fixture, und Tests suchten neue Regeln in
Projektdateien, die das Update nicht anfasst. Eine Sandbox mit Vorgeschichte
fand 43 solche Fälle, eine frische Installation keinen. Dazu `BL-308` (der
pwsh-Installer nannte einbahnig „mitinstallierte" .sh-Dateien) und die
Beifänge `BL-309` und `BL-310`. Alle vier am selben Tag abgetragen; der Selbsttest fährt
seither eine vierte Konfiguration, das gealterte Bestandsprojekt. Aus der
Frage danach, warum das Update die gemeldeten Handgriffe nicht selbst
erledigt, wurde `BL-311`: Es trägt jetzt nach, was die Kit-Fassung seit dem
letzten Update neu hat; von Hand bleiben nur echte Konflikte.

**Stand 2026-10-03 — Triage: 28 Meldungen vom 2026-09-17 bis 2026-10-02 lagen
ohne Nummer da.** Sie bekommen `BL-269` bis `BL-292`; zwei davon sind
Nachträge zu einer anderen Meldung und teilen deren Nummer (`BL-270`,
`BL-275`), zwei weitere beschreiben dieselbe Lücke an zwei Dateien
(`BL-269`). Die Meldung vom 2026-09-22 zu `--rollen-abschluss` und zu neuen
Logs gehört zur Übergabe der bash-Maschine (`BL-266`), die im selben Zug
zusammengeführt wird: `BL-265` bis `BL-267` sind abgetragen, `BL-268`
(die Nachverlinkung von dreizehn Altmeldungen) bleibt offen.

> **Ein neues Feldkürzel: `Feld F`** — Greenfield, Windows 11, beide Bahnen
> installiert, gefahren wird pwsh; ein Spielskript-Stack mit Prüfwerkzeug in
> Python. Von dort kommen `BL-264` und `BL-283` bis `BL-292`. Die Profilzeile
> steht im [README](../README.md#herkunft).

> **Und dreizehn ältere lagen unter einer falschen Annahme.** Die Übergabe
> der bash-Maschine führte sie als „triagiert, nur nicht verlinkt" in einer
> gefrorenen Ausnahmeliste. Zugeordnet an distinktiven Fakten statt an
> Titeln: Drei waren triagiert (`BL-192`, `BL-193`, `BL-197`), eine ist die
> Erstmeldung von `BL-218` — und **neun waren nie triagiert**. Sie bekommen
> `BL-293` bis `BL-301`; die Ausnahmeliste ist leer (`BL-268`).

> **Die Warteschlange ist erneut vom Kopf her abgearbeitet worden, nicht von
> vorn.** Am 2026-09-26 wurden `BL-262` und `BL-263` gebaut, während
> 19 ältere Meldungen ohne Nummer daneben lagen — darunter zwei Nachträge, die
> dieselbe Lücke ein zweites und drittes Mal belegten (`BL-275`: der Bericht
> über ein rotes Gate stürzt seit dem 2026-09-17 bei jedem roten Lauf ab). Der
> Wächter, der das künftig am ersten Tag meldet, kommt mit der Übergabe
> (`BL-267`).

**Was die Triage sortiert hat, nach Wirkung:**

- **Still falsch, ohne Signal:** `BL-292` (vier Red-Team-Funde nur im `result`,
  der Sweep meldet „sauber"), `BL-285` (der Grundauftrag aus der
  Konfiguration erreicht die bash-Bahn nie), `BL-283` (die erste Kaskade baut
  ab Stufe 2 ohne Smoke-Test), `BL-269` (zwei Laufzeitartefakte, die der Loop
  sich selbst wegräumt bzw. an denen er sich selbst blockiert).
- **Kaputter Diagnoseausgang:** `BL-275`, `BL-276`, `BL-287`, `BL-290`.
- **Kosten, die nirgends auftauchen:** `BL-272`, `BL-279`, `BL-280`, `BL-291`.
- **Fremde Arbeit in Gefahr:** `BL-271` (Rollback auf einen Commit statt auf
  den Arbeitsbaum), `BL-274` (drei Commit-Stellen ohne Fremdfilter), `BL-270`
  (das Update meldet nicht, was es überschreibt).
- **Vordergrund-Regel, dritte und vierte Lage:** `BL-273`, `BL-281` — die
  Werkzeugfrist ist eine Obergrenze, und die Warteschleife gehört selbst in
  den Vordergrund.
- **Bedienung und Briefings:** `BL-277`, `BL-282`, `BL-284`, `BL-286`,
  `BL-288`, `BL-289`; dazu `BL-278` als angebotener neuer Entrypoint.

> **Am selben Tag in zwei Wellen abgetragen:** zuerst `BL-264` (Prio 1),
> `BL-269`, `BL-275`, `BL-285`, `BL-286`, `BL-287`, `BL-290` und der Beifang
> `BL-302`; dann `BL-272`, `BL-283`, `BL-289`, `BL-291` bis `BL-295`,
> `BL-297`, `BL-301` und der Beifang `BL-303` (Axel meldete eine Akte, die es
> nicht gab). `BL-284` ist teilweise gebaut. Aus der Triage offen sind damit
> 17 — Entwurfsfragen wie `BL-270`, `BL-271`, `BL-278` und die
> Vordergrund-Lagen `BL-273`/`BL-281` darunter.

---

**Stand 2026-08-25 — `BL-146` ist abgetragen, Version 2.13.0 ist geschnitten;
`BL-175`, `BL-176` und `BL-177` kamen am selben Tag aus dem Feld dazu und sind
als 2.13.1 geschnitten.**
`bash bash/kit-test.sh` ist auf dieser Maschine vollständig durchgelaufen:
**11 von 11 Stufen, 141 Prüfungen grün, Exit 0**, 5 h 57 min. Damit ist die
pwsh-Bahn keine Behauptung mit Testkörper mehr.

> **Der Ertrag waren die sechs Läufe, nicht der siebte.** Der Erstlauf hat
> **sechs** Einträge erzeugt (`BL-158` bis `BL-163`), und fünf davon sind auf
> einem Linux-Wirt prinzipiell unsichtbar. Vier Läufe fielen an echten Funden,
> zwei an eigenen Flüchtigkeitsfehlern beim Nachbauen. **Kein fallender Fall
> wurde grün gedreht** — in jedem Fall lag der Fehler im Werkzeug oder in der
> Erwartung, nie im Testkörper.

> **Wer den Selbsttest hier wieder fährt, prüft vorher diese zwei Dinge** — je
> zwei Minuten, sie sparen je einen 20-Minuten-Rundlauf. Zwei der sechs Läufe
> sind genau daran gestorben: eine
> Testdatei, die eine nur im Kit liegende Datei ohne Übersprung öffnet (in der
> installierten Ablage rot statt übersprungen), und eine, die eine
> Platzhalter-Marke **wörtlich** zitiert (Stufe 3 meldet sie als ungefüllt;
> `test_bl153_rueckkanal_meldung.py` löst das seit langem, indem es die Marke
> zur Laufzeit zusammensetzt). Beides kostet sonst je 20 Minuten pro Runde.

**Nachtrag 2026-08-25 — vier Funde aus dem Feld, alle am selben Tag
abgetragen** (`BL-175` bis `BL-177` und `BL-179`, Begründungen im
[Archiv](backlog-archiv.md)). Ausgelöst hat sie eine Frage, keine rote Zeile:
„Hängt der Installer?"

> **Diese vier trugen ursprünglich die Nummern `BL-164`…`BL-168`** und sind
> beim Zusammenführen mit `origin/master` umgezogen (`d05c8d7`): Dieselben
> Nummern waren auf der anderen Maschine bereits für `Feld E` vergeben und
> **gepusht**. Umgezogen ist die ungepushte Seite — dieselbe Regel, die
> `41b2ee0` am selben Tag schon einmal angewandt hat.

- **`BL-176`** — er hing nicht, er war **stumm**. Beide Installer leiteten den
  pytest-Lauf ihres Selbsttests vollständig ins Log um; auf dem Bildschirm
  stand `Selbsttest` und danach minutenlang nichts. Gemessen: 3 min 41, zu
  keinem Zeitpunkt hängengeblieben. Ein stummer Lauf ist von einem hängenden
  nicht zu unterscheiden, und die teure Antwort auf diese Frage ist der Abbruch.
- **`BL-175`** — und im Regressionslauf derselben Sitzung lag der schwerere
  Fund: **`TEAM.md` fiel durch JEDES Update.** Sie wird nur bei der
  Erstinstallation gerendert und steht auch nicht in der Liste „Unangetastet
  geblieben (Projektdaten)" — sie fiel zwischen beide Listen. In der
  einbahnigen Feldablage nannte die alte Fassung damit 15 tote `.sh`-Pfade:
  **genau der Befund, den `BL-139` abgestellt hat.** Der Fix dort setzte am
  Rendern an und erreichte deshalb kein bestehendes Projekt.

- **`BL-177`** — und der Rest davon: `CLAUDE.md` lässt sich **nicht**
  nachziehen, sie trägt Projektarbeit. Ein Projekt, das vor `BL-139` einzog,
  behält seinen kaputten Regeltext, und nichts sagt das. Beide Installer melden
  ihn jetzt beim Update — mit der Zuordnung, aber ohne ihn anzufassen.
- **`BL-179`** — und beim Aufräumen fiel auf, dass die **Selbsttests selbst**
  noch stumm liefen: `kit-test.ps1` 14 Minuten, `kit-test.sh` zweimal in
  Stufe 8 (der schwersten, ~55 min). `BL-176` hatte nur die Installer
  getroffen. Jetzt prüft ein Wächter die Gattung statt der Stellen.
- **`BL-178`** (offen, beim Bauen von `BL-177` gefunden) — `install.ps1` hat
  den Block „Bitte von Hand abgleichen" **gar nicht**, den `install.sh` seit
  langem fährt. Die pwsh-Bahn sagt einem Projekt also nie, dass ihm Regeln aus
  einer neueren Kit-Fassung fehlen. Auf Windows ist die einbahnige pwsh-Ablage
  der Normalfall.

> **Die Lehre ist die von `BL-139`, eine Ebene höher:** Ein Fix an einer
> Vorlage repariert die nächste Installation. Er repariert **keine** Datei, die
> das Update nicht anfasst — und welche das sind, stand nirgends geschrieben.
> `TEAM.md` war in keiner der beiden Listen, weder bei den aktualisierten noch
> bei den geschonten. Beide Installer nennen jetzt in ihrer Hilfe ausdrücklich
> beide Seiten.

**Was noch offen ist: 16 Einträge**, und sie zerfallen in zwei Gruppen.

- **Fünf Bauvorhaben am Kit selbst:** `BL-145` (`kit-test.ps1` auf Deckung
  bringen — 6 von 11 Stufen), `BL-117` (Prompt-Gleichstand am LAUF), `BL-144`
  (die Ausführungsrichtlinie aus dem Feld), `BL-178` (der Abgleich-Block fehlt
  der pwsh-Bahn) und `BL-180` (der README-Zahlenwächter kann Kit- und
  Feldzahlen nicht unterscheiden).
- **Elf Meldungen aus `Feld E`** (`BL-164`…`BL-174`), dem ersten Zielprojekt im
  echten Betrieb — Triage der ersten Betriebs-Meldungen, über `origin/master`
  hereingekommen.

Keiner davon ist ein Rest dieser Version; es sind sämtlich eigene Vorhaben.

---

**Stand 2026-08-24 — die erste Kit-Sitzung auf der Windows-Maschine.** Zwei der
fünf offenen Einträge sind abgetragen, beide vollständig in
[`backlog-archiv.md`](backlog-archiv.md) begründet:

- **`BL-156`** — `install.ps1` beantwortet `-Hilfe`/`-Help`/`-h` mit seinem
  Dateikopf, und der Kopf erklärt endlich `-NurBash`, `-NurPwsh` und
  `-BeideBahnen`. Die Frage, die der Eintrag ausdrücklich hierher verwiesen
  hatte, ist **gemessen** beantwortet: `Get-Help` findet den `<# … #>`-Block
  nicht, solange die `# Bahn:`-Kopfzeile davorsteht. Also derselbe Weg wie in
  bash — die Hilfe liest die eigene Datei.
- **`BL-155`** — die Wurzel-Code-Prüfung aus `BL-52` gibt es jetzt auch auf der
  pwsh-Bahn, mit derselben **Messung** statt einer zweiten Liste (`BL-154`).

> **Die Reihenfolge ist bewusst gegen den Vorschlag von unten gedreht worden.**
> Dort stand `BL-146` (ein Lauf) vor `BL-155`/`BL-156` (Bau), weil der Lauf
> billiger ist. Auf dieser Maschine wäre das der teurere Weg gewesen: Beide
> Bauten fassen `install.ps1` an, und `kit-test.sh` ruft in seinen elf
> Schritten elf Mal einen Installer auf. Ein Lauf **vor** dem Bau hätte den
> geänderten Code gar nicht gesehen und hätte danach ohnehin wiederholt werden
> müssen. Gebaut wurde deshalb zuerst; `BL-146` fährt jetzt über **beides**.

**Der dritte Lauf** (6 h 09 min, 137 Prüfungen grün) erreichte erstmals
**Stufe 11** — die Stufe, auf der laut ihrem eigenen Kommentar „die ganze
pwsh-Bahn ruht" und die auf dieser Maschine nie gefahren worden war. Sie brachte
zwei weitere Einträge, beide im Archiv begründet:

- **`BL-161`** — `$KIT` wanderte roh in ein `pwsh -Command`. PowerShell las den
  POSIX-Pfad als Windows-Pfad und meldete „Cannot find path". Die Folge war
  nicht nur eine rote Zeile: Die Syntaxprüfung sah **null** `.ps1`-Dateien
  statt achtzehn — sie war wirkungslos, nicht bloß rot.
- **`BL-162`** — der Gleichstands-Prüfer **starb an seinem eigenen Befund**.
  `diff` endet mit 1, wenn es Unterschiede gibt; unter `set -euo pipefail` riss
  das den Lauf weg, still und ohne Meldung. Auf Linux nie aufgefallen, weil die
  Bäume dort immer gleich waren. Ein Prüfer, der nur überlebt, solange er nichts
  findet, ist keiner.
- **`BL-163`** — und darunter lag der Befund, den `BL-162` verdeckt hatte: Die
  beiden Installer setzten in **dieselbe Marke verschiedene Werte** ein
  (`TEAM_KIT_PFAD` mit Schräg- bzw. Rückstrichen). Keine der Formen ist kaputt
  — nachgemessen in bash, Python und PowerShell —, aber Stufe 11 stand damit
  auf Windows dauerhaft rot, und der harmlose Unterschied hätte den schädlichen
  verdeckt.

> **`BL-163` ist der erste gemessene Fall der Gattung, die `BL-117` benennt.**
> Dort steht wörtlich: „Setzen die beiden Bahnen in denselben Platzhalter
> **verschiedene Werte** ein … sind die Prompts verschieden und der Test bleibt
> grün." Hier traf es `team.config.*` statt eines Rollen-Prompts — dieselbe
> Mechanik, anderer Adressat. **`BL-117` ist damit belegt, nicht geschlossen.**

**Der zweite Lauf** (5 h 31 min, 118 Prüfungen grün) fiel in **Stufe 10** mit
vier roten Prüfungen. Sie hatten genau **zwei** Ursachen, beide Windows, beide
im Archiv begründet:

- **`BL-159`** — `kit-einrichten.sh` fällte ein POSIX-Urteil über einen
  Windows-Wirt: drei Fehler, „die Maschine ist noch nicht bereit", Abhilfe
  `sudo apt install util-linux`. Die Befunde stimmen, der Schweregrad nicht —
  nativ unter Windows ist die pwsh-Bahn zuständig. Jetzt Warnungen, die **mehr**
  erklären als die Fehler vorher.
- **`BL-160`** — `--verknuepfen` meldete „✓ Verknüpft: … → …" und legte eine
  **Kopie** an: Unter MSYS erzeugt `ln -s` ohne Symlink-Recht keine
  Verknüpfung. Ausgerechnet die Reparatur erzeugte damit die veraltete
  Launcher-Kopie, gegen die sie gebaut ist. Dieselbe Wurzel machte die
  Symlink-Prüfung der Stufe 10 **grün aus dem falschen Grund**.

> **Genau das ist der Ertrag von `BL-146`.** Der Eintrag sagt: „ein fallender
> Fall ist das **erwartete** Ergebnis eines Erstlaufs" — und: „Was dabei nicht
> passieren darf: einen fallenden Fall ‚anpassen', bis er grün ist." Keiner der
> vier wurde angepasst. Zwei waren echte Defekte im Werkzeug, einer eine
> Erwartung, die nur auf POSIX gilt, einer eine Zählprüfung, die „geprüft?" mit
> „bestanden?" verwechselte.

**Dazu ein Eintrag, der schon beim Bauen auffiel und im selben Zug behoben
wurde** — `BL-158`, ebenfalls im Archiv begründet: Die beiden Kit-eigenen
Prüfer (`geteilt/kit-readme-pruefen.py`, `geteilt/kit-regelinventar.py`)
starben unter Windows auf ihrer **Erfolgs**-Spur, weil ihre Häkchen-Meldung
unter cp1252 nicht durch stdout passt. `kit-test.sh` hätte das in Schritt 3 als
„Das README steht gegen die frische Installation" gemeldet — ein inhaltlicher
Befund, den es gar nicht gibt. Der Fix ist die UTF-8-Zeile, die
`team/tools/*.py` seit `BL-133` trägt; der Wächter von damals prüft die
**Gattung**, kannte aber nur eine von zweien.

**Was gefunden wurde, weil gebaut wurde.** `install.ps1` hätte den eigenen
Zustand des Teams als „ungeprüften Projektcode" gemeldet: Unter Windows trägt
eine Punktdatei **kein** Hidden-Attribut, `Get-ChildItem` liefert
`.ralph-state`, `.budget-ledger`, `.gitignore` und `.gitattributes` also ganz
normal mit — in `install.sh` fallen sie nebenbei durch das Glob. Der erste Lauf
hat es sofort gezeigt. Das ist der Fehlermodus, den `BL-154` gerade abgeschafft
hatte (eine Warnung in jedem grünen Projekt erzieht zum Wegsehen), und er wäre
beim bloßen Lesen der bash-Fassung unsichtbar geblieben.

---

**Stand 2026-08-23 — was davor passiert ist.** Eine Kit-Sitzung auf der
Linux-Maschine hat vier Dinge gebaut; die drei mit `BL-`Nummer sind
vollständig in [`backlog-archiv.md`](backlog-archiv.md) begründet:

- **`BL-153`** — der Rückkanal Feld → Kit ist ein **Werkzeug** statt einer
  Konvention: `kit-melden.sh`/`.ps1`/`.cmd`, `team/tools/kit_meldung.py`,
  `TEAM_KIT_PFAD` in beiden Konfigurationen, dazu `CONTRIBUTING.md`,
  `.github/PULL_REQUEST_TEMPLATE.md` und `plans/meldungen/`.
- **`BL-154`** — zwei Abschriften durch Messungen ersetzt: die
  Entrypoint-Ausnahmeliste in `install.sh` und die Entrypoint-Zahlen in
  `kit-test.sh`.
- **`--hilfe` für `install.sh`** (ohne eigene `BL-`Nummer, im CHANGELOG unter
  `[Unreleased]` begründet). Der Installer kann seine Optionen jetzt selbst
  ausgeben, und der Hilfetext **ist** der Dateikopf statt einer zweiten Fassung
  daneben — dieselbe Erwägung wie bei `BL-154`: eine Abschrift läuft
  auseinander. Der Kopf trägt dabei erstmals die **vollständige** Liste;
  `--nur-bash`, `--nur-pwsh` und `--beide-bahnen` standen bisher nur in der
  `Aufruf:`-Zeile und wurden nirgends erklärt.
- **`BL-157`** — beim Fahren des Gates danach gefunden: `kit-test.sh` starb auf
  einer Maschine **ohne** globale Git-Identität mit Exit 128, vor der ersten
  Prüfung. Drei seiner sechs Wegwerf-Repos setzten keine lokale Identität,
  obwohl der Kommentar in Schritt 1 genau das verlangte. Ersetzt durch
  Mechanik (`wegwerf_repo`) plus Wächter — eine Konvention, die nur dasteht,
  wird an der Hälfte der Stellen nicht befolgt.

**Dazu vier Funde aus `Feld E`** (`BL-169`…`BL-172`), dem ersten Zielprojekt
**ohne pytest** — Dart/Flutter mit SQLite. Alle vier stammen aus dem Aushärten
der **ersten** Kaskade, also aus dem Zeitfenster, das ein laufendes Projekt
nicht mehr hat, und alle vier haben dieselbe Bauart: **eine Annahme des Kits,
die stillschweigend Python heißt.** `BL-169` (Ordner-Defaults und
Reproducer-Namensmuster gegen paketgebundene Testsuche) ist der Kern; `BL-171`
(die Kit-Selbsttests verdrahten `.py` und `strict=True`) ist seine Spiegelseite
in der eigenen Suite. `BL-170` ist die vierte Einsetzstelle von
`{{SMOKE_TEST}}`, die der Abtrag von `BL-149` nicht mitgezählt hat — ein
Rollen-Briefing, das kein Mensch gegenliest. `BL-172` ist unabhängig davon: Der
Kaskaden-Fokus verdrängt den projektspezifischen Grundauftrag, statt ihn zu
ergänzen.

> **Was diese vier gemeinsam nahelegen:** Das Kit ist in der **Konfiguration**
> stackneutral und in seinen **Beispielen, Vorgabewerten und Selbsttests** nicht.
> Solange jedes Zielprojekt pytest fuhr, konnte das nicht auffallen — die
> Vorgaben waren dort schlicht richtig. `BL-169` und `BL-171` teilen sich
> deshalb einen Fix: das Namensmuster des Reproducers gehört neben
> `TEAM_TEST_ORDNER` in die Konfiguration, und die Selbsttests lesen es von
> dort, statt es zu wissen.

> **Nachtrag 2026-08-26 — der geteilte Fix war gar nicht nötig, und das ist
> die eigentliche Lehre.** `BL-171` ist abgetragen, **ohne** auf das
> Namensmuster in der Konfiguration zu warten: Die Selbsttests brauchten die
> Endung nie, sie brauchten den **Ordner** — und der steht seit jeher in
> `TEAM_TEST_ORDNER`. Eine Annahme, die niemand braucht, wird nicht
> konfigurierbar gemacht, sondern gestrichen. `BL-169` bleibt davon unberührt
> offen: Dort geht es um die ausgelieferten **Vorgabewerte**, und die sind
> eine echte Entscheidung, keine überflüssige Zusicherung.

**Was das für die Windows-Maschine bedeutet:** Die bash-Bahn ist gefahren
(`kit-test.sh` vollständig grün), die **pwsh-Bahn von `BL-153` ist geschrieben
und nie gelaufen** — sie hängt als Punkt (6) an `BL-146`. `BL-155` und `BL-156`
waren neu und eine andere Klasse: dort fehlte die pwsh-Hälfte ganz. **Beide
sind am 2026-08-24 abgetragen** (siehe oben); offen bleiben `BL-146`, `BL-145`
und `BL-117`.

> **Wenn `BL-146` dort grün ist, ist der Release-Schnitt fällig.** Alles seit
> 2.12.0 liegt im CHANGELOG unter `[Unreleased]`; erst der Windows-Lauf macht
> aus der pwsh-Hälfte eine Zusicherung. Zum Schnitt gehören:
> `## [2.13.0]`-Überschrift im CHANGELOG, das Versions-Badge im README und die
> „Stand: Version …"-Zeile darunter. **Vorher nicht** — eine Version, deren
> zweite Bahn ungeprüft ist, behauptet mehr, als sie hält.

---

**Abtrag 2026-08-21 (Kit-Sitzung nach dem Windows-Pull), abgeschlossen.** Der
Pull selbst hat einen eigenen Fund mitgebracht (`BL-144`: Der Selbsttest der
bash-Bahn war seit `BL-136` rot, weil dessen Erfolgsmeldung einen zweiten
Absender bekam — nachgewiesen war der Fix nur gegen `kit-test.ps1`, das diesen
Schritt gar nicht fährt). Abgetragen in dieser Reihenfolge, die der **Wirkung**
folgt und nicht der Nummer — zuerst, was den dokumentierten Weg blockiert, dann
was falsch bucht, dann was falsch anleitet:

`BL-144` · `BL-142` · `BL-143` · `BL-129` · `BL-140` · `BL-139` · `BL-141` ·
`BL-120`.

**Damit sind alle fünf Feldmeldungen des Tages abgetragen**, dazu die drei
älteren, die es sein konnten.

> ### ⇢ Was auf der Windows-Maschine ansteht
>
> **Alle fünf offenen Einträge gehören dorthin**, und zwar in dieser Reihenfolge —
> vom billigsten zum teuersten. **Nachtrag 2026-08-24:** `BL-155` und `BL-156`
> sind abgetragen; die Reihenfolge wurde dabei gedreht (Bau vor Lauf, Begründung
> ganz oben). Es bleiben `BL-146`, `BL-145` und `BL-117`.
>
> | | Was | Aufwand |
> |---|---|---|
> | `BL-146` | **Einmal `bash bash/kit-test.sh` fahren.** Vier Testfälle und drei Code-Stellen der pwsh-Bahn sind geschrieben und nie ausgeführt — seit `BL-147` dazu die Bahn-Erkennung des Update-Pfads (`Get-KitBahnDateien`, `Test-BahnLiegtDa`, `-BeideBahnen`), seit `BL-150` das neue `team_plankopf_wert` in `lib.psm1` samt zwölf Testfällen und der fett gesetzte Trockenlauf-Plankopf in `kit-test.ps1`, **seit `BL-153` die gesamte pwsh-Hälfte des Rückkanals** (`kit-melden.ps1`/`.cmd`, `{{KIT_PFAD}}` in `Setze-Werte`, die neue Zeile in `team.config.ps1`). Kein Bau, nur Ausführung — und ein fallender Fall ist das **erwartete** Ergebnis eines Erstlaufs | ein Lauf |
> | `BL-155` | **`install.ps1` kennt die Wurzel-Code-Prüfung aus `BL-52` gar nicht.** Kein Erstlauf-Punkt, sondern eine fehlende Hälfte — Bau. Aufgefallen bei `BL-154`, wo die bash-Fassung repariert wurde | ~~Bau, klein~~ **abgetragen 2026-08-24** |
> | `BL-156` | **`install.ps1` hat kein Gegenstück zu `--hilfe`** — und sein Kopf nennt die drei Bahn-Schalter gar nicht. Wie `BL-155` eine fehlende, keine ungeprüfte Hälfte | ~~Bau, klein~~ **abgetragen 2026-08-24** |
> | `BL-145` | **`kit-test.ps1` auf Deckung bringen.** Er fährt 6 von 11 Schritten und 15 von 127 Prüfungen — das ist der strukturelle Grund, warum `BL-136` als „grün" galt, während die bash-Bahn rot war | Bau, gestaffelt |
> | `BL-117` | **Prompt-Gleichstand am LAUF statt am Quelltext.** Braucht beide Shells auf **einer** Maschine | Bau |
>
> **Warum sie hier liegen bleiben mussten:** Auf der Entwicklungsmaschine liegt
> kein PowerShell 7. `BL-117` warnt selbst davor, ihn ohne eine zu schreiben —
> „ein blind geschriebener Test, dessen erste Ausführung auf einer fremden
> Maschine stattfindet, wird dort *angepasst* statt gelesen". Das ist die Lehre
> aus `BL-113`, und sie hat dieses Repo bereits einmal Geld gekostet. Dieselbe
> Lehre gilt für `BL-145` und für das Lesen von `BL-146`.
>
> **Die Regel, die bis dahin gilt:** Ein Fix an gemeinsamem Code ist erst
> nachgewiesen, wenn **`kit-test.sh`** gelaufen ist — nicht, wenn `kit-test.ps1`
> grün meldet. Genau diese Verwechslung war `BL-144`.

**Was der Abtrag über die Einträge hinaus gefunden hat** — jeder dieser Punkte
ist erst beim Bauen aufgefallen, nicht beim Lesen:

| Fund | Wo |
|---|---|
| `--architekt-abschluss` warf **alle** Zusatzschalter weg, auf beiden Bahnen — derselbe Fehler wie `BL-26`, nur nie nachgezogen. Ein `--auth`, das der Alias erbt, aber der Wrapper wegwirft, wäre ein Fix, der sich nur im Unit-Test beweist | `BL-143` |
| Ein grüner Test schrieb die Fehlbuchung **fest** (`auth == "api"`) und war Teil des Grundes, warum sie niemandem auffiel | `BL-143` |
| Der `BL-130`-Wächter suchte zeilenweise und schlug an einem **korrekten** Aufruf Fehlalarm — ein Wächter mit Fehlalarmen wird abgeschaltet | `BL-143` |
| `BL-129` war zur Hälfte schon von `BL-130`/`BL-133` miterledigt; die 109 roten Tests waren null. Was **wirklich** fehlte, war die Zusicherung — und der Satz „bewusst nicht geprüft" war still zur Falschaussage geworden | `BL-129` |
| Der Fix zu `BL-140` ist **nicht** mechanisch: Zwei Stellen hätte ein Such-und-Ersetze kaputtgemacht, und daraus folgt eine Regel mit **drei** Sorten statt zwei | `BL-140` |
| Die Spiegelseite von `BL-139` in der `--nur-bash`-Richtung — vom Feld nie gemeldet, weil dort nur pwsh läuft | `BL-139` |

Und zweimal hat eine neue Zusicherung **sich selbst** gefangen, bevor sie etwas
anderes fangen konnte: Der `BL-142`-Riegel hätte eine von drei Stellen gesehen
(zwei standen hinter einem Semikolon), und die `BL-140`-Notationstabelle fiel
durch die eigene Prüfung, weil sie eine echte Nummer als Beispiel nannte.

**Stand 2026-08-21: fünf Meldungen aus dem Feld dazu** (`BL-139` bis `BL-143`),
alle aus `Feld B` — einer frischen, mit `--nur-pwsh` installierten
Ablage, die an diesem Tag ihre **allererste** Kaskade geplant, gebaut und
abgeschlossen hat. `BL-139`/`BL-140` fielen beim **Anlegen** auf, `BL-141` bis
`BL-143` im **Closeout**.

Der Tag zerfällt in zwei Gruppen. **Die Vorlagen** (`BL-139`, `BL-140`, in
`bootstrap/`) schicken die Rollen an Dateien und Nummern, die es so nicht gibt —
still, ohne Meldung. **Beide sind abgetragen**: die Nummern stimmen wieder,
und die Pfade nennen die Bahn, in der sie stehen. **Die Kostenkette** (`BL-141`–`BL-143`, in
`geteilt/tools/kosten.py` und `team-status.ps1`) ist der eigentliche Fund des
Tages: Der erste echte Kostenabschluss eines Projekts hat sie alle drei
aufgedeckt, und keiner davon war vorher zu sehen, weil sie erst beim
**vollständigen** Durchlauf zuschlagen — `BL-142` brach genau bei dem Aufruf
ab, den die Doku vorgibt (abgetragen), `BL-143` buchte Abo-Kosten in die
API-Spalte (abgetragen), und
`BL-141` lieferte die Zahl, die dort landet, als Zeilen-Churn-Proxy statt als
Messung. Wer eine Kaskade zu Ende führte, traf alle drei nacheinander — **alle
drei sind abgetragen**, und die Messung liegt jetzt als Werkzeug im Kit
(`kosten.py sitzung-messen`).

`BL-139` war der inhaltliche Zwilling von `BL-129` (beide abgetragen) — dort
fiel die einbahnige Ablage im Testharnisch auf, hier im Regeltext, den jede
Rolle in jedem Aufruf im Systemprompt hat.

**Stand 2026-08-20: drei offene Einträge** (`BL-117`, `BL-120`, `BL-129` — die
letzten beiden am 2026-08-21 abgetragen; `BL-117` bleibt und kann hier nicht
fallen, siehe unten).
`BL-120` war am selben Tag beim Doku-Durchgang dazugekommen und hatte mit dem
Rest dieses Tages nichts zu tun: ein Gerüst, das erst eine Frage trug. Die drei
dort benannten Kandidaten sind geschrieben; das Gerüst darüber hinaus bleibt
bewusst leer.
`BL-121` (Ordneranlage im Interview), `BL-122` (Exit-Code als Ausnahme),
`BL-123` (blanker `pwsh`-Aufruf), `BL-124` (pytest nicht gefunden) und
`BL-125` (`kosten.py` unter Windows nicht ladbar) und `BL-126` (ein
einbahnig pwsh installiertes Projekt war nicht aktualisierbar) sind am
selben Tag entstanden und **noch am selben Tag abgetragen** worden — alle
sechs aus dem Feld, von derselben echten Windows-Maschine. `BL-127` und
`BL-128` sind beim **Trockenlauf zu `BL-126`** herausgefallen: nicht durch
Lesen, sondern durch einen Lauf mit einem Schalter, den sonst niemand
benutzt. `BL-129` ist der Rest desselben Laufs und bleibt offen. An diesem Tag sind
`BL-111`, `BL-112`, `BL-114`, `BL-115`, `BL-116`, `BL-118` und `BL-119`
abgetragen worden. `BL-117` bleibt und ist beim Abtragen von `BL-112` als
ausgewiesener Rest entstanden — die Hälfte der Zusicherung, die sich nur auf
einer Maschine mit PowerShell 7 beweisen lässt. Alle Begründungen stehen im
Archiv.

> **Der Rest, den dieser Tag hinterlässt, ist derselbe wie `BL-117`:** Die
> pwsh-Bahn hat mit `BL-118` einen strukturellen Umbau und mit `BL-119` einen
> neuen Schalter bekommen, und beides ist auf dieser Maschine nur **statisch
> gelesen**, nicht gefahren. `kit-test.sh` Stufe 11 (Gleichstand der
> Installer) braucht PowerShell 7 und wird hier übersprungen.

> **Faellig auf der bash-Maschine, 2026-08-27 — und der einzige Punkt, der
> NICHT in der Tabelle steht. Am 2026-08-28 abgetragen, bis auf den Rest, der
> PowerShell 7 braucht.** `BL-190` war abgetragen und der Fix bewiesen, aber auf
> einer Maschine **ohne** `flock` — also genau dort, wo der Fund entstand. Was
> dort nicht laufen konnte, ist die **Gegenrichtung**: Wo `flock` da ist, muss es
> weiter genommen werden. Der Fall dazu
> (`test_bl190_sperre_ohne_flock.py::test_team_lock_mit_flock_nimmt_weiter_flock`)
> ist auf einem Linux-Wirt **mit** `flock` jetzt **gruen gefahren** statt
> uebersprungen. Dazu stand ein vollstaendiger `bash bash/kit-test.sh` aus, seit
> dem 2026-08-24 nicht mehr gefahren; er ist jetzt durch — **11 von 11 Stufen,
> 134 Pruefungen gruen, Exit 0**, 4 min 02.
>
> **Der Ertrag war nicht der gruene Lauf, sondern die zwei Abbrueche davor.** Der
> Selbsttest kam zweimal nicht bis Stufe 3, und beide Male an einer Zahl, die am
> Vortag auf der pwsh-Bahn gruen gemeldet worden war: die Dateizahl (README 169,
> Installation **175**) und die Testfallzahl (README 1054, Installation **1053**,
> an vier Stellen). Daraus ist `BL-208` geworden. **Was weiter aussteht**, und nur
> das: die zwei Uebersprünge dieses Laufs, beide mit benanntem Grund — die
> Wurzel-Code-Pruefung der pwsh-Bahn (`BL-155`) und der Gleichstand der beiden
> Installer (Stufe 11), samt der Gegenprobe, die `BL-178` ausdruecklich einer
> bash-Sitzung hinterlassen hat (*beide Installer gegen dieselbe Installation,
> dieselbe gemeldete DATEI*). **Dazu gekommen ist der end-zu-end-Beleg von
> `BL-208`** — dass `kit-test.ps1` die Dateizahl WIRKLICH rot meldet, nicht nur
> laut Quelltext. Alle vier brauchen PowerShell 7 auf demselben Wirt; auf
> dieser Maschine ist `pwsh` nicht installiert. **Ein Lauf traegt sie alle ab:**
> `bash bash/kit-test.sh` auf einer Windows-Maschine, danach
> `pwsh -File pwsh/kit-test.ps1`. Steht hier und nicht im
> Archiv, weil das Archiv **nachgeschlagen** wird und nicht gelesen: Ein Rest, den
> nur der Eintrag kennt, den niemand mehr oeffnet, ist keiner.

**Stand 2026-08-28, zweiter Teil — die vier pwsh-seitigen Einträge sind
abgetragen.** `BL-199`, `BL-198`, `BL-196` (Teile 1+2) und `BL-200`. Drei davon
waren derselbe Rest: **`kit-test.ps1` sicherte weniger zu als `kit-test.sh`,
und das stand nirgends** — die Gattung von `BL-145`. Die pwsh-Bahn prüft jetzt
das README nach (neuer Schritt 5/9, vier Gegenproben) und räumt ihre
Abgleichsablagen weg.

> **`BL-199` ist der Eintrag, dessen erste Frage keine technische war** — soll
> „eine Pipeline zur Zeit" bahnübergreifend gelten? Beantwortet ist sie mit
> einer **Messung** statt mit einer Meinung: `/proc/<pid>/winpid` liegt unter
> Git for Windows vor, und PowerShell findet den bash-Prozess darüber
> (Hin- und Rückweg nachgemessen). Damit war Variante (a) des Eintrags
> gangbar, und Variante (b) — die `FileShare::None` gekostet hätte — nicht
> nötig. Die Grenzen stehen in `doku/anhang-a.md`: Unter Linux hält
> bahnübergreifend keine der beiden Proben.

> **Zwei Wächter haben beim ersten Lauf sofort Befunde geliefert**, und beide
> sind der Beleg für ihren Eintrag: Der README-Wächter fand **drei** veraltete
> `BL-1`…`BL-N`-Spannen (199/153/146 statt 207), und der Schlüsselmengen-Test
> fand die zwei Stellen, an denen die Konfigurations-Vorlagen auseinanderlaufen
> — beide begründet, beide jetzt namentlich mit Grund festgehalten.

**Stand 2026-08-28 — die beiden Meldungen dieses Tages sind abgetragen.**
`BL-206` (Befund 1) und `BL-207` (beide Richtungen) sind gebaut, auf **beiden
Bahnen**, mit je einem Regressionstest, der die Gegenrichtung mitfaehrt — bei
`BL-206` „der Sweep committet seinen eigenen Reproducer WEITER", bei `BL-207`
„ein wirklich roter Baum bleibt rot und ein gruener wird weiter quittiert".
Ohne die zweite Richtung wird ein Fix dieser Gattung gruen, indem die geprüfte
Stelle aufhoert zu arbeiten. Beide Gegenproben sind gegen den alten Stand
gefahren: `BL-206` sechs fallende Faelle, `BL-207` acht.

> **Was von diesen beiden bewusst offen bleibt** — es steht in der Tabelle und
> nicht nur hier: **Befund 2 von `BL-206`** (ein Commit waehrend des Laufs
> ueberlebt den Rollback nicht) ist eine Entwurfsfrage; bis sie entschieden
> ist, traegt `bootstrap/TEAM.md` die Handregel. Und **`BL-201`** ist durch
> `BL-207` nur zur Haelfte mit abgetragen: Frank kennt die Auflage jetzt,
> `harry`/`marv`/`axel` nennen sie in ihren Briefings weiterhin nicht.

> **Der Beleg dieses Tages ist die Kit-Suite, nicht `kit-test.sh`.** Gefahren
> ist `python -m pytest geteilt/tests` auf der Windows-Maschine; der
> vollstaendige `bash bash/kit-test.sh` steht weiter aus (siehe den Absatz
> darueber). Zwei Faelle von `BL-207` **uebersprangen** dabei auf der
> bash-Bahn mit benanntem Grund: Die MSYS-`ps` von Git for Windows kennt kein
> `-o` und zeigt keine Kommandozeilen — auf dieser Bahn dieses Wirts ist ein
> Parallellauf nicht feststellbar. Auf der pwsh-Bahn desselben Wirts laufen
> sie, und unter Linux laeuft die bash-Bahn.

**Stand 2026-08-28, dritter Teil — der ausstehende bash-Lauf ist nachgeholt,
und er hat sich sofort bezahlt gemacht.** `bash bash/kit-test.sh` ist auf einem
Linux-Wirt vollstaendig durchgelaufen: **11 von 11 Stufen, 134 Pruefungen
gruen, Exit 0**, 4 min 02. Zwei Uebersprünge, beide mit benanntem Grund und
beide `pwsh`-abhaengig (Wurzel-Code-Pruefung der pwsh-Bahn, Gleichstand der
Installer). Dazu ist die `flock`-Gegenrichtung aus `BL-190` erstmals **gefahren**
statt uebersprungen.

> **Der Ertrag waren die zwei Abbrueche, nicht der dritte Lauf** — dieselbe
> Lehre wie am 2026-08-25, eine Ebene weiter. Der Selbsttest kam zweimal nicht
> bis Stufe 3, und beide Male an einer Zahl, die am Vortag auf der **anderen
> Bahn** gruen gemeldet worden war. Das ist kein Zufall und keine
> Unaufmerksamkeit: `kit-test.ps1` prueft von den drei Zahlen-Gattungen nur
> zwei, und die Zahl der Testfaelle zaehlt in der Kit-Ablage anders als in einer
> Installation. Beides steht als `BL-208` in der Tabelle. **Die Gattung ist die
> von `BL-145`** — gruen bedeutet auf den beiden Bahnen verschieden viel —, und
> sie ist damit an einer Stelle wieder aufgetaucht, die `BL-198` am Vortag
> ausdruecklich geschlossen hatte.

**Stand 2026-08-28, vierter Teil — sechs Eintraege abgetragen, alle auf beiden
Bahnen und jeder mit gefahrener Gegenprobe.** `BL-197`, `BL-201`, `BL-205`,
`BL-208`, `BL-169` und `BL-202` (samt `BL-209`, das beim Bauen des letzten
herausfiel). Damit stehen noch **vier** offen, und sie zerfallen in
zwei Gruppen, die verschieden behandelt gehoeren.

> **Der Ertrag von `BL-202` war nicht die Umbenennung, sondern ihre Praemisse.**
> Der Eintrag sagt *„Keine Mechanik haengt am Praefix"* — sie sitzt an SECHS
> Stellen ueber beide Bahnen, und in allen sechs ist „nichts gefunden" ein
> GUELTIGER Wert. Die vorgeschlagene Umbenennung haette die Ableitungen also
> nicht kaputt gemacht, sondern **stumm gestellt**: leerer Ledger-Notiztext,
> „noch keine Aussage moeglich" bei der Altlast-Kennzahl, `None` bei
> `kaskade_beginn` — und damit `BL-45` und `BL-27` ohne Stimme. Daneben fiel
> `BL-209` heraus, das **schon heute** trifft: derselbe Aufruf hatte auch den
> ORDNER verdrahtet, obwohl das Interview ihn abfragt. Wer einen Eintrag
> abtraegt, prueft seine Begruendung mit — sie ist eine Beobachtung, kein
> Befund.

- **Drei warten auf eine ENTSCHEIDUNG, nicht auf Arbeit.** `BL-206` (Befund 2)
  ist eine Entwurfsfrage zum Rollback-Schnappschuss; `BL-194` sagt selbst
  *„Erst entscheiden, welche der beiden Bauformen gefahren wird, dann bauen"*;
  und `BL-193` Weg (2) kostet eine **Formataenderung am Ledger** — der Eintrag
  legt fest, dass darueber erst nach `BL-197` Teil (1) zu befinden ist, und
  genau das ist jetzt der Fall. Teil (1) holt einen guten Teil seines Nutzens,
  **ohne** das Format anzufassen; ob der Lueckenfinder den Preis noch wert ist,
  ist damit eine offene Frage an den Owner und keine offene Arbeit.
- **Zwei sind Arbeit.** `BL-202` ist reine Semantik ohne Fehlverhalten und
  traegt seine niedrige Prioritaet selbst. `BL-204` ist der teurere: Phase 4 aus
  der Vollautomatik in die Bibliothek zu ziehen ist ein Umbau am **Geld
  ausgebenden** Pfad — die Schleife ruft Frank und Axel. Ein solcher Umbau,
  nur statisch belegt, ist genau die Gattung, bei der dieses Kit sonst einen
  Menschen im Lauf haben will; er gehoert an eine Sitzung, in der ein echter
  Lauf danebengefahren werden kann.

**Stand 2026-09-03 — acht liegengebliebene Meldungen aus `Feld E` eingereiht
(`BL-215`…`BL-222`).** Sie lagen seit dem 2026-08-29 als Dateien unter
`plans/meldungen/`, ohne je eine Nummer bekommen zu haben: Der Rückkanal hat
sie abgelegt, die Triage ist zwischen zwei Fix-Sitzungen durchgefallen. Sechs
davon sind älter als `BL-210`, das am 2026-08-31 eingereiht wurde — die
Warteschlange wurde also nicht von vorn abgearbeitet, sondern vom Kopf.

> **Das ist derselbe Ausgang, den `BL-210` beschreibt, eine Ebene höher:** Was
> nicht an einer Mechanik hängt, wird übergangen. Eine Meldung wird per
> `kit-melden ablegen` committet, die `BL-n`-Zeile schreibt ein Mensch von
> Hand, und nichts vergleicht die beiden Mengen. **Ein Wächter, der
> `plans/meldungen/*.md` gegen die in `backlog.md`/`backlog-archiv.md`
> verlinkten Dateinamen hält, hätte alle acht am ersten Tag genannt** — er
> gehört auf dieselbe Liste wie der README-Zahlenwächter (`BL-198`).

- **Zwei bilden ein Paar und gehören zusammen gebaut** — `BL-220` und `BL-221`,
  beide `--rollen-abschluss`, beide eine Fehlzuordnung im Kaskadenfeld, beide
  still und beide erst beim Closeout sichtbar.
- **`BL-218` ist der Zwilling von `BL-213`** aus dem anderen Feld: dieselbe
  Stelle, derselbe Irrtum („ein einzelner erklärbarer Ausreißer wird zur
  Aussage über die TABELLE"), und `BL-211` verweist schon darauf. Die drei
  gehören zusammen entschieden, nicht nacheinander.
- **`BL-222` ist die billigste und die mit dem schlechtesten Verhältnis von
  Aufwand zu Schaden** — zwei Zweige in einem Dispatcher gegen ein falsches
  Erfolgssignal auf jedem Buchungsverb.
- **`BL-219` ist keine Arbeit, sondern eine Entscheidung** und als einziger
  Eintrag eine Idee statt eines Fehlers. Sein Fund — der Kaskadenplan ist das
  einzige Artefakt ohne prüfende Gegenrolle — steht unabhängig von der
  Rollenidee, die ihn zutage gefördert hat.

**Noch am selben Tag abgetragen: sieben der acht, dazu `BL-213`.** Im Archiv
begründet: `BL-215`, `BL-216`, `BL-217`, `BL-218`, `BL-220`, `BL-221`,
`BL-222` — und `BL-213`, das mit `BL-218` an derselben Stelle fiel. **Offen
bleibt allein `BL-219`**, und das aus dem Grund, den es selbst nennt: Es ist
eine Entscheidung des Owners, keine Arbeit. `bash bash/kit-test.sh` ist
danach vollständig durchgelaufen.

> **Der Ertrag war auch hier nicht der grüne Lauf, sondern zwei Abbrüche
> davor** — und beide sind alte Bekannte:
>
> - **Die Zahlen des READMEs standen wieder gegen die Installation.** Drei neue
>   Testdateien heben die Dateizahl (181 → 184), die Testdateizahl (125 → 128)
>   und die Fallzahl (1141 → 1178). Der Wächter aus `BL-198`/`BL-208` hat alle
>   drei gefangen, bevor sie behauptet wurden — genau wofür er gebaut ist.
> - **Zwei neue Testfälle waren in einer einbahnigen Ablage rot statt
>   übersprungen**, weil sie `team-status.ps1` ohne Übersprung öffneten. Das ist
>   wörtlich der Ausrutscher, vor dem der Kopf dieser Datei warnt, und er hat
>   auch diesmal genau eine Runde gekostet.

> **Zwei Stellen sind beim Abtragen aufgefallen und stehen NICHT als eigener
> Eintrag da, weil sie zu bestehenden gehören:**
>
> - **Ein grüner Test hat die Fehlbuchung von `BL-221` festgeschrieben.**
>   `test_bl27_vergessener_abschluss.py` verlangte wörtlich `returncode == 0`
>   und trug den Kommentar *„Kein Abbruch: gebucht wird trotzdem, der Mensch
>   entscheidet"*. Der Mensch KANN dort nicht entscheiden — wenn er den Hinweis
>   liest, ist gebucht und archiviert. Dieselbe Bauart wie das `auth == "api"`
>   aus `BL-143`: eine Zusicherung, die den Fehler konserviert, statt ihn zu
>   fangen.
> - **Der Beifang von `BL-215` ist der Rest von `BL-169`.** Beide
>   Red-Team-Briefings und `bootstrap/CLAUDE.md.vorlage` verlangen weiter
>   `xfail` mit `strict=True`, und das Reproducer-Namensmuster trägt weiter
>   `.py`. Das ist kein Textfehler, sondern ein ausgelieferter Vorgabewert —
>   und damit dieselbe Entscheidung, die `BL-169` offen hält.

> **Der Abtrag hat einen eigenen Fund erzeugt: `BL-223`** (im
> [Archiv](backlog-archiv.md) begründet, noch am selben Tag abgetragen). Die
> Rückfrage lautete „Haben die ganzen Skripte jeweils eine help flag?" —
> und die Antwort war schlechter als erwartet: Von vierzehn Einstiegspunkten
> hatten **drei** eine Hilfe, und die fünf Rollen-Skripte lasen ihre Argumente
> **überhaupt nicht**. `./ralph.sh --hilfe` startete damit einen bezahlten
> Rollenlauf. **Das ist `BL-222` eine Stufe teurer** — dort kostete der stille
> Ausgang eine falsche Statusausgabe, hier einen Modellaufruf. Der Fund wäre
> ohne die Rückfrage nicht entstanden: `BL-222` war abgetragen, der Wächter
> stand, und niemand hätte die Nachbarn nachgemessen.

**Nachtrag desselben Tages — die vier abtragbaren Feld-B-Einträge sind
abgetragen: `BL-210`, `BL-211`, `BL-212` und `BL-214`** (Begründungen im
[Archiv](backlog-archiv.md)). `BL-212` war dabei fast geschenkt: Der
Phasen-Zeiger aus `BL-217` weiß genau, welche Phase erreicht wurde, und
`BL-212` ist die Frage, ob der Bericht das auch sagt.

> **Beim Abtragen von `BL-214` fiel seine Prämisse.** Der Eintrag beschreibt
> eine Asymmetrie zwischen `frank.ps1` und `ralph.ps1` — nachgemessen fehlte
> der vierte Ausgang auch `frank.sh`. Es war keine **Bahn**-Asymmetrie,
> sondern eine **Rollen**-Asymmetrie auf beiden Bahnen, und ein Fix nur auf der
> pwsh-Seite hätte die bash-Hälfte des Schadens stehen lassen. Dieselbe Lehre
> wie bei `BL-202`: Wer einen Eintrag abträgt, prüft seine Begründung mit.

> **`BL-211` ist bewusst NICHT durch Zurückdrehen des Kit-Satzes abgetragen.**
> Der mit `BL-166` gesenkte Wert ist für das Feld richtig, das ihn ausgelöst
> hat; für das meldende Feld ist er um 33,3 % falsch. **Beide haben recht** —
> sie rechnen gegen verschiedene Verträge ab. Eine zentrale Zahl kann das nicht
> auflösen, also darf ein Projekt sie überschreiben (`TEAM_PREISE`). Das ist
> die einzige der drei vorgeschlagenen Richtungen, bei der kein Feld auf den
> nächsten Kit-Entscheid warten muss.

**Was offen bleibt — fünf Einträge, und bei vieren ist die ENTSCHEIDUNG der
offene Teil, nicht die Arbeit.** Jeder dieser Einträge sagt das selbst:

| Nr | Was fehlt | Warum es hier nicht abgetragen wurde |
|---|---|---|
| `BL-193` | Weg (3), der Lückenfinder | Kostet eine **Formatänderung am Ledger**. Der Eintrag legt fest, dass darüber erst nach `BL-197` Teil (1) zu befinden ist — das ist jetzt der Fall, und die Frage ist damit fällig, nicht erledigt |
| `BL-194` | zwei Bauformen | *„Erst entscheiden, welche der beiden Bauformen gefahren wird, dann bauen"* — wörtlich der Eintrag |
| `BL-204` | Phase 4 in die Bibliothek | Umbau am **Geld ausgebenden** Pfad. In dieser Sitzung ist Phase 4 bereits zweimal geändert worden (`BL-210`, `BL-214`); ein dritter, rein statisch belegter Eingriff wäre genau die Gattung, bei der dieses Kit sonst einen Menschen im Lauf haben will |
| `BL-206` (2) | Rollback-Schnappschuss | Entwurfsfrage. Die Handregel steht bis dahin in `bootstrap/TEAM.md` |
| `BL-219` | Abnahme-Gate | Eine **neue Rolle**, kein Fix — das ist eine Kaskade, keine Sitzungsaufgabe. Der Schnitt, den das Feld empfiehlt, steht im Eintrag |

> **Und eine Beobachtung, die kein eigener Eintrag ist, aber dieselbe Bauart
> hat:** Elf Zeilen dieser Tabelle tragen im Status „erledigt 2026-08-28" und
> stehen trotzdem noch hier statt im Archiv. Wer die Datei nach „was ist offen"
> liest, liest damit 18 Zeilen, von denen 5 gemeint sind. Genau diese
> Unlesbarkeit hat die acht Meldungen aus `Feld E` durchfallen lassen. Sie
> gehören beim nächsten Durchgang verschoben — nicht in dieser Sitzung, weil
> die Statustexte fremde Entscheidungen zusammenfassen und ein falsch
> verschobener Eintrag aus der Arbeitsliste verschwindet.

> **Das Zeilenlimit der Briefings hat zwei dieser Fixes zugeschnitten, und das
> gehört festgehalten.** `BL-215` und `BL-216` gehören beide in Prompts, die
> 45 Zeilen nicht überschreiten dürfen — Frank lag exakt auf der Grenze, Harry
> und Marv bei 44. Der Umfang der neuen Regeln ist deshalb **nicht** frei
> gewählt: Er ist gegen Straffungen an anderer Stelle eingetauscht. Weggefallen
> ist dabei keine Regel und keine Begründung, und `kit-regelinventar.py` prüft
> genau das mit — es hat eine umformulierte NORM-Zeile sofort gemeldet.

| Nr | Was | Woher | Status |
|---|---|---|---|
| BL-205 | **Frank hat keine Regel fuer eine schon vor ihm rote Suite — und stellt headless Rueckfragen, die niemand liest.** Schritt 1 seines Auftrags traegt `$SMOKE_SUFFIX` (`pwsh/lib.psm1:227`, bash-Gegenstueck gleich): *„Smoke-Test gruen: <befehl>.“* Die Auflage ist **absolut** und kennt den Fall nicht, dass die Rotheit **nicht von Frank** stammt; `geteilt/prompts/rolle-frank.md` sagt dazu nichts. Damit misst sie eine Eigenschaft der **Maschine** statt eine des Fixes — und trifft ausgerechnet den Lauf, in dem die Rolle richtig gearbeitet hat. **Zweiter Teil, gleiche Wurzel:** Frank kennt genau zwei Ausgaenge (Promise / kein Promise). Fuer *„Hindernis, aber unterwegs einen echten neuen Fehler gefunden“* gibt es keinen — der Beifang endet im gitignorierten Log | `Feld B`, 2026-08-27 — Frank hatte einen fertigen, nachweislich nicht-regressiven Diff; die Suite war unabhaengig von ihm rot (ambiente Umgebungsvariable leckte in eine In-Prozess-Testbank). Er brach regelkonform ab und stellte **zwei Rueckfragen an einen Menschen, den es im headless Lauf nicht gibt** — u. a. die Bitte, den nebenbei entdeckten zweiten Fehler vormerken zu duerfen. Kostenpunkt: 2,7517 USD verworfen und im Folgeaufruf neu bezahlt; der zweite Fehler wurde nur gerettet, weil ein Mensch spaeter das Log oeffnete. Voller Hergang: [`plans/meldungen/2026-08-27-frank-hat-keine-regel-fuer-eine-schon-vor-ihm-rote-suite-und.md`](meldungen/2026-08-27-frank-hat-keine-regel-fuer-eine-schon-vor-ihm-rote-suite-und.md) | **erledigt 2026-08-28 — alle drei vorgeschlagenen Zeilen, auf beiden Bahnen.** **(1) Differenzmessung statt Absolutwert:** `$SMOKE_SUFFIX` sagt jetzt, dass eine schon VOR Frank rote Suite **kein Abbruchgrund** ist — er misst beide Staende und belegt, dass durch SEINEN Fix kein NEUER Fehlschlag entsteht. Die Faehigkeit war da: Frank kennt seinen Ausgangs-Commit ueber `team_guard_begin` ohnehin, es fehlte nur die Auflage. **(2) Der dritte Ausgang:** Findet Frank unterwegs einen echten zweiten Fehler, legt er dafuer einen NEUEN Fundblock mit Status `offen` an und **fixt ihn nicht** — das bestaetigt *Finder ist nicht Fixer*, statt es zu verletzen. Vorher endete der Beifang im gitignorierten Log und wurde nur gerettet, weil ein Mensch spaeter das Log oeffnete. **(3)** *„Es liest niemand mit "— stelle KEINE Rueckfragen, entscheide belegbar und schreibe auf, was du entschieden hast."* **Wo es gelandet ist, und warum nicht im Briefing:** (1) in beiden Bibliotheken, (2) und (3) im **Auftragstext** beider Frank-Entrypoints. `rolle-frank.md` liegt exakt auf dem harten 45-Zeilen-Limit, und ein Briefing liegt in JEDEM Prompt seiner Rolle; der Auftragstext traegt ohnehin die laufspezifischen Auflagen und ist nicht laengenbegrenzt. Regressionstest `test_bl205_frank_kennt_die_schon_rote_suite.py`, **11 Faelle**, darunter die Gegenrichtung, dass `BL-205` die aeltere Vordergrund-Auflage aus `BL-207`/`BL-201` in derselben Zeile **nicht verdraengt** — ein Zusatz, der die aeltere hinausdraengt, tauscht einen Fehler gegen einen anderen. **Gegenprobe gefahren:** gegen den alten Stand fallen 9 von 11; die zwei gruenen sind die Gegenrichtungen |
| BL-203 | **Das README macht das Diff-Lesen zur Betriebsbedingung — der Owner selbst betreibt das Kit anders.** `README.md` (Abschnitt „Fuer wen“, Zeilen 44–53) schreibt: *„Wer den Diff nicht liest, kann diese Fragen nicht beantworten“*, ausdruecklich als **Betriebsbedingung**. Der Betreiber von `Feld B` liest den Diff kaum bis gar nicht — bei vier gebauten Kaskaden, ~19 abgearbeiteten Funden und erteilten Abnahmen. Die Bedingung ist also nicht verletzt, sondern **falsch benannt**: Geurteilt wird an den Stellen, die das Kit selbst bereitstellt — Reproschritte (Fund echt oder Rauschen), Reproducer-Test (Ursache oder Symptom), Stufen-Zusicherung und UAT (abnahmereif), Kostenbuchfuehrung (war es das wert). Bedingung ist die **Faehigkeit**, im Zweifel hineinzusehen, nicht die **Taetigkeit** | `Feld B`, 2026-08-27 — Aussage des Betreibers: *„Ich lese den Code kaum bis gar nicht. Aber ich kann es jederzeit, wenn ich will. Das T.E.A.M. mit den entsprechend faehigen Modellen ist eher eine weitere Abstraktionsschicht als eine Ergaenzung zum Coden.“* Voller Hergang samt Formulierungsvorschlag: [`plans/meldungen/2026-08-27-readme-beschreibt-das-diff-lesen-als-betriebsbedingung-der-o.md`](meldungen/2026-08-27-readme-beschreibt-das-diff-lesen-als-betriebsbedingung-der-o.md) | **erledigt 2026-08-28 — im README umgesetzt.** Der freigegebene Wortlaut steht im Abschnitt „Fuer wen", aufgeteilt in zwei Absaetze (die Rolle, dann das *Warum trotzdem „erfahren"*). **Zwei Folgestellen mitgezogen**, die dieselbe Aussage trugen und sonst zwei Absaetze spaeter widersprochen haetten: der Regiepult-Absatz (*„liest den Diff und gibst die naechste Stufe frei"* -> *„urteilst am Ergebnis"*) und die Pruefeinheit unter „Der Antrieb" (*„Menge, die ein Stakeholder noch lesen und verantworten kann"* -> verantworten zuerst, lesen als Rueckfallweg *wenn es klemmt*). Die Bestandsaufnahme der Meldung nannte nur die eine Stelle; ein `grep` auf *Diff* fand drei |
| BL-202 | **Kaskaden-Plandateien heissen `ralph-kaskade-N-<thema>.md`, obwohl sie das ganze Team binden.** Der Name nennt **eine** Rolle; das Dokument bindet alle: Ralph liest die Stufenbloecke, Harry/Marv beziehen ihren Sweep-Fokus aus dem Plankopf, Frank arbeitet gegen dieselben Zusicherungen, der Architekt schreibt das Abschluss-Doc gegen den Stufenbogen, und der Mensch entscheidet an dieser Datei, was ueberhaupt gebaut wird. Keine Mechanik haengt am Praefix — es steht nur in Vorlagen und Anleitungen (`bootstrap/CLAUDE.md.vorlage`, `bootstrap/TEAM.md`, `bootstrap/roadmap-skizzen.md`, `geteilt/prompts/rolle-architekt.md`, die Entrypoints beider Bahnen, `install.sh`, `lib.sh` sowie mehrere `geteilt/tests/` als Beispielwert) | `Feld B`, 2026-08-27, beim Schreiben der fuenften Kaskade. Voller Hergang: [`plans/meldungen/2026-08-27-kaskaden-plandateien-heissen-ralph-kaskade-n-obwohl-sie-das.md`](meldungen/2026-08-27-kaskaden-plandateien-heissen-ralph-kaskade-n-obwohl-sie-das.md) | **erledigt 2026-08-28 — aber ANDERS als vorgeschlagen, weil die Praemisse des Eintrags falsch war.** **Der Eintrag sagt: *„Keine Mechanik haengt am Praefix."* Das stimmt nicht** — sie sitzt an SECHS Stellen ueber beide Bahnen: `kaskade_beginn()` in `kosten.py` (darauf stuetzen sich der Zeitraum-Abgleich aus `BL-45` und die P1b-Pruefung aus `BL-27`), `team_architekt_kaskade` und `team_bau_notiz` in `lib.sh` (`BL-34`), die Altlast-Kennzahl in `team-status.sh`, und die drei pwsh-Gegenstuecke. **Warum das schlimmer ist als ein Fehler:** In allen sechs Faellen ist „nichts gefunden" ein GUELTIGER Wert — eine benannte Kaskade hat keine Nummer, ein frisches Projekt keine Plandatei. Die naive Umbenennung haette die Ableitungen also nicht kaputt gemacht, sondern **stumm gestellt**. **Deshalb war der Fix nicht die Umbenennung, sondern die TOLERANZ:** Alle sechs Stellen erkennen jetzt beide Formen, `kosten.py` haelt sie in `PLAN_PRAEFIXE` an EINER Stelle (`BL-154`). Erst danach ist in den VORLAGEN umbenannt (`bootstrap/`, `rolle-architekt.md`, README, `ralph.sh`-Kopf, `install.sh`-Abschlusstext); Bestandsprojekte behalten ihre Dateinamen, und ein eigener Fall haelt fest, dass die historischen Verweise im Kit-Archiv **nicht** mitumbenannt werden — sie sind die Spur, und die Spur ist hier das Produkt. **Zweiter Fund derselben Zeile, und er trifft SCHON HEUTE (`BL-209`):** `kaskade_beginn()` hatte auch den ORDNER als Literal (`"plans"`), obwohl `TEAM_PLAN_ORDNER` im Interview abgefragt wird. **Jedes Projekt mit einem abweichenden Planordner hat `BL-45` und `BL-27` seither stumm.** Beide `team.config.*` exportieren den Wert jetzt, wie `TEAM_DOMAENEN` daneben. **Am VERHALTEN belegt, nicht nur am Quelltext:** vier Kombinationen aus Praefix und Ordner durch `kaskade_beginn` gefahren — gegen den alten Stand liefert genau EINE einen Zeitstempel, die anderen drei `None`. Dazu die Gegenrichtung: eine benannte Kaskade (`post-20`) muss weiter `None` liefern, sonst datiert der Abgleich auf eine Datei, die die Kaskade gar nicht eroeffnet hat. Regressionstest `test_bl202_plandatei_traegt_beide_praefixe.py`, **23 Faelle**; gegen den alten Stand fallen 20, die drei gruenen sind die Gegenrichtungen |
| BL-201 | **Die Vorsorge gegen den vierten Ausgang fehlt im Briefing der bauenden Rolle — das Kit kennt ihn nur als Nachsorge.** `BL-41` erkennt den vierten Ausgang zuverlaessig und gibt dem Menschen eine Pruefreihenfolge. Die **vorbeugende** Auflage steht in der `CLAUDE.md`-Vorlage (*„Der Smoke-Test laeuft im **Vordergrund**, nie als Hintergrund-Task und nie mit einem Wakeup darauf"*) — im Briefing `rolle-ralph.md` (39 Zeilen) steht sie **nicht**: kein Treffer fuer Vordergrund, Hintergrund, Wakeup, Monitor oder 43. Die Rolle erreicht die Regel damit nur ueber einen Abschnitt, der ihr einleitend sagt, er betreffe groesstenteils die Shell und nicht sie. Die Doku-Hygiene sieht die Briefings ausdruecklich als den Weg vor, auf dem eine Rolle ihre Auflagen erhaelt. **Nebenbefund, der die Diagnose verteuert:** Die Selbstpruefung meldete im selben Atemzug „Smoke-Test ist ROT", obwohl der Baum gruen war — sie wertete den **unfertigen** Hintergrundlauf als roten Test. Die anschliessende Pruefreihenfolge bietet dann zwei Zweige, die **beide einen roten Baum voraussetzen**; der zweite („Stufe neu bauen") haette eine fertige, bezahlte Stufe weggeworfen | `Feld B`, 2026-08-27 — Bestandsprojekt im vierten Kaskadenlauf (Windows, pwsh-Bahn, Python+Electron, ~120 Tests). Die Stufe war vollstaendig gebaut, aber uncommittet; das Log meldete `subtype: success` ohne Promise, 59 Turns, 1,93 USD verloren. Aufgeloest hat den Fall **allein** das Feld `result` im Lauf-Log, das die Anleitung nicht erwaehnt — dort stand die Ursache woertlich. Voller Hergang: [`plans/meldungen/2026-08-27-die-vorsorge-gegen-den-vierten-ausgang-fehlt-im-briefing-der.md`](meldungen/2026-08-27-die-vorsorge-gegen-den-vierten-ausgang-fehlt-im-briefing-der.md) | **erledigt 2026-08-28 — beide Teile, mit einer benannten Abweichung vom Vorschlag.** **(1)** Die Auflage steht jetzt in **vier** Briefings (`ralph`, `axel`, `harry`, `marv`), fuenf Zeilen, mit Grund (*headless, keine Benachrichtigung, das Log meldet trotzdem *`subtype: success`), Preis (19,47 USD) und **Ausweg** — das Zeitlimit wird auf `TEAM_SMOKE_TEST_TIMEOUT` aus `{{KONFIG}}` gehoben, statt in den Hintergrund auszuweichen (die Naht zu `BL-207`: eine Auflage, die nicht einhaltbar ist, erzeugt genau das Verhalten, das sie verbietet). **Frank steht bewusst NICHT dabei, und das ist die Abweichung:** Er traegt sie seit `BL-207` **woertlich zur Laufzeit** in Schritt 1 seines Auftrags (`$SMOKE_SUFFIX`) — genau weil er den Smoke-Test oefter faehrt —, und sein Briefing liegt **exakt** auf dem harten 45-Zeilen-Limit. Das Limit ist keine Formsache: Ein Briefing liegt in JEDEM Prompt seiner Rolle. Ein Zusatz, der eine andere Zusicherung bricht, ist keiner — dieselbe Abwaegung, die `test_bl165` fuer `BL-167` schon einmal getroffen hat. Ein eigener Fall sichert die Ausnahme ab, sonst waere sie ein Loch. **(2)** Die Nachsorge behauptet nicht mehr, als sie weiss: Die Meldung zum vierten Ausgang nennt jetzt das Feld `result` — den einzigen Ort, an dem im Feld die Ursache stand und den die Anleitung nirgends erwaehnte —, und die Rot-Meldung der Selbstpruefung ist **relativiert** (*„Miss im VORDERGRUND nach, bevor du den Befund verwendest"*). Ohne das liest sich ein Befund als sicher, der es nicht ist, und schickt den Menschen in den Pruefzweig, der eine fertige, bezahlte Stufe wegwirft. Beides auf BEIDEN Bahnen, mit Gleichstands-Fall. **Beim Bauen fast eine andere Zusicherung gerissen:** Der erste Wurf haengte allen fuenf Briefings einen 13-zeiligen Absatz an und schob vier ueber das Limit — der Fall dagegen steht jetzt in der Datei, damit die naechste Ergaenzung es sofort merkt statt erst im Suite-Lauf. Regressionstest `test_bl201_vordergrund_auflage_in_allen_briefings.py`, **23 Faelle**. **Gegenprobe gefahren:** gegen den alten Stand fallen 21 von 23; die zwei gruenen sind die Gegenrichtungen (Frank hatte die Auflage zur Laufzeit schon, das Limit galt schon) |
| BL-200 | **Ein `--update` traegt neue Konfigurationswerte nicht ins Feldprojekt nach — und liefert damit Fixes aus, die es im selben Zug wieder aufhebt.** Der Grundsatz *„`--update` fasst `team.config.*` nicht an"* ist richtig; die Datei traegt Projektwerte. Es gibt aber **keinen Schritt, der die SCHLUESSELMENGE abgleicht**: Ein Wert, den die Vorlage neu einfuehrt, erreicht eine bestehende Installation nie — und wird auch nicht gemeldet. **Gemessen im Feld, nicht vermutet:** Nach dem Update fehlten in `team.config.ps1` **vier** Werte, die die Vorlage inzwischen setzt: `TEAM_MELDUNG_TOOL` (`BL-182`) — **hart**, `Team-Werkzeug ''` laeuft in `& $null` und bricht ab, fuer JEDES Verb des Rueckkanals; `TEAM_KIT_PFAD` (`BL-153`) und `TEAM_FELD_KUERZEL` (`BL-168`) — **still**, `--kit ''` bzw. `--kuerzel ''`; `TEAM_CLAUDE_BIN` (`BL-173`) — **gnaedig**, `lib.psm1` faellt auf `'claude'` zurueck. **Der Fall ist deshalb schaerfer als er aussieht:** `BL-182` ist im Kit vollstaendig gebaut und mit fuenf Pruefrichtungen belegt — im Feld hat das Update den Fix ausgeliefert und den Fehler mit **woertlich derselben** Meldung wiederhergestellt, nur eine Zeile tiefer (`lib.psm1:146` statt `kit-melden.ps1:37`). Jeder kuenftige Fix, der einen neuen Konfigurationswert einfuehrt, ist im Feld ab dem Update **ein Regress statt eines Fixes**, und welche Klasse er trifft, entscheidet der Zufall. **Der Schnitt, der hier fehlt, steht im Haus:** `Python-Abgleich` (`BL-133`) ist woertlich derselbe Gedanke — *„`--update` fasst `team.config.*` nicht an" ist richtig; „sieht sie gar nicht an" war es nicht* —, nur fuer **einen** Wert. **Nebenbefund an genau dieser Funktion:** Die kopierbaren Zeilen, die sie ausgibt, nennen `TEAM_BEUTEBUCH_TOOL` und `TEAM_KOSTEN_TOOL`; `TEAM_MELDUNG_TOOL` ist seit `BL-182` die dritte Zeile derselben Bauart und fehlt dort. **Warum die Suite es nur zufaellig fand:** Gefangen hat den harten Fall ausschliesslich die Gegenrichtung eines mitgelieferten Falls (`test_bl182…::test_die_werkzeugzeile_steht_in_der_konfiguration`, „man darf (1) nicht durch Loeschen gruen machen") — und die gibt es nur, weil dieser eine Fund sie zufaellig brauchte. Fuer `BL-153`, `BL-168` und `BL-173` existiert nichts Vergleichbares; genau diese drei fehlten im Feld **wochenlang unbemerkt**. Der Riegel `test_jeder_konfigurationswert_steht_in_der_exportliste` prueft bereits **eine** Richtung dieser Gattung (*was die Konfiguration setzt, muss die Modulgrenze ueberleben*); die Gegenrichtung — *was die Vorlage setzt, muss die Installation haben* — ist ungeprueft, und sie ist die, die im Feld zuschlaegt | `Feld B`, 2026-08-27 — beim Regressionslauf direkt nach einem `--update`: **ein** roter Fall von 390, `test_bl182_rueckkanal_auf_der_pwsh_bahn.py::test_die_werkzeugzeile_steht_in_der_konfiguration`. Die drei stillen Werte fielen erst beim Nachsehen wegen des vierten auf. Meldung: `plans/meldungen/2026-08-27-ein-update-traegt-neue-konfigurationswerte-nicht-ins-feldpro.md` | **erledigt 2026-08-28 — alle drei Teile.** **(1)** `konfig_abgleich` / `Konfig-Abgleich` in BEIDEN Installern: `--update` vergleicht die `$TEAM_*`-Namen der Vorlage mit denen der installierten Konfiguration und meldet die fehlenden **namentlich**, mit der Zeile aus der VORLAGE daneben (steht darin noch ein Platzhalter, wird das ausdruecklich gesagt). **Gemeldet, nicht repariert.** Ein Wert, der ohne Inhalt HART abbricht, bekommt einen roten Befund — erkannt an der GATTUNG (`*_TOOL`: eine leere Werkzeugzeile laeuft in einen Aufruf ohne Programm) und nicht an einer Namensliste. **(2)** Die Gattung als Test: Was die Bibliothek liest, ohne einen eigenen Rueckfall zu setzen, steht in der Vorlagen-Konfiguration — und die Schluesselmengen beider Bahnen sind deckungsgleich **bis auf zwei begruendete Ausnahmen**, die namentlich mit Grund in der Testdatei stehen: `TEAM_PYTHON` (nur bash — dort erledigt die Wortzerlegung der Shell den Rest) und `TEAM_MELDUNG_TOOL` (nur pwsh — dort braucht es ganze Werkzeugzeilen, `BL-182`). Ein zweiter Fall prueft, ob eine Ausnahme noch gilt; eine Ausnahmeliste, die niemand nachprueft, ist eine Erlaubnis mit unbekanntem Umfang. **(3)** Die kopierbaren Zeilen in `python_abgleich` nennen `TEAM_MELDUNG_TOOL`. Regressionstest `test_bl200_konfig_abgleich.py`, 10 Faelle, mit der Gegenprobe des Eintrags: eine praeparierte Installation ohne den Wert schlaegt namentlich an, dieselbe **vollstaendig** schweigt. Gegenprobe gefahren |
| BL-199 | **Die pwsh-Bahn sieht die Sperre der bash-Bahn nicht — und seit `BL-190` gibt es diesen Fall überhaupt erst.** Beide Bahnen liegen nach einer Installation im **selben** Arbeitsbaum (`BL-126`: jeder Installer schreibt beide Konfigurationen). Die Zusicherung heisst *„eine Pipeline zur Zeit"*, nicht *„eine je Bahn"*. Seit `BL-190` sperrt die bash-Bahn ohne `flock` über `.team-loop.lock.d`; die pwsh-Bahn kennt nur `.team-loop.lock` — an **drei** Stellen: `lib.psm1` (`team_lock`, `FileStream` mit `FileShare::None`), `entry/team-status.ps1` (Zeile ~104, „Pipeline: läuft/idle") und `install.ps1` (Zeile ~1080, der `BL-10`-Schutz vor einem Update in einen laufenden Lauf hinein). Ein bash-Lauf auf einer Windows-Maschine ist für alle drei **unsichtbar**: Der Kontostand meldet *idle*, und `install.ps1 --update` legt uncommittete Dateien in `team/` ab — genau der Schaden, gegen den `BL-10` gebaut wurde. **Der naheliegende Fix trägt nicht, und das ist der eigentliche Inhalt dieses Eintrags:** Die pwsh-Seite kann die hinterlegte PID **nicht auswerten**. **Gemessen am 2026-08-27, nicht vermutet:** Eine laufende Git-Bash meldete `$$` = `15946`; `Get-Process -Id 15946` in PowerShell auf derselben Maschine, zur selben Zeit, fand **nichts**. MSYS führt einen **eigenen Prozessraum**, und seine PID ist keine Windows-PID. Ein `Get-Process`-Test würde damit **jede** gehaltene bash-Sperre als verwaist einstufen — die Zusicherung wäre nicht wiederhergestellt, sondern schriftlich abgeschafft. **Ehrlichkeitshalber:** Der umgekehrte Weg war auch vorher nicht zugesichert. `FileShare::None` wird nur von **Windows** durchgesetzt; unter Linux erzwingt .NET es nicht, und `flock` ist kooperativ. Bahnübergreifend hat die Sperre also **nie** gehalten. Neu ist nur, dass es jetzt zwei verschiedene **Artefakte** gibt und der Fall damit sichtbar wird | Kit, 2026-08-27 — beim Bauen von `BL-190` aufgefallen, als die drei bash-seitigen Aufrufstellen der Frage *„läuft gerade eine Pipeline?"* nachgezogen wurden. Der Eintrag `BL-190` schreibt ausdrücklich *„Was NICHT betroffen ist: die pwsh-Bahn (sie sperrt über einen eigenen Weg)"* — das stimmte für den **Fund** und stimmt für die **Reparatur** nicht mehr, weil sie ein zweites Sperrartefakt eingeführt hat. **Gemessen:** Der PID-Namensraum-Befund oben (`$$` = 15946 in Git-Bash, `Get-Process -Id 15946` in PowerShell leer, beide gleichzeitig auf derselben Maschine). **Nicht aus dem Feld:** Es ist kein Vorfall gemeldet, und der Fall setzt voraus, dass jemand auf einer Windows-Maschine die bash-Bahn **und** die pwsh-Bahn im selben Arbeitsbaum fährt — auf Windows ist die bash-Bahn laut Zwei-Bahnen-Tabelle die zweite Wahl. Das senkt die Wahrscheinlichkeit, nicht den Schaden | **erledigt 2026-08-28 — Variante (a) des Eintrags, nachdem sie nachgemessen wurde.** **Die Entwurfsfrage ist beantwortet und steht geschrieben** (`doku/anhang-a.md`, Abschnitt „Die Reichweite der Sperre"): Sie gilt bahnuebergreifend, MIT benannten Grenzen. **Der PID-Weg ist doch gangbar** — gemessen am 2026-08-28, Hin- und Rueckweg: `/proc/<pid>/winpid` liegt unter Git for Windows vor, und `Get-Process -Id <winpid>` findet den bash-Prozess. Die bash-Bahn legt `winpid` deshalb zusaetzlich zu `pid` ab; die pwsh-Seite wertet sie aus. **Und die Gegenrichtung fiel dabei mit ab:** Ein Schreib-Oeffnen von `.team-loop.lock` scheitert unter Windows mit *„Device or resource busy"*, solange die pwsh-Bahn sie mit `FileShare::None` haelt — `flock` sieht das nicht, das Betriebssystem schon. Damit sehen sich beide Bahnen gegenseitig, ohne dass `FileShare::None` aufgegeben wird; Variante (b) haette genau das gekostet. **`team_pipeline_laeuft` hat jetzt DREI Zustaende** (0 laeuft / 1 nicht / 2 unklar) und existiert erstmals auch auf der pwsh-Bahn; alle drei Aufrufstellen fragen sie: `install.ps1` bricht bei 2 ab (Vorsicht ist beim `BL-10`-Schutz die richtige Richtung, und die Meldung nennt das Entfernen von Hand), `team-status.ps1` meldet **unbekannt** statt einer Behauptung. **Was NICHT gilt, steht ebenfalls dort:** Unter Linux setzt .NET `FileShare::None` nicht durch und `flock` ist kooperativ — bahnuebergreifend haelt dort keine der beiden Proben. Regressionstest `test_bl199_sperre_ueber_beide_bahnen.py` (15 Faelle, davon einer die Messung selbst) mit der Gegenrichtung: sauberer Baum schweigt, eine VERWAISTE Sperre blockiert nicht dauerhaft. Gegenprobe gefahren: gegen den alten Stand fallen 12 Faelle |
| BL-198 | **Der README-Wächter deckt die Testzahlen ab, aber nicht die zwei Backlog-Zahlen daneben — und meldet trotzdem „alle Zahlen sind gemessen".** `geteilt/kit-readme-pruefen.py` prüft drei Gattungen, und zwar richtig: Testfälle, Testdateien, installierte Dateien. Alle drei bekommen ihre Sollzahl aus einer **frischen Installation** (`bash/kit-test.sh` Zeile ~354). Zwei weitere Zahlen im selben README behaupten dasselbe über dasselbe Kit und werden von **niemandem** gemessen: die Spanne `BL-1`…`BL-<N>` (Zeile ~343) und die Zahl der Archiv-Einträge (Zeilen ~114 und ~345, zweimal dieselbe Zahl in freier Prosa). Beide sind aus dem Repo in einer Zeile ableitbar — `grep -c '^| BL-' plans/backlog-archiv.md` und die höchste vergebene Nummer über Backlog **und** Archiv. **Nicht vermutet, sondern eingetreten:** Am 2026-08-26 kam `BL-196` dazu, das README nannte weiter `BL-195`, und alle drei Doku-Wächter blieben grün. Gefunden wurde es beim Eintragen von `BL-197` — von Hand, nicht vom Wächter. **Die schärfere Hälfte ist die Schlusszeile.** `main()` hängt jede Zahlenprüfung an ein `if a.<zahl> is not None`, druckt am Ende aber unbedingt `✓ README: alle genannten Pfade existieren, alle Zahlen sind gemessen.` Ohne Argumente — also bei jedem Aufruf von Hand, und genau so wird er nach einer Doku-Änderung aufgerufen — läuft **keine einzige** Zahlenprüfung, und die Erfolgszeile behauptet trotzdem, alle seien gemessen. Das ist die Gattung von `BL-145`: Zwei Aufrufwege desselben Skripts sichern verschieden viel zu, und beide melden dasselbe Grün. **Und es gibt eine zweite Hälfte, die schwerer wiegt als die erste — sie ist ebenfalls `BL-145`s Gattung, nur an einer Stelle, die dort nicht mitkam:** Die drei Zahlen, die der Wächter *kann*, prüft **nur `kit-test.sh`** (Zeile ~354). `kit-test.ps1` prüft das README an **keiner** Stelle. Auf einer pwsh-Maschine ist die Drift damit **strukturell unsichtbar**, und auf der bash-Maschine kostet der Nachweis Stunden. **Gemessen am 2026-08-27, nicht vermutet:** Das README nennt `757 Regressionstests` (zweimal, dazu im Badge), `97 Testdateien` und `153 Dateien`; gemessen an einer **frischen Installation** — also so, wie `kit-test.sh` es tut — sind es **973 Fälle**, **113 Testdateien** und **169 Dateien**. Die Badge-Zahl steht seit `6f48dec` (Kit `2.13.1`) unverändert; seither sind **216 Fälle**, **16 Testdateien** und **16 ausgelieferte Dateien** dazugekommen, ohne dass ein Wächter angeschlagen hat. Der Selbsttest der bash-Bahn wäre in Schritt 3 seither **rot** — gefahren hat ihn seit dem 2026-08-24 niemand. **Und ein vierter Fall derselben Gattung stand daneben:** Der Absatz, der die Trägerregel aus `BL-180` erklärt, führte als Gegenbeispiel die nackte Zahl „86 Tests" an — und wurde vom Wächter zu Recht als unqualifizierte Aussage über das Kit gemeldet. Die Regel verletzte ihr eigenes Beispiel, und niemand hat es gesehen, weil niemand den Wächter mit Argumenten gefahren hat | Kit, 2026-08-27 — beim Verbuchen der Feld-E-Meldung zu `BL-197`. Nicht aus dem Betrieb: Beim Nachziehen der README-Zahlen fiel auf, dass die Spanne noch `BL-195` sagte, obwohl `BL-196` seit dem Vortag im Backlog steht — und dass `kit-readme-pruefen.py` das folgenlos durchwinkt und danach „alle Zahlen sind gemessen" druckt. **Gezählt, nicht geschätzt:** Von den fünf Zahlen, die das README über sich selbst behauptet, sind drei gemessen und zwei nicht; die Doku-Wächter laufen nach **jeder** Doku-Änderung, also lief der Wächter über die falsche Zahl mindestens einmal hinweg | **erledigt 2026-08-28 — alle drei Teile.** **(1)** `kit-readme-pruefen.py` misst die zwei Backlog-Zahlen jetzt SELBST aus dem Repo (`backlog_zahlen()`), statt sie sich uebergeben zu lassen: Der Backlog des Kits wird nicht mitinstalliert, und ein Aufrufer, der sie ableiten muesste, koennte es anders. Zwei Gattungen, positiv geprueft — die Spanne erkennt man an ihrem ANFANG (`BL-1`…), damit ein Feldbeleg wie `BL-158`…`BL-168` nicht mitgemeldet wird (`BL-180`). **Der Waechter hat beim ersten Lauf sofort DREI veraltete Stellen gefunden** (199/153/146 statt 207) — der Beleg fuer den Eintrag, gefunden von der Mechanik statt von Hand. **(2)** Die Schlusszeile nennt die gemessenen Gattungen beim Namen und sagt ausdruecklich „KEINE Zahl geprueft", wenn keine lief. **(3)** `kit-test.ps1` prueft das README als eigener Schritt 5/9, mit vier Gegenproben (verfaelschte Testzahl, verfaelschte BL-Spanne, verfaelschte Archivzahl, dazu die Gegenrichtung „das unveraenderte README bleibt gruen"). **(4) Im vollen Suite-Lauf nachgebessert:** Der erste Wurf forderte die zwei Zahlen UNBEDINGT ein — auch bei einem `--readme`, das nicht auf das README des Kits zeigt. Das tut es regelmaessig (beide Selbsttests fahren ihre Gegenproben an einer KOPIE, `BL-180` an einem Fixture aus zwei Zeilen), und der Waechter schlug damit an einer RICHTIGEN Datei rot an — die Bauart aus `BL-180`, ohne Absicht wiederhergestellt. Getrennt sind jetzt die zwei Haelften: ein falscher WERT ist ueberall rot, das EINFORDERN einer fehlenden Zahl gilt nur fuer `KIT/README.md`. Regressionstest `test_bl198_readme_zahlen_vollstaendig.py`, 12 Faelle — die Gegenrichtung braucht ein Mini-Kit im tmp-Verzeichnis (Pruefer + `plans/` + README), weil ein Test am echten README die Regel nur bestaetigen koennte, indem er es verstuemmelt. Gegenprobe gefahren |
| BL-197 | **Die Buchungsregel für eine Sitzung ohne Closeout hängt an einer Erinnerung statt an einem Ereignis — und ihr Ausfall ist im Bericht baulich unsichtbar.** `BL-165` hat die Regel ins Architekten-Briefing gebracht: *„Eine Sitzung ohne Closeout bucht ihre Kosten selbst"*, samt Befehl und Begründung. Der Melder **hat** sie — er ist auf `2.13.1`, er zitiert sie wörtlich, er hat sie verstanden. Sie hat trotzdem an **einem Tag zweimal** nicht gegriffen. **Der Unterschied ist nicht Disziplin, sondern Auslöser.** Ein Closeout hat einen: Die Kaskade ist fertig, der Loop meldet Feierabend, das Briefing verlangt ein Abschluss-Doc, und der Kostenabschluss steht als Punkt 2 in derselben Liste. Eine reine Planungs- oder Nachbesserungssitzung hat keinen — sie **endet einfach**, der Mensch schliesst das Fenster, sobald der Plan committet ist, und in diesem Moment liest niemand mehr eine Regel. **Erschwerend baut das Kit den Fall selbst:** Das Briefing empfiehlt „nach einem gebuchten Closeout eine **neue** Sitzung für die nächste Kaskade" — die Empfehlung erzeugt genau die Sitzung, die die Regel abfangen soll, und beide stehen im selben Dokument. **Der zweite Halbsatz ist der schwerere, und er ist im Quelltext nachgeprüft, nicht geglaubt:** `ledger_pruefen()` P1 stuft eine fehlende `architekt`-Zeile als **Hinweis** ein (`geteilt/tools/kosten.py`, Zeilen ~697–703: *„Legitim, wenn der Architekt fuer diese Kaskade nichts abzurechnen hatte"*). Und der Kontostand zeigt **ausschliesslich** `[WARNUNG]`-Zeilen — `bash/entry/team-status.sh` Zeile ~271 filtert auf `*WARNUNG*`, `pwsh/entry/team-status.ps1` Zeile ~237 auf dasselbe Muster. **Ein Hinweis erscheint im Regelbericht also nie.** Die Schwere ist damit keine Beschriftungsfrage, sie entscheidet zwischen *unsichtbar* und *sichtbar*. An der Stelle steht stattdessen `Architekt K<N> (Churn-Proxy, nicht im Gesamt enthalten)` (`bash/lib.sh` Zeile ~1456, dokumentiert in `doku/faq.md` Zeile ~412) — eine Schätzung, die aussieht wie eine Erfassung. **Abgrenzung zu `BL-193`, denn die beiden sehen sich ähnlich und sind es nicht:** `BL-193` beschreibt die **Messung** — `sitzung-messen --projekt .` liest nur das zuletzt geänderte Transkript, die Aushärtung liegt zwei Sitzungen zurück. Dieser Eintrag beschreibt den **Anlass zu messen**. Beide Wege, die `BL-193` gebaut hat, setzen voraus, dass jemand im richtigen Moment daran denkt; keiner von beiden bringt einen Auslöser mit | `Feld E`, 2026-08-26, beim Öffnen des Closeouts der **siebten** Kaskade (Kit `2.13.1`, Linux, bash-Bahn, Flutter/Dart mit SQLite, Abo-Auth, Ledger seit der ersten Kaskade lückenlos geführt). Das Ledger hatte für diese Kaskade keine `architekt`-Zeile, obwohl der Plan zwei Tage zuvor ausgehärtet und committet war. Die Suche nach dem Grund förderte einen **zweiten** Fall desselben Tages zutage. **Gemessen, nicht geschätzt:** Sitzung A (Nachlauf zur vorigen Kaskade — zwei Handprüfungen am Gerät, ein Hilfsskript auf echte Exit-Codes umgebaut, zwei Meldungen ans Kit) **36,22 USD**; Sitzung B (Aushärtung der nächsten Kaskade — Prototyp-Abgleich und Plandokument) **7,68 USD**; zusammen **43,90 USD** Abo-Gegenwert, die nie im Ledger standen. Beide Sitzungen waren regulär, produktiv und haben committet — keine hat gebucht. **Gerettet wurde der Betrag nur durch einen Zufall:** `sitzung-messen` liest benannte Transkripte, und die zwei Dateien lagen noch da. Der Regelfall ist ein anderer — ohne Argument liest das Werkzeug das **zuletzt geänderte** Transkript, und das ist beim nächsten Closeout ein drittes. Reiht sich in die Grössenordnung aus `BL-193` ein: dort **10,65 USD** und **39 %** der Architektenkosten einer Kaskade, frühere Aushärtungen desselben Projekts zwischen **8,7 und 34,8 USD**. **Lokal nichts gepatcht**, ausdrücklich mit Begründung: Der Fund steckt im Briefing, also im Kit; ein lokaler Eingriff hätte die bekannte Verfallszeit beim nächsten `--update` — Meldung: `plans/meldungen/2026-08-26-eine-sitzung-ohne-closeout-hat-keinen-ausloeser-der-sie-zum.md` (nachverlinkt 2026-10-03, `BL-268`) | **erledigt 2026-08-28 — Teile (1) und (2); der Rest wurde `BL-193` Weg (2).** **(1)** `ledger_pruefen()` P1 stuft eine **nummerierte** Kaskade mit `ralph`-Zeile und ohne `architekt`-Zeile jetzt als **Warnung** ein — benannte Kaskaden bleiben Hinweis, dieselbe Unterscheidung und derselbe Grund wie in `BL-14`. **Gebuendelt, nicht je Kaskade:** Ein gewachsenes Feld-Ledger, in dem der Architekt nie gebucht hat, erzeugt EINE Warnung mit Zahl und namentlich genannten Kaskaden statt N dauerhaft unaufloesbarer — die Falle aus `BL-14` war von Anfang an mitgebaut. Die Wirkung kommt vom Kontostand, der ausschliesslich `[WARNUNG]` zeigt: derselbe Filter auf **beiden** Bahnen, und genau darum entscheidet die Schwere zwischen unsichtbar und sichtbar. **(2)** Der Kostenabschluss der Sitzung haengt jetzt als **letzter, kopierfertiger Schritt** an der Scharfschalt-Sequenz — einer Pflicht-Ausgabe am Ende JEDER Aushaertung. Damit haengt er an einem **Ereignis** statt an einer Erinnerung. Zwei Befehle, weil der Betrag erst gemessen werden muss; die `BL-165`-Regel wird ausdruecklich **nicht** ersetzt (sie sagt das Warum, die Sequenz das Wann). Regressionstest `test_bl197_architekt_fehlt_ist_eine_warnung.py`, **13 Faelle** — darunter die vier Gegenproben, die der Eintrag woertlich verlangt, jede einzeln zurueckgedreht: eine von sieben ergibt GENAU EINE Warnung mit der 7 namentlich · ein vollstaendig gebuchtes Ledger **schweigt** · `post-7` bleibt Hinweis · sechs von sieben ergeben EINE Warnung, nicht sechs. Dazu die Bahn-Gegenprobe an der Quelle (beide `team-status`-Filter). **Gegenprobe gefahren:** gegen den alten Stand fallen 4 von 10 Faellen in Teil (1) und 3 von 3 in Teil (2); die uebrigen sind die Gegenrichtungen und muessen beidseitig gruen bleiben. **Vier bestehende Faelle mitgezogen** (`test_bl13` dreimal, `test_bl46` einmal): Ihre Fixtures trugen eine nummerierte Kaskade ohne Architekt-Zeile und behaupteten `rc == 0` nur nebenbei — sie pruefen P2/P3 und bekommen die Zeile jetzt, damit sie das pruefen, was sie meinen. **Was offen bleibt:** `BL-193` Weg (2), der Lueckenfinder — er kostet eine Formataenderung am Ledger und ist erst jetzt sinnvoll zu entscheiden, weil Teil (1) einen guten Teil seines Nutzens ohne das Format holt |
| BL-196 | **Die Abgleichsablage aus `BL-178` bleibt liegen, und niemand sagt, dass sie weggeworfen werden darf.** Beide Installer rendern für den Block „Bitte von Hand abgleichen" die Kit-Fassung der abweichenden Dateien in ein Wegwerf-Verzeichnis (`$TMPDIR/team-kit-abgleich-*`) und nennen im Hinweis den Vergleichsbefehl darauf. Aufgeräumt wird **nur, wenn nichts abweicht** (`install.ps1`, `$abgleich -eq 0`); weicht etwas ab — und bei `CLAUDE.md` ist das laut demselben Block ausdrücklich der **Normalfall** —, bleibt das Verzeichnis stehen. Das ist so gewollt: Der Anwender soll den genannten Befehl noch ausführen können. Nur endet die Zusage dort. **Kein Satz sagt, dass die Ablage danach entbehrlich ist**, kein Lauf entfernt eine ältere, und der Hinweis nennt sie nicht als temporär — geprüft: In `install.sh` und `install.ps1` kommt keine Formulierung über Aufräumen oder Löschen vor. **Gemessen, nicht vermutet:** Nach einem Arbeitstag mit Selbsttest-Läufen und Update-Proben lagen **elf** solcher Verzeichnisse in `%TEMP%` (36–60 KB je Stück, also kein Platzproblem — ein Ordnungsproblem). **Warum das trotzdem zählt:** Ein Verzeichnis, dessen Lebensdauer niemand benennt, wird entweder nie gelöscht oder im falschen Moment — nämlich bevor der Anwender den Vergleich gefahren hat. Beides ist vermeidbar, und die Bauart ist dieselbe wie bei `BL-44`: ein Hinweis, der eine Handlung ankündigt, ohne ihren Rahmen zu nennen. **Eine zweite Hälfte, und sie gehört zur Gattung von `BL-145`:** `kit-test.sh` räumt seine eigenen Abgleichsablagen nach jedem der beiden Update-Läufe ausdrücklich weg (Zeilen ~538 und ~603, mit einer Schranke gegen einen leeren Pfad); `kit-test.ps1` tut das **nicht**. Der pwsh-Selbsttest hinterlässt damit je Lauf mindestens ein Verzeichnis — bei einem Lauf, der ohnehin eine Stunde dauert und deshalb wiederholt wird, summiert sich das | Kit, 2026-08-26 — beim Aufräumen nach den `BL-145`-Läufen aufgefallen. Nicht aus dem Betrieb, sondern beim Nachsehen, was die Läufe in `%TEMP%` hinterlassen hatten: elf `team-kit-abgleich-*` neben drei `team-kit-test-*`. Die drei Selbsttest-Ordner sind erklärt (sie bleiben bei einem **roten** Lauf absichtlich zur Ansicht liegen, so steht es in der Schlusszeile); die elf anderen sind es nicht | **erledigt 2026-08-28 — Teile (1) und (2), Teil (3) bewusst nicht.** **(1)** Beide Installer sagen jetzt, WAS die Ablage ist (*„eine KOPIE zum Nachlesen im Temp-Bereich, kein Teil deines Projekts"*) und stellen den Loeschbefehl kopierfertig daneben — `rm -rf` bzw. `Remove-Item -Recurse -Force`, je in der Schreibweise IHRER Bahn; ein `rm -rf`, das Windows nicht kennt, waere die Bauart `BL-44` ein zweites Mal. **(2)** `kit-test.ps1` raeumt seine eigenen Ablagen weg wie `kit-test.sh` — mit derselben Schranke gegen einen unerwarteten Pfad UND mit der Gegenrichtung: Wird nichts erkannt, faellt der Schritt rot, statt still nichts zu tun und gruen auszusehen. **(3) NICHT gebaut**, und der Eintrag sagt es selbst (*„erst danach, und nur wenn es sich lohnt"*): Dass ein Update die Ablage des vorigen entfernt, kostet Zustand ueber Laeufe hinweg und loest ein Problem, das (1) und (2) bereits kleinhalten. Regressionstest `test_bl196_abgleichsablage_hat_ein_ende.py`, 12 Faelle auf beiden Bahnen — darunter die Gegenrichtung, dass die Ablage NICHT vorzeitig geloescht wird (sie ist die einzige Stelle, an der die Kit-Fassung sichtbar ist, `BL-4`). Gegenprobe gefahren |
| BL-169 | **`src/` + `tests/` als ausgelieferte Ordner-Defaults machen Reproducer-Tests in jedem Stack mit paketgebundener Testsuche unausführbar — und zwar stumm.** `bootstrap/team.config.sh` belegt `TEAM_PRODUKTIVCODE` mit `src/` und `TEAM_TEST_ORDNER` mit `tests/` vor. Das trägt, solange der Testläufer die Dateien am **Pfad** findet (pytest). Es trägt **nicht**, sobald er sie am **Paket** findet: Dart/Flutter sammelt ausschließlich innerhalb des Pakets und ausschließlich unterhalb von `test/`; liegt das Paket unter `src/`, liegt der vom Kit vorgesehene Testordner **außerhalb** davon. Dieselbe Bauart bei Cargo (`tests/` relativ zu `Cargo.toml`), Go (Paketverzeichnis) und Gradle (`src/test/`). **Die zweite Hälfte ist vom Ordner unabhängig und wiegt schwerer:** Der Läufer nimmt nur Dateien mit einem bestimmten Namensmuster — `_test.dart` bei Dart, `_test.go` bei Go. Die Konvention des Kits lautet `tests/test_hm<nr>_<stichwort>.py` und steht wörtlich in `bootstrap/CLAUDE.md.vorlage` (Fund-Format **und** der Absatz zur Benennung nach der Fund-Nummer), in `bootstrap/beutebuch.md` und in `geteilt/prompts/rolle-harry.md`/`rolle-marv.md`. Buchstabengetreu auf Dart übertragen ergibt das `test_hm36_foo.dart` — einen Namen, den der Läufer ignoriert. **Folge in beiden Hälften identisch:** Franks regelkonform abgelegter Reproducer wird nie ausgeführt, der Smoke-Test bleibt grün, das Beutebuch zeigt einen Fund mit Reproducer, geprüft wird nichts. Das ist derselbe Schaden wie `BL-15` (Backtick-Regel) und `BL-28` (`strict`-Marker), nur eine Ebene tiefer: Dort war der Test da und stumm markiert, hier wird er gar nicht erst gefunden. **Nicht betroffen ist der Extraktor:** `DATEI_RE` in `team/tools/beutebuch.py` akzeptiert jede Endung und hat den umgestellten Dart-Pfad im Lauf korrekt als `test/hm6_stichwort_test.dart` erkannt — der Substanz-Anker trägt, allein die Vorgabewerte und Beispiele tragen nicht | `Feld E`, 2026-08-23, vom Architekten beim Aushärten der **ersten** Kaskade gefunden — durch Lesen der Kopplung zwischen Konfiguration und Testläufer, **bevor** ein Lauf startete. Dasselbe Zeitfenster wie `BL-149`: Sobald ein Projekt seine Ordner einmal richtig gesetzt hat, ist der Default für immer unsichtbar, und ein laufendes Projekt kann den Fehler gar nicht mehr erleben. Getroffen wird ausschließlich der Erstlauf | **erledigt 2026-08-28 — beide Wege, wie der Eintrag sie verlangt (*„Beides zusammen, nicht eines davon"*).** **(1) Der erkannte Stack:** Beide Installer halten die Interview-Antwort `TECH_STACK` gegen den Testordner und melden den Widerspruch — Dart/Flutter, Cargo/Rust, Go und JVM/Gradle, je mit den ueblichen Ordnern UND dem Namensmuster (`<stichwort>_test.dart`, `_test.go`). **GEMELDET, NICHT REPARIERT**, und die Meldung sagt das selbst: Der Stack steht als freie Prosa da, ein Installer, der daraus stillschweigend Ordner umschreibt, raet — und ueberschriebe womoeglich eine bewusste Antwort. Dieselbe Entscheidung wie in `BL-200`. Die Meldung nennt auch die **stumme Folge**, denn daran haengt der Wert des Eintrags: Franks Reproducer wird nie ausgefuehrt, der Smoke-Test bleibt **gruen**, das Beutebuch zeigt einen Fund mit Reproducer. **(2) Der unerkannte Stack:** Die Kopplung steht jetzt im Kommentar am `TEAM_TEST_ORDNER` beider Konfigurationsvorlagen — Pfadsuche gegen Paketsuche, mit denselben vier Gattungen und dem Namensmuster als zweiter, schwererer Haelfte. **End-zu-end gefahren, nicht nur getestet:** frische Installation mit `TEAM_INIT_TECH_STACK="Flutter Dart sqlite"` und den Vorgabewerten — die Meldung erscheint mit `lib/`, `test/` und `<stichwort>_test.dart`. **Und die Gegenrichtung**, ohne die es keine Gegenprobe ist: `"python3 tkinter sqlite"` und `"TypeScript React Vite"` erzeugen **null** Meldungen — ein Waechter, der immer anschlaegt, ist keiner (`BL-14`). Regressionstest `test_bl169_paketgebundener_stack.py`, **11 Faelle**, alle elf fallen gegen den alten Stand. **Was bewusst offen bleibt, und der Eintrag verlangt es ausdruecklich:** die Gegenprobe am **LAEUFER** — eine frische Installation fuer einen paketgebundenen Stack, in der der konfigurierte Smoke-Test die Reproducer-Datei nachweislich AUSFUEHRT. Sie braucht Dart, Cargo oder Go auf dem Wirt; auf dieser Maschine liegt keiner davon. Bis dahin ist die Kopplung **benannt**, nicht **bewiesen** |
| BL-207 | **Die Auflage „Smoke-Test im Vordergrund“ ist nicht erfuellbar, sobald die Suite laenger laeuft als die Vordergrundgrenze des Werkzeugs (120 s) — und die BL-41-Selbstpruefung stellt dann einen ZWEITEN Lauf daneben.** Jede Suite waechst; ab dem Tag, an dem sie die Grenze reisst, laeuft jede bauende Rolle regelmaessig in den vierten Ausgang. **Zweiter, gefaehrlicherer Befund:** Die `BL-41`-Selbstpruefung startet den Verifikationsbefehl bedingungslos ein zweites Mal, ohne zu pruefen, ob bereits ein Lauf laeuft. Zwei gleichzeitige Testlaeufe kollidieren (Datenbankdateien, Ports, App-Nutzerverzeichnisse) — die Selbstpruefung meldet **ROT** fuer einen Baum, der allein gefahren gruen ist, und schickt den Menschen per `BL-61`-Text ausdruecklich auf die falsche Faehrte (Testaufbau). Wer ihr glaubt und neu baut, wirft bezahlte, fertige Arbeit weg | Feld B, 2026-08-28, Closeout einer Kaskade — **gemessen, nicht vermutet**: In EINEM Lauf dreimal getroffen, woertlich im Feld `result` der Logs (Bau-Rolle letzte Stufe, Fixer-Versuche 1 und 2 desselben Fundes), zusammen **4,9480 USD** = 32 % der Rollenkosten des Laufs. Die beiden Fixer-Versuche wurden per Rollback verworfen und als Fehlversuche gezaehlt, obwohl der Fix inhaltlich fertig war; der erfolgreiche dritte Versuch unterscheidet sich sachlich nicht vom ersten. Suite dort 149-220 s, allein gefahren gruen (199 passed) | **erledigt 2026-08-28 — beide vorgeschlagenen Richtungen gebaut.** Meldung liegt: [`2026-08-28-die-suite-ist-laenger-als-die-vordergrundgrenze-der-bauenden.md`](meldungen/2026-08-28-die-suite-ist-laenger-als-die-vordergrundgrenze-der-bauenden.md). **Verhaeltnis zu `BL-201`:** Dieselbe Bauform, aber `BL-201` hat sie zweimal mit einer **schaerferen Auflage** beantwortet — dies ist der Beleg, dass Schaerfe nicht hilft, weil es kein Disziplinproblem ist. Eine Auflage, die die Rolle nicht einhalten KANN, erzeugt genau das Verhalten, das sie verbieten soll. `BL-204`/`BL-205` grenzen an, treffen aber die Bedienbarkeit der Fixphase. **(1) Die Auflage traegt jetzt eine Zahl:** `TEAM_SMOKE_TEST_TIMEOUT` (Default **600 s**) steht in beiden `team.config.*` **und** hat einen Bibliotheks-Default — nach `BL-200` die „gnaedige" Klasse, ein bestehendes Projekt bekommt sie beim Update nicht als Leerwert. Genannt wird sie im **Prompt**: in `SMOKE_ZEILE` (Ralph) und **in `SMOKE_SUFFIX`**, dem einzigen, was Frank ueber den Smoke-Test liest — genau die Luecke, die den haerter betroffenen der beiden Rollen traf. Dazu die Regeldatei-Vorlage und das Regel-Inventar. **(2) Die Selbstpruefung stellt keinen zweiten Lauf mehr daneben:** `team_smoke_parallel_lauf` erkennt einen laufenden Verifikationslauf an der Prozesstabelle (`Win32_Process` bzw. `ps -eo args=`), meldet **UNBEKANNT statt ROT**, laesst den `BL-61`-Text weg und startet den zweiten Lauf gar nicht erst; die gefundene Kommandozeile steht in der Meldung, damit ein Fehlalarm in einem Blick erkennbar ist. Ist die Prozesstabelle nicht auswertbar (die MSYS-`ps` von Git for Windows kennt kein `-o`), bleibt es beim bisherigen Verhalten — **lieber keine Erkennung als eine falsche**; Windows wird ueber die pwsh-Bahn bedient, dort traegt `Win32_Process` die Kommandozeile. Regressionstest `test_bl207_vordergrund_zeitlimit_und_paralleler_lauf.py` mit **beiden** Gegenrichtungen (roter Baum bleibt rot samt `BL-61`, gruener wird weiterhin quittiert). Gegenprobe gefahren: gegen den alten Stand fallen acht Faelle auf beiden Bahnen. **Was BL-201 davon mit abtraegt:** Punkt (b) der Nachtrags-Messung (Frank kennt die Auflage nicht) ist damit geschlossen. Offen bleibt dort, dass `harry`/`marv`/`axel` die Auflage in ihren Briefings weiterhin nicht nennen |
| BL-208 | **Von den drei Zahlen-Gattungen, die das README ueber sich selbst behauptet, prueft `kit-test.ps1` nur zwei — die Dateizahl liest es aus dem Installer-Log und DRUCKT sie bloss.** `BL-198` Teil (3) hat den README-Schritt auf die pwsh-Bahn gebracht (Schritt 5/9) und dort zwei Gattungen geschlossen: Testfaelle und Testdateien. Die dritte, die Zahl der ausgelieferten Dateien, bleibt ungeprueft: `--dateien` kommt in `pwsh/kit-test.ps1` **nullmal** vor, in `bash/kit-test.sh` dreimal; die pwsh-Fassung zieht die Zeile `Fertig — <N> Dateien geschrieben` aus dem Log und gibt sie als Erfolgsmeldung aus (`kit-test.ps1:215-217`), ohne sie gegen das README zu halten. Die bash-Fassung haelt sie inline dagegen und bricht ab (`kit-test.sh:230-240`). **Damit ist `BL-198` genau um die Gattung unvollstaendig, die den Eintrag ausgeloest hat** — eine Zahl, die niemand nachrechnet, veraltet lautlos. **Zweiter Befund, dieselbe Wurzel:** Die Zahl der Testfaelle ist **koerperabhaengig**. In der Kit-Ablage sind es 1054, in einer frischen Installation 1053; die Differenz ist genau ein Fall, `test_kit_pruefer_ueberlebt_eine_cp1252_ausgabe` ist ueber `geteilt/kit-*.py` parametrisiert (zwei Pruefer im Kit, in einer Installation gibt es `geteilt/` nicht und der Rueckfallwert `("(keiner)",)` liefert einen Parameter). Beide Selbsttests messen die INSTALLATION und haben damit recht; das README trug die KIT-Zahl. Nirgends steht, dass die beiden Koerper verschieden zaehlen — wer von Hand nachmisst, misst im Kit und liegt um eins daneben | Kit, 2026-08-28 — beim Nachholen des ausstehenden `bash bash/kit-test.sh` (der Absatz „Faellig auf der bash-Maschine"). **Gemessen, nicht vermutet:** Der Lauf brach zweimal ab, bevor er Stufe 3 erreichte — einmal an der Dateizahl (README 169, Installation **175**; sechs Dateien seit dem letzten Commit dazugekommen, kein Waechter hat angeschlagen), einmal an der Testfallzahl (README 1054, Installation **1053**, an vier Stellen). Beide Zahlen waren am Vortag auf der pwsh-Bahn gruen gemeldet worden | **erledigt 2026-08-28 — beide Teile, am selben Tag wie der Fund.** **(1)** `kit-test.ps1` liest die Dateizahl des Installers jetzt als ZAHL (`$GeschriebenIst`) und reicht sie als `--dateien` an den Pruefer durch — dieselben drei Gattungen wie auf der bash-Bahn, an EINER Stelle statt an zwei. Dazu die Gegenprobe, die den Zusatz erst gueltig macht (verfaelschte Dateizahl muss rot werden), und die Falle, die der Fix selbst aufgestellt haette: Ist die Zahl nicht lesbar, sagt der Schritt das **laut** (`UNGEPRUEFT (BL-208)`), statt weniger zu pruefen und gruen auszusehen. **(2)** Die Schlusszeile des Pruefers nennt jetzt den **Massstab**, nicht nur die Gattungen: *„die Selbsttests messen an einer frischen INSTALLATION, nicht an der Kit-Ablage — die beiden zaehlen verschieden"*. Ein Satz, der diesen Eintrag ueberfluessig gemacht haette. Mit der Gegenrichtung: Bei einem Aufruf OHNE Zahlen erscheint der Satz **nicht** — sonst behauptete er eine Messung, die nicht stattgefunden hat, also `BL-198` eine Zeile tiefer. Regressionstest `test_bl208_dateizahl_auf_beiden_bahnen.py`, **7 Faelle**; gegen den alten Stand fallen **alle sieben**. **Was diese Faelle NICHT leisten und was deshalb offen bleibt:** Sie pruefen den QUELLTEXT beider Selbsttests gegeneinander — die Bauform, mit der `BL-178` seinen Gleichstand haelt. Der end-zu-end-Beleg der pwsh-Bahn braucht PowerShell 7 auf demselben Wirt und steht im Absatz „Faellig auf der bash-Maschine" neben der `BL-178`-Gegenprobe und der Wurzel-Code-Pruefung aus `BL-155` |
| BL-209 | **`kaskade_beginn()` sucht die Plandatei einer Kaskade in einem verdrahteten Ordner `plans/` — obwohl `TEAM_PLAN_ORDNER` im Aufnahme-Interview abgefragt wird.** `geteilt/tools/kosten.py` baut sein Suchmuster aus zwei Literalen: dem Ordner `"plans"` und dem Dateinamen-Praefix `"ralph-kaskade-"`. Der Ordner ist aber konfigurierbar; das Interview fragt ihn ab, beide `team.config.*` fuehren ihn, und ein Projekt darf dort `team-plans/` oder `docs/plaene/` antworten. **In jedem solchen Projekt findet die Suche NIE eine Plandatei.** Und das ist kein Fehler, sondern **Schweigen**: `kaskade_beginn` gibt dann `None` zurueck, und `None` ist an dieser Stelle ein gueltiger Wert — eine benannte Kaskade hat keine nummerierte Plandatei, ein frisches Projekt gar keine. **Zwei Waechter stuetzen sich darauf und hoeren still auf zu arbeiten:** der Zeitraum-Abgleich aus `BL-45` (er faengt einen Lauf, der ZWISCHEN zwei Kaskaden liegt und sonst falsch beschriftet gebucht wird — im Feld 4,2560 USD) und die P1b-Pruefung aus `BL-27` (unarchivierte Logs, die aelter sind als der Kaskadenbeginn — im Feld 33,89 USD). Beide melden dann nichts mehr, und „nichts gemeldet" liest sich wie „nichts gefunden". **Dieselbe Gattung wie `BL-131`:** eine Maschinen- bzw. Projekteigenschaft als Literal im Werkzeug | Kit, 2026-08-28 — beim Bauen von `BL-202` gefunden. Nicht gesucht: Der Eintrag behauptet, keine Mechanik haenge am Dateinamen-Praefix; beim Nachzaehlen der Fundstellen fiel der Ordner daneben mit auf. **Am Verhalten gemessen, nicht vermutet:** vier Kombinationen aus Praefix und Ordner durch `kaskade_beginn` gefahren — gegen den alten Stand liefert genau EINE einen Zeitstempel (`plans/ralph-kaskade-…`), die anderen drei `None` | **erledigt 2026-08-28, zusammen mit `BL-202`.** Neu ist `plan_ordner()` in `kosten.py`: Es liest `TEAM_PLAN_ORDNER` aus der Umgebung und faellt auf `plans` zurueck — dieselbe Bauart wie `erlaubte_domaenen()` zehn Zeilen darueber, und aus demselben Grund. Beide `team.config.*` **exportieren** den Wert jetzt (`export` bzw. `$env:`), genau wie `TEAM_DOMAENEN` daneben; ohne den Export nuetzt das Ableiten nichts. Das Praefix liegt in `PLAN_PRAEFIXE` an EINER Stelle statt als Literal (`BL-154`). **Gegenprobe gefahren** und in `test_bl202_plandatei_traegt_beide_praefixe.py` festgehalten: dieselben vier Kombinationen muessen jetzt ALLE einen Zeitstempel liefern — und die Gegenrichtung, eine benannte Kaskade (`post-20`) muss weiter `None` liefern, sonst datiert der Abgleich auf eine Datei, die die Kaskade gar nicht eroeffnet hat |
| BL-243 | **Es gibt kein lesbares Projektgedaechtnis — die Artefakte sind vollstaendig, und niemand kann sie lesen.** Gemessen im meldenden Feldprojekt nach dreizehn Kaskaden: `beutebuch.md` 3.755 Zeilen mit 67 Funden, `backlog.md` 56 Eintraege als Tabelle mit Zellen ueber 2.000 Zeichen, 12 Abschluss-Protokolle mit zusammen 4.635 Zeilen, 13 Plaene mit 4.449 Zeilen, `CHANGELOG.md` 1.220 Zeilen, 27 Kit-Meldungen — **rund 14.000 Zeilen foermlicher Dokumente**, alles korrekt, alles maschinennah. Und die einfachste Frage, die ein Mensch an ein Projekt stellt (was ist hier passiert, in welcher Reihenfolge, und was haben wir gelernt), ist daraus in vertretbarer Zeit NICHT zu beantworten — auch nicht vom Architekten, der das meiste davon geschrieben hat. Jedes Artefakt ist fuer seinen Zweck richtig gebaut: Das Beutebuch ist eine Zustandsmaschine, der Backlog eine Tabelle fuer `beutebuch.py`/`zitat-lint.py`, das Abschluss-Doc ein Nachweis. **Keines ist eine Erzaehlung, und die Summe erst recht nicht.** Es fehlt keine Datei — es fehlt eine SCHICHT. | Feld B, 2026-09-08, Kit 2.13.1, pwsh/win32, dreizehnte Kaskade. Belegt an drei Kostenstellen: der Wiedereinstieg jeder neuen Architekten-Sitzung (Arbeit des STARKEN Modells, je Sitzung neu bezahlt), die Uebergabe an Menschen (derselbe Sachverhalt musste an einem Tag dreimal neu formuliert werden — fachlich, kurz, fuer Uneingeweihte), und die Wiederholung von Fehlern (Lehren stehen verstreut in Fundbloecken und Backlog-Zellen und sind nur auffindbar, wenn man weiss, dass man sie sucht). Meldung: `plans/meldungen/2026-09-08-es-gibt-kein-lesbares-projektgedaechtnis-die-artefakte-sin.md` | **teilweise (2026-10-03) — der kleine Vorschlag ist gebaut, der große bewusst zurückgestellt.** Jedes Abschluss-Doc beginnt jetzt mit **Für Menschen**: zehn Sätze ohne Fachkürzel (Frage, gebaut, Überraschung, Kosten, offen) — im Architekten-Briefing und in der Vorlage. **Der große Vorschlag** (gesetzte Ausgabe je Kaskade unter `doku/tagebuch/`, Rolle `Raoul`) ist zurückgestellt, Entscheid unter der Freigabe des Owners. Sein Rohmaterial, die Sitzungsprotokolle, liegt seit dem 2026-10-03 im Projekt (`protokolle.py ablegen`, gebaut mit `BL-242`). Zurückgestellt bleibt er aus zwei Gründen: Eine nach außen zeigbare Ausgabe braucht zuerst eine Schwärzungs-Prüfliste, die es noch nicht gibt; und eine siebte Rolle liegt auf einer anderen Achse als die Befugnis am Code — der Einwand des Melders selbst. **Nächster Schritt:** eine Probeausgabe von Hand für eine abgeschlossene Kaskade; an ihr lassen sich Form, Aufwand und Prüfliste messen, bevor eine Rolle gebaut wird. Regressionstest `test_bl219_abnahme_gegenlesen_zielstand.py` |
| BL-247 | **Der Ledger bucht Dollar, gemessen werden Token — die Basis hat ein Verfallsdatum, das Messergebnis nicht.** `kosten.py sitzung-messen` zaehlt je Modell **fuenf** Groessen (`input`, `output`, `cache_read`, `cache_write_5m`, `cache_write_1h`) und druckt sie auch aus; in die Ledger-Zeile geht davon **eine** Zahl — der Dollarbetrag. Token, Modell und Preisstand sind nach der Buchung weg, die Umrechnung ist unumkehrbar. **Im Abo ist der gebuchte Betrag ohnehin schon eine Ableitung** (die Zeilen tragen den Vermerk *Abo-Gegenwert*, es ist niemandem etwas abgerechnet worden): Gebucht wird eine Bewertung von Token zu API-Preisen — die Messgroesse ist also laengst der Token, nur speichert das Format sie nicht. **Was das im Feld gekostet hat:** Der Kit-Basispreis fuer `claude-sonnet-5` stand mit 2.00 statt 3.00 USD/Mio Input — durchgehend 33,3 % zu niedrig (`BL-166`, `BL-211`). Mit Token als Basis waere die Korrektur eine **Neuberechnung** gewesen; mit Dollar als Basis ist jede vorher gebuchte Zeile dauerhaft falsch und **nicht nachrechenbar**. Dasselbe gilt fuer jede kuenftige Preisaenderung, und Preise aendern sich haeufiger als Ledger-Formate. **Zwei weitere Stellen:** Die Zeile nennt das **Modell nicht** — ein Modellwechsel ist im Kit ein Einzeiler (`TEAM_MODEL_LOOP`), danach vergleichen Kaskaden-Vergleiche stillschweigend Ungleiches; und der Abo-Gegenwert ist der einzige Wert, den das Kit ueber Abo-Nutzung ueberhaupt bilden kann, also der preislistenabhaengigste von allen. | Feld B, 2026-09-16, Kit 2.13.1, pwsh/win32, Bestandsprojekt nach der 22. Kaskade, Ledger mit 75 Zeilen ueber acht Wochen, Auth durchgehend Abo. **Entscheid des meldenden Strippenziehers, kein Fund einer Rolle.** Meldung: `plans/meldungen/2026-09-16-der-ledger-bucht-dollar-gemessen-werden-token-die-basis-hat.md` | **teilweise (2026-10-03) — Schritt 1 („schreiben") ist gebaut, Schritt 2 („rechnen") bleibt bewusst offen.** Eine gemessene Buchung legt im optionalen achten Feld der Zeile (`{"v":2,"quellen":[…]}`) je Buchung eine Quelle ab: Token je Modell und Sorte, die benutzten Basispreise, bei Sitzungen Transkript-Kennung und Fenster; `--rollen-abschluss` schreibt die Token aus `modelUsage` der Logs mit (die Cache-Erstellung dort als `cache_write`, weil das Log ihre Laufzeit nicht nennt). Die Dollarspalte bleibt die Summe, die `--budget` zählt. **Die harte Auflage, die Kennung:** Eine Zeile ohne das Feld ist dollargeboren, `zeilen_basis()` unterscheidet token/dollar/gemischt, Bestandszeilen werden nicht nachgerüstet; `--ledger-pruefen` nennt eine Zeile, deren Quellen ihre Dollarspalte nicht mehr ergeben (Handkorrektur). Vorschlag (3) steht jetzt als Regel in `doku/anhang-a.md`. **Offen:** (2) Dollar als Ableitung aus Token und datierter Preisliste — die Meldung selbst verlangt, damit zu warten, bis Schritt 1 im Feld Zeilen erzeugt hat, gegen die Schritt 2 prüfbar ist; (4) eine Pauschale für selbstgehostete Modelle (`TEAM_PREISE` nimmt schon heute einen Satz je Modell an, eine Pauschale ist das nicht); (5) die Auflösung bis zum einzelnen Aufruf — sie liegt im Rohlog-Archiv, nicht im Ledger. Regressionstest `test_bl247_ledger_traegt_die_messung.py`. Punkt (4) ist seit 2026-10-28 Teil von Skizze H (`roadmap-skizzen.md`): eine Kennung „lokal" statt einer Pauschale; entschieden am 2026-12-06 (Owner, wie empfohlen) als Feld `auth` `lokal` der ralph-Zeile, Sekunden und Token im Quellenfeld — **gebaut am 2026-12-06** mit Welle S1 (`BL-352`, im Archiv): `ralph-abschluss` setzt `auth` `lokal`, wenn alle Logs der Buchung lokal waren, sonst die Notiz „davon N Stufe(n) lokal", und schreibt je Programm-Stufe `stufen` (Weg, Sekunden, Token) ins Quellenfeld. Offen bleiben (2) und (5) |
| BL-340 | **Das Kit hat keinen Platz für eine Abnahme, die Laufzeitverhalten belegt — heute wartet dafür der Architekt mit dem teuersten Modell; im Feld lief sie zweieinhalb Stunden als Skript, und die Auswertung kostete 1,30 USD.** Bis Kaskade 14 fuhr der Architekt jede Abnahme selbst: Gegenlesung der Fixe mit Mutationsreihen (je rund 20 Minuten) und Serverläufe von 40 bis 150 Minuten; seine Sitzung wartete mit. In Kaskade 14 kostete er rund 390 USD Abo-Gegenwert, Bau und Prüfrollen zusammen rund 41 USD. In Kaskade 15 baute das Feld einen eigenen Loop außerhalb von `team/`: Ein Skript fährt Gegenlesung und Serverläufe ohne Modell und schreibt Auszüge, einen Lagebericht und Fragen mit Erwartung und Beleg; danach urteilt eine günstige Rolle nur lesend. Die erste Abnahme lief 2 h 30 ohne Handgriff; die Rolle brauchte 5 Minuten und 1,30 USD und beantwortete alle 15 Fragen mit Beleg. Verworfen wurde das Ergebnis trotzdem: Der letzte Docs-Commit der Fix-Phase trug ein BEL (`BL-327`, `BL-341`), die Suite am HEAD war rot, keine Mutation lief, und die Schlussprüfung urteilte über das ganze Repo statt über die Dateien der Rolle. **Bei der Triage eingeordnet, keine Dublette:** `BL-219` hat keine Laufzeit-Abnahme gebaut (Plankopf, Abnahme-Abschnitt im Abschluss-Doc, eine Frage an den Stakeholder, ausdrücklich ohne neue Rolle); `BL-300` prüft nur, ob das Ziel den gebauten Stand trägt; `BL-325` legt solche Proben beim Architekten fest. Von den sechs Vorschlägen ist (2) „Schlussprüfungen urteilen nur über das Geschriebene" im Kit schon Prinzip (`BL-205`, `BL-256`) und wird Auflage an den Bau von `BL-327`. (3) „Suite am HEAD grün als Vorbedingung" und (4) „Rot nur von neuen Testdateien verlangen" sind kleine Sätze im Gegenlesen-Block des Architekten — (4) aber nicht wörtlich, sonst fielen die Reproducer in Bestandsdateien heraus (`BL-216`). (5), ein Vertrag über exportierte Funktionen: pwsh exportiert heute alles, bash hat keine Modulgrenze. (6) ist Feldsache | Feld F, 2026-10-16, Kit 2.13.1, win32/pwsh, fünfzehn Kaskaden; Art: Idee. Meldung: `plans/meldungen/2026-10-16-abnahme-loop-eine-rolle-wertet-gegenlesung-und-serverlaeufe.md` | **teilweise (2026-12-05) — Teil A ist gebaut; Teil B kommt im Strang von Skizze H.** (A) Zwei Sätze im Gegenlesen-Block des Architekten: Die Gegenprobe gilt dem Reproducer-Fall und den neuen Fällen, ein angepasster Bestandstest in derselben Datei darf vor dem Fix grün sein, wenn der Fix-Bericht sagt, warum (`BL-216`); die Mutationsprobe läuft erst auf einer Suite, die am HEAD grün ist. Zwei NORM-Zeilen (`rolle-architekt`), Test in `test_bl219`, gegen den alten Stand rot. Stand der Triage: (A) Ohne Entscheidung baubar: (3) und (4) als Sätze im Gegenlesen-Block — die Gegenprobe gilt dem Reproducer-Fall und neuen Fällen, ein angepasster Bestandstest darf begründet grün sein, und vor der Mutationsprobe muss die Suite am HEAD grün sein. (B) Der Loop selbst ist eine neue Phase oder Rolle und damit eine Kaskade, keine Sitzungsaufgabe; vorher eine Skizze in `roadmap-skizzen.md`. Eine kleinere erste Stufe, ebenfalls Owner: ein Konfigurationsplatz nach dem Muster von `TEAM_ZIELSTAND_PRUEFUNG`, den die Vollautomatik am Ende ohne Modell fährt. Mit (B) entfällt (5). Seit 2026-10-28 ist (B) Teil von Skizze H (`roadmap-skizzen.md`, Frage 5), am 2026-12-03 entschieden: als Phase im Strang der Skizze, ohne neue Rolle |
| BL-354 | **Lokal oder entfernt je Rolle, jederzeit umschaltbar — und entfernte Modelle nur auf ausdrückliche Anweisung: die Auflage des Owners an die lokale Stufe.** Nach der ersten Stufe, die das lokale Modell gebaut hat, entschied der Owner die Endform: Die lokale Werkbank wird ein lokaler Teil des Kits. Wörtlich: „Wird ein lokaler Teil des Kits, das Kit soll skalierbar sein für den Benutzer und zwar jederzeit, im Sinne von welche Rolle wird 100% lokal und umgekehrt, oder auch nur 50% nach ermessen des Architekten, oder auch auf Zuruf des Benutzers spontan". Die offene Frage, ob „umgekehrt" ein Rückfall sein darf, beantwortet der Nachtrag: „die Nutzung entfernter Modelle wird dann nur mit expliziter Anweisung des Benutzers erfolgen, ggf mit Einrichtungsskript für bspw OpenRouter, Anthropic, OpenAI, etc. Abo oder Api, flexibel!" Scheitert eine lokale Rolle, übergibt sie an den Menschen, statt auszuweichen. **Bei der Triage eingeordnet:** Die Wahl gibt es heute nicht — jede Rolle ruft `team_claude()`, und die Auth-Auflösung kennt einen Anbieter: Abo zuerst, die API als automatischer Rückfall (Stakeholder-Entscheid 2026-07-10, `bash/lib.sh`). Skizze F (Codex neben Claude Code) stellt dieselbe Frage für eine zweite CLI und nennt vier Verträge, die jeder zweite Weg mitbringen muss: Ergebnis-JSON, Auth-Fallback, 429-Behandlung, `--permission-mode`. Für ein lokales Modell hinter einem Programm gelten sie anders — die Quittung ist dort Exit-Code und Commit (`BL-352`) | Feld H, 2026-10-28, Kit 2.13.1, win32/pwsh; Auflage des Owners mit Nachtrag. Meldungen: `plans/meldungen/2026-10-28-lokal-oder-entfernt-je-rolle-jederzeit-umschaltbar-auflage-d.md`, `plans/meldungen/2026-10-28-nachtrag-entfernte-modelle-nur-auf-ausdrueckliche-anweisung.md` | **teilweise (2026-12-07) — Ebene 1 ist für den Bau gebaut (Welle S1 von Skizze H, mit `BL-352`): die Vorgabe je Rolle, `TEAM_WEG_RALPH` in `team.config.*` (`entfernt` oder `lokal`); `gemischt` lehnt die Startprüfung bis dahin ab. Seit demselben Tag ist das Ziel das local kit, ganz lokal wie `Feld H` zuletzt (Entscheid des Owners, Wortlaut in Skizze H). Offen nach dem neuen Bauplan in `uebergabe-skizze-h.md`: die Prüfrollen (S2, mit `BL-364`), der Zuruf für einen Lauf und was „entfernt“ im local kit heißt (S3), der Architekt im Loop (S4), die Werkbank im Kit (S5), der Rückkanal (S6), der Berater (S7); danach `gemischt` und der ausdrückliche Rückfall vom Abo auf die API (Frage 1). Die drei Fragen vor S2 hat der Owner am selben Tag wie empfohlen entschieden: Frank lokal je Fund, der Fokus lokaler Sweeps aus dem `fokus`-Zaun des Plans, Exit 7 der Werkbank bei Frank und Axel wie Exit 46. **Welle S2 ist gebaut (2026-12-06):** Harry, Marv, Frank und Axel laufen bei `TEAM_WEG_<ROLLE>=lokal` über ihr Programm (`TEAM_PROGRAMM_<ROLLE>`, `programmstufe.py rolle`); das Kit prüft am Diff und am Beutebuch, bildet die Ausgänge ab und führt den Stand der Sweeps. **Welle S3 ist gebaut (2026-12-06), Ebene 3:** der Zuruf `--lokal`, `--openrouter` oder `--entfernt` an jedem Einstieg, für einen Lauf; „entfernt“ heißt im local kit der eigene Weg `openrouter`, dasselbe Programm über OpenRouter (Entscheid des Owners, wie empfohlen), `entfernt` bleibt die CLI; die Herkunft je Weg nennen Startprüfung, Kopfzeilen und `team-status`. **Welle S4 ist gebaut (2026-12-07):** der Architekt im Loop — ein Einstieg `architekt` mit `plan`, `aushaertung` und `abschluss` und dem Weg `TEAM_WEG_ARCHITEKT` (`entfernt` ist Claude in der Sitzung, dazu `lokal` und `openrouter`), je Verb ein Programm über dieselbe Naht wie die Rollen; die Programme committen nicht, jeder Lauf bucht sich sofort unter Kaskade N, und das Planformat des local kit ist Regel in Vorlage und Briefing (die drei Fragen vor S4 am selben Tag wie empfohlen entschieden; mit `BL-379`). **Welle S5a ist gebaut (2026-12-07):** die Werkbank des local kit, Verbgruppe (a) — der Bau samt Modellzugang — unter `geteilt/werkbank/`, installiert mit `install --lokal` (Entscheide des Owners vor S5: nur mit `--lokal`, `werkbank.toml` ohne `[wege]`, das ganze Kit auf Python 3.11). **Welle S5b ist gebaut (2026-12-07):** die Prüfrollen der Werkbank im Kit, mit den Pfaden aus der Konfiguration. **Welle S5c ist gebaut (2026-12-07):** der Architekt der Werkbank im Kit, mit der Sequenz des Kits und `abschluss` über OpenRouter. **Welle S5d ist gebaut (2026-12-07):** die Werkzeuge rund ums Modell samt Messstand, die Daten der Maschine unter `~/.werkbank/`; die Fenster-Messung bleibt in `Feld H` (`BL-383`). **Welle S6 ist gebaut (2026-12-07):** der Rückkanal als Pflicht — Startprüfung und `team-status` warnen bei einer geänderten Kit-Datei, der Closeout verlangt die Zeile „Kit-Meldungen dieser Kaskade“, mit `BL-378`. **Welle S7a ist gebaut (2026-12-07):** der Berater mit dem Vermittler, ohne Käfig. **Welle S7b ist gebaut (2026-12-07):** die Stützen ohne Modell (`stand`, `fakten`) und das Briefing des Beraters. **Die Probe an K44 lief (2026-12-07):** Der Ablauf besteht, der Inhalt hat zwei Lücken. **Welle S7c ist gebaut (2026-12-07):** die Nachbesserung aus der Probe — der Vermittler weist ab, wenn Cline in einem anderen Ordner offen ist, `fakten` nennt jeden Satz der Zeile Auftrag und den Angreifer eines Funds. **Die zweite Probe lief (2026-12-07):** Der Berater besteht; „Für Menschen“ vom Modell in `abschluss --lokal` trug eine falsche Zahl. Vor S7d entschieden: „Zahlen prüfen (Recommended)“. **Welle S7d ist gebaut (2026-12-07):** `abschluss` prüft die Zahlen in „Für Menschen“ gegen die Antworten 1 bis 5. **Die Probe an K44 besteht (2026-12-07):** Im Lauf von `abschluss --lokal` schrieb das Modell „Für Menschen“ im ersten Versuch, jede Zahl aus den Antworten. Welle S7 ist fertig, der Strang gebaut. Offen bleiben die Abnahme im neuen Feld des Owners (`Feld J`, angelegt am 2026-12-08; vorher lernt die Werkbank Bash, Welle S8 mit `BL-385`), danach `gemischt` und der ausdrückliche Rückfall vom Abo auf die API (Frage 1).** **offen — die Entscheidung steht, seit 2026-12-03 auch der Weg (Skizze H); gebaut ist nichts.** Vorschläge der Meldungen: drei Ebenen derselben Wahl — eine Vorgabe je Rolle in `team.config.*` (lokal, entfernt oder gemischt), je Stufe im Plan nach Ermessen des Architekten (im Feld: der Bauauftrag aus `BL-352`), auf Zuruf beim Start nur für diesen Lauf; entfernt nur, wenn eingestellt oder angewiesen; ein Einrichtungsskript je Anbieter, je mit Abo oder API. Triage: eine Skizze in `roadmap-skizzen.md`, die `BL-352` und `BL-354` zusammen trägt, mit `BL-247` Punkt 4 (die Kosteneinheit „lokal") und `BL-340` Teil B (eine Phase ohne Modell) als Teilen und mit ihrem Verhältnis zu Skizze F. Owner, vor der Skizze: ob „nur ausdrücklich" auch den heutigen automatischen Rückfall vom Abo auf die API betrifft — beide Wege sind entfernt, aber `BL-316` zeigt, was ein stiller Rückfall kostet; welche der drei Ebenen zuerst. Beide Fragen stehen seit 2026-10-28 als Fragen 1 und 2 in Skizze H (`roadmap-skizzen.md`), am 2026-12-03 entschieden: Der Rückfall vom Abo auf die API bleibt, wird aber ausdrücklich (das Einrichtungsskript fragt einmal); zuerst kommt die Programm-Stufe, ausgewählt über die Vorgabe je Rolle |
| BL-358 | **Die Betriebsbedingung des Menschen hat kein Netz — das Kit verlangt, dass der Stakeholder den Diff lesen *könnte*, und der Normalbetrieb baut genau diese Fähigkeit ab: kognitive Schuld.** Vorschlag des Owners am 2026-11-24: eine eigene Rolle gegen die kognitive Schuld (cognitive debt, abgeleitet von technical debt) im agentischen Arbeiten, ausdrücklich langfristig. Wörtlich: „Ich benötige eine dedizierte Rolle, die sich darum kümmert, mich zu fordern damit ich am Ball bleibe, eine Art Coach, wenn man so will." **Bei der Ausarbeitung nachgesehen:** Seit `BL-203` nennt das README nicht das Diff-Lesen als Betriebsbedingung, sondern die Fähigkeit dazu — *„ich könnte ihn nicht lesen"* ist der Fall, der nicht eintreten darf. Keine Regel der CLAUDE.md-Vorlage, kein Briefing und kein Werkzeug hält diese Fähigkeit instand oder misst sie. Der Normalbetrieb baut sie ab: *„ich lese den Diff nicht"* ist ausdrücklich erlaubt, und je besser die Tore fangen, desto seltener sieht der Mensch hin. Im Erfolgsfall verbraucht das Kit also die Voraussetzung, auf der es steht. Dieselbe Bauart wie `BL-219`, eine Stufe weiter: Dort prüfte nichts den Plan, hier prüft nichts die Fähigkeit des Menschen, der ihn abnimmt. **Keine Dublette:** „Für Menschen" aus `BL-243` ist ein Text zum Lesen, und Lesen erzeugt vor allem das *Gefühl* von Verständnis; die Abnahme aus `BL-219` prüft den Plan, nicht den Menschen; `.team-protokolle/` aus `BL-242` ist Rohmaterial, das keine Rolle von sich aus liest | Kit, 2026-11-24 — Vorschlag des Owners in einer Kit-Sitzung, keine Meldung; Art: Idee. In derselben Sitzung ausgearbeitet: die drei früheren Anläufe zu einer siebten Rolle gelesen (`BL-219`, `BL-243`, `BL-340`), die Verdrahtung einer Rolle an `Axel` gezählt | **offen — zuerst drei Entscheidungen des Owners, dann eine Probe von Hand, dann eine Skizze.** Ausgearbeitet, nicht entschieden. **Rolle, nicht Regel:** Gegen kognitive Schuld hilft nur, selbst zu antworten — abrufen, vorhersagen, erklären —, und dafür braucht es ein Gegenüber, das fragt, wartet und auswertet. Nicht der Architekt: Er hat Plan und Closeout geschrieben und prüfte nur, ob der Mensch seine Darstellung kennt (wer erklärt, prüft nicht — Finder ≠ Fixer, auf den Menschen angewandt), und seine Sitzung ist die teuerste im Kit (`BL-340`: in `Feld F` rund 390 USD Abo-Gegenwert für eine Kaskade). **Rechte:** read-only mit Guard, eigene Schreibzone; sein Gegenstand ist der Mensch, nicht das Produkt — bei `BL-243` der Einwand gegen eine siebte Rolle, hier ihr Zweck. **Netz:** Jede Frage trägt einen Anker (Commit, Datei:Zeile, Fund oder Stufe) und eine Musterantwort mit Beleg aus dem Code, nicht aus dem Abschluss-Doc. Den Anker prüft ein Programm nach dem Muster von `zitat-lint.py`, die Bewertung prüft der Mensch durch Widerspruch mit Beleg; damit reicht die Loop-Stufe. **Rhythmus:** einmal je Kaskade, nach dem Closeout und vor dem nächsten Plan; zwei kurze Aufrufe mit eigener Ledgerzeile. **Eine Runde:** (1) Auswählen ohne Modell — Hunks der letzten Kaskade, gewichtet nach Änderungsumfang und danach, wie lange zu dem Modul keine Frage mehr beantwortet wurde, dazu fällige Wiederholungen; (2) fünf bis acht Fragen in vier Sorten: *Diff lesen* (ein Hunk ohne Commit-Nachricht: was tut er, und warum?), *Vorhersagen* (was passiert, wenn …?), *Verorten* (wo wird entschieden, ob …? — maschinell prüfbar), *Begründen* (warum dieser Weg, warum wurde ein Fund als Rauschen eingestuft?); (3) Auswerten — erst die Antwort, dann die Auflösung mit Beleg. **Langfristig, ohne Modell:** eine Wiedervorlage nach dem Karteikasten-Prinzip (verfehlt: nächste Kaskade; getroffen: nach 2, 4, 8 Kaskaden) und ein Schuldkonto je Modul (der Commit, an dem zuletzt eine Frage dazu richtig beantwortet wurde; die Schuld sind die seither geänderten Zeilen) in `team-status` neben dem Budget — benannt als das, was es misst: wo nichts gezeigt wurde, nicht, was verstanden ist. **Leitplanken:** kein Tutor, die Lösung kommt erst nach dem Versuch; die Ergebnisse bleiben unversioniert im `.gitignore` wie `.team-protokolle/` — ein Verständniswert über eine Person ist eine Leistungsangabe, in einer Firma ein Thema für den Betriebsrat, und gehört nicht ins Repo; eine ausgelassene Runde bleibt sichtbar. **Später:** eine Handstufe — der Coach schlägt dem Architekten je Kaskade eine kleine Stufe aus dem Modul mit der höchsten Schuld vor, und die baut der Mensch selbst. **Was eine Rolle verdrahtet,** gezählt am 2026-11-24: `Axel` steht in 81 Dateien außerhalb von `plans/` und CHANGELOG, davon 47 Tests; „sechs Rollen" steht in 10 Dateien und im Banner; `test_stufe90_briefings.py` hält das 45-Zeilen-Limit nur für die Rollen im Tupel `ROLLEN`, eine neue Rolle ohne Eintrag dort fiele still heraus. Eine neue Rolle ist eine Kaskade, keine Sitzungsaufgabe. **Owner:** (1) Sperre oder Spiegel — startet der nächste Plan erst nach der Runde, oder wird ein Auslassen nur angezeigt? Vorschlag Spiegel: Eine Sperre erzeugt Antworten, die nur an ihr vorbei wollen, und das Schuldkonto sinkt aus dem falschen Grund; der Auftrag sagt allerdings „fordern", nicht „erinnern". (2) Fragebogen als Datei (zwei Aufrufe, nachlesbar, passt zur Bauform) oder Gespräch (echte Nachfragen, aber die zweite interaktive Rolle neben dem Architekten)? Vorschlag: erst der Fragebogen. (3) Nur der Code oder auch die Urteile des Menschen? Vorschlag: Beutebuch ja, `.team-protokolle/` nein (`BL-242`). **Nächster Schritt** wie bei `BL-243`: eine Probe von Hand — sechs Fragen mit Anker und Musterantwort zu einer abgeschlossenen Kaskade, Zeit und Treffer gemessen —, danach die Skizze in `roadmap-skizzen.md`. Name offen, Arbeitsname „Coach". **Reihenfolge** (Owner, 2026-12-03, Skizze H Frage 8): gebaut nach dem Strang von Skizze H, damit die Rolle die Wahl lokal oder entfernt von Anfang an hat; die Probe von Hand geht jederzeit |
| BL-364 | **Die Regeldateien des Kits sind für ein 32K-Fenster zu lang — `CLAUDE.md` allein belegt fast die Hälfte davon, mit dem Briefing des Architekten rund drei Viertel, bevor der Auftrag beginnt.** Das Projekt misst sein Wissen mit einem eigenen Werkzeug (Bytes durch 3, Grenze ein Viertel des 32K-Fensters, also 8.192 Token, dazu höchstens 20 Wörter je Satz). Gemessen: `CLAUDE.md` (Kit-Teil) 14.864 Token, `TEAM.md` 13.209, `rolle-architekt.md` 9.395, `rolle-ralph.md` 944. Für eine Rolle mit gehostetem Modell kostet die Länge Geld je Aufruf; für eine Rolle mit lokalem Modell auf einer Karte mit 16 GB entscheidet sie, ob Regeln und Auftrag zusammen ins Fenster passen. **Bei der Triage nachgemessen** an den Vorlagen, mit derselben Schätzung: `bootstrap/CLAUDE.md.vorlage` rund 14.900, `bootstrap/TEAM.md` rund 13.300, `geteilt/prompts/rolle-architekt.md` rund 9.400 Token, die fünf übrigen Briefings 500 bis 940. Eine Grenze gibt es nur für die Rollen-Briefings (45 Zeilen, `test_stufe90_briefings.py`); die Doku-Hygiene der Regeldatei verlangt, Herleitung und Historie auszulagern, nennt aber keine Länge, und die Vorlage trägt selbst viele Herleitungen. **Skizze H kennt den Befund** (Frage 4): Lokal braucht jede Rolle einen eigenen kurzen Auftrag, also zwei Texte je Rolle, die gleich bleiben müssen. Die Werkbank in `Feld H` gibt dem Modell kleine, feste Aufträge und lädt die Regeldatei nicht | Feld H, 2026-11-02, Kit 2.13.1, win32/pwsh, Greenfield, lokale Modelle mit 32K- und 64K-Fenster auf einer Karte mit 16 GB. Meldung: `plans/meldungen/2026-11-02-die-regeldateien-des-kits-sind-fuer-ein-32k-fenster-zu-lang.md` | **teilweise (2026-12-06) — mit Welle S2 entschieden, was lokal gilt; der Wächter kommt mit S5.** Die Prüfrollen laufen lokal über ihr Programm, und das lädt keine Regeldatei: Die Werkbank gibt dem Modell eigene kurze Aufträge (je Rolle eine Vorlage im Code, dazu der zugeschnittene Code), die Länge von `CLAUDE.md` und den Briefings bindet dort nichts. Eine Längengrenze für die Regeldateien braucht der lokale Weg damit nicht; für die entfernten Rollen bleibt die Länge eine Kostenfrage und läuft über das Regel-Inventar, ohne Geltung zu verlieren. **Offen:** der Wächter, der die kurze und die lange Fassung einer Rolle gegeneinander hält. Er braucht beide Texte im Kit — die kurzen liegen bis S5 (b, die Prüfrollen-Verben) in der Werkbank von `Feld H`; deshalb kommt er mit S5. **Vorher:** offen — gehört in den Strang von Skizze H, Welle S2 (die Prüfrollen lokal). **Nachgemessen am 2026-12-06** mit dem Schätzer der Werkbank: `CLAUDE.md` rund 17.000 Token, mit einem Rollen-Briefing rund 18.000, mit dem des Architekten rund 28.000. Das Hausmodell von `Feld H` hat zuletzt 72K (Auftragsgrenze von `bau` 57.344) und 44K-Turbo (28.672); ein 32K-Fenster gibt es dort nicht mehr. Die Prämisse „passt nicht“ trifft damit nur noch den Turbo, die Frage nach den zwei Texten je Rolle bleibt. In Aussicht ist nach dem Owner (2026-12-06) ein Qwen-3.8-Modell mit 262K-Fenster, auf einer anderen Maschine; programmiert wird vorerst gegen diese mit der Karte von 16 GB. Eine Längengrenze folgt deshalb dem gemessenen Fenster des Modells, das eine Rolle nutzt, nicht einer festen Zahl. Vorschlag der Meldung: eine Grenze je Dateiart (etwa ein Viertel des kleinsten Fensters, das eine Rolle nutzen soll), geprüft im Kit-Test; Herleitung und Historie aus `CLAUDE.md` wörtlich in ein Historien-Doc, wie es die Doku-Hygiene schon verlangt. Triage: Für den ersten Schritt des Strangs (die Programm-Stufe, nur der Bau) trägt die Länge nichts aus, das Programm lädt die Regeldatei nicht. Fällig wird sie im Schritt „Prüfrollen lokal" (Frage 4); dorthin gehört auch der Wächter, der kurzen und langen Auftrag einer Rolle gegeneinander hält. Eine Kürzung der Regeldatei für die entfernten Rollen ist davon unabhängig und läuft über das Regel-Inventar, weil sie keine Geltung verlieren darf. Owner: ob eine Längengrenze kommt und für welches Fenster. **Entscheid des Owners (2026-12-04): wie empfohlen** — im Strang entscheiden, beim Schritt „Prüfrollen lokal“. |
| BL-382 | **`sitzungen-pruefen` beginnt sein Fenster am Tag der ältesten Ledger-Zeile — trägt das Ledger nur Zeilen von heute, fällt eine Sitzung von gestern heraus, und die Startprüfung schweigt zu einer ungebuchten Aushärtung; `test_die_ungebuchte_aushaertung_wird_gewarnt` ist deshalb zwischen 0:00 und 0:05 rot.** Der Test bucht eine Sitzung (die Ledger-Zeile trägt `date.today()`) und legt die Aushärtung „vor fünf Minuten“ an. Nach Mitternacht liegt die Aushärtung noch auf dem Vortag, das Fenster (`seit`, Default der Tag der ältesten Ledger-Zeile) beginnt aber erst heute um 0:00 — sie ist kein Kandidat, und die Prüfung meldet nichts (Exit 0 statt 3). Im Feld trifft das ein Ledger, das nur Zeilen von heute trägt, also die erste Kaskade, wenn die erste Buchung nach Mitternacht fällt und die Sitzung davor endete — selten, aber eine Warnung, die ausbleibt. | Kit-eigener Fund, 2026-12-07, Linux, beim Nachweis von Welle S3 von Skizze H: `kit-test.sh` Schritt 8 lief um 0:01 und war allein an diesem Fall rot; derselbe Fall ist am Stand vor S3 (`2707c03`) um 0:03 ebenso rot und nach 0:05 grün. Am 2026-12-15 ebenso: Die Kit-Suite startete um 0:00:24 und war außer an diesem Fall an drei Fällen in `test_bl354_s4_der_architekt.py` rot (`test_eine_sitzung_unter_einer_anderen_kaskade_wird_nie_zum_buchen_vorgeschlagen`, `test_eine_planung_vor_dem_plan_commit_zaehlt_nicht`, `test_ein_programmlauf_verdeckt_die_ungebuchte_sitzung_nicht`), je Exit 0 statt 3; auch sie legen die Sitzung „vor fünf Minuten“ an. Um 9:13 waren alle vier grün, an jenem Stand ohne Änderung am Code | **offen — Prio niedrig, nur eine ausbleibende Warnung, kein Halt.** Vorschlag: Das Fenster beginnt einen Tag vor der ältesten Ledger-Zeile (oder am Fensteranfang ihrer Quellen, wo sie einen tragen); die Tests legen Buchung und Sitzung mit festen Zeiten an statt mit der Uhr, auch die drei in `test_bl354_s4_der_architekt.py`. Bis dahin starten Kit-Suite und `kit-test.sh` nicht zwischen 0:00 und 0:10 |
| BL-383 | **Die Fenster-Messung (`stresstest fenster`) gibt es nur in `Feld H` — sie braucht das Python-Paket von LM Studio, läuft nur unter Windows und nur mit einem festen Modell, und so kann die Werkbank des Kits nicht messen, wie viel Kontext ganz auf eine Karte passt.** `pruefstand/fenster.py` mit `messung.py` lädt das Modell in Leitern von Fenstergrößen, fragt kurz und lang und misst Ausgabe-Tempo, Einlesezeit und VRAM-Spitze. Dafür patcht es Interna des SDK (`lmstudio.json_api`), ruft `lms.exe` und `windll.kernel32` auf und liest die Schichten aus einer festen GGUF-Datei. Die Werkbank des Kits fährt das Skript nur, wo ein Projekt einen eigenen Prüfstand hat; sonst endet `stresstest fenster` mit Exit 3 und nennt diesen Eintrag. Die Einträge der Modelle (`lokal/…-64k`, `…-32k-turbo`) stammen aus diesen Messungen, für eine andere Karte gibt es keine | Kit-eigener Fund, 2026-12-07, Linux, beim Umzug der Werkzeuge in Welle S5d von Skizze H; Entscheid des Owners vor S5d, wörtlich: „Bleibt in Feld H (Recommended)“ | **offen — Prio niedrig, die Messung läuft in `Feld H`.** Vorschlag: die Messung über REST und `lms` (beide Bahnen), das Modell aus den Einträgen von `modellwahl`, die Grenze aus `nvidia-smi`; nachgewiesen an der echten Karte, mit Bescheid an den Owner vorher |
| BL-384 | **`team-status` nennt im Block „Wege“ den Architekten nicht — seit Welle S4 gibt es `TEAM_WEG_ARCHITEKT`, aber der Block geht nur die Rollen aus `TEAM_WEG_ROLLEN` durch (Bau, Harry, Marv, Frank, Axel).** In einem Projekt, das ganz lokal laufen soll, sieht der Mensch dort nicht, auf welchem Weg Plan, Aushärtung und Abschluss laufen. | Kit-eigener Fund, 2026-12-07, Linux, bei der Vorbereitung des ersten lokalen Projekts: Probeinstallation mit `install --lokal`, alle sechs Wege auf `lokal` | **offen — Prio niedrig, nur die Anzeige.** Vorschlag: eine Zeile „Architekt: <Weg> (<Quelle>)“ im Block, in beiden Bahnen, nach demselben Muster wie die Rollen |
| BL-386 | **Der Installer führt Cache-Ordner als Bestand der Schreibordner — `__pycache__` landet in `TEAM_TEST_ORDNER_BESTAND` und wird den Rollen als fremdes Eigentum genannt.** `bestand_eintraege` zählt jeden Eintrag im Ordner, auch einen, den Git ignoriert. In einem Python-Projekt mit Tests liegt `tests/__pycache__` fast immer da. | `Feld J`, 2026-12-08, Linux, beim Anlegen (vorher lief pytest im Gerüst) | **offen — Prio niedrig, nur Rauschen:** Die Rollen schonen den Ordner, sonst geschieht nichts. Vorschlag: Was Git ignoriert, zählt nicht als Bestand, in beiden Bahnen. |
| BL-387 | **Die Werkbank lernt pwsh — PowerShell als Sprache des Produkts unter Windows, wie Bash unter Linux (`BL-385`).** Der Owner, wörtlich: „Außerdem noch alles für Windows vorbereiten, Werkbank soll dort pwsh lernen, ins Backlog damit.“ Heute kennt die Werkbank als Sprache des Produkts nur Python, Bash lernt sie mit Welle S8. Für pwsh sind es dieselben Stellen: der Stack in `werkbank.toml`; je Stufe eine Datei `src/<name>.ps1`, die Vorlage als Codeblock `powershell`, geprüft mit dem Parser von PowerShell statt mit `bash -n`, bei `aendern` ganze Funktionen; `bau`, Planer, Aushärtung, Harry, Marv, Frank und Axel. Die Tests bleiben pytest und rufen `pwsh` als Prozess, so wie das Kit seine pwsh-Bahn testet. | Owner, 2026-12-08, beim Anlegen von `Feld J` (Linux) | **offen — Auftrag des Owners, seit 2026-12-16 die letzte Sprache (Owner, wörtlich: „PowerShell ganz hinten dran, Windows Maschine.“); S8 ist fertig (2026-12-08), vorher kommt die Probe nach `BL-394`. Entschieden 2026-12-08 (Owner), wörtlich: „Pwsh wird auf der Windowsmaschine integriert, nur zur Erinnerung, also nicht auf dieser hier.“ Probe und Welle laufen in einer Sitzung auf der Windows-Maschine; auf der Linux-Maschine kommt kein pwsh dazu.** S8 baut den Stack so, dass pwsh nur eine weitere Zeile ist (Endung, Zaun, Syntaxprüfung, Muster einer Funktion). Auf der Linux-Maschine fehlt pwsh: Was nur unter Windows geht, kommt als Punkt in [`windows-nachweis.md`](windows-nachweis.md). Vor dem Bau zu klären: pwsh auf der Linux-Maschine installieren oder blind bauen und unter Windows nachweisen. Mit der Welle kommen die Karten des Wissens je Sprache und die Mindestqualität im Bau, wie für Bash und Python in Welle S9 (`BL-397`, im Archiv): ein Ordner unter `geteilt/werkbank/wissen/` und ein Werkzeug in der Tabelle der Sprachen (etwa PSScriptAnalyzer). Das Feldprojekt dazu ist `BL-636`. |
| BL-393 | **Das Interview der Werkbank kennt Bash nicht als Stack und bietet PowerShell an, das die Werkbank noch nicht trägt.** `interview.STACKS` nennt python, csharp, typescript, java, kotlin, go, rust, cpp, powershell, dart und flutter; `GETRAGEN` ist (python, dart, flutter). Wählt der Mensch PowerShell, schreibt das Interview `stack = "powershell"` nach `werkbank.toml`, und `bau` endet mit „erlaubt sind python, bash, dart, flutter“. Bash fehlt, obwohl die Werkbank es seit Welle S8 baut, plant und prüft. Bash dazuzunehmen, änderte die Reihenfolge der Empfehlung; drei Tests aus `BL-9` halten sie fest. | Claude, 2026-12-08, beim Abschluss von Welle S8 | **offen — Entscheid des Owners.** Vorschlag: Bash als Stack und getragen; PowerShell bleibt, mit dem Hinweis, dass die Werkbank es erst mit `BL-387` trägt. |
| BL-398 | **Die Agenten-CLI löscht ihre Sitzungsprotokolle nach 30 Tagen — ein später Closeout misst den Nachlauf der Aushärtung nicht mehr, und `sitzungen-pruefen` meldet trotzdem „Keine Luecke“.** In `Feld B` kam der Closeout einer Kaskade 43 Tage nach ihrer Aushärtung. Die Ablage der Transkripte reichte nur noch 25 Tage zurück: Die CLI räumt sie nach ihrer Frist weg (in Claude Code `cleanupPeriodDays`, Vorgabe 30 Tage), und `protokolle.py ablegen` läuft laut Briefing erst zum Schluss des Closeouts. `sitzungen-pruefen` (`geteilt/tools/kosten.py`) prüft nur Transkripte, die noch da sind: Eine Ledgerzeile, deren Quelle auf ein fehlendes Transkript zeigt, bleibt stumm, auch wenn ihre Notiz einen Nachlauf ankündigt, und die Kopfzeile nennt als Fensterbeginn den ersten Ledgertag statt des ältesten vorhandenen Transkripts. Vorschlag der Meldung: `sitzungen-pruefen` hält die Quellen des Ledgers gegen die Ablage und meldet ein fehlendes Transkript; `protokolle.py ablegen` läuft am Ende jeder Aushärtung, als Teil der Selbstbuchung; Installer und `TEAM.md` nennen die Frist. Meldung: `plans/meldungen/2026-12-08-die-cli-loescht-sitzungsprotokolle-nach-30-tagen-ein-spaeter.md` | `Feld B`, 2026-12-08, Windows, pwsh-Bahn, Bestand mit rund vierzig Kaskaden, Architekt im Abo; im Closeout einer Kaskade 43 Tage nach ihrer Aushärtung. Ins Kit gekommen mit dem Zusammenführen am 2026-12-09 | **offen — Triage 2026-12-09 (Claude), beim Zusammenführen mit `origin`.** Betrifft das Standard-Kit (Architekt im Abo), nicht das local kit. Der Testfall steht in der Meldung: ein Ledger mit einer Architektenzeile, deren Quelle ein Transkript nennt, das es nicht mehr gibt; `sitzungen-pruefen` meldet sie und endet nicht mit „Keine Luecke“. |
| BL-407 | **Eine Stufe kann den Kopf eines Bash-Skripts nicht ersetzen — der Kopfkommentar des Einstiegs bleibt veraltet stehen.** Im Einstieg von `Feld J` steht seit dem Gerüst „Gerüst: Bisher zeigt das Skript nur seine Hilfe. Was es kann, legt Kaskade 1 fest.“ Für `bashteile` gehören Shebang, Kommentare und `set` zum Kopf, und der bleibt, wie er ist; in Python ersetzt ein Docstring des Moduls den alten. Die Karte „Gerüst“ sagt, die Übersicht von `plan` zeige die Kopfzeile. | wie `BL-404`, im Plan von Kaskade 1 nach Stufe 6. | **offen — nicht in S11.** Ein Teil `kopf`, den eine Stufe ersetzen kann, wie der Docstring in Python. |
| BL-409 | **Karten und Vorgaben setzen `sudo` voraus — auf Debian hat ein Nutzer oft kein sudo, und eine Zeile zum Kopieren mit `sudo` hilft ihm dann nicht.** In `Feld J` ist `sudo` installiert, der Nutzer aber nicht in der Gruppe `sudo`; root bekommt er mit `su`. Die Karte „Befehle zum Kopieren“ zeigt nur `sudo apt-get …`, und der Auftrag von Kaskade 1 sagte „was sudo braucht“. Plan 2 gab `sudo apt update && sudo apt upgrade` aus, Plan 3 `sudo apt list --upgradable`, was gar kein root braucht. Der Owner fragte dazu, wörtlich: „Mal abgesehen davon dass es garkein sudo hier in Debian gibt, wie kommen wir beim testen überhaupt an root Rechte? Ist das notwendig?“ | `Feld J`, 2026-12-09, beim Gegenlesen des dritten Plans; der Auftrag ist geschärft (`f385f53` in `Feld J`, Entscheid „su -c '…' (Recommended)“). | **offen — nicht in S12.** Die Karte „Befehle zum Kopieren“ zeigt `su -c` neben `sudo`; das Briefing des Beraters lässt ihn fragen, wie der Mensch root bekommt. |
| BL-412 | **Die Selbstprüfung in Bash lässt die Vorgabe eines Programms stehen — ein Test, der apt nicht ersetzt, ruft das echte apt der Maschine.** Seit S11b zeigt in der Wegwerf-Kopie die Vorgabe jeder Datei ins Leere, die eines Programms nicht, damit eine Attrappe vorn in `PATH` wirkt (Karte „Umgebung und Attrappen“). Im vierten Plan von Kaskade 1 rief der Test von Stufe 1 gegen die Vorlagen bis Stufe 6 das echte `apt list --upgradable` und las `updates: 6`, die wartenden Updates der Maschine. Rot war er nur, weil er genau eine Zeile verlangte; mit einer Zahl, die zufällig passt, wäre er grün gewesen. | wie `BL-410`, beim Gegenlesen. | **offen — nicht in S13.** Mit S13a startet dieser Test kein Skript mehr. Bis zu einem Weg im Kit fährt Claude beim Gegenlesen die Tests mit einer Wache für apt vorn in `PATH`. |
| BL-414 | **Eine Funktion namens `start` fällt in der Liste der Teile mit dem Startblock zusammen.** Der Schnitt in Bash nennt den Code nach der letzten Funktion `start`. Im fünften Plan von Kaskade 1 schrieb der Schnitt für Stufe 4 „funktion: status, start“ und „start ruft status auf“, und die Vorlage legte eine Funktion `start()` an und rief sie im Startblock. `bashteile.einsetzen` trennt beide richtig; `bashteile.code_namen` nennt aber nur einmal `start`. Eine Stufe, die nur die Funktion `start` ändert, gälte so für die Regeln aus S12a und S13a als Stufe mit Startblock. | wie `BL-413`, beim Gegenlesen der Vorlagen. | **offen — nicht in S14.** Ein Weg: Die Vorlage in Bash darf keine Funktion `start` anlegen, oder der Startblock bekommt im Schnitt einen Namen, den keine Funktion tragen kann. |
| BL-415 | **Ein Test, der ein Skript als Prozess startet, ersetzt nicht jede Quelle — und die Selbstprüfung merkt es nicht, wenn er nur den Exit-Code prüft.** Im sechsten Plan von Kaskade 1 startet der Test von Stufe 5 den Einstieg mit `status` ohne Attrappe; `status.sh` liest dann die echte `/etc/os-release` und ruft das echte apt (gefunden mit der Wache beim Gegenlesen). Der Test prüft nur, dass der Exit-Code nicht 2 ist. In der Selbstprüfung zeigte die Vorgabe der Datei ins Leere, `status.sh` endete mit Exit 1, und der Test war trotzdem grün; er setzt keine Variable, also schlug auch die Prüfung auf fremde Variablen nicht an. Die Karte „Tests mit pytest“ sagt: „Ein Test des Ablaufs setzt sie für jede Quelle des Skripts“; der Auftrag: „in den Tests ist jede Quelle eine Attrappe“. | `Feld J`, 2026-12-10, Linux, bash-Bahn: der sechste Lauf von `architekt plan` (lokal, 19:04 bis 19:27, Exit 0), beim Gegenlesen; der Plan blieb auf Entscheid des Owners. | **offen.** Ein Weg: Startet ein Test ein Skript als Prozess, setzt er jede Quelle der Skripte (`bashteile.quellen`) über ihre Variable, ein Programm auch über `PATH`; sonst ist er rot, ohne dass er läuft, wie bei `planer.ablauf_fehler`. Dazu `BL-412`, die Wache für Programme. |
| BL-416 | **Eine Vorlage weist einer Variable der Shell zu — `BASH_VERSION` wird überschrieben.** Im sechsten Plan von Kaskade 1 legt Stufe 1 `BASH_VERSION=""` als eigene Variable an, und Stufe 3 schreibt die Nummer aus `bash --version` hinein; der Test von Stufe 1 hält fest, dass sie nach `source` leer ist. Das Skript läuft, aber was `BASH_VERSION` liest, bekommt einen anderen Wert als die laufende Shell; `shellcheck` meldet es nicht. | wie `BL-415`. | **offen.** Ein Weg: `plan` weist eine Zuweisung oberster Ebene an einen Namen der Shell ab (`BASH_*`, dazu die Namen aus `bashteile.SYSTEM` wie `PATH`, `HOME`, `IFS`). |
| BL-417 | **Ein Fix der Fix-Phase schaltet `set -e` mit `set +e` in einer Funktion für das ganze Skript ab.** Im Bau von Kaskade 1 behob Frank (lokal) HM-6 — scheitert apt, bricht `status` ab — mit `set +e` am Anfang von drei Funktionen (`6facd0b` in `Feld J`). In Bash gilt `set` für die ganze Shell: Nach dem ersten Aufruf läuft das Skript auch dort weiter, wo es abbrechen soll. `shellcheck` meldet es nicht, die Tests sind grün. | `Feld J`, 2026-12-10, Linux, bash-Bahn: die Vollautomatik von Kaskade 1 (lokal, 20:28 bis 21:11), beim Gegenlesen. | **offen.** Ein Weg: Die Karte „Fehler“ sagt, wie ein Fehler einer Funktion beim Aufruf gefangen wird (`if ! …`), nie mit `set +e`; Frank bekommt die Regel mit, und eine Prüfung im Bau weist `set +e` in einer Funktion ab. |
| BL-418 | **Harry misst den Code an der Umschreibung im Fokus statt am Auftrag — ein Fund ohne Fehler geht an den Menschen.** Im Bau von Kaskade 1 meldete Harry HM-2: Die Hilfe schreibe „Systemstand: Version, …“ mit Doppelpunkt, die Naht im Fokus sage „Systemstand, Version, …“. Die Naht ist eine Umschreibung des Planers; Vorlage und Abnahmetest von Stufe 6 legen den Doppelpunkt fest, der Auftrag verlangt nur, dass die Hilfe den Befehl nennt. Frank scheiterte viermal am Abnahmetest, Axel sah die Ursache im Test, den nur der Architekt ändert, und der Fund ging an den Menschen; der Owner schloss ihn als „überholt“. | `Feld J`, 2026-12-10, Linux, bash-Bahn: die Vollautomatik von Kaskade 1 (lokal, 20:28 bis 21:11), beim Gegenlesen. | **offen.** Ein Weg: Die Vorgabe an Harry und Marv sagt, dass eine Naht zeigt, wo sie suchen, und der Vertrag im Auftrag und im Text der Stufe steht; ein Fund, der einem Abnahmetest widerspricht, nennt die Stelle im Auftrag. |
| BL-419 | **Ein Fund, den ein früherer Fix derselben Fix-Phase schon erledigt hat, geht an den Menschen.** Im Bau von Kaskade 1 beschrieben HM-5 und HM-7 denselben Abbruch wie HM-4: `grep` ohne Treffer unter `pipefail`. Frank behob HM-4 (`86f2c1b`); danach waren die Reproducer von HM-5 und HM-7 ohne Änderung grün, Frank endete mit Exit 6, und Axel eskalierte beide als „Ursache Fund“. Der Owner schloss sie als „erledigt (durch HM-4)“. | `Feld J`, 2026-12-10, Linux, bash-Bahn: die Vollautomatik von Kaskade 1 (lokal, 20:28 bis 21:11), beim Gegenlesen. | **offen.** Ein Weg: Ist der Reproducer eines Funds vor Franks erster Änderung grün, sucht die Fix-Phase den Commit, der ihn grün machte, und setzt „erledigt (durch …)“, statt über Axel an den Menschen zu gehen. |
| BL-424 | **Der Installer nimmt jeden Prüfbefehl still hin.** (1) Ohne Ordner sammelt `python3 -m pytest -q` aus der Wurzel eines Projekts alle Tests darunter, auch die des Kits unter `team/tests` und `team/werkbank/tests`: in einer frischen Installation mit `--lokal` 5493 statt der eigenen. Jeder Lauf des Prüfbefehls fährt sie dann mit; das kostet Minuten, und ein Fehler des Kits färbt den Prüfbefehl des Produkts rot. Das Howto (`doku/howto-lokal-mit-cline.md`) empfahl genau diesen Befehl. (2) Ein Tippfehler im Ordner: Beim Einrichten nach dem Howto stand `tests#` im Prüfbefehl (das `#` liegt auf der deutschen Tastatur neben Enter). pytest findet den Ordner nicht, jeder Lauf wäre rot. Der Fehler stand danach in sechs Dateien; zwei davon gehören dem Kit und stehen in seiner Prüfsummenliste (`BL-270`), das Projekt wurde neu installiert. | Claude, 2026-12-11: (1) beim Beheben von `BL-423`, (2) beim Gegenlesen der Einrichtung des nächsten Projekts. | **teilweise — das Howto ist korrigiert (Welle S15b, `6544368`):** Es nennt `python3 -m pytest -q tests` und sagt, warum der Ordner dabeistehen muss. Offen: Der Installer warnt in keinem der beiden Fälle. Ein Weg: Nach dem Anlegen der Ordner prüft er, ob ein Aufruf von pytest einen Pfad nennt und ob es ihn gibt, und schlägt sonst den Ordner der Tests vor. |
| BL-426 | **Dreht sich der Berater im Kreis, merkt es nur der Mensch — und der Wechsel zu OpenRouter braucht einen Neustart und einen Wert in Cline von Hand.** Nachgesehen in Cline 4.1.28 auf der Linux-Maschine: Nach drei gleichen Werkzeugaufrufen hintereinander mahnt Cline das Modell („consider trying a different approach“), nach fünf gleichen oder nach sechs Fehlern hintereinander hält es die Aufgabe an und wartet auf den Menschen; das Modell wechselt es nie. Im Kit spricht Cline immer mit dem Vermittler auf `127.0.0.1:1235`; wohin er weiterreicht, legt der Start fest: `werkbank.py consultant` zu LM Studio, mit `--entfernt` zu OpenRouter (Modell aus `werkbank.toml`, Tabelle `[openrouter]`, in der Vorlage `qwen/qwen3.8-27b`). Von Hand geht der Wechsel heute: Strg+C, neu starten mit `--entfernt`, in Cline weiterschreiben; der Verlauf geht ganz mit, denn Cline schickt ihn mit jeder Anfrage (mitten in einer Aufgabe noch nicht ausprobiert). Zwei Haken: Cline rechnet mit seinem eigenen Fenster (Context Window Size 73728, `CLINE_FENSTER` in `consultant.py`) und fasst den Verlauf weiter zusammen, bevor 72k voll sind, bis der Mensch den Wert hochsetzt; und die Startprüfung (`cline_abweichungen`) erwartet 73728 auch mit `--entfernt`. Ein Wechsel von selbst bräche die Regel „kein Weg wechselt von selbst“ (README) und den Entscheid in `BL-354`: „die Nutzung entfernter Modelle wird dann nur mit expliziter Anweisung des Benutzers erfolgen“. | Owner, 2026-12-12, bei der Arbeit mit dem Berater im nächsten Projekt („wir machen Fortschritte, es ist aber noch sehr zäh“), wörtlich: „Besteht die Möglichkeit in Cline während einer Sitzung für den Consultant selbst nach OpenRouter selbständig auszuweichen wenn gewisse Bedingungen erfüllt sind? Z.B. ständiges im Kreis drehen etc ?“ Auf die Empfehlung (die Regel bleibt, der Vermittler erkennt den Kreis und meldet ihn, gewechselt wird auf Zuruf) und die Frage, ob das so ins Backlog soll: „Ja, qwen3.8 27b mit 262k Context reicht nicht zum Rückfall?“ Dann: „Ich habe sogar 1M Kontext auf OpenRouter.“, „Kreis drehungen sind doch meist wegen dem zu kleinen Fenster lokal von 72k oder nicht?“, „Oder verstehe ich das falsch?“ Auf die Antwort: „Welches Modell zum ausweichen ist empfohlen?“ | **offen — notiert wie empfohlen, die Regel bleibt; Ziel des Wechsels ist `qwen/qwen3.8-27b` mit 1M (Owner, 2026-12-12: „Wir bleiben erstmal bei qwen 1M.“).** Ein Weg: Der Vermittler erkennt den Kreis an dem, was er ohnehin sieht: Clines Mahnung im Verlauf und gleiche Werkzeugaufrufe hintereinander. Ging eine Verdichtung voraus (`VERDICHTUNG`), war wohl das Fenster zu klein, sonst kann das Modell die Aufgabe nicht. Er meldet den Kreis als WARNING im Terminal (`meldung.py`, Welle S16) und nennt den Wechsel. Gewechselt wird nur auf Zuruf, etwa mit einer Taste im Terminal des Beraters, ohne Neustart; die Meldung nennt den Wert für Clines Fenster, hin und zurück. Die Antwort an den Owner: Das kleine Fenster ist ein häufiger Grund, nicht der einzige; dasselbe Modell mit größerem Fenster hilft gegen das volle Fenster, nicht gegen eine Aufgabe, die es nicht lösen kann, dafür bräuchte es ein stärkeres Modell in `[openrouter]`. Unter dem Filter des Kits (`zdr`, ohne Speichern) nannte die öffentliche Liste von OpenRouter am 2026-12-12 für `qwen/qwen3.8-27b` 262k bei 13 Anbietern, meist fp8, ab 0,04 USD je Million Eingabe-Token, und 1M nur bei Nebius, fp4, 0,45 USD. Empfohlen war 262k als Rückfall, 1M erst, wenn 262k nachweislich nicht reicht. Auf die Frage nach dem Modell empfahl Claude für den Fall, dass das Modell die Aufgabe nicht schafft, `anthropic/claude-sonnet-5.5` (Terminal-Bench 4.1, unabhängig: 63,9 %; 2 USD je Million Token Eingabe, 10 Ausgabe, über den Vermittler ohne Zwischenspeicher), günstiger `moonshotai/kimi-k3.1-pro` (59,7 %, über Cline ungeprüft), und sagte dazu, dass es selbst ein Claude-Modell ist. Entschieden ist qwen mit 1M. Für den Wechsel heißt das: Clines Fenster auf 1000000, nicht 1048576, denn über 262k trägt unter dem Filter nur Nebius, und das genau 1 000 000 (fp4; 0,45 USD je Million Token Eingabe, 0,10 aus dem Zwischenspeicher, 3 Ausgabe). |
| BL-434 | **Ein zweiter Agent auf CPU und RAM für Aufgaben, die nicht drängen: Die Karte arbeitet, CPU und RAM sind kaum belastet.** Die Maschine hat einen AMD Ryzen 7 9800X3D (8 Kerne, 16 Threads) und 60 GB RAM; die RTX 5080 mit 16 GB trägt das Hausmodell. Geschätzt, nicht gemessen: Auf der CPU erzeugt ein dichtes Modell in der Güte des Hausmodells (27B) grob 4 Token je Sekunde, ein Schritt mit 10000 Token Denken bräuchte rund 40 Minuten. Schnell genug wäre ein MoE-Modell mit rund 3B aktiven Parametern, grob 20 bis 30 Token je Sekunde, aber schwächer; schon das Hausmodell kommt bei Bau und Prüfung an seine Grenze. Das Kit fährt eine Kaskade der Reihe nach, mit einer Sperre für LM Studio; ein zweiter Agent wäre ein neuer Weg neben `lokal`, `openrouter` und `entfernt`. | Owner, 2026-12-12, während Welle S19, wörtlich: „Empfiehlt es sich einen zweiten Agent auf CPU und RAM laufen zu lassen, der nicht so dringende Aufgaben abarbeitet? Laut Monitoring sind CPU und RAM sehr unausgelastet.“ | **offen — Empfehlung: nicht jetzt.** Die Verzögerung im Feld kam aus verschwendeter Arbeit, nicht aus fehlender Rechenleistung (`BL-430`, `BL-433`). Vor einem Bau eine Probe: ein MoE-Modell auf der CPU in LM Studio, Token je Sekunde und Güte an einer Aufgabe des Kits; danach entscheidet der Owner, welche Aufgaben es bekäme. |
| BL-435 | **OpenCode als Alternative zu Cline für den Berater.** Heute spricht der Berater über Cline in VSCodium mit dem Vermittler (`werkbank.py consultant`); der Vermittler bietet eine Schnittstelle wie OpenAI und hängt nicht an Cline. Zu prüfen vor einem Bau: ob OpenCode das Hausmodell über diese Schnittstelle trägt, wie es sein Fenster und `max_tokens` setzt (der Haken mit Cline in `BL-430`), ob es das Briefing des Beraters liest und ob es Rechte je Werkzeug kennt, etwa Schreiben im Produktivcode nur auf Rückfrage (`BL-431`). Seit Welle S26 legt das Kit für Cline auch Hooks ab, die eine Nachricht anhalten, wenn der Vermittler nicht läuft (`.clinerules/hooks/`, `BL-446`). Auch dafür ist zu prüfen, was OpenCode bietet. | Owner, 2026-12-12, während Welle S19, wörtlich: „In den Backlog muss noch Opencode als Alternative zu Cline.“ Owner, 2026-12-22, nach Welle S70, wörtlich: „Sobald wir mit cline zufrieden sind, planen wir opencode mit ein, ins backlog damit.“ | **offen — eingeplant, sobald der Owner mit Cline zufrieden ist (Entscheid vom 2026-12-22).** Bis dahin bleibt Cline der Weg im Howto. Dann zuerst eine Probe in einem Wegwerf-Projekt mit dem lokalen Modell (die Karte, vorher Bescheid), danach entscheidet der Owner. |
| BL-468 | **Wissen auch für Deutsch, nicht nur für Programmiersprachen: Karten im Projekt, in denen ein lokales Modell Rechtschreibung, Grammatik und Ton nachschlägt.** Heute liegen im Projekt unter `team/werkbank/wissen/` Karten je Programmiersprache, zehn für Bash und dreizehn für Python (seit Welle S57 auch sqlite und REST), auf Deutsch geschrieben (Welle S9, `BL-397`, im Archiv): Der Berater schlägt mit `werkbank.py wissen <sprache> <thema>` nach, `plan` gibt je Stufe bis zu drei passende Karten mit. Für die Sprache, in der das Kit mit dem Menschen spricht, gibt es nichts dergleichen; das Briefing sagt nur „Du schreibst Deutsch, auch zwischen deinen Werkzeugaufrufen.“ Auf Deutsch schreiben der Berater (Antworten und Fragen an den Menschen), der Planer (den Plan), der Abschluss (Doc und Fragen) und das Produkt, wenn es Deutsch spricht (Meldungen und Hilfe). Wie gut das gelingt, hängt am Modell, und nicht jedes lokale Modell ist in Deutsch so gut wie in Englisch. Gewünscht: Karten für Deutsch im Projekt, zum Lernen und Nachschlagen, ebenso für jede andere Sprache außer Englisch, die ein Projekt braucht. Lernen heißt hier: Das Modell liest die Karte im Kontext; ein Modell nachtrainieren kann das Kit nicht. Entwurf, nur gelesen, nichts gebaut: (a) Ein Ordner `geteilt/werkbank/wissen/deutsch/` mit Index und Karten wie bei Bash und Python, je Karte Regel, Beispiel und „Nicht so“; Themen etwa Umlaute und ß (im Text ja, in Namen von Dateien und Variablen umschrieben), Groß- und Kleinschreibung, Komma, Satzbau und kurze Sätze, Anführungszeichen, Anrede und Ton gegenüber dem Menschen, die Fachwörter des Kits (Kaskade, Stufe, Aushärtung, Abschluss) und typische Fehler (Anglizismen, wörtlich übersetzte Wendungen, falscher Fall). Der Owner am 2026-12-25, wörtlich: „Man sagt auf deutsch auch rollback. Übrigens darf das Teamkit insgesamt gängige eingedeutschte IT Begriffe aus dem englischen anwenden.“ Gängige eingedeutschte IT-Begriffe (Rollback, Commit, Server, Update, Deployment) sind also kein Fehler; eine Karte für Deutsch nennt sie erlaubt und meint mit Anglizismen nur unübliche. Installation und Update tragen ihn wie die anderen Karten. (b) Wer nachschlägt: der Berater mit `werkbank.py wissen deutsch <thema>`, sein Briefing sagt wann (etwa vor einer langen Antwort oder vor den Fragen des Abschlusses); `plan` und der Abschluss vielleicht eine kurze Grundkarte, wenn eine Stufe Text für Menschen schreibt. Das kostet Kontext: Heute sind es höchstens 4500 Token Karten je Anfrage. (c) `wissen.py` kennt nur Programmiersprachen: Der Abschnitt in der Anfrage beginnt mit „So programmiert dieses Projekt in …“, und die Prüfung der Karten verlangt unter „Beispiel“ einen Codeblock in bash oder python, der die Syntaxprüfung besteht; eine Karte für Deutsch hat Beispielsätze statt Code. Eine Prüfung im Bau wie `shellcheck` und `ruff` gäbe es für Deutsch nur mit einem Werkzeug wie LanguageTool (läuft lokal, braucht Java); zu prüfen, nicht entschieden. Belege aus Kaskade 6 im nächsten Projekt des local kit (2026-12-14): Das Modell schrieb „Konfiguração“ (portugiesisch) in den Titel eines Funds, und der Fix übernahm es in seine Commit-Nachricht; dazu „Wagenrückhol-Zeichen“ für Carriage Return und „Helifsequenz“ im Plan. Der Berater verbesserte in seinen Antworten zum Abschluss viermal die eigene Grammatik. Aus Kaskade 7 desselben Projekts (2026-12-16): „sechs von sieben Läufern“ statt Läufen im Abschnitt „Für Menschen“, den das Modell schreibt. Aus dem ersten Projekt in JavaScript (2026-12-25): „6 Läufe, 5 Hälte“ in den Antworten zum Abschluss und „sechs Läufe mit fünf Hälten“ im Doc, statt Halte. (d) Erst messen, wie vor jeder neuen Programmiersprache (`BL-394`): eine Probe mit dem lokalen Modell, fünf bis zehn typische Texte auf Deutsch (eine Antwort des Beraters, ein Abschnitt eines Plans, eine Frage des Abschlusses, eine Meldung des Produkts), je mit und ohne Karten; sie zeigt, ob die Karten etwas bringen und welche. | Owner, 2026-12-14, nach der neuen README, wörtlich: „Ins Backlog: Nicht nur Programmiersprachen Hilfe, sondern auch z.B. Deutsch in unserem Fall, sollte ins Feldprojekt für das Modell zum lernen oder nachschlagen, nicht alle lokalen Modelle sind gut in Deutsch oder anderen Sprachen als Englisch.“ | **offen — notiert auf Wunsch des Owners, nicht gebaut.** Vor einem Bau: die Probe (d), für den Lauf bekommt der Owner vorher Bescheid; danach der Entwurf als Vorschlag an ihn, mit A, B oder C (welche Karten, wer sie bekommt, ob eine Prüfung im Bau). |
| BL-537 | **Das Diagramm des Programms auch im Cloud-Kit, erweitert, für neue und bestehende Projekte, per Update.** Im local kit schreibt die Werkbank das Diagramm aus dem Code, ohne Modell (`BL-536`, Welle S58), inzwischen so: der Aufbau (je Datei die Funktionen, wer wen aufruft, wo das Programm startet und wo es nach außen geht: Datenbank, REST-Dienst, Browser, Dateien, Programme, Terminal); darunter die Kaskaden in einer Linie, je Kasten fett der Titel, die ganze Zusage und kursiv die geänderten Dateien, nichts gekürzt (`BL-549`, Welle S63); jeder Frank-Fix ohne Kaskade als Kasten mit runden Ecken hinter der Kaskade, nach der er kam (`BL-553`, Welle S65); grün, was seit dem letzten Diagramm dazukam, und darunter in ganzen Sätzen. Es entsteht mit der Handabnahme und nach jedem Frank-Fix neu, auf Zuruf mit `werkbank.py diagramm`; angesehen in VSCodium mit Markdown Preview Enhanced. Das Kit mit Claude Code hat dafür nichts. Die erweiterte Fassung dort: dasselbe ohne Werkbank, für jede Sprache des Kits, wie im local kit seit Welle S76 (`BL-538`), auch für Bestandscode, den keine Kaskade gebaut hat; die Fixe von Frank außerhalb des Loops (`frank.sh`, `fixphase.sh`) als eigene Kästen; geschrieben mit dem Abschluss jeder Kaskade und nach jeder Fix-Phase; in einem Bestandsprojekt legt das Update es an und schreibt das erste Diagramm. | Owner, 2026-12-20, nach seiner Wahl für das local kit: „Ins backlog für das cloud teamkit muss dann noch eine erweiterte Version davon, sowohl für neue als auch für bestandsprojekte, automatisch per teamkit update.“ Am 2026-12-21, nach S65 und S66, während des Updates des Felds: „Update läuft, das Diagramm Thema darfst du als erweiterte Fassung für das cloud teamkit in das backlog schreiben.“ | **offen.** Gebaut wird erst auf seine ausdrückliche Anweisung; bis dahin bleibt das Cloud-Team, wie es ist. Ein Weg: die Mechanik aus `diagramm.py` als Werkzeug des Kits unter `team/tools/`, der Architekt ruft es im Abschluss, das Update im Bestandsprojekt einmal; die Sprachen über die Tabelle der Sprachen des Kits. |
| BL-539 | **Eine Karte des Programms für das Modell, wegen des kleinen Fensters.** Das Modell des local kit sieht in `plan` nur einen Ausschnitt des Codes; welche Funktion welche ruft und wo Datenbank und REST hängen, liest es aus den Dateien, die in sein Fenster passen. Dieselbe Karte wie im Diagramm, als kurzer Text und nur rund um die Dateien der Stufe, könnte ihm das abnehmen. | Owner, 2026-12-20, während des Baus von `BL-536`: „Ich denke gerade das lokale teamkit kann doch aufgrund des sehr kleinen Kontextes auch davon profitieren, oder?“ | **offen.** Vorgeschlagen: als eigene Welle nach S58, mit und ohne Karte gemessen, weil jedes Token im Fenster zählt. |
| BL-558 | **Das local kit auf einem Laptop: RTX 5070 Mobile mit 8 GB, 32 GB RAM, ein i7 der 13. Generation, nur Windows 11 Pro.** Zwei Hürden: Die Werkbank des local kit läuft nur unter Linux; die Hälfte für Windows kommt nach der Vorgabe des Owners ganz zum Schluss (`BL-387`). Und das Modell des Kits (27B) braucht rund 16 GB auf der Karte; mit 8 GB läge die Hälfte im Arbeitsspeicher, geschätzt fünf- bis zehnmal langsamer als auf der Maschine des Owners. Ein kleineres Modell passte ganz auf die Karte, wäre aber schwächer; ein Modell, das je Wort nur einen Teil rechnet (etwa 30B mit 3B aktiv), läge dazwischen. Alles geschätzt, nicht gemessen. | Owner, 2026-12-21, wörtlich: „Idee, Zwischenfrage: Ich habe einen Laptop mit einer RTX 5070 Mobile mit 8 GB VRAM, 32 GB System RAM, irgendein i7-13000 nicht der schlechteste, was hälst du davon, das teamkit local dort auszuprobieren? Geschwindigkeit, Möglichkeit?“ Auf die Frage nach dem System: „Ja es läuft nur Windows 11 Professional.“ Auf die Empfehlung, es jetzt nicht zu tun und die Idee zu notieren: „Zugestimmt, weiterarbeiten.“ | **offen — notiert, nicht jetzt.** Ein Weg, wenn es dran ist: erst messen (`werkbank.py benchmark` mit ein oder zwei Modellen, die auf 8 GB passen), unter Linux neben Windows oder in WSL2 (ungetestet, mit VSCodium und Cline fummelig); oder nach der Hälfte für Windows. |
| BL-559 | **Ein Diagramm des Kits selbst, getrennt für das Kit mit Claude Code und das local kit, in zwei Dateien.** Bisher zeichnet das Kit nur das Programm eines Projekts (`BL-536`); wie das Kit selbst arbeitet, steht nur in Texten: README, Howto, Briefings. Je Weg eine Datei mit einem Diagramm in Mermaid, angesehen wie das Diagramm des Programms in VSCodium mit Markdown Preview Enhanced: die sechs Rollen und wer was tut, der Weg einer Kaskade vom Auftrag über Plan, Bau, Angriff und Fixes bis zum Abschluss, das Beutebuch, die Skripte, die dabei laufen, und wo der Mensch entscheidet. Im Kit mit Claude Code die Agenten und die Skripte unter `team/`; im local kit dazu der Berater in Cline, die Werkbank, der Frank-Fix, die Handabnahme und das Modell auf der eigenen Karte. | Owner, 2026-12-21, wörtlich: „Ins Backlog noch ein Diagramm für das Teamkit selbst, cloud und lokal getrennt, 2 Dateien.“ | **offen — notiert.** Ein Weg: zwei Dateien unter `doku/`, etwa `diagramm-cloud.md` und `diagramm-lokal.md`, verlinkt aus dem README; ein Test prüft, dass jede Rolle, jedes Skript und jedes Verb im Diagramm im Kit existiert, damit es nicht veraltet. Die Datei für das Kit mit Claude Code beschreibt nur; das Cloud-Team bleibt, wie es ist. |
| BL-563 | **Der Berater hat keine Suchmaschine.** In Cline kann er eine Webseite nur öffnen, wenn er ihre Adresse kennt. Beim Auftrag von Kaskade 4 im Feld behalf er sich und öffnete Google, Bing und DuckDuckGo direkt als Seite; die lassen solche Abrufe meist nicht durch, zurück kamen ein paar Zeilen. Die Doku des Dienstes suchte er unter Adressen, die es nicht gibt (404), und fand sie nicht; die richtige Seite trägt die Beispielantworten. | Owner, 2026-12-21, auf die Frage, ob er eine Kontrolle der Namen notieren soll: „A, außerdem dachte ich der Berater nutzt eine Suchmaschine?“ Auf den Vorschlag, eine Suchmaschine als Idee zu notieren: „A“. Dann: „Suchmaschine und REST API Dokus finden und nutzen hat als nächstes Prio 1, und zwar beides.“ | **teilweise — gebaut mit Welle S68, mit DuckDuckGo; offen ist der Feldtest.** Der Owner zur Quelle der Treffer: „B, DuckDuckGo, bei Unzufriedenheit im Feldtest weichen wir auf A aus, so notieren.“ (A: SearXNG auf seinem Rechner.) `werkbank.py suche <Wörter>` fragt die HTML-Seite von DuckDuckGo, ohne Konto und Schlüssel, zeigt die Treffer ohne Anzeigen, wartet zwischen zwei Suchen 15 s und meldet eine Sperre als Roboter mit Exit 8. Beim Bau sperrte DuckDuckGo den Rechner nach drei Testsuchen kurz hintereinander, mindestens eine Dreiviertelstunde lang, auch bei einer Suche alle vier Minuten. Gefragt, ob SearXNG schon jetzt vorbereitet werden soll oder erst der Feldtest kommt, der Owner: „B“ (erst der Feldtest). SearXNG liefe unter Linux mit Podman, unter Windows mit Podman Desktop über WSL2; für das Kit gleich, eine Adresse auf dem eigenen Rechner. Der Feldtest am 2026-12-21: um 22:44 noch gesperrt (Exit 8), der Berater ging den Weg ohne Suche und ließ den Menschen die echte Antwort mit seinem Schlüssel holen; um 23:03 fand die Suche die richtige Seite der Doku als ersten Treffer. Der frühere Vorschlag: `werkbank.py suche "<Anfrage>"` mit einer kurzen Liste der Treffer (Titel, Adresse, ein Satz). Woher die Treffer kommen, entscheidet der Owner: eine Suchmaschine auf seinem Rechner (SearXNG, empfohlen), DuckDuckGo direkt oder ein Dienst mit Konto und Schlüssel. Die Anleitung zeigt die Einrichtung mit Beispielen. |
| BL-570 | **Das Hausmodell bricht manchmal mitten im Denken ab, die Antwort bleibt leer.** In Kaskade 6 am 2026-12-22 fünfmal (Harry einmal, Marv dreimal, Frank einmal), in Kaskade 7 einmal (Marv), nach 8700 bis 22000 Token Denken, je 88 bis 223 Sekunden, zusammen rund 13 Minuten; am Morgen desselben Tages einmal bei Harry, an den Tagen davor nie. Am 2026-12-23 im ersten Projekt in JavaScript in vier Kaskaden einmal: der Testschreiber in Kaskade 3, nach 12184 Token Denken und 235 s, Endgrund `stop` mitten im Wort; der nächste Versuch kam mit einer Antwort. LM Studio meldet dabei kein Ende an der Grenze (`max_tokens` 33863, erzeugt 17686, `truncated = 0`): Das Modell beendet die Antwort selbst, das Ende des Denkens bricht mitten im Satz ab. Das Kit fängt es ab: Harry und Marv fragen ein zweites Mal mit Denkstufe `low`, Frank mit dem nächsten Versuch; jeder zweite Versuch kam mit einer Antwort. | Claude, 2026-12-22, Analyse von Kaskade 6 auf das Wort des Owners: „K5 ist durch, bitte analysieren und handeln.“ (gemeint war K6) | **offen — beobachten.** Kein Fehler des Kits, es fängt das ab. Kommt es in den nächsten Kaskaden ebenso oft, eine Probe mit dem Owner (die Karte, vorher Bescheid): Harry und Marv gleich mit `low` gegen `medium` an denselben Punkten, verglichen nach Zeit, Zahl und Güte der Funde. |
| BL-586 | **Warum der Testschreiber einen Test neu schreibt und warum eine Runde den Plan ändert, steht nirgends.** Im ersten Projekt in JavaScript dauerte der Plan von Kaskade 3 31 min und der von Kaskade 4 22 min; gut zwei Drittel davon die Aushärtung, je Test der Testschreiber und der Gegenleser mit 1500 bis 13000 Token Denken. In Kaskade 3 schrieb der Testschreiber zwei Tests ein zweites Mal, und zwei Runden fragten, ob Test oder Vorlage falsch ist. Das Terminal zeigt nur „Versuch 2: ok“ und „runde-1“, das Protokoll nur die Summe; der Grund (ein Einwand des Gegenlesers, ein Test gegen die Vorlage rot, eine leere Antwort) und das Urteil fehlen. Ohne sie lässt sich nicht sagen, ob die Zeit nötig war. | Claude, 2026-12-23, Analyse von Kaskade 3 und 4 im ersten Projekt in JavaScript | **offen** — mit der nächsten Welle am Planer: je abgelehntem Versuch und je Runde eine Zeile `meldung.info` mit dem Grund, gekürzt, und dasselbe im Protokoll; vorher prüfen, welche Tests stderr genau vergleichen. |
| BL-624 | **Ein Feldprojekt mit altem Code: eine bestehende Website erst analysieren, dann weiterentwickeln.** Der Owner, wörtlich: „Ganz am Ende hinter pwsh in den Backlog, ein legacy analyse- und weiterentwicklungsfeldprojekt, ich denke da an eine Website, meine persönliche Website um genau zu sein.“ Bisher begann jedes Feld des local kit mit einem leeren Ordner. Bei altem Code kommt dazu, was dort nie vorkam: erst verstehen und aufschreiben, was das Programm heute tut; Tests für das Vorhandene, bevor sich etwas ändert; Code, der nicht in den Ordnern des Kits liegt und seine Regeln nicht kennt. | Owner, 2026-12-27, während Welle S89 | **offen — Auftrag des Owners, nach PowerShell (`BL-387`) und vor `BL-688`.** Vorher zu klären: womit die Website gebaut ist, was an ihr anders werden soll, und ob sie mit dem local kit oder mit dem Team in der Cloud läuft. Das Repo des Kits ist öffentlich: Hier steht wie bei jedem Feld nur ein Kürzel, nie die Adresse oder der Inhalt der Website. |
| BL-636 | **Das Feldprojekt für PowerShell: Aufgaben und ein Löser für boolesche Algebra, mit Lösungswegen, für Azubis der Fachinformatik.** Der Owner, wörtlich: „Randnotiz: Für pwsh im backlog merken wir uns vor einen boolschen algebra aufgabenplaner und -löser mit Lösungswegen (für Azubis Fachinfo) zu bauen.“ Es ist das Feld, an dem das local kit PowerShell im Ernst fährt (`BL-387`), so wie das erste Projekt in PHP nach `BL-582`. Es passt gut dazu: Es rechnet nur, ohne Netz und ohne Datenbank, und jeder Schritt eines Lösungswegs lässt sich mit der Wahrheitstabelle prüfen. Ein Test merkt so auch einen falschen Rechenweg, nicht nur ein falsches Ergebnis. | Owner, 2026-12-27, während Welle S90a | **offen — vorgemerkt vom Owner, mit PowerShell (`BL-387`) auf der Windows-Maschine, vor der bestehenden Website (`BL-624`).** Vorher zu klären: ob der Planer nur Aufgaben erzeugt (etwa nach Thema und Schwierigkeit) oder auch einen Lernplan, ob das Programm in der Konsole läuft oder ein Fenster bekommt, und welche Schreibweise gilt (`∧ ∨ ¬` oder `AND OR NOT`). |
| BL-688 | **Das Feldprojekt, in dem sich das Kit selbst weiterentwickelt.** Der Owner, wörtlich: „außerdem noch ins backlog der Feldprojekte, hinter der website, soll ein Feldprojekt kommen in dem sich das Teamkit selbst weiterentwickelt, also genau das in diesem besagten Feldprojekt durchführen was wir hier tun.“ Was wir hier tun: Der Mensch sagt in seinen Worten, was ihm aufgefallen ist oder was er haben will; das Kit liest nach, stellt es nach, behebt es, belegt es mit einem Test, fährt beide Suiten und `kit-test.sh`, schreibt Archiv, Changelog, Howto und Übergabe, committet und bietet das Update der Felder an. Das macht heute Claude Code im Gespräch mit dem Owner; in diesem Feld machen es der Berater und die Rollen des Kits. Es ist nach `BL-624` das zweite Feld mit altem Code, rund 265.000 Zeilen groß, und das erste, in dem das Werkzeug an sich selbst arbeitet. | Owner, 2026-12-28, während Welle S95 | **offen — vorgemerkt vom Owner, nach der bestehenden Website (`BL-624`), als Letztes in der Reihe.** Vorher zu klären: ob das local kit das übernimmt, das Team mit Claude Code oder die leichte Fassung aus Skizze I. Was dafür wohl gebraucht wird: zwei getrennte Ordner, einer mit dem Stand, der arbeitet, und einer mit dem, der umgebaut wird, sonst sägt ein Lauf an dem Ast, auf dem er sitzt; Stufen, die nur einen Ausschnitt einer Datei brauchen (`bash/install.sh` hat 3055 Zeilen, `planer.py` 3542); je Stufe die paar Tests, die sie betrifft, in Sekunden, und die Suiten erst am Schluss; mehrere Sprachen in einem Projekt (Python, Bash, PowerShell, Markdown). Pushen bleibt beim Menschen: Das Repo ist öffentlich. |
| BL-660 | **Eine App in Flutter bekommt auf Wunsch ein weiteres Paket, etwa für Dateien oder Erinnerungen.** Das Kit legt `pubspec.yaml` mit zwei Paketen an (`material_ui`, `shared_preferences`), und keine Stufe ändert sie. Seit Welle S93 sagt der Berater gleich, was deshalb nicht geht, und bietet an, was dem am nächsten kommt (`BL-659`). Wer seine Liste als Datei sichern will, eine Erinnerung vom Handy, ein Foto oder Daten aus dem Internet, bekommt das bisher nicht. Dazu gehört, in dieser Reihenfolge: eine feste, kurze Liste erprobter Pakete statt freier Wahl, jedes mit Karte und Attrappe für die Brücke, denn im Test gibt es kein Handy, das erinnert; wer das Paket einträgt und lädt (`flutter pub add` braucht das Netz); was Android dafür verlangt (Rechte in `AndroidManifest.xml`, Kanäle für Meldungen); und eine Probe auf einem echten oder virtuellen Handy, denn im Browser zeigt sich das meiste davon nicht. | Claude, 2026-12-28, Gespräche der Probe mit dem Berater zu `BL-396` | **offen — nach dem ersten Projekt in Flutter, sobald ein virtuelles Handy läuft.** Womit es beginnt, sagt der Wunsch des Owners: Fragt er im Projekt nach einer Datei oder einer Erinnerung, kommt dieses Paket zuerst. |
| BL-683 | **Streicht Flutter den Schalter gegen Impeller, stürzt das virtuelle Handy wieder ab, wenn Google den Emulator bis dahin nicht richtet.** Das Kit trägt seit Welle S94 `EnableImpeller=false` in das Manifest der Fassung zum Ausprobieren ein (`BL-680`). Flutter 3.50 schreibt bei jedem Start, dass der Schalter in einer kommenden Fassung wegfällt. Der Weg danach ist schon probiert: Mit `io.flutter.embedding.android.ImpellerBackend` auf `vulkan` statt des Schalters lief dieselbe App am 2026-12-28 auf demselben Handy ohne Grafikkarte, einmal aus dem Terminal und zweimal über ihr Symbol. Das Kit nimmt es noch nicht, weil Flutter das nur zum Testen vorsieht und ein altes echtes Handy ohne Vulkan dann vielleicht nichts zeigt; geprüft ist das nicht. | Claude, 2026-12-28, beim Nachstellen von `BL-680` | **offen — sobald ein Flutter den Schalter nicht mehr kennt.** Bemerken wird es der Mensch: `werkbank.py app` sagt dann, dass das virtuelle Handy abgestürzt ist, und nennt den Browser als Ausweg. Vorher nachsehen, ob flutter/flutter#192736 erledigt ist; dann kann die Zeile ganz weg. |
| BL-685 | **Der Selbsttest bei Einrichtung und Update dauert seit den Wellen für Flutter gut doppelt so lange.** Das Update eines Feldes brauchte am 2026-12-27 114 s, am 2026-12-28 259 s; davon sind 222 s die Suite der Werkbank, auf acht Prozesse verteilt. Am längsten braucht ein einziger Schritt: In `test_bl656_bl657_s93_das_kit_bedient_die_app.py` bedient das Kit sechs kleine Apps auf unsichtbaren Handys, bevor der erste Test dort beginnt, und alle Tests derselben Datei warten darauf. Ideen, in dieser Reihenfolge: erst je Datei messen; die Datei teilen, damit andere Prozesse mithelfen; weniger Apps oder kürzere Fristen, wo zwei dasselbe belegen; die Tests mit echtem Flutter bei einem Update nur in Projekten in Flutter fahren. | Claude, 2026-12-28, das Update von S94 im Feld | **offen — beim nächsten Umbau der Werkbank.** Es stört niemanden beim Arbeiten, nur beim Warten auf ein Update. |
| BL-687 | **Das ganze Kit gründlich überarbeiten, auch das Team mit Claude Code.** Seit dem 2026-12-06 kam in fast jeder Welle etwas dazu, und nur selten fiel etwas weg. Der Auftrag gilt ausdrücklich auch für das Team in der Cloud, das sonst unverändert bleibt, und nur für diese eine Nacht. Was bleibt, wie es ist: die Namen von Befehlen, Schaltern und Dateien, die Exit-Codes und der Weg einer Kaskade. | Owner, 2026-12-28, wörtlich: „Ich merke dass dein neues Modell erhebliche Fortschritte gemacht hat zu Opus 5.5 Ich möchte, dass du dir einen kompletten overhaul des gesamten Teamkits, auch cloud, als Job für heute Nacht vormerkst.“ Dann: „Der Job soll von Mitternacht bis maximal 8 Uhr morgens gehen, entsprechend planen bitte.“ Auf die Frage, ob Befehle und Bedienung bleiben und innen alles besser wird (A) oder ob sich auch die Bedienung ändern darf (B): „A“ | **offen — in der Nacht auf den 2026-12-29, von 0:00 bis höchstens 8:00.** Zuerst eine Marke im Repo, auf die sich alles zurückholen lässt. Dann nachsehen und messen, je Bereich, und daraus höchstens sechs Blöcke: Fehler und Widersprüche, auch `BL-674` in beiden Teams; Tempo, auch `BL-685`; die Anleitungen für den Berater und die Rollen, kürzer und ohne Doppeltes; die Anweisungen für Claude Code, passend zu den heutigen Modellen samt Namen und Preisen; die Dokumentation. Jeder Block mit beiden Suiten und eigenem Commit, zuletzt `kit-test.sh`. Ein Feld bekommt davon nichts ohne die Freigabe des Owners. |
| BL-689 | **`plan` erfährt von den Vorgaben des Projekts nur, was der Berater in den Auftrag schreibt.** Seit Welle S95 trägt er in `AGENTS.md` ein, was ab jetzt für das ganze Projekt gelten soll (`BL-686`); `plan`, die Prüfrollen und Frank lesen die Datei nicht. Das Briefing verlangt darum, dass der Auftrag nennt, was davon seine Kaskade betrifft. In der Probe mit dem lokalen Modell fehlte genau das: Nach „Ändere die Specs: Mobile First statt Web.“ schrieb der Berater im selben Gespräch den Auftrag zum Umsortieren, und unter Entscheide stand nur der neue Wunsch. Eine App in Flutter baut das Kit ohnehin für das Handy; bei „immer große Schrift“ oder „überall Aufgabe, nie Posten“ fiele es erst dem Menschen auf. | Claude, 2026-12-28, Probe zu `BL-686` | **offen — mit `BL-687`.** Ein Weg: Was der Mensch unter `## Regeln` dazubekommen hat, gibt das Kit selbst jeder Anfrage von `plan` mit, und den Prüfrollen unter dem, was bewusst so ist; dann hängt es nicht am Gedächtnis des Modells. Vorher messen, was es am Fenster kostet. |
| BL-690 | **Was nur die Anordnung ändert, sieht kein Test einer App in Flutter; ein gewünschter Umbau fiel darum aus, und der Berater nannte ihn erfüllt.** Der Owner stellte die Vorgaben auf Mobile First um und wählte A: Die nächste Kaskade passt das Gebaute an. Auftrag und Entwurf waren richtig: der Knopf in voller Breite unter dem Feld statt daneben, das Kästchen links statt rechts neben dem Löschen, alles mindestens 48 Punkte hoch. Die Abnahmetests prüften nur Texte und Abläufe, denn die Brücke hat keinen Griff für Ort und Größe. Gegen den alten Code waren sie also grün, und `plan` hielt nach 507 s mit Exit 7 an (`BL-448`). `stand` sagt dazu, dass das Verhalten dann schon steht (`BL-488`); der Berater empfahl, den Auftrag zurückzunehmen, und schrieb danach: „das Gebaute erfüllt die neuen Specs schon“. In seinem eigenen Auftrag stand das Gegenteil, und zwei Bilder aus der Brücke, gebaut und geplant, zeigen es. | Claude, 2026-12-28, Auswertung der letzten Kaskade in Flutter | **offen — mit `BL-687`.** (1) Ein Griff für die Lage, etwa `a.lage(was)` mit links, oben, rechts, unten, Breite und Höhe in Punkten, in der Anleitung der Brücke und in der Karte `oberflaeche`. (2) Sind die Tests ohne Änderung grün, ändert die Vorlage aber den Code, fragt `plan` den Testschreiber einmal neu und zeigt ihm, was sich ändert; erst danach den Menschen. (3) `stand` sagt dann, was die Vorlage ändert und dass kein Test es sieht, statt dass es schon steht, und empfiehlt nicht das Zurücknehmen. Danach nachsehen, ob es bei Seiten in JavaScript und PHP genauso ist, wenn sich nur der Stil ändert. |
| BL-691 | **Legt VSCodium während eines Laufs eine Datei an, hält die Kaskade an, und danach fährt der Berater nicht weiter.** In der ersten Kaskade einer App in Flutter schrieb die Erweiterung für Dart 30 s nach dem Start von `plan` die Datei `devtools_options.yaml` in die Wurzel des Projekts. `plan` endete nach 17 min 37 s gut, der Einstieg aber mit Exit 47 („ein Lauf schrieb, wo er nicht durfte“), und die Aushärtung dahinter lief nicht an. Nach dem Commit nannte `stand` den Schritt, aber keine Zeile dafür, `werkbank.py fahren` endete mit Exit 3, und der Berater sagte dem Menschen, einen Lauf mit dem Modell könne er nicht selbst fahren, obwohl dessen Freigabe A galt. Die Kaskade stand 26 Minuten, für einen Schritt von 0,2 s ohne Modell. | Claude, 2026-12-28, Auswertung der ersten Kaskade in Flutter | **offen — mit `BL-687`.** (1) `devtools_options.yaml` zu dem, was die Werkzeuge von Flutter selbst ablegen (`.gitignore`), auch bei einem Update. (2) `stand.naechster_befehl` nennt für einen Plan ohne Sequenz die Aushärtung, wenn er committet ist; `test_bl460_bl461_s33_ein_befehl.py` hält heute das Gegenteil fest. (3) Eine neue Datei, die nachweislich nicht der Lauf schrieb, hält einen guten Lauf nicht an, sondern steht im Hinweis. |
| BL-692 | **Ausprobiert wird eine App fürs Handy im Browser, so breit wie das Fenster.** Gebaut und geprüft ist sie für 412 Punkte; `werkbank.py app` öffnet sie ohne virtuelles Handy im Browser, und dort sieht sie aus wie ein Programm für den Schreibtisch. Dass es ein virtuelles Handy gibt, sagte der Berater in der ganzen ersten Kaskade nicht, auch nicht in der Handabnahme: Das Briefing verlangt es nur, wenn der Mensch selbst vom Handy spricht. Der Owner fragte nebenher Claude danach. | Claude, 2026-12-28, Auswertung der ersten Kaskade in Flutter | **offen — mit `BL-687`.** Zwei Wege, die sich nicht ausschließen: Im Browser zeigt das Kit die App in der Breite eines Handys, in der Mitte des Fensters; und ohne virtuelles Handy steht in der Handabnahme ein Satz, dass es das gibt und mit welchem Befehl. |
| BL-693 | **`plan` schreibt die Prüfpunkte für Harry und Marv, bevor feststeht, ob der Plan hält.** Bei dem Halt aus `BL-690` waren das 138 von 507 s, umsonst. Ein guter Plan dauert gleich lang, wenn sie nach den Abnahmetests kommen; ein Halt kommt dann gut zwei Minuten früher. | Claude, 2026-12-28, Auswertung der letzten Kaskade in Flutter | **offen — mit `BL-687`.** Vorher nachsehen, ob die Aushärtung die Prüfpunkte braucht. |
| BL-674 | **`printf … \| grep -q` kann auf einem vollen Rechner die falsche Antwort geben, auch im Installer und in den Skripten beider Teams.** grep hört beim Treffer auf, der Schreiber davor bricht ab, und unter `set -o pipefail` gilt der Treffer als keiner. Gemessen am 2026-12-28 an der Zeile `bash/install.sh:1953` (Wechsel der Bahn bei einem Update: was unverändert ist, darf weg): 2 von 3000 falsch, wenn sich beide einen Kern teilen, 0 von 3000 mit `grep -Fxq -- "$r" <<< "$UNVERAENDERT"`. Die Folge dort: Selten bleibt eine Datei der anderen Bahn liegen, mit dem Satz „Geblieben, weil geaendert“; verloren geht nichts. In dieser Nacht machte das zweimal einen Test von `test_bl525_bl526` rot, wenn die Suite neben einem Lauf des Modells lief; allein ist er grün. Dieselbe Bauart steht in `bash/entry/frank.sh` (fünfmal), `bash/entry/ralph.sh` und `bash/lib.sh` (zweimal); dort ist nichts gemessen, die Texte sind kurz und passen meist in einem Stück in die Leitung. Wo der Schreiber langsam ist, war es ein echter Fehler, den nur das local kit hatte (`BL-673`). | Claude, 2026-12-28, beim Nachweis der Welle S93 | **offen — wartet auf das Wort des Owners, weil es auch das Cloud-Team betrifft.** Der Fix ist je Stelle eine Zeile. |
