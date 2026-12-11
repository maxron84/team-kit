# Howto: ein neues Projekt mit dem local kit, gearbeitet nur mit Cline

Schritt für Schritt, von einem leeren Ordner bis zur ersten fertigen Kaskade.
Alles läuft auf deiner Maschine, mit dem lokalen Modell; Claude Code brauchst
du dafür nicht. Stand: Kit nach Welle S15 (2026-12-11).

Ersetze überall `NAME` durch den Namen deines Projekts (ein Wort, klein, etwa
`haus-assistent`) und `THEMA` durch das Thema der Kaskade (etwa `systemstand`).

## 0. Einmal je Maschine

| Was du brauchst | So prüfst du es |
|---|---|
| Linux mit bash, git und Python 3.11 oder neuer | `python3 --version` |
| Eine Grafikkarte mit 16 GB; getestet sind RTX 5060 Ti 16 GB und RTX 5080 | `nvidia-smi` |
| Den Bildschirm am Mainboard, nicht an der Karte | `nvidia-smi --query-gpu=display_active,memory.used --format=csv,noheader` zeigt `Disabled` und nur wenige MiB |
| LM Studio mit laufendem Server und `lms` im PATH, die Modelle `lokal/qwen3.8-27b-gsq-rco-72k` und `lokal/qwen3.8-27b-gsq-rco-44k-turbo` | `lms ls` |
| Für ein Produkt in Bash `shellcheck`, in Python `ruff` | `shellcheck --version` oder `ruff --version` |
| VSCodium mit der Erweiterung Cline | – |
| Das Kit unter `~/Projects/team-kit` | – |
| Git kennt deinen Namen | `git config --global user.name` |

## 1. Den Ordner anlegen

```bash
mkdir -p ~/Projects/NAME && cd ~/Projects/NAME && git init && git commit --allow-empty -m "init"
```

## 2. Das Kit installieren

```bash
bash ~/Projects/team-kit/bash/install.sh ~/Projects/NAME --lokal
```

Der Installer fragt neun Dinge. Wo du nichts weißt, drück Enter:

| Frage | Antwort |
|---|---|
| Projektname | Enter (der Name des Ordners) |
| Ordner mit dem Programmcode | Enter (`src/`) |
| Ordner für Tests | Enter (`tests/`) |
| Ordner für Pläne und Berichte | Enter (`plans/`) |
| Weiterer Code | Enter (keiner) |
| Prüfbefehl | `python3 -m pytest -q tests`, wenn die Tests pytest sind; sonst Enter. Das `tests` am Ende muss dabei sein: Ohne den Ordner sammelt pytest auch die rund 5500 Tests des Kits unter `team/` ein |
| Technik in einer Zeile | etwa `Bash 5 unter src/, Tests mit pytest`, sonst Enter |
| Kostenkonten | Enter (`produkt`) |
| Architekt committet selbst? | Enter (`n`) |

Danach läuft ein Selbsttest, rund acht Minuten. Am Ende steht unter „Nächste
Schritte“ bei Punkt 3 ein Commit in zwei Zeilen, beide beginnen mit `git -C`:
Lass das Fenster offen, du brauchst sie in Schritt 4. Die Punkte 5 bis 7 dort
gelten für Claude Code (eine Sitzung mit Opus, Kosten in USD); im local kit
überspringst du sie, es geht mit diesem Howto weiter.

## 3. Drei Dateien einstellen

Öffne den Ordner in VSCodium: `codium ~/Projects/NAME`.

1. **`werkbank.toml`:** Unter `[techstack]` steht `stack = "python"`. Ist dein
   Produkt Bash, schreib `stack = "bash"`.
2. **`team.config.sh`:** Hier steht, wer welche Rolle fährt. Anfangs ist es
   überall `entfernt` (Claude Code). Mit Suchen und Ersetzen (Strg+H) ersetzt
   du `:-entfernt}` durch `:-lokal}`. Es sind genau sechs Stellen: Ralph,
   Harry, Marv, Frank, Axel und der Architekt.
3. **`AGENTS.md`:** Trag Zweck, Technik und Auslieferung ein, wo `TODO` steht.
   Diese Datei liest Cline in jeder Anfrage mit.

## 4. Die Einrichtung committen

Führ die beiden `git -C`-Zeilen aus, die der Installer unter Punkt 3
gezeigt hat; sie nehmen auch deine Änderungen aus Schritt 3 mit. Danach muss
`git status --short` leer sein. Erst dann starten die Rollen: Eine Datei, die
nicht committet ist, hält der Wächter für einen Übergriff.

## 5. Cline einrichten (einmal)

Im Terminal von VSCodium, aus dem Projekt:

```bash
python3 team/werkbank/werkbank.py consultant
```

Das lädt das Modell, startet einen Vermittler und zeigt die Einstellungen für
Cline. Lass dieses Terminal laufen. In Cline, unter den Einstellungen, für
**Act** und für **Plan**:

| Feld | Wert |
|---|---|
| API Provider | OpenAI Compatible |
| Base URL | `http://127.0.0.1:1235/v1` |
| API Key | irgendein Wort, etwa `lokal` |
| Model ID | `lokal/qwen3.8-27b-gsq-rco-72k` |
| Context Window Size | `73728` |

Dann in Cline eine neue Aufgabe beginnen, etwa mit „Hallo, wo stehen wir?“.
Cline ist hier der **Berater**: Er liest sein Briefing
(`.clinerules/consultant.md`) und `AGENTS.md` von selbst.

## 6. Eine Kaskade

Eine Kaskade baut **eine** Sache. Der Berater hilft dir; Rollen und Läufe
startest du selbst, im Terminal.

**Wichtig:** Das Modell kann immer nur einer nutzen. Vor jedem Lauf (Plan,
Aushärtung, Bau, Abschluss) beendest du den Berater mit **Strg+C** in seinem
Terminal; danach startest du ihn wieder (Schritt 5, Befehl genügt).

1. **Auftrag:** Erzähl dem Berater, was du willst. Er fragt nach, mit
   Antworten A, B und C, und schreibt den Auftrag nach
   `plans/team-kaskade-1-THEMA/auftrag.md`. Committen: Er gibt dir den Befehl.
2. **Plan** (Berater beenden; 30 bis 50 Minuten):

   ```bash
   env -u OPENROUTER_API_KEY ./architekt.sh plan plans/team-kaskade-1-THEMA/auftrag.md; echo "Exit $?"
   ```

   Während des Laufs zeigt das Terminal jeden Schritt als Zeile mit Uhrzeit
   und Stufe (INFO, WARNING, ERROR), dazu alle 30 Sekunden ein Lebenszeichen
   des Modells. `Exit 0` heißt: Plan und Tests sind geschrieben.
3. **Gegenlesen** (Berater starten): Bitte ihn, `plans/team-kaskade-1-THEMA.md`
   gegen den Auftrag zu lesen. Ist der Plan schlecht, richte ihn **nicht** von
   Hand: lieber neu planen, und was das Kit falsch macht, meldest du mit
   `./kit-melden.sh`.
4. **Aushärtung** (Berater beenden; meist unter einer Minute):

   ```bash
   env -u OPENROUTER_API_KEY ./architekt.sh aushaertung plans/team-kaskade-1-THEMA.md; echo "Exit $?"
   ```

5. **Plan committen:**

   ```bash
   git add plans .budget-ledger && git commit -m "docs(plan): Kaskade 1 THEMA"
   ```

6. **Bau** (rund eine Stunde): Öffne `plans/team-kaskade-1-THEMA/sequenz.md`.
   Gib zuerst `unset OPENROUTER_API_KEY` ins Terminal, dann kopierst du die
   Zeilen **zwischen** den beiden Zeilen mit den drei Backticks hinein. Ralph
   baut die Stufen, Harry und Marv suchen Fehler, Frank behebt sie, Axel
   übernimmt, was Frank nicht schafft; zum Schluss kommt der Abschluss.
7. **Abschluss:** Endet der Bau mit Fragen an dich (Exit 46), stehen sie in
   `plans/kaskade-1-abschluss-fragen.md`; Funde, die an dich gehen, stehen im
   Beutebuch (`plans/beutebuch.md`, Status „an Mensch eskaliert“). Starte den
   Berater: Er beantwortet die Fragen mit Belegen
   (`python3 team/werkbank/werkbank.py fakten plans/team-kaskade-1-THEMA.md`),
   und du entscheidest. Danach Berater beenden und:

   ```bash
   env -u OPENROUTER_API_KEY ./architekt.sh abschluss plans/team-kaskade-1-THEMA.md; echo "Exit $?"
   git add plans .budget-ledger && git commit -m "docs(abschluss): Kaskade 1 THEMA"
   ```

Die nächste Kaskade heißt `team-kaskade-2-…`; Ideen für später sammelt der
Berater als Skizzen in `plans/roadmap-skizzen.md`.

## 7. Wenn etwas hakt

| Du siehst | Das hilft |
|---|---|
| `[sperre] belegt` | Ein anderer Lauf oder der Berater hält das Modell: beenden, dann neu starten. |
| `ERROR` bei „Versuch 1“ | Dieser Versuch ist gescheitert, die Werkbank versucht es noch einmal. Ein Fehler des ganzen Laufs ist erst ein Exit ungleich 0 am Ende. |
| Ein Lauf ist sehr langsam, die Karte zeigt viel Speicher vor dem Start | Der Bildschirm hängt an der Karte: umstecken, neu starten. |
| Eine Exit-Zahl, die du nicht kennst | `TEAM.md` erklärt jede. |
| Ein Fehler im Kit, nicht im Projekt | `./kit-melden.sh` legt eine Meldung fürs Kit ab. |

Mehr steht in `TEAM.md` im Projekt: Bedienung, Befehle, Exit-Codes.
