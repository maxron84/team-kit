[![Linux — verifiziert](https://img.shields.io/badge/Linux-verifiziert-2ea44f?style=flat-square&logo=linux&logoColor=white)](doku/einrichtung.md#belegstand)
[![Windows WSL2 — hergeleitet](https://img.shields.io/badge/Windows_WSL2-hergeleitet-dfb317?style=flat-square&logo=windows&logoColor=white)](doku/einrichtung.md#belegstand)
[![Windows nativ — im Feld gelaufen](https://img.shields.io/badge/Windows_nativ-im_Feld_gelaufen-2ea44f?style=flat-square&logo=powershell&logoColor=white)](doku/einrichtung.md#belegstand)
[![macOS — nicht belegt](https://img.shields.io/badge/macOS-nicht_belegt-9f9f9f?style=flat-square&logo=apple&logoColor=white)](doku/einrichtung.md#belegstand)

[![Version 2.13.1](https://img.shields.io/badge/Version-2.13.1-007ec6?style=flat-square)](CHANGELOG.md)
[![Regressionstests 3082](https://img.shields.io/badge/Regressionstests-3082-2ea44f?style=flat-square&logo=pytest&logoColor=white)](geteilt/tests)
[![Selbsttest 11 Stufen](https://img.shields.io/badge/Selbsttest-11_Stufen-2ea44f?style=flat-square)](bash/kit-test.sh)
[![Lizenz MIT](https://img.shields.io/badge/Lizenz-MIT-007ec6?style=flat-square)](LICENSE)

[![Projekt-Stack agnostisch](https://img.shields.io/badge/Projekt--Stack-agnostisch-2ea44f?style=flat-square)](#grenzen)
[![Antrieb — Nutzen je Token](https://img.shields.io/badge/Antrieb-Nutzen_je_Token-8957e5?style=flat-square)](#der-antrieb-nutzen-je-token)
[![Modelle agnostisch](https://img.shields.io/badge/Modelle-agnostisch-8957e5?style=flat-square)](#modelle--agnostisch-aber-nicht-anspruchslos)
[![Agenten-CLI Claude Code, Codex, Cline](https://img.shields.io/badge/Agenten--CLI-Claude_Code,_Codex,_Cline-fe7d37?style=flat-square)](#grenzen)
[![Sprachen Deutsch, Englisch geplant](https://img.shields.io/badge/Sprachen-Deutsch,_Englisch_geplant-fe7d37?style=flat-square)](#grenzen)
[![Lokale Modelle in Entwicklung](https://img.shields.io/badge/Lokale_Modelle-in_Entwicklung-fe7d37?style=flat-square)](#modelle--agnostisch-aber-nicht-anspruchslos)
[![Lokal getestet auf RTX 5060 Ti 16 GB und RTX 5080](https://img.shields.io/badge/Lokal_getestet-RTX_5060_Ti_16_GB,_RTX_5080-76b900?style=flat-square&logo=nvidia&logoColor=white)](#modelle--agnostisch-aber-nicht-anspruchslos)
[![Modellhoster getestet: LM Studio und vLLM](https://img.shields.io/badge/Modellhoster_getestet-LM_Studio,_vLLM-76b900?style=flat-square)](#modelle--agnostisch-aber-nicht-anspruchslos)
[![Lokales Modell geeignet: qwen3.8-27b-gsq-rco](https://img.shields.io/badge/Lokales_Modell_geeignet-qwen3.8--27b--gsq--rco-76b900?style=flat-square&logo=huggingface&logoColor=white)](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF)
[![Binary in Planung](https://img.shields.io/badge/Binary-in_Planung-fe7d37?style=flat-square)](#grenzen)

> **Der Farbcode ist der Belegstand des Kits, nicht die Wunschliste:**
> 🟢 im Feld belegt · 🟡 hergeleitet und an der Maschine geprüft ·
> 🟠 gebaut oder gewollt, aber nicht abgenommen · 🔴 nicht vorhanden ·
> ⚪ nicht belegt. Woher die Einstufung kommt, steht im
> [Belegstand](doku/einrichtung.md#belegstand) und unter [Grenzen](#grenzen).

![T.E.A.M. — Toll, ein anderer macht's. Sechs Rollenkarten im Terminal-Look:
Ralph Wiggum (Bau-Loop), der Architekt (Plan & Closeout), Frank der Fixer
(Ad-hoc-Fixes) — die drei dürfen Code schreiben; Harry (Red Team Security),
Marv (Red Team Chaos) und Axel Foley (Forensik) sind read-only. Darüber der
Leitsatz: Finder ≠ Fixer.](team-banner.webp)

# T.E.A.M.-Starterkit

Ein vollständiges KI-Rollenteam auf Knopfdruck in ein Software-Projekt —
frisch angelegt **oder seit Jahren gewachsen**.

## Was das ist — und für wen

**Was das ist.** Kein Chat-Assistent und kein Autopilot, sondern ein
**Regiepult**. Sechs KI-Rollen mit harten Auflagen, ein Loop, der einen
geschriebenen Plan Stufe für Stufe abarbeitet — **ein Commit je Stufe** —, und
eine Buchführung, die hinterher zeigt, was jede einzelne Stufe gekostet hat. Du
tippst den Code nicht; du entscheidest, **was** gebaut wird, urteilst am
Ergebnis und gibst die nächste Stufe frei.

**Für wen.** Für **erfahrene Entwickler** — nicht, damit sie mehr Code lesen,
sondern damit sie weniger müssen. Das T.E.A.M. ist eine
**Abstraktionsschicht**, kein Beiwerk zum Selbertippen: Du entscheidest,
**was** gebaut wird, und urteilst am **Ergebnis** — trägt die Stufe ihre
Zusicherung, ist der Red-Team-Fund echt oder Rauschen, behebt Franks Fix die
Ursache oder das Symptom, stimmt der Preis? Die Rolle dabei ist die eines
**fachlich orientierten Stakeholders**: Product Owner, Chefentwickler, Tech
Lead.

**Warum trotzdem „erfahren"?** Weil jede Abstraktionsschicht irgendwann klemmt.
Wer den Diff nie lesen **könnte**, kann einen Fehler des Teams nicht von einem
Fehler der eigenen Vorgabe unterscheiden — und beurteilt dann nur noch, ob es
sich gut anhört. Der Unterschied ist der zwischen *„ich lese den Diff nicht"*
(Normalbetrieb, völlig in Ordnung) und *„ich könnte ihn nicht lesen"* (die
eigentliche Betriebsbedingung). Das tragende Prinzip **Finder ≠ Fixer** endet
bei einem Menschen, der den Fund *beurteilen* muss; kann er das nicht, wird das
Beutebuch zur Ablage statt zur Entscheidung, und das Team baut zuverlässig,
ausdauernd und teuer am Ziel vorbei.

**Warum es das gibt.** Der Antrieb ist **Kosten/Nutzen**, nicht Bequemlichkeit —
agnostisch gesagt: **Nutzen je Token**. Das ist der Unterschied zum Bauen über
ein oder mehrere Chatfenster, und es ist derselbe Maßstab, der später für ein
**lokales Modell offline** gilt. Ausgeführt unter
[Der Antrieb](#der-antrieb-nutzen-je-token). Der zweite Grund steht daneben:
weniger Weisung, ohne dass die Kontrolle mitgeht —
[hier](#weniger-weisung-ohne-kontrollverlust).

## Schnellstart

```bash
git clone https://github.com/maxron84/team-kit.git ~/Source/team-kit
cd ~/Source/team-kit
bash bash/kit-einrichten.sh ~/Source/mein-projekt
```

`kit-einrichten.sh` prüft die Maschine (Bordmittel, Zeilenenden, Dateisystem,
Auth) und übergibt dann an `install.sh`. Wer die Maschine schon eingerichtet
hat, ruft den Installer direkt auf: `bash bash/install.sh ~/Source/mein-projekt` —
oder, nach `--verknuepfen`, von überall mit
`bash ~/.claude/scripts/team-init.sh <zielpfad>`.

**Windows** geht denselben Weg, aber **in einer WSL2-Distro** und mit dem Repo
im Linux-Dateisystem. Die ganze Routine für beide Plattformen, mit IDE (VS
Codium bzw. VS Code) und Agenten-Werkzeug, steht in
[doku/einrichtung.md](doku/einrichtung.md).

Ein Befehl, ein kurzes Aufnahme-Interview, danach liegen 336 Dateien im
Zielprojekt: der gehärtete Bau-Loop, das Read-Only Red Team, der Fixer, der
Forensiker, die Kostenmechanik, die Bootstrap-Dateien, die Bedienanleitung
`TEAM.md` und 3082 Regressionstests.

> **Was „Version" hier heißt.** Das Kit veröffentlicht **keine Releases**;
> ausgeliefert wird der **Quellstand** dieses Repos. Die Versionsnummer ist die
> letzte geschriebene CHANGELOG-Sektion, nicht das, was du beim Klonen bekommst
> — und der Quellstand ist ihr regelmäßig **voraus**. Was seit der Marke
> abgetragen wurde, steht vollständig unter [`[Unreleased]`](CHANGELOG.md) und
> reicht bis zum jeweils höchsten Backlog-Eintrag. Wer ein Projekt
> aktualisiert, zieht damit **den Quellstand**, nicht die Marke.

**Letzte Versionsmarke: 2.13.1** (2026-08-25). Drei Fehlerbehebungen aus dem Feld,
ausgelöst durch eine Frage statt durch eine rote Zeile: „Hängt der Installer
beim Selbsttest?" Er hing nicht — er war **stumm** (`BL-176`), und ein stummer
Lauf ist von einem hängenden nicht zu unterscheiden. Beim Nachsehen lag
darunter der schwerere Fund: **`TEAM.md` fiel durch jedes Update** (`BL-175`),
die Bedienungsanleitung eines aktualisierten Projekts blieb auf dem Stand des
Einzugstags. Dessen Rest wurde `BL-177`: Ein Projekt, das vor `BL-139` einzog,
behält seinen kaputten Regeltext — beide Installer melden das jetzt, ohne ihn
anzufassen.

**Der Nachweis aus 2.13.0** (2026-08-25) steht unverändert: Der
Selbsttest des Kits ist auf einer echten Windows-Maschine vollständig
durchgelaufen — **11 von 11 Stufen, 141 Prüfungen grün**. Bis dahin war die
pwsh-Bahn an mehreren Stellen geschrieben und nie ausgeführt worden (`BL-146`),
also eine Behauptung mit Testkörper.

**Der Ertrag waren die sechs Läufe davor.** Der Erstlauf hat sechs Einträge
erzeugt, und fünf davon sind auf einem Linux-Wirt prinzipiell unsichtbar: zwei
Werkzeuge, die unter der Windows-Codepage auf ihrer **Erfolgs**-Spur starben;
eine Vorflug-Prüfung, die eine Maschine für unbereit erklärte, auf der die
native Bahn tadellos läuft; ein `--verknuepfen`, das „✓ Verknüpft" meldete und
eine **Kopie** anlegte; eine Syntaxprüfung, die null statt achtzehn Dateien sah;
und ein Gleichstands-Prüfer, der **an seinem eigenen Befund starb**, weil `diff`
mit 1 endet, wenn es etwas findet. Keiner der fallenden Fälle wurde grün
gedreht.

**Offen sind 32 Einträge.** Einer kommt aus der Triage vom 2026-12-03
(`Feld H`), einer aus der vom 2026-10-28 (`Feld H`), einer aus der vom
2026-10-17 (`Feld F`). Alle drei gehören in den Strang von Skizze H, die der
Owner am 2026-12-03 entschieden hat: `BL-354`, `BL-364` und Teil B von
`BL-340` (Teil A steht seit dem 2026-12-05). Seit dem 2026-12-06 wird der
Strang gebaut: Die erste Welle, die Programm-Stufe im Bau (`BL-352`), ist
abgetragen, und `BL-354` hat damit seine erste Ebene, die Vorgabe je Rolle.
Die zweite Welle brachte dieselbe Naht für Harry, Marv, Frank und Axel; von
`BL-364` bleibt der Wächter über die zwei Fassungen je Rolle, er kommt mit
der Werkbank ins Kit. Am selben Tag lief die erste Abnahmekaskade in
`Feld H` lokal durch die Vollautomatik, und fünf Einträge kamen aus ihr
dazu (`BL-377` bis `BL-381`): eine Klammer-Falle in der Konfiguration, ein
Update, das einen Test des Projekts unbemerkt bricht, eine Startprüfung,
die die Planungssitzung im falschen Ordner sucht, eine Bauzeile, die sich
ohne Log nicht als lokal nachtragen lässt, und ein Abschlussbericht, der
das Beutebuch je Commit-Hash auflistet. Keiner hält den Strang auf. Die dritte
Welle, der Zuruf für einen Lauf, hat drei davon mitgebaut (`BL-377`, `BL-380`,
`BL-381`), die vierte, der Architekt im Loop, `BL-379`, die sechste, der
Rückkanal als Pflicht, `BL-378`. Beim Nachweis der dritten Welle kam ein kit-eigener dazu: Die Startprüfung
übersieht eine ungebuchte Sitzung von kurz vor Mitternacht, wenn das Ledger
nur Zeilen von heute trägt (`BL-382`). Beim Umzug der Werkzeuge in Welle S5d
blieb die Fenster-Messung in `Feld H`: Sie braucht das Python-Paket von LM
Studio und Windows (`BL-383`, Entscheid des Owners). Bei der Vorbereitung
des ersten lokalen Projekts fiel auf, dass `team-status` den Weg des
Architekten nicht nennt (`BL-384`). Beim Anlegen von `Feld J`, dessen Produkt
in Bash steht, zeigte sich, dass die Werkbank nur Python kennt (`BL-385`); sie
lernt Bash, bevor `Feld J` plant (Entscheid des Owners). Dabei führte der
Installer einen Cache-Ordner als Bestand des Test-Ordners (`BL-386`). Unter
Windows soll die Werkbank danach pwsh lernen (`BL-387`, Auftrag des Owners).
Im ersten Gespräch mit dem Berater in `Feld J` gab der Owner dem Kit auf,
jede Kaskade auf eine Verantwortung zu schneiden (`BL-388`). Das Gegenlesen
des Mitschnitts brachte Lehren für das Briefing des Beraters (`BL-389`).
Beide hat die Welle S7e am selben Tag gebaut. Beim Lesen für die nächste
Welle fiel auf, dass `bau` den Stack der eigenen Vorlage abwies (`BL-390`);
die Welle S8a hat ihn behoben, und seitdem kennt die Werkbank den Stack
`bash`. Das Update von `Feld J` zeigte einen Selbsttest, der in einem ganz
lokalen Projekt rot ist (`BL-391`), und einen Stand, der einen Auftrag ohne
Plan übersieht (`BL-392`); beide hat die Welle S7f am selben Tag behoben.
Am Abend war die Welle S8 fertig: Die Werkbank baut, plant und prüft Bash
(`BL-385`). Offen sind dazu das Interview der Werkbank, das Bash nicht kennt
(`BL-393`), und auf Entscheid des Owners die nächsten Sprachen des lokalen
Kits, jede erst nach einer Probe mit dem lokalen Modell (`BL-394`): PowerShell,
ein Frontend in plain HTML, CSS und JS (`BL-395`) und Dart/Flutter für
Android-Apps (`BL-396`). Damit die Qualität nicht am Modell hängt, bekommt das
lokale Kit Wissen je Sprache: kurze, geprüfte Karten für Berater und Planer
(`BL-397`). Die Mechanik und die Karten für Bash hat die Welle S9a gebaut, die
für Python die Welle S9b. Seit S9c prüft `bau` jede geänderte Datei mit
`shellcheck` oder `ruff`, und nur was eine Änderung neu hineinbringt, lässt
einen Versuch scheitern; `BL-397` ist damit abgetragen. Aus `Feld B` kam am
selben Tag eine Meldung: Die Agenten-CLI löscht ihre Sitzungsprotokolle nach 30
Tagen, und ein Closeout, der später kommt, sieht die Lücke nicht (`BL-398`). Der erste Plan in Bash
in `Feld J` lief lokal durch, ließ sich aber nicht bauen: Ein Befehl steckte in
einer Zeichenkette, und die Tests früherer Stufen brachen an späteren
(`BL-399` bis `BL-402`). Der Owner hat entschieden, erst das Kit zu verbessern
und dann neu zu planen. Das hat die Welle S10 am selben Tag getan: Ein Skript
in Bash lässt sich jetzt Funktion für Funktion testen, der Testschreiber
bekommt Karten, `plan` weist Befehle in Zeichenketten ab und fährt in der
Selbstprüfung auch die Tests der früheren Stufen. Der zweite Plan lief durch,
und alle Tests waren zusammen grün; aber fünf lasen die echte Maschine über
einen Namen, den der Testschreiber aus einer Karte abgeschrieben hatte, und die
Zeile zum Kopieren trug ein Label (`BL-404` bis `BL-406`). Dazu kamen ein
Selbsttest, der in einem ganz lokalen Projekt 0 USD im Ledger nicht verträgt
(`BL-403`), und ein Kopfkommentar, den keine Stufe ersetzen kann (`BL-407`).
Der Owner hat wieder entschieden, erst das Kit zu verbessern. Das hat die Welle
S11 am selben Tag getan: Der Testschreiber sieht im Plan die Skripte der
früheren Stufen, die Selbstprüfung weist einen Test ab, der eine Quelle nicht
oder unter falschem Namen ersetzt, die Karten tragen das Präfix des Projekts,
und die Karte zum Titel einer Stufe kommt zuerst (`BL-403` bis `BL-406`). Der
dritte Plan brach an Stufe 4 ab, weil ein Test das Skript als Prozess startete,
obwohl seine Stufe den Ablauf nicht ändert (`BL-408`); dabei zeigte sich, dass
die Karten `sudo` voraussetzen (`BL-409`). Die Welle S12 hat das erste am selben
Abend gebaut: Den Ablauf als Prozess prüft nur noch der Test der Stufe, die den
Startblock anlegt oder ändert, und wer einen Test neu schreibt, erfährt, warum
der alte rot war. Der vierte Plan brach wieder an Stufe 4 ab: Der Test der
ersten Stufe prüfte einen Startblock, der nur ein Platzhalter war, und die
Runden schrieben die falsche Seite neu (`BL-410`); dazu kam `eval` an der
Prüfung vorbei (`BL-411`), und ein Test rief das echte apt (`BL-412`). Die
Welle S13 hat die ersten beiden am selben Tag gebaut: Den Platzhalter eines
neuen Skripts prüft der Test seiner Stufe nur über Funktionen, einen Grund, den
das Programm selbst erkennt, urteilt keine Runde, und `plan` weist `eval` ab.
Der fünfte Plan hielt beim Fokus an, weil jede Naht das Skript mit `.sh` nannte
(`BL-413`); dabei fiel eine Funktion `start` auf, die so heißt wie der Startblock
im Schnitt (`BL-414`). Die Welle S14 hat das erste am selben Abend gebaut:
Der Fokus schreibt eine solche Naht ohne Endung in den Plan. Der sechste Plan lief
durch und ist grün; der Owner behielt ihn. Offen blieben ein Test, der ein
Skript ohne Attrappe startet (`BL-415`), und eine Stufe, die `BASH_VERSION`
überschreibt (`BL-416`). Der Bau lief durch, und Kaskade 1 ist abgeschlossen; die
Fix-Phase zeigte drei Lücken (`BL-417` bis `BL-419`). Danach ließ der Owner das
Projekt löschen; seit Welle S15 legt `install --lokal` statt `CLAUDE.md` eine
kurze `AGENTS.md` an. Wer ein Projekt von Hand einrichtet und nur mit Cline
arbeitet, folgt dem [Howto](doku/howto-lokal-mit-cline.md). Offen bleiben
die Schlussmeldung von `install --lokal`, die noch die Schritte für Claude Code
nennt (`BL-421`), und der Strom je lokalem Lauf: Lokal bucht das Kit kein Geld,
Energie misst nur der Benchmark; den Preis je kWh legt jedes Projekt fest,
Vorgabe 35 Cent (`BL-422`). Beim Einrichten brach der Selbsttest ab, weil ein
Test des Kits die `CLAUDE.md` verlangte; Welle S15b hat das behoben (`BL-423`).
Offen ist, dass der Installer jeden Prüfbefehl still hinnimmt, auch einen ohne
Ordner (`BL-424`). Seit Welle S16 meldet die Werkbank auf dem Bildschirm, was sie
tut: je Schritt eine Zeile mit Uhrzeit und Stufe (INFO, WARNING, ERROR), dazu
Anfrage, Lebenszeichen alle 30 s und Ende jeder Antwort des Modells (`BL-425`).
Zu OpenRouter wechselt der Berater nur von Hand und mit Neustart; künftig soll
der Vermittler einen Kreis erkennen und melden, gewechselt wird weiter nur auf
Zuruf (`BL-426`).
Das Howto hat seit dem 2026-12-12 Tipps zur Laufzeit (`BL-427`). Welle S17 hat
am selben Tag einen Fehler aus dem Feld behoben: Ein frisches Projekt mit Bash
als Sprache kam nicht über die erste Stufe, weil ein leerer Bestand nur bei
Python als grün galt (`BL-428`).
Welle S18 hält in Bash den Startblock am Ende: Das Modell hatte Funktionen
dahinter gehängt, und die Stufe, die ihn verdrahten sollte, galt dann bei jeder
richtigen Lösung als Änderung außerhalb (`BL-429`). Welle S19 nimmt dem Berater die
Verzögerungen, die danach auffielen: Der Vermittler setzt eine Denkstufe und
meldet je Antwort, was das Modell tat (`BL-430`), er meldet ein Schreiben in
den Produktivcode (`BL-431`), ein Cache von Python hält die Sequenz nicht mehr
an (`BL-432`), und `stand` sagt, wenn nach einem Halt ein Update kam
(`BL-433`). Welle S20 lässt Axel ein Doppel auch in einem Projekt in Bash
erkennen; zwei Funde, die ein Fix schon behoben hatte, gingen sonst an den
Menschen (`BL-436`). Welle S21 nimmt einen Cache von Python aus der
Schlussmeldung des Updates, die riet, ihn zu committen (`BL-437`). Welle S22 gibt dem
Berater im Abschluss die richtigen Belege zu Funden, deren Fehler schon behoben
ist, und nennt ihn, wenn er die Sperre von LM Studio hält (`BL-438`, `BL-439`).
Welle S23 gibt dem Howto eine Übersicht vorn und dem Berater gegliederte
Antworten, ab einer Schwelle kurz und ausführlich (`BL-440`, `BL-441`).
Welle S24 lässt das Kit beweisen, was nur ein großes Modell sähe: ein Doppel, einen
Auftrag für schon Behobenes, die nächste Kaskade; der Mensch antwortet nur noch mit
„ja“ oder A, B, C (`BL-442`), und `--lokal` nimmt den Cache von Python aus Git
(`BL-443`).
Welle S25 fängt einen Auftrag mit neuer Testdatei vor dem Modell ab (`BL-444`)
und nennt einen Plan aus einem roten Lauf beim Namen, samt `werkbank.py verwerfen`
(`BL-445`).
Welle S26: Läuft der Berater nicht, hält Cline die Nachricht an und nennt den
Befehl, der ihn startet; der Hook startet selbst nichts (`BL-446`).
Welle S27 lässt eine Stufe, die nichts Neues bringt, schon im Plan auffallen
(`BL-448`); `stand` nennt danach den Closeout statt eines neuen Laufs (`BL-449`),
den uncommitteten Ledger (`BL-447`) und die Domäne (`BL-450`).
Welle S28 startet den Berater, wenn er nicht läuft: Der Hook tippt den Befehl
in das Terminal des Projekts in tmux, wie der Mensch es von Hand täte (`BL-451`).
Welle S29 lässt einen alten Test, den eine Stufe mit Absicht ändert, schon im Plan auffallen und
anpassen, wenn der Auftrag ihn nennt (`BL-453`); `verwerfen` räumt einen committeten Plan, solange
nichts gebaut ist (`BL-452`), und der Berater gibt die Sequenz wörtlich weiter (`BL-454`).
Welle S30 macht die Werkbank einstellbar: `werkbank.py einstellen` zeigt und ändert
Hoster (LM Studio oder vLLM), Adresse, Schlüssel und Modell je Rechner, jederzeit (`BL-455`).
Welle S31 lässt eine Naht des Fokus mit dem Ordner davor gelten, statt `plan` daran scheitern zu lassen
(`BL-456`).
Welle S32 gibt der Kaskade wieder ihre Größe: eine Verantwortung, meist 3 bis 5 Stufen (`BL-457`); ein
Fehler des Plans ist kein Fund (`BL-458`), und das Buchen der Kosten committet den Ledger mit (`BL-459`).
Welle S33 spart Runden: Die Sequenz fährt der Mensch mit einem Befehl, den `stand` nennt (`BL-460`), Plan
und Aushärtung laufen in einer Zeile (`BL-461`).
Welle S34 lässt `stand` eine schon gebuchte Kaskade erkennen: nur noch der Commit, kein zweites Buchen
(`BL-462`).
Welle S35 fährt nach dem Bau der Werkbank die volle Suite (`BL-464`) und strafft das Briefing des Beraters:
kein Neustart von Hand, die Zeile frisch aus `stand`, Exit 46 am Ende der Sequenz als normaler Gang
(`BL-465` bis `BL-467`).
Offen sind ein zweiter Agent auf CPU und RAM (`BL-434`),
OpenCode als Alternative zu Cline (`BL-435`) und ein Berater, der die Läufe auf Freigabe selbst startet
und die Kaskade durchfährt (`BL-463`, auf Wunsch des Owners nicht jetzt).
Fünf sind zum Teil gebaut, zwei davon mit Absicht. Einer ist ein
Vorschlag des Owners vom 2026-11-24: eine siebte Rolle, ein Coach gegen die
kognitive Schuld des Menschen (`BL-358`); vor dem Bau stehen eine Probe von
Hand und eine Skizze.
`BL-247` hat seinen ersten Schritt: Das Ledger trägt jetzt die Messung — Token
je Modell und Sorte — statt nur ihres Dollarwerts, und eine lokal gebaute
Stufe trägt die Kennung `lokal` statt eines Dollarbetrags. Den zweiten Schritt, die
Dollar aus den Token nachzurechnen, verschiebt die Meldung selbst, bis es
Ledger-Zeilen gibt, gegen die er sich prüfen lässt. `BL-243` hat seinen kleinen
Vorschlag (zehn Sätze für Menschen vorneweg in jedem Abschluss-Doc); das
Projekttagebuch mit eigener Rolle kommt erst nach einer Probeausgabe von Hand.

**Alle übrigen sind abgetragen** — die aus der Triage vom 2026-10-03 am
selben Tag, auch die fünf, die auf eine Entscheidung warteten (`BL-193`,
`BL-194`, `BL-204`, `BL-206`, `BL-219`); die elf aus der Triage vom
2026-10-09 (`BL-315` bis `BL-325`, zwölf Meldungen aus `Feld B` und
`Feld F`) ebenfalls am selben Tag; die zwei aus der Triage vom 2026-10-12
(`BL-326`, `BL-327`) und fünf aus der vom 2026-10-17 (`BL-328`, `BL-331`,
`BL-338`, `BL-342`, `BL-343`) am 2026-10-18; am 2026-12-04 sieben aus der vom
2026-10-17 (`BL-329`, `BL-332`, `BL-334`, `BL-339` und die Startprüfung
`BL-330`, `BL-333`, `BL-336`), zehn aus der vom 2026-10-28 und ihrem Nachzügler
(`BL-344` bis `BL-350`, `BL-355` bis `BL-357`) und acht aus der vom
2026-12-03 (`BL-359`, `BL-363`,
`BL-361`, `BL-365`, `BL-366`, `BL-373`, `BL-371`, `BL-367`); am 2026-12-05
`BL-335`, `BL-368`, `BL-369`, `BL-372`, `BL-374`, `BL-341`, `BL-360`, `BL-376`,
`BL-353`, `BL-375`, `BL-337`, `BL-362`, `BL-370` und `BL-351`; am 2026-12-06
`BL-352` und mit der dritten Welle `BL-377`, `BL-380` und `BL-381`; am 2026-12-07
mit der vierten `BL-379`. Die Begründung jeder
Entscheidung steht im Archiv bei ihrem Eintrag. Dass
Feldmeldungen offen *dastehen*, ist die Absicht des Rückkanals: Sie sind
erfasst, begründet und nach Wirkung sortiert, statt in Sitzungsprotokollen zu
verschwinden.

Alles in [plans/backlog.md](plans/backlog.md). Abgetragenes steht in
[plans/backlog-archiv.md](plans/backlog-archiv.md) (372 Einträge).

---

## Inhalt

> **Zum ersten Mal hier? → [doku/einrichtung.md](doku/einrichtung.md).**
> Klonen, Maschine einrichten, in ein Projekt einbinden — für **Linux** und für
> **Windows mit WSL**, mit IDE- und Werkzeug-Beispielen, einer Gegenprobe und
> elf Fehlerbildern. Dort steht auch die Trennlinie, die für dieses Kit
> tragend ist: **was Pflicht ist und was nur Beispiel.**

**Diese Seite:**

| Abschnitt | Worum es geht |
|---|---|
| [Was das ist — und für wen](#was-das-ist--und-für-wen) | Regiepult statt Autopilot — und die Betriebsbedingung dahinter |
| [Was das T.E.A.M. ist](#was-das-team-ist) | Die sechs Rollen und das Prinzip *Finder ≠ Fixer* |
| [Der Antrieb](#der-antrieb-nutzen-je-token) | Nutzen je Token: vier Hebel, die Gegenrechnung zum Chatfenster, die Rolle von Git |
| [Weniger Weisung, ohne Kontrollverlust](#weniger-weisung-ohne-kontrollverlust) | Der Tausch: Weisungsdichte gegen Prüfdichte — mit dem Tag, an dem die Tore drei Fehler fingen, die niemand gesucht hat |
| [Modelle](#modelle--agnostisch-aber-nicht-anspruchslos) | Zwei Stufen statt Modellnamen, sechs vorausgesetzte Fähigkeiten, Ziel lokal |
| [Herkunft](#herkunft) | Woher der Code kommt und wo er scharf gelaufen ist |
| [Installation](#installation) | `install.sh`, das Aufnahme-Interview, `--update` gegen `--force` |
| [Nach der Installation](#nach-der-installation) | Die sechs Schritte bis zur ersten Kaskade |
| [In ein bestehendes Projekt](#in-ein-bestehendes-projekt) | Schreibzone und Prüfumfang im Bestand (`BL-51`, `BL-52`) |
| [Aufbau des Kits](#aufbau-des-kits) | Welche Datei wo liegt — im Kit und im Zielprojekt |
| [Betrieb](#betrieb) | Befehle und Exit-Codes |
| [Rückkanal Feld → Kit](#der-rückkanal-feld--kit) | Wie ein Fund am Kit zurückkommt — und warum der Mensch sendet |
| [Grenzen](#grenzen) | Was belegt ist und was ausdrücklich nicht |
| [Lizenz](#lizenz) | MIT |

**Die Dokumentation.** `doku/` bleibt im Kit und wird **nicht** mitinstalliert —
die Bedienanleitung fürs Zielprojekt ist `TEAM.md`:

| Datei | Für wen | Inhalt |
|---|---|---|
| **[doku/einrichtung.md](doku/einrichtung.md)** | **wer das Kit auf eine Maschine holt** | **Die Routine: Klonen, Bordmittel, WSL, IDE, Auth, Einbinden, Fehlerbilder, Belegstand** |
| [doku/faq.md](doku/faq.md) | wer beim Aufsetzen oder im Betrieb hängt | Vier ganze Fragen statt Symptomzeilen: CLI nicht gefunden, Exit `42`/`43`, abgewählte Bahn zurückholen, Kosten höher als geschätzt |
| [doku/anhang-a.md](doku/anhang-a.md) | wer wissen will, *warum* es so gebaut ist | Die Warum-Schicht: Bauentscheide und Feld-Betriebslehren (A.0–A.13) |
| [doku/laufzeit-belege.md](doku/laufzeit-belege.md) | wer ein Programm baut, das erst im Lauf zeigt, was es tut | Spiele, Apps, Oberflächen: Belege aus dem Log statt vom Bildschirm, Proben ohne den Menschen, Vorlage für Handabnahmen (`TEAM_LAUFZEIT_BELEG`) |
| [doku/regel-inventar.md](doku/regel-inventar.md) | wer eine Regel der Vorlage ändert | Jede Regel als NORM/HERLEITUNG/HISTORIE, mit Träger und wörtlichem Zitat |
| [CHANGELOG.md](CHANGELOG.md) | wer eine bestehende Installation nachzieht | Jede Änderung mit Begründung und Feldbeleg |
| [CONTRIBUTING.md](CONTRIBUTING.md) | wer einen Fund am Kit zurückmelden will | Der Meldeweg, die Redaktionsregel, was ein Code-PR nachweisen muss |
| [plans/backlog.md](plans/backlog.md) | wer am Kit mitbaut | Offene Punkte (Abgetragenes im [Archiv](plans/backlog-archiv.md)) |
| [plans/windows-nativ.md](plans/windows-nativ.md) | wer die pwsh-Bahn versteht oder erweitert | Der Bauplan der zweiten Bahn: Anlass, verworfene Alternativen, Stufen, Abnahmekriterien |
| [plans/windows-nachweis.md](plans/windows-nachweis.md) | wer den Windows-Nachweis fährt | Was die Bau-Maschine ohne `pwsh` nur blind schreiben konnte und was ein Entscheid vor einem Bau unter Windows belegt sehen will: die Befehle für die pwsh-Sitzung und je Eintrag ein Punkt zum Abhaken. Eine Claude-Code-Sitzung im Kit-Klon auf Windows meldet beim Start die offenen Punkte (`SessionStart`-Hook in `.claude/settings.json`) |
| [plans/roadmap-skizzen.md](plans/roadmap-skizzen.md) | wer eine Idee sucht statt einer Aufgabe | Ungehärtete Stränge — bewusst noch kein Plan. Hier stehen die drei Vorhaben, die der Kopf dieser Seite in Orange nennt: gepackte Auslieferung (E), Codex als zweite CLI (F), englische Fassung (G) |
| `TEAM.md` | der Stakeholder im Zielprojekt | Bedienanleitung — wird installiert und liegt danach im Projekt |

---

## Was das T.E.A.M. ist

Sechs KI-Rollen unter der Regie **eines** Menschen (des *Stakeholders*):

| Rolle | Aufgabe | Darf Produktivcode ändern? |
|---|---|---|
| **Ralph** | Bau-Loop, arbeitet den Plan Stufe für Stufe ab | ja |
| **Der Architekt** | plant Kaskaden, setzt Caps, macht den Closeout | nur im Ausnahmefall |
| **Frank** | Ad-hoc-Fixes außerhalb des Loops | ja |
| **Harry** | Red Team Security — greift an, fixt nicht | **nein** (Guard) |
| **Marv** | Red Team Chaos — bricht Dinge, fixt nicht | **nein** (Guard) |
| **Axel** | Forensiker für die harten Fälle, starkes Modell | **nein** (Guard) |

Tragendes Prinzip: **Finder ≠ Fixer.** Wer einen Fehler findet, behebt ihn nicht
selbst — das macht Frank. Jede Übergabe läuft über das Beutebuch und bleibt
nachvollziehbar.

## Der Antrieb: Nutzen je Token

**Der eigentliche Antrieb dieses Kits ist Kosten/Nutzen.** Ein Rollenteam mit
Loop ist kein Selbstzweck: **Graphen und Loops sind der heutige Stand der
Technik**, um sich einem guten Ergebnis *iterativ* zu nähern — Schritt für
Schritt, Commit für Commit, mit einer menschlichen Abnahme dazwischen. Kommt
morgen eine bessere Mechanik, wird sie getauscht; das Ziel bleibt.

Bewusst formuliert als **Nutzen je Token**, nicht als „Kosten pro Monat". Wer in
Token rechnet statt in Dollar, hat die Rechnung schon aufgestellt, die für ein
**lokales Modell offline** gilt — dort kostet nicht der Token Geld, sondern
Zeit, Strom und Kontextfenster. Es ist dieselbe Optimierung mit anderen
Einheiten, und deshalb ist das
[local kit](#modelle--agnostisch-aber-nicht-anspruchslos) kein Anhängsel,
sondern die Konsequenz: Wer sich heute an ein volles Kontextfenster gewöhnt,
kann später nicht auf ein kleines Modell wechseln. Wer heute mit engen Stufen
auskommt, kann es.

**Vier Hebel — alle gebaut, alle im Feld gefahren:**

| Hebel | Was dahintersteckt |
|---|---|
| **Zwei Stufen statt eines Modells** | Die Rollen kennen keine Modellnamen, sondern `TEAM_MODEL_LOOP` und `TEAM_MODEL_STRONG`. Die **Masse** der Aufrufe (Bau-Loop, Sweeps, Fixes) läuft auf der günstigen Stufe; die starke läuft **nie im Dauer-Loop**, sondern fallweise — ein Fall pro Aufruf |
| **Caps mit zwei Schwellen** | Soft-Cap = Hinweis, Hard-Cap = Airbag. Die Trennung ist eine bezahlte Feldlehre (`HM-32`): Ein zu enger Cap greift **nach** dem bereits bezahlten Aufruf und wirft plausible Arbeit per Rollback weg — er spart nichts, er **vervielfacht** |
| **Messen statt schätzen** | Jeder Aufruf schreibt seinen Preis ins Ledger, getrennt nach API-Geld und Abo-Gegenwert. `--budget` zeigt den Kontostand, `--ledger-pruefen` sucht die Lücken, `kosten.py sitzung-messen` holt die interaktiven Sitzungen nach, die von sich aus keinen Wert melden, und `sitzungen-pruefen` findet die, die noch fehlen |
| **Der Commit als Buchungseinheit** | Eine Stufe = ein Commit = eine Ledgerzeile. Damit ist „was hat dieses Feature gekostet" keine Schätzung, sondern eine Abfrage — siehe unten |

### Was das gegenüber einem Chatfenster ändert

In einem Chatfenster wächst der Kontext **monoton**: Jeder Folgeschritt trägt
die gesamte Vorgeschichte mit, auch die verworfenen Zwischenstände. Caching
verbilligt das, aber es schafft es nicht ab. Und am Ende weiß niemand, was
welcher Schritt gekostet hat — im Abo gibt es dafür nicht einmal eine Zahl auf
der Konsole.

Der Loop dreht beides um. Jeder Rollenaufruf ist ein **eigener Prozess** mit
*genau* dem Kontext, den die Stufe braucht: die Regeldatei, der aktive Plan,
die eine Stufe. Was die vorige Stufe an Irrwegen produziert hat, ist nicht
mehr im Kontext — es steht im Commit, wo man es nachlesen kann, wenn man will,
und wo es nichts kostet, wenn man nicht will. Der Preis jedes Aufrufs kommt als
Zahl zurück und landet in der Buchhaltung.

Belegt ist das an `Feld A`: 33 Kaskaden, 157 Stufen, 49 Loop-Läufe,
rund 1265 USD Abo-Gegenwert — **vollständig geledgert**, aufgeschlüsselt bis
auf die Stufe. Nicht, weil die Summe klein wäre, sondern weil sie **bekannt**
ist. Was sich nicht messen lässt, lässt sich auch nicht optimieren; genau
deshalb waren die drei teuersten Kit-Fehler dieses Jahres alle Löcher in der
**Kostenerfassung** und nicht im Bau-Code.

### Warum Git hier mehr trägt als anderswo

**Feine, atomare Commits sind kein Alleinstellungsmerkmal** — im gesamten
Umfeld des agentischen Programmierens gelten sie als empfohlene Praxis, und das
zu Recht. Der Unterschied liegt darin, **wer** sie durchsetzt und **wozu** sie
dienen.

Anderswo ist der Commit eine **Empfehlung an den Menschen**, und der Rückweg
ist typischerweise ein **editor-lokaler Snapshot** — ohne Diff, nicht teilbar,
nicht in der Historie, beim Maschinenwechsel weg. Hier ist der Commit ein
**Zustandsübergang der Maschine** und trägt drei Lasten gleichzeitig:

1. **Bedingung des Fortschritts.** Ralph schaltet `.ralph-state` erst **nach**
   dem Commit weiter. Eine Stufe ohne Commit ist kein halber Erfolg, sondern
   eine eigene, benannte Fehlerklasse mit eigenem Exit-Code (`43`) — weil die
   Verwechslung mit „Fehler" im Feld viermal die bereits bezahlte Arbeit
   gekostet hat (zusammen 19,47 USD).
2. **Buchungseinheit des Geldes.** Ein Snapshot kostet nichts und bucht nichts;
   er ist ein Undo. Ein Commit hier ist die Zeile, an der Ledger, Cap und
   Rollback ansetzen. Deshalb ist auch der Rollback keine kostenlose Geste: Er
   wirft bezahlte Arbeit weg, und genau das ist der Grund, warum die Caps
   großzügig stehen.
3. **Prüfeinheit des Menschen.** Eine Stufe je Commit ist die Menge, die ein
   Stakeholder noch verantworten kann — und die er, wenn es klemmt, als Diff
   auch noch lesen kann. Die Feinkörnigkeit ist keine Ordnungsliebe — sie ist
   die **Portionierung, in der Kontrolle überhaupt ausübbar bleibt**, und damit
   die Verbindung zurück zu „für wen".

**Und die Grenze, damit es keine Sparversprechen gibt:** Das Kit senkt nicht
den Preis pro Token. Es senkt die **Zahl der Token, die für nichts verbrannt
werden** — durch enge Stufen, billige Rollen, abgebrochene Leerläufe und
dadurch, dass doppelte Arbeit überhaupt sichtbar wird. Die 1265 USD aus
`Feld A` sind der Beleg dafür, dass hier gearbeitet wurde, nicht dafür, dass es
umsonst war.

## Weniger Weisung, ohne Kontrollverlust

**Der Kontrollverlust, den man beim agentischen Arbeiten fürchtet, ist nicht,
dass die Maschine etwas Falsches tut — es ist, dass sie es tut und niemand es
merkt.** Wer das ernst nimmt, hat zwei Auswege: über die Schulter schauen oder
Tore bauen. Das Erste skaliert nicht und ist genau das Micromanagement, das man
loswerden wollte. Das Zweite ist die Bauidee dieses Kits.

**Weniger Weisung ist deshalb kein Nachlassen der Kontrolle, sondern ihre
Verlagerung** — weg vom Zusehen, hin zum Abnehmen. Der Stakeholder sagt, **was**
gilt, und urteilt am Ergebnis; das **Wie** setzt die Mechanik durch, an Stellen,
an denen ohnehin niemand danebenstünde. Der Tausch heißt: **Weisungsdichte gegen
Prüfdichte.** Und Prüfdichte arbeitet, während man etwas anderes tut.

**Die Anekdote dazu ist der 2026-09-04 in `Feld B`**, und sie taugt, weil sie
schlecht ausging und trotzdem gut endete. Ein Auftrag, ein Satz — *Merge-Konflikt
lösen, danach die Neuigkeiten erfassen und abarbeiten* —, dann kein Zusehen mehr.
Was die Tore in dieser einen Sitzung gefangen haben:

- **Vier falsche Zahlen, bevor irgendetwas committet war.** Zwei Backlog-Einträge
  mussten umnummeriert werden, weil dieselben Nummern anderswo schon vergeben
  waren. Damit stimmten die Zahlen im README nicht mehr — `kit-readme-pruefen.py`
  nannte alle vier Stellen sofort (`BL-224`).
- **Einen Totalausfall, der vier Commits lang unbemerkt mitlief.** Die Suite fiel mit
  **98 roten Fällen — alle auf der pwsh-Bahn, keiner auf der bash-Bahn.** Ein
  zitiertes Kommentar-Endezeichen hatte `pwsh/lib.psm1` zerlegt: Dort lud kein
  Modul mehr, also lief keine Rolle, kein Entrypoint, kein Werkzeug.
  Eingeschleppt hatte es ein **Fix**, der auf der *anderen* Bahn grün abgenommen
  worden war; danach liefen noch vier Commits darüber hinweg, drei davon selbst
  Fixes mit eigenen Wächtern (`BL-229`).
- **Einen Fehler im eigenen Fix, noch am selben Tag.** Die neu gebaute Erkennung
  „kein Modell kam zum Zug" war auf der bash-Bahn rot und auf der pwsh-Bahn grün
  — die pwsh-Fassung las nur das *erste* ihrer Argumente. Gesehen hat das kein
  Mensch, sondern die **Doppelbahn**: dieselbe Zusicherung, zwei Shells
  (`BL-228`).

**Und die Gegenrichtung, damit daraus kein Werbetext wird.** Ein Wächter, der
falsch meldet, ist schlechter als keiner: Ein zusätzlicher, rein textueller
Prüfer für denselben Fund lieferte fünf Fehlalarme — er wurde **verworfen, nicht
eingebaut**.
Wo die Mechanik nicht sicher urteilen kann, urteilt sie gar nicht; dieselbe
Fehlerrichtung wie bei `BL-160`. Und die 21 roten Fälle, die am Ende des Tages
noch standen, sind **nicht** verschwunden — sie sind benannt, vorbestehend und
unverändert.

**Die Bilanz der Sitzung ist deshalb nicht „drei Funde behoben".** Sie ist: Jeder
Fund brachte seinen eigenen Wächter mit, und jeder Wächter musste vorführen, dass
er **ohne** den Fix rot wird. Genau das ist der Unterschied zwischen einem
Menschen, der weniger hinsieht, und einem Menschen, der weniger hinsehen
**muss**.

## Modelle — agnostisch, aber nicht anspruchslos

**Das Kit legt sich auf kein Modell fest, weder heute noch künftig.** Die
Rollen-Skripte kennen keine Modellnamen, sie kennen zwei **Stufen**:

| Stufe | Variable | Default | Wer darauf läuft |
|---|---|---|---|
| schwach | `TEAM_MODEL_LOOP` | `sonnet` | Ralph (Bau-Loop), Harry und Marv (Sweep), Frank (Fixes) |
| stark | `TEAM_MODEL_STRONG` | `opus` | Axel (Forensik) — und die Architekten-Sitzung, die du selbst startest |

Beide stehen in [team/lib.sh](bash/lib.sh) und lassen sich pro Lauf
überschreiben (`TEAM_MODEL_LOOP=… ./vollautomatik.sh`). Es sind **Defaults,
keine Voraussetzung**.

Vorausgesetzt werden **Fähigkeiten**, nicht Anbieter. Das Niveau, auf dem sie
heute nachweislich reichen, ist das von **Sonnet** (schwache Stufe) und **Opus**
(starke Stufe). Ein Kandidat muss:

1. **eine große Regeldatei tragen** — `CLAUDE.md` wird bei jedem Rollenaufruf
   geladen (rund 40 KB) und ist die Grundlage jeder Auflage;
2. **Werkzeuge zuverlässig aufrufen** — Dateien lesen und schreiben, Shell,
   Tests starten, über viele Schritte hinweg;
3. **ein Ausgabeprotokoll durchhalten** — jede Rolle quittiert mit einem
   `<promise>`-Marker; wer ihn am Ende eines langen Laufs vergisst, produziert
   genau die Klasse „Arbeit fertig, Quittung fehlt" (`BL-41`);
4. **Auflagen einhalten, die niemand erzwingt** — die Read-Only-Rollen *könnten*
   Produktivcode schreiben; dass sie es nicht tun, ist zuerst Prompt-Disziplin
   und erst danach der Guard;
5. **ohne Rückfragen arbeiten** — die Läufe sind headless, es sitzt niemand
   daneben, der eine Zwischenfrage beantwortet;
6. **mehrstufige Arbeit selbst zu Ende bringen** — eine Stufe umfasst
   Produktivcode *und* die Tests, die sie beweisen.

**Stand heute** laufen alle automatisierten Rollen über **Claude Code**
(`claude -p`), die Weiterentwicklung des Kits selbst ebenfalls. Die eigentliche
Bindung ist dabei nicht das Modell, sondern die **CLI**: `team_claude()` in
`team/lib.sh` ist die **einzige** Stelle im Kit, die sie aufruft — dort hängen
das JSON-Ergebnisformat (`is_error`, `subtype`, `total_cost_usd`), der
Auth-Fallback und die Kostenmechanik dran. Wer das Kit auf eine andere Agenten-
CLI setzt, tauscht diese eine Funktion, nicht die Rollen.

**Die zweite CLI soll Codex werden** — und zwar als *zweiter* Weg neben Claude
Code, nicht als Ersatz: Erst wenn dieselbe Kaskade über zwei CLIs läuft, ist
belegt, dass die Bindung wirklich an einer Funktion hängt und nicht überall
verstreut. **Gebaut ist davon nichts**; im Kit steht dafür bis heute keine
Zeile Code. Das Abzeichen oben nennt Codex, weil es der beschlossene nächste
Schritt ist, und trägt deshalb 🟠 — *gewollt, nicht abgenommen*. Cline nennt
es, weil der Berater des local kit darin läuft (`consultant`, über einen
Vermittler zum lokalen Modell; Skizze H, Welle S7) — gebaut und an einem
echten Closeout (K44) geprobt und bestanden: Der Berater schreibt die
Antworten aus den Belegen, und `abschluss` prüft die Zahlen in „Für Menschen“
(S7d). Was ein
Zweitweg mitbringen muss und woran er gemessen wird, steht in
[anhang-a.md, A.11](doku/anhang-a.md); der Strang selbst als **Skizze F** in
den [Roadmap-Skizzen](plans/roadmap-skizzen.md).

**Das langfristige Ziel ist lokal.** Der Markt der Open-Weights-Modelle wird
beobachtet; sobald dort bezahlbare Fassungen die obigen Fähigkeiten halten,
werden sie **schrittweise von unten nach oben** zum Standard: erst die schwache
Stufe (Bau-Loop, Sweeps, Fixes — die Masse der Aufrufe und der Kosten), später
die starke (Forensik und Planung). Die Reihenfolge ist Absicht: Unten sind die
Aufgaben enger umrissen, die Läufe zahlreicher und ein Fehlschlag billiger; oben
entscheidet sich, ob ein Plan überhaupt taugt. Maßstab für den Wechsel sind
**nicht Benchmark-Zahlen, sondern die Zusicherungen dieses Kits**: `kit-test.sh`
grün, der Guard hält, das Promise-Protokoll wird durchgehalten, und der
Smoke-Test des Feldprojekts bleibt es auch. Bis dahin läuft die Entwicklung mit
den üblichen Cloud-Modellen weiter. Den Schalter dafür — je Rolle, je Stufe
oder auf Zuruf lokal, entfernt nur auf ausdrückliche Anweisung — skizziert
**Skizze H** in den [Roadmap-Skizzen](plans/roadmap-skizzen.md). Gebaut ist
davon die erste Ebene für den Bau: Mit `TEAM_WEG_RALPH=lokal` baut je Stufe ein
konfiguriertes Programm statt der Agenten-CLI, etwa eine Werkbank mit lokalem
Modell, und der Loop quittiert die Stufe am Diff (`BL-352`, Abschnitt in
`TEAM.md`). Seit Welle S5a bringt das Kit diese Werkbank selbst mit:
`install --lokal` legt sie nach `team/werkbank/`, und die Befehle des Baus,
der Prüfrollen und des Architekten zeigen auf sie (S5b, S5c); seit S5d mit
den Werkzeugen rund ums Modell, vom Stresstest bis zum Benchmark, seit S7 mit
dem Berater (`consultant`, Cline über einen Vermittler, ohne Käfig), seinem
Briefing und zwei Stützen ohne Modell (`stand`, `fakten`); ist Cline nicht im
Ordner des Projekts offen, weist der Vermittler ab (S7c). Seit S9a bringt sie
Wissen je Sprache mit: kurze, geprüfte Karten, die festlegen, wie das Projekt
programmiert, nachgeschlagen vom Berater (`wissen`) und mitgegeben in `plan`;
für Bash und Python stehen sie (S9b). Mit `TEAM_WEG_HARRY`, `_MARV`, `_FRANK` und `_AXEL` auf `lokal`
laufen auch die Prüfrollen über ihr Programm; das Kit prüft am Diff und am
Beutebuch, ohne Rückfall auf die CLI (`BL-354`). Für einen Lauf setzt der
Zuruf `--lokal`, `--openrouter` oder `--entfernt` den Weg, an jedem Einstieg;
„entfernt“ heißt im lokalen Kit `openrouter`, dasselbe Programm über
OpenRouter, und kein Weg wechselt von selbst. Auch der Architekt kann über
ein Programm planen, aushärten und abschließen: `TEAM_WEG_ARCHITEKT` und der
Einstieg `architekt`; das Programm committet nicht, und jeder Lauf bucht sich
selbst. Ziel ist seit dem 2026-12-06 ein Team, das ganz lokal läuft wie
zuletzt in `Feld H`: alle Rollen samt Plan und Abschluss, das Gespräch beim
Berater; entfernt nur in Ausnahmefällen über OpenRouter. Den Weg dorthin trägt
Skizze H. Als Hardware für lokale Modelle getestet sind bisher die Grafikkarten
RTX 5060 Ti 16 GB und RTX 5080; als Modellhoster werden derzeit LM Studio
(`lms`) und vLLM getestet (Owner, 2026-12-11). Als lokales Modell geeignet ist
[`qwen3.8-27b-gsq-rco`](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF)
(Owner, 2026-12-11).

## Herkunft

Der Code stammt aus dem **Ursprungsprojekt**, wo er über **22 Kaskaden**
scharf gelaufen ist (2026-07-10 bis 2026-08-01): reale Red-Team-Funde `HM-1`…`HM-53`,
Frank-Fixes, wirksamer Read-Only-Guard. Er wurde **nicht neu geschrieben**, sondern
übernommen und parametrisiert — die teuer gelernten Details bleiben erhalten.

Seither kommen die Befunde aus dem laufenden Betrieb. **Die Projekte werden
nicht genannt** — für den Beleg zählt nicht, wie sie heißen, sondern was sie
haben und was sie getan haben. Dafür tragen sie feste Kürzel:

> **Zahlen in dieser Tabelle nennen ihren Träger** — „86 Tests in Feld E" oder
> „86 Projekt-Tests", nie bloß die nackte Zahl. Sie beschreiben **fremde** Projekte;
> eine unqualifizierte Zahl ist eine Aussage über das **Kit**, und
> `kit-readme-pruefen.py` prüft sie als solche gegen die gemessene Fallzahl.
> Eine blanke Feldzahl hat `kit-test.sh` Stufe 3 schon einmal nach 45 Minuten
> abbrechen lassen (`BL-180`).

| Kürzel | Profil | Was dort gelaufen ist |
|---|---|---|
| **Ursprung** | Web-Projekt, Linux, bash-Bahn | 22 Kaskaden (2026-07-10 bis 2026-08-01), `HM-1`…`HM-53` — die Quelle des Codes |
| **`Feld A`** | Greenfield, Python mit Spiel-Engine, Linux, bash-Bahn | 33 Kaskaden, 157 Stufen, `HM-1`…`HM-93`, 49 `vollautomatik.sh`-Läufe, rund 1265 USD Abo-Gegenwert — vollständig geledgert (Stand 2026-08-11) |
| **`Feld B`** | Greenfield, Windows 11, **einbahnig pwsh** installiert | Erste Kaskade geplant, gebaut und abgeschlossen (2026-08-21) — der erste vollständige Kostenabschluss eines Projekts überhaupt |
| **`Feld C`** | Fremde, **gewachsene** Codebasis: Python/tkinter, Einstiegspunkt in der Wurzel, `src/`, `bin/`, gewachsene `tests/`, belegtes `plans/` | Gelesen (2026-08-11) und installiert (2026-08-13). **Keine** Kaskade — belegt ist der Einzug, nicht der Betrieb |
| **`Feld D`** | Greenfield, Linux, bash-Bahn: Electron + Python 3 + SQLite — Neubau, dessen tkinter-Vorgänger als reine Lesereferenz danebenliegt | Erste Kaskade geplant und gebaut (2026-08-23), Stufen 1–4 grün, Stufe 5 an der Umgebung blockiert. `BL-149`…`BL-151` — **drei Erstlauf-Funde**, alle aus dem Zeitfenster, das ein laufendes Projekt gar nicht mehr hat |
| **`Feld E`** | Greenfield, Linux, bash-Bahn: Dart/Flutter + SQLite für ein **Android-Tablet** — Neubau, dessen Python/tkinter-Vorgänger (~25.500 LOC, 17 Spec-Dokumente) als reine Lesereferenz danebenliegt | **Zwei Kaskaden geplant, gebaut und abgeschlossen** (2026-08-24): Datenfundament und Einrichtungs-Wizard, zusammen 10 Stufen ohne Fehlversuch, 86 Tests in `Feld E`, 5 Red-Team-Funde, rund 50 USD Abo-Gegenwert — vollständig geledgert. `BL-158`…`BL-168` — **elf Funde**: die ersten acht vor der ersten gebauten Stufe, aus dem Lesen der Kopplungen zwischen Konfiguration, Testläufer und Rollen-Prompt; die letzten drei aus dem Betrieb (Preistabelle, Zeitpunkt der Gegenprobe, Rückkanal). Der erste Stack ohne pytest: Was das Kit an Python-Annahmen mitträgt, wird hier zum ersten Mal sichtbar. Zugleich der erste Beleg für den Rückkanal als Werkzeug statt als Handarbeit |
| **`Feld F`** | Greenfield, Windows 11, beide Bahnen installiert, gefahren wird pwsh: ein Spielskript-Stack ohne eigene Testinfrastruktur, dazu ein Prüfwerkzeug in Python — der Smoke-Test entsteht erst in Stufe 1 der ersten Kaskade | Sechs Kaskaden bis 2026-10-02, dazu eine Handprobe mit 45 Frank-Fixen außerhalb des Loops. `BL-264` und `BL-283`…`BL-292` — **elf Funde**, darunter der erste, der das **Modell** der Rollen betrifft: Alle 126 Rollenläufe in `Feld F` über fünf Kaskaden liefen auf einer älteren Sonnet-Version, weil die CLI im `PATH` älter war als die der IDE (`BL-264`). Zugleich das erste Feld mit beiden Bahnen in einer Ablage, in der `test_bl117` sie gegeneinander hielt — so fiel `BL-285` auf. Seit 2026-09-30 einbahnig pwsh; das erste Update mit Prüfsummenliste (2026-10-04) brachte `BL-307` und `BL-308` — den ersten roten Update-Selbsttest eines Bestandsprojekts, ohne Defekt im Projekt |
| **`Feld G`** | Greenfield, Linux, bash-Bahn: Prüfwerkzeuge in Python über den Ausgaben einer Analyse-Werkzeugkette für Binärdateien, gehalten gegen ein quelloffenes Referenz-Binary — die Eingaben sind große Fremddaten | Sieben Kaskaden mit 45 Stufen in `Feld G` vom 2026-10-12 bis 2026-10-17, dann abgeschlossen; alle Loop-Rollen auf `claude-sonnet-5-5`, rund 306 USD Abo-Gegenwert laut Ledger, davon rund drei Viertel für Planung und Abschluss durch den Architekten. `BL-328`…`BL-339` — **zwölf Funde**, darunter drei über das, was die Vollautomatik beim Start nicht prüft (`BL-330`, `BL-333`, `BL-336`; drei Kaskaden hintereinander lief der Bau ohne gebuchte Aushärtung), und der erste Beleg, dass die Messung einer ganzen Modellreihe falsch war, während die Selbsteichung „geeicht" meldete (`BL-339`) |
| **`Feld H`** | Greenfield: ein Python-Produkt, das ein lokales Sprachmodell (anfangs 32K-, zuletzt 72K-Fenster) über einen lokalen Server arbeiten lässt — ab der dritten Kaskade baut ein Programm im Produktivcode einzelne Stufen mit diesem Modell. Zuerst Windows 11 mit beiden Bahnen, gearbeitet auf der pwsh-Bahn; ab dem 2026-11-17 nur Linux | 42 Kaskaden vom 2026-10-26 bis zum 2026-12-03, dann abgeschlossen. Entstanden ist neben dem Kit eine Werkbank, die dem lokalen Modell kleine, feste Aufträge gibt und das Ergebnis selbst prüft; zuletzt liefen Bau, Plan und alle Prüfrollen lokal auf einer Karte mit 16 GB. Beim entfernten Architekten blieben Vorbereitung und Gegenlesen; er trug 96 % von rund 1760 USD Abo-Gegenwert. Ihre Überführung ins Kit ist Skizze H. `BL-349`…`BL-354` und `BL-359`…`BL-366` — **vierzehn Funde**, darunter die stumme Buchung jedes Closeouts auf der pwsh-Bahn (`BL-349`), zwei Planverträge, die ein Red-Team-Fund über Franks Fix umstellte (`BL-351`), die erste Stufe, die kein Agent gebaut hat (`BL-352`) — samt der Auflage des Owners, jede Rolle jederzeit lokal oder entfernt fahren zu können (`BL-354`) —, ein fremdes Grün aus `smoke_warten.py` (`BL-359`) und Regeldateien, die für ein 32K-Fenster zu lang sind (`BL-364`) |
| **`Feld I`** | Greenfield, Windows 11, **einbahnig pwsh**: Workflow-Definitionen (XML) einer Software für verwalteten Dateitransfer, dazu eine Prüfkette in Python — die Rollen erreichen das Zielsystem nicht, Laufzeitbelege kommen als Joblog eines Handlaufs | Acht Kaskaden vom 2026-10-29 bis zum 2026-11-25 (Stand der jüngsten Meldung), eine erste Version nach der zweiten Kaskade; die Suite wuchs dabei auf rund 1400 Tests in `Feld I`. `BL-367`…`BL-376` — **zehn Funde aus elf Meldungen**, darunter CHANGELOG-Einträge, die nach einem Versionsschnitt unter der alten Version landen, bei Frank wie bei Ralph (`BL-369`), die Auto-Memory des Architekten im Kontext jeder Rolle (`BL-370`) und Funde, die den Menschen brauchen und im Loop keinen Ausgang haben (`BL-372`) |
| **`Feld J`** | Greenfield, Linux (Debian), beide Bahnen installiert, gearbeitet wird auf der bash-Bahn: ein persönlicher Setup-Assistent und Berater für Debian im Terminal, der Befehle wahlweise selbst ausführt oder zum Kopieren zeigt — das Produkt in Bash, die Tests in pytest. Das erste Projekt des local kit, ganz lokal | Angelegt am 2026-12-08 mit `install --lokal`, alle Wege auf `lokal`, der Berater mit Mitschnitt. Es trägt die zweite Abnahmekaskade von Skizze H. Der erste Fund kam beim Anlegen: Die Werkbank kennt nur Python als Sprache des Produkts (`BL-385`); auf Entscheid des Owners lernt sie Bash, bevor `Feld J` plant. Den Auftrag von Kaskade 1, den Systemstand, schrieb der Berater am selben Tag mit dem Owner; dabei kam dessen Auftrag ans Kit, jede Kaskade auf eine Verantwortung zu schneiden (`BL-388`). Das erste Feld, dessen Produkt nicht in der Sprache seiner Tests geschrieben ist. Kaskade 1 wurde am 2026-12-10 gebaut und abgeschlossen; am 2026-12-11 ließ der Owner das Projekt löschen, um von vorn anzufangen |

Ein künftiges Projekt bekommt den nächsten Buchstaben. Aus diesen elf Quellen
kommen die Backlog-Einträge `BL-1`…`BL-467`; was davon behoben ist, steht im
[CHANGELOG](CHANGELOG.md) und in
[plans/backlog-archiv.md](plans/backlog-archiv.md) (372 Einträge), der Rest in
[plans/backlog.md](plans/backlog.md).

Die konzeptionelle Grundlage steht im LLM-Wiki des Autors
(`../llm-wiki/wiki/vorlagen/claude-md-ki-team.md`) — ein privates
Schwester-Repo, nicht Teil dieses Kits.

## Installation

```bash
# Linux und WSL
bash bash/install.sh <zielpfad> [--nicht-interaktiv] [--update|--force]
                                [--nur-bash|--nur-pwsh|--beide-bahnen] [--lokal]
bash bash/install.sh --hilfe    # alle Optionen mit Erklärung
```

```powershell
# Windows nativ (PowerShell 7, ohne WSL)
pwsh -File pwsh\install.ps1 <zielpfad> [-NichtInteraktiv] [-Update|-Force]
                                       [-NurBash|-NurPwsh|-BeideBahnen]
```

> **Beide Installer erzeugen aus denselben neun Antworten byte-identische
> Bäume** — festgenagelt in `kit-test.sh`, Schritt 11/11. Sie schreiben auch
> **beide** Konfigurationen (`team.config.sh` *und* `team.config.ps1`), damit
> ein auf Linux eingerichtetes Projekt unter Windows nicht ohne Konfiguration
> dasteht. Die pwsh-Bahn ist inzwischen **auf einer echten Windows-Maschine
> gelaufen**, samt einer vollständigen Kaskade (`Feld B`). Was dort noch fehlt,
> ist nicht die Bahn, sondern ihr **Selbsttest**: `kit-test.ps1` fährt **9
> eigene Stufen** und deckt damit **7 der 11** Stufen von `kit-test.sh` ab.
> Die vier fehlenden sind benannt: der Einzug in eine gewachsene Codebasis,
> das Regel-Inventar, die Einrichtungsroutine und der Gleichstand der beiden
> Installer (`BL-145`). **Wie viele Einzelprüfungen das sind, steht hier
> bewusst nicht**: Messen ließe sich das nur auf einer Maschine mit PowerShell
> 7, und eine ungemessene Zahl ist genau das, wogegen dieses README seine
> Wächter hat. Ein Fix an gemeinsamem Code gilt
> deshalb erst als nachgewiesen, wenn **`kit-test.sh`** gelaufen ist — nicht,
> wenn `kit-test.ps1` grün meldet. Siehe
> [doku/einrichtung.md, *Belegstand*](doku/einrichtung.md#belegstand).

**Nur eine Bahn installieren:** `--nur-bash` bzw. `--nur-pwsh` (PowerShell:
`-NurBash` / `-NurPwsh`). Ein Projekt bekommt dann statt 30 Entrypoints nur
die der gewählten Bahn — zehn auf der bash-Bahn, auf der pwsh-Bahn zwanzig
Dateien für dieselben zehn Einstiege (jede `.ps1` mit ihrer `.cmd`). **Default ist beides**, und das hat einen Grund:
`team.config.sh` und `team.config.ps1` sind zwei Generate **einer** Quelle
(denselben neun Antworten). Wer nur eine Bahn installiert, hat unter dem
anderen System keine Konfiguration — und schreibt sie irgendwann von Hand.
Genau dort fängt Drift an. Die Abwahl ist deshalb ausdrücklich und kommt vom
Anwender, nie vom Installer.

**Das local kit: `--lokal`** (`-Lokal`; Skizze H, Welle S5a). Dazu kommt die
Werkbank des Kits nach `team/werkbank/` — ein Programm, das dem lokalen
Modell kleine, feste Aufträge gibt und das Ergebnis selbst prüft —, samt
ihren Tests und dem Messstand der Benchmarks, dazu `werkbank.toml` (wenn sie
fehlt) und `/notizen/` in der `.gitignore`. Die Datensätze der Benchmarks
lädt `werkbank.py benchmark laden` je Maschine nach `~/.werkbank/`, nie ins
Projekt. In einer frisch geschriebenen Konfiguration zeigt
`TEAM_PROGRAMM_BAU` auf sie; den Weg wählt weiter der Mensch
(`TEAM_WEG_RALPH`, Zuruf `--lokal`). Ohne den Schalter kommt sie nicht ins
Projekt, und die Zahlen oben gelten für diesen Fall. Ein Projekt, das sie
hat, bekommt sie bei jedem Update neu. Statt `CLAUDE.md` legt `--lokal` eine
kurze `AGENTS.md` an, die Cline von selbst liest (Welle S15a); wie man ein
solches Projekt von Hand einrichtet und nur mit Cline arbeitet, steht im
[Howto](doku/howto-lokal-mit-cline.md).

**Ein Update hält die Bahn** (`BL-147`): Der Installer erkennt eine einbahnige
Ablage an den Dateien, die das **Kit** ausliefert — nicht an Endungen, ein
projekteigenes `deploy.ps1` zählt also nicht — und legt nichts der anderen
Bahn dazu. Bis `BL-147` war es umgekehrt, und im Feld bekam ein reines
Bash-Projekt bei einem Routine-Update **21 ungebetene pwsh-Dateien**.

**Sie ist trotzdem keine Einbahnstraße:** `--update --beide-bahnen`
(`-BeideBahnen`) macht das Projekt vollständig — samt der fehlenden
Konfiguration, erzeugt aus den Werten der vorhandenen, nicht aus den
Auslieferungswerten. Der Rückweg kommt damit vom **Anwender**, wie die Abwahl
selbst. In einem einbahnigen Projekt bleiben die Team-Tests grün; die fehlende
Bahn erscheint als **sichtbarer** Vermerk in der Testzusammenfassung
(„einbahnige Ablage"), nicht als Fehlschlag und nicht als stiller Übersprung.

**Ein bestehendes Projekt auf eine neue Kit-Version heben:** `--update`. Es
ersetzt **nur** die Infrastruktur (Entrypoints außer `team.config.sh`,
`team/lib.sh`, `team/redteam.sh`, `team/tools/`, `team/prompts/`,
`team/tests/`) und lässt Ledger, Kaskadenstand, Beutebuch, CHANGELOG, `plans/`,
`CLAUDE.md` und `team.config.sh` stehen. **Die Bahn ändert es nicht** — eine
einbahnige Ablage bleibt einbahnig (`BL-147`). Was die Kit-Fassung **seit dem
letzten Update** in `.gitignore`, Konfiguration und `CLAUDE.md` neu hat, trägt
es selbst nach; die `CLAUDE.md` geht dafür durch einen Dreiwege-Abgleich, die
alte Fassung wird gesichert (`BL-311`). Von Hand bleibt nur, was Kit und
Projekt an derselben Stelle geändert haben — dafür liegt ein Vorschlag mit
Konfliktmarken bereit; ist er übernommen, rückt das nächste Update die Basis
selbst vor (`BL-344`). Eine `.gitignore`-Zeile, die das Kit nicht mehr
trägt, nimmt es aus dem Kit-Block (`BL-367`).

> ⚠ **`--force` ist kein Update.** Es überschreibt auch Projektdaten:
> `.budget-ledger` wird geleert (Kostenhistorie weg), `.ralph-state` auf `1`
> zurückgesetzt (Kaskadenstand weg), das Beutebuch durch die leere Vorlage
> ersetzt (**alle Funde weg**), dazu `CHANGELOG.md`, `plans/*.md` und
> `team.config.sh` (Smoke-Test weg). Empirisch nachgestellt, siehe `BL-8`.
> `--force` ist nur für eine kaputte **Erst**installation gedacht.

**Voraussetzungen**: Zielpfad ist ein Git-Repository, `claude` im PATH,
Python 3.11 oder neuer, Auth eingerichtet (`bash bash/scripts/team-auth-setup.sh`). Geprüft und erklärt
werden sie von `kit-einrichten.sh` bzw. `kit-einrichten.ps1`; die ausführliche
Fassung — Linux, Windows mit WSL und Windows nativ — steht in
[doku/einrichtung.md](doku/einrichtung.md). Welche
**Fähigkeiten** ein Modell mitbringen muss — und warum das Kit trotzdem keinen
Modellnamen kennt — steht oben im Abschnitt **Modelle**.

**Das Aufnahme-Interview:**

Jede Frage kommt mit einer kurzen Erklärung, was sie bewirkt und was ein
falscher Wert kostet. Die Reihenfolge ist Absicht: Erst werden die beiden
**Schreibordner** vergeben, danach erst der Prüfumfang — so ist beim Beantworten
klar, welche Ordner dort nicht mehr hingehören.

| Frage | Default | Bedeutung |
|---|---|---|
| Projektname | Ordnername | erscheint in Berichten und Ledger |
| Ordner mit dem Programmcode | `src/` | **tabu** für Harry, Marv, Axel — und zugleich der **Prüfumfang** des Sweeps |
| Ordner für Tests | `tests/` | wo Reproducer hindürfen (bleibt **deinem** Testrunner) |
| Ordner für Pläne und Berichte | `plans/` | Kaskaden, Beutebuch, Akten, Roadmap — **Schreibzone** der Read-Only-Rollen (`BL-51`) |
| Weiterer Code (außerhalb) | *(leer)* | Leerliste (`main.py bin/`): Code, der mitgeprüft wird, aber nicht unter dem Produktivcode-Ordner liegt. Im neuen Projekt leer, im Bestand entscheidend (`BL-52`). Der Installer listet dazu, was er in der Wurzel gefunden hat |
| Prüfbefehl (Smoke-Test) | *(leer)* | **der wichtigste Wert**, siehe unten |
| Technik in einer Zeile | *TODO-Zeile* | eine Zeile für `CLAUDE.md`, reine Doku |
| Kostenkonten (Domänen) | `produkt` | Arbeitsstränge **dieses** Projekts; eines reicht (`BL-9`) |
| Architekt committet selbst? | `n` | sonst liefert er die Befehle zum Kopieren |

Test- und Plan-Ordner im Prüfumfang nimmt der Installer **wieder heraus** und
sagt warum: Derselbe Ordner kann nicht zugleich tabu und Ablageort sein — sonst
stünde beides im selben Absatz des Rollen-Auftrags.

Der **Smoke-Test** ist der eine Befehl, mit dem eine Rolle feststellt, dass das
Projekt heil ist. Ralph schließt keine Stufe ohne ihn ab, Frank verifiziert keinen
Fix. Gibt es ihn noch nicht, bleibt das Feld leer — die Rollen melden das dann in
jedem Prompt als offenen Punkt, statt still ohne Sicherheitsnetz zu arbeiten.
Ihn nachzuliefern ist typischerweise Stufe 1 der ersten Kaskade.

Der Installer ist **idempotent**: Ein zweiter Lauf überschreibt nichts, sondern
meldet, was bereits vorhanden ist. `--force` überschreibt bewusst.

## Nach der Installation

```bash
# 1. Werte prüfen
$EDITOR team.config.sh          # der EINZIGE Ort für Projektwerte
$EDITOR CLAUDE.md               # TODO-Stellen füllen

# 2. Committen — VOR dem ersten Guard-Lauf! Die zwei Zeilen dafür druckt der
#    Installer am Ende: Sie nehmen genau seine Dateien, fremde Änderungen
#    bleiben draußen und werden genannt (Kit-BL-318). Ohne fremde Änderungen
#    im Baum geht auch:
git add -A && git commit -m "chore: T.E.A.M. eingerichtet"

# 3. Team-Tests (prüft NUR die Infrastruktur, nicht dein Projekt)
./team-test.sh

# 4. Erste Kaskade planen — Sitzung im Projektordner, starke Stufe (Default Opus):
#    "Du bist unser Architekt, lies team/prompts/rolle-architekt.md."

# 5. Scharfschalten und starten
echo plans/team-kaskade-1-….md > .ralph-plan
./vollautomatik.sh

# 6. NACH dem Lauf — Closeout, sonst sind die Kosten blind
./team-status.sh --rollen-abschluss 1 produkt
./team-status.sh --architekt-abschluss <USD> produkt "Kaskade 1 geplant"
```

> **Warum vor dem ersten Lauf committen?** Der Read-Only-Guard betrachtet
> uncommittete Dateien außerhalb der Whitelist als Verletzung und räumt sie weg.
> Im Ursprungsprojekt hat das einmal die gesamte frisch gebaute Team-Infrastruktur
> gelöscht. Seitdem ist der Rollback chirurgisch — aber die Regel bleibt.

## In ein bestehendes Projekt

**Das T.E.A.M. kann sich in eine gewachsene Codebasis einarbeiten** — es braucht
kein leeres Repo. Die Rollen lesen den Bestand, der Architekt plant gegen ihn,
und das Kit legt sich **neben** deinen Code: eigene Entrypoints, ein `team/`-
Namensraum, `TEAM.md`. Deine Ordner werden nicht angefasst, dein Testrunner
bleibt deiner, der Smoke-Test ist im Bestandsprojekt meist schon vorhanden —
genau das Feld, das im leeren Projekt zuerst fehlt.

> **Belegstand.** Die Stellen, an denen die Defaults nur für ein Neuprojekt
> taugten, stammen aus einer fremden Bestandscodebasis (`Feld C`,
> Python/tkinter, Einstiegspunkt in der Wurzel, `src/`, `bin/`, gewachsene
> `tests/`, belegtes `plans/`): erst **gelesen** (2026-08-11 → `BL-51`/`BL-52`,
> gebaut in 2.6.0), dann **installiert** (2026-08-13 → `BL-57`, gebaut in
> 2.8.0). Der Einzug förderte eine Klasse zutage, die kein Codelesen zeigt:
> Die Fragen waren richtig, aber so gestellt, dass sie falsch beantwortet
> wurden. **Noch nicht** gelaufen ist ein scharfer Bestandslauf mit Agenten.

**Zwei Stellen, an denen ein Bestandsprojekt anders liegt:**

| Falle | Warum sie nur im Bestand greift | Was das Kit tut |
|---|---|---|
| **Schreibzone** (`BL-51`) | Die Guard-Whitelist ist **positiv**: Harry, Marv und Axel dürfen Plan- und Test-Ordner schreiben und löschen. Zeigen sie auf ein belegtes `plans/`/`docs/` oder eine gewachsene Suite, haben die drei ausdrücklich als Read-Only geführten Rollen Schreibrecht auf Bestand — **der Guard schlägt dort nie an**. | Der Installer prüft beide Ordner, nennt die gefundenen Dateien samt Folge und bietet einen anderen Ordner an. Wer behält, bekommt den Bestand in `TEAM_*_ORDNER_BESTAND` vermerkt; die Rollen-Prompts nennen ihn als fremdes Eigentum. **Die harte Variante bleibt der eigene, leere Ordner** (`team-plans/`) — nur dort ist die Grenze Mechanik statt Auflage. |
| **Prüfumfang** (`BL-52`) | Der Sweep-Auftrag zeigte auf `TEAM_PRODUKTIVCODE` — **einen einzelnen Ordner**. Im Bestand liegen Einstiegspunkt (`main.py`), Build- und Deploy-Skripte regelmäßig daneben und wurden nie angegriffen. Ein Sweep, der `src/` sauber meldet, sieht dann aus wie ein sauberes Projekt. Das ist **keine** Guard-Lücke, sondern eine Prüfumfangs-Lücke. | Das Interview fragt danach; `TEAM_WEITERER_CODE` (Leerliste, Dateien und Ordner) kommt in Scope-Zeile, eiserne Regel und Franks Fix-Auftrag. **Mitgeprüft heißt genauso tabu**, nicht freigegeben. `--update` erinnert daran, wenn in der Wurzel ungeprüfter Code liegt. |

**Erste Kaskade im Bestand:** den Fokus auf die **Naht** zwischen Neuem und
Gewachsenem legen, nicht auf die neue Mechanik. Feld-Gegenprobe aus zwei
aufeinanderfolgenden Kaskaden (`BL-43`): Der Naht-Fokus brachte fünf Funde,
allesamt Wechselwirkungen; die Vorkaskade mit Fokus auf die neue Mechanik fand
dieselbe Fundklasse **nicht** — sie fiel erst dem Menschen in der Abnahme auf
und kostete vier Fixes außerhalb des Loops.

**Der Rest ist wie im Neuprojekt** — mit einer Betonung: Vor dem ersten
Guard-Lauf committen ist im Bestand keine Formalie, sondern der Unterschied
zwischen „uncommittete Team-Dateien" und „der Guard räumt sie weg".

## Aufbau des Kits

**Die Ablage trennt die beiden Bahnen — ein Blick sagt, was wozu gehört.**
`ls bash/` ist die vollständige Bash-Bahn, `ls pwsh/` die vollständige
pwsh-Bahn. Was in `geteilt/` liegt, gilt für beide und ist bewusst **nicht**
portiert.

```
bash/                   ALLES, was die Bash-Bahn ausmacht
├── install.sh          Der Installer
├── kit-einrichten.sh   Vorflug-Prüfung zwischen Klon und Installation:
│                       Bordmittel, Zeilenenden, Dateisystem (WSL!), Auth —
│                       prüft mit Proben statt Annahmen, kostet nichts
├── kit-test.sh         Selbstverifikation in 11 Stufen: installiert in ein
│                       Wegwerf-Repo, fährt dort die Tests in vier Konfigu-
│                       rationen (Auslieferungswerte, angepasste
│                       team.config.sh, verdrehte Sprachmarken, gealtertes
│                       Bestandsprojekt nach dem Update), prüft
│                       Update-Pfad, Bestandslage, Bahn-Abwahl samt
│                       Rueckweg, Regel-Inventar und die Einrichtungs-
│                       routine — DAS Gate vor jedem Push
├── lib.sh              Auth, Guard, Budget, 429-Mechanik, Kosten
├── redteam.sh          Gemeinsame Sweep-Logik von Harry und Marv
├── entry/              Entrypoints — landen in der WURZEL des Zielprojekts
│   ├── vollautomatik.sh    Orchestrator: Ralph → Red Team → Frank → Axel
│   ├── halbautomatik.sh    Schrittweise, mit Halt beim Menschen
│   ├── fixphase.sh         Nur die Fix-Phase: Frank ↔ Axel, mit Deckel und Bremse
│   ├── team-status.sh      Kontostand, Pipeline, Beutebuch-Übersicht
│   ├── team-test.sh        Regressionstests der Team-Infrastruktur
│   ├── kit-melden.sh       Rückkanal: Fund AM KIT melden (`BL-153`)
│   ├── ralph.sh frank.sh axel.sh harry.sh marv.sh
│   └── team.config.sh      ALLE Projektwerte an einer Stelle
└── scripts/            Maschinen-Skripte, NICHT installiert
    ├── team-auth-setup.sh  Auth der Agenten-CLI (Beispiel Claude Code)
    └── team-init.sh        Dünner Launcher, für ~/.claude/scripts/

pwsh/                   ALLES, was die pwsh-Bahn ausmacht — spiegelbildlich
├── install.ps1  kit-einrichten.ps1  kit-test.ps1
├── pruefe-windows.ps1  Eigenständige Vorflug-Probe für die Zielmaschine,
│                       hängt an keiner Kit-Datei (kein Gegenstück in bash/)
├── lib.psm1  redteam.ps1
├── entry/              ralph.ps1 + ralph.cmd, frank.ps1 + frank.cmd, …
│                       Die .cmd sind Einzeiler auf die gleichnamige .ps1
└── scripts/            team-auth-setup.ps1  team-init.ps1

geteilt/                Gilt auf BEIDEN Bahnen, bewusst nicht portiert
├── tools/              kosten.py, beutebuch.py, zitat_lint.py,
│                       kit_meldung.py, smoke_warten.py, protokolle.py,
│                       prozesse.py, schreibzone.py, kit_stand.py,
│                       kit_basis.py, steuerzeichen.py, changelog.py,
│                       konsolenprobe.py, auswerteregel.py, gegenprobe.py,
│                       programmstufe.py
│                       — Ledger, Beutebuch und Kostenrechnung liegen auf
│                       beiden Wegen in denselben Dateien. Die pwsh-Bahn ist
│                       eine zweite ORCHESTRIERUNG, kein zweiter Zustandscode
├── prompts/            Sechs Rollen-Briefings (inkl. Architekt)
├── werkbank/           Die Werkbank des local kit (Skizze H, Welle S5): der
│                       Bau samt Modellzugang, die Prüfrollen, der
│                       Architekt und die Werkzeuge rund ums Modell,
│                       übernommen aus `Feld H`, unter messstand/ der
│                       Messstand der Benchmarks, unter wissen/ die Karten
│                       je Sprache (S9a); nur mit install --lokal
│                       im Projekt, ihre Suite unter tests/ läuft für sich
├── tests/              261 Testdateien, 3082 Fälle — der Doppelbahn-Harnisch
│                       fährt jeden Fall gegen BEIDE Bahnen, aus EINEM
│                       Testkörper
├── kit-regelinventar.py  Prüfer für das Regel-Inventar (Stufe 9). Kit-only —
│                       bewacht die Vorlage, nicht die installierte CLAUDE.md
├── kit-readme-pruefen.py Prüfer für dieses README (Stufe 5). Kit-only — jede
│                       Zahl gegen die frische Installation, jeder genannte
│                       Pfad gegen das Dateisystem
├── kit-marken-verdrehen.py  Dritte Konfiguration des Selbsttests (Stufe 5b):
│                       verdreht die Sprachmarken einer Installation —
│                       Test-Endung, strict-Schreibweise, Smoke-Befehl
├── kit-projekt-altern.py  Vierte Konfiguration (Stufe 5c): gibt einer Kopie
│                       der Installation Vorgeschichte — 30 Kaskaden, Ledger,
│                       Logs, CLAUDE.md und Konfiguration in älterer Fassung —,
│                       dann läuft das Update mit Selbsttest
├── kit-basis-zurueckdrehen.py  Für die Update-Stufe (6): stellt ein Projekt
│                       nach, das mit einer älteren Kit-Fassung installiert
│                       wurde — samt Konflikt in der CLAUDE.md (`BL-311`)
└── kit-eingang.py      Vor jeder Triage: offene Pull Requests und Issues des
                        Kit-Repos, jeder PR als Meldung oder anderes —
                        liest nur; ohne Netz „nicht geprüft" (`BL-355`)

bootstrap/              CLAUDE.md- und TEAM.md-Vorlage, CHANGELOG, Beutebuch, Roadmap, …
plans/                  Roadmap und Backlog DES KITS (nicht die Vorlagen —
                        die liegen in bootstrap/ und werden installiert)
plans/meldungen/        Meldungen fremder Nutzer, je eine Datei — kommen als
                        Pull Request an (`BL-153`), Nummer beim Triage
CONTRIBUTING.md         Der Meldeweg von außen: Redaktionsregel, was ein
                        Code-PR nachweisen muss
doku/anhang-a.md        Die Warum-Schicht: Bauentscheide und Feld-Betriebs-
                        lehren (A.0–A.13). Bleibt im Kit, wird nicht installiert
doku/einrichtung.md     Klonen und Einbinden — Linux und Windows mit WSL,
                        IDE- und Werkzeug-Beispiele, Fehlerbilder, Belegstand
doku/regel-inventar.md  Jede Regel der Vorlage als NORM/HERLEITUNG/HISTORIE,
                        mit Träger und wörtlichem Zitat
doku/faq.md             Ganze Fragen mit ganzer Antwort — Installation der
                        Agenten-CLI, PATH-Fallen, was danach noch fehlt
```

**In der Wurzel liegt kein einziges Skript** — nur README, CHANGELOG, LICENSE
und die vier Ordner oben. Wer eine `.sh` sucht, schaut in `bash/`; wer eine
`.ps1` sucht, in `pwsh/`. Ein Namenspaar wie `ralph.sh` ↔ `ralph.ps1` liegt in
**gespiegelten** Pfaden (`bash/entry/` ↔ `pwsh/entry/`), und jede Datei nennt
ihr Gegenstück in Zeile 1 (`# Bahn: bash | Gegenstueck: ralph.ps1`, siehe
[A.13](doku/anhang-a.md)). Beides wird geprüft, nicht vereinbart —
[`geteilt/tests/test_bahn_kopfzeile.py`](geteilt/tests/test_bahn_kopfzeile.py).

**Das Zielprojekt sieht anders aus als das Kit.** Dort landen die Entrypoints
flach in der Wurzel und alles Aufgerufene unter `team/` — die Bahn-Ordner des
Kits werden beim Installieren aufgelöst:

| im Kit | im Zielprojekt |
|---|---|
| `bash/entry/ralph.sh`, `pwsh/entry/ralph.ps1` | `ralph.sh`, `ralph.ps1` (Wurzel) |
| `bash/lib.sh`, `pwsh/lib.psm1` | `team/lib.sh`, `team/lib.psm1` |
| `geteilt/tools/`, `geteilt/prompts/`, `geteilt/tests/` | `team/tools/`, `team/prompts/`, `team/tests/` |

### Im Zielprojekt

```
projekt/
├── vollautomatik.sh …  Entrypoints sichtbar oben — du tippst sie direkt
├── team.config.sh      die eine Konfigdatei
├── team/               Team-Infrastruktur (lib, tools, prompts, tests)
├── TEAM.md             Bedienanleitung für DICH — lies sie zuerst
├── CLAUDE.md CHANGELOG.md plans/
├── raw/                dein Rohmaterial — nur du legst ab, das Team liest nur
└── <dein-code>/        unberührt
```

**Das Kit fasst deine Ordner nicht an.** `tests/`, `scripts/` und dein
Produktivcode bleiben, wie sie sind — nichts Stack-Fremdes landet darin. Die
**eine** Ausnahme, und sie ist gewollt: In Test- und Plan-Ordner *dürfen* die
Rollen schreiben (Reproducer, Kaskadenakten). Im Bestandsprojekt ist das der
Grund für den eigenen Plan-Ordner — siehe `BL-51` oben.

**Und ein paar Ordner gehören allein dir:** `raw/` und `Clippings/`
(`TEAM_ROHMATERIAL_ORDNER`) sind der Eingang für dein Rohmaterial. Jede Rolle
liest dort nur; die Ordner sind nicht versioniert, kein Guard und kein Rollback
fasst sie an, und jede Änderung während eines Laufs wird als Übergriff
gemeldet. `.obsidian/` ignoriert das Team komplett (`BL-263`). Angelegt wird
nur `raw/`; die anderen beiden tauchen auf, sobald du sie benutzt.

## Betrieb

| Bash-Bahn (Linux · WSL) | pwsh-Bahn (Windows ohne WSL) | Wirkung |
|---|---|---|
| `./vollautomatik.sh` | `.\vollautomatik.cmd` | Ganze Kaskade automatisch durchfahren |
| `./halbautomatik.sh <rolle>` | `.\halbautomatik.cmd <rolle>` | Einzelnen Schritt, Entscheidung beim Menschen |
| `./fixphase.sh` | `.\fixphase.cmd` | Nur die Fix-Phase (Frank ↔ Axel) mit Lauf-Deckel, Auslauf-Bremse und Bericht — für Funde außerhalb einer Kaskade (`BL-241`) |
| `./team-status.sh` | `.\team-status.cmd` | Pipeline, Beutebuch, Kaskadenstand |
| `./team-status.sh --budget` | `.\team-status.cmd --budget` | Kontostand, API vs. Abo getrennt |
| `./team-status.sh --ledger-pruefen` | `.\team-status.cmd --ledger-pruefen` | Ist für jede Kaskade alles gebucht? Gegenprobe gegen die archivierten Rohlogs (Exit `4` = Warnbefunde) |
| `./team-status.sh --altlast [N]` | `.\team-status.cmd --altlast [N]` | Produktivdateien, die seit N Kaskaden in keinem Diff lagen — die Auswahlhilfe für einen Altlast-Sweep (`BL-40`) |
| `./team-test.sh` | `.\team-test.cmd` | Regressionstests der Team-Infrastruktur (pytest) |
| `bash <kit>/bash/install.sh . --update` | `pwsh -File <kit>\pwsh\install.ps1 . -Update` | Auf eine neue Kit-Version heben, ohne Projektdaten zu ersetzen — Neues der Kit-Fassung wird ergänzt (`BL-311`), die Bahn bleibt (`BL-147`) |
| `bash <kit>/bash/install.sh . --update --beide-bahnen` | `pwsh -File <kit>\pwsh\install.ps1 . -Update -BeideBahnen` | Eine abgewählte Bahn zurückholen (`BL-119`) |
| `python3 team/tools/beutebuch.py list` | `python team\tools\beutebuch.py list` | Alle Funde mit Status |
| `python3 team/tools/beutebuch.py lint` | `python team\tools\beutebuch.py lint` | Prüft **jeden** Fundblock auf das, was die Fixphase auswertet; `--alle` bezieht das Archiv mit ein. Findet auch den Block, den ein fremder Anhang zerschnitten hat (`BL-254`) |
| `./kit-melden.sh neu --titel "…"` | `.\kit-melden.cmd neu --titel "…"` | Fund **am Kit** melden: legt einen Entwurf nach Vorlage an (`BL-153`) |
| `./kit-melden.sh pruefen` | `.\kit-melden.cmd pruefen` | Redaktionsprüfung vor dem Senden — absolute Pfade, Konto-, Rechner- und Projektnamen, Schlüssel (Exit `4` = Befunde) |
| `./kit-melden.sh senden <datei>` | `.\kit-melden.cmd senden <datei>` | Pull Request ans Kit-Repo über `gh` — **fragt vorher**. Ohne `gh`: vorbefüllter Issue-Link |
| `python3 team/tools/zitat_lint.py` | `python team\tools\zitat_lint.py` | Plandateien, die einen erledigten Backlog-Eintrag noch als offene Frage zitieren (`BL-50`) |

> **Der Interpretername gehört der Maschine, nicht der Bahn** (`BL-131`,
> `BL-133`). Unter Windows legen weder python.org noch winget ein
> `python3.exe` an; was dort unter dem Namen antwortet, ist der
> App-Execution-Alias aus dem Microsoft Store — er startet den Store und
> meldet *„Python was not found"*. Welcher Name auf **deiner** Maschine
> gilt, steht in `team.config.sh` bzw. `team.config.ps1`; der Installer
> hat ihn dort eingetragen.

**Welche Spalte gilt, entscheidet die Shell, nicht das Betriebssystem.** Wer
unter Windows in einer WSL-Distro arbeitet, steht in der **linken** Spalte —
WSL ist Windows und fährt die Bash-Bahn. Die rechte Spalte gilt für Windows
**ohne** WSL.

Die `.cmd`-Dateien sind Einzeiler auf die gleichnamige `.ps1`. Die beiden
letzten Zeilen stehen bewusst als *(gleich)* da: Die Python-Werkzeuge werden
**nicht** portiert — Ledger, Beutebuch und Kostenrechnung liegen auf beiden
Wegen in denselben Dateien. Die pwsh-Bahn ist eine zweite
**Orchestrierung**, kein zweiter Zustandscode.

**Exit-Codes**: `0` = durchgelaufen · `1` = echter Fehler · `3` = nichts zu tun ·
`2` = **kein Lauf gestartet, nichts gekostet** — eine falsche Option, oder die
Startprüfung hat angehalten (`BL-330`, `BL-333`, `BL-336`): Der aktive Plan ist
nicht committet, oder für die Sweeps fehlt ein Red-Team-Fokus
(`TEAM_REDTEAM_OHNE_FOKUS=1` startet bewusst ohne); die Meldung nennt den
Weiterweg. Dieselbe Prüfung ohne Start fährt `./vollautomatik.sh --pruefen`
(`0` nichts zu melden, `3` Warnungen, `2` ein Start hielte an) — der
Konsistenz-Check der Scharfschalt-Sequenz ·
`42` = Session-Limit, Lauf pausiert (kein Fehler, kein Datenverlust) ·
`43` = **Stufe fertig, Quittung fehlt** (`BL-41`, seit 2.5.0): Die Rolle hat
gearbeitet und das Log meldet Erfolg, aber das Promise fehlt — meist, weil sie
auf einen Hintergrund-Task wartete; headless hält die CLI die Sitzung dafür bis
zu zehn Minuten offen und stoppt ihn dann (`BL-337`). **Nicht neu
bauen.** Erst prüfen: committet? Suite grün? Dann von Hand quittieren. Im Feld
kostete das Verwechseln mit „Fehler" viermal die bereits bezahlte Arbeit
(zusammen 19,47 USD) ·
`45` = **Arbeit fertig, aber Steuerzeichen im Ergebnis** (`BL-327`): Ein
Backslash-Escape wurde auf dem Weg in die Datei zum Byte — aus `\b` im
regulären Ausdruck 0x08, und die Zusicherung kann nie mehr rot werden. Ralph
und Frank prüfen ihre Commits mit `team/tools/steuerzeichen.py`; die Meldung
nennt Datei und Zeile. Es zählt nur, was der Lauf neu gebracht hat — ein Byte,
das schon vorher in der Datei stand, ist ein Hinweis und hält nicht an
(`BL-365`). Stufe bzw. Fund sind schon quittiert: **nicht neu bauen**, die
Stellen reparieren und committen ·
`44` = **Lauf durch, aber das Gate ist rot** (`BL-256`): Die Suite war am Ende
rot, der Bau ist gelaufen. Erst den Baum reparieren; ist er grün, die Gate-Datei
löschen — dann meldet sich der nächste Lauf wieder normal.

## Der Rückkanal Feld → Kit

**Jeder Lauf in einem echten Projekt fördert Kit-Fehler zutage** — `BL-1` bis
`BL-467` sind fast alle so entstanden. Damit das nicht von der Disziplin
einzelner abhängt, ist der Weg zurück ein Befehl aus dem installierten Projekt
heraus:

```bash
./kit-melden.sh neu --titel "Kurz, was schiefging"   # Entwurf nach Vorlage
$EDITOR plans/kit-meldungen/<datum>-<slug>.md        # ausfüllen
./kit-melden.sh pruefen                              # Redaktionsprüfung
./kit-melden.sh senden plans/kit-meldungen/<datum>-<slug>.md
```

`senden` legt über `gh` einen Pull Request an, der **eine neue Datei** unter
`plans/meldungen/` hinzufügt und sonst nichts anfasst — so kollidieren zwei
Meldungen nicht, und niemand muss um eine `BL`-Nummer wettlaufen; die vergibt
der Maintainer beim Triage. Ohne `gh` kommt stattdessen ein vorbefüllter
Issue-Link; ein GitHub-Konto im Browser genügt. Näheres in
[CONTRIBUTING.md](CONTRIBUTING.md).

**Drei Entscheidungen, die daran hängen:**

- **Der Loop schreibt, der Mensch sendet.** `neu` und `pruefen` dürfen
  automatisch laufen — eine Rolle darf einen Fund erkennen und ausformulieren.
  `senden` nicht: Ein Pull Request wirkt nach außen und lässt sich nicht
  zurückholen. Das ist *Finder ≠ Fixer*, angewandt auf den Rückkanal.
- **Redaktion ist Pflicht, nicht Kür.** Die Meldung schreibt eine Rolle, die
  gerade eine **private** Codebasis gelesen hat. `pruefen` sucht absolute
  Pfade, Konto- und Rechnernamen, Schlüssel, E-Mail — und den **Namen deines
  Projekts**: Das Kit führt seine eigenen Feldbelege aus genau diesem Grund
  unter `Feld A`…`Feld J`. `senden` geht darüber nicht hinweg, ohne dass man es
  ausdrücklich sagt.
- **Die Meldung wird immer als Datei abgelegt**, auch wenn das Kit gerade nicht
  erreichbar ist. Ein Eintrag, der nur im Feld liegt, hat eine Verfallszeit —
  sie endet beim nächsten `--update`. Genau so ging `BL-42` verloren und musste
  als `BL-58` ein zweites Mal gemeldet werden.
- **Eine Änderung am Kit bleibt nicht still** (Skizze H, Welle S6). Weicht
  eine Kit-Datei von `team/.kit-stand` ab, nennen sie die Startprüfung und
  `team-status` mit dem Weg über `kit-melden` — ohne anzuhalten. Der Closeout
  verlangt im Abschluss-Doc die Zeile „Kit-Meldungen dieser Kaskade“
  (gemeldet, abgelegt oder keine); ohne sie bucht der Kostenabschluss nicht.
  Ersetzt ein Update eine im Projekt geänderte Datei, nennt es die Tests des
  Projekts, die ihr Modul nennen (`BL-378`).

> **Belegstand 🟠:** Der Weg ist gebaut und auf der bash-Bahn gefahren
> (`neu`, `pruefen`, `issue-link`, die Suchkaskade). **Der Pull Request selbst
> ist nicht abgenommen** — `kit-test.sh` kann keinen echten PR anlegen, und es
> ist bisher keiner angekommen. Bis dahin gilt für ihn dasselbe wie für alles
> andere hier: gebaut, nicht belegt.

## Grenzen

- **Programmiersprach- und stackagnostisch, aber python3 wird gebraucht.** Die Team-Werkzeuge
  sind Python und liegen unter `team/tools/`. Das ist eine Abhängigkeit der
  **Team-Infrastruktur** — auf einer Ebene mit `git`, `flock` und der Agenten-CLI —
  nicht deines Projekts. Verifiziert in Go-, Rust- und PHP-Projektstrukturen.
- **Im Feld gelaufen, auf beiden Bahnen — alles Greenfield.** Am längsten
  laufen `Feld A` (33 Kaskaden, Linux, bash-Bahn) und `Feld H` (42 Kaskaden,
  zuerst unter Windows auf der pwsh-Bahn, dann unter Linux). Unter Windows auf
  der pwsh-Bahn kommen `Feld B` (rund vierzig Kaskaden bis 2026-10-26),
  `Feld F` (fünfzehn bis zur Triage vom 2026-10-17) und `Feld I` (acht) dazu,
  unter Linux auf der bash-Bahn `Feld G` (sieben) sowie `Feld D` und `Feld E`
  mit einer und zwei; `Feld C` hat keine. Beide Plattformen und beide Bahnen
  sind damit eingelaufen. Jeder Lauf hat Kit-Fehler zutage gefördert —
  `BL-1`…`BL-467`, von der toten Fixphase über zwei Löcher in der
  Kostenerfassung und die Zeilenenden bis zur vierten Fehlerklasse „Stufe
  fertig, Quittung fehlt". Die Erwartung ist nicht, dass das aufhört; die
  Mechanik dafür ist der [Rückkanal Feld → Kit](#der-rückkanal-feld--kit) —
  seit `BL-153` ein Werkzeug statt einer Konvention.
- **Bestandsprojekte: der Einzug ist belegt, der Betrieb nicht.** `BL-51`,
  `BL-52` und `BL-57` stammen aus `Feld C`, einer echten gewachsenen Codebasis,
  und sind gegen die nachgestellte Lage geprüft (`kit-test.sh`, Schritt 6). Was
  fehlt, ist eine Kaskade mit echten Agenten in einem Bestandsprojekt — bis
  dahin ist belegt, dass das Team dort **einzieht**, nicht, dass es dort
  **arbeitet**.
- **Axel ist gelaufen — belegt ist er hier trotzdem nicht.** Der Forensiker hat
  Fälle gelöst: in der **Alpha-Phase des Kits** und seither in Projekten mit
  installiertem Team. Was fehlt, ist nicht der Lauf, sondern der Beleg **in der
  Form, die hier sonst gilt** — keine Zeile in der Herkunftstabelle, kein Datum,
  keine Ledgerzeile, die jemand außer dem Autor nachrechnen kann. Die Rolle
  steht damit auf 🟡: erprobt, aber nicht nachprüfbar dokumentiert. Der Weg
  dahin ist derselbe wie für alles andere hier — ein Feld, das seinen
  Axel-Einsatz mit Kaskade, Datum und Ledgerzeile meldet.
- **Heute kein Binary — eine gepackte Auslieferung ist in Planung, nicht
  gebaut.** Das Kit ist eine Sammlung von Skripten und setzt `git`, `bash` ≥ 4
  bzw. PowerShell ≥ 7 und `python3` voraus; `flock` ist seit `BL-190` nur noch
  der **bevorzugte** Weg zur Loop-Sperre, nicht mehr Bedingung. Eine gepackte,
  abhängigkeitsärmere Auslieferung steht als Strang auf der
  [Roadmap](plans/roadmap-skizzen.md) — **Skizze E**, mit den offenen Fragen,
  die vor dem Bauen zu entscheiden sind: Was genau gepackt wird (die
  Python-Werkzeuge sind der einzige echte Kandidat, die Orchestrierung ist die
  Shell selbst), und wie ein Binary mit dem Grundsatz zusammengeht, dass jede
  Datei im Zielprojekt lesbar danebenliegt. **Bis das gebaut und abgenommen
  ist, gilt hier die Skriptfassung** — und macOS ist damit nicht verboten, aber
  unbelegt: Die Bordmittel-`bash` ist dort 3.2. `kit-einrichten.sh` sagt das an
  der Maschine, statt es vorauszusetzen.
- **Modellagnostisch ja, CLI-agnostisch noch nicht.** Die Rollen sprechen zwei
  Stufen an (`TEAM_MODEL_LOOP`/`TEAM_MODEL_STRONG`), keine Modellnamen — aber
  der einzige **gefahrene** Weg zu einem Modell führt heute über `claude -p`.
  Daran hängen das Ergebnis-JSON (`is_error`, `subtype`, `total_cost_usd`), der
  Auth-Fallback und die gesamte Kostenmechanik. **Codex ist die zweite CLI, die
  bedient werden soll** — im Kit steht dafür bis heute **keine Zeile Code**:
  kein Aufrufpfad, keine Ergebnis-Auswertung, kein Kostenfeld, kein Test. Das
  Abzeichen oben steht deshalb auf 🟠 *gewollt, nicht abgenommen* und nicht auf
  grün. Der Tausch findet in **einer** Funktion statt (`team_claude()` in
  `team/lib.sh`) — was ein Zweitweg mitbringen muss, steht in
  [anhang-a.md, A.11](doku/anhang-a.md), der Strang in der
  [Roadmap](plans/roadmap-skizzen.md) als **Skizze F**. Ebenso wenig belegt ist
  bisher ein Lauf mit einem lokalen Open-Weights-Modell — das ist Ziel, nicht
  Zustand.
- **Das Kit spricht Deutsch — eine englische Fassung ist geplant, nicht
  vorhanden.** Deutsch ist nicht nur die Sprache der Doku: Die
  **Rollen-Briefings**, die Auftragstexte, die Meldungen der Werkzeuge und die
  Regeldatei-Vorlage sind es ebenso, und das ist die Fassung, in der die
  Auflagen im Feld nachweislich eingehalten werden. Wer ein englischsprachiges
  Team bedient, bekommt heute deutsche Prompts — funktionsfähig, aber nichts,
  was dieses Kit *belegen* könnte. Was eine Übersetzung wirklich kostet, steht
  in der [Roadmap](plans/roadmap-skizzen.md) als **Skizze G**: Nicht die Prosa
  ist die Arbeit, sondern die Kopplungen — das Regel-Inventar zitiert
  **wörtlich**, `zitat_lint.py` prüft Zitate, und 3082 Regressionstests
  greifen auf deutsche Zeichenketten zu. Der Name bleibt in jeder Fassung
  `T.E.A.M.`; die Auflösungen dafür stehen in `TEAM.md`.
- **Selbstverifikation**: `bash bash/kit-test.sh` installiert das Kit in ein
  Wegwerf-Repo und fährt dort die 3082 Tests — in **vier Konfigurationen**:
  mit den Auslieferungswerten, mit angepasster `team.config.sh` (Caps,
  Commit-Präfixe, zwei Domänen), mit verdrehten Sprachmarken (`BL-194`) und
  als gealtertes Bestandsprojekt nach einem Update (`BL-307`). Der zweite
  Lauf ist die Lehre aus `BL-58`: In
  einer frischen Installation stehen dieselben Werte wie in `team/lib.sh`, ein
  Test, der die Zusicherung am *aufgelösten* Wert misst statt an der
  Bibliothek, ist dort immer grün — und wird erst im Feldprojekt rot. Der
  vierte ist dieselbe Lehre für die Vorgeschichte: Kaskaden, Ledger und eine
  CLAUDE.md, die älter ist als die neueste Regel, gibt es in einer frischen
  Installation nicht.
  `pytest team/tests` **im Kit-Repo** schlägt dagegen erwartungsgemäß fehl —
  die Tests setzen die installierte Ablage voraus (Entrypoints in der Wurzel
  statt unter `bash/entry/` bzw. `pwsh/entry/`).
- **Regeln ändern heißt: Inventarzeile nachziehen.** Stufe 9 prüft jede
  geltende Regel der Vorlage gegen `doku/regel-inventar.md` — wörtliches Zitat,
  und in welcher Datei es steht. Das verbietet keine Änderung, es macht sie
  sichtbar: Wer eine Regel umformuliert, verschiebt oder streicht, bekommt rot
  und muss die betroffene Zeile **benannt** nachziehen, statt sie stillschweigend
  verschwinden zu lassen.
- **Guard-Tests nur in Wegwerf-Repos.** Nie im echten Projekt.
- **`--permission-mode default` ist undokumentiert.** Die beiden Read-Only-Rollen
  (Harry/Marv über `redteam.sh`, Axel) rufen die CLI damit auf. Der Wert wird von
  Claude Code 2.1.206 **akzeptiert**, taucht in `claude --help` aber nicht mehr in
  der Auswahlliste auf (dort stehen `acceptEdits`, `auto`, `bypassPermissions`,
  `manual`, `dontAsk`, `plan`). Falls eine künftige CLI ihn entfernt, schlagen
  genau diese beiden Rollen fehl — dann den passenden Nachfolger einsetzen und
  die Guard-Wirksamkeit erneut gegen die CLI verifizieren (Anhang A.5).
- **Budget-Caps großzügig ansetzen.** Ein zu tiefer Pro-Fall-Cap wirft teure,
  aber plausible Fixes per Rollback weg und **vervielfacht** die Kosten
  (Feld-Lehre `HM-32`).

## Lizenz

[MIT](LICENSE) — © 2026 Max Ron.

Benutzen, ändern, weitergeben und in eigene Projekte einziehen ist ausdrücklich
erlaubt, kommerziell wie privat; es bleibt nur die Namensnennung. Das gilt
**auch für die 336 Dateien, die der Installer im Zielprojekt hinterlässt** — sie
lösen keine Lizenzpflicht für den Code des Zielprojekts aus. Der Code stammt aus
einem eigenen Projekt des Autors; das Urheberrecht liegt vollständig bei ihm.

Das gilt auch für den Banner: `team-banner.webp` ist aus der mitgelieferten
Quelle `team-banner.svg` gerendert und enthält kein fremdes Material.
