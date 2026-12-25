[![Linux — verifiziert](https://img.shields.io/badge/Linux-verifiziert-2ea44f?style=flat-square&logo=linux&logoColor=white)](doku/einrichtung.md#belegstand)
[![Windows WSL2 — hergeleitet](https://img.shields.io/badge/Windows_WSL2-hergeleitet-dfb317?style=flat-square&logo=windows&logoColor=white)](doku/einrichtung.md#belegstand)
[![Windows nativ — im Feld gelaufen](https://img.shields.io/badge/Windows_nativ-im_Feld_gelaufen-2ea44f?style=flat-square&logo=powershell&logoColor=white)](doku/einrichtung.md#belegstand)
[![macOS — nicht belegt](https://img.shields.io/badge/macOS-nicht_belegt-9f9f9f?style=flat-square&logo=apple&logoColor=white)](doku/einrichtung.md#belegstand)

[![Version 2.13.1](https://img.shields.io/badge/Version-2.13.1-007ec6?style=flat-square)](CHANGELOG.md)
[![Regressionstests 3122](https://img.shields.io/badge/Regressionstests-3122-2ea44f?style=flat-square&logo=pytest&logoColor=white)](geteilt/tests)
[![Selbsttest 11 Stufen](https://img.shields.io/badge/Selbsttest-11_Stufen-2ea44f?style=flat-square)](bash/kit-test.sh)
[![Lizenz MIT](https://img.shields.io/badge/Lizenz-MIT-007ec6?style=flat-square)](LICENSE)

[![Lokale Modelle im Feld gelaufen](https://img.shields.io/badge/Lokale_Modelle-im_Feld_gelaufen-2ea44f?style=flat-square)](#das-local-kit-ganz-lokal-mit-cline)
[![Lokal getestet auf RTX 5060 Ti 16 GB und RTX 5080](https://img.shields.io/badge/Lokal_getestet-RTX_5060_Ti_16_GB,_RTX_5080-76b900?style=flat-square&logo=nvidia&logoColor=white)](#was-du-brauchst)
[![Modellhoster getestet: LM Studio und vLLM](https://img.shields.io/badge/Modellhoster_getestet-LM_Studio,_vLLM-76b900?style=flat-square)](#was-du-brauchst)
[![Lokales Modell geeignet: qwen3.8-27b-gsq-rco](https://img.shields.io/badge/Lokales_Modell_geeignet-qwen3.8--27b--gsq--rco-76b900?style=flat-square&logo=huggingface&logoColor=white)](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF)
[![Projekt-Stack agnostisch](https://img.shields.io/badge/Projekt--Stack-agnostisch-2ea44f?style=flat-square)](#grenzen)
[![Antrieb — Nutzen je Token](https://img.shields.io/badge/Antrieb-Nutzen_je_Token-8957e5?style=flat-square)](#der-antrieb-nutzen-je-token)
[![Modelle agnostisch](https://img.shields.io/badge/Modelle-agnostisch-8957e5?style=flat-square)](#modelle--agnostisch-aber-nicht-anspruchslos)
[![Agenten-CLI Claude Code, Codex, Cline](https://img.shields.io/badge/Agenten--CLI-Claude_Code,_Codex,_Cline-fe7d37?style=flat-square)](#grenzen)
[![Sprachen Deutsch, Englisch geplant](https://img.shields.io/badge/Sprachen-Deutsch,_Englisch_geplant-fe7d37?style=flat-square)](#grenzen)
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

Ein KI-Rollenteam für dein Software-Projekt, frisch angelegt **oder seit Jahren
gewachsen**: Es plant, baut, greift das Gebaute an, behebt, was es findet, und
rechnet ab — **Stufe für Stufe, ein Commit je Stufe**. Du tippst keinen Code.
Du sagst, **was** gebaut wird, entscheidest, wo es eine Entscheidung braucht,
und probierst aus, was fertig ist.

**Zwei Wege zum Modell, dasselbe Team:**

| | **Ganz lokal: das local kit** (`--lokal`) | Mit Claude Code |
|---|---|---|
| **Wo das Modell läuft** | Auf deiner eigenen Grafikkarte (LM Studio oder vLLM), ohne Cloud | Bei Anthropic, über die Agenten-CLI `claude` |
| **Mit wem du sprichst** | Mit dem Berater in Cline: Er klärt mit dir den Auftrag, fährt die Läufe auf deine Freigabe und fragt dich, wo du entscheidest | Mit dem Architekten in deiner Claude-Code-Sitzung |
| **Wer plant, baut und prüft** | Die Werkbank: Sie gibt dem lokalen Modell kleine, feste Aufträge und prüft jedes Ergebnis selbst | Die Rollen über `claude -p`; geplant wird in deiner Sitzung |
| **Was es kostet** | Keine USD, dafür Zeit, Strom und eine Grafikkarte mit 16 GB | Abo oder API, je Stufe im Ledger in USD |
| **Was du tust** | Sagen, was du willst; mit „Weiter.“, „ja“ oder A, B, C antworten; nach jeder Kaskade ausprobieren, was gebaut ist | Mit dem Architekten planen, dann `./vollautomatik.sh`; am Ende der Closeout |
| **Anleitung** | [Howto: ganz lokal mit Cline](doku/howto-lokal-mit-cline.md) | [doku/einrichtung.md](doku/einrichtung.md) |

Welchen Weg ein Projekt geht, legt die Installation fest; je Rolle und je Lauf
lässt er sich umstellen, **aber nie von selbst**. Der Grundsatz des Owners
dazu: „Kein Weg wechselt von selbst. Entfernt heißt im local kit openrouter, nur
auf ausdrücklichen Zuruf, nie als stiller Rückfall.“

---

## Inhalt

| Abschnitt | Worum es geht |
|---|---|
| [Die sechs Rollen](#die-sechs-rollen) | Wer im Team was tut — und das Prinzip *Finder ≠ Fixer* |
| **[Das local kit](#das-local-kit-ganz-lokal-mit-cline)** | **Ganz lokal mit Cline: was du brauchst, der Schnellstart, eine Kaskade Schritt für Schritt, der Berater, die Befehle, was belegt ist** |
| [Mit Claude Code](#mit-claude-code) | Der klassische Weg: Installation, die ersten Schritte, Bestandsprojekte, Befehle und Exit-Codes |
| [Warum es so gebaut ist](#warum-es-so-gebaut-ist) | Nutzen je Token, weniger Weisung ohne Kontrollverlust, Modelle |
| [Aufbau des Kits](#aufbau-des-kits) | Welche Datei wo liegt — im Kit und im Zielprojekt |
| [Der Rückkanal Feld → Kit](#der-rückkanal-feld--kit) | Wie ein Fund am Kit zurückkommt — und warum der Mensch sendet |
| [Herkunft](#herkunft) | Woher der Code kommt und wo er scharf gelaufen ist |
| [Grenzen](#grenzen) | Was belegt ist und was ausdrücklich nicht |
| [Dokumentation](#dokumentation) | Welche Datei du wann liest |
| [Lizenz](#lizenz) | MIT |

---

## Die sechs Rollen

Sechs KI-Rollen unter der Regie **eines** Menschen. Auf beiden Wegen sind es
dieselben, mit denselben Auflagen:

| Rolle | Aufgabe | Darf Produktivcode ändern? |
|---|---|---|
| **Der Architekt** | plant die Kaskade, schreibt die Abnahmetests vor, macht den Abschluss | nur im Ausnahmefall |
| **Ralph** | baut den Plan Stufe für Stufe, ein Commit je Stufe | ja |
| **Harry** | Red Team Security — greift an, fixt nicht | **nein** |
| **Marv** | Red Team Chaos — bricht Dinge, fixt nicht | **nein** |
| **Frank** | behebt die Funde, mit einem Test, der den Fehler erst rot zeigt | ja |
| **Axel** | Forensiker: ermittelt, wenn Frank scheitert | **nein** |

Tragendes Prinzip: **Finder ≠ Fixer.** Wer einen Fehler findet, behebt ihn nicht
selbst — das macht Frank. Jede Übergabe läuft über das **Beutebuch** und bleibt
nachvollziehbar. Eine **Kaskade** ist ein Arbeitspaket des Teams: ein Auftrag,
ein Plan mit meist 3 bis 5 Stufen, Bau, Angriff, Fixes, Abschluss.

---

## Das local kit: ganz lokal mit Cline

**Das ganze Team auf deiner eigenen Grafikkarte.** Plan, Bau, Prüfrollen, Fixes
und Abschluss laufen mit einem lokalen Modell; es geht nichts in eine Cloud,
und gebucht werden 0 USD. Du sprichst nur mit dem **Berater**, einem Modell in
[Cline](https://cline.bot), das dein Projekt liest und dich führt. Gebaut und
geprüft wird in der **Werkbank** (`team/werkbank/`): Sie gibt dem Modell kleine,
feste Aufträge und prüft jedes Ergebnis selbst — Tests, `shellcheck` oder
`ruff`, ein Commit je Stufe —, statt einer Agenten-CLI zu vertrauen.

Für wen: für alle, die ein Programm bauen lassen wollen, ohne selbst zu
programmieren, und ohne dass ihr Code oder ihre Fragen das eigene Rechenzentrum
verlassen. **Technisches musst du nicht formulieren**: Der Berater fragt mit
A, B oder C, seine Empfehlung zuerst, und Nummern von Funden, Status oder
Commits musst du nie kennen. Was er technisch klären muss, klärt er mit den
Stützen des Kits, die den Stand ohne Modell nachrechnen.

### Was du brauchst

| Was | Belegt mit |
|---|---|
| Linux mit bash, git und Python 3.11 oder neuer | Debian |
| Eine Grafikkarte mit 16 GB; der Bildschirm hängt am Mainboard, nicht an der Karte | RTX 5060 Ti 16 GB, RTX 5080 |
| Einen Modellhoster mit lokalem Server | LM Studio (`lms`), vLLM |
| Ein Modell, das trägt | [`qwen3.8-27b-gsq-rco`](https://huggingface.co/ISTA-DASLab/Qwen3.8-27B-GSQ-RCO-GGUF), mit 72K-Fenster für Berater und Plan, dazu eine Turbo-Fassung mit 44K (Owner, 2026-12-11) |
| VSCodium mit der Erweiterung Cline, das Terminal am besten in tmux | Cline 4.1.28 |
| Für ein Produkt in Bash `shellcheck`, in Python `ruff` | beide im Bau geprüft |

Hoster, Adresse, Schlüssel und Modell stellt `werkbank.py einstellen` je Rechner
ein, nie im Repo. Die Karte trägt **immer nur ein Modell**: Während ein Lauf
das Modell braucht, gibt der Berater es ab und nimmt es danach wieder.

**Sprachen des Produkts** sind **Python, Bash, JavaScript und PHP** (eine Seite im
Browser in HTML, CSS und JavaScript, ohne Pakete, `BL-395`; Seiten, die PHP auf
dem Server baut, mit einer Datenbank in MariaDB, `BL-582`), jede mit Karten im
Wissen je Sprache, die das Modell beim Planen bekommt (`werkbank.py wissen bash`).
Für Python gibt es auch Karten zu sqlite und zu REST, als Server und als Abruf,
nur mit der Standardbibliothek (`BL-534`, `BL-535`). Die Tests eines Projekts in
PHP bekommen eine eigene Datenbank auf einem Server von MariaDB zum Wegwerfen;
die des Menschen fasst kein Test an. Jede weitere Sprache kommt erst nach einer
Probe mit dem lokalen Modell (`werkbank.py probe`, `BL-394`): als Nächstes
Dart/Flutter, zuletzt PowerShell auf der Windows-Maschine (`BL-396`, `BL-387`).

### Schnellstart

```bash
git clone https://github.com/maxron84/team-kit.git ~/Projects/team-kit
mkdir -p ~/Projects/mein-projekt && cd ~/Projects/mein-projekt && git init && git commit --allow-empty -m "init"
bash ~/Projects/team-kit/bash/install.sh ~/Projects/mein-projekt --lokal --nur-bash
```

Der Installer fragt vier Dinge: Zweck, Sprache, Technik und Auslieferung (Enter
nimmt den Vorschlag). Den Rest legt er selbst fest, stellt alle sechs Rollen auf
`lokal`, fährt einen Selbsttest und committet die Einrichtung. Dann startest du
den Berater im Terminal des Projekts:

```bash
python3 team/werkbank/werkbank.py consultant
```

Er lädt das Modell, startet einen Vermittler auf `127.0.0.1:1235` und nennt die
Einstellungen für Cline. In Cline beginnst du eine neue Aufgabe, etwa mit
„Hallo, wo stehen wir?“. Jeden Schritt dazwischen, mit allen Werten, beschreibt
das **[Howto](doku/howto-lokal-mit-cline.md)**, vom leeren Ordner bis zur
ersten fertigen Kaskade.

Was `--lokal` zusätzlich ins Projekt legt: die Werkbank unter `team/werkbank/`
samt ihren Tests und den Karten je Sprache, eine kurze `AGENTS.md` statt der
`CLAUDE.md` (Cline liest sie in jeder Anfrage), unter `.clinerules/` das
Briefing des Beraters und Hooks, über die Cline ihn startet, wenn er nicht
läuft, dazu `werkbank.toml` und `/notizen/` in der `.gitignore`.

### Wer was macht

| Wer | Wo | Was |
|---|---|---|
| **Du** | in Cline und im Terminal | Sagst, was du willst, und antwortest mit „Weiter.“, „ja“ oder A, B, C. Nach jeder Kaskade probierst du aus, was gebaut ist. |
| **Der Berater** | Cline in VSCodium, im Ordner deines Projekts | Schreibt mit dir den Auftrag, fährt auf deine Freigabe die Läufe, beantwortet mit dir die Fragen des Abschlusses und legt dir das Ausprobieren vor. Produktivcode und Tests ändert er nie. |
| **Die Werkbank** | im Terminal des Beraters | Plant, baut und prüft mit dem lokalen Modell, je Aufgabe ein kleiner Auftrag, je Ergebnis eine Prüfung ohne Modell. |
| **Die Rollen** | im Loop des Kits | Der Architekt plant und schließt ab, Ralph baut, Harry und Marv suchen Fehler, Frank behebt sie, Axel ermittelt. |

### Eine Kaskade, Schritt für Schritt

Eine Kaskade baut **eine** Fähigkeit des Produkts, meist in 3 bis 5 Stufen.
Wo du gerade stehst, sagt jederzeit `python3 team/werkbank/werkbank.py stand`;
der Berater fährt es vor jedem Schritt und richtet sich danach.

| Schritt | Was passiert | Was du tust |
|---|---|---|
| **1. Auftrag** | Der Berater schreibt mit dir den Auftrag: was gebaut wird, deine Entscheide wörtlich, die Schnittstelle. Ideen für später sammelt er als Skizzen in der Roadmap. | Erzählen, was du willst; Rückfragen mit A, B oder C beantworten |
| **2. Plan** | Das Modell schneidet die Stufen und schreibt je Stufe einen Abnahmetest, der vor dem Bau rot ist; die Aushärtung prüft den Plan und schreibt die Sequenz. | Den Lauf freigeben |
| **3. Bau** | Ralph baut Stufe für Stufe, Harry und Marv greifen an, Frank behebt, Axel ermittelt. Danach läuft die ganze Suite, und der Abschluss legt seine Fragen an. | Nichts; der Berater meldet sich |
| **4. Abschluss** | Der Berater beantwortet die Fragen des Abschlusses mit Belegen, das Modell schreibt zehn Sätze „Für Menschen“, die Kosten werden gebucht. | Offene Punkte mit A, B oder C entscheiden |
| **5. Ausprobieren** | Hat die Kaskade am Programm etwas geändert, legt dir der Berater kurze Schritte vor: je einen Befehl für dein Terminal und was du sehen sollst. Das Programm startest nur du. | Ausprobieren, dann **A** (passt), **B** (etwas stimmt nicht, ein Satz dazu) oder **C** (später) |

Mit B steht dein Satz wörtlich im nächsten Auftrag, und die nächste Kaskade
behebt, was du gefunden hast. Mit C fragt dich das nächste Ausprobieren für
beide Kaskaden zusammen. **Erst nach deiner Antwort beginnt die nächste
Kaskade** — hat sie schon begonnen, aber noch nichts gebaut, wartet sie.

### Der Berater fährt selbst — auf deine Freigabe

Bevor ein Lauf ansteht, sagt dir der Berater in einem Satz, wo die Kaskade steht, was der Lauf tut und wie
lange er etwa dauert. Dann fragt er dich:

> **Soll ich den Befehl selbst im Terminal fahren?**
> - **A** — ja, und die Kaskade weiter bis zum Ende; ich halte nur an, wenn ich dich brauche.
> - **B** — ja, nur diesen Lauf.
> - **C** — nein, du fährst ihn selbst.

Mit A oder B fährt sein Vermittler die Zeile im Terminal des Beraters, als
hättest du sie getippt, mit „Exit N“ am Ende; du musst nichts kopieren und
nichts beenden. **Strg+C** dort hält nur den Lauf an, und der Berater fragt
dich, wie es weitergeht. Ohne deine Antwort A, B oder „ja“ startet das Kit
keinen Lauf, und nach einem Halt fährt derselbe Befehl erst nach deiner neuen
Antwort. Mit C fährst du selbst: dann vorher den Berater mit Strg+C beenden,
denn das Modell kann immer nur einer nutzen. Selbst fahren gibt es unter Linux.

Vor jeder Antwort des Beraters stehen Datum und Uhrzeit, etwa `17.12. 18:05`:
Cline zeigt keine, darum setzt sie der Vermittler davor. Das Modell sieht sie
nicht. `WERKBANK_BERATER_ZEIT=aus` schaltet sie ab.

Beendest du den Berater (Strg+C in seinem Terminal), entlädt das Kit sein
Modell und stoppt den Server von LM Studio, wenn es ihn gestartet hat. Deine
nächste Nachricht startet ihn wieder; dann sagt ihm das Kit, wie LM Studio
bis eben war und von wann bis wann es aus war, bis zum nächsten Lauf mit jeder
Anfrage (`BL-518`, `BL-523`). LM Studio steuert nur das Kit, nie der Berater.

Nach 30 Minuten ohne Anfrage beendet sich der Berater selbst, wie mit
Strg+C: Das Kit entlädt sein Modell und stoppt den Server, den es gestartet
hat. Deine nächste Nachricht startet ihn wieder.

### Was das Kit für den Berater nachrechnet

Ein lokales Modell vergisst, rät und dreht sich im Kreis — darum hängt nichts
an seinem Gedächtnis. Die **Stützen ohne Modell** rechnen den Stand aus Git,
Protokoll und Beutebuch nach, und der Berater richtet sich nach ihnen:

- **`stand`** nennt die Kaskade, jeden Schritt und, wo einer ansteht, die Zeile
  für den Lauf; nach einem Halt die Ursache, nach einem Update des Kits den
  Neustart. Nach jedem Neustart des Beraters bekommt er den Hinweis, zuerst
  `stand` zu fahren.
- **`fakten`** belegt jede Antwort des Abschlusses; geschrieben wird nur, was
  belegt ist. Eine Vermutung kommt mit der Empfehlung, sie nicht weiter zu
  verfolgen.
- **Behobene Funde** erkennt das Kit selbst: Franks Test ist rot beim Auftrag
  und grün seit dem Fix. Der Fund geht auf deine Antwort auf „überholt“, und
  Franks Test wird Regressionstest.
- **Hinfällige Aufträge:** Meldet `plan`, eine Stufe bringe nichts Neues,
  prüft der Berater zuerst, ob das Verhalten schon steht. Ein Auftrag, der auf
  einer Vermutung ohne roten Test beruht, wird vor dem Plan geprüft.
  `werkbank.py verwerfen <auftrag>` nimmt einen hinfälligen Auftrag zurück; die
  Nummer seiner Kaskade bleibt vergeben, und umbenannt wird keine. Ein Auftrag, den `plan` ablehnen
  würde, fällt schon in `stand` auf.
- **Alte Tests im Plan:** Gleich nach dem Entwurf fährt `plan` die vorhandenen
  Tests gegen jede Stufe. Macht ein Entwurf einen davon rot, bekommt das Modell
  eine Runde, das zu richten; was rot bleibt, nennt ein Halt für alle Stufen auf
  einmal, mit dem Grund. Als geändert gilt ein alter Test nur, wenn der Auftrag
  genau diese Änderung verlangt.
- **Was git kennt:** Die Tests des T.E.A.M. laufen in einer Kopie mit dem, was
  git kennt, im Plan, im Bau und in der vollen Suite. Was dein Programm beim
  Ausprobieren im Projektordner anlegt, stört sie nicht, und der Berater
  löscht es nicht.
- **Ausprobieren:** `handabnahme` legt die Datei an und sagt dem Berater, was
  die Kaskaden seit dem letzten Mal zusagen und wie er es dir vorlegt. Die
  Schritte rufen dein Programm, wie du es benutzt; das Kit prüft sie, bevor du
  sie siehst.
- **Nichts still:** Ein Fehler am Kit geht mit `./kit-melden.sh` ans Kit, und
  eine geänderte Kit-Datei nennen Startprüfung und `team-status`.

### Die Befehle des local kit

Die Läufe fährt der Berater auf deine Freigabe, oder du fährst sie selbst, als
fertige Zeile aus `stand`. Die Stützen fährt der Berater immer selbst; einen
ihrer Befehle gibt er dir nie zum Abtippen.

| Befehl | Wirkung |
|---|---|
| `./architekt.sh plan <auftrag> && ./architekt.sh aushaertung <plan>` | Lauf: Plan, Abnahmetests und die Sequenz der Kaskade |
| `bash <planstamm>/sequenz.sh` | Lauf: die Kaskade bauen, prüfen und abschließen; nach einem Halt fährt derselbe Befehl weiter |
| `./architekt.sh abschluss <plan>` | Lauf: das Abschluss-Doc, nachdem der Berater die Fragen mit dir beantwortet hat |
| `./team-status.sh --rollen-abschluss <N> <domäne>` | Lauf: die Kosten der Kaskade buchen, samt Commit des Ledgers |
| `python3 team/werkbank/werkbank.py stand` | Stütze: wo die Kaskade steht, der nächste Schritt und die Zeile für den Lauf |
| `python3 team/werkbank/werkbank.py fakten <plan>` | Stütze: die Belege der nächsten offenen Antwort im Abschluss |
| `python3 team/werkbank/werkbank.py handabnahme` | Stütze: das Ausprobieren nach der Buchung, mit den Schritten für dich |
| `python3 team/werkbank/werkbank.py suite` | Stütze: die Tests des Projekts, wie das T.E.A.M. sie fährt, in einer Kopie mit dem, was git kennt |
| `python3 team/werkbank/werkbank.py doppel HM-<n> --setzen` | Stütze: einen bewiesen behobenen Fund auf überholt setzen; Franks Test wird Regressionstest |
| `python3 team/werkbank/werkbank.py verwerfen <plan>` | Stütze: einen Plan wegräumen, solange keine Stufe gebaut ist; mit `<auftrag>` den ganzen Auftrag zurücknehmen |
| `python3 team/werkbank/werkbank.py fahren` | Der Berater fährt die Zeile aus `stand` auf deine Freigabe |
| `python3 team/werkbank/werkbank.py consultant` | Der Berater für Cline: ein Vermittler zum lokalen Modell; Cline startet ihn in tmux selbst |
| `python3 team/werkbank/werkbank.py einstellen` | Hoster, Adresse, Schlüssel und Modell je Rechner |
| `python3 team/werkbank/werkbank.py --hilfe` | Alle Verben der Werkbank mit ihren Exit-Codes |

**Was die Exit-Zahl eines Laufs sagt:** `0` fertig · `46` offen, an dich — am
Ende des Baus der normale Gang, der Abschluss hat seine Fragen angelegt · `42`
das Modell war nicht erreichbar, meist lief der Berater noch · `47` nicht
quittiert, ein Lauf schrieb, wo er nicht durfte · `1` ohne Ergebnis, etwa ein
Plan, dessen Prüfung rot blieb · `2` falsch bedient, es lief nichts · `130` mit
Strg+C abgebrochen. Mit „Exit N“ in Cline weiß der Berater, was zu tun ist.

### Wie das local kit entstanden ist

Die Werkbank stammt aus `Feld H`, wo ein lokales Modell ab der dritten Kaskade
einzelne Stufen baute; ihre Überführung ins Kit ist **Skizze H**, gebaut in
Wellen seit dem 2026-12-06, S1 bis S84, und seit dem 2026-12-08 im Feld, ganz
lokal mit Cline. Jede Welle steht mit Anlass, den Worten des Owners und
Nachweis in der [Übergabe](plans/uebergabe-skizze-h.md), in den
[Roadmap-Skizzen](plans/roadmap-skizzen.md) und im [CHANGELOG](CHANGELOG.md):

| Wellen | Was | Anlass |
|---|---|---|
| S1 bis S6 | Bau, Prüfrollen und Architekt über ein Programm statt über die Agenten-CLI; der Zuruf `--lokal`, `--openrouter` oder `--entfernt` für einen Lauf; die Werkbank im Kit (`install --lokal`); der Rückkanal als Pflicht | die Werkbank aus `Feld H` |
| S7 bis S15 | Der Berater in Cline, mit Briefing, `stand` und `fakten`; eine Verantwortung je Kaskade; Bash als Sprache des Produkts; Wissen je Sprache, `shellcheck` und `ruff` im Bau; `AGENTS.md` statt `CLAUDE.md` und das [Howto](doku/howto-lokal-mit-cline.md) | `Feld J`, das erste Projekt ganz lokal |
| S16 bis S23 | Die Werkbank zeigt, was sie tut; Stufen in Bash halten; der Berater verliert keine Stunden mehr an Denken; einen Fund, den ein Fix schon behoben hat, erkennt das Kit selbst | die ersten Kaskaden im nächsten Projekt des local kit |
| S24 bis S36 | Der Berater wird geführt: `stand` nennt jeden Schritt und die Zeile für den Menschen; Cline startet den Berater; Plan mit Aushärtung und die Sequenz je als ein Befehl; eine Kaskade füllt meist 3 bis 5 Stufen; die Werkbank je Rechner einstellen; die volle Suite nach dem Bau; nach einem Abbruch fährt derselbe Befehl weiter | dasselbe Projekt, Kaskade 2 bis 6 |
| S37, S39, S40 | Der Berater fährt auf Freigabe: Er fragt vor jedem Lauf mit A, B oder C (als Liste), hält nach einem Halt an und fährt die Zeile aus `stand` im selben Terminal wie von Hand | Wunsch des Owners nach Kaskade 5 |
| S38, S41 | `plan` sagt, wenn rote Tests nur nach anderen Tests rot sind und wer eine Datei im Projekt anlegt, passt diese Tests an, wenn der Auftrag sie nennt, und nennt im Plan eine Stufe, die entfiel; `stand` nennt die Entscheide neben eskalierten Funden und eine Lücke in den Nummern der Kaskaden | dasselbe Projekt, die Kaskade nach Kaskade 6 |
| S42 | Behebt eine Kaskade einen eskalierten Fund, fragt der Berater den Menschen mit A, ihn auf überholt zu setzen, und Franks Test wird Regressionstest; am Ende fragt er mit A, B, C, statt Befehle zum Abtippen zu geben | der Abschluss derselben Kaskade |
| S43 | Nach jeder Kaskade, die den Produktivcode geändert hat, probiert der Mensch aus, was gebaut ist, bevor die nächste beginnt: Der Berater legt kurze Schritte vor und fragt mit A (passt), B (etwas stimmt nicht) oder C (später) | ein Wunsch des Owners nach derselben Kaskade |
| S44 | Meldet `plan`, eine Stufe bringe nichts Neues, prüft der Berater zuerst, ob das Verhalten schon steht; eine Vermutung ohne roten Test prüft er, bevor ein Auftrag auf ihr aufbaut; `verwerfen` nimmt einen hinfälligen Auftrag zurück | der Anfang der Kaskade danach |
| S45 | Den Befehl zum Ausprobieren fährt der Berater selbst; eine zurückgenommene Kaskade behält ihre Nummer, und keine wird umbenannt; nach einem Neustart liest er zuerst den Stand | was nach dem Update auf S43 und S44 geschah |
| S46 | Vor der Frage zum Selbst-Fahren sagt der Berater, wo die Kaskade steht, was der Lauf tut und wie lange er dauert; einen Auftrag, den `plan` ablehnen würde, lässt `stand` vorher richten | ein Bild des Owners nach der ersten Handabnahme |
| S47 | `plan` prüft die alten Tests aller Stufen gleich nach dem Entwurf und gibt dem Modell eine Runde, sie grün zu halten; ein Halt sagt, woran ein Test rot ist; als geändert gilt ein alter Test nur, wenn der Auftrag genau diese Änderung verlangt | fünf Läufe von `plan` ohne Plan, für den Owner „sehr unbefriedigend“ |
| S48 | Den Hinweis nach einem Lauf trägt jede Anfrage bis zu deiner nächsten Eingabe; die Tests des T.E.A.M. sehen überall, was git kennt, auch im Bau und in der vollen Suite (`werkbank.py suite`); „Bestand rot“ nennt vorn, was rot ist; die Schritte der Handabnahme rufen dein Programm, und das Kit prüft sie | der Bau einer Kaskade: Der Berater wartete auf einen Lauf, der zu Ende war, und löschte eine Datei des Menschen |
| S49 | Vor jeder Antwort des Beraters stehen Datum und Uhrzeit; das Modell sieht sie nicht | Wunsch des Owners: „Timestamps in Cline“ |
| S50 | Startet der Berater neu, sagt ihm das Kit, wie LM Studio bis eben war; LM Studio steuert nur das Kit; was du von deinem Lauf berichtest, ist für ihn die Tatsache; die Handabnahme nimmt alles, was du nach deinem Buchstaben schreibst, und prüft, ob Schritt 1 startet | die Handabnahme einer Kaskade: Der Berater erklärte, was du sahst, mit einem Absturz, den er selbst ausgelöst hatte |
| S51 | Nach 30 Minuten ohne Anfrage beendet sich der Berater selbst, wie mit Strg+C, und lädt LM Studio nach, gilt die Frist des Kits; ein Auftrag darf einen Text wegfallen lassen; eine Meldung ans Kit nennt keinen Teil des Projektnamens, und der Berater pusht das Kit nie | der Lauf danach: Das Modell lag 37 Minuten ohne Anfrage auf der Karte, `plan` hielt an einem Text, der wegfallen sollte, und eine Meldung ging mit Teilen des Projekts ins öffentliche Repo |
| S52 | Wie LM Studio vor dem Start des Beraters war, sagt ihm jede Anfrage bis zum nächsten Lauf; nach einem Update fährt er den Lauf selbst neu, statt dir die Zeile zu geben; nach einer Verdichtung durch Cline fährt ein angehaltener Lauf erst nach deiner neuen Antwort | die Handabnahme danach: Der Berater sah den Hinweis auf LM Studio nur einmal und schnitt die nächste Kaskade auf eine falsche Ursache, gab nach einem Update die Zeile zum Abtippen, und ein angehaltener Plan lief ohne neue Antwort noch einmal |
| S53 | Der Berater stellt eine Frage je Nachricht, nur mit den Buchstaben, die es gibt; probierst du etwas aus, während LM Studio aus war, fragt er dich, was du willst, statt eine Kaskade darauf zu bauen; das Kit sagt ihm, von wann bis wann LM Studio aus war | die Handabnahme danach: drei Fragen in einer Nachricht mit „jeweils A, B oder C“, ein Versuch ohne LM Studio als Grund für die nächste Kaskade, ein Hinweis auf eine falsche Zeit bezogen |
| S54 | Beim Installieren zeigt auch die Suite der Werkbank ihren Fortschritt, wie die Regressionstests | die Installation danach: minutenlang keine Ausgabe, der Installer sah eingefroren aus |
| S55 | Das local kit installiert unter Linux nur die bash-Bahn; der Installer nennt am Ende die Bahnen, und ein Update stellt sie um: nur bash, nur pwsh oder beide; die Anleitung erklärt die Fragen des Installers mit Beispielen, für Linux und Windows | die Installation danach: In zwei Feldern lag die pwsh-Bahn, die unter Linux niemand fährt, und die Antworten für den Installer standen nur im Chat |
| S56 | Mit `--lokal` fragt der Installer nur Zweck, Sprache, Technik und Auslieferung, stellt alle sechs Rollen auf `lokal`, committet die Einrichtung selbst und nennt am Ende nur den Befehl für den Berater; die Anleitung erklärt die vier Fragen mit Beispielen, auch die Auslieferung, und wie du ein Projekt löschst, um von vorn anzufangen | die Installation danach: Die Rollen standen auf `entfernt`, die Auslieferung war ein TODO ohne Beispiel, und die Schlussmeldung nannte die Schritte für Claude Code |
| S57 | Karten für Python zu sqlite und zu REST, als Server und als Abruf, nur mit der Standardbibliothek; ein Test fährt ihre Beispiele | Wunsch des Owners für das nächste Feld: Python mit sqlite-Datenbank und Bedienung im Browser |
| S58 | Nach jeder Kaskade ein Diagramm des Programms aus dem Code: der Aufbau (Module, Aufrufe, Datenbank, REST, Dateien) und die Kaskaden; grün ist, was neu ist; die Handabnahme legt es vor | Wunsch des Owners: nach jeder Kaskade ein Diagramm, ausgebaut und vorgelegt |
| S59 | Der Berater zieht von selbst in tmux, im selben Terminal, und Cline startet ihn nur dort neu, nie in einem anderen Terminal | im Feld lief er ohne tmux, und Cline konnte ihn nach 30 Minuten Leerlauf nicht wieder starten |
| S60 | Ein neuer Einstieg in Python ohne Startblock scheitert im Bau; eine Stufe darf ihn nachtragen; `plan` nimmt eine Naht, die das Modell wie ein Paket schreibt | die Handabnahme danach: Der Aufruf tat nichts, und der Plan, der den Startblock nachtragen sollte, hielt zweimal |
| S61 | `plan` darf den Startblock in einer Stufe anlegen; der Bau verlangt ihn auch beim Ändern; ein neues `# noqa` ist ein Befund; die Handabnahme warnt vor einem Einstieg ohne Startblock; die Zeiten ohne LM Studio nur bei einem Programm mit Modell; `from src import …` richtet der Testschreiber | eine Analyse auf Wunsch des Owners: Kaskade 1 und 2 im nächsten Feld |
| S62 | Kennt Cline das Terminal des Beraters nicht (gleich nach einem Update, nach einem Neustart von VSCodium), gilt das einzige Terminal mit tmux im Projekt als seins; bei zweien rät es nicht | nach dem Update auf S61 startete Cline den Berater nicht mehr |
| S63 | Das Diagramm zeigt die Kaskaden in einer Linie und jeden Text ganz; ein Test des Modells lädt das Programm auch ohne `pythonpath`; eine Vermutung, deren Test nie lief, probiert der Berater aus, bevor er etwas empfiehlt | Kaskade 3 im Feld: das Diagramm schnitt Text ab, und drei echte Fehler blieben Vermutungen, die das Kit nicht weiter verfolgen ließ |
| S64 | Spontane Frank-Fixes: Einen Fehler, den der Mensch meldet oder den eine Vermutung zeigt, behebt Frank ohne Kaskade, mit rotem Test und Fix; zwischen zwei Kaskaden legt der Berater die ungeprüften Vermutungen vor | der Owner: Das local kit kennt noch keine spontanen Frank-Fixes, Prio 1 |
| S65 | Jeder Frank-Fix steht als eigener Kasten im Diagramm, das nach dem Fix neu entsteht; die Frage vor dem Frank-Fix spricht vom Frank-Fix; ein Fehler, der doppelt in der Datei steht, läuft nur einmal | der erste Frank-Fix im Feld: die Frage sprach von der Kaskade, und zwei Fehler wurden zweimal behoben |
| S66 | Der Commit je Fehler eines Frank-Fix sagt, wie es ausging; Tests geben `main` nur Texte, wie die Kommandozeile | die Analyse des ersten Frank-Fix: „erledigt“ stand auch bei einem eskalierten Fehler, und ein schiefer Test verbog den Code |
| S67 | Fragt ein Programm einen Dienst im Netz ab, steht seine echte Antwort im Auftrag, sonst hält `plan` an; eine Vermutung, die sich beim Ausprobieren nicht zeigt, vermerkt der Berater selbst | Kaskade 4 im Feld: Der Auftrag beschrieb die Antworten des Dienstes aus dem Gedächtnis, alle Tests waren grün, und erst die Handabnahme mit dem echten Schlüssel zeigte den Fehler |
| S68 | Der Berater sucht im Netz, über DuckDuckGo ohne Konto und Schlüssel, und zieht aus der Doku eines Dienstes die Beispielantworten, gekürzt für das kleine Fenster des Modells | Wunsch des Owners, Prio 1: „Suchmaschine und REST API Dokus finden und nutzen“; der Berater hatte keine Suchmaschine und fand die Doku nicht |
| S69 | `plan` zählt einen zitierten Text, der bleibt, wie er ist, als da; jeder neue Test wird neu geschrieben, wenn seine Attrappe Felder erfindet, die die echte Antwort nicht hat, und Harry und Marv sehen die echte Antwort | Kaskade 5 im Feld: `plan` lief dreimal, und Harry erfand eine Form der Antwort, für die Frank toten Code baute |
| S70 | Ein Frank-Fix passt auf Freigabe des Menschen einen alten Test an, den Axel als Ursache nennt; das Kit prüft je Versuch, dass sich darin nur ändert, was der Fix rot macht | Kaskade 5 im Feld: zwei Funktionen in einer Datei, aber eine ganze Kaskade, weil ein Frank-Fix keinen Test einer Kaskade ändern durfte |
| S76 | Der Frank-Fix findet die Notiz in jeder Form, die das Kit nennt; was über die Brücke zu Node hochkommt, eine Ausnahme, ein Abbruch oder ein Hängen, zählt als Fehler des Codes; das Diagramm zeigt den Aufbau für jede Sprache des Kits, in JavaScript mit Seite und Stil, in Flutter mit dem Bildschirm | Die erste Kaskade des ersten Projekts in JavaScript: Der Frank-Fix endete vor dem Lauf, ein Test, der Node abbrechen ließ, galt als kaputt, und das Diagramm zeigte nur einen Hinweis auf Python |
| S77 | Die Brücke zu Node trägt NaN, Infinity und undefined; nennt Axel den Reproducer selbst als Ursache, sagt das Kit den Weg; nach einem Halt sieht der Berater die Meldung aus dem Terminal; in der Handabnahme darf der Mensch einfügen, was er sieht, Text oder Bild; ein Diagramm ohne Neues behält sein Grün | Die zweite Kaskade des ersten Projekts in JavaScript: Ein Test zu NaN kam nie bis zum Code, Frank und Axel versuchten es umsonst, der Frank-Fix danach hielt, ohne dass der Berater den Grund sah, und der Owner wollte Text oder Bild einfügen |
| S78 | Gibt es die Seite noch nicht, probiert der Mensch in der Handabnahme die Module in Node aus; ein Strich in der Zeile funktion heißt keine Funktion; `wissen` kennt javascript als Namen für js | Die Kaskaden 3 und 4 des ersten Projekts in JavaScript: Nach einer Kaskade nur mit Logik sah der Mensch im Browser eine Liste mit einer Datei, ein Schnitt hielt an „funktion: –“, und der Berater suchte die Karten unter javascript |
| S79 | In einem Projekt in JavaScript liegen neue Dateien in Ordnern nach Aufgabe (`logik/`, `oberflaeche/`, `stil/`), und `werkbank.py ordnen` sortiert ein bestehendes Projekt einmal um, erst in einer Kopie geprüft; Berater, Plan, Marv und Testschreiber prüfen Spielstände so, wie das Programm sie erzeugt | Kaskade 5 des ersten Projekts in JavaScript: Der Owner sah alle Dateien nebeneinander in `src/`, und die Seite zeigte das Passen im echten Spiel nie, weil die Tests nur Spielstände prüften, die das Spiel nie erzeugt |
| S80 | Die Probe für PHP: zehn typische Aufgaben, geprüft mit `php -l` und Prüfskripten in PHP, ohne PHPUnit; `werkbank.py probe php` | Wunsch des Owners: PHP als nächste Sprache, im nächsten Projekt: zehn von zehn Aufgaben gelöst, acht im ersten Versuch |
| S81 | `werkbank.py ordnen` ordnet auch vor dem Plan der nächsten Kaskade und passt deren Auftrag an; der Testschreiber bekommt die Pfade des Projekts und rechnet keine Stellung im Kopf nach; `stand` nennt den Grund eines Halts ganz | Kaskade 6 des ersten Projekts in JavaScript: Vier Läufe von plan hielten in zehn Stunden, `ordnen` lief nie, sieben Antworten blieben leer |
| S82 | `starte` nimmt den Zustand, mit dem es beginnt, damit ein Test mitten im Spiel anfängt; der Testschreiber liest die Module, die die Datei der Stufe lädt, und die vorhandenen Tests derselben Funktionen; ein geänderter import lässt das Modul in der Selbstprüfung weiter laden; `stand` sagt nach einem Strg+C, was im Lauf vorher schiefging; die Notiz zu einer leeren Antwort zeigt das Ende des Denkens; der Testschreiber denkt höchstens rund vier Minuten | Der zweite Anlauf von Kaskade 6 im ersten Projekt in JavaScript: 66 Minuten, vier leere Antworten, angehalten mit Strg+C |
| S83 | `fakten` sagt, was seit dem letzten Closeout zu einer Vermutung entschieden ist, und dass die vorgemerkte Nummer eines Entwurfs nicht der Fund mit derselben Nummer ist; die Handabnahme verspricht einen seltenen Zustand nicht nach „ein paar Zügen“ | Der letzte Lauf von Kaskade 6 im ersten Projekt in JavaScript, danach abgeschlossen: Der Berater nannte eine verworfene Vermutung eingelöst, weil ein neuer Fund ihre Nummer trug; ein Passen kommt nur in jeder dritten Partie, meist kurz vor Schluss |
| S84 | Das Kit lernt PHP mit MariaDB: Seiten, die PHP auf dem Server baut, ohne Composer; die Tests bleiben pytest und rufen den Code über eine Brücke zu PHP, laden Seiten über den eingebauten Server und bekommen je Test eine leere Datenbank auf einem eigenen Server von MariaDB; acht Karten und eine eigene Mindestqualität im Bau | Wunsch des Owners für das nächste Projekt: Seiten mit einer Datenbank, „mit MariaDb statt sqlite“; die Probe davor löste zehn von zehn Aufgaben in PHP und drei von drei mit MariaDB |
| S75 | Das Kit lernt das Frontend: eine Seite in HTML, CSS und JavaScript, ohne Pakete; die Tests bleiben pytest und rufen den Code über eine Brücke zu Node, auch die ganze Seite mit ihren Klicks; neun Karten zum Nachschlagen und eine eigene Mindestqualität im Bau | Wunsch des Owners: das Frontend als nächste Sprache; die Probe davor löste zehn von zehn Aufgaben |
| S74 | Bevor das Kit eine neue Sprache lernt, prüft `werkbank.py probe`, ob das lokale Modell sie trägt: zehn typische Aufgaben mit Tests | Die nächste Sprache, das Frontend in HTML, CSS und JS: zehn von zehn Aufgaben im ersten Versuch |
| S73 | Harry und Marv sehen im Diff, welche Funktion sich geändert hat; meldet einer eine Änderung, die es nicht gab, prüft das Kit seinen Test ohne Modell am Stand vor der Kaskade, und Frank behebt dann nichts | Das Ende von Kaskade 7 im Feld: Ein Fund nannte eine alte Funktion geändert, und sein Fix entfernte richtige Fehlerbehandlung |
| S72 | Nach einem Halt gilt dein A weiter: Der Berater richtet, was er darf, sagt es dir in einem Satz und fährt weiter, bis derselbe Befehl dreimal hielt; `plan` kennt Platzhalter wie `{name}` in den Texten des Auftrags | Kaskade 7 im Feld: `plan` hielt zweimal an einem Text mit Platzhaltern, den der Code richtig schrieb, und der Berater fragte zweimal neu, ob er fahren soll |
| S71 | Harry und Marv sehen, was schon gemeldet und noch offen ist, mit der Stelle im Code, und melden es nicht noch einmal; die Belege des Closeouts nennen je Stufe die Fälle des Abnahmetests | Kaskade 6 im Feld: Von zwölf Funden waren sieben Doppel desselben Fehlers, und der Closeout nannte einen Punkt offen, den ein Test belegte |

### Was belegt ist — und was noch fehlt

**Belegt im Feld:**

- **`Feld H`**, die Herkunft der Werkbank: 42 Kaskaden bis zum 2026-12-03;
  zuletzt liefen Bau, Plan und alle Prüfrollen lokal auf einer Karte mit 16 GB.
  Dort lief am 2026-12-06 auch die erste Abnahmekaskade von Skizze H: Der Loop
  des Kits startete und quittierte beide lokalen Stufen im ersten Versuch.
- **`Feld J`**, das erste Projekt ganz lokal mit Cline: eine Kaskade, gebaut
  und abgeschlossen am 2026-12-10; danach ließ der Owner es löschen, um von
  vorn anzufangen.
- **Das nächste Projekt des local kit**, seit dem 2026-12-11: sieben Kaskaden
  gebaut und abgeschlossen. Seit dem 2026-12-15 fährt der Berater dort die
  Läufe auf Freigabe selbst; jede Welle ab S16 kam aus einer Analyse seiner
  Sitzungen.
- **Das erste Projekt in JavaScript**, ein Spiel im Browser, vom 2026-12-23
  bis zum 2026-12-25: sechs Kaskaden gebaut, vom Owner im Browser abgenommen
  und abgeschlossen; danach ließ er es löschen. Was es zeigte, kam mit S76 bis
  S79 und S81 bis S83.

**Noch nicht belegt oder offen:**

- **Windows:** `install.ps1 -Lokal` legt das local kit an, und die Suite der
  Werkbank ist unter Windows grün gelaufen. Selbst fahren gibt es nur unter
  Linux, PowerShell als Sprache des Produkts lernt die Werkbank erst
  (`BL-387`), und was die Bau-Maschine ohne `pwsh` nur blind schreiben konnte,
  steht in [plans/windows-nachweis.md](plans/windows-nachweis.md).
- **PHP mit MariaDB** ist gebaut (`BL-582`, S84); das erste Projekt damit kommt als
  Nächstes. **Weitere Sprachen**, jede erst nach einer Probe mit dem Modell:
  Dart/Flutter (`BL-396`). Dazu Karten für Deutsch, in
  denen das Modell Rechtschreibung und Ton nachschlägt (`BL-468`), ein
  zweiter Agent auf CPU und RAM (`BL-434`) und OpenCode als Alternative zu
  Cline, sobald der Owner mit Cline zufrieden ist (`BL-435`).

**Offen sind 36 Einträge** im ganzen Kit; die meisten gehören zum local kit.
Einer ist ein Vorschlag des Owners vom 2026-11-24: eine siebte Rolle, ein Coach
gegen die kognitive Schuld des Menschen (`BL-358`); vor dem Bau stehen eine
Probe von Hand und eine Skizze. Alles Abgetragene steht mit Begründung im
[Archiv](plans/backlog-archiv.md) (502 Einträge), der Rest in
[plans/backlog.md](plans/backlog.md).

---

## Mit Claude Code

Der klassische Weg: Die Rollen laufen über die Agenten-CLI (`claude -p`), der
Architekt plant mit dir in deiner Sitzung auf der starken Stufe (Default Opus),
und jeder Aufruf schreibt seinen Preis ins Ledger.

### Was das ist — und für wen

**Was das ist.** Kein Chat-Assistent und kein Autopilot, sondern ein
**Regiepult**: sechs Rollen mit harten Auflagen, ein Loop, der einen
geschriebenen Plan Stufe für Stufe abarbeitet — **ein Commit je Stufe** —, und
eine Buchführung, die hinterher zeigt, was jede einzelne Stufe gekostet hat.

**Für wen.** Für **erfahrene Entwickler** — nicht, damit sie mehr Code lesen,
sondern damit sie weniger müssen. Du entscheidest, **was** gebaut wird, und
urteilst am **Ergebnis**: Trägt die Stufe ihre Zusicherung, ist der
Red-Team-Fund echt oder Rauschen, behebt Franks Fix die Ursache oder das
Symptom, stimmt der Preis? Die Rolle dabei ist die eines **fachlich
orientierten Stakeholders**: Product Owner, Chefentwickler, Tech Lead.

**Warum „erfahren"?** Weil jede Abstraktionsschicht irgendwann klemmt. Wer den
Diff nie lesen **könnte**, kann einen Fehler des Teams nicht von einem Fehler
der eigenen Vorgabe unterscheiden. Der Unterschied ist der zwischen *„ich lese
den Diff nicht"* (Normalbetrieb, völlig in Ordnung) und *„ich könnte ihn nicht
lesen"* (die eigentliche Betriebsbedingung). Im local kit fängt diese Lücke der
Berater mit den Stützen des Kits ab; im Weg mit Claude Code liegt sie bei dir.

### Installation

```bash
git clone https://github.com/maxron84/team-kit.git ~/Source/team-kit
cd ~/Source/team-kit
bash bash/kit-einrichten.sh ~/Source/mein-projekt
```

`kit-einrichten.sh` prüft die Maschine (Bordmittel, Zeilenenden, Dateisystem,
Auth) und übergibt dann an `install.sh`. Wer die Maschine schon eingerichtet
hat, ruft den Installer direkt auf — oder, nach `--verknuepfen`, von überall
mit `bash ~/.claude/scripts/team-init.sh <zielpfad>`:

```bash
# Linux und WSL
bash bash/install.sh <zielpfad> [--nicht-interaktiv] [--update|--force]
                                [--nur-bash|--nur-pwsh|--beide-bahnen] [--lokal]
bash bash/install.sh --hilfe    # alle Optionen mit Erklärung
```

```powershell
# Windows nativ (PowerShell 7, ohne WSL)
pwsh -File pwsh\install.ps1 <zielpfad> [-NichtInteraktiv] [-Update|-Force]
                                       [-NurBash|-NurPwsh|-BeideBahnen] [-Lokal]
```

**Windows** geht denselben Weg wie Linux, aber in einer **WSL2-Distro** mit dem
Repo im Linux-Dateisystem — oder nativ mit PowerShell 7. Die ganze Routine für
beide Plattformen, mit IDE (VSCodium bzw. VS Code) und Agenten-Werkzeug, steht
in [doku/einrichtung.md](doku/einrichtung.md).

Ein Befehl, ein kurzes Aufnahme-Interview, danach liegen 340 Dateien im
Zielprojekt: der gehärtete Bau-Loop, das Read-Only Red Team, der Fixer, der
Forensiker, die Kostenmechanik, die Bootstrap-Dateien, die Bedienanleitung
`TEAM.md` und 3122 Regressionstests.

**Voraussetzungen:** Zielpfad ist ein Git-Repository, `claude` im PATH, Python
3.11 oder neuer, Auth eingerichtet (`bash bash/scripts/team-auth-setup.sh`).
Geprüft und erklärt werden sie von `kit-einrichten.sh` bzw.
`kit-einrichten.ps1`.

**Das Aufnahme-Interview.** Jede Frage kommt mit einer kurzen Erklärung, was sie
bewirkt und was ein falscher Wert kostet. Erst werden die beiden
**Schreibordner** vergeben, danach erst der Prüfumfang — so ist beim
Beantworten klar, welche Ordner dort nicht mehr hingehören.

| Frage | Default | Bedeutung |
|---|---|---|
| Projektname | Ordnername | erscheint in Berichten und Ledger |
| Ordner mit dem Programmcode | `src/` | **tabu** für Harry, Marv, Axel — und zugleich der **Prüfumfang** des Sweeps |
| Ordner für Tests | `tests/` | wo Reproducer hindürfen (bleibt **deinem** Testrunner) |
| Ordner für Pläne und Berichte | `plans/` | Kaskaden, Beutebuch, Akten, Roadmap — **Schreibzone** der Read-Only-Rollen (`BL-51`) |
| Weiterer Code (außerhalb) | *(leer)* | Code, der mitgeprüft wird, aber nicht unter dem Produktivcode-Ordner liegt (`main.py bin/`); im Bestand entscheidend (`BL-52`) |
| Prüfbefehl (Smoke-Test) | *(leer)* | **der wichtigste Wert**: Ralph schließt keine Stufe ohne ihn ab, Frank verifiziert keinen Fix; fehlt er, melden die Rollen das in jedem Prompt |
| Technik in einer Zeile | *TODO-Zeile* | eine Zeile für `CLAUDE.md`, reine Doku |
| Kostenkonten (Domänen) | `produkt` | Arbeitsstränge **dieses** Projekts; eines reicht (`BL-9`) |
| Architekt committet selbst? | `n` | sonst liefert er die Befehle zum Kopieren |

**Mit `--lokal` sind es vier Fragen** (`BL-531`): Zweck, Sprache, Technik und
Auslieferung. Den Rest nimmt der Installer mit der Vorgabe, dazu den Prüfbefehl
`python3 -m pytest -q tests`; er stellt alle sechs Rollen auf `lokal`
(`BL-529`) und committet die Einrichtung selbst. Nicht-interaktiv bleibt es bei
den neun Antworten.

**Beide Bahnen, eine Quelle.** Beide Installer erzeugen aus denselben neun
Antworten byte-identische Bäume (`kit-test.sh`, Schritt 11/11) und schreiben
beide Konfigurationen, `team.config.sh` *und* `team.config.ps1`. Default ist,
beide Bahnen zu installieren; `--nur-bash` bzw. `--nur-pwsh` wählt eine ab, und
`--update --beide-bahnen` holt sie zurück. Die Abwahl kommt vom Anwender, nie
vom Installer (`BL-147`, `BL-119`). Mit `--update` stellen die drei Schalter auch
ein bestehendes Projekt um: `--nur-bash` bzw. `--nur-pwsh` entfernt die andere
Bahn, soweit sie unverändert aus dem Kit stammt (`BL-526`). Das local kit unter
Linux installiert mit `--nur-bash` (`BL-525`).

**Ein bestehendes Projekt auf eine neue Kit-Version heben:** `--update`. Es
ersetzt **nur** die Infrastruktur (Entrypoints außer `team.config.sh`,
`team/lib.sh`, `team/redteam.sh`, `team/tools/`, `team/prompts/`,
`team/tests/`, mit `--lokal` auch `team/werkbank/`) und lässt Ledger,
Kaskadenstand, Beutebuch, CHANGELOG, `plans/`, `CLAUDE.md` und
`team.config.sh` stehen. Was die Kit-Fassung seit dem letzten Update in
`.gitignore`, Konfiguration und `CLAUDE.md` neu hat, trägt es selbst nach; die
`CLAUDE.md` geht dafür durch einen Dreiwege-Abgleich (`BL-311`, `BL-344`). Am
Ende nennt der Installer zwei `git -C`-Zeilen für den Commit, genau mit seinen
Dateien (`BL-318`).

> ⚠ **`--force` ist kein Update.** Es überschreibt auch Projektdaten:
> `.budget-ledger` wird geleert (Kostenhistorie weg), `.ralph-state` auf `1`
> zurückgesetzt (Kaskadenstand weg), das Beutebuch durch die leere Vorlage
> ersetzt (**alle Funde weg**), dazu `CHANGELOG.md`, `plans/*.md` und
> `team.config.sh`. `--force` ist nur für eine kaputte **Erst**installation
> gedacht (`BL-8`).

> **Was „Version" hier heißt.** Das Kit veröffentlicht **keine Releases**;
> ausgeliefert wird der **Quellstand** dieses Repos. Die Versionsnummer ist die
> letzte geschriebene CHANGELOG-Sektion, **2.13.1** vom 2026-08-25; seither
> steht alles unter [`[Unreleased]`](CHANGELOG.md), und der größte Strang darin
> ist das local kit. Wer ein Projekt aktualisiert, zieht **den Quellstand**,
> nicht die Marke.

### Nach der Installation

```bash
# 1. Werte prüfen
$EDITOR team.config.sh          # der EINZIGE Ort für Projektwerte
$EDITOR CLAUDE.md               # TODO-Stellen füllen

# 2. Committen — VOR dem ersten Guard-Lauf! Die zwei Zeilen dafür druckt der
#    Installer am Ende; ohne fremde Änderungen im Baum geht auch:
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
> Im Ursprungsprojekt hat das einmal die gesamte frisch gebaute
> Team-Infrastruktur gelöscht. Seitdem ist der Rollback chirurgisch — aber die
> Regel bleibt.

### In ein bestehendes Projekt

**Das T.E.A.M. kann sich in eine gewachsene Codebasis einarbeiten** — es braucht
kein leeres Repo. Das Kit legt sich **neben** deinen Code: eigene Entrypoints,
ein `team/`-Namensraum, `TEAM.md`. Deine Ordner werden nicht angefasst, dein
Testrunner bleibt deiner, und der Smoke-Test ist im Bestandsprojekt meist schon
vorhanden. Zwei Stellen liegen dort anders:

| Falle | Warum sie nur im Bestand greift | Was das Kit tut |
|---|---|---|
| **Schreibzone** (`BL-51`) | Harry, Marv und Axel dürfen Plan- und Test-Ordner schreiben. Zeigen diese auf ein belegtes `plans/` oder eine gewachsene Suite, haben die Read-Only-Rollen Schreibrecht auf Bestand — **der Guard schlägt dort nie an**. | Der Installer prüft beide Ordner, nennt die gefundenen Dateien samt Folge und bietet einen anderen Ordner an. Die harte Variante bleibt der eigene, leere Ordner (`team-plans/`). |
| **Prüfumfang** (`BL-52`) | Einstiegspunkt (`main.py`), Build- und Deploy-Skripte liegen im Bestand oft neben dem Produktivcode-Ordner und würden nie angegriffen. | Das Interview fragt danach; `TEAM_WEITERER_CODE` kommt in Scope-Zeile, eiserne Regel und Franks Fix-Auftrag. **Mitgeprüft heißt genauso tabu.** |

**Erste Kaskade im Bestand:** den Fokus auf die **Naht** zwischen Neuem und
Gewachsenem legen, nicht auf die neue Mechanik. Im Feld brachte der Naht-Fokus
fünf Funde, allesamt Wechselwirkungen; die Kaskade davor, mit Fokus auf die neue
Mechanik, fand dieselbe Fundklasse nicht (`BL-43`). Belegt ist der **Einzug**
in eine gewachsene Codebasis (`Feld C`), noch nicht ein scharfer Lauf dort.

### Betrieb

| Bash-Bahn (Linux · WSL) | pwsh-Bahn (Windows ohne WSL) | Wirkung |
|---|---|---|
| `./vollautomatik.sh` | `.\vollautomatik.cmd` | Ganze Kaskade automatisch durchfahren |
| `./halbautomatik.sh <rolle>` | `.\halbautomatik.cmd <rolle>` | Einzelnen Schritt, Entscheidung beim Menschen |
| `./fixphase.sh` | `.\fixphase.cmd` | Nur die Fix-Phase (Frank ↔ Axel) mit Lauf-Deckel, Auslauf-Bremse und Bericht (`BL-241`) |
| `./team-status.sh` | `.\team-status.cmd` | Pipeline, Beutebuch, Kaskadenstand |
| `./team-status.sh --budget` | `.\team-status.cmd --budget` | Kontostand, API vs. Abo getrennt |
| `./team-status.sh --ledger-pruefen` | `.\team-status.cmd --ledger-pruefen` | Ist für jede Kaskade alles gebucht? (Exit `4` = Warnbefunde) |
| `./team-status.sh --altlast [N]` | `.\team-status.cmd --altlast [N]` | Produktivdateien, die seit N Kaskaden in keinem Diff lagen (`BL-40`) |
| `./team-test.sh` | `.\team-test.cmd` | Regressionstests der Team-Infrastruktur (pytest) |
| `bash <kit>/bash/install.sh . --update` | `pwsh -File <kit>\pwsh\install.ps1 . -Update` | Auf eine neue Kit-Version heben, ohne Projektdaten zu ersetzen |
| `python3 team/tools/beutebuch.py list` | `python team\tools\beutebuch.py list` | Alle Funde mit Status |
| `python3 team/tools/beutebuch.py lint` | `python team\tools\beutebuch.py lint` | Prüft jeden Fundblock auf das, was die Fixphase auswertet (`BL-254`) |
| `./kit-melden.sh neu --titel "…"` | `.\kit-melden.cmd neu --titel "…"` | Fund **am Kit** melden (`BL-153`), siehe [Rückkanal](#der-rückkanal-feld--kit) |
| `python3 team/tools/zitat_lint.py` | `python team\tools\zitat_lint.py` | Plandateien, die einen erledigten Backlog-Eintrag noch als offene Frage zitieren (`BL-50`) |

**Welche Spalte gilt, entscheidet die Shell, nicht das Betriebssystem.** Wer
unter Windows in einer WSL-Distro arbeitet, steht links. Die Python-Werkzeuge
werden **nicht** portiert: Ledger, Beutebuch und Kostenrechnung liegen auf
beiden Wegen in denselben Dateien. Welchen Interpreternamen deine Maschine
braucht (`python3` oder `python`), hat der Installer in die Konfiguration
geschrieben (`BL-131`, `BL-133`).

**Exit-Codes:** `0` = durchgelaufen · `1` = echter Fehler · `3` = nichts zu tun ·
`2` = **kein Lauf gestartet, nichts gekostet** — eine falsche Option, oder die
Startprüfung hat angehalten (`BL-330`, `BL-333`, `BL-336`); dieselbe Prüfung
ohne Start fährt `./vollautomatik.sh --pruefen` · `42` = Session-Limit, Lauf
pausiert (kein Fehler, kein Datenverlust) · `43` = **Stufe fertig, Quittung
fehlt** (`BL-41`): Die Rolle hat gearbeitet, aber das Promise fehlt — meist,
weil sie auf einen Hintergrund-Task wartete; headless hält die CLI die Sitzung
dafür bis zu zehn Minuten offen (`BL-337`). **Nicht neu bauen**, erst prüfen:
committet? Suite grün? Dann von Hand quittieren · `44` = **Lauf durch, aber
das Gate ist rot** (`BL-256`) · `45` = **Arbeit fertig, aber Steuerzeichen im
Ergebnis** (`BL-327`): ein Backslash-Escape, der zum Byte wurde; nicht neu
bauen, die genannten Stellen reparieren · `46` = **offen, an den Menschen**:
Plan, Aushärtung oder die Fragen des Abschlusses brauchen ihn; am Ende der
Sequenz des local kit der normale Gang · `47` = **nicht quittiert**: Ein
Programm hat außerhalb seiner Zone geschrieben oder selbst committet.

---

## Warum es so gebaut ist

### Der Antrieb: Nutzen je Token

**Der eigentliche Antrieb dieses Kits ist Kosten/Nutzen.** Ein Rollenteam mit
Loop ist kein Selbstzweck: **Graphen und Loops sind der heutige Stand der
Technik**, um sich einem guten Ergebnis *iterativ* zu nähern — Schritt für
Schritt, Commit für Commit, mit einer menschlichen Abnahme dazwischen. Kommt
morgen eine bessere Mechanik, wird sie getauscht; das Ziel bleibt.

Bewusst formuliert als **Nutzen je Token**, nicht als „Kosten pro Monat". Wer in
Token rechnet statt in Dollar, hat die Rechnung schon aufgestellt, die für ein
**lokales Modell offline** gilt — dort kostet nicht der Token Geld, sondern
Zeit, Strom und Kontextfenster. Es ist dieselbe Optimierung mit anderen
Einheiten, und deshalb ist das local kit kein Anhängsel, sondern die
Konsequenz: Wer sich an ein volles Kontextfenster gewöhnt, kann später nicht
auf ein kleines Modell wechseln. Wer mit engen Stufen auskommt, kann es.

| Hebel | Was dahintersteckt |
|---|---|
| **Zwei Stufen statt eines Modells** | Die Rollen kennen keine Modellnamen, sondern `TEAM_MODEL_LOOP` und `TEAM_MODEL_STRONG`. Die **Masse** der Aufrufe läuft auf der günstigen Stufe; die starke läuft **nie im Dauer-Loop**, sondern fallweise |
| **Caps mit zwei Schwellen** | Soft-Cap = Hinweis, Hard-Cap = Airbag. Ein zu enger Cap greift **nach** dem bereits bezahlten Aufruf und wirft plausible Arbeit per Rollback weg — er spart nichts, er **vervielfacht** (`HM-32`) |
| **Messen statt schätzen** | Jeder Aufruf schreibt seinen Preis ins Ledger, getrennt nach API-Geld und Abo-Gegenwert; ein lokaler Lauf trägt die Kennung `lokal` und seine Token statt eines Dollarbetrags |
| **Der Commit als Buchungseinheit** | Eine Stufe = ein Commit = eine Ledgerzeile. „Was hat dieses Feature gekostet" ist damit keine Schätzung, sondern eine Abfrage |

**Gegenüber einem Chatfenster** dreht der Loop zweierlei um. Im Chat wächst der
Kontext **monoton**, jeder Folgeschritt trägt die ganze Vorgeschichte mit, und
am Ende weiß niemand, was welcher Schritt gekostet hat. Im Loop ist jeder
Rollenaufruf ein **eigener Prozess** mit genau dem Kontext, den die Stufe
braucht; was die vorige Stufe an Irrwegen produziert hat, steht im Commit, wo
es nichts kostet. Belegt ist das an `Feld A`: 33 Kaskaden, 157 Stufen, rund
1265 USD Abo-Gegenwert, **vollständig geledgert** bis auf die Stufe.

**Warum Git hier mehr trägt als anderswo:** Der Commit ist kein Undo, sondern
ein **Zustandsübergang der Maschine** mit drei Lasten. Er ist **Bedingung des
Fortschritts** (Ralph schaltet `.ralph-state` erst nach dem Commit weiter; eine
Stufe ohne Commit hat ihren eigenen Exit-Code `43`), **Buchungseinheit des
Geldes** (an ihm setzen Ledger, Cap und Rollback an) und **Prüfeinheit des
Menschen** (eine Stufe je Commit ist die Menge, die ein Stakeholder noch
verantworten kann). Und die Grenze, damit es keine Sparversprechen gibt: Das
Kit senkt nicht den Preis pro Token, sondern die **Zahl der Token, die für
nichts verbrannt werden**.

### Weniger Weisung, ohne Kontrollverlust

**Der Kontrollverlust, den man beim agentischen Arbeiten fürchtet, ist nicht,
dass die Maschine etwas Falsches tut — es ist, dass sie es tut und niemand es
merkt.** Es gibt zwei Auswege: über die Schulter schauen oder Tore bauen. Das
Erste skaliert nicht. Das Zweite ist die Bauidee dieses Kits: **Weisungsdichte
gegen Prüfdichte**. Der Mensch sagt, **was** gilt, und urteilt am Ergebnis; das
**Wie** setzt die Mechanik durch, an Stellen, an denen ohnehin niemand
danebenstünde.

Die Anekdote dazu ist der 2026-09-04 in `Feld B`: ein Auftrag, ein Satz, dann
kein Zusehen mehr. Die Tore fingen in dieser einen Sitzung vier falsche Zahlen
im README, bevor etwas committet war (`BL-224`), einen Totalausfall der
pwsh-Bahn, der vier Commits lang unbemerkt mitlief (`BL-229`), und einen
Fehler im eigenen Fix noch am selben Tag (`BL-228`). Jeder Fund brachte seinen
eigenen Wächter mit, und jeder Wächter musste vorführen, dass er **ohne** den
Fix rot wird. Ein zusätzlicher, rein textueller Prüfer mit fünf Fehlalarmen
wurde dagegen **verworfen**: Ein Wächter, der falsch meldet, ist schlechter als
keiner.

Im local kit ist dieselbe Idee eine Stufe weiter getrieben: Dort prüft nicht
nur die Mechanik das Ergebnis der Rollen, sondern rechnen die Stützen ohne
Modell auch den Stand für den Berater nach, der dich führt.

### Modelle — agnostisch, aber nicht anspruchslos

**Das Kit legt sich auf kein Modell fest.** Die Rollen-Skripte kennen zwei
**Stufen**, keine Modellnamen:

| Stufe | Variable | Default | Wer darauf läuft |
|---|---|---|---|
| schwach | `TEAM_MODEL_LOOP` | `sonnet` | Ralph (Bau-Loop), Harry und Marv (Sweep), Frank (Fixes) |
| stark | `TEAM_MODEL_STRONG` | `opus` | Axel (Forensik) — und die Architekten-Sitzung, die du selbst startest |

Beide stehen in [team/lib.sh](bash/lib.sh) und lassen sich pro Lauf
überschreiben. Vorausgesetzt werden **Fähigkeiten**, nicht Anbieter: eine große
Regeldatei tragen, Werkzeuge zuverlässig aufrufen, ein Ausgabeprotokoll
durchhalten, Auflagen einhalten, die niemand erzwingt, ohne Rückfragen
arbeiten und mehrstufige Arbeit selbst zu Ende bringen. Das Niveau, auf dem das
heute nachweislich reicht, ist das von **Sonnet** und **Opus**.

**Im Weg mit Claude Code** ist die eigentliche Bindung nicht das Modell, sondern
die **CLI**: `team_claude()` in `team/lib.sh` ist die einzige Stelle, die sie
aufruft. **Die zweite CLI soll Codex werden**, als zweiter Weg neben Claude
Code; **gebaut ist davon nichts** — das Abzeichen oben trägt deshalb 🟠. Was ein
Zweitweg mitbringen muss, steht in [anhang-a.md, A.11](doku/anhang-a.md), der
Strang als **Skizze F** in den [Roadmap-Skizzen](plans/roadmap-skizzen.md).

**Im local kit** braucht es keine Agenten-CLI für die Rollen: Die Werkbank ruft
das lokale Modell selbst, mit kurzen, festen Aufträgen statt der großen
Regeldatei, und prüft jedes Ergebnis ohne Modell. Cline nennt das Abzeichen,
weil der Berater darin läuft. Den Weg wählt die Konfiguration je Rolle
(`TEAM_WEG_RALPH`, `TEAM_WEG_ARCHITEKT` und so fort) oder ein Zuruf für einen
Lauf (`--lokal`, `--openrouter`, `--entfernt`; `BL-352`, `BL-354`).

---

## Aufbau des Kits

**Die Ablage trennt die beiden Bahnen — ein Blick sagt, was wozu gehört.**
`ls bash/` ist die vollständige Bash-Bahn, `ls pwsh/` die vollständige
pwsh-Bahn. Was in `geteilt/` liegt, gilt für beide und ist bewusst **nicht**
portiert.

```
bash/                   ALLES, was die Bash-Bahn ausmacht
├── install.sh          Der Installer (mit --lokal auch das local kit)
├── kit-einrichten.sh   Vorflug-Prüfung zwischen Klon und Installation
├── kit-test.sh         Selbstverifikation in 11 Stufen: installiert in ein
│                       Wegwerf-Repo und fährt dort die Tests in vier Konfi-
│                       gurationen, prüft Update-Pfad, Bestandslage, Bahn-
│                       Abwahl, Regel-Inventar, Einrichtungsroutine und das
│                       local kit — DAS Gate vor jedem Push
├── lib.sh              Auth, Guard, Budget, 429-Mechanik, Kosten
├── redteam.sh          Gemeinsame Sweep-Logik von Harry und Marv
├── entry/              Entrypoints — landen in der WURZEL des Zielprojekts
│   ├── vollautomatik.sh    Orchestrator: Ralph → Red Team → Frank → Axel
│   ├── architekt.sh        Plan, Aushärtung und Abschluss über ein Programm
│   ├── team-status.sh      Kontostand, Pipeline, Beutebuch-Übersicht
│   ├── team-test.sh        Regressionstests der Team-Infrastruktur
│   ├── kit-melden.sh       Rückkanal: Fund AM KIT melden (`BL-153`)
│   └── team.config.sh      ALLE Projektwerte an einer Stelle
└── scripts/            Maschinen-Skripte, NICHT installiert

pwsh/                   ALLES, was die pwsh-Bahn ausmacht — spiegelbildlich

geteilt/                Gilt auf BEIDEN Bahnen, bewusst nicht portiert
├── tools/              Ledger, Beutebuch, Kosten, Rückkanal und mehr —
│                       auf beiden Bahnen dieselben Dateien
├── prompts/            Sechs Rollen-Briefings (inkl. Architekt)
├── werkbank/           Die Werkbank des local kit: Bau samt Modellzugang,
│                       Prüfrollen, Architekt, der Berater mit Vermittler
│                       und Stützen (stand, fakten, handabnahme …), das
│                       Wissen je Sprache unter wissen/, der Messstand der
│                       Benchmarks; nur mit install --lokal im Projekt,
│                       ihre Suite unter tests/ läuft für sich
├── tests/              265 Testdateien, 3122 Fälle — der Doppelbahn-Harnisch
│                       fährt jeden Fall gegen BEIDE Bahnen
├── kit-readme-pruefen.py  Prüfer für dieses README: jede Zahl gegen die
│                       frische Installation, jeder genannte Pfad gegen
│                       das Dateisystem
└── kit-regelinventar.py   Prüfer für das Regel-Inventar der Vorlage

bootstrap/              Vorlagen fürs Zielprojekt: CLAUDE.md, AGENTS.md,
                        TEAM.md, das Briefing des Beraters, CHANGELOG, …
plans/                  Roadmap, Backlog und Übergaben DES KITS
plans/meldungen/        Meldungen fremder Nutzer, je eine Datei
doku/                   Die Dokumentation, siehe unten; nicht installiert
```

**In der Wurzel liegt kein einziges Skript** — nur README, CHANGELOG, LICENSE
und die Ordner oben. Ein Namenspaar wie `ralph.sh` ↔ `ralph.ps1` liegt in
gespiegelten Pfaden, und jede Datei nennt ihr Gegenstück in Zeile 1 — geprüft
von [`geteilt/tests/test_bahn_kopfzeile.py`](geteilt/tests/test_bahn_kopfzeile.py).

**Im Zielprojekt** landen die Entrypoints flach in der Wurzel und alles
Aufgerufene unter `team/`:

```
projekt/
├── vollautomatik.sh …  Entrypoints sichtbar oben
├── team.config.sh      die eine Konfigdatei
├── team/               Team-Infrastruktur (lib, tools, prompts, tests,
│                       mit --lokal die Werkbank)
├── TEAM.md             Bedienanleitung für DICH
├── CLAUDE.md           oder mit --lokal AGENTS.md und .clinerules/
├── CHANGELOG.md plans/
├── raw/                dein Rohmaterial — nur du legst ab, das Team liest nur
└── <dein-code>/        unberührt
```

**Das Kit fasst deine Ordner nicht an.** Die eine gewollte Ausnahme: In Test-
und Plan-Ordner dürfen die Rollen schreiben (Reproducer, Kaskadenakten). `raw/`
und `Clippings/` gehören allein dir: Jede Rolle liest dort nur, und jede
Änderung während eines Laufs wird als Übergriff gemeldet (`BL-263`).

---

## Der Rückkanal Feld → Kit

**Jeder Lauf in einem echten Projekt fördert Kit-Fehler zutage** — `BL-1` bis
`BL-601` sind fast alle so entstanden. Damit das nicht von der Disziplin
einzelner abhängt, ist der Weg zurück ein Befehl aus dem installierten Projekt
heraus:

```bash
./kit-melden.sh neu --titel "Kurz, was schiefging"   # Entwurf nach Vorlage
$EDITOR plans/kit-meldungen/<datum>-<slug>.md        # ausfüllen
./kit-melden.sh pruefen                              # Redaktionsprüfung
./kit-melden.sh senden plans/kit-meldungen/<datum>-<slug>.md
```

`senden` legt über `gh` einen Pull Request an, der **eine neue Datei** unter
`plans/meldungen/` hinzufügt und sonst nichts anfasst; ohne `gh` kommt ein
vorbefüllter Issue-Link. Näheres in [CONTRIBUTING.md](CONTRIBUTING.md).

- **Der Loop schreibt, der Mensch sendet.** `neu` und `pruefen` dürfen
  automatisch laufen; `senden` nicht, denn ein Pull Request wirkt nach außen.
  Das ist *Finder ≠ Fixer*, angewandt auf den Rückkanal.
- **Redaktion ist Pflicht.** `pruefen` sucht absolute Pfade, Konto- und
  Rechnernamen, Schlüssel, E-Mail — und den **Namen deines Projekts**, auch
  jeden Teil davon ab fünf Zeichen (`BL-516`): Das Kit
  führt seine eigenen Feldbelege aus genau diesem Grund unter
  `Feld A`…`Feld J`.
- **Abgelegt ist angekommen.** Liegt das Kit daneben, legt `ablegen` die
  Meldung dort ab und committet sie; damit ist sie beim Kit. Pushen tut sie
  der Maintainer, wenn er sie gelesen hat, keine Rolle und kein Berater
  (`BL-517`).
- **Die Meldung wird immer als Datei abgelegt**, auch wenn das Kit gerade nicht
  erreichbar ist (`BL-58`).
- **Eine Änderung am Kit bleibt nicht still** (Skizze H, Welle S6): Weicht eine
  Kit-Datei von `team/.kit-stand` ab, nennen sie Startprüfung und
  `team-status`, und der Closeout verlangt die Zeile „Kit-Meldungen dieser
  Kaskade“.

> **Belegstand 🟠:** Der Weg ist gebaut und auf der bash-Bahn gefahren. **Der
> Pull Request selbst ist nicht abgenommen** — es ist bisher keiner angekommen.

---

## Herkunft

Der Code stammt aus dem **Ursprungsprojekt**, wo er über **22 Kaskaden**
scharf gelaufen ist (2026-07-10 bis 2026-08-01): reale Red-Team-Funde
`HM-1`…`HM-53`, Frank-Fixes, wirksamer Read-Only-Guard. Er wurde **nicht neu
geschrieben**, sondern übernommen und parametrisiert.

Seither kommen die Befunde aus dem laufenden Betrieb. **Die Projekte werden
nicht genannt** — für den Beleg zählt, was sie haben und was sie getan haben.
Dafür tragen sie feste Kürzel.

> **Zahlen in dieser Tabelle nennen ihren Träger** — „86 Tests in Feld E" oder
> „86 Projekt-Tests", nie bloß die nackte Zahl. Eine unqualifizierte Zahl ist
> eine Aussage über das **Kit**, und `kit-readme-pruefen.py` prüft sie als
> solche (`BL-180`).

| Kürzel | Profil | Was dort gelaufen ist |
|---|---|---|
| **Ursprung** | Web-Projekt, Linux, bash-Bahn | 22 Kaskaden (2026-07-10 bis 2026-08-01), `HM-1`…`HM-53` — die Quelle des Codes |
| **`Feld A`** | Greenfield, Python mit Spiel-Engine, Linux, bash-Bahn | 33 Kaskaden, 157 Stufen, `HM-1`…`HM-93`, 49 `vollautomatik.sh`-Läufe, rund 1265 USD Abo-Gegenwert — vollständig geledgert (Stand 2026-08-11) |
| **`Feld B`** | Greenfield, Windows 11, **einbahnig pwsh** installiert | Erste Kaskade geplant, gebaut und abgeschlossen (2026-08-21) — der erste vollständige Kostenabschluss eines Projekts überhaupt; rund vierzig Kaskaden bis 2026-10-26 |
| **`Feld C`** | Fremde, **gewachsene** Codebasis: Python/tkinter, Einstiegspunkt in der Wurzel, `src/`, `bin/`, gewachsene `tests/`, belegtes `plans/` | Gelesen (2026-08-11) und installiert (2026-08-13). **Keine** Kaskade — belegt ist der Einzug, nicht der Betrieb |
| **`Feld D`** | Greenfield, Linux, bash-Bahn: Electron + Python 3 + SQLite | Erste Kaskade geplant und gebaut (2026-08-23), Stufen 1–4 grün, Stufe 5 an der Umgebung blockiert. `BL-149`…`BL-151` — drei Erstlauf-Funde |
| **`Feld E`** | Greenfield, Linux, bash-Bahn: Dart/Flutter + SQLite für ein **Android-Tablet** | Zwei Kaskaden geplant, gebaut und abgeschlossen (2026-08-24), zusammen 10 Stufen ohne Fehlversuch, 86 Tests in `Feld E`, rund 50 USD Abo-Gegenwert. `BL-158`…`BL-168` — elf Funde, der erste Stack ohne pytest |
| **`Feld F`** | Greenfield, Windows 11, beide Bahnen installiert, gefahren wird pwsh: ein Spielskript-Stack mit Prüfwerkzeug in Python | Fünfzehn Kaskaden bis zur Triage vom 2026-10-17. `BL-264` und `BL-283`…`BL-292` — elf Funde, darunter der erste, der das **Modell** der Rollen betrifft (`BL-264`), und der Wunsch, Handabnahmen breit zu unterstützen ([doku/laufzeit-belege.md](doku/laufzeit-belege.md)) |
| **`Feld G`** | Greenfield, Linux, bash-Bahn: Prüfwerkzeuge in Python über den Ausgaben einer Analyse-Werkzeugkette für Binärdateien | Sieben Kaskaden mit 45 Stufen in `Feld G` (2026-10-12 bis 2026-10-17), rund 306 USD Abo-Gegenwert. `BL-328`…`BL-339` — zwölf Funde, darunter drei über das, was die Vollautomatik beim Start nicht prüfte |
| **`Feld H`** | Greenfield: ein Python-Produkt, das ein lokales Sprachmodell über einen lokalen Server arbeiten lässt. Zuerst Windows 11 auf der pwsh-Bahn, ab dem 2026-11-17 Linux | 42 Kaskaden vom 2026-10-26 bis zum 2026-12-03. Entstanden ist neben dem Kit die **Werkbank**; zuletzt liefen Bau, Plan und alle Prüfrollen lokal auf einer Karte mit 16 GB. Ihre Überführung ins Kit ist Skizze H, das local kit. `BL-349`…`BL-354` und `BL-359`…`BL-366` — vierzehn Funde |
| **`Feld I`** | Greenfield, Windows 11, **einbahnig pwsh**: Workflow-Definitionen (XML) einer Software für verwalteten Dateitransfer, dazu eine Prüfkette in Python | Acht Kaskaden vom 2026-10-29 bis zum 2026-11-25; die Suite wuchs auf rund 1400 Tests in `Feld I`. `BL-367`…`BL-376` — zehn Funde |
| **`Feld J`** | Greenfield, Linux (Debian), gearbeitet auf der bash-Bahn: ein persönlicher Setup-Assistent für Debian im Terminal — das Produkt in Bash, die Tests in pytest. Das erste Projekt des local kit, ganz lokal | Angelegt am 2026-12-08 mit `install --lokal`. Dabei lernte die Werkbank Bash (`BL-385`), und der Owner gab den Auftrag, jede Kaskade auf eine Verantwortung zu schneiden (`BL-388`). Kaskade 1 wurde am 2026-12-10 gebaut und abgeschlossen; am 2026-12-11 ließ der Owner das Projekt löschen, um von vorn anzufangen |

Ein künftiges Projekt bekommt den nächsten Buchstaben. Aus diesen elf Quellen
kommen die Backlog-Einträge `BL-1`…`BL-601`; was davon behoben ist, steht im
[CHANGELOG](CHANGELOG.md) und in
[plans/backlog-archiv.md](plans/backlog-archiv.md) (502 Einträge), der Rest in
[plans/backlog.md](plans/backlog.md).

---

## Grenzen

- **Programmiersprach- und stackagnostisch, aber python3 wird gebraucht.** Die
  Team-Werkzeuge sind Python; das ist eine Abhängigkeit der
  **Team-Infrastruktur**, nicht deines Projekts. Im local kit lernt das Modell
  eine Sprache erst nach einer Probe: heute Python, Bash, JavaScript und PHP
  (mit MariaDB); geplant sind Dart/Flutter und zuletzt PowerShell.
- **Im Feld gelaufen, auf beiden Bahnen und ganz lokal — alles Greenfield.** Am
  längsten laufen `Feld A` (33 Kaskaden) und `Feld H` (42 Kaskaden). Unter
  Windows auf der pwsh-Bahn kommen `Feld B`, `Feld F` und `Feld I` dazu, unter
  Linux `Feld G`, `Feld D` und `Feld E`; `Feld C` hat keine Kaskade. Ganz
  lokal mit Cline liefen `Feld J` (eine Kaskade) und das nächste Projekt des
  local kit (sieben). Jeder Lauf hat Kit-Fehler zutage gefördert — `BL-1` bis
  `BL-601`; die Mechanik dafür ist der
  [Rückkanal](#der-rückkanal-feld--kit).
- **Bestandsprojekte: der Einzug ist belegt, der Betrieb nicht.** `BL-51`,
  `BL-52` und `BL-57` stammen aus `Feld C` und sind gegen die nachgestellte
  Lage geprüft (`kit-test.sh`, Schritt 6). Eine Kaskade mit echten Agenten in
  einem Bestandsprojekt fehlt.
- **Axel ist gelaufen — belegt ist er im Weg mit Claude Code trotzdem nicht**:
  keine Zeile in der Herkunftstabelle, kein Datum, keine Ledgerzeile, die jemand
  außer dem Autor nachrechnen kann. Die Rolle steht dort auf 🟡. Im local kit
  ermittelt Axel lokal, und seine Akten liegen im Feld.
- **Heute kein Binary.** Das Kit ist eine Sammlung von Skripten und setzt
  `git`, `bash` ≥ 4 bzw. PowerShell ≥ 7 und `python3` voraus. Eine gepackte
  Auslieferung steht als **Skizze E** in der
  [Roadmap](plans/roadmap-skizzen.md). macOS ist nicht verboten, aber unbelegt:
  Die Bordmittel-`bash` ist dort 3.2.
- **Modellagnostisch ja, CLI-agnostisch noch nicht.** Im Weg mit Claude Code
  führt der einzige gefahrene Weg zum Modell über `claude -p`; Codex als zweite
  CLI ist gewollt, nicht gebaut (**Skizze F**). Ohne Agenten-CLI läuft das
  local kit.
- **Das Kit spricht Deutsch — eine englische Fassung ist geplant, nicht
  vorhanden.** Rollen-Briefings, Aufträge, Meldungen der Werkzeuge und die
  Vorlage sind deutsch; 3122 Regressionstests greifen auf deutsche
  Zeichenketten zu. Was eine Übersetzung kostet, steht als **Skizze G** in der
  [Roadmap](plans/roadmap-skizzen.md).
- **Selbstverifikation:** `bash bash/kit-test.sh` installiert das Kit in ein
  Wegwerf-Repo und fährt dort die Tests in **vier Konfigurationen** — mit den
  Auslieferungswerten, mit angepasster `team.config.sh`, mit verdrehten
  Sprachmarken (`BL-194`) und als gealtertes Bestandsprojekt nach einem Update
  (`BL-307`) —, dazu die Suite der Werkbank in einer Installation mit
  `--lokal`. `pytest team/tests` **im Kit-Repo** schlägt dagegen
  erwartungsgemäß fehl: Die Tests setzen die installierte Ablage voraus.
- **Regeln ändern heißt: Inventarzeile nachziehen.** Stufe 9 prüft jede geltende
  Regel der Vorlage gegen [doku/regel-inventar.md](doku/regel-inventar.md).
- **Guard-Tests nur in Wegwerf-Repos.** Nie im echten Projekt.
- **`--permission-mode default` ist undokumentiert.** Die Read-Only-Rollen
  rufen die CLI damit auf; Claude Code 2.1.206 akzeptiert den Wert, nennt ihn
  in `claude --help` aber nicht mehr. Entfernt eine künftige CLI ihn, schlagen
  genau diese Rollen fehl (Anhang A.5).
- **Budget-Caps großzügig ansetzen.** Ein zu tiefer Pro-Fall-Cap wirft teure,
  aber plausible Fixes per Rollback weg und **vervielfacht** die Kosten
  (`HM-32`).

---

## Dokumentation

`doku/` bleibt im Kit und wird **nicht** mitinstalliert — die Bedienanleitung
im Zielprojekt ist `TEAM.md`.

| Datei | Für wen | Inhalt |
|---|---|---|
| **[doku/howto-lokal-mit-cline.md](doku/howto-lokal-mit-cline.md)** | **wer ganz lokal mit Cline arbeitet** | **Schritt für Schritt vom leeren Ordner bis zur fertigen Kaskade: Modell, Cline, der Berater, die Läufe, das Ausprobieren, was hilft, wenn etwas hakt** |
| **[doku/einrichtung.md](doku/einrichtung.md)** | **wer das Kit für Claude Code auf eine Maschine holt** | **Klonen, Bordmittel, WSL, IDE, Auth, Einbinden, Fehlerbilder, Belegstand** |
| [doku/faq.md](doku/faq.md) | wer beim Aufsetzen oder im Betrieb hängt | CLI nicht gefunden, Exit `42`/`43`, abgewählte Bahn zurückholen, Kosten höher als geschätzt |
| [doku/anhang-a.md](doku/anhang-a.md) | wer wissen will, *warum* es so gebaut ist | Die Warum-Schicht: Bauentscheide und Feld-Betriebslehren (A.0–A.13) |
| [doku/laufzeit-belege.md](doku/laufzeit-belege.md) | wer ein Programm baut, das erst im Lauf zeigt, was es tut | Belege aus dem Log statt vom Bildschirm, Proben ohne den Menschen, Vorlage für Handabnahmen (`TEAM_LAUFZEIT_BELEG`) |
| [doku/regel-inventar.md](doku/regel-inventar.md) | wer eine Regel der Vorlage ändert | Jede Regel als NORM/HERLEITUNG/HISTORIE, mit Träger und wörtlichem Zitat |
| [CHANGELOG.md](CHANGELOG.md) | wer eine bestehende Installation nachzieht | Jede Änderung mit Begründung und Feldbeleg |
| [CONTRIBUTING.md](CONTRIBUTING.md) | wer einen Fund am Kit zurückmelden will | Der Meldeweg, die Redaktionsregel, was ein Code-PR nachweisen muss |
| [plans/uebergabe-skizze-h.md](plans/uebergabe-skizze-h.md) | wer am local kit weiterbaut | Jede Welle von Skizze H mit Anlass, den Worten des Owners und Nachweis |
| [plans/roadmap-skizzen.md](plans/roadmap-skizzen.md) | wer eine Idee sucht statt einer Aufgabe | Ungehärtete Stränge, darunter gepackte Auslieferung (E), Codex als zweite CLI (F), englische Fassung (G) |
| [plans/backlog.md](plans/backlog.md) | wer am Kit mitbaut | Offene Punkte (Abgetragenes im [Archiv](plans/backlog-archiv.md)) |
| [plans/windows-nativ.md](plans/windows-nativ.md) | wer die pwsh-Bahn versteht oder erweitert | Der Bauplan der zweiten Bahn |
| [plans/windows-nachweis.md](plans/windows-nachweis.md) | wer den Windows-Nachweis fährt | Was die Bau-Maschine ohne `pwsh` nur blind schreiben konnte, je Eintrag ein Punkt zum Abhaken |
| `TEAM.md` | du, im Zielprojekt | Bedienanleitung — wird installiert |

---

## Lizenz

[MIT](LICENSE) — © 2026 Max Ron.

Benutzen, ändern, weitergeben und in eigene Projekte einziehen ist ausdrücklich
erlaubt, kommerziell wie privat; es bleibt nur die Namensnennung. Das gilt
**auch für die 340 Dateien, die der Installer im Zielprojekt hinterlässt** — sie
lösen keine Lizenzpflicht für den Code des Zielprojekts aus. Der Code stammt aus
einem eigenen Projekt des Autors; das Urheberrecht liegt vollständig bei ihm.

Das gilt auch für den Banner: `team-banner.webp` ist aus der mitgelieferten
Quelle `team-banner.svg` gerendert und enthält kein fremdes Material.
