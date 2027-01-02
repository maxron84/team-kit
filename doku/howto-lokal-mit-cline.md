# Howto: ein neues Projekt mit dem local kit, gearbeitet nur mit Cline

Schritt für Schritt, von einem leeren Ordner bis zur ersten fertigen Kaskade.
Alles läuft auf deiner Maschine, mit dem lokalen Modell; Claude Code brauchst
du dafür nicht.

Ersetze überall `NAME` durch den Namen deines Projekts (ein Wort, klein, etwa
`haus-assistent`) und `THEMA` durch das Thema der Kaskade (etwa `systemstand`).
Viele Befehle hier enden mit `; echo "Exit $?"`. Dann steht am Ende eine Zahl:
`Exit 0` heißt, es hat geklappt; jede andere sagt, was los war
([Was die Exit-Zahl sagt](#auf-einen-blick)).

## Inhalt

| Du willst | Dann lies |
|---|---|
| wissen, wo du gerade stehst und was als Nächstes kommt | [Auf einen Blick](#auf-einen-blick) |
| ein Wort nachschlagen | [Wörter](#wörter) |
| deinen Rechner einrichten, einmal | [0. Einmal je Maschine](#0-einmal-je-maschine) |
| ein Projekt anlegen, oder eins löschen und neu beginnen | [1. Den Ordner anlegen](#1-den-ordner-anlegen) |
| das Kit installieren, die vier Fragen beantworten | [2. Das Kit installieren](#2-das-kit-installieren) |
| deine Vorgaben („Specs“) ändern | [Deine Vorgaben ändern](#deine-vorgaben-ändern-auch-mitten-im-projekt) |
| Cline einstellen, den Berater starten | [5. Cline einrichten](#5-cline-einrichten-einmal) |
| aus einem alten Projekt (Legacy) ein neues machen | [Ein altes Projekt mitnehmen](#ein-altes-projekt-mitnehmen-legacy) |
| eine Kaskade fahren, ausprobieren, einen Fehler beheben lassen | [6. Eine Kaskade](#6-eine-kaskade) |
| für deine Website drei Entwürfe sehen und einen wählen | [Entwürfe für deine Website](#entwürfe-für-deine-website) |
| einen Knopf, eine Seite oder mehr wieder loswerden | [Wenn etwas wegfallen soll](#wenn-etwas-wegfallen-soll) |
| ein anderes Modell, OpenRouter, Stromkosten, alle Befehle | [7. Tipps zur Laufzeit](#7-tipps-zur-laufzeit) |
| Hilfe, weil etwas hakt | [8. Wenn etwas hakt](#8-wenn-etwas-hakt) |
| nachlesen, was in deiner Sprache gilt (Abschnitt 9) | [JavaScript](#ein-projekt-in-javascript-eine-seite-im-browser) · [PHP](#ein-projekt-in-php-mit-mariadb-seiten-auf-dem-server) · [MariaDB](#mariadb-installieren-einrichten-abschalten-löschen) · [Flutter](#ein-projekt-in-flutter-eine-app-für-handy-und-browser) · [Android](#flutter-und-android-virtuelles-handy-eigenes-handy-alles-wieder-entfernen) · [PowerShell](#ein-projekt-in-powershell-ein-programm-für-das-terminal) |

## Auf einen Blick

Neu hier? Dann fang bei Abschnitt 0 an. Steckst du mitten in einer Kaskade,
steht hier, wo du bist und was als Nächstes kommt. Als Bild, auf einer Seite:
[So arbeitet das local kit](diagramm-local-kit.md).

**Wer was macht**

| Wer | Wo | Was |
|---|---|---|
| **Du** | in Cline und im Terminal | Du entscheidest; jeden Lauf gibst du frei oder startest ihn selbst. |
| **Der Berater** | Cline in VSCodium, in deinem Projekt | Er plant mit dir und beantwortet die Fragen des Abschlusses. Auf deine Freigabe fährt er die Läufe selbst (unten, „Der Berater fährt selbst“), sonst gibt er dir jeden Befehl fertig zum Kopieren. Nach jeder Kaskade lässt er dich ausprobieren, was gebaut ist (Abschnitt 6, Schritt 5). Vor jeder seiner Antworten stehen Datum und Uhrzeit. |
| **Die Rollen** | im Loop, nach deinem Befehl | Der Architekt plant, Ralph baut, Harry und Marv suchen Fehler, Frank behebt sie, Axel ermittelt, was Frank nicht schafft. |

Fehler im Kit selbst meldest du mit `./kit-melden.sh`; die behebt, wer das Kit
pflegt.

**Drei Regeln, die immer gelten**

1. **Das Modell kann nur einer nutzen.** Fährst du einen Lauf selbst, beendest
   du vorher den Berater mit **Strg+C** in seinem Terminal. Läuft er noch, endet der Lauf mit
   Exit 42, und die Meldung sagt: „Der Berater läuft und hält die Sperre“.
2. **Nach jedem Lauf, den du selbst gefahren hast,** beginnst du in Cline eine
   neue Aufgabe mit „Weiter mit K<N>.“ und der Exit-Zahl, etwa „Weiter mit K1, Exit 0.“ Der Berater liest
   den Stand selbst und sagt dir, was als Nächstes kommt. Starten musst du ihn
   dafür nicht: Cline tippt den Befehl selbst in das Terminal des Beraters, so
   wie du es tätest. Steht in Cline „Aborted“, ging das nicht; was dann hilft,
   steht in Abschnitt 5, „Wenn Cline den Berater nicht startet“.
3. **Wo du stehst**, zeigt jederzeit, auch ohne Berater:
   `python3 team/werkbank/werkbank.py stand`. Was der Strom bisher gekostet hat,
   zeigt `python3 team/werkbank/werkbank.py strom` (Abschnitt 7, „Was der Strom
   kostet“).

**Der Berater fährt selbst**

Bevor ein Lauf ansteht, fragt dich der Berater, ob er ihn selbst fährt. Du
antwortest mit A, B oder C:

- **A** (oder „ja“): Er fährt die Kaskade durch, Lauf für Lauf bis zum
  gebuchten Abschluss, und hält nur an, wenn er dich braucht. Danach legt er
  dir vor, was du ausprobierst (Abschnitt 6, Schritt 5).
- **B**: Er fährt nur diesen einen Lauf und fragt vor dem nächsten wieder.
- **C**: Du fährst ihn selbst, wie bisher (die drei Regeln oben).

Was du dann siehst:

- Der Lauf erscheint im Terminal des Beraters, als hättest du ihn getippt,
  mit „Exit N“ am Ende. Du musst nichts beenden und nichts kopieren.
- In Cline steht derweil „API Request“: Der Berater wartet, bis der Lauf zu
  Ende ist. Dann liest er Exit und Verlauf und macht weiter.
- Hält ein Lauf an, gilt dein A weiter: Der Berater sucht die
  Ursache, richtet, was er richten darf, sagt dir in einem Satz, was war, und
  fährt denselben Befehl noch einmal, ohne dich zu fragen. Etwa: „Der Plan
  hielt an, weil ein Text im Auftrag anders stand als im Code. Ich habe den
  Auftrag gerichtet und fahre den Plan neu.“ Hält derselbe Befehl dreimal
  hintereinander an, oder braucht der Berater eine Entscheidung von dir, fragt
  er dich mit A und B. Mit B fragt er vor jedem Lauf ohnehin.
- **Strg+C** im Terminal hält nur den Lauf an. Der Berater bleibt und fragt
  dich, wie es weitergeht; ein zweites Strg+C beendet ihn wie bisher.
  Windows fragt nach Strg+C selbst noch etwas: `Terminate batch job (Y/N)?`,
  auf Deutsch `Batchvorgang abbrechen (J/N)?`. Tippe Y oder J und Enter.
  Ging im Lauf vor deinem Strg+C schon etwas schief, sagt er dir das zuerst,
  etwa: „Vor deinem Strg+C ging im Lauf einiges schief: Viermal
  kam vom Modell keine Antwort, zusammen 22 Minuten, und der Test für Stufe 3
  ließ sich einmal gar nicht schreiben.“ Dann weißt du: Der Lauf war nicht
  nur langsam, er kam nicht voran. Ein neuer Lauf mit demselben Kit hängt
  wahrscheinlich an derselben Stelle.
- Ohne deine Antwort A, B oder „ja“ startet das Kit keinen Lauf. Ein kurzes
  Wort davor stört nicht, „Okay, verstehe. A“ zählt auch; eine Frage oder ein
  „erst …“ davor schon. Schreibst du dem Berater zwischendurch etwas anderes,
  fragt er vor dem nächsten Lauf wieder. Ein bloßes „Weiter.“ oder „Versuch es
  noch einmal.“ zählt wie dein A, wenn du dieselbe Kaskade schon mit A
  freigegeben hast, außer nach Strg+C.
- **Jede neue Kaskade beginnt mit dieser Frage**, jeder Frank-Fix
  auch. Es zählt nur deine Antwort darauf. Ein Beispiel: Der Berater fragt
  „Wie soll die Liste sortiert sein?“, du antwortest A. Damit ist die
  Sortierung entschieden, gestartet wird noch nichts. Erst wenn er fragt „Soll
  ich den Befehl selbst im Terminal fahren?“ und du wieder A antwortest, läuft
  die Kaskade los. Vergisst er die Frage, lehnt das Kit den Start ab, und er
  holt sie nach.
- Brichst du die Aufgabe in Cline ab, läuft der Lauf im Terminal weiter.
  Schreib danach „Weiter mit K<N>.“

**Der Kreislauf einer Kaskade**

| Schritt | Berater, wenn du selbst fährst | Was du tust | Gut ist |
|---|---|---|---|
| 1. Auftrag | an | Sag ihm, was du willst. Er fragt mit A, B und C nach und schreibt den Auftrag. | Auftrag committet |
| 2. Plan | aus, danach an | `./architekt.sh plan … && ./architekt.sh aushaertung …`, ein Befehl, meist fünf bis zwanzig Minuten. Danach „Weiter mit K<N>, Exit 0.“: Er liest den Plan gegen den Auftrag und committet ihn. | Plan committet |
| 3. Bau | aus | `bash plans/…/sequenz.sh`, ein Befehl, meist zehn bis dreißig Minuten, bei vielen Stufen oder Funden länger | Exit 46 oder 0 |
| 4. Abschluss samt Kosten | an, dann aus | Er beantwortet die Fragen mit dir, dann `./architekt.sh abschluss …`. Zuletzt bucht eine Zeile von ihm die Kosten. | `git status` leer |
| 5. Ausprobieren | an | Er öffnet dir einen Leitfaden, `notizen/leitfaden.md`. Du probierst die Schritte im Terminal aus und antwortest mit A (passt), B (etwas stimmt nicht) oder C (später). Erst danach beginnt die nächste Kaskade. | Antwort committet |

Fährt der Berater die Läufe (A oder B, oben), bleibt er immer an, und du
beendest nichts. Dieselben fünf Schritte nennt auch
`python3 team/werkbank/werkbank.py stand`. Die Befehle im Einzelnen stehen in Abschnitt 6. Der Berater
gibt sie dir mit dem richtigen Namen der Kaskade, in einem Block mit
„Jetzt du:“.

**Was die Exit-Zahl sagt** (bei `./architekt.sh` und am Ende des Baus)

| Exit | Heißt | Du tust |
|---|---|---|
| 0 | fertig | Berater starten: „Weiter mit K<N>, Exit 0.“ |
| 46 | Fragen oder Funde an dich; am Ende des Baus normal | Berater starten: „Weiter mit K<N>, Exit 46.“ |
| 42 | Das Modell war nicht erreichbar, meist lief der Berater noch. | Berater beenden, den Befehl noch einmal fahren |
| 47 | nicht quittiert: Eine Stufe ist nicht gebaut, etwa weil alte Tests rot wurden, oder ein Lauf schrieb, wo er nicht durfte. | Berater starten und fragen; nichts von Hand richten |
| 1 | ohne Ergebnis, etwa ein Plan, dessen Prüfung rot blieb | Berater starten: „Weiter mit K<N>, Exit 1.“ |
| 2 | falsch bedient, es lief nichts | Befehl prüfen, den Berater fragen |
| 130 | Du hast abgebrochen (Strg+C). | den Befehl noch einmal fahren |

Endet der Bau mit **Exit 44**, ist gebaut, aber ein Test ist rot: Berater
starten, „Weiter mit K<N>, Exit 44.“ Alle Zahlen erklärt `TEAM.md` im Projekt.

**Wie der Berater antwortet.** Ist eine Antwort länger, auch eine mit einer
Frage, bekommst du sie zweimal: oben „TL;DR“, das Wichtigste in wenigen Zeilen,
darunter „Ausführlich“, am Ende „Jetzt du:“ mit den Schritten. Lies zuerst die
kurze Fassung; die lange brauchst du, wenn du nachprüfen willst. Vergisst er
die kurze, holt das Kit sie gleich nach; dann steht ganz unten „TL;DR (vom Kit
nachgereicht)“.

**Funde, die an dich gehen.** Ist ein Fehler schon durch den Fix eines
anderen Funds behoben, merkt das Kit es selbst und setzt den Fund auf
„überholt“; er kommt gar nicht erst zu dir. Geht doch einer an dich, sagt der
Berater dir in einem Satz, was los ist, und empfiehlt, was zu tun ist. Du
antwortest nur „ja“ oder wählst A, B oder C. Er stellt dir eine Frage auf
einmal; sind es mehrere kleine Punkte, fragt er zuerst, ob alle wie empfohlen
gelten sollen. Nummern von Funden, Status oder Commits musst du nie kennen.

**Ein Update des Kits.** Der Berater muss dafür aus sein. Unter Linux:

```bash
bash ~/Projects/team-kit/bash/install.sh ~/Projects/NAME --update; echo "Exit $?"
```

Unter Windows, in PowerShell 7:

```powershell
pwsh -File $HOME\Projects\team-kit\pwsh\install.ps1 $HOME\Projects\NAME -Update; "Exit $LASTEXITCODE"
```

Auch das Update fährt den Selbsttest (Abschnitt 2), mit `pytest-xdist` in etwa
zwei Minuten, bei einer App in Flutter in gut dreien; unter Windows dauert er
länger. Brichst du ihn mit Strg+C
ab, ist das Update trotzdem vollständig; nur die Probe fehlt. Am Ende nennt der
Installer zwei `git -C`-Zeilen für den Commit, genau mit den Dateien des
Updates; führ sie aus.

Zwei Listen kann das Update dir vorher zeigen. „Im Projekt geändert und ersetzt“:
Diese Dateien des Kits hattest du geändert; deine Fassung liegt unter
`backups/`. „Aus einer früheren Fassung des Kits, heute nicht mehr dabei“: Diese
Dateien braucht niemand mehr, du kannst sie löschen; das Kit tut es nicht
selbst. Ein Schalter am Update stellt auch die Bahnen um:

| Du willst | Linux | Windows |
|---|---|---|
| nur Linux (Bash) | `--nur-bash` | `-NurBash` |
| nur Windows (PowerShell) | `--nur-pwsh` | `-NurPwsh` |
| beide | `--beide-bahnen` | `-BeideBahnen` |

Entfernt wird dabei nur, was unverändert aus dem Kit stammt; was du geändert
hast, bleibt liegen, und der Installer nennt es.

Danach startest du den Berater neu, in einer neuen Aufgabe.

### Wörter

| Wort | Heißt hier |
|---|---|
| Kaskade | ein Durchgang von Auftrag bis Ausprobieren; danach kann dein Programm eine Sache mehr |
| Stufe | ein kleiner Schritt darin, mit eigenem Test und eigenem Commit |
| Commit | ein gesicherter Stand in Git; man kann jederzeit zu ihm zurück |
| Abnahmetest | ein Test, der vor dem Bau rot ist und danach grün sein muss: So merkt das Kit, dass die Stufe wirklich etwas kann |
| Aushärtung | der letzte Blick auf den Plan; sie schreibt auch die Sequenz |
| Sequenz | das Skript, das eine Kaskade baut, prüft und abschließt |
| Fund, Beutebuch | ein Fehler, den Harry oder Marv mit einem Test belegt haben; das Beutebuch (`plans/beutebuch.md`) ist die Liste davon |
| Ledger, Domäne | das Kassenbuch der Kaskaden (`.budget-ledger`) und das Konto darin, meist `produkt` |
| Handabnahme | du probierst aus, was gebaut ist, und antwortest mit A, B oder C |
| Token, Fenster | Token sind die Stücke, in denen ein Modell liest und schreibt; das Fenster sagt, wie viele es auf einmal im Blick hat |

## 0. Einmal je Maschine

Zum ersten Mal hier? Unter der Tabelle steht der Weg Schritt für Schritt.

| Was du brauchst | So prüfst du es |
|---|---|
| Linux mit Bash oder Windows mit PowerShell 7 (`pwsh`), dazu git und Python 3.11 oder neuer | Linux: `python3 --version`; Windows: `python --version` |
| Eine Grafikkarte mit 16 GB; getestet sind RTX 5060 Ti 16 GB und RTX 5080 | `nvidia-smi` |
| Den Bildschirm am Mainboard, nicht an der Karte | `nvidia-smi --query-gpu=display_active,memory.used --format=csv,noheader` zeigt `Disabled` und nur wenige MiB |
| LM Studio mit laufendem Server und `lms` im PATH, die Modelle `lokal/qwen3.8-27b-gsq-rco-72k` und `lokal/qwen3.8-27b-gsq-rco-44k-turbo` (ein anderes Modell oder vLLM: Abschnitt 7, „Ein anderes Modell“) | `lms ls` |
| Für ein Produkt in Bash `shellcheck`, in Python `ruff` | `shellcheck --version` oder `ruff --version` |
| Für ein Produkt in JavaScript (eine Seite im Browser) Node.js 20 oder neuer: Die Tests rufen den Code über Node auf | `node --version` |
| Dazu Firefox: Das Kit sieht sich deine Seite darin selbst an, ohne Fenster. Fehlt er, geht alles andere trotzdem | `firefox --version` |
| Für ein Produkt in PHP (Seiten auf dem Server) PHP 8.4 mit dem Treiber für MariaDB und MariaDB selbst (Abschnitt 9, „Ein Projekt in PHP mit MariaDB“) | `php -m \| grep pdo_mysql` und `mariadb --version` |
| Für ein Produkt in Flutter (eine App für Handy und Browser) das Flutter SDK, es bringt Dart mit (Abschnitt 9, „Ein Projekt in Flutter“) | `flutter --version` |
| VSCodium mit der Erweiterung Cline | – |
| Unter Linux tmux, damit Cline den Berater wieder starten kann; unter Windows brauchst du es nicht | `tmux -V` |
| `pytest`: Damit laufen alle Tests, in jeder Sprache | `python3 -m pytest --version` |
| Freiwillig: `pytest-xdist` (unter Debian das Paket `python3-pytest-xdist`, unter Windows `python -m pip install pytest-xdist`). Damit dauert der Selbsttest bei Einrichtung und Update unter Linux etwa zwei Minuten, bei einer App in Flutter gut drei, sonst ein Vielfaches | `python3 -c "import xdist"` sagt nichts, unter Windows `python -c "import xdist"` |
| Das Kit unter `~/Projects/team-kit` | `ls ~/Projects/team-kit` |
| Git kennt deinen Namen | `git config --global user.name` zeigt ihn |

**Was root darf, machst du selbst.** Das Kit bekommt nie Root-Rechte; es ruft
weder `sudo` noch `su`. Wo diese Anleitung etwas als root installiert, steht die
Zeile mit `su`: Du tippst sie, und `su` fragt nach dem Passwort von root. Den
Strich hinter `su` braucht `apt`; ohne ihn findet es einen Teil seiner Programme
nicht und bricht ab. Darf dein Benutzer `sudo` (unter Ubuntu üblich; `groups`
zeigt dann `sudo`), geht es kürzer, und gefragt wird nach deinem eigenen
Passwort: Aus `su - -c "apt install tmux"` wird `sudo apt install tmux`.

### Zum ersten Mal auf diesem Rechner (Linux)

Einmal, in dieser Reihenfolge. Was schon da ist, überspringst du.

1. **Die Programme aus Debian**, als root:

   ```bash
   su - -c "apt install -y git tmux shellcheck pipx python3-pytest python3-pytest-xdist"; echo "Exit $?"
   ```

   Für ein Produkt in Python dazu `ruff`, ohne root; Debian hat kein Paket
   dafür. Danach öffnest du ein neues Terminal:

   ```bash
   pipx install ruff && pipx ensurepath; echo "Exit $?"
   ```

2. **Dein Name in Git.** Jeder Commit trägt ihn; ohne ihn nimmt Git keinen an:

   ```bash
   git config --global user.name "Dein Name" && git config --global user.email "du@example.org"; echo "Exit $?"
   ```

3. **Das Kit holen:**

   ```bash
   git clone https://github.com/maxron84/team-kit.git ~/Projects/team-kit; echo "Exit $?"
   ```

   Eine neuere Fassung holst du später mit `git -C ~/Projects/team-kit pull`.
   In dein Projekt kommt sie erst mit einem Update (oben, „Ein Update des
   Kits“).
4. **LM Studio** von [lmstudio.ai](https://lmstudio.ai) installieren und einmal
   öffnen. Such darin nach `ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF` und lade
   `Qwen3.8-27B-GSQ-RCO-IQ3_S-mtp.gguf` (12 GB) und die Datei, die mit `mmproj`
   beginnt (1 GB; damit sieht der Berater Bilder). Das `mtp` im Namen ist
   wichtig: Ohne diesen Teil gibt es den schnellen Turbo nicht.
5. **Die zwei Einträge des Kits.** Das Kit nutzt dasselbe Modell auf zwei
   Arten: mit großem Fenster (72K) für den Berater und den Plan, und als Turbo
   (44K) für kleine Aufträge. Beide Einstellungen liegen im Kit; kopier sie zu
   LM Studio:

   ```bash
   mkdir -p ~/.lmstudio/hub/models && cp -r ~/Projects/team-kit/doku/lmstudio/lokal ~/.lmstudio/hub/models/; echo "Exit $?"
   ```

   Zur Probe: `~/.lmstudio/bin/lms ls` zeigt danach
   `lokal/qwen3.8-27b-gsq-rco-72k` und `lokal/qwen3.8-27b-gsq-rco-44k-turbo`.
   Fehlt einer, schließ LM Studio ganz und öffne es wieder.
6. **VSCodium** von [vscodium.com](https://vscodium.com) installieren, darin
   unter „Erweiterungen“ nach „Cline“ suchen und es installieren. Eingestellt
   wird Cline in Abschnitt 5.

Weiter geht es mit Abschnitt 1.

## 1. Den Ordner anlegen

**Linux** (im Terminal):

```bash
mkdir -p ~/Projects/NAME && cd ~/Projects/NAME && git init && git commit --allow-empty -m "init"
```

**Windows** (in PowerShell 7):

```powershell
mkdir $HOME\Projects\NAME; cd $HOME\Projects\NAME; git init; git commit --allow-empty -m "init"
```

### Von vorn anfangen

Willst du ein Projekt löschen und neu installieren, etwa weil beim
Installieren etwas schiefging, gehst du so vor:

1. Läuft der Berater, beende ihn mit **Strg+C** in seinem Terminal.
2. Schließ das Fenster von VSCodium mit dem Projekt.
3. Lösch den Ordner. Das nimmt alles darin mit, auch alle Commits; was du auf
   GitHub gepusht hast, bleibt dort.

   **Linux:**

   ```bash
   cd ~ && rm -rf ~/Projects/NAME; echo "Exit $?"
   ```

   **Windows** (steht danach `False` da, ist der Ordner weg):

   ```powershell
   cd $HOME; Remove-Item -Recurse -Force $HOME\Projects\NAME; Test-Path $HOME\Projects\NAME
   ```

4. Hatte das Projekt eine Datenbank in MariaDB, lösch auch sie. Die Zeile dafür
   steht in Abschnitt 9, „MariaDB: installieren, einrichten,
   abschalten, löschen“. Heißt das neue Projekt wie das alte, geht es auch
   ohne: Das Kit richtet die Datenbank dann neu ein, die alten Daten bleiben
   aber darin.
5. Leg den Ordner neu an wie oben und installiere wie in Abschnitt 2. In
   Cline beginnst du danach eine neue Aufgabe; die alten gehören zum
   gelöschten Projekt.

## 2. Das Kit installieren

Der Befehl hängt von deinem Rechner ab. Der Schalter am Ende legt nur die
Dateien ab, die dein Rechner braucht: unter Linux die für Bash (`--nur-bash`),
unter Windows die für PowerShell (`-NurPwsh`).

**Linux** (im Terminal), nur die Bash-Dateien:

```bash
bash ~/Projects/team-kit/bash/install.sh ~/Projects/NAME --lokal --nur-bash
```

**Windows** (in PowerShell 7), nur die PowerShell-Dateien:

```powershell
pwsh -File $HOME\Projects\team-kit\pwsh\install.ps1 $HOME\Projects\NAME -Lokal -NurPwsh
```

Arbeitest du an einem Projekt mal unter Linux und mal unter Windows, lässt du
den Schalter weg: Dann kommen beide. Umstellen geht später mit einem Update
(siehe „Ein Update des Kits“).

**Unter Windows geht es wie unter Linux** (`BL-387`, Welle S114), mit vier
Unterschieden:

| Hier steht | Unter Windows |
|---|---|
| `python3` | `python` |
| `./architekt.sh …` | `.\architekt.cmd …` |
| `bash …/sequenz.sh; echo "Exit $?"` | `pwsh -NoProfile -File …/sequenz.ps1; "Exit $LASTEXITCODE"` |
| `codium` | `code`, wenn dein Editor VS Code heißt |

Der Berater und das Kit nennen dir die Befehle dort von selbst so. tmux gibt es
unter Windows nicht. Der Berater läuft darum einfach in dem Terminal, in dem du
ihn startest, und dort startet ihn Cline auch wieder. Machst du VSCodium zu und
wieder auf, startest du ihn einmal selbst (Abschnitt 5).

### Vier Fragen, der Rest geht von selbst

Mit `--lokal` (unter Windows `-Lokal`) fragt der Installer nur, was du
entscheidest. Enter nimmt den Vorschlag in [Klammern].

| Frage | Was du eingibst | Beispiel |
|---|---|---|
| 1. Zweck | ein Satz, wofür es das Projekt gibt | Ein Python-Programm mit sqlite-Datenbank und HTML/CSS/JS als Bedienoberfläche im Browser. |
| 2. Sprache | `python`, `bash`, `js` (eine Seite im Browser), `php` (Seiten auf dem Server, mit MariaDB), `flutter` (eine App für Handy und Browser) oder `powershell` (ein Programm für das Terminal, vor allem unter Windows); kennt der Installer die Antwort nicht, fragt er noch einmal | Enter (`python`) |
| 3. Technik | ein Satz: Sprache, Ort des Codes, Bausteine, Tests | Python 3 unter src/, Datenbank mit sqlite3, Tests mit pytest |
| 4. Auslieferung | wie das Programm zu seinen Nutzern kommt | Enter (Keine: läuft aus dem Ordner im Terminal, nur CLI.) |

Alles andere legt der Installer selbst fest:

| Was | Wert |
|---|---|
| Projektname | der Name des Ordners |
| Ordner | `src/` für den Code, `tests/` für die Tests, `plans/` für Pläne und Berichte |
| Prüfbefehl | `python3 -m pytest -q tests`, unter Windows `python -m pytest -q tests`; immer, auch für ein Programm in Bash |
| Rollen | alle sechs auf `lokal`: Ralph, Harry, Marv, Frank, Axel und der Architekt |

Er trägt alles in `AGENTS.md`, `werkbank.toml` und `team.config.sh` (unter
Windows `team.config.ps1`) ein, fährt einen Selbsttest und committet die
Einrichtung selbst. Am Ende steht „✓ Committet“ und der Befehl für den Berater
(Abschnitt 5). Der Selbsttest prüft das Kit mit seinen eigenen Tests, mehreren
tausend; du siehst den Fortschritt. Mit `pytest-xdist` (Abschnitt 0)
laufen sie auf bis zu acht Prozesse verteilt, höchstens auf der Hälfte der
Kerne, damit du am Rechner weiterarbeiten kannst. Das dauert unter Linux etwa
zwei Minuten, bei einer App in Flutter gut drei, denn dort bedient das Kit zur
Probe echte kleine Apps, unter Windows länger. Davor steht „Die Tests des Kits laufen auf mehrere
Prozesse verteilt“. Tests für eine andere Sprache als deine überspringt es
(„skipped“). War ein Test nur rot, weil der Rechner gerade voll ausgelastet war,
fährt der Installer ihn gleich noch einmal allein („Allein grün; das zählt.“);
bleibt er rot, ist er rot. Ohne das Paket laufen dieselben Tests einer nach dem
anderen, ein Vielfaches davon, und die Zeile davor nennt dir das Paket.

**Die Technik** ist ein Satz: welche Sprache, wo der Code liegt, welche
Bausteine dein Programm braucht und womit getestet wird. Cline liest ihn bei
jeder Anfrage mit; je genauer er ist, desto besser passt, was das Modell
schreibt. Den Vorschlag in [Klammern] baut der Installer aus deiner Sprache.
Beispiele:

| Dein Projekt | Technik in einer Zeile |
|---|---|
| ein Programm in Python, das seine Daten in einer Datenbank hält | `Python 3 unter src/, Datenbank mit sqlite3, Tests mit pytest` |
| ein Programm in Python ohne Datenbank | `Python 3 unter src/, Tests mit pytest` |
| ein Werkzeug in Bash für das Terminal | `Bash 5 unter src/, Tests mit pytest` |
| ein Werkzeug in Bash, das andere Programme aufruft | `Bash 5 unter src/, ruft git und sed auf, Tests mit pytest` |
| eine Seite im Browser, etwa ein Spiel | `JavaScript als ES-Module unter src/, dazu index.html und style.css, Tests mit pytest über die Brücke zu Node` |
| Seiten mit Formularen und einer Datenbank, etwa ein Haushaltsbuch | `PHP 8.4 unter src/, Seiten auf dem Server, Datenbank MariaDB über PDO, Tests mit pytest über die Brücke zu PHP` |
| eine App für Handy und Browser, etwa ein Einkaufszettel | `Dart mit Flutter unter src/, eine App für Android und den Browser, Tests mit pytest über die Brücke zu Flutter` |
| ein Programm in PowerShell für das Terminal, etwa ein Fahrtenbuch | `PowerShell 7 unter src/, ein Programm im Terminal, Tests mit pytest über die Brücke zu PowerShell` |

**Die Auslieferung** sagt, wie dein Programm zu seinen Nutzern kommt; der
Abschluss jeder Kaskade fragt danach. Beispiele:

| Dein Projekt | Auslieferung |
|---|---|
| ein Werkzeug, das du nur selbst im Ordner startest | `Keine: läuft aus dem Ordner im Terminal, nur CLI.` |
| ein Python-Paket für andere | `Als Paket über pip; die Version steht im CHANGELOG.` |
| ein Programm zum Herunterladen | `Als Release auf GitHub mit Archiv; die Version steht im CHANGELOG.` |
| eine Webseite | `Die Dateien aus src/ werden auf einen Webserver kopiert.` |
| eine Seite, die du selbst im Browser öffnest | `Keine: die Seite läuft aus dem Ordner im Browser, gestartet mit python3 -m http.server -d src 8000.` |
| Seiten in PHP, die du selbst im Browser öffnest | `Keine: die Seiten laufen aus dem Ordner im Browser, gestartet mit php -S localhost:8000 -t src; die Datenbank in MariaDB.` |
| eine App in Flutter, die du selbst ausprobierst | `Keine: die App läuft aus dem Ordner, im Browser oder auf dem virtuellen Handy, gestartet mit python3 team/werkbank/werkbank.py app.` |
| eine Android-App | `Als APK zum Installieren auf dem Handy.` |

**Der Prüfbefehl** fährt alle Tests deines Projekts. Im local kit laufen die
Tests immer mit pytest, auch wenn dein Programm in Bash geschrieben ist. Das
`tests` am Ende muss dabei sein: Ohne den Ordner sammelt pytest auch die
mehreren tausend Tests des Kits unter `team/` ein.

**Was in deiner Sprache gilt,** steht hinten in Abschnitt 9:
[JavaScript](#ein-projekt-in-javascript-eine-seite-im-browser),
[PHP](#ein-projekt-in-php-mit-mariadb-seiten-auf-dem-server),
[MariaDB](#mariadb-installieren-einrichten-abschalten-löschen),
[Flutter](#ein-projekt-in-flutter-eine-app-für-handy-und-browser),
[Android](#flutter-und-android-virtuelles-handy-eigenes-handy-alles-wieder-entfernen) und
[PowerShell](#ein-projekt-in-powershell-ein-programm-für-das-terminal).
Für PHP und Flutter installierst du dort zuerst, was dein Rechner dafür braucht.
Python und Bash brauchen nichts Eigenes.

## 3. Nachsehen, was eingetragen ist

Öffne den Ordner in VSCodium: unter Linux `codium ~/Projects/NAME`, unter
Windows `codium $HOME\Projects\NAME`. Oben in der `AGENTS.md` steht dann zum
Beispiel:

| Zeile | Beispiel |
|---|---|
| Zweck | Ein Python-Programm mit sqlite-Datenbank und HTML/CSS/JS als Bedienoberfläche im Browser. |
| Technik | Python 3 unter src/, Datenbank mit sqlite3, Tests mit pytest |
| Prüfbefehl | `python3 -m pytest -q tests` |
| Auslieferung | Keine: läuft aus dem Ordner im Terminal, nur CLI. |

Hast du beim Zweck nur Enter gedrückt, steht dort ein `TODO`; der Installer
sagt es dir am Ende. Trag den Satz in der Zeile Zweck ein, speichere und
committe. Unter Linux:

```bash
git -C ~/Projects/NAME commit -am "docs: Zweck eingetragen"; echo "Exit $?"
```

Unter Windows:

```powershell
git -C $HOME\Projects\NAME commit -am "docs: Zweck eingetragen"; "Exit $LASTEXITCODE"
```

### Deine Vorgaben ändern, auch mitten im Projekt

In der `AGENTS.md` stehen deine Vorgaben, die „Specs“: wofür das Programm da
ist, womit es gebaut wird und welche Regeln immer gelten. **Am einfachsten sagst
du es dem Berater**, in deinen Worten, als Nachricht in Cline:

| Du sagst zum Beispiel | Das trägt er ein |
|---|---|
| „Ändere die Specs: Mobile First statt Web.“ | beim Zweck: für das Handy; als Regel: Das Handy geht vor, der Browser ist nur zum Ausprobieren |
| „Die Schrift muss ab jetzt immer groß sein, die App ist für meine Eltern.“ | beim Zweck: für wen; als Regel: überall große Schrift |
| „Ab jetzt heißt es überall Aufgabe, nie Posten.“ | als Regel: das Wort, das der Mensch liest |

Das Wort „Specs“ oder „Vorgaben“ ist nicht nötig, es sagt ihm aber sofort, was
du meinst. Du kannst es auch an ein „Weiter.“ anhängen. Er trägt es ein, sichert
es und sagt dir in einem Satz, was jetzt dort steht. Ab dann gilt es für jede
Kaskade, auch in einer neuen Aufgabe: Das Kit gibt es dem Modell beim Planen, beim
Prüfen und beim Beheben von Fehlern jedes Mal selbst mit. Was schon gebaut ist,
ändert sich dadurch nicht von selbst: Er fragt dich, ob die nächste Kaskade es
anpasst.

Eine einzelne neue Sache, etwa „Ich möchte Aufgaben umsortieren können“, ist
keine Vorgabe, sondern die nächste Kaskade. Auch das sagst du ihm einfach; er
fragt nach und schreibt den Auftrag.

Von Hand geht es auch. Danach committest du genauso wie oben, mit einer
passenden Nachricht:

| Du willst | Datei | Was du änderst |
|---|---|---|
| Zweck, Technik oder Auslieferung anders | `AGENTS.md` | die Zeile in der Tabelle oben |
| ein Programm in Bash statt in Python | `werkbank.toml` | unter `[techstack]`: `stack = "bash"`; dazu in `AGENTS.md` die Technik |

## 4. Wenn der Installer nicht selbst committet hat

Steht am Ende statt „✓ Committet“ der Satz „Committen, genau das, was die
Einrichtung angelegt hat“ mit zwei Zeilen, die mit `git -C` beginnen, führ
diese beiden Zeilen aus. Das passiert, wenn im Ordner vorher schon etwas
geändert war; der Installer nennt darunter die Datei. Steht sie unter „Im
Commit, aber schon VORHER geändert“, prüfst du, ob deine Änderung mit hinein
soll. Danach muss `git status --short` leer sein. Erst dann starten die
Rollen: Eine Datei, die nicht committet ist, hält der Wächter für einen
Übergriff.

## 5. Cline einrichten (einmal)

Im Terminal von VSCodium, aus dem Projekt:

```bash
python3 team/werkbank/werkbank.py consultant
```

Das lädt das Modell, startet einen Vermittler und zeigt die Einstellungen für
Cline. Lass dieses Terminal laufen: Es ist das Terminal des Beraters. Zuerst
zieht der Befehl darin in tmux um, in die Sitzung `berater-NAME`; du siehst
dann unten eine grüne Leiste. Geht der Berater aus, etwa nach 30 Minuten ohne
Anfrage, startet Cline ihn dort wieder (Regel 2 oben). Zum Ausprobieren nimmst
du ein zweites Terminal. Starte darin kein tmux, dann hält Cline es nie für das
des Beraters. Fehlt tmux, sagt der Befehl es; dann einmal
`su - -c "apt install -y tmux"`. In Cline, unter den Einstellungen, für
**Act** und für **Plan**:

| Feld | Wert |
|---|---|
| API Provider | OpenAI Compatible |
| Base URL | `http://127.0.0.1:1235/v1` |
| API Key | irgendein Wort, etwa `lokal` |
| Model ID | `lokal/qwen3.8-27b-gsq-rco-72k` |
| Context Window Size | `73728` |

Unter Windows heißt der Befehl `python team/werkbank/werkbank.py consultant`.
Umgezogen wird dort nichts: Der Berater läuft in diesem Terminal, und geht er
aus, startet ihn Cline genau dort wieder.

Dann in Cline eine neue Aufgabe beginnen, etwa mit „Hallo, wo stehen wir?“.
Cline ist hier der **Berater**: Er liest sein Briefing
(`.clinerules/consultant.md`) und `AGENTS.md` von selbst.

### Wenn Cline den Berater nicht startet

1. **In welches Terminal Cline tippt.** Das Terminal des Beraters ist das, in
   dem er zuletzt lief; die Ausgabe steht dort, und Strg+C beendet ihn dort.
   Ist es zu, etwa nach einem Neustart von VSCodium, oder kennt Cline es noch
   nicht, etwa gleich nach einem Update, gilt das einzige Terminal mit tmux in
   deinem Projekt als seins. Ein Beispiel: Unten hast du zwei Terminals, eins
   mit grüner Leiste (das ist tmux) und eins ohne, in dem du ausprobierst. Dann
   startet Cline den Berater in dem mit der grünen Leiste. Hast du zwei mit
   grüner Leiste, rät Cline nicht. In ein anderes Terminal tippt Cline nie.
   **Unter Windows** kennt Cline nur das Terminal, in dem der Berater zuletzt
   lief. Ist es zu, etwa nach einem Neustart von VSCodium, startest du ihn einmal
   selbst; ab dann startet ihn Cline dort wieder.
2. **Cline zeigt „Aborted“.** Dann hält Cline deine Nachricht an: Dort steht
   „Hook: TaskStart“ (bei einer weiteren Nachricht „Hook: UserPromptSubmit“)
   und darunter „Aborted“. Das heißt: Berater starten mit
   `python3 team/werkbank/werkbank.py consultant`, dann die Nachricht noch
   einmal schicken, unter Windows mit `python` statt `python3`. Steht dort
   „Aborted“, obwohl Cline den Befehl getippt hat, ging der Berater gleich wieder
   aus; den Grund zeigt das Terminal.

### Ein altes Projekt mitnehmen (Legacy)

Soll ein altes Projekt neu werden, leg dafür einen **neuen** Ordner an
(Abschnitt 1) und installiere das Kit darin (Abschnitt 2). Dann sag dem Berater,
wo das alte liegt:

> Mein altes Projekt liegt unter ~/Projects/ALT. Es soll neu werden.

Er zeigt dir, was mitkäme, und fragt. Auf dein **A** holt er es selbst, du
tippst nichts: Dann liegt es im neuen Projekt unter `legacy/`, schon committet.
Am alten Ort ändert sich nichts. Das Holen läuft auf deiner Maschine, ohne
Modell und ohne Netz.

| Im alten Projekt | Kommt mit? |
|---|---|
| dein Programm oder deine Website | ja |
| Backlog, Pläne, Doku, Changelog | ja |
| war es schon mit dem Team gebaut: dessen Skripte, Rollen, Tests und Protokolle | nein |
| Pakete wie `node_modules` | nein |
| Dateien, die Schlüssel oder Passwörter tragen, etwa `.env` | nein |

Danach liest der Berater darin nach und fragt dich, was bleibt, was wegfällt und
was neu dazukommt. Namen, Kunden und Referenzen nimmt er von dort oder von dir;
erfinden soll er keine. Fällt dir doch so etwas auf, sag es ihm. Was vom alten
Text bleibt, steht danach wörtlich im Auftrag: Die Rollen, die bauen, lesen
`legacy/` nicht. Steht dort nur „wie im alten Projekt“, hält der Plan an, bevor
er Zeit kostet, und der Berater trägt den Text nach.

Das local kit baut damit neu. Alten Code dort weiterentwickeln, wo er liegt, kann
es noch nicht.

`legacy/` ist nur zum Nachlesen, dein neues Programm benutzt nichts daraus.
Selbst hineinsehen kannst du auch:

```bash
python3 team/werkbank/werkbank.py legacy; echo "Exit $?"
python3 team/werkbank/werkbank.py legacy backlog; echo "Exit $?"
```

Das erste zeigt, was darin ist, das zweite die alten Einträge, das Offene zuerst.
Brauchst du den Ordner nicht mehr:

```bash
git rm -r -q legacy && git commit -q -m "chore: legacy entfernt"; echo "Exit $?"
```

**Vor dem ersten Push:** `legacy/` ist im Commit und kommt mit auf GitHub, auch
wenn du es später löschst. Soll es niemand sehen, leg das neue Projekt dort als
privat an.

## 6. Eine Kaskade

Eine Kaskade baut **eine** Sache. Der Berater hilft dir; Rollen und Läufe
startest du selbst im Terminal, oder er fährt sie auf deine Freigabe (oben,
„Der Berater fährt selbst“). Dann entfällt alles, was hier vom Beenden des
Beraters steht.

**Wichtig:** Das Modell kann immer nur einer nutzen. Vor jedem Lauf (Plan,
Aushärtung, Bau, Abschluss) beendest du den Berater mit **Strg+C** in seinem
Terminal; danach startet ihn deine nächste Nachricht in Cline (Regel 2), sonst
startest du ihn wieder (Abschnitt 5, der Befehl genügt).

1. **Auftrag:** Erzähl dem Berater, was du willst. Er fragt nach, mit
   Antworten A, B und C, und schreibt den Auftrag nach
   `plans/team-kaskade-1-THEMA/auftrag.md`. Committen tut er ihn selbst.

   **Vor der ersten Kaskade** sagt er dir zuerst in höchstens fünf Punkten,
   was du danach mit dem Programm tun kannst, und fragt, ob das so stimmt. Das
   sieht etwa so aus:

   > Wir sind ganz am Anfang, es gibt noch keinen Code. Nach der ersten
   > Kaskade kannst du mit der App:
   >
   > 1. eintragen, was fehlt (Feld „Was fehlt?“, Knopf „Eintragen“)
   > 2. abhaken, was im Wagen liegt, und den Haken wieder wegnehmen
   > 3. einen Eintrag löschen
   > 4. die App schließen, und beim nächsten Öffnen ist die Liste noch da
   >
   > **A** — genau so (empfohlen)<br>
   > **B** — etwas anders

   Du antwortest „A“ oder sagst in deinen Worten, was anders sein soll, etwa
   „B, ich möchte noch die Menge dazu schreiben“. Erst danach schreibt er den
   Auftrag. Nennst du dabei ein Handy oder den Emulator, sagt er gleich, mit
   welchem Befehl das geht (Abschnitt 9, „Flutter und Android“). Geht es um
   eine neue Website oder ein anderes Aussehen, zeigt er dir vorher drei
   Entwürfe (unten, „Entwürfe für deine Website“).

   **Fragt dein Programm einen Dienst im Netz ab** (etwa eine REST-API für
   Wetter oder Sportdaten), braucht der Auftrag eine echte Antwort dieses
   Dienstes. Sonst rät das Modell, wie die Antwort aussieht, die Tests prüfen
   nur das Geratene, und erst dein Versuch mit dem echten Schlüssel zeigt den
   Fehler. Der Berater sucht die Doku des Dienstes selbst im Netz, über
   DuckDuckGo, ohne Konto und ohne Schlüssel, und zieht die Beispielantworten
   heraus. Das sieht etwa so aus:

   ```bash
   python3 team/werkbank/werkbank.py suche wetter api antwort beispiel
   python3 team/werkbank/werkbank.py doku https://docs.example.org/v1/wetter wetter
   ```

   Der erste Befehl zeigt Treffer mit Titel und Adresse, der zweite die
   Beispielantworten einer Seite als JSON, gekürzt. Die ganze Seite legt er
   als Text unter `notizen/doku/` ab. Findet er keine Beispielantwort, etwa
   weil die Seite ihre Beispiele erst im Browser zeigt, gibt er dir einen
   Befehl, etwa:

   ```bash
   curl -s -H "X-Auth-Token: DEIN_SCHLUESSEL" "https://api.example.org/v1/wetter?ort=Bonn" > notizen/antwort.json; echo "Exit $?"
   ```

   Statt `DEIN_SCHLUESSEL` trägst du deinen Schlüssel ein; er landet in keiner
   Datei des Projekts. Der Berater liest die Antwort und schreibt in den
   Auftrag, welche Felder das Programm liest, genau wie der Dienst sie
   schreibt, etwa:

   ```json
   {"ort": "Bonn", "temperatur": 21.5, "einheit": "C"}
   ```

   Fehlt die Antwort im Auftrag, hält `plan` an, bevor das Modell rechnet, und
   sagt, was fehlt. Dieselbe echte Antwort bekommen auch Harry und Marv. Und
   jeder neue Test wird neu geschrieben, wenn seine Attrappe Felder nennt, die
   in der echten Antwort nicht vorkommen, etwa `standingGroups`, wo der Dienst
   nur `table` kennt. Eine kaputte Antwort zeigt ein Test mit fehlenden oder
   falsch belegten echten Feldern.

   **Texte, die dein Programm ausgibt,** schreibt der Berater im Auftrag in
   „…“, etwa „Liga bereit.“. `plan` prüft, dass jeder solche Text im Code des
   Plans steht. Steht ein Wert darin, etwa eine Zahl oder ein Name, schreibt
   er dafür einen Platzhalter, in geschweiften oder spitzen Klammern:
   „Rang {i}. {name}: {punkte} Punkte“ oder „Rang <i>. <name>: <punkte>
   Punkte“. Der Platzhalter steht für den Wert, wie auch immer er im Code
   heißt; nur der Text drumherum muss Zeichen für Zeichen stimmen. Der Code
   `print(f"Rang {i}. {zeile[0]}: {zeile[1]} Punkte")` passt also.

   **Ein Beispiel ist kein fester Text.** Rechnet der Code einen Wert erst
   aus, etwa einen Preis als Text, steht dieser Text so in keinem Code: Die
   Funktion setzt ihn aus Zahl, Komma und Eurozeichen zusammen. Dann schreibt
   der Berater „etwa“ oder „z. B.“ direkt vor das „…“. Steht ein Text trotzdem
   in keinem Code, fragt das Kit einmal nach, und dann prüft ihn der Test:

   ```text
   - `src/logik/preis.php`: `preis_text(int $cent): string` gibt den Preis
     als Text aus, etwa „1.234,56 €“.
   ```

   Einen Text mit „etwa“ davor sucht `plan` nicht im Code; ob die Funktion
   ihn trifft, prüft der Abnahmetest. `plan` erkennt ein
   Beispiel auch daran, dass die Eingabe davorsteht: „123456 wird „1.234,56 €““
   oder „`preis_text(5)` gibt „0,05 €““. In jedem anderen Satz hielte es ohne
   „etwa“ an. Meint der Auftrag einen Text Zeichen für Zeichen, steht kein
   „etwa“ davor. In PHP
   zählt auch der Text einer Seite außerhalb von PHP, etwa
   `<h1>Einkaufsliste</h1>`, wie eine Zeichenkette.
2. **Plan und Aushärtung** (Berater beenden; meist fünf bis zwanzig Minuten,
   bei vielen Stufen länger), ein Befehl:

   ```bash
   env -u OPENROUTER_API_KEY ./architekt.sh plan plans/team-kaskade-1-THEMA/auftrag.md && env -u OPENROUTER_API_KEY ./architekt.sh aushaertung plans/team-kaskade-1-THEMA.md; echo "Exit $?"
   ```

   `env -u OPENROUTER_API_KEY` davor heißt: Der Lauf sieht einen Schlüssel für
   OpenRouter nicht, auch wenn du einen hast. So bleibt er sicher auf deinem
   Rechner und kostet nichts.

   Während des Laufs zeigt das Terminal jeden Schritt als Zeile mit Uhrzeit
   und Stufe (INFO, WARNING, ERROR), dazu alle 30 Sekunden ein Lebenszeichen
   des Modells. Die Aushärtung läuft nur nach einem grünen Plan und braucht
   meist unter einer Minute. `Exit 0` heißt: Plan, Tests und Sequenz sind
   geschrieben.

   **Danach liest der Berater gegen.** Sag ihm „Weiter mit K1, Exit 0.“ Er liest
   den Plan und die Sequenz gegen den Auftrag und committet sie. Ist der Plan
   schlecht, richte ihn **nicht** von Hand: lieber neu planen, und was das Kit
   falsch macht, meldest du mit `./kit-melden.sh`.
3. **Bau** (Berater beenden; meist zehn bis dreißig Minuten, bei vielen Stufen
   oder Funden länger), ein Befehl:

   ```bash
   env -u OPENROUTER_API_KEY bash plans/team-kaskade-1-THEMA/sequenz.sh; echo "Exit $?"
   ```

   Ralph baut die Stufen, Harry und Marv suchen Fehler, Frank behebt sie, Axel
   übernimmt, was Frank nicht schafft; nach dem Bau laufen alle Tests, zum
   Schluss kommt der Abschluss. Hält
   der Bau unterwegs an, fährt derselbe Befehl später ab der Stufe weiter, an
   der er stand. Strg+C hält ihn an; die Modelle der Werkbank räumt er danach
   noch weg.
4. **Abschluss samt Kosten:** Endet der Bau mit Exit 46, ist das der normale Gang: Der
   Abschluss hat Fragen an dich angelegt (`plans/kaskade-1-abschluss-fragen.md`);
   Funde, die an dich gehen, stehen im Beutebuch (`plans/beutebuch.md`, Status
   „an Mensch eskaliert“). Sag dem Berater „Weiter mit K1, Exit 46.“ Er
   beantwortet die Fragen mit Belegen
   (`python3 team/werkbank/werkbank.py fakten plans/team-kaskade-1-THEMA.md`),
   und du entscheidest. Ein Punkt des Auftrags ist belegt, wenn ein Test ihn
   prüft; die Belege nennen dafür je Stufe die Tests mit Namen, etwa
   `test_cmd_spieltag_ohne_datenbank` für „spieltag ohne Datenbank meldet wie
   stand“. Danach Berater beenden und:

   ```bash
   env -u OPENROUTER_API_KEY ./architekt.sh abschluss plans/team-kaskade-1-THEMA.md; echo "Exit $?"
   ```

   Das schreibt das Abschluss-Doc; Doc und Fragen committet der Berater.

   **Zuletzt werden die Kosten gebucht,** und der Ledger wird im selben Befehl
   committet. Die Zeile gibt dir der Berater, mit der Domäne aus `stand`, etwa:

   ```bash
   ./team-status.sh --rollen-abschluss 1 produkt && git add .budget-ledger && git commit -m "chore(budget): Kosten Kaskade 1 gebucht"; echo "Exit $?"
   ```

   Danach ist `git status` leer, und es folgt Schritt 5.
5. **Ausprobieren (Handabnahme):** Hat die Kaskade am Programm etwas
   geändert, bekommst du einen **Leitfaden**. Schritt für Schritt steht darin,
   was du tippst, in einem Kasten zum Kopieren, und was du dann sehen sollst.

   - **Wo er liegt:** immer in `notizen/leitfaden.md`, im Ordner des Projekts.
   - **Er geht von selbst auf,** in deinem Editor, sobald er fertig ist. In der
     Nachricht des Beraters steht sein Name ganz oben, zum Anklicken.
   - **Er ist zu, oder du findest ihn nicht?** Frag den Berater danach, oder hol
     ihn dir jederzeit selbst, in deinem Terminal:

     ```bash
     python3 team/werkbank/werkbank.py leitfaden
     ```

     Unter Windows steht vorn `python`. Er geht im Editor auf und steht auch im
     Terminal. Gibt es gerade nichts auszuprobieren, kommt der letzte.

   Schöner zu lesen ist er mit Strg+Umschalt+V. Bevor du ihn bekommst, prüft das
   Kit die Schritte. Willst du mehr ausprobieren, etwa andere Eingaben, sag es
   dem Berater: Er schreibt sie in den Leitfaden.

   Probier alles im Ordner des Projekts aus, in einem eigenen Terminal: Den
   Berater beendest du dafür nicht, dein Programm ist kein Lauf des Kits.
   Beendest du ihn doch, schaltet das Kit LM Studio ganz aus; braucht dein
   Programm LM Studio, fragt dich der Berater danach, ob es auch so gehen soll.
   Dann antworte ihm:

   - **A**: passt, alles wie beschrieben.
   - **B**: etwas stimmt nicht; schreib in einem Satz dazu, was. Ist es ein
     Fehler an einer Stelle, schlägt dir der Berater vor, dass Frank ihn gleich
     behebt, ohne Kaskade (Frank-Fix, unten). Sonst behebt ihn die nächste
     Kaskade, und dein Satz steht wörtlich in ihrem Auftrag.
   - **C**: jetzt nicht, später. Dann fragt er dich nach der nächsten Kaskade
     wieder, für beide zusammen.

   Er trägt deine Antwort in `plans/kaskade-1-handabnahme.md` ein, und das Kit
   committet sie; diese Datei ist seine, deine ist der Leitfaden. Erst danach
   beginnt die nächste Kaskade mit dem Auftrag. Das Programm startet er dafür
   nicht selbst: Sehen sollst du es.

   Ist dein Programm eine Seite im Browser (Sprache `js`), sieht sein erster
   Schritt so aus: `python3 -m http.server -d src 8000` im Ordner des Projekts. Der zweite
   ist die Adresse `http://localhost:8000/` für den Browser, und jeder weitere
   Schritt sagt in einem Satz, worauf du klickst und was du dann sehen sollst.

   Sind es Seiten in PHP (Sprache `php`), startet der erste Schritt den
   eingebauten Server von PHP: `php -S localhost:8000 -t src` im Ordner des Projekts. Die
   Daten liegen dann in deiner Datenbank aus Abschnitt 9 („Deine Datenbank zum
   Ausprobieren“); fehlt sie noch, legt dir der Berater davor den
   Befehl `python3 team/werkbank/werkbank.py datenbank` vor, den du einmal in
   deinem eigenen Terminal fährst. Er zeigt dir die eine Zeile, die du selbst
   als root tippst.

   Ist es eine App in Flutter (Sprache `flutter`), startet der erste Schritt sie mit
   `python3 team/werkbank/werkbank.py app` im Ordner des Projekts: auf dem Handy,
   wenn ein virtuelles läuft oder deins am Kabel hängt, sonst im Browser, so
   breit wie auf einem Handy. Das dauert rund eine halbe Minute. Jeder weitere Schritt sagt in einem Satz, was
   du in der App tust und was du dann sehen sollst. Speichert sie etwas, ist ein
   Schritt der Neustart: Strg+C, denselben Befehl noch einmal, und alles ist noch
   da. Nimm zum Starten immer diesen Befehl, nie `flutter run`: Damit fände die
   App im Browser nicht wieder, was du gespeichert hast. Kann das Programm nach
   der ersten Kaskade nur rechnen und hat noch keine Seite, gibt es nichts
   auszuprobieren; der Berater sagt es dir und schlägt vor, dass die nächste
   Kaskade die App startbar macht.

   **Wenn etwas selten kommt.** Manches zeigt sich nur in einem Zustand, der
   beim Benutzen selten oder erst spät kommt, etwa das Passen in einem
   Brettspiel: Es kommt nur in etwa einer von drei Partien vor, und meist erst
   kurz vor Schluss. Dann verspricht dir der Schritt nicht „ein paar Züge“,
   sondern sagt ehrlich, wie lange es dauert, etwa so:

   > 3. Spiel eine Partie bis zum Ende. Ein Passen kommt nicht in jeder Partie
   > und meist erst nach 50 bis 60 Zügen. Sieh: Muss ein Spieler passen, steht
   > oben „Weiß passt.“ oder „Schwarz passt.“

   Kommt der Zustand bei dir nicht, antwortest du **C** (später), nicht A:
   Gesehen hast du ihn dann ja nicht, und die nächste Handabnahme fragt wieder.
   Einen kürzeren Weg, etwa eine feste Folge von Zügen, nennt dir der Berater
   nur, wenn ein Test oder der Auftrag ihn belegt.

   Gibt es die Seite noch nicht, etwa nach einer Kaskade nur mit Logik (es
   fehlt `src/index.html`), zeigt der Server nur eine Liste der Dateien. Dann
   probierst du die Logik in Node aus: je Schritt ein Befehl im Ordner des
   Projekts, der ein Modul lädt und das Ergebnis zeigt, etwa:

   ```bash
   node -e 'import("./src/logik/rechnen.js").then(m => console.log(m.summe(2, 3)))'
   ```

   Du siehst dann `5`. Eine Fehlermeldung zeigt ein Befehl so:

   ```bash
   node -e 'import("./src/logik/rechnen.js").then(m => m.teile(1, 0)).catch(e => console.log(e.message))'
   ```

   Du siehst dann die Meldung, etwa `Division durch null`. Die Ausgabe darfst
   du dem Berater einfach einfügen (unten).

   **Einfügen statt A, B oder C.** Du darfst auch einfach einfügen, was du
   siehst. Der Berater vergleicht es mit dem, was du sehen sollst, und schreibt
   selbst A oder B in die Handabnahme. Zwei Wege:

   - **Text aus dem Terminal:** die Ausgabe markieren, mit Strg+Umschalt+C
     kopieren und im Eingabefeld von Cline mit Strg+V einfügen. Etwa nach den
     Schritten zu einem Spielbrett:

     ```text
     ........
     ...SW...
     ...WS...
     ........
     Ungültiger Spieler: X; Spieler sind S und W
     ```

     Der Berater antwortet dann etwa: „Deine Ergebnisse stimmen mit dem
     Erwarteten überein: Startposition und Meldung. Ich buche es als A.“
   - **Ein Bildschirmfoto**, etwa von der Seite im Browser: die Druck-Taste,
     einen Bereich wählen, Enter. GNOME legt das Bild in die Zwischenablage und
     im Ordner Screenshots unter deinen Bildern ab. Im Eingabefeld von Cline
     fügst du es mit Strg+V ein; über das Symbol „Add Files & Images“ geht es
     auch mit der Datei. Das Modell sieht das Bild und sagt dir, was es darauf
     erkennt; ist etwas nicht sicher zu erkennen, fragt es nach. Ein Bild des
     ganzen Bildschirms macht das Kit vorher so klein, dass es auf die Karte
     passt. Bei einem großen Foto, etwa vom Handy, kann es das nicht; dann
     bittet dich der Berater um ein Bildschirmfoto davon.

   In die Datei der Handabnahme schreibt der Berater den Buchstaben und was er
   in deinem Text oder Bild gesehen hat; das Bild selbst steht nicht darin.

### Das Diagramm deines Programms

Mit der Handabnahme schreibt der Berater
`plans/diagramm.md` neu und committet es mit ihr. Du öffnest es mit
`codium plans/diagramm.md` und drückst Strg+K V. Oben steht der Aufbau: je
Datei unter `src/` ihre Funktionen, wer wen aufruft, wo das Programm startet
und wo es nach außen geht (Datenbank, REST-Dienst, Dateien, Programme,
Terminal). Das gilt für jede Sprache des Kits: Python, Bash, JavaScript, PHP,
Dart mit Flutter und PowerShell. In einem Projekt in JavaScript siehst du dazu die Seite:
welches Modul sie startet, welchen Stil sie lädt und welche Funktionen etwas
auf ihr ändern. Etwa so, mit Pfeilen für „ruft auf“ und „lädt“:

```text
 Seite: src/index.html ──> Start: src/main.js ──> starte (src/spiel.js)
   │                                                 ├──> anfang (src/regeln.js)
   └──> Stil: src/style.css                          └──> zeichne (src/ansicht.js) ──> Seite
```

In Flutter steht statt der Seite der Bildschirm: `main` startet die App, und
jedes Widget zeichnet auf ihn. Darunter stehen die Kaskaden in einer Linie,
von oben nach unten: je Kasten fett der Titel,
darunter ganz, was sie zusagte, und kursiv die Dateien, die sie geändert hat.
Ein Kasten sieht etwa so aus:

```text
                  Kaskade 2 — ohne-lm-studio
 Das Programm läuft auch, wenn LM Studio ganz aus ist: start legt
 die Datenbank an, stand zeigt den Stand.
                     geändert: src/liga.py
```

Grün ist, was seit dem letzten Diagramm dazukam; unter „Neu seit dem letzten
Diagramm“ steht es noch einmal in ganzen Sätzen. Was Frank ohne Kaskade
repariert hat (Frank-Fix, unten), steht als Kasten mit runden Ecken zwischen
den Kaskaden, etwa „Frank-Fix HM-4“ mit dem Fehler darunter; nach jedem
Frank-Fix schreibt das Kit das Diagramm neu.

### Entwürfe für deine Website

Willst du eine neue Website oder ein anderes Aussehen, zeigt dir der Berater
drei Entwürfe, bevor er den Auftrag schreibt. Du wählst einen, und die Kaskade
baut danach. Gezeichnet wird auf deinem Rechner, nichts davon geht ins Netz.

1. Klär mit dem Berater, was auf der Seite stehen soll. Hast du Wünsche zum
   Aussehen, sag sie dazu, etwa „dunkel, mit viel Orange“. Ist die Seite zuerst
   fürs Handy gedacht, sag auch das: Dann zeichnet er sie so, wie sie dort
   aussieht, hoch und schmal.
2. Er lässt zeichnen. Nach rund drei Minuten gehen drei Bilder in deinem
   Browser auf: eins ruhig, eins wie von Hand, eins kräftig. Willst du nur eins
   oder mehr, sag es; bis zu sechs gehen auf einmal.
3. Sag ihm, was du davon hältst:
   - „Die 3.“ Dann nimmt er sie.
   - „Die 3, nur dunkel.“ Dann siehst du dieselbe Seite nach ein bis zwei Minuten
     noch einmal, mit dieser Änderung, und zum Vergleich die alte daneben. Genauso
     geht „Die 3 fürs Handy“ oder „Und wie sieht die am PC aus?“.
   - „Keiner gefällt mir, ich will mehr Farbe.“ Dann kommen drei andere
     Richtungen.
   - „Doch lieber die 2 von vorhin.“ Die früheren Runden bleiben liegen.
   - „Zeig mir den gewählten noch fürs Handy.“ Das geht auch am nächsten Tag in
     einem neuen Gespräch, solange die Kaskade noch nicht baut.
4. Das Hausmodell schreibt auf, wie dein Entwurf aussieht: Farben, Schrift,
   Anordnung. Der Berater hängt es an den Auftrag, und es geht weiter wie immer.
   Vergisst er es, holt das Kit es sich selbst.

Manche Wörter im Bild sind verschrieben. Das macht nichts: Aus dem Bild kommt
nur das Aussehen, die Texte stehen im Auftrag.

**Einmal einrichten.** Zeichnen kann das Hausmodell nicht, dafür gibt es ein
eigenes Modell. Es braucht Linux, eine Grafikkarte von NVIDIA mit 16 GB, 32 GB
Arbeitsspeicher und rund 27 GB Platz:

```bash
python3 team/werkbank/werkbank.py spezialist einrichten; echo "Exit $?"
```

Es sagt, was es lädt, und fragt vorher. Alles liegt danach in einem eigenen
Ordner, `~/ComfyUI`, und gilt für jedes deiner Projekte. ComfyUI ist das
Programm, das zeichnet. Löschst du den Ordner, ist alles wieder weg. Hast du
dort schon selbst ein ComfyUI, bleibt es, wie es ist; das Kit sagt dir dann,
wie du ihm einen anderen Ordner nennst.

**Selbst zeichnen.** Beende den Berater mit Strg+C, denn beide brauchen die
Grafikkarte. Dann:

```bash
python3 team/werkbank/werkbank.py spezialist comfyui; echo "Exit $?"
```

ComfyUI geht im Browser auf, mit dem Auftrag des Entwurfs, den du gewählt hast,
sonst mit dem des ersten. Mit einer Nummer dahinter, etwa `comfyui 2`, nimmst du
einen anderen, mit `comfyui 1/2` den zweiten der ersten Runde. Ändere im Feld
„Auftrag“, was du willst, und drück oben rechts auf „Run“; eine Notiz daneben
erklärt den Rest. Ende mit Strg+C im Terminal.
Gefällt dir ein Bild, starte den Berater wieder und sag ihm: „Nimm das letzte
Bild aus ComfyUI.“

**Eigene Modelle**, etwa Stable Diffusion, legst du nach
`~/ComfyUI/models/checkpoints/`. Das Kit fasst sie nicht an und zeichnet selbst
nur mit seinem. Fertige Abläufe dafür hat ComfyUI links unter „Templates“; die
meisten brauchen ein Modell, das du erst lädst. Die mit einer Krone rechnen bei
einem Dienst im Netz, und darum sind sie hier abgeschaltet.

**Ohne passende Grafikkarte** zeichnet das Kit nicht. Der Berater schlägt dir
dann zwei Richtungen in Worten vor.

### Wenn etwas wegfallen soll

Brauchst du einen Knopf, eine Seite oder einen ganzen Teil nicht mehr, sag es dem
Berater, etwa: „Den Umschalter für die Farben will ich nicht mehr.“ Wird dabei
eine ganze Datei überflüssig, löscht das Kit sie in der letzten Stufe selbst,
samt den Tests, die nur sie prüften; ein Modell läuft dafür nicht. Braucht ein
anderer Teil des Programms sie noch, bleibt sie liegen, und der Plan sagt es
unter „Annahmen“. Weg ist sie nie ganz: In Git steht sie weiter, und der Berater
kann sie zurückholen.

### Wenn Harry und Marv etwas melden

Du musst hier nichts lernen: Was dich braucht, legt dir der Berater als Frage vor.
Das hier erklärt, was dahintersteckt.

**Was schon gemeldet ist.** Harry und Marv sehen bei jedem Punkt die Funde,
die noch offen sind, und melden keinen davon ein zweites Mal. Steckt derselbe
Fehler an einer zweiten Stelle im Code, ist das ein eigener Fund, denn dort
braucht es einen eigenen Fix. Ein Beispiel: Rechnet das Programm die Länge
der Saison bei ungerader Mannschaftszahl an zwei Stellen falsch, sind das zwei
Funde, aber kein dritter, der dasselbe mit anderen Worten sagt. Kommt doch ein
Doppel durch, beweist das Kit es nach Franks Fix ohne Modell und setzt es auf
überholt.

**Ein Fund über etwas, das sich nicht geändert hat.** Harry und Marv sehen die
Änderungen der Kaskade als Diff. Über jedem Abschnitt steht, zu welcher
Funktion die geänderten Zeilen gehören, etwa „geändert: `_cmd_saison` (neu)“.
Sagt ein Fund, dass etwas bleiben soll, wie es war („die Fehlermeldungen
bleiben unverändert“), prüft das Kit seinen Test ohne Modell auch am Stand vor
der Kaskade. Scheitert er dort genauso wie jetzt, hat die Kaskade daran nichts
geändert, und der Test verlangt etwas, das nie galt. Dann behebt Frank nichts,
und der Fund wird eine Vermutung mit dem Grund „keine Regression dieser
Kaskade“. Ein Beispiel: Harry meldete einmal, eine Fehlermeldung von `spieltag`
sei neu, und sein Test verlangte stattdessen einen Absturz. Die Meldung gab es
aber schon vorher. Franks „Fix“ entfernte damals die richtige Fehlerbehandlung;
heute fragt dich der Berater im Abschluss danach, und du sagst „nicht weiter
verfolgen“.

**Ein Fund, den eine andere Stelle abfängt.** Harry und Marv prüfen eine Naht
nach der anderen und lesen dabei nur die Dateien dieser Naht. Melden sie etwas,
prüft das Kit es erst gegen: Es zeigt dem Modell, wer diese Dateien
benutzt, was in deinem Auftrag dazu steht und was die Tests dazu verlangen, und
fragt, ob ein Mensch den Fehler am Programm überhaupt merkt. Ein Beispiel:
Harry meldet, die Prüfung des Formulars lasse einen Betrag von 0 durch. Das
stimmt, aber die Seite ruft gleich danach eine zweite Funktion auf, die ihn
ablehnt, so wie es im Auftrag steht. Im Terminal steht dann:

```text
Punkt 6: geprüft, ohne Befund; „Betrag 0 wird nicht abgelehnt“ gilt nicht: Die Seite fängt den Fall ab und zeigt …
```

Du musst dazu nichts tun; wer nachlesen will, findet die Meldung unter
`notizen/harry/gilt-nicht/`. Merkt es ein Mensch doch, wird daraus ein Fund, und
im Beutebuch steht hinter „am Programm:“, was er sieht. Ist die Antwort des
Modells nicht eindeutig, gilt der Fund, und wie immer entscheidet der Test.

**Vermutungen von Harry und Marv.** Nicht jeder Verdacht wird ein Fund: Belegt
ihn kein roter Test, bleibt er eine Vermutung (unter `notizen/harry/` oder
`notizen/marv/`), und der Berater fragt dich im Abschluss danach. Lief ihr
Test gar nicht erst, ist die Vermutung ungeprüft, nicht widerlegt. Dann
probiert der Berater ihre Schritte selbst aus, wenn sie nichts verändern, und
sagt dir, was er sieht. Ein Beispiel:

> Vermutung von Harry: Die Hilfe nennt den alten Ort der Datenbank.
> Ausprobiert: `python3 src/liga.py stand --help` zeigt „Vorgabe: liga.db im
> Projektordner“, gilt aber `data/liga.db`.
> **A** — Frank behebt es gleich, ohne Kaskade (Empfehlung); **B** — nicht weiter verfolgen.

Zeigt sich der Fehler nicht, sagt er es dir in einem Satz und vermerkt es;
fragen muss er dich dafür nicht, und das Kit nennt die Vermutung danach nicht
mehr. Dasselbe gilt, wenn ihr Test lief und grün blieb: Dann spricht er gegen
die Vermutung.
Zwischen zwei Kaskaden zeigt dir der Berater auch Vermutungen aus früheren
Kaskaden, die noch keiner geprüft hat, eine nach der anderen. Sagst du „nicht
weiter verfolgen“, merkt sich das Kit das und fragt nicht wieder. Auch einen
Fund, der inzwischen behoben oder überholt ist, legt er dir nicht noch einmal
vor, selbst wenn er im letzten Abschluss noch als offen stand.

### Ein Frank-Fix: einen Fehler beheben, ohne Kaskade

Frank kann einen
Fehler beheben, ohne dass dafür eine ganze Kaskade läuft. Das geht, wenn du
einen Fehler meldest, in der Handabnahme mit B oder einfach zwischen zwei
Kaskaden, oder wenn eine Vermutung beim Ausprobieren ihren Fehler zeigt. Steht
die Handabnahme noch aus, kommt der Fix vor ihr: Du probierst das Programm dann
gleich ohne den Fehler aus.
Der Berater probiert den Fehler zuerst selbst aus, eine Seite in PHP mit dem
Befehl `seite` aus Abschnitt 9, nie an deiner Datenbank, und fragt dich dann:

> Die Hilfe nennt noch den alten Ort der Datenbank.
> **A** — Frank behebt es gleich (Frank-Fix); **B** — die nächste Kaskade behebt
> es; **C** — nicht weiter verfolgen.

Das fragt er auch, wenn du gleich dazuschreibst, wie es sein soll. Schlägt er dir
stattdessen eine Kaskade vor, genügt ein Satz: „Bitte als Frank-Fix.“

Soll danach eine Meldung dastehen, schlägt er dir ihren Text gleich mit vor,
etwa „Der Betrag ist zu groß.“ Gefällt er dir nicht, schreibst du deinen
eigenen dazu: „A, aber schreib: Bitte höchstens 20 Millionen.“ Aus dem genauen
Text macht das Modell den Test; mit „eine Meldung“ allein kann es das nicht.

Auf A schreibt er den Fehler in `plans/frankfix.md`, committet ihn und fragt
dich:

> **Soll ich den Frank-Fix selbst im Terminal fahren?**
> - **A** — ja, fahr den Frank-Fix; ich halte nur an, wenn ich dich brauche, und sage dir danach je Fehler, was herauskam.
> - **B** — ja, aber nur diesen Lauf; danach sage ich dir, wie er endete, und frage dich vor dem nächsten wieder.
> - **C** — nein, du fährst ihn selbst.

Dann schreibt das
Modell erst einen Test, der den Fehler zeigt; ist der Test ohne Fix nicht rot,
war es kein Fehler, und es kommt nichts ins Beutebuch. Kommt gar kein Test
zustande, heißt das nicht, dass der Fehler weg ist: Der Berater sagt es dir,
beschreibt ihn genauer und versucht es noch einmal. Sonst behebt Frank den
Fehler, trägt ihn im CHANGELOG ein und setzt ihn im Beutebuch auf erledigt;
schafft er es nicht, versucht es Axel. Je Fehler dauert das etwa fünf bis
zwanzig Minuten.

**Sieht das Kit den Fehler selbst, ist der Test schon da** (`BL-780`, Welle
S123). Sagst du „Am PC fehlt oben das Menü.“, sieht der Berater mit
`absturzprobe` nach (Abschnitt 9). In `plans/frankfix.md` steht dann statt einer
Beschreibung nur eine Zeile, und kein Modell muss einen Test schreiben:

```text
Gemeldet: Am PC fehlt oben das Menü.
Probe: index.html: Auf dem Tablet und am PC sind „Brote“ und „Kontakt“ nicht zu erreichen
```

Am Ende sagt dir der Berater in einem Satz, was herauskam, etwa:

> Fehler 1 (Die Hilfe nennt den alten Ort der Datenbank): HM-4, erledigt, Fix
> in Commit 3f2a9c1.

Dazu nennt er dir den Befehl und die Adresse deiner letzten Handabnahme, damit du
es dir ansehen kannst (`BL-784`, Welle S124). Ist die Seite noch offen, lädst du
sie nur neu.

In PHP ruft das Kit nach dem Fix jede Seite selbst auf, in JavaScript bedient es
jede Seite und sieht sie sich in Firefox an, in Flutter bedient es die ganze App
(Absturzprobe, Seitenprobe und App-Probe, Abschnitt 9); was dann noch nicht stimmt, behebt Frank gleich mit, und auch das
sagt dir der Berater. Danach zeigt er dir das Diagramm; der Frank-Fix steht dort
als eigener Kasten. Mehrere Fehler auf einmal gehen auch: Der Berater schreibt
sie alle in die Datei, und Frank arbeitet sie nacheinander ab. Für neues
Verhalten an mehreren Stellen ist ein Frank-Fix zu klein; dafür schlägt der
Berater eine Kaskade vor.

**Wenn ein Test schon rot ist, bevor gebaut wird.** Das kommt vor, wenn du dein
Programm von Hand änderst, ein Paket neu ist oder ein Test am Datum hängt. Das
Kit baut dann nicht weiter, denn es kann nicht wissen, was gelten soll: dein
Programm von heute oder der Test von gestern. Der Berater fragt dich, zum
Beispiel so:

> Deine Liste zeigt seit deiner Änderung „1: Anna“, der Test
> `tests/test_k1_stufe2.py` verlangt noch „1. Anna“. Was soll gelten?
> **A** (empfohlen) — es bleibt wie heute, und das Kit passt den Test an;
> **B** — es wird wieder wie vorher, und Frank ändert das Programm.

Auf A schreibt das Modell nur die roten Tests um, dein Programm rührt es nicht
an, und das Kit prüft, dass sie so streng bleiben wie vorher. Auf B bringt Frank
das Programm zurück, bis der Test besteht. Danach geht es mit der Kaskade
weiter. Empfohlen ist, was zu deiner letzten Änderung passt: Warst du zuletzt am
Programm, bleibt dein Stand; war es das Kit, ist eher etwas kaputt. Schafft
Frank es nicht, fragt dich der Berater, ob der Test wegfallen soll.

**Wenn ein alter Test den Fehler festschreibt.** Manchmal scheitert Frank
nicht am Fehler selbst, sondern an einem alten Test: Ein Test aus einer
früheren Kaskade verlangt genau das Falsche, etwa eine Antwort des Dienstes in
einer Form, die es gar nicht gibt. Dann ermittelt Axel, nennt den Test als
Ursache, und der Fehler landet bei dir („an Mensch eskaliert“). Früher musste
dafür eine ganze Kaskade laufen. Jetzt fragt dich der Berater, etwa so:

> Axel sagt: Der Test `tests/test_k4_stufe1.py` aus Kaskade 4 prüft die
> falsche Form der Antwort; die echte Antwort hat kein Feld `standingGroups`.
> **A** (empfohlen) — Frank passt den Test beim Fix mit an; **B** — eine
> Kaskade behebt es.

Auf A schreibt der Berater zwei Zeilen in `plans/frankfix.md`, committet sie
und fährt den Frank-Fix noch einmal, wie oben:

```text
Fund: HM-10
Geänderte Datei: tests/test_k4_stufe1.py
```

Frank ändert dann den Code und den Test in einem Zug, und das Kit passt dabei
auf: Im Test ändert Frank nur die Fälle, die sein Fix rot macht. Jeder Fall
behält seinen Namen und jede Prüfung, und eine Attrappe bekommt keine Felder,
die der echte Dienst nicht schickt. Nennt Axel danach noch einen zweiten
Test, fragt dich der Berater noch einmal, für diesen Test. Ohne dein A ändert
ein Frank-Fix keinen Test, und auch dann nur einen, den Axel als Ursache
nennt. Einen Test, der einen Text aus deinem Auftrag prüft, ändert er nie
(nächster Absatz).

**Wenn ein Fund deinem Auftrag widerspricht.** Auch Harry und Marv irren
sich. Dann liegt nicht das Programm falsch, sondern der Fund: Er verlangt
etwas, das du anders festgelegt hast. Ein Beispiel: In deinem Auftrag steht,
dass die Prüfung der Menge bei 0 die Meldung „Null Stück kauft niemand“
zeigt. Marv meldet, schon das Lesen der Zahl müsse die 0 ablehnen, mit einer
anderen Meldung. Baut Frank das ein, wird der Test rot, der deine Meldung
prüft. Das Kit nimmt den Fix zurück und erkennt am Text in „…“, dass dieser
Test deinen Auftrag prüft. Der Berater fragt dich dann etwa so:

> HM-2 ist ein Fehlalarm: Bei 0 zeigt dein Programm „Null Stück kauft
> niemand“, genau wie in deinem Auftrag. **A** (empfohlen) — nicht weiter
> verfolgen; **B** — das Programm soll es künftig anders machen, dann wird
> daraus die nächste Kaskade.

Auf A legt er den Fund mit einem Befehl ab, den er selbst fährt
(`python3 team/werkbank/werkbank.py frankfix --verwerfen HM-2`). An deinem
Programm und seinen Tests ändert sich nichts.

**Wenn der Test des Funds selbst nicht stimmt.** Kann der Test eines Funds
den Fehler gar nicht zeigen, nennt Axel diesen Test selbst als Ursache. Den
passt kein Frank-Fix an. Das Kit prüft dann ohne Modell, ob ein anderer Fix
den Fehler schon behoben hat: Es lässt den Test an jedem Stand seit dem Fund
laufen. Ist er beim Fund rot und seit einem Fix grün, fragt dich der Berater
etwa so:

> HM-3 ist schon behoben: Der Test ist rot beim Auftrag und grün seit dem Fix
> zu HM-2. **A** (empfohlen) — HM-3 auf „überholt (Doppel von HM-2)“ setzen;
> **B** — so lassen.

Auf A legt das Kit den Fund ab, nimmt seinen Test als Regressionstest dazu
und streicht ihn aus dem Frank-Fix. Ist er nicht behoben, probiert der
Berater den Fehler selbst aus und schlägt dir je nachdem vor, den Fund
abzulegen oder Frank mit einem neuen Test darauf anzusetzen.

Die nächste Kaskade heißt `team-kaskade-2-…`; Ideen für später sammelt der
Berater als Skizzen in `plans/roadmap-skizzen.md`.

## 7. Tipps zur Laufzeit

**Wo du stehst, ohne Modell.** Das geht jederzeit, auch ohne Berater:

```bash
python3 team/werkbank/werkbank.py stand
```

Es zeigt die Kaskade, was schon gebaut ist, offene Funde und den nächsten
Schritt. Kam nach dem letzten Halt ein Update des Kits, sagt es das auch: Dann
fährt der Berater den Lauf neu und fragt dich vorher wie immer; beenden musst
du ihn dafür nicht. Die Ursache sucht er erst, wenn es wieder hält.

**Eine neue Sprache erst proben.** Bevor das Kit eine neue Sprache lernt,
zeigt eine Probe, ob das lokale Modell sie trägt: zehn oder mehr typische
Aufgaben, je mit einem Test, über die Werkbank. Für HTML, CSS und JS (Node.js muss da sein):

```bash
python3 team/werkbank/werkbank.py probe js; echo "Exit $?"
```

Für PHP müssen PHP 8.4, sein Treiber für MariaDB und MariaDB da sein; die eine
Zeile zum Installieren steht in Abschnitt 9, „Ein Projekt in PHP mit MariaDB“.
Dann:

```bash
python3 team/werkbank/werkbank.py probe php; echo "Exit $?"
```

Das sind dreizehn Aufgaben: zehn ohne Datenbank (Rechnen, Texte mit Umlauten,
eine Klasse, ein Enum, JSON, sicheres HTML, ein Formular, ein kleiner
JSON-Dienst, ein Test und eine Fehlersuche) und drei mit MariaDB. Das Modell
aus Abschnitt 0 löste alle, von den ersten zehn acht im ersten Versuch. Jede
Aufgabe bekommt bis zu drei Versuche; ist ihr Test rot, sieht das Modell im
nächsten Versuch, woran. Am Ende steht je Aufgabe eine Zeile, etwa
„01-gitter: gelöst nach 1 Versuch(en), 48 s“, und der Bericht liegt unter
`notizen/probe/`. Exit 0 heißt: alle gelöst. Die Probe braucht die Grafikkarte
wie jeder Lauf; eine einzelne Aufgabe geht mit `--aufgabe gitter`.

Für Flutter muss Flutter selbst da sein (Abschnitt 9, „Ein Projekt in
Flutter“). Dann:

```bash
python3 team/werkbank/werkbank.py probe flutter; echo "Exit $?"
```

Das sind vierzehn Aufgaben: zehn in reinem Dart (Rechnen, Texte, eine Klasse,
JSON, Speichern, Filtern, nacheinander Laden, ein Test, eine Fehlersuche) und
vier mit der Oberfläche einer App (Liste, Formular, Seite, Laden). Mit dem
Modell aus Abschnitt 0 löste sie die zehn in Dart alle und von den vier mit
Oberfläche drei; am Formular scheiterte es dreimal. Mit den Karten, die es in
deinem Projekt beim Planen nachschlägt (`werkbank.py wissen flutter`), löste es
alle vier, das Formular im ersten Versuch. Die Probe selbst läuft ohne Karten.
Bleibt bei dir nur `12-eingabe` ungelöst, trägt dein Modell Flutter also auch.

Für PowerShell muss PowerShell 7 (`pwsh`) da sein. Dann:

```powershell
python team/werkbank/werkbank.py probe pwsh; "Exit $LASTEXITCODE"
```

Das sind zwölf Aufgaben, vier davon aus der booleschen Algebra (eine
Wahrheitstabelle, ein Ausdruck mit Klammern, ein Lösungsweg, Übungsaufgaben).
Mit dem Modell aus Abschnitt 0 löste sie zehn, acht im ersten Versuch. Woran die
zwei anderen scheiterten, findet in deinem Projekt der Prüfer des Kits
(Abschnitt 9, „Ein Projekt in PowerShell“).

**Eine neue Aufgabe statt einer langen.** Beginne in Cline für jeden neuen
Schritt eine neue Aufgabe, etwa nach jedem Lauf. Der Verlauf bleibt kurz, die
Antworten kommen schneller, und der Berater holt sich den Stand am Anfang
selbst. Mit `/newtask` nimmt Cline eine Zusammenfassung in die neue Aufgabe mit.

**Wenn Cline zusammenfasst.** Das Fenster des Beraters hat 72K Token; ab rund
57K fasst Cline den Verlauf zusammen, im Chat steht dann „Context compacted“.
Danach fehlen Einzelheiten. Der Berater holt sich den Stand sofort neu; tut er
es nicht, schreib: „Lies den Stand.“ Was wichtig ist, gehört in eine Datei:
Nur die übersteht das Zusammenfassen.

**Der Berater dreht sich im Kreis.** Cline merkt das selbst: Nach drei gleichen
Aufrufen hintereinander mahnt es das Modell, nach fünf gleichen oder sechs
Fehlern hintereinander hält es an („Cline ran into … errors in a row“). Dann:

- Sag in einem Satz, was er anders machen soll, oder beginne eine neue Aufgabe.
- Fing der Kreis kurz nach einem „Context compacted“ an, war das Fenster zu
  klein. Dann hilft der Wechsel zu OpenRouter (nächster Tipp).
- Dreht er sich auch in einer frischen Aufgabe, schafft das Modell die Aufgabe
  nicht. Ein größeres Fenster hilft dann wenig; schneide die Aufgabe kleiner.

**„Der Berater verrennt sich beim Denken.“** Das steht als WARNING im Terminal
des Beraters, und du musst nichts tun: Das Modell dachte weit länger nach als
für jede gute Antwort. Das Kit bricht das nach gut zwei Minuten ab und fragt
gleich noch einmal, mit weniger Denken. Nur wenn du selbst die Denkstufe `high`
gewählt hast, lässt es ihn denken. Steht da „hat zu Ende gedacht und nichts
gesagt“, war seine Antwort leer; auch dann fragt das Kit von selbst noch einmal.

**Cline meldet „cut off“.** Cline gibt dem Modell für jede Antwort nur so viel
Platz, wie im Fenster noch frei ist, höchstens 32K Token; mit vollem Verlauf
sind es rund 20K, kurz vor dem Zusammenfassen rund 11K. Reicht das nicht, ist
die Antwort leer, und Cline meldet „Your previous response was cut off because
it reached the model's output-token limit“. Das steht dann als WARNING im
Terminal des Beraters, und Cline fragt neu, mit Denkstufe low. Hält es wieder
an, warte nicht auf den nächsten Versuch:

- Schreib `/compact`: Cline fasst den Verlauf jetzt zusammen, und das Modell
  hat wieder Platz.
- Oder beginne mit `/newtask` eine neue Aufgabe.
- Kommt die Meldung in einer frischen Aufgabe wieder, ist der Schritt zu groß:
  Schneide ihn kleiner, oder wechsle zu OpenRouter (nächster Tipp).

**Was das Terminal des Beraters zeigt.** Je Antwort eine Zeile `INFO`: Dauer,
Token, davon Denken, Denkstufe. Der Vermittler setzt `medium`, wenn Cline keine
schickt. Eine andere wählst du vor dem Start, etwa für einen Vergleich:

```bash
WERKBANK_BERATER_DENKSTUFE=low python3 team/werkbank/werkbank.py consultant
```

Erlaubt sind `low`, `medium`, `high` und `aus`. Eine `WARNING` kommt bei einer
leeren Antwort und wenn der Berater in den Produktivcode, die Tests, `team/`,
`TEAM.md` oder den Notizordner schreibt; dann bekommt er mit der nächsten
Anfrage einen Hinweis. Schau in Cline nach, was er geändert hat. Steht da
„Kurze Fassung (TL;DR) … angehängt“, hatte er sie vergessen, und das Kit hat
sie nachgeholt.

**Den Berater mitten in einer Aufgabe zu OpenRouter wechseln.** Nur wenn du es
willst, von selbst wechselt nichts. Über OpenRouter läuft dasselbe Modell
(`qwen/qwen3.8-27b`, so steht es in `werkbank.toml` unter `[openrouter]`), aber
mit einem Fenster bis 1M. Das kostet Geld: Du brauchst einen Schlüssel in
`OPENROUTER_API_KEY`, und jede Anfrage schickt den ganzen Verlauf mit.

1. Im Terminal des Beraters **Strg+C**.
2. Den Berater über OpenRouter starten:

   ```bash
   python3 team/werkbank/werkbank.py consultant --entfernt
   ```

   Eine Warnung zur Context Window Size beim Start ist hier in Ordnung.
3. In Cline für Act und Plan die Context Window Size auf `1000000` stellen,
   nicht `1048576`: Über 262K bietet unter dem Filter des Kits (nur Anbieter,
   die nichts speichern) ein einziger Anbieter das Modell an, und der nimmt
   höchstens 1 000 000 (Stand 2026-12-12).
4. In Cline „weiter“ schreiben. Die Aufgabe läuft mit dem ganzen Verlauf
   weiter.

Zurück: Strg+C (der Berater nennt dann, was OpenRouter gekostet hat), den
Berater wie in Abschnitt 5 starten und die Context Window Size wieder auf
`73728` stellen.

**Welches Modell läuft gerade?** Frag den Berater, oder sieh selbst nach:

```bash
python3 team/werkbank/werkbank.py einstellen
```

Oben steht, was die Werkbank auf diesem Rechner nimmt: Hoster, Adresse, Modell
und Turbo samt Fenster, und ob ein Schlüssel gesetzt ist (den Schlüssel selbst
zeigt sie nie). Darunter steht, was in LM Studio gerade wirklich geladen ist,
etwa:

```text
In LM Studio geladen: Qwen3.8 27B Gsq Rco 44k Turbo Text (lokal/qwen3.8-27b-gsq-rco-44k-turbo): 45.056 Token Fenster, bis zu 3 Anfragen zugleich, ohne den Teil für Bilder
```

Dieselbe Zeile steht am Anfang jedes Laufs. Ist das Fenster größer, als die
Werkbank verlangt, nutzt sie es ganz.

**Damit die Karte nicht wartet.** Drei Dinge macht die Werkbank dafür von
selbst; du musst nichts einstellen:

- Sie lädt ihr Modell ohne den Teil, mit dem es Bilder sieht. Der belegt 0,9 GB
  auf der Karte, und Text schreibt das Modell ohne ihn fast doppelt so schnell
  (gemessen auf einer RTX 5080: 111 statt 58 Token je Sekunde). Fügst du in
  Cline ein Bild ein, lädt sie den Teil dazu: Dann dauert es ein paar Sekunden
  länger, und dieses Gespräch läuft langsamer. Eine neue Aufgabe in Cline ist
  wieder schnell.
- `plan`, Harry und Marv stellen bis zu drei Fragen zugleich. Solche Zeilen
  beginnen im Terminal mit „im Voraus:“. Was herauskommt, ist dasselbe, nur
  früher.
- Passt das auf deine Karte nicht, nimmt sie weniger und merkt es sich für
  einen Tag.

In LM Studio siehst du dafür einen Eintrag, der auf `-text` endet. Er ist
dieselbe Datei unter einem zweiten Namen und braucht keinen Platz. Löschst du
das Modell einmal ganz, lösch auch ihn, sonst bleibt der Platz belegt. Willst
du nur eine Frage nach der anderen, setz `WERKBANK_ZUGLEICH=1` vor den Befehl.

**Ein anderes Modell.** Lade es in LM Studio so, wie du es haben willst; je
größer das Fenster (dort „Context Length“), desto besser, ab 45 000 Token
arbeitet die Werkbank gut. Vorher beendest du den Berater mit Strg+C, denn er
hält die Karte. Dann übernimmst du es:

```bash
python3 team/werkbank/werkbank.py einstellen --laufendes
```

Oder du nennst nur den Namen, wie LM Studio ihn zeigt. Dann probiert die
Werkbank selbst, wie groß das Fenster auf deiner Karte sein kann; das dauert
rund eine Minute:

```bash
python3 team/werkbank/werkbank.py einstellen modell=NAME
```

Ein Fenster von Hand setzt du mit `fenster=65536` dahinter. Ohne eigenen Turbo
nimmt die Werkbank auch für den Turbo dieses Modell. Mit `name=` (ohne Wert)
gilt wieder die Vorgabe, mit `--vorgabe` alles. Das gilt für jedes Projekt auf
diesem Rechner. Weicht Cline danach ab, sagt `einstellen` es in einer Zeile:
Trag Model ID und Context Window Size dort so ein. Hast du beides in Cline
schon geändert, übernimmt `einstellen --aus-cline` es von dort, nur auf diesen
Befehl.

**Ein anderer Server.** Hält etwa vLLM das Modell bereit, lädt die Werkbank
nichts selbst: `einstellen hoster=vllm adresse=http://127.0.0.1:8000`. Einen
Schlüssel tippst du nie in den Befehl: `werkbank.py einstellen schluessel`
fragt ihn ab. OpenRouter bleibt, wie es ist.

**Lebenszeichen seltener.** Während eines Laufs meldet sich das Modell alle 30
Sekunden. `WERKBANK_PULS_S` vor dem Befehl ändert das, `0` schaltet die
Lebenszeichen ab; die Zeilen je Schritt bleiben:

```bash
env -u OPENROUTER_API_KEY WERKBANK_PULS_S=120 ./architekt.sh plan plans/team-kaskade-1-THEMA/auftrag.md; echo "Exit $?"
```

**Ein Lauf endet nicht mit Exit 0.** Die letzten Zeilen mit `ERROR` sagen, wo
es hing; jeder Schritt steht auch in `notizen/protokoll.jsonl`. Starte den
Berater und bitte ihn: „Lies das Protokoll und erklär mir den letzten Fehler.“
Was eine Exit-Zahl bedeutet, steht in `TEAM.md`.

**Das Modell bleibt auf der Karte.** Nach Strg+C entlädt die Werkbank das
Modell sofort; hat sie LM Studio selbst gestartet, stoppt sie auch den
Server. Ein Programm, das LM Studio braucht, findet dann keinen. Nach 30
Minuten ohne Anfrage beendet sich der Berater selbst, genauso; deine nächste
Nachricht in Cline startet ihn wieder. Ist ein Terminal abgestürzt oder
einfach geschlossen worden, kann das Modell geladen bleiben. `lms ps` zeigt,
was geladen ist; `lms unload --all` gibt die Karte frei,
`python3 team/werkbank/werkbank.py entladen` nur, was das Kit geladen hat.
Sonst entlädt LM Studio es nach 15 Minuten ohne Anfrage selbst.

**Während eines Laufs nicht abmelden.** Unter GNOME öffnet Strg+Alt+Entf das
Abmelden: Nach 60 Sekunden meldet es dich ab und beendet jeden Lauf. Dann auf
„Abbrechen“ klicken.

### Alle Befehle der Werkbank

Jeder beginnt mit `python3 team/werkbank/werkbank.py`, im Ordner des Projekts.
Die mit **M** brauchen das Modell, also vorher den Berater beenden.

| Befehl | Was er tut | Mehr |
|---|---|---|
| `stand` | sagt, wo die Kaskade steht und was als Nächstes kommt | Auf einen Blick |
| `consultant` | startet den Berater für Cline | Abschnitt 5 |
| `einstellen` | zeigt und ändert Modell, Fenster und Server | oben |
| `strom` | zeigt, was der Strom gekostet hat | unten |
| `entladen` | nimmt die Modelle, die das Kit geladen hat, von der Karte | oben |
| `diagramm` | schreibt `plans/diagramm.md` neu | Abschnitt 6 |
| `legacy` | zeigt, was in deinem alten Projekt ist; `legacy holen <Ordner>` holt es her | Abschnitt 5 |
| `verwerfen <auftrag>` | nimmt einen Auftrag oder Plan zurück, solange keine Stufe gebaut ist | Abschnitt 8 |
| `frankfix` (**M**) | behebt die Fehler aus `plans/frankfix.md`, ohne Kaskade | Abschnitt 6 |
| `wissen js` | zeigt die Karten einer Sprache; `wissen deutsch`, wie das Team Texte schreibt; `wissen web`, was der Browser schon kann | Abschnitt 9 |
| `probe js` (**M**) | prüft, ob dein Modell eine Sprache trägt | oben |
| `spezialist` | Website: zeigt, wie Entwürfe entstehen; `spezialist einrichten` lädt das Zeichenmodell, `spezialist comfyui` öffnet es für dich | Abschnitt 6 |
| `openrouter` | prüft Schlüssel, Limit und Rest bei OpenRouter | oben |
| `ordnen --pruefen` | JavaScript: zeigt, wie es `src/` in Ordner sortiert | Abschnitt 9 |
| `datenbank` | PHP: deine Datenbank zum Ausprobieren | Abschnitt 9 |
| `seite /neu.php betrag=5` | PHP: ruft eine Seite auf wie du im Browser, nie an deinen Daten | Abschnitt 9 |
| `absturzprobe` | JavaScript, PHP und Flutter: bedient alles einmal und nennt jeden Fehler dabei | Abschnitt 9 |
| `app`, `android`, `handy` | Flutter: startet die App, richtet das virtuelle Handy ein, zeigt, was dort los ist | Abschnitt 9 |

Die übrigen rufst du nie selbst: `plan`, `aushaertung`, `bau`, `harry`, `marv`,
`frank`, `axel`, `abschluss` und `suite` fahren `./architekt.sh` und die Sequenz;
`fakten`, `handabnahme`, `suche`, `doku`, `doppel` und `fahren` nimmt der Berater.
`notiz`, `interview`, `ausschau`, `textmass`, `durchsicht`, `benchmark` und
`stresstest` gehören nicht zu einer Kaskade; die Hilfe erklärt sie
(`python3 team/werkbank/werkbank.py --hilfe`).

### Was der Strom kostet

Das lokale Modell kostet kein Geld je Anfrage, aber Strom. Das Kit zählt ihn
selbst, für den ganzen Rechner und nicht nur für die Grafikkarte. Einschalten musst du dafür nichts.

**So siehst du es.** Frag den Berater in Cline: „Was hat das an Strom gekostet?“
Er zeigt dir die Aufstellung. Oder du fährst sie selbst, jederzeit, auch
während ein Lauf arbeitet:

```bash
python3 team/werkbank/werkbank.py strom
```

Dann steht da zum Beispiel:

```text
Strom dieses Projekts, der ganze Rechner; 1 kWh kostet 35 Cent.

                  Zeit       Strom      Kosten
Kaskade 1       27 min    0,16 kWh    5,5 Cent
Kaskade 2       31 min    0,18 kWh    6,3 Cent
Gespräche       10 min   0,068 kWh    2,4 Cent
Zusammen    1 h 08 min    0,41 kWh   14,2 Cent

Wofür: Planen 6,6 Cent, Prüfen 3,1 Cent, Gespräche 2,4 Cent, Tests schreiben 1,8 Cent, …
Woher: Grafikkarte 9,4 Cent (gemessen), Prozessor 1,9 Cent (gemessen), der Rest 2,9 Cent (gerechnet: 40 Watt für
Mainboard, Speicher und Lüfter, dazu 10 % Verlust im Netzteil).
Nicht dabei: der Bildschirm, das Einrichten und die Updates des Kits, und die Zeit, in der der Rechner auf dich wartet;
dann braucht er grob 0,1 kWh je Stunde, das sind rund 3,5 Cent.
```

So liest du sie:

- **Zeit** ist die Zeit, in der das Kit gearbeitet hat: das Modell, die Tests
  und die Probe deiner App. Die Zeit, in der es auf dich wartet, zählt nicht.
- **Strom** ist, was der ganze Rechner in dieser Zeit aus der Steckdose zog.
- **Kosten** ist Strom mal Preis: 0,18 kWh mal 35 Cent sind 6,3 Cent.
- **Gespräche** ist alles, was du mit dem Berater in Cline schreibst.
- **Altes Projekt** steht nur da, wenn du eins mitgenommen hast (Abschnitt 5):
  was der Berater brauchte, um es zu holen und darin zu lesen (`BL-790`, Welle
  S125). Was davor lief, steckt in den Gesprächen; dann sagt es ein Satz
  darunter.
- **Nicht dabei** ist, was kein Befehl der Werkbank tut. Ein Update des Kits
  fährt seine Tests, rund drei Minuten; auf der Maschine des Owners sind das
  0,2 Cent.
- **Woher** sagt dir, wer den Strom brauchte. Die Grafikkarte zählt ihn selbst.
  Der Prozessor sagt ihn auch, wenn er es ohne root darf (die meisten von AMD
  mit eingebauter Grafik); sonst rechnet das Kit ihn aus seiner Auslastung, und
  dann steht das da. Für den Rest gibt es keinen Zähler, darum ist er gerechnet.

**Genauer mit einem Messgerät.** Hast du eins für die Steckdose, etwa aus dem
Baumarkt, dann rechnet das Kit den Rest für genau deinen Rechner. Steck den
Rechner hinein, lass nichts laufen, lies die Watt ab und sag dem Berater: „Mein
Messgerät zeigt 85 Watt.“ Oder von Hand, es dauert höchstens eine halbe Minute:

```bash
python3 team/werkbank/werkbank.py strom steckdose 85
```

Das gilt für diesen Rechner, in jedem Projekt, und zählt auch für alles, was
schon gelaufen ist. Ohne Messgerät brauchst du nichts zu tun.

**Dein Preis.** Vorgegeben sind 35 Cent je kWh. Was du wirklich zahlst, steht
auf deiner Stromrechnung („Arbeitspreis“). Sag dem Berater: „Mein Strom kostet
31 Cent.“ Oder von Hand:

```bash
python3 team/werkbank/werkbank.py strom 31
```

Der Preis gilt für dieses Projekt und steht in `werkbank.toml` unter
`[benchmark]` als `strompreis = 0.31` (in Euro). Gemessen wird immer in kWh;
änderst du den Preis, rechnet das Kit auch die alten Läufe neu aus.

**Wo du es noch siehst.** Ist eine Kaskade fertig, sagt dir der Berater in
einem Satz, was sie gekostet hat. Und jeder Commit, den `bau` macht, trägt am
Ende eine Zeile wie `Werkbank-Strom: 5.02 Wh (der ganze Rechner, die Karte
davon 3.46 Wh)`.

**„Nicht gemessen: 40 Läufe.“** Das steht da, wenn Läufe älter sind als die
Messung, wenn deine Karte ihren Strom nicht zählt (das können nur Karten von
NVIDIA) oder wenn das Modell auf einem anderen Rechner läuft. Steht da „Nur die
Grafikkarte zählen 12 Einträge“, stammen sie von einer älteren Fassung
des Kits: Damals maß es nur sie.

## 8. Wenn etwas hakt

| Du siehst | Das hilft |
|---|---|
| `[sperre] belegt` oder Exit 42 | Ein anderer Lauf oder der Berater hält das Modell; die Meldung sagt, wenn es der Berater ist. Beenden, dann den Befehl noch einmal. |
| `ERROR` bei „Versuch 1“ | Dieser Versuch ist gescheitert, die Werkbank versucht es noch einmal. Ein Fehler des ganzen Laufs ist erst ein Exit ungleich 0 am Ende. |
| Ein Lauf ist sehr langsam, die Karte zeigt viel Speicher vor dem Start | Der Bildschirm hängt an der Karte: umstecken, neu starten. |
| Der Berater sagt, DuckDuckGo sperrt die Suche (Exit 8) | DuckDuckGo hält viele Suchen kurz nacheinander für einen Roboter. Nach ein paar Minuten geht es meist wieder; bis dahin geht der Berater den Weg ohne Suche und fragt dich nach einer echten Antwort. Passiert es oft, sag es ihm: Dann richtet das Kit eine Suchmaschine auf deinem Rechner ein (SearXNG). |
| Der Bau scheitert an einem alten Test: „die Tests der geänderten Dateien sind rot“ | Die Stufe ändert etwas, das ein alter Test prüft. Der Berater fragt dich, was gelten soll, und nennt den Test im Auftrag; dann bekommst du den nächsten Befehl, und das Kit passt den alten Test an, auch wenn schon Stufen gebaut sind. |
| Nach dem Einfügen eines Befehls fehlen Ausgaben wie `Exit 3`, und Cline startet den Berater nicht mehr | Beim Kopieren kamen die Zeilen mit den drei Backticks mit; das Terminal steckt dann in einer zweiten Shell. In tmux: Strg+B, dann x, dann y, danach `tmux`. Befehle kopierst du am besten über den Knopf am Codeblock. |
| Cline zeigt „Aborted“ und startet den Berater nicht, obwohl ein Terminal mit grüner Leiste offen ist | Cline weiß nicht, welches Terminal dem Berater gehört: Es sind zwei mit grüner Leiste, oder seins ist gerade belegt. Starte ihn einmal von Hand in dem Terminal, das seins sein soll: `python3 team/werkbank/werkbank.py consultant`. Ab dann merkt er es sich (Regel 2). |
| `plan` sagt, dass Tests schon vor der Kaskade rot sind | Dein Programm tut etwas anderes, als ein Test verlangt, etwa weil du es von Hand geändert hast. Sag dem Berater „Weiter.“; er fragt dich, ob es so bleiben soll oder wieder wie vorher, und bringt das in Ordnung. |
| Am Ende des Baus `Exit 44` | Nach dem Bau ist nicht jeder Test grün, und die Kette hält vor dem Abschluss an. Sag dem Berater „Weiter mit K<N>, Exit 44.“; er sucht mit dir die Ursache. |
| „Flutter fehlt“, obwohl es installiert ist | Dein Terminal kennt den Ordner nicht. Öffne ein neues; steht es dort auch, zeigt dir `python3 team/werkbank/flutterprojekt.py` die Zeile dafür. Kennt nur der Berater es nicht, mach VSCodium ganz zu und wieder auf. |
| In der App steht ein rotes Feld mit gelber Schrift | Dort ist der Code abgestürzt. Mach ein Bildschirmfoto und füg es dem Berater ein. |
| Die App hat vergessen, was du eingetragen hast | Sie läuft unter einer anderen Adresse oder in einem anderen Browser. Starte sie immer mit `python3 team/werkbank/werkbank.py app`; nennt der Befehl eine andere Adresse als sonst, hat gerade ein anderes Programm deine. |
| „Die App läuft schon, in einem anderen Terminal“ | Sie läuft noch vom letzten Mal; der Befehl öffnet nur den Browser. Beenden kannst du sie in dem anderen Terminal mit Strg+C. |
| Eine Exit-Zahl, die du nicht kennst | `TEAM.md` erklärt jede. |
| Ein Fehler im Kit, nicht im Projekt | `./kit-melden.sh` legt eine Meldung fürs Kit ab. |

Mehr steht in `TEAM.md` im Projekt: Bedienung, Befehle, Exit-Codes.

## 9. Nachschlagen: deine Sprache

Lies hier nur, was zu deinem Projekt gehört: was du einmal installierst, was der
Installer anlegt und wie du ausprobierst, was gebaut ist.

Für jedes Projekt gilt: Wie das Team Texte auf Deutsch schreibt, im Programm, auf
einer Website und an dich, steht in sieben Karten, die das Modell nachschlägt.
Lesen kannst du sie so:

```bash
python3 team/werkbank/werkbank.py wissen deutsch; echo "Exit $?"
python3 team/werkbank/werkbank.py wissen deutsch website; echo "Exit $?"
```

### Ein Projekt in JavaScript: eine Seite im Browser

Antwortest du auf Frage 2 mit `js`, baut das Team eine Seite, die im Browser
läuft: HTML für den Aufbau, CSS für das Aussehen, JavaScript für das
Verhalten, etwa ein Brettspiel. Es gibt keine Pakete und kein npm; was der
Browser kann, reicht. Node.js brauchst du nur für die Tests. Ob das lokale
Modell JavaScript trägt, zeigt die Probe (Abschnitt 7, „Eine neue Sprache
erst proben“). Mit dem Modell aus Abschnitt 0 lief sie schon: zehn von zehn
Aufgaben im ersten Versuch. Nimmst du ein anderes Modell, fahr sie selbst,
bevor du das erste Projekt in JavaScript beginnst.

Der Installer legt dafür fünf Dateien an, die du nie von Hand änderst:

| Datei | Wozu |
|---|---|
| `package.json` | sagt Node, dass die Dateien unter `src/` ES-Module sind (`"type": "module"`); ohne sie prüft `node --check` den Code nicht richtig, und `bau` lehnt ab |
| `tests/jsbruecke.py` | die Brücke: Die Tests bleiben pytest und rufen damit den Code in Node auf |
| `tests/jsbruecke.mjs` | ihre Hälfte in Node, mit einem kleinen DOM zum Testen, ohne Browser |
| `tests/browserblick.py` und `tests/browserblick.mjs` | der Blick: Damit sieht sich das Kit die Seite in Firefox an, und ein Test für Frank tut es auch |

Ein Update des Kits legt die Brücke und den Blick neu ab; die `package.json`
lässt es stehen, wenn es sie schon gibt.

So sieht ein Projekt nach ein paar Kaskaden aus; die Dateien liegen in Ordnern
nach Aufgabe:

```text
src/index.html               die Seite: Überschrift, die Elemente mit ihren ids, <script type="module" src="main.js">
src/main.js                  der Start: holt die Elemente der Seite und ruft starte
src/logik/regeln.js          die Regeln, ohne Bildschirm: Zustand rein, neuer Zustand raus
src/daten/partien.js         was der Browser behält, auch wenn du ihn schließt
src/oberflaeche/ansicht.js   zeichnet das Brett und meldet Klicks
src/oberflaeche/spiel.js     verbindet Regeln und Anzeige
src/stil/style.css           ihr Aussehen
tests/test_*.py              die Tests, je Stufe einer
```

**Ordner in `src/`.** Was keinen Bildschirm braucht (Regeln, Rechnen, Zustand),
liegt in `src/logik/`; was speichert oder etwas abruft, in `src/daten/`; was die
Seite baut oder auf Klicks hört, in `src/oberflaeche/`, ebenso ein Modul, das so
eines lädt (oben `spiel.js`); der Stil liegt in `src/stil/`. Die Seite und ihr Start `main.js` bleiben oben, so
zeigt der kleine Server sie wie bisher. Neue Dateien legt der Plan gleich in den
passenden Ordner. Ein Modul lädt ein anderes mit dem Pfad ab sich selbst:

```javascript
// src/oberflaeche/spiel.js
import { anfang } from "../logik/regeln.js";
import { zeichne } from "./ansicht.js";
```

**Was dein Programm sich merkt**, etwa die besten fünf Spiele, liegt in deinem
Browser auf diesem Rechner. Es bleibt, wenn du ihn schließt. In einem anderen
Browser fängt das Programm leer an, und wer im Browser die Websitedaten löscht,
löscht auch das.

Liegen in einem älteren Projekt noch alle Dateien direkt in `src/`, sortiert
`werkbank.py ordnen` sie einmal um, zwischen zwei Kaskaden, wenn der
Arbeitsbaum sauber ist. Das fährt der Berater selbst, bevor er den nächsten
Auftrag schreibt, und sagt dir in einem Satz, was es tat. Steht der Auftrag
der nächsten Kaskade schon, ihr Plan aber noch nicht, geht es auch dann; dann
passt es auch die Pfade in diesem Auftrag an, etwa `src/gitter.js` zu
`src/logik/gitter.js` (`BL-589`). Es verschiebt die
Dateien, passt die Pfade in den `import`-Zeilen, in der Seite, im Stil und in
den Tests an, fährt die Tests zuerst in einer Kopie und committet dann eigens
(`refactor: src in Ordner nach Aufgabe`). Sind die Tests in der Kopie rot,
ändert es nichts. Was es täte, siehst du vorher so:

```bash
python3 team/werkbank/werkbank.py ordnen --pruefen; echo "Exit $?"
```

```text
ordnen: so kommt src/ in Ordner nach Aufgabe (Kit-BL-587):
  src/ansicht.js -> src/oberflaeche/ansicht.js
  src/regeln.js -> src/logik/regeln.js
  src/spiel.js -> src/oberflaeche/spiel.js
  src/style.css -> src/stil/style.css
  Pfade angepasst in: src/index.html, src/main.js, src/oberflaeche/spiel.js, tests/test_k1_stufe1.py, …
ordnen --pruefen: nichts geändert.
Exit 0
```

**Die Seite ausprobieren.** Öffne sie nicht mit Doppelklick: Von der Platte
(`file://`) lädt der Browser keine Module, und die Seite bleibt leer. Starte
stattdessen in einem eigenen Terminal im Ordner des Projekts einen kleinen
Server:

```bash
python3 -m http.server -d src 8000
```

Dann öffnest du im Browser `http://localhost:8000/`. Das Terminal bleibt dabei
offen; Strg+C beendet den Server. Genau so legt dir der Berater auch die
Handabnahme vor (Abschnitt 6, Schritt 5).

**Wie ein Test aussieht.** Die Tests ruft die Werkbank selbst; lesen kannst du
sie trotzdem. `rufe` ruft eine Funktion aus einem Modul, `im_seite` lädt die
ganze Seite wie der Browser und klickt darin:

```python
import pytest
from jsbruecke import JsFehler, im_seite, rufe


def test_ein_feld_am_rand_liegt_auf_dem_brett():
    assert rufe("src/logik/regeln.js", "imBrett", 7, 7) is True


def test_ein_besetztes_feld_ist_ein_fehler():
    with pytest.raises(JsFehler, match="RangeError"):
        rufe("src/logik/regeln.js", "setzeStein", {"brett": [["schwarz"]], "amZug": "weiss"}, 0, 0)


def test_die_seite_setzt_mit_einem_klick_einen_stein():
    lauf = im_seite("src/index.html", ereignisse=[("#brett .zelle", "click")])
    assert lauf.finde("#brett .zelle")["klasse"] == "zelle schwarz"
    assert lauf.text("#am-zug") == "Weiß ist am Zug"
```

Der Test bedient die Seite auch sonst wie du: Er schreibt in Felder, drückt
Tasten, rollt nach unten (`BL-786`, Welle S124) und lässt Zeit vergehen, ohne
wirklich zu warten (`BL-715`, Welle S105):

```python
from jsbruecke import im_seite, rolle, warte


def test_wer_seinen_namen_eintraegt_wird_begruesst():
    lauf = im_seite("src/index.html", ereignisse=[("#name", "input", "Anna"), ("#los", "click")])
    assert lauf.text("#gruss") == "Hallo Anna"


def test_nach_drei_sekunden_startet_das_spiel():
    lauf = im_seite("src/index.html", ereignisse=[("body", "keydown", "Enter"), warte(3000)])
    assert "Los geht es" in lauf.text("body")


def test_beim_rollen_kommt_der_knopf_nach_oben():
    lauf = im_seite("src/index.html", ereignisse=[rolle(400)])
    assert lauf.sichtbar("#nach-oben")
```

Dabei gilt, was im Browser gilt: Ein gesperrter Knopf tut nichts, und fehlt in
einem Formular eine Pflichtangabe, geht es nicht ab.

**Das Kit bedient die Seite selbst (Seitenprobe).** Das Kit probiert deine Seite
aus, bevor du es tust (`BL-722`, Welle S105). Es lädt sie wie ein Browser und
drückt jeden Knopf, den du siehst. Es füllt jedes Formular richtig aus und
schickt es dann noch einmal ab, je Feld mit Werten, die ein Mensch selten
eintippt: nichts, nur Leerzeichen, eine sehr große Zahl, ein sehr langer Text.
Es schickt jedes Formular auch leer ab, einmal gleich und einmal, nachdem es es
zwölfmal ausgefüllt hat: Gespeichert werden darf dabei nichts (Welle S106).
Zuletzt lädt es die Seite neu, mit dem, was sie selbst gespeichert hat. Das
dauert etwa eine Sekunde und braucht das Modell nicht.

Baut eine spätere Kaskade die Seite um, achtet das Kit auf deine Daten (`BL-729`,
Welle S106). Ein Beispiel: In deiner Einkaufsliste stehen zehn Sachen, und du
wünschst dir zu jeder eine Menge. Das Kit trägt mit der alten Seite etwas ein,
öffnet mit diesen Daten die neue und sieht nach, ob es noch dasteht. Ebenso
prüft es, was geschieht, wenn sich das Gespeicherte einmal nicht lesen lässt: Die
Seite muss es dir sagen und darf es nicht überschreiben.

So liest sich, was das Kit findet:

| Was du sonst erst im Browser merkst | Was das Kit dazu sagt |
|---|---|
| Nach dem Laden ist etwas weg, das in der Seite steht | index.html: Beim Laden verschwinden die Überschrift „Zahlen raten“ und das Formular |
| Ein Knopf tut nichts | index.html: Der Knopf „Hilfe“ tut nichts |
| Eine Eingabe bringt sie zum Absturz | index.html: Die Seite stürzt ab, wenn im Feld „Ware“ nichts steht |
| Beim Abschicken lädt sie neu, und alles ist weg | index.html: Der Browser lädt die Seite neu, und alles ist weg: „Ware“ ausfüllen und „Eintragen“ drücken |
| Etwas Verstecktes ist trotzdem zu sehen | index.html: Das Formular bleibt zu sehen, obwohl das Programm es versteckt |
| Nach dem Neuladen geht nichts mehr | index.html: Mit dem, was sie gespeichert hat, stürzt die Seite beim Laden ab |
| In der Liste steht ein leerer Eintrag, oder ein Sieg steht dreimal in der Bestenliste | index.html: „Raten“ speichert etwas, obwohl nichts eingetragen ist |
| Nach dem Umbau ist deine Liste leer | index.html: Was vor dieser Kaskade gespeichert war, ist danach nicht mehr zu sehen |
| Deine Einträge scheinen weg zu sein, und niemand sagt, warum | index.html: Lässt sich das Gespeicherte nicht lesen, sagt die Seite nichts davon |

**Das Kit sieht sich die Seite im Browser an** (`BL-777`, Welle S122). Ist
Firefox da, öffnet das Kit jede Seite darin, ohne Fenster: so breit wie ein
Handy, ein Tablet und ein PC, hell und dunkel, leer und mit einem Eintrag, und
noch einmal nach jedem Druck auf einen Knopf. Das dauert je Seite ein bis zwei
Sekunden. Ins Netz geht dabei nichts, und die Grafikkarte bleibt frei. Gemeldet
wird nur, was keine Geschmackssache ist:

| Was du sonst erst beim Ausprobieren siehst | Was das Kit dazu sagt |
|---|---|
| Am PC fehlt das Menü | index.html: Auf dem Tablet und am PC sind „Brote“, „Kuchen“ und „Kontakt“ nicht zu erreichen |
| Die Leiste oben verdeckt auf dem Handy die halbe Seite | index.html: Auf dem Handy verdeckt .leiste dauernd einen großen Teil der Seite |
| Eine Schrift hat fast die Farbe ihres Grundes | index.html: „Kontakt“ ist kaum zu lesen |
| Die Seite ist dunkel, und die Leiste bleibt hell | index.html: Im dunklen Design bleibt .leiste hell |
| Auf dem Handy rutscht die Seite zur Seite weg | index.html: Auf dem Handy ragt „Donaudampfschifffahrt“ über den Rand |
| Ein Wort bricht ohne Strich mitten durch, in „Inspektio“ und „n“ | index.html: Auf dem Handy bricht „Inspektion“ mitten durch |
| Ein Klick im Menü springt zu weit | index.html: Ein Sprung zu „Kuchen“ endet unter .leiste |
| Etwas liegt immer unter der Leiste | index.html: „Zum Inhalt springen“ liegt unter .leiste |
| Am Ende der Seite liegt ein Knopf auf der letzten Zeile | index.html: „Impressum“ liegt unter .nach-oben |
| Beim Rollen scheint der Text der Seite durch das Menü oder einen Knopf | index.html: Der Text der Seite scheint durch „Nach oben“ |
| Auf dem Handy ist alles winzig | index.html: Auf dem Handy ist die ganze Seite winzig |
| Am PC beginnt der Inhalt viel zu weit unten | index.html: Am PC klafft unter .leiste eine Lücke |

Fehlt Firefox, prüft das Kit alles andere wie bisher, und in der Zeile der Probe
steht „nicht im Browser angesehen, Firefox fehlt“.

Von selbst läuft die Probe an vier Stellen:

- **Schon beim Planen.** `plan` setzt die Seite aus seinen Vorlagen zusammen und
  bedient sie, bevor etwas gebaut ist. Stimmt etwas nicht, schreibt das Modell
  die Stelle gleich neu, und die Probe läuft noch einmal. Im Terminal steht dann
  etwa:

  ```text
  werkbank: plan: Seitenprobe: 1 Seite, 1 Ansicht, 2 Durchgänge in 2 s, im Browser 14 Ansichten, 1 Fehler (Kit-BL-722)
  werkbank: plan: Seitenprobe: 1 Seite, 4 Ansichten, 25 Durchgänge in 2 s, im Browser 14 Ansichten, kein Fehler (Kit-BL-722)
  ```

  Was behoben ist, steht im Plan ganz unten unter „Annahmen“. Ändert die Kaskade
  den Stil der Seite nicht, bleibt ein Fehler am Aussehen bis nach dem Bau.
- **In jeder Kaskade nach dem Bau**, als erster Schritt von Harry. Zu jedem Fund
  schreibt das Kit selbst den Test, der ihn zeigt, und Frank behebt ihn wie jeden
  anderen:

  ```text
  Seitenprobe: 2 Seiten, 5 Ansichten, 36 Durchgänge in 3 s, im Browser 24 Ansichten, 2 Fehler (Kit-BL-722)
  Absturzprobe: Fund HM-1: index.html: Der Knopf „Hilfe“ tut nichts
  Absturzprobe: Fund HM-2: index.html: Die Seite stürzt ab, wenn im Feld „Ware“ nichts steht
  ```

- **Wenn Frank in der Kaskade alles behoben hat.** Ging bei einem Fix etwas
  anderes kaputt, trägt das Kit es ein, und Frank behebt es in der nächsten
  Runde, höchstens drei Fehler je Kaskade:

  ```text
  Nach Franks Fixen sieht das Kit noch einmal hin: Seitenprobe: 2 Seiten, 5 Ansichten, 36 Durchgänge in 3 s, im Browser 24 Ansichten, kein Fehler (Kit-BL-722)
  ```

- **Nach jedem Frank-Fix.** Meldest du „Die Hilfe geht nicht auf“, behebt Frank
  zuerst genau das. Danach bedient das Kit die ganze Seite und sieht sie sich im
  Browser an, und was dann noch nicht stimmt, behebt Frank gleich mit, höchstens
  drei Fehler.

Zu tun hast du dabei nichts. Willst du selbst nachsehen, fährst du im Ordner des
Projekts:

```bash
python3 team/werkbank/werkbank.py absturzprobe; echo "Exit $?"
```

`Exit 0` heißt: kein Fehler. Bei `Exit 6` steht zu jedem Fehler, wie du ihn
nachstellst, etwa „src/index.html im Browser öffnen → „Hilfe“ drücken“, und
darunter die Zeile `Probe: …`, mit der Frank ihn ohne Kaskade behebt (Abschnitt
6).

Zwei Dinge sieht die Probe nicht. Ob dir die Seite gefällt, beurteilst nur du,
bei der Abnahme. Und ob auf einer Leinwand (`canvas`) das Richtige steht, prüft
sie nicht; das steht dann in ihrer Zeile, „nicht ganz geprüft: src/index.html
braucht canvas, das hat nur ein echter Browser“.

Ins Internet geht dabei nichts, auch kein Test. Eine Datei neben der Seite, etwa
`daten/rezepte.json`, liest die Probe wie ein Browser. Fragt eine Seite im
Internet etwas ab, steht auch das in der Zeile, und was ohne die Antwort fehlt,
zählt nicht als Fehler.

**Das Wissen für JavaScript.** Wie das Team in JavaScript programmiert, steht
in zehn Karten: Gerüst und Start, Zustand und Regeln, DOM und Ereignisse, die
Seite, ihr Stil, Speichern im Browser, Fehler, Tests, Code-Stil und Fallen. `plan` gibt dem Modell
je Stufe die passenden mit, und `bau` prüft jede Stufe nach ihren Regeln: Bringt
sie etwa `var`, `==` statt `===` oder ein leeres `catch` neu hinein, scheitert
der Versuch, und das Modell sieht Zeile und Regel, etwa „jsguete
src/logik/regeln.js: Zeile 3: JS01 var: nimm const oder let“. Dafür brauchst du kein Werkzeug; die
Werkbank prüft selbst. Selbst lesen kannst du die Karten so:

```bash
python3 team/werkbank/werkbank.py wissen js; echo "Exit $?"
python3 team/werkbank/werkbank.py wissen js seite; echo "Exit $?"
```

Der Browser bringt vieles schon mit, was andere mit Paketen bauen: Menüs und
Dialoge, geprüfte Formulare, hell und dunkel, Bewegung, eine Zeichenfläche für
Spiele, Ton. Wie das geht, steht in fünfzehn Karten nach MDN, der Referenz für
das Web. `plan` gibt einer Stufe die passende davon mit, und was in keiner
steht, liest der Berater auf MDN selbst nach:

```bash
python3 team/werkbank/werkbank.py wissen web; echo "Exit $?"
python3 team/werkbank/werkbank.py wissen web spielschleife; echo "Exit $?"
```

### Ein Projekt in PHP mit MariaDB: Seiten auf dem Server

Antwortest du auf Frage 2 mit `php`, baut das Team Seiten, die PHP auf dem
Server baut, mit einer Datenbank in MariaDB, etwa ein Haushaltsbuch: Formulare
zum Eintragen, Listen und Summen. Es gibt kein Composer und keine Pakete; PHP
8.4 und MariaDB reichen. Ob das lokale Modell PHP trägt, zeigte die Probe
(Abschnitt 7): zehn von zehn Aufgaben in PHP, dazu drei mit MariaDB.

**Einmal auf der Maschine.** PHP, sein Treiber für MariaDB und MariaDB selbst
installierst du als root:

```bash
su - -c "apt install -y php-cli php-mysql php-mbstring mariadb-server"; echo "Exit $?"
```

Am Ende steht `Exit 0`. MariaDB läuft danach still im Hintergrund mit und
braucht wenig Speicher. Wie du es abschaltest oder wieder löschst, steht unter
„MariaDB: installieren, einrichten, abschalten, löschen“ weiter unten.

**Was der Installer anlegt.** Zwei Dateien, die du nie von Hand änderst, und
eine Zeile in `.gitignore`:

| Datei | Wozu |
|---|---|
| `tests/phpbruecke.py` | die Brücke: Die Tests bleiben pytest und rufen damit den Code in PHP auf, laden Seiten und lesen die Datenbank |
| `tests/phpbruecke.php` | ihre Hälfte in PHP |
| `.gitignore`: `/einstellungen.ini` und `/einstellungen.sql` | die Zugangsdaten deiner Datenbank und das SQL für root kommen nie in git |

Die Tests fassen deine Datenbank nie an: Für jeden Lauf startet die Brücke
einen eigenen kleinen MariaDB-Server in einem Ordner unter `/tmp`, ohne
Passwort und ohne Netz, und jeder Test bekommt darin eine leere Datenbank.

So sieht ein Projekt nach ein paar Kaskaden aus:

```text
src/index.php                eine Seite: oben PHP (Daten holen), darunter HTML
src/neu.php                  eine Seite mit Formular: prüft, speichert, leitet weiter
src/logik/geld.php           Rechnen und Prüfen, ohne Ausgabe und ohne Datenbank
src/daten/verbindung.php     die Verbindung zur Datenbank (liest einstellungen.ini)
src/daten/schema.php         legt die Tabellen an, wenn es sie noch nicht gibt
src/daten/buchungen.php      Lesen und Schreiben einer Sache in der Datenbank
src/stil/style.css           das Aussehen
tests/test_*.py              die Tests, je Stufe einer
```

**Deine Datenbank zum Ausprobieren (einmal je Projekt).** Damit du die Seiten
im Browser ausprobieren kannst (die Handabnahme), braucht das Programm eine
eigene Datenbank und einen Benutzer dafür. Anlegen darf beides nur root, und
Root-Rechte bekommt das Kit nie: Es ruft weder `sudo` noch `su`. Es bereitet
alles vor und zeigt dir am Ende der Einrichtung die eine Zeile, die du selbst
als root tippst. Das sieht etwa so aus:

```text
Die Datenbank zum Ausprobieren heißt „meinprojekt“; ihre Zugangsdaten stehen in einstellungen.ini (nicht in git).
Anlegen darf sie nur root, und das machst du selbst: Kopier diese Zeile in dein Terminal. Dabei fragt su nach
dem Passwort von root, danach prüft das Kit, ob die Datenbank steht.

    cd ~/Projects/meinprojekt && su -c "mariadb < einstellungen.sql" && python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"

Was root dabei ausführt, steht in einstellungen.sql: die Datenbank, ein Benutzer nur für sie und sein Passwort.
Das Kit löscht die Datei, sobald die Datenbank steht.
```

Du kopierst die eingerückte Zeile in dein Terminal und gibst das Passwort von
root ein. Danach steht da:

```text
Die Datenbank steht: „meinprojekt“. Die Zugangsdaten liegen in einstellungen.ini (nicht in git).
Exit 0
```

Ist dein Benutzer in der Gruppe `sudo`, steht in der Zeile statt
`su -c "mariadb < einstellungen.sql"` die Form `sudo mariadb < einstellungen.sql`,
und sudo fragt nach deinem eigenen Passwort.

Datenbank und Benutzer heißen wie der Ordner des Projekts (hier
`meinprojekt`). Das Passwort der Datenbank denkt sich das Kit aus und
schreibt es mit den anderen Zugangsdaten nach `einstellungen.ini`; merken
musst du es dir nicht. `einstellungen.sql` ist genau das, was root ausführt;
du kannst es vorher ansehen. Beide Dateien kommen nie in git, dafür sorgen die
Zeilen in `.gitignore`. Das Programm liest `einstellungen.ini` über
`verbindung()` und legt seine Tabellen beim ersten Aufruf selbst an.

Hast du die Zeile für root übersprungen, oder fehlt die Datenbank später aus
einem anderen Grund, fährst du im Ordner des Projekts:

```bash
python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"
```

`Exit 0` heißt: Die Datenbank steht. Bei `Exit 46` zeigt dir der Befehl die
Zeile für root wie oben. Bei `Exit 3` fehlt MariaDB oder PHP; der Befehl
nennt die Zeile für `apt`, die du als root tippst. Bei `Exit 5` sieht
`einstellungen.ini` anders aus, als das Kit sie schreibt: Lösch sie und fahr
den Befehl noch einmal. Fehlt die Datenbank bei der Handabnahme, legt dir der
Berater genau diesen Befehl vor.

**Die Seiten ausprobieren.** In einem eigenen Terminal im Ordner des Projekts
startest du den eingebauten Server von PHP:

```bash
php -S localhost:8000 -t src
```

Dann öffnest du im Browser `http://localhost:8000/`. Das Terminal bleibt dabei
offen; Strg+C beendet den Server. Genau so legt dir der Berater auch die
Handabnahme vor (Abschnitt 6, Schritt 5).

**Deine Daten sind gesichert.** Was du beim Ausprobieren einträgst, bleibt von
Kaskade zu Kaskade stehen. Bevor das Kit eine Kaskade baut, sichert es diese
Daten nach `notizen/datenbank/`; im Terminal steht dann etwa:

```text
> Deine Daten sind gesichert: vor-kaskade-4.sql (zurück: python3 team/werkbank/werkbank.py datenbank zurueck)
```

Fehlt nach einer Kaskade etwas, was vorher da war, sag es dem Berater, etwa:
„Meine Einträge von gestern sind weg.“ Er schlägt dir vor, die Sicherung
zurückzuholen, und tut es erst auf dein ja. Von Hand geht es ebenso, im Ordner
des Projekts und ohne root:

```bash
python3 team/werkbank/werkbank.py datenbank zurueck; echo "Exit $?"
```

Danach steht in der Datenbank genau der Stand von vor der Kaskade. Was du
seitdem eingetragen hast, ist nicht verloren: Der Befehl sichert es vorher und
nennt dir die Zeile, mit der du es wieder holst. Das Kit behält die sechs
neuesten Sicherungen. Mit `datenbank sichern` statt `datenbank zurueck` legst
du selbst eine an, etwa bevor du viel löschst.

**Wie ein Test aussieht.** `rufe` ruft eine Funktion, `with datenbank() as db:`
gibt dem Test eine leere Datenbank, `abfrage` liest darin nach, und `seite`
lädt eine Seite wie der Browser, auch mit Formular:

```python
import pytest
from phpbruecke import DB, PhpFehler, abfrage, datenbank, rufe, seite


def test_ein_betrag_als_text():
    assert rufe("src/logik/geld.php", "betrag_text", -1234) == "-12,34 €"


def test_ein_betrag_ohne_zahl():
    with pytest.raises(PhpFehler, match="InvalidArgumentException: Kein Betrag: zwölf"):
        rufe("src/logik/geld.php", "betrag_aus_text", "zwölf")


def test_eine_buchung_landet_in_der_datenbank():
    with datenbank() as db:
        rufe("src/daten/schema.php", "schema_anlegen", DB, db=db)
        nummer = rufe("src/daten/buchungen.php", "buchung_anlegen", DB, "2026-12-25", -1234, "Brötchen", db=db)
        assert abfrage(db, "SELECT betrag_cent, text FROM buchung WHERE id = ?", nummer) == [
            {"betrag_cent": -1234, "text": "Brötchen"}]


def test_das_formular_leitet_weiter():
    with datenbank() as db:
        antwort = seite("/neu.php", post={"datum": "2026-12-25", "betrag": "-12,34", "text": "Brötchen"}, db=db)
        assert antwort.status == 303 and antwort.weiter == "/index.php"
```

Deine Datenbank zum Ausprobieren liest kein Test. Ohne `db=` zeigt die
Brücke auf keine Datenbank: Vergisst ein Test `db=db` für eine Seite, die die
Datenbank liest, scheitert er mit dem Hinweis, `db=db` mitzugeben.

**Das Wissen für PHP und die Regeln im Bau.** Wie das Team in PHP programmiert,
steht in Karten (`python3 team/werkbank/werkbank.py wissen php`): Gerüst,
Seite, Formular, Datenbank, Fehler, Tests, Code-Stil und Fallen. `bau` prüft
jede Stufe nach festen Regeln: Bringt sie etwa SQL mit eingesetztem Wert statt
`?`, eine Ausgabe ohne `htmlspecialchars`, `==` statt `===` oder fehlt oben
`declare(strict_types=1);`, scheitert der Versuch, und das Modell sieht Zeile
und Regel, etwa „phpguete src/daten/buchungen.php: Zeile 9: PHP07 SQL mit
eingesetztem Wert: nimm ?-Platzhalter mit prepare und execute“. Ein Werkzeug
brauchst du dafür nicht; die Werkbank prüft selbst.

**Eine Seite verschweigt keinen Fehler.** Läuft MariaDB nicht, soll niemand
glauben, seine Daten seien weg. Darum nimmt das Kit keinen Code
an, der so einen Fehler still verschluckt. Ein Beispiel, das es ablehnt:

```php
try {
    $liste = buchungen(verbindung());
} catch (PDOException) {
    $liste = [];
}
```

Die Seite sähe aus, als gäbe es keine einzige Buchung. Stattdessen sagt jede
Seite, was los ist: „Die Datenbank ist nicht erreichbar.“ So schreibt sie das
Team von selbst; willst du einen anderen Satz, schreibst du ihn
in den Auftrag. Steht so ein `catch` schon in deinem Projekt, ändert das Kit es
nicht von selbst: Sag dem Berater, was du siehst, dann behebt Frank es. Stürzt
eine Seite ohne Datenbank ganz ab, findet das die Absturzprobe (nächster
Absatz).

Der alte Test einer Seite, die neu aus der Datenbank liest, bekommt die leere
Datenbank vom Kit dazu; im Terminal steht dann „Stufe 8 braucht jetzt die
Datenbank: Das Kit gibt sie tests/… mit“. Was der Test prüft, bleibt.

**Das Kit ruft jede Seite selbst auf (Absturzprobe).** Das Kit probiert
deine Seiten aus, bevor du es tust. Es öffnet jede Seite, folgt ihren
Links, füllt jedes Formular richtig aus und schickt es dann noch einmal ab, je
Feld mit Werten, die ein Mensch selten eintippt: eine sehr große Zahl, ein sehr
langer Text, ein Datum, das es nicht gibt, ein leeres Feld. Dazu öffnet es jede
Seite so, als liefe MariaDB nicht. Das dauert ein paar Sekunden und braucht das
Modell nicht. Es läuft in einer Kopie, mit leeren Datenbanken zum Wegwerfen;
deine Einträge fasst es nie an. Von selbst läuft es an zwei Stellen:

- **In jeder Kaskade nach dem Bau**, als erster Schritt von Harry. Im Terminal
  steht dann etwa:

  ```text
  Absturzprobe: 2 Seiten, 1 Formular, 82 Aufrufe in 2 s, 2 Ursachen für einen Absturz (Kit-BL-627)
  Absturzprobe: Fund HM-4: /neu.php stürzt bei manchen Werten für betrag ab
  Absturzprobe: Fund HM-5: Ohne Datenbank stürzt /neu.php ab
  ```

  Zu jedem Fund schreibt das Kit selbst den Test, der ihn zeigt, und Frank
  behebt ihn wie jeden anderen.
  Dabei tippt das Kit einen Betrag auch so, wie Menschen ihn schreiben:
  `1234`, `1234,00` und `1.234,00`. Nimmt eine Seite die eine Schreibweise an
  und lehnt eine andere ab, meldet es das ebenso, etwa „/neu.php lehnt im Feld
  betrag 1234,00 ab, 1234 nicht“. Verlangt dein Auftrag genau das, zählt der
  Auftrag, und es gibt keinen Fund.
  Auch einen Text, den du nie zu sehen bekämst, meldet es: Leitet eine Seite
  nach dem Löschen mit „Rezept gelöscht.“ zur Liste weiter, und die Liste zeigt
  ihn nicht, ist das ein Fund.
  Hat Frank alles behoben, ruft das Kit die Seiten noch einmal auf; was bei
  einem Fix kaputtging, behebt er in der nächsten Runde.
- **Nach jedem Frank-Fix.** Meldest du „Bei 30000000 stürzt die Seite ab“,
  behebt Frank zuerst genau das. Danach probiert das Kit auch -30000000 und
  alles andere. Was dann noch abstürzt, behebt Frank gleich mit, höchstens
  drei Fehler; weitere meldet Harry in der nächsten Kaskade.

Dieselbe Probe läuft schon beim Planen. `plan` setzt die Seiten aus seinen
Vorlagen zusammen und füllt ihre Formulare aus, bevor etwas gebaut ist. Stürzt
eine ab, schreibt das Modell sie gleich neu, und die Probe läuft noch einmal. Im
Terminal steht dann etwa:

```text
werkbank: plan: Das Kit ruft die Seiten aus den Vorlagen auf und füllt ihre Formulare aus, einige Sekunden
werkbank: plan: Absturzprobe: 4 Seiten, 4 Formulare, 263 Aufrufe in 4 s, 2 Ursachen für einen Absturz (Kit-BL-718)
werkbank: plan: Absturzprobe: 4 Seiten, 4 Formulare, 271 Aufrufe in 4 s, kein Absturz (Kit-BL-718)
```

Was behoben ist, steht im Plan ganz unten unter „Annahmen“. Bleibt etwas übrig,
hält der Plan deswegen nicht an: Harry findet es nach dem Bau, und Frank behebt
es. Zu tun hast du dabei nichts.

Nur beim Planen achtet das Kit auch darauf, dass niemand aus Versehen etwas
löscht. Löschte ein Eintrag schon, wenn jemand die Adresse
`/index.php?loeschen=1` öffnet, wäre er auch weg, sobald du die Seite neu lädst
oder den Link verschickst. Dann steht in der Zeile „schon das Öffnen dieser
Adresse löscht“, und das Modell baut stattdessen einen Knopf, der nur auf einen
Klick hin löscht.

Zu jeder Seite muss auch ein Weg führen. Gibt es eine Seite „Neues Rezept“, aber
auf der Startseite keinen Verweis dorthin, findest du sie nie. Dann steht in der
Zeile „dorthin führt kein Verweis: /rezept_neu.php“, und das Modell setzt den
Verweis auf die Startseite; nach dem Bau erledigt es Frank. Soll eine Seite mit
Absicht keinen haben, sag dem Berater: „Zu dieser Seite führt kein Verweis.“ Er
schreibt es in den Auftrag, und das Kit lässt sie in Ruhe.

Was hinter einer Anmeldung liegt und was eine Datei hochlädt, prüft die Probe
nicht. Eine Seite, die ein Programm startet, eine Mail schickt oder einen
Dienst im Internet fragt, ruft sie nie auf; ihr Name steht dann in der Zeile.
Willst du selbst nachsehen, fährst du im Ordner des Projekts:

```bash
python3 team/werkbank/werkbank.py absturzprobe; echo "Exit $?"
```

`Exit 0` heißt: kein Absturz. Bei `Exit 6` steht zu jedem Absturz, womit er
sich zeigt, und die Zeile `Probe: …`, mit der Frank ihn ohne Kaskade behebt
(Abschnitt 6); ins Beutebuch trägt dieser Befehl nichts ein. Bei `Exit 3` fehlt
PHP oder MariaDB, oder es gibt noch keine Seite.

**Einen Fehler nachstellen, ohne deine Daten anzufassen.** Meldest du dem
Berater einen Fehler auf einer Seite, stellt er ihn mit einem Befehl nach. Du
kannst ihn auch selbst fahren: erst die Seite, dann die Felder, um die es geht.
Die übrigen Felder füllt das Kit richtig aus:

```bash
python3 team/werkbank/werkbank.py seite /neu.php betrag=30000000; echo "Exit $?"
```

Stürzt die Seite ab, steht da etwa:

```text
Nachgestellt in einer Kopie, mit einer leeren Datenbank zum Wegwerfen; die des Menschen bleibt unberührt (Kit-BL-629).
/neu.php abgeschickt mit datum=2026-12-27, text=Test, betrag=30000000 (vom Kit ausgefüllt: datum=2026-12-27, text=Test):
  Absturz, im Browser steht nur HTTP ERROR 500. PDOException: SQLSTATE[22003]: Numeric value out of range: 1264 Out of range value for column 'betrag_cent' at row 1 (src/daten/buchungen.php, Zeile 8)
Exit 6
```

Geht alles gut, siehst du, was die Seite zeigt und was gespeichert wurde, und
am Ende `Exit 0`:

```text
/neu.php abgeschickt mit datum=2026-12-27, betrag=5, text=Brot (vom Kit ausgefüllt: datum=2026-12-27):
  Status 303, weiter zu /index.php.
  In der Datenbank neu: buchung: id=1, datum=2026-12-27, betrag_cent=500, text=Brot
```

Mit `--ohne-datenbank` am Ende siehst du, was dasteht, wenn MariaDB nicht
läuft. Mehrere Seiten nacheinander gehen auch, sie teilen sich dann die leere
Datenbank: `seite /neu.php text=Brot '/aendern.php?id=1' betrag=9` legt erst
etwas an und ändert es dann.

**Eine Tabelle bekommt später eine Spalte.** Deine Datenbank zum Ausprobieren
gibt es schon, mit deinen Einträgen; jeder Test beginnt dagegen mit einer
leeren. Bekommt in einer späteren Kaskade etwa jede Buchung eine Kategorie,
muss die neue Spalte auch bei dir ankommen. Darauf achtet das Kit.
Im Code steht die Spalte dann im `CREATE TABLE`, für eine leere Datenbank,
und darunter noch einmal, für deine:

```php
$db->exec("ALTER TABLE buchung ADD COLUMN IF NOT EXISTS kategorie VARCHAR(20) NOT NULL DEFAULT 'Sonstiges'");
```

Du musst dafür nichts tun. Beim nächsten Aufruf einer Seite ist die Spalte da,
deine Einträge bleiben, und die alten zeigen den Wert hinter `DEFAULT`, hier
„Sonstiges“. Ob das stimmt, prüft das Kit bei jedem Plan, jedem Bau und jedem
Fix von Frank, nie an deiner Datenbank: Es legt mit jeder früheren Fassung aus
git eine zum Wegwerfen an, mit Einträgen, und lässt den neuen Code zweimal
darüber laufen. Fehlt danach eine Spalte oder wäre ein alter Wert weg, nimmt es
den Code nicht an und nennt dem Modell die Zeile, die fehlt. Eine Spalte mit
Einträgen löscht das Team nie; braucht das Programm sie nicht mehr, bleibt sie
ungenutzt stehen.

Ein alter Test prüft vielleicht noch, dass die Tabelle genau vier Spalten hat.
Verlangt dein Auftrag eine fünfte, passt `plan` diesen Test an und hält nicht an.
Im Plan steht unter „Annahmen“, welcher Test es ist und welcher Satz des Auftrags
es verlangt, etwa: „Mit Absicht anders — tests/test_k2_stufe4.py::test_vier_spalten:
Die Schnittstelle verlangt es („die Tabelle `buchung` hat zusätzlich die Spalte
`kategorie`“)“. Der Berater liest das gegen. Gibt es so einen Satz nicht, gilt der
alte Test weiter, und die neue Vorlage muss zu ihm passen.

### MariaDB: installieren, einrichten, abschalten, löschen

MariaDB ist ein Programm, das still im Hintergrund läuft und die Datenbanken
aller deiner Projekte in PHP hält. Alles in diesem Abschnitt darf nur root.
Darum machst du es von Hand; das Kit ruft keine dieser Zeilen auf. Kopier immer
nur eine Zeile, `su` fragt dann nach dem Passwort von root.

| Du willst | Zeile für dein Terminal |
|---|---|
| installieren | `su - -c "apt install -y mariadb-server"` |
| nachsehen, ob sie läuft (ohne root) | `systemctl is-active mariadb` |
| abschalten | `su -c "systemctl disable --now mariadb"` |
| wieder anschalten | `su -c "systemctl enable --now mariadb"` |
| nachsehen, welche Datenbanken es gibt | `su -c "mariadb -e 'SHOW DATABASES'"` |
| ganz löschen | `su - -c "apt purge mariadb-server mariadb-client mariadb-common"` |

Darf dein Benutzer `sudo`, geht es auch so: `sudo apt install -y mariadb-server`
oder `sudo systemctl disable --now mariadb`. Den Strich in `su -` brauchen nur
die Zeilen mit `apt`.

**1. Installieren** (einmal je Rechner, unter Debian und Ubuntu):

```bash
su - -c "apt install -y mariadb-server"; echo "Exit $?"
```

Am Ende steht `Exit 0`, und MariaDB läuft schon. Nachsehen kannst du ohne root;
die Antwort ist `active`:

```bash
systemctl is-active mariadb
```

**2. Einrichten.** An MariaDB selbst gibt es nichts einzurichten: Unter Debian
ist sie nur von deinem Rechner aus erreichbar, und als root kommt nur root
hinein. Jedes Projekt braucht aber eine eigene Datenbank. Dafür zeigt dir das
Kit am Ende der Einrichtung die eine Zeile, die du kopierst (oben, „Deine
Datenbank zum Ausprobieren“). Zeigen lässt du sie dir jederzeit wieder, im
Ordner des Projekts:

```bash
python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"
```

**3. Abschalten.** Du brauchst gerade kein Projekt mit Datenbank? Dann schaltest
du MariaDB ab. Sie geht sofort aus und startet auch nicht mehr mit dem Rechner;
deine Daten bleiben:

```bash
su -c "systemctl disable --now mariadb"; echo "Exit $?"
```

Danach sagt `systemctl is-active mariadb` `inactive`. Das Team kann trotzdem
weiterbauen, denn die Tests starten ihren eigenen kleinen Server. Nur beim
Ausprobieren im Browser steht dann „Die Datenbank ist nicht erreichbar.“ So
schaltest du sie wieder an:

```bash
su -c "systemctl enable --now mariadb"; echo "Exit $?"
```

**4. Löschen.** Überleg zuerst, was weg soll.

*Nur die Datenbank eines Projekts*, etwa weil du sein Verzeichnis gelöscht hast.
Datenbank und Benutzer heißen beide wie der Ordner des Projekts, hier
`meinprojekt` (aus einem Bindestrich im Namen macht das Kit einen Unterstrich):

```bash
su -c "mariadb -e 'DROP DATABASE IF EXISTS meinprojekt; DROP USER IF EXISTS meinprojekt@localhost;'"; echo "Exit $?"
```

`Exit 0` heißt: weg. Weißt du den Namen nicht mehr, sieh nach. Was
`information_schema`, `mysql`, `performance_schema` oder `sys` heißt, gehört
MariaDB selbst; alles andere stammt aus deinen Projekten:

```bash
su -c "mariadb -e 'SHOW DATABASES'"; echo "Exit $?"
```

*MariaDB ganz*, mit den Datenbanken aller Projekte:

```bash
su - -c "apt purge mariadb-server mariadb-client mariadb-common"; echo "Exit $?"
```

`apt` zeigt, was es entfernt, und fragt, ob es weitermachen soll: Lies die
Liste, dann Enter. Danach fragt ein Fenster „Alle MariaDB-Datenbanken
entfernen?“:

- **Ja**: Alle Datenbanken sind weg, für immer.
- **Nein**: Das Programm geht, die Daten bleiben unter `/var/lib/mysql`.
  Installierst du dieselbe Version später wieder, sind sie wieder da.

Nennt `apt` am Ende Pakete, die niemand mehr braucht, lass sie liegen; sie
stören nicht. `apt autoremove` räumt nicht nur hinter MariaDB auf, sondern
alles weg, was `apt` für überflüssig hält, manchmal auch ein Programm, das du
selbst benutzt. PHP bleibt installiert.

### Ein Projekt in Flutter: eine App für Handy und Browser

Antwortest du auf Frage 2 mit `flutter`, baut das Team eine App in Dart mit
Flutter, etwa eine Todo-Liste: Listen, Eingabefelder und Knöpfe, und was du
einträgst, ist beim nächsten Start noch da. Dieselbe App läuft im Browser und
auf einem Handy mit Android. Zum Ausprobieren reicht der Browser. Ein Handy,
dein eigenes oder ein virtuelles auf dem Bildschirm, nimmst du dazu, wann du
willst. Ob das lokale Modell Flutter trägt, zeigte die Probe (Abschnitt 7): zehn
von zehn Aufgaben in Dart, dazu mit den Karten des Kits alle vier mit Oberfläche.

**Einmal auf der Maschine.** Flutter ist kein Paket von Debian, es liegt in
einem Ordner bei dir. Root brauchst du nur für ein paar Hilfsprogramme; meist
sind sie schon da:

```bash
su - -c "apt install -y curl git unzip xz-utils zip libglu1-mesa"; echo "Exit $?"
```

Danach geht alles ohne root. Kopier eine Zeile nach der anderen und warte
jedes Mal auf `Exit 0`. Zuerst lädst du Flutter, 1,5 GB. Es ist die Fassung, mit
der das Kit geprüft ist; neuere stehen auf
`https://docs.flutter.dev/install/archive`:

```bash
curl -L -o ~/Downloads/flutter.tar.xz https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.50.0-stable.tar.xz; echo "Exit $?"
```

Dann packst du es nach `~/develop/flutter` aus. Das dauert ein, zwei Minuten
und braucht gut 2 GB:

```bash
mkdir -p ~/develop && tar -xf ~/Downloads/flutter.tar.xz -C ~/develop; echo "Exit $?"
```

Zuletzt sagst du deinem Terminal, wo es liegt:

```bash
echo 'export PATH="$HOME/develop/flutter/bin:$PATH"' >> ~/.bashrc; echo "Exit $?"
```

Das gilt erst in einem neuen Terminal. Mach auch VSCodium einmal ganz zu und
wieder auf, sonst kennt der Berater Flutter noch nicht. Dann sieh nach:

```bash
flutter --version; echo "Exit $?"
```

Beim ersten Mal richtet sich Flutter eine Minute lang ein. Danach steht da
`Flutter 3.50.0` und `Exit 0`. Flutter schickt Google Zahlen darüber, wie du es
benutzt; willst du das nicht, schaltest du es ab (das Kit ruft es immer ohne
auf):

```bash
flutter --disable-analytics; echo "Exit $?"
```

Die geladene Datei `flutter.tar.xz` in deinen Downloads kannst du löschen.

**Was der Installer anlegt.** Eine App in Flutter braucht mehr als ihren Code.
Das Kit legt es bei der Einrichtung an, und nach einem Update, was davon fehlt:

| Datei | Wozu |
|---|---|
| `tests/flutterbruecke.py`, dazu zwei Dateien `.dart` | die Brücke: Die Tests bleiben pytest. Damit rufen sie den Code in Dart auf und bedienen die App auf einem unsichtbaren Handy: tippen, drücken, nachsehen, was da steht |
| `pubspec.yaml`, `pubspec.lock` | der Name der App und ihre Pakete, mit genauer Fassung |
| `android/`, `web/` | was Android und der Browser zum Starten brauchen |
| `fonts/` | die Schrift der App; ohne sie holte der Browser sie von Google, und ohne Netz stünde nirgends Text |
| `lib` | ein Verweis auf `src/`. Dort liegt der Code wie in jedem Projekt des Kits; Flutter sucht ihn unter `lib` |
| `analysis_options.yaml` | was der Prüfer von Dart auslassen soll |
| `.gitignore`, ein Block „Flutter“ | was Flutter selbst ablegt, kommt nie in git |

Die Brücke gehört dem Kit; du änderst sie nie, und jedes Update legt sie neu
ab. Alles andere gehört deinem Projekt, das Kit überschreibt es nicht. Fehlte
Flutter bei der Einrichtung noch, holst du den Rest danach nach, im Ordner des
Projekts:

```bash
python3 team/werkbank/flutterprojekt.py; echo "Exit $?"
```

`Exit 0` heißt: Alles ist da. Bei `Exit 1` nennt die letzte Zeile den einen
Schritt, der noch fehlt.

So sieht ein Projekt nach ein paar Kaskaden aus:

```text
src/main.dart                         der Start der App
src/oberflaeche/aufgaben_seite.dart   eine Seite: was darauf steht und was ein Knopf tut
src/oberflaeche/aufgabe_zeile.dart    ein Bauteil der Seite, hier eine Zeile der Liste
src/logik/aufgaben.dart               Rechnen und Prüfen, ohne Bildschirm und ohne Speicher
src/daten/speicher.dart               speichern und laden, auf dem Gerät
tests/test_*.py                       die Tests, je Stufe einer
```

**Die App ausprobieren.** In einem eigenen Terminal im Ordner des Projekts:

```bash
python3 team/werkbank/werkbank.py app; echo "Exit $?"
```

Nach etwa einer halben Minute öffnet sich dein Browser, und im Terminal steht:

```text
Die App läuft: http://127.0.0.1:9889/
Dort ist sie so breit wie auf einem Handy; im ganzen Fenster: http://127.0.0.1:8889/
Dein Browser öffnet sie jetzt; bis sie dort zu sehen ist, dauert es ein paar Sekunden.

  r        lädt sie nach einer Änderung am Code neu
  R        startet sie von vorn
  Strg+C   beendet sie
```

Das Terminal bleibt dabei offen. Genau so legt dir der Berater auch die
Handabnahme vor (Abschnitt 6, Schritt 5). Gut zu wissen:

- **Was du einträgst, bleibt.** Deine App hat ihre eigene feste Adresse, und
  der Browser hebt unter ihr auf, was sie speichert. In einem anderen Browser
  oder auf dem Handy fängt sie leer an.
- **So breit wie auf einem Handy** steht sie in der Mitte des Fensters, denn
  dafür baut und prüft das Kit sie. Willst du sie im ganzen Fenster sehen, etwa
  für ein Tablet, klick unter der App auf „Im ganzen Fenster“. Was du gespeichert
  hast, ist in beiden Ansichten dasselbe.
- **`DEBUG` oben rechts** heißt nur: Das ist die Fassung zum Ausprobieren.
- **Ein rotes Feld mit gelber Schrift** in der App heißt: Dort ist der Code
  abgestürzt. Auf dem Handy sagst du dem Berater nur, was du gerade getan hast;
  den Fehler liest er dort selbst. Im Browser mach ein Bildschirmfoto und füg es
  ihm ein.
- **r** brauchst du nur, wenn sich der Code ändert, während die App läuft.

| Du willst | Zeile für dein Terminal |
|---|---|
| die App starten | `python3 team/werkbank/werkbank.py app` |
| sie im Browser starten, obwohl ein Handy läuft | `python3 team/werkbank/werkbank.py app --web` |
| sie im Browser gleich im ganzen Fenster sehen | `python3 team/werkbank/werkbank.py app --breit` |
| nur die Adresse sehen und sie selbst öffnen | `python3 team/werkbank/werkbank.py app --ohne-browser` |
| zum virtuellen Handy kommen | `python3 team/werkbank/werkbank.py android` |
| nachsehen, was die App auf dem Handy zeigt und ob sie Fehler meldet | `python3 team/werkbank/werkbank.py handy` |

`Exit 0` heißt: Du hast die App beendet, alles gut. Bei `Exit 1` startet sie
nicht; kopier dem Berater die Zeilen darüber. Bei `Exit 3` fehlt etwas, und die
Meldung sagt, was: Flutter, oder es gibt noch keine App, weil die erste Kaskade
noch nicht so weit ist.

**Auf einem Handy.** Läuft ein virtuelles Handy oder hängt deins am Kabel,
öffnet derselbe Befehl die App dort. Wie du dahin kommst, steht im nächsten
Abschnitt.

**Was mit dem Kit noch nicht geht.** Die App besteht aus Flutter und zwei
Paketen: einem für alles, was man sieht, und einem, das auf dem Gerät speichert.
Weitere baut das Kit noch nicht ein. Für Listen, Termine, Zähler, Rechner und
vieles mehr reicht das. Wünschst du dir etwas aus dieser Tabelle, sagt es dir der
Berater gleich und bietet an, was dem am nächsten kommt:

| Du möchtest | Das geht statt dessen |
|---|---|
| deine Liste sichern oder auf ein anderes Gerät mitnehmen | Ein Knopf kopiert sie als Text. Den schickst du dir, etwa per Mail, und fügst ihn auf dem anderen Gerät in der App wieder ein |
| dass dich das Handy erinnert, auch wenn die App zu ist | Öffnest du die App, steht oben, was heute fällig oder überfällig ist |
| eine Datei öffnen oder ablegen, Fotos, Ton, Karten, Daten aus dem Internet | noch nichts; dein Wunsch steht danach wörtlich in der Roadmap des Projekts |

**Wie ein Test aussieht.** Die Tests schreibt und ruft die Werkbank selbst; lesen
kannst du sie trotzdem. `rufe` ruft eine Funktion auf, `with app() as a:` startet
die ganze App auf einem unsichtbaren Handy, tippt und drückt wie du:

```python
import pytest
from flutterbruecke import DartFehler, app, rufe


def test_eine_aufgabe_kommt_ans_ende():
    assert rufe("src/logik/aufgaben.dart", "hinzufuegen", [], " Milch ") == [{"text": "Milch", "erledigt": False}]


def test_ohne_text_gibt_es_keine_aufgabe():
    with pytest.raises(DartFehler, match="ArgumentError"):
        rufe("src/logik/aufgaben.dart", "hinzufuegen", [], " ")


def test_eine_aufgabe_bleibt_nach_dem_neustart():
    with app() as a:
        a.tippe("Neue Aufgabe", "Milch")
        a.druecke("Hinzufügen")
        a.neustart()
        assert a.zeigt("Milch")
```

Was du in deiner App eingetragen hast, fasst kein Test an: Jeder beginnt mit
einem leeren Handy. Die Tests brauchen weder den Browser noch Android, nur
Flutter. Sie laufen in einer Kopie unter `~/.cache/flutterbruecke`, rund 90 MB je
Projekt; darum dauert der erste Lauf etwas länger als die nächsten. Was zwei
Wochen lang niemand braucht, räumt das Kit dort selbst weg.

**Das Kit bedient die App selbst (App-Probe).** Das Kit probiert
deine App aus, bevor du es tust, auf einem unsichtbaren Handy. Es drückt jeden
Knopf, setzt jeden Haken, wischt, geht zurück, startet die App neu und tippt in
jedes Feld etwas Übliches, dann nichts, nur Leerzeichen, sehr langen Text, eine
Zahl, ein falsches Datum. Es drückt auch, bevor die App ihre Daten geladen hat,
und es hält das Handy quer. Das dauert 10 bis 50 Sekunden, je nachdem, wie viel
deine App kann, höchstens anderthalb Minuten, und braucht das Modell nicht. Als
Fehler zählt:

- Die App stürzt ab oder bleibt hängen.
- Was du eingetragen hast, ist nach dem nächsten Start weg.
- Was die App vor dieser Kaskade gespeichert hat, ist danach nicht mehr da.
- Die Seite zeigt nicht, was sich geändert hat: Du tippst einen Titel ein, und
  „Eintragen“ bleibt gesperrt; oder du setzt einen Haken, und er erscheint erst,
  wenn du das Handy drehst.
- Du tippst schnell zweimal auf „Eintragen“, dein Handy speichert langsam, und die
  Aufgabe steht zweimal da.
- Etwas passt nicht auf den Bildschirm.

Ob die App richtig rechnet und schön aussieht, prüft die Probe nicht; dafür gibt
es die Tests, Harry, Marv und dich. Was du selbst eingetragen hast, fasst sie nie
an. Von selbst läuft sie in jeder Kaskade nach dem Bau, als erster Schritt von
Harry, noch einmal, wenn Frank dort alles behoben hat, und nach jedem
Frank-Fix. Im Terminal steht dann etwa:

```text
App-Probe: 11 Ansichten, 171 Durchgänge in 12 s, 1 Fehler (Kit-BL-657)
Absturzprobe: Fund HM-1: hauptseite.dart: Bevor die App geladen hat, stürzt sie ab: „Eintragen“ drücken
```

Zu jedem Fund schreibt das Kit selbst den Test, der ihn zeigt, und Frank behebt
ihn wie jeden anderen. Willst du selbst nachsehen, fährst du im Ordner des
Projekts:

```bash
python3 team/werkbank/werkbank.py absturzprobe; echo "Exit $?"
```

`Exit 0` heißt: kein Fehler. Bei `Exit 6` steht zu jedem, was der Mensch sieht
und wie man dahin kommt, so:

```text
- hauptseite.dart: Bevor die App geladen hat, stürzt sie ab: „Eintragen“ drücken (mittel). Dart bricht ab: …
  Nachstellen: Die App starten, auf dem Gerät liegt noch nichts; das Gerät antwortet noch nicht, die App lädt
  → In das Feld „Neues ToDo“ „Milch kaufen“ eintippen → „Eintragen“ drücken → Warten, bis die App geladen hat
```

Eingetragen ist damit noch nichts. Sag dem Berater, was du behoben haben willst,
dann legt er mit den Zeilen `Probe: …`, die darunter stehen, einen Frank-Fix an
(Abschnitt 6). Bei `Exit 3` fehlt Flutter, oder es gibt noch keine App.

**Dieselbe Probe läuft schon beim Planen.** `plan` setzt die App aus seinen
Vorlagen zusammen und bedient sie, bevor etwas gebaut ist. Findet das Kit einen
Fehler, schreibt das Modell die Stelle gleich neu, und die Probe läuft noch
einmal. Im Terminal steht dann etwa:

```text
werkbank: plan: Das Kit bedient die App aus den Vorlagen, rund eine halbe Minute
werkbank: plan: App-Probe: 12 Ansichten, 312 Durchgänge in 23 s, 1 Fehler (Kit-BL-675)
08:31:02 INFO    [plan] app-5, Versuch 1: ok, 41 s, 2300 Token (davon 1500 Denken), …
werkbank: plan: App-Probe: 11 Ansichten, 340 Durchgänge in 22 s, kein Fehler (Kit-BL-675)
```

So kommt der Fehler gar nicht erst in deine App. Bleibt einer übrig, hält der
Plan deswegen nicht an: Die Probe nach dem Bau findet ihn wieder, und Frank
behebt ihn. Was behoben ist, steht im Plan ganz unten unter „Annahmen“. Zu tun
hast du dabei nichts.

**Das Wissen für Flutter und die Regeln im Bau.** Wie das Team in Flutter
programmiert, steht in dreizehn Karten (`python3 team/werkbank/werkbank.py wissen
flutter`): Gerüst, Zustand, Reiter (mehrere Listen), Eingaben, Dialoge,
Oberfläche, Speicher, Weitergeben, Logik, Fehler, Fallen, Code-Stil und Tests.
`bau` prüft jede Stufe nach festen Regeln und mit dem Prüfer von Dart: Bringt sie
etwa ein `print` neu hinein, einen Knopf, der nur ein Bild zeigt und nicht sagt,
was er tut, oder einen verschluckten Fehler, scheitert der Versuch, und das
Modell sieht Zeile und Regel, etwa
„dartguete src/oberflaeche/aufgaben_seite.dart: Zeile 38: DART02 print und
debugPrint bleiben nicht im Code: Der Mensch sieht die Konsole nicht“. Ein
Werkzeug brauchst du dafür nicht; was fehlte, bringt Flutter mit.

### Flutter und Android: virtuelles Handy, eigenes Handy, alles wieder entfernen

Den Weg zum virtuellen Handy ist am 2026-12-28 der Erste ganz gegangen, unter
Debian; die Zahlen unten sind seine. Ein eigenes Handy am Kabel hat beim Bau des
Kits noch niemand probiert, dieser Teil folgt den Anleitungen von Flutter und
Google. Sieht ein Fenster bei dir anders aus oder geht ein Schritt nicht, kopier
dem Berater, was du siehst.

Wann du damit anfängst, ist egal, auch während eine Kaskade läuft: Das virtuelle
Handy braucht deine Grafikkarte in der Regel nicht. Nur mit 16 GB Arbeitsspeicher
warte lieber, bis sie fertig ist.

| Was du brauchst | Wie viel |
|---|---|
| Platz in deinem Ordner | etwa 20 GB |
| aus dem Netz | etwa 7 GB; bei 50 Mbit/s sind das gut 20 Minuten |
| Arbeitsspeicher | 16 GB, so nennt es Google; das virtuelle Handy nimmt davon etwa 5 GB |
| Zeit | etwa eine Stunde, meist lädt der Rechner allein |
| root | in der Regel nicht: Alles liegt in deinem Ordner |

**Ein Befehl führt dich.** Er sieht nach, was fehlt, und nennt dir immer nur den
nächsten Schritt. Du machst ihn und fährst den Befehl wieder, im Ordner des
Projekts:

```bash
python3 team/werkbank/werkbank.py android; echo "Exit $?"
```

`Exit 46` heißt: Ein Schritt ist für dich, er steht darüber. `Exit 0` heißt: Das
virtuelle Handy startet. Bei `Exit 1` startet es nicht; kopier dem Berater, was
da steht. Der Befehl lädt nichts, installiert nichts und nimmt keine Lizenz für
dich an. Das sind die Schritte, alle Fenster von Android Studio sind auf
Englisch:

**1. Android Studio laden.** Öffne `https://developer.android.com/studio` und
klick auf „Download Android Studio“. Google zeigt dir seine Bedingungen; lies
sie, stimm zu und speichere die Datei für Linux (1,6 GB) in deinen Downloads.

**2. Auspacken**, ohne root in deinen Ordner. Flutter sucht es genau dort:

```bash
tar -xf ~/Downloads/android-studio-*linux*.tar.gz -C ~; echo "Exit $?"
```

**3. Einmal starten.** Das Terminal bleibt belegt, solange es läuft:

```bash
~/android-studio/bin/studio
```

Beim ersten Mal kommt ein Assistent. Alte Einstellungen übernimmst du nicht
(„Do not import settings“). Ob Google Zahlen über die Benutzung bekommt,
entscheidest du („Don't send“ heißt nein). Dann „Next“, „Standard“, „Next“. Auf
der Seite „License Agreement“ stehen links mehrere Lizenzen; lies jede, nimm sie
an („Accept“) und klick auf „Finish“. Nach dem Laden bleibt das Fenster „Welcome
to Android Studio“ stehen.

**4. Die fehlenden Teile laden.** Klick dort auf „More Actions“, dann auf „SDK
Manager“, und kreuz an, was dir der Befehl nennt:

| Reiter | Ankreuzen |
|---|---|
| „SDK Platforms“ | die Zeile mit API Level 36 (oder 36.0, nicht 36.1) |
| „SDK Tools“ | Android SDK Build-Tools, Android SDK Command-line Tools (latest), Android Emulator, Android SDK Platform-Tools, CMake, NDK (Side by side) |

Dann „Apply“, „OK“ und am Ende „Finish“.

**5. Die Lizenzen annehmen.** Android will jede Lizenz auch im Terminal
bestätigt haben. Lies sie und tippe je Lizenz `y` und die Eingabetaste:

```bash
flutter doctor --android-licenses; echo "Exit $?"
```

Dabei steht auf Englisch ein Tipp von Google: „we strongly recommend running
android init“. Den brauchst du nicht. `android init` legt in jedes KI-Programm,
das es auf deinem Rechner findet, eine lange Anleitung von Google, auch in
solche, die mit diesem Projekt nichts zu tun haben. Damit lädt ein Modell selbst
Pakete und baut Apps anders auf als dein T.E.A.M. Das Nützliche daran, auf dem
Handy nachzusehen, kann das Kit selbst (weiter unten).

**6. Ein virtuelles Handy anlegen.** Hat Android Studio in Schritt 3 schon eins
angelegt, ein „Medium Phone“, überspringt der Befehl diesen Schritt. Sonst in
„Welcome to Android Studio“: „More Actions“, dann „Virtual Device Manager“, dann
das Plus. Wähl ein Handy, etwa „Medium Phone“, und „Next“. Als „System Image“
nimmst du das empfohlene; das Zeichen zum Laden daneben holt es (gut 2 GB). Alles
andere lässt du, wie es ist. Zum Schluss „Finish“.

**7. Starten.** Sind alle Haken da, startet der Befehl das virtuelle Handy. Sein
Fenster kommt nach ein paar Sekunden; beim ersten Mal dauert es ein, zwei
Minuten, bis es bedient werden kann. Android Studio kannst du schließen. Die App
öffnest du dann wie immer:

```bash
python3 team/werkbank/werkbank.py app; echo "Exit $?"
```

Das erste Mal lädt Flutter dafür noch gut ein GB und baut lange, das dauert
leicht zehn Minuten; danach geht es schnell. Ist das Handy noch nicht so weit,
wartet der Befehl. Ausschalten tust du es, indem du sein Fenster schließt; beim
nächsten Mal startet es `werkbank.py android` wieder.

Die App bleibt auf dem Handy. Du kannst sie dort auch über ihr Symbol öffnen,
ohne Terminal; hat sich der Code geändert, zeigt sie so aber noch den alten
Stand. Den neuen bringt `werkbank.py app`.

**Dein Berater sieht selbst nach.** Geht auf dem Handy etwas nicht, musst du ihm
nichts abschreiben und nichts fotografieren. Lass die App offen und sag ihm in
deinen Worten, was los ist, etwa: „Ich habe zweimal auf Eintragen getippt, und
jetzt ist alles rot.“ Er fährt dann diesen Befehl, du kannst es auch selbst:

```bash
python3 team/werkbank/werkbank.py handy; echo "Exit $?"
```

Das dauert ein paar Sekunden und sieht etwa so aus:

```text
Das zeigt die App auf dem virtuellen Handy, von oben nach unten:
  Text      „Meine Aufgaben“
  Feld      „Neue Aufgabe“, leer
  Knopf     „Eintragen“
  Knopf     „Milch kaufen“
  Kästchen  an
  Knopf     „Löschen“
Ein Bild davon liegt in notizen/handy.png.

Diese Fehler hat die App seit ihrem letzten Start gemeldet:
  13:48:58  The following StateError was thrown while handling a gesture: (2-mal)
            Bad state: No element
            Stelle: _AufgabenSeiteState._eintragen (src/oberflaeche/aufgaben_seite.dart:51:25)
```

Er sieht nur hin: Er tippt nichts an und ändert nichts. Er liest nur deine App,
auch auf deinem eigenen Handy; liegt etwas anderes vorn, sagt er das und liest es
nicht. Das Bild bleibt auf deinem Rechner und kommt nicht in git. Die Fehler
merkt sich das Handy, bis du es ausschaltest, auch wenn die App ganz abgestürzt
ist oder du sie über ihr Symbol geöffnet hattest. `Exit 1` heißt: Es läuft kein
Handy, oder die App ist nicht darauf.

**Dein eigenes Handy.** Die Schritte 1 bis 5 brauchst du auch dafür, 6 und 7
nicht. Am Handy schaltest du einmal das USB-Debugging ein:

1. Einstellungen, „Über das Telefon“ (bei Samsung „Telefoninfo“, dann
   „Softwareinformationen“): Tipp siebenmal auf „Build-Nummer“.
2. Einstellungen, „System“, „Entwickleroptionen“ (bei Samsung ganz unten in den
   Einstellungen): Schalt „USB-Debugging“ ein.
3. Steck das Handy mit einem Kabel an. Es fragt, ob dieser Computer darf; tipp
   auf „Zulassen“.
4. Starte die App wie oben mit `werkbank.py app`. Sie öffnet sich auf dem Handy
   und bleibt danach dort, auch ohne Kabel; es ist die Fassung zum Ausprobieren
   und darum etwas langsam.

Brauchst du es nicht mehr, schalt das USB-Debugging wieder aus: Wer das
entsperrte Handy an ein Kabel hängt, kommt sonst leichter an deine Daten.

**Wenn es hakt.**

| Du siehst | Das hilft |
|---|---|
| Der Befehl nennt das BIOS | Dein Prozessor darf virtuelle Handys nicht beschleunigen. Starte neu, drück beim Start Entf oder F2 und schalt die Virtualisierung ein (bei Intel VT-x, bei AMD SVM). Geht das nicht, nimm dein eigenes Handy; ist es angesteckt, macht der Befehl ohne diesen Schritt weiter. |
| „Das virtuelle Handy ist abgestürzt“ | Das liegt nicht an deiner App. Darunter stehen zwei Zeilen: Mit der ersten startest du es neu, mit der zweiten nimmst du so lange den Browser. Stürzt es ab, wenn du die App über ihr Symbol öffnest, stammt sie von einer älteren Fassung des Kits: Starte sie einmal mit `werkbank.py app`, das Kit stellt sie dabei um. |
| Es kommt kein Fenster | Warte eine Minute, beim ersten Mal dauert es. Kommt dann keins, starte es in Android Studio („Virtual Device Manager“, das Dreieck neben deinem Handy); klappt es auch dort nicht, steht da, warum. Kopier das dem Berater. |
| Das virtuelle Handy startet nicht und nennt den Platz | Es will mindestens 5 GB frei haben. |
| Das Bild flackert oder ruckelt | Im „Virtual Device Manager“ bei deinem Handy auf die drei Punkte, „Edit“, „Additional settings“, und bei „Graphics acceleration“ einen anderen Eintrag nehmen. Ist er grau, geht es bei diesem Handy nicht. |
| Das lokale Modell startet nicht, während das virtuelle Handy läuft | In der Regel stören sich beide nicht: Das Handy rechnet ohne die Grafikkarte. Sieh mit `nvidia-smi` nach, ob es doch Speicher auf der Karte belegt (`qemu-system`); dann schließ es für den Lauf. |
| Dein eigenes Handy wird nicht erkannt | Nimm ein anderes Kabel; manche laden nur. |

**Alles wieder entfernen.** Überleg zuerst, was weg soll. Root brauchst du für
nichts davon; kopier immer nur eine Zeile.

*Nur ein virtuelles Handy*, das macht einige GB frei: im „Virtual Device
Manager“ bei deinem Handy auf die drei Punkte, dann „Delete“.

*Android ganz*: Android Studio, seine Teile und alle virtuellen Handys. Deine
Projekte bleiben, und im Browser laufen deine Apps weiter:

```bash
rm -r ~/android-studio; echo "Exit $?"
```

```bash
rm -r ~/Android ~/.android; echo "Exit $?"
```

```bash
rm -r ~/.config/Google/AndroidStudio* ~/.cache/Google/AndroidStudio* ~/.local/share/Google/AndroidStudio*; echo "Exit $?"
```

Steht da `No such file or directory` und `Exit 1`, gab es einen der Ordner
nicht; das ist gut so. In `~/.gradle` liegt, was Android zum Bauen geladen hat,
oft mehrere GB. Benutzt du sonst kein Programm, das mit Gradle baut, kann auch
das weg:

```bash
rm -r ~/.gradle; echo "Exit $?"
```

*Flutter ganz*, nur wenn du kein Projekt damit mehr hast; ohne Flutter laufen
auch die Tests nicht:

```bash
rm -r ~/develop/flutter ~/.pub-cache; echo "Exit $?"
```

```bash
rm -r ~/.config/flutter ~/.dart-tool ~/.dartServer ~/.cache/flutterbruecke; echo "Exit $?"
```

Zuletzt öffnest du `~/.bashrc` mit `codium ~/.bashrc`, löschst die Zeile mit
`develop/flutter/bin` und speicherst.

### Ein Projekt in PowerShell: ein Programm für das Terminal

Antwortest du auf Frage 2 mit `powershell`, baut das Team ein Programm, das du
im Terminal startest, vor allem unter Windows, etwa ein Fahrtenbuch: Es fragt,
rechnet, zeigt Tabellen und merkt sich alles in einer Datei. Es gibt keine
Module aus dem Netz; was PowerShell 7 mitbringt, reicht. Fenster mit Knöpfen
baut das Kit in PowerShell nicht. Ob das lokale Modell PowerShell trägt, zeigte
die Probe (Abschnitt 7): zehn von zwölf Aufgaben, acht davon im ersten Versuch.

**Einmal auf der Maschine.** Du brauchst nur PowerShell 7. Unter Windows hast du
es schon, wenn du den Installer mit `pwsh` gestartet hast. Es ist nicht das
„Windows PowerShell“, das jedes Windows mitbringt; so siehst du nach:

```powershell
pwsh --version
```

Steht dort `PowerShell 7` und eine Zahl dahinter, passt es. Unter Linux geht es
auch; der Installer sagt dir, wenn dort `pwsh` fehlt.

**Was der Installer anlegt.** Zwei Dateien, die du nie von Hand änderst; ein
Update des Kits legt sie neu ab:

| Datei | Wozu |
|---|---|
| `tests/pwshbruecke.py` | die Brücke: Die Tests bleiben pytest und rufen damit den Code in PowerShell auf |
| `tests/pwshbruecke.ps1` | ihre Hälfte in PowerShell |

So sieht ein Projekt nach ein paar Kaskaden aus:

```text
src/fahrtenbuch.ps1          das Programm, das du startest
src/logik/fahrten.ps1        Rechnen, Prüfen, Sortieren, ohne Bildschirm und ohne Dateien
src/logik/anzeige.ps1        macht aus den Fahrten die Zeilen der Tabelle
src/daten/fahrten.ps1        liest und speichert die Datei mit den Fahrten
src/oberflaeche/menue.ps1    das Menü: fragt dich und zeigt die Antwort
tests/test_*.py              die Tests, je Stufe einer
```

**Das Programm ausprobieren.** Im Terminal, im Ordner des Projekts:

```powershell
pwsh src/fahrtenbuch.ps1
```

Das geht aus jedem Terminal. Lass das `pwsh` davor nicht weg: Ohne es öffnet
Windows die Datei je nach Einstellung nur im Editor oder verbietet das Skript.
Genau so steht es auch im Leitfaden der Handabnahme (Abschnitt 6, Schritt 5). Ein
Schritt darin sieht so aus; nach jeder Zeile im Kasten drückst du Enter:

> **Schritt 2 von 4**
>
> Eine Fahrt eintragen.
>
> Du tippst, nach jeder Zeile Enter:
>
> ```text
> 1
> 12,5
> Arbeit
> ```
>
> Du siehst: „Gespeichert.“

Bevor du ihn bekommst, spielt das Kit die Schritte selbst durch, in einer Kopie:
Deine Daten bleiben, wie sie sind. Siehst du trotzdem etwas anderes, antwortest
du mit B. Startet dein Programm andere Programme oder geht es ins Netz, spielt
das Kit nichts durch; dann prüft der Berater die Schritte am Code.

**Wie ein Test aussieht.** Die Tests ruft die Werkbank selbst; lesen kannst du
sie trotzdem. `rufe` ruft eine Funktion aus einer Datei, `bediene` gibt dem Menü
deine Antworten, eine nach der anderen, und `starte` startet das ganze Programm:

```python
import pytest
from pwshbruecke import PwshFehler, bediene, rufe, starte


def test_aus_kilometern_werden_meter():
    assert rufe("src/logik/eingabe.ps1", "ConvertTo-Meter", "12,5") == 12500


def test_ein_wort_ist_keine_strecke():
    with pytest.raises(PwshFehler, match="Keine Zahl: weit"):
        rufe("src/logik/eingabe.ps1", "ConvertTo-Meter", "weit")


def test_wer_im_menue_etwas_falsches_tippt_wird_noch_einmal_gefragt(tmp_path):
    lauf = bediene("src/oberflaeche/menue.ps1", "Start-Menue", str(tmp_path / "fahrten.json"),
                   eingabe=["1", "", "weit", "12,5", "Arbeit", "0"])
    assert "Keine Zahl: weit" in lauf.ausgabe


def test_das_programm_startet_und_endet(tmp_path):
    assert starte("src/fahrtenbuch.ps1", "-Pfad", str(tmp_path / "neu.json"), eingabe=["0"]).code == 0
```

Deine eigenen Daten fasst kein Test an: Jeder bekommt eine leere Datei in einem
eigenen Ordner.

**Das Wissen für PowerShell und die Regeln im Bau.** Wie das Team in PowerShell
programmiert, steht in zwölf Karten: Gerüst, Funktionen, Listen, Text, Eingaben,
Menü, Dateien, Fehler, andere Programme, Tests, Code-Stil und Fallen. `plan` gibt
dem Modell je Stufe die passenden mit. `bau` prüft danach jede Stufe nach 26
festen Regeln, ohne den Code auszuführen. PowerShell merkt viele Fehler nämlich
erst, wenn es an der Zeile ankommt, und manche gar nicht. Drei Beispiele:

| Im Code steht | Was ohne die Prüfung geschähe |
|---|---|
| ein Schalter, den ein Befehl nicht hat | Das Programm bricht mitten in der Arbeit ab |
| `[decimal]$eingabe` bei „3,5“ | Es rechnet mit 35 weiter und sagt nichts |
| `if ($betrag > 100)` | Es vergleicht nichts, sondern legt eine Datei „100“ an |

Findet das Kit so etwas, scheitert der Versuch, und das Modell sieht Zeile und
Regel. Ein Werkzeug brauchst du dafür nicht. Selbst lesen kannst du die Karten
so:

```powershell
python team/werkbank/werkbank.py wissen pwsh; "Exit $LASTEXITCODE"
python team/werkbank/werkbank.py wissen pwsh menue; "Exit $LASTEXITCODE"
```

Eine Probe, die sich selbst ausdenkt, was sie eintippt, wie bei einer Seite in
JavaScript, gibt es für PowerShell nicht; dafür prüfen Harry und Marv den Code,
und du probierst ihn bei der Handabnahme aus.
