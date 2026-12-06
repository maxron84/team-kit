# Windows-Nachweis — gesammelt

**Wozu diese Datei:** Gebaut wird auf der Linux-Maschine, und dort liegt kein
`pwsh`. Was eine Welle nur blind schreiben konnte, belegt erst ein Lauf auf
der Windows-Maschine. Die Übergaben nannten es je Welle unter **Nachweis** —
in Dateien, die der letzte Bau-Commit ihrer Übergabe löscht. Hier steht es
gesammelt, bis Windows gelaufen ist: oben die Befehle für die pwsh-Sitzung,
unten je Eintrag ein Punkt zum Abhaken. Ebenso hierher gehört, was ein
Entscheid des Owners vor einem Bau unter Windows belegt sehen will — seit dem
2026-12-06 die Suite der Werkbank (Skizze H, Frage 7).

**Wie es vorgelegt wird:** Startet eine Claude-Code-Sitzung im Kit-Klon auf
Windows, meldet ein `SessionStart`-Hook aus
[`.claude/settings.json`](../.claude/settings.json), wie viele Punkte unten
offen sind, und gibt Claude auf, die Befehle vorzulegen. Er spricht nur unter
Windows und nur, solange unten eine Zeile mit `- [ ]` beginnt; sonst gibt er
nichts aus. Geprüft wird beides von
`geteilt/tests/test_windows_nachweis_wird_vorgelegt.py`.

**Pflege:** Jede Welle, die eine pwsh-Hälfte blind schreibt, trägt ihre
Punkte hier ein — Eintrag, Schritt, Testfall und was dastehen muss. Ein
belegter Punkt wird abgehakt (`- [x]`, mit Datum und Ergebnis). Ein roter
bekommt den Befund dazu, und gebaut wird zuerst der Fix. Sind alle Punkte
abgehakt, schweigt der Hook; der nächste Commit räumt die erledigten ab.

**Stand 2026-12-06:** Zwei Läufe sind abgeräumt, der erste mit 21 Punkten
(belegt am 2026-12-04 und 2026-12-05, Stand `4cc915e`), der zweite mit 13
Punkten (belegt am 2026-12-05 und 2026-12-06, Stand `2183ed4`). Ihre Belege
stehen im [Archiv](backlog-archiv.md), je Eintrag „Auf Windows belegt"; die
Fallen beider Läufe stehen unten unter **Nach dem Lauf**. Belegt ist auch der
erste Schritt im Strang von Skizze H ([`roadmap-skizzen.md`](roadmap-skizzen.md)):
Vor dem Bau lief die Suite der Werkbank einmal unter Windows (Frage 7,
Entscheid des Owners vom 2026-12-03). Die Werkbank liegt nicht im Kit, sondern
im Klon von `Feld H` — dem Repo mit `src/werkbank.py` und `werkbank.toml`.
Seit dem 2026-11-17 lief sie nur unter Linux. Der erste Lauf am 2026-12-06 war
rot, mit zwölf Fällen des Käfigs und keinem von `bau`; nach dem Fix in den
Tests von `Feld H` (Entscheid des Owners: vor dem Bau) ist sie grün. Der Punkt
unten ist abgehakt, der Hook schweigt, und der Bau des Strangs kann beginnen.

## Befehle für die pwsh-Sitzung

Schritt 2 im Kit-Klon auf dem Stand dieser Datei, Schritt 3 im Klon von
`Feld H`, beide in einer **neuen** pwsh-Sitzung. Nennt Schritt 2 den
Interpreter anders als `python` (`python3`, `py`), gilt dieser Name auch in
Schritt 3. Meldet Schritt 2 „Python startet langsam" oder „AMD Software
laeuft", erst die Ursache beheben: Sonst läuft Schritt 3 ein Vielfaches
länger, und zeitkritische Fälle reißen ihre Fristen (`BL-361`).

```powershell
# 1. Umgebung bereinigen: ohne CLAUDE*, TEAM_*, WERKBANK_*, OPENROUTER*,
#    PSExecutionPolicyPreference - die Werkbank liest Server, Modell und
#    Notizordner aus WERKBANK_*, den Schluessel aus OPENROUTER_API_KEY
Get-ChildItem Env: | Where-Object { $_.Name -like 'CLAUDE*' -or $_.Name -like 'TEAM_*' -or $_.Name -like 'WERKBANK_*' -or $_.Name -like 'OPENROUTER*' -or $_.Name -eq 'PSExecutionPolicyPreference' } | ForEach-Object { Remove-Item "Env:$($_.Name)" }

# 1b. AMD Software beenden (BL-361): Sie fuehrt python.exe als Spiel und
#     bremst zeitweise jeden Start - die Messung in Schritt 2 sieht nur den
#     Moment; laeuft sie noch, nennt Schritt 2 sie beim Namen. Ihre
#     Autostart-Aufgaben StartCN und StartDVR holt ein AMD-Update zurueck.
Stop-Process -Name RadeonSoftware, cncmd -ErrorAction SilentlyContinue

# 2. Die Maschine selbst, samt Messung des Python-Starts - im Kit-Klon
pwsh -File pwsh/pruefe-windows.ps1

# 3. Die Suite der Werkbank - im Klon von Feld H, auf dem Stand von origin.
#    Sie braucht Python ab 3.11 (tomllib) und pytest-xdist, denn
#    pyproject.toml setzt -n auto. Die Zeile davor nennt Version und Stand;
#    -rs nennt jeden uebersprungenen Fall mit Grund.
Set-Location <Klon von Feld H>
git pull --ff-only
python -c "import sys, xdist; print(sys.version)"; git rev-parse --short HEAD
python -m pytest -q -rs
```

## Punkte

Je Punkt: der Eintrag mit seiner Welle, der Schritt oben, der ihn belegt, und
was dastehen muss.

- [x] Skizze H, Frage 7 (Entscheid des Owners vom 2026-12-03: vor dem Bau
  die Suite der Werkbank einmal unter Windows) — Schritt 3. Erwartet: kein
  failed. Zum Vergleich unter Linux am 2026-12-06, Python 3.13.5, ohne
  `CLAUDE*`, `TEAM_*`, `WERKBANK_*` und `OPENROUTER*`: 2473 passed, 12 skipped
  in 55 s, am Stand `237c5f7` — `origin` steht auf `bf7c439`, `src/` und
  `tests/` sind dort gleich, nur das Ledger fehlt. Die zwölf übersprungenen
  sind die Windows-Fälle aus `test_hm41_…` (Schreibweisen der
  Windows-Dateinamen) und `test_hm42_…` (Kurznamen); unter Windows laufen sie.
  Ein Fall, der dort mit Grund überspringt (`-rs` nennt ihn, etwa „Symlink
  nicht anlegbar" oder „Datenträger vergibt keine Kurznamen"), ist kein
  Befund; der Grund kommt in den Beleg. **Ein Rot** ist ein Befund für den
  Strang: Fall und Meldung hierher, dazu, ob er den ersten Schritt trifft —
  `werkbank.py bau` und was es lädt — oder erst eine spätere Verbgruppe
  (Frage 3). Gefixt wird in `Feld H`, nicht im Kit; ob der Fix vor den Bau
  gehört, entscheidet der Owner.
  **Gefahren am 2026-12-06 — rot.** Windows 11, pwsh 7.7.0, Python 3.12.10,
  Kit-Klon am Stand `2d45776`, `Feld H` auf `bf7c439` (von `a332838`
  vorgespult). Schritt 2 sauber: 17 ms je Python-Start, AMD Software lief
  nicht. Schritt 3 (mit `-rfEs` statt `-rs`, damit auch die roten Fälle in
  der Kurzfassung stehen): 12 failed, 2471 passed, 2 skipped in 113 s —
  zusammen 2485 Fälle wie unter Linux. Die zwölf Windows-Fälle aus
  `test_hm41_…` und `test_hm42_…` liefen und sind grün. Übersprungen, kein
  Befund: zwei Fälle aus `test_bauauftrag.py` mit „Symlink nicht anlegbar"
  (ohne Entwicklermodus fehlt dem Benutzer das Recht dazu).
  **Befund:** Alle zwölf roten Fälle prüfen den Käfig (`src/kaefig.py`), der
  nach Frage 7 Linux bleibt; keiner hat eine Weiche für Windows.
  - Sie rufen, was es unter Windows nicht gibt: `bwrap`
    (`test_hm249_kaefig.py::test_im_echten_kaefig_fehlen_die_sieben`,
    `FileNotFoundError` [WinError 2]; die zwei Fälle von
    `test_k42_stufe2.py::TestEchterKaefig`, `KaefigFalsch: bwrap fehlt`) und
    `/usr/bin/python3` (die fünf Fälle von
    `test_k42_stufe2.py::TestPruefung`, `FileNotFoundError` [WinError 2]).
  - Sie setzen Linux voraus:
    `test_hm249_kaefig.py::test_eintraege_der_wurzel_stehen_in_fehlt`
    („keiner der sieben Ordner auf dieser Maschine" — `/var`, `/opt`,
    `/root`, `/boot`, `/srv`, `/media`, `/mnt`);
    `test_k42_stufe2.py::TestPruefliste::test_fehlt_enthaelt_sensible_home_pfade`
    (der Test setzt `HOME`, `Path.home()` liest unter Windows
    `USERPROFILE`);
    `test_k42_stufe3.py::test_einrichten_secrets_berechtigungen`
    (`assert 438 == 384`: `secrets.json` hat 0o666 statt 0o600, unter
    Windows setzt `chmod` nur den Schreibschutz).
  - `test_hm245_kaefig.py::test_symlink_zuhause_nicht_in_fehlt` legt einen
    Symlink an, ohne wie `test_bauauftrag.py` bei fehlendem Recht zu
    überspringen (`OSError` [WinError 1314]).

  **Den ersten Schritt trifft keiner.** `werkbank.py bau` lädt `kaefig` nur
  über den Import am Kopf von `werkbank.py`; der gelingt unter Windows (nur
  die Standardbibliothek), und `bau.py` ruft den Käfig nicht. Gerufen wird er
  nur vom Verb `consultant`, einer späteren Verbgruppe (Frage 3). Jeder Fall
  von `bau` ist grün. Der Fix gehört in die Tests: eine Weiche, die unter
  Windows mit Grund überspringt und unter Linux weiter nicht (dort laufen die
  Fälle mit echtem `bwrap`, „ohne Überspringen"). **Entschieden (Owner,
  2026-12-06):** vor den Bau.

  **Belegt 2026-12-06** nach dem Fix in `Feld H` (`2445a71` auf `bf7c439`,
  nur `tests/`): Schritt 3 erneut, gleiche Maschine und Umgebung — 2471
  passed, 14 skipped in 122 s, kein failed. Übersprungen, je mit Grund: die
  elf Fälle des Käfigs mit „Käfig nur unter Linux (…)" — `bwrap` (3),
  `/usr/bin/python3` (5), die sieben Ordner der Wurzel, `HOME` und
  `chmod 0o600` (je 1) —, dazu dreimal „Symlink nicht anlegbar": zweimal aus
  `test_bauauftrag.py`, einmal aus `test_hm245_kaefig.py`, der den Symlink
  jetzt ebenso abfängt. Gegenprobe: die vier geänderten Dateien am Stand
  `bf7c439` 12 failed und 23 passed, mit dem Fix 23 passed und 12 skipped.
  Unter Linux ist die Bedingung falsch, dort laufen alle zwölf weiter.

## Nach dem Lauf

Nach dem Muster der ersten beiden Läufe (`4cc915e`, `886e9b3`):

- **Dauer.** `kit-test.ps1` brauchte 82 und 97 Minuten, die Kit-Suite 26 und
  25 — rund achtmal so lange wie unter Linux. Die Suite der Werkbank brauchte
  unter Linux 55 s mit `-n auto`, unter Windows 113 und 122 s
  (2026-12-06). Ein langer Schritt läuft deshalb im eigenen pwsh-Fenster des
  Owners oder im Hintergrund, nie in einem Aufruf mit Zeitgrenze.
- **Abhaken** wie unter **Pflege** oben, dazu der Stand, an dem gefahren
  wurde. Sind alle Punkte belegt, gehen die Belege ins Archiv: Am Ende der
  Statuszelle jedes Eintrags steht „**Auf Windows belegt <Tag>**
  (`plans/windows-nachweis.md`, Stand `<hash>`): …“. Die abgehakten Punkte
  räumt die Bau-Maschine mit der nächsten Welle ab. **Der Punkt der
  Werkbank** hat keinen Eintrag im Archiv: Sein Beleg — Zahlen, Stand von
  `Feld H`, Python-Version, die übersprungenen Fälle mit Grund — kommt
  zusätzlich in Skizze H unter Frage 7.
- **Ein roter Punkt:** zuerst der Fix, nach den Regeln der Bau-Maschine. Der
  neue oder geänderte Test ist gegen den Stand vor dem Fix rot — ein zweiter
  Arbeitsbaum per `git worktree add --detach`, die Testdateien hinein, danach
  wieder entfernt. Beide Bahnen im Blick; `CHANGELOG.md` und die Statuszelle
  im Archiv ziehen mit. Ändert sich eine Zahl des README, wird sie an einer
  frischen Installation gemessen, und `doku/einrichtung.md` trägt die
  Dateizahl mit.
- **Gepusht wird nur auf Ansage des Owners.**

Fallen beim Fix, gesammelt beim Bau:

- Kein `$LASTEXITCODE` nach `Select-Object -First 1`, kein `2>&1` an
  nativen Befehlen unter `$ErrorActionPreference = 'Stop'`.
- `-match` ignoriert die Schreibweise: Ein Muster mit `[A-Z]` braucht
  `-cmatch`, sonst meldet die pwsh-Bahn mehr als `grep -E` auf der bash-Bahn
  (Wächter in `test_bl122`, aus dem Windows-Nachweis 2026-12-05).
- Ein Prompt mit Zeilenumbrüchen übersteht kein `.cmd`: Eine CLI-Attrappe der
  pwsh-Bahn ist unter Windows eine `.ps1` (`BL-117`). Eine Vorlage, die durch
  `str.format` geht, trägt die Klammern eines pwsh-Blocks doppelt. Ein
  Testwert mit führendem `/` kommt unter Git Bash als Windows-Pfad beim
  nativen Kind an.
- Jede neue Schreibweise für Umgebungsvariablen in `pwsh/lib.psm1` löst den
  Stolperdraht aus `test_bl328` aus; ausgenommen ist nur
  `[Environment]::SetEnvironmentVariable($name, $gesichert[$name])`. Ein neu
  exportierter Name wird im Harnisch neutralisiert oder steht mit Grund in
  `BEWUSST_STEHEN_GELASSEN`.
- In Python `text=True` immer mit `encoding="utf-8", errors="replace"`.
  Bahnen als Tupel parametrisieren, `("bash", "pwsh")`, nie als Liste
  (`test_bl130`).
- Texttests auf Entrypoints mit `ueberspringe_ohne_bahn`; Texttests auf
  README und doku an die Kit-Ablage binden, in einer Installation liegt dort
  die README des Projekts (`BL-307`).
- Briefings 45 von 45 Zeilen, der Hintergrund-Absatz byte-gleich.
- Ein neues Werkzeug braucht `--hilfe` und einen Eintrag in
  `HINTER_DEM_VERB` (`test_bl329`).
- Ein Test, der `bwrap`, `/usr/bin/python3`, die Ordner der Linux-Wurzel,
  `HOME` oder Rechte per `chmod` braucht, überspringt unter Windows mit Grund
  (`os.name == "nt"`); `Path.home()` liest dort `USERPROFILE`. Ein Symlink im
  Test fängt `OSError` ab („Symlink nicht anlegbar"): Ohne Entwicklermodus
  fehlt unter Windows das Recht (Werkbank-Suite, 2026-12-06).
- Echte CLI-Läufe kosten Geld: nur nach Zustimmung des Owners.
