# Windows-Nachweis — gesammelt

**Wozu diese Datei:** Gebaut wird auf der Linux-Maschine, und dort liegt kein
`pwsh`. Was eine Welle nur blind schreiben konnte, belegt erst ein Lauf auf
der Windows-Maschine. Die Übergaben nannten es je Welle unter **Nachweis** —
in Dateien, die der letzte Bau-Commit ihrer Übergabe löscht. Hier steht es
gesammelt, bis Windows gelaufen ist: oben die Befehle für die pwsh-Sitzung,
unten je Eintrag ein Punkt zum Abhaken.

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

## Befehle für die pwsh-Sitzung

Im Kit-Klon auf dem Stand dieser Datei, in einer **neuen** pwsh-Sitzung.
Nennt Schritt 2 den Interpreter anders als `python` (`python3`, `py`), gilt
dieser Name auch in den Schritten 3 und 5.

```powershell
# 1. Umgebung bereinigen: ohne CLAUDE*, TEAM_*, PSExecutionPolicyPreference
Get-ChildItem Env: | Where-Object { $_.Name -like 'CLAUDE*' -or $_.Name -like 'TEAM_*' -or $_.Name -eq 'PSExecutionPolicyPreference' } | ForEach-Object { Remove-Item "Env:$($_.Name)" }

# 2. Die Maschine selbst, samt Messung des Python-Starts
pwsh -File pwsh/pruefe-windows.ps1

# 3. Die Einzelfaelle; -rs nennt jeden uebersprungenen Fall mit Grund
python -m pytest -q -rs `
  geteilt/tests/test_bl345_cmd_liest_den_schraegstrich_nicht_als_schalter.py `
  geteilt/tests/test_bl346_warten_ohne_kennung_nimmt_nur_eigene_laeufe.py `
  geteilt/tests/test_bl112_prompt_gleichstand.py `
  geteilt/tests/test_bl117_prompt_gleichstand_am_lauf.py `
  geteilt/tests/test_bl359_warten_bleibt_in_der_sitzung_start_neben_keinem_lauf.py `
  geteilt/tests/test_bl360_die_dauer_der_suite_steht_im_prompt.py `
  geteilt/tests/test_bl363_xdist_ueber_die_addopts.py `
  geteilt/tests/test_bl361_der_python_start_wird_gemessen.py `
  geteilt/tests/test_bl365_alte_steuerzeichen_halten_nicht_an.py

# 4. kit-melden ueber die pwsh-Bahn, an einer Wegwerf-Installation
$probe = Join-Path ([IO.Path]::GetTempPath()) "kit-probe-$PID"
git init -q $probe
git -C $probe -c user.name=Probe -c user.email=probe@team-kit.local commit -q --allow-empty -m start
pwsh -File pwsh/install.ps1 $probe -NichtInteraktiv -NurPwsh -OhneSelbsttest
Push-Location $probe; .\kit-melden.cmd --hilfe; .\kit-melden.cmd --help; Pop-Location
Remove-Item -Recurse -Force $probe

# 5. Die ganze Bahn, danach die Kit-Suite
pwsh -File pwsh/kit-test.ps1
python -m pytest geteilt/tests -q
```

## Punkte

Je Punkt: der Eintrag mit seiner Welle, der Schritt oben, der ihn belegt, und
was dastehen muss.

- [ ] Der Hook selbst — beim Start der Sitzung im Windows-Klon stand
  „Windows-Nachweis offen: …" in der Oberfläche, und Claude legte diese
  Befehle vor. Auf der Bau-Maschine belegt ist er nur mit gesetztem
  `OS=Windows_NT`. Er läuft in Git Bash; findet Claude Code keine, nimmt es
  PowerShell, und statt der Zahl erscheint ein Hook-Fehler.
- [ ] `BL-345` (Welle A, gebaut 2026-12-04) — Schritt 3:
  `test_bl345_cmd_liest_den_schraegstrich_nicht_als_schalter.py::test_unter_windows_laeuft_ein_relativer_pfad_mit_schraegstrich`
  ist grün, mit echtem `cmd.exe` und `sub/probe.cmd` ohne Anführungszeichen
  (vor dem Fix Exit 1, danach 0). Mit diesem Punkt steigt `Feld B` auf den
  Zwei-Schritt-Weg um.
- [ ] `BL-346` (Welle A) — Schritt 3: die pwsh-Fälle von
  `test_bl346_…::test_der_nachsatz_nennt_die_kennung_und_ihre_herkunft`
  (der Nachsatz in `lib.psm1`), dazu `test_bl112` und `test_bl117`, die beide
  Bahnen gegeneinander halten.
- [ ] `BL-359` (Welle H1) — Schritt 3: der `OpenProcess`-Zweig der
  Lebendprüfung an einem echten Kind,
  `test_bl359_…::test_ein_zweites_start_neben_einem_laufenden_lauf_lehnt_ab`:
  Ein zweites `start` neben einem schlafenden Lauf endet mit 2.
- [ ] `BL-360` (Welle H1, Teil 3) — Schritt 3: die pwsh-Fälle von
  `test_bl360_…` — die Dauer des letzten Laufs steht im Prompt
  (`team_smoke_letzte_dauer`), über der Frist steht der Zwei-Schritt-Weg
  vorn, `team_smoke_auffrischen` baut neu.
- [ ] `BL-363` (Welle H1) — Schritt 3: die pwsh-Fälle von
  `test_bl363_…::test_die_selbstpruefung_sieht_die_addopts`; ein Hinweis des
  Werkzeugs bei Exit 0 kommt über `Team-Fehler` auf stderr an.
- [ ] `BL-361` (Welle H7) — Schritt 2: Die Zeile „Python-Start: im Mittel …
  ms" steht da. Schritt 3: die zwei pwsh-Fälle von
  `test_bl361_…::test_die_probe_warnt_bei_einem_langsamen_start` (eine
  Interpreter-Attrappe, die bei jedem Start schläft, und eine, die sofort
  endet).
- [ ] `BL-365` (Welle H7) — Schritt 3: Franks Feldfall über `frank.ps1`,
  `test_bl365_…::test_frank_stoppt_nicht_mehr_an_einem_alten_byte[pwsh]`.
- [ ] `BL-329` (Welle 2, Teil `kit-melden`) — Schritt 4:
  `.\kit-melden.cmd --hilfe` zeigt den Dateikopf (`Team-HilfeKopf`),
  `.\kit-melden.cmd --help` weiter die Hilfe von argparse.
- [ ] Die ganze Bahn — Schritt 5: `kit-test.ps1` und die Kit-Suite sind grün.
  Ein Signal ist das erst mit Welle C der Übergabe zu `BL-344` bis `BL-357`
  (`BL-347`, `BL-348`). Bis dahin gelten 2 failed in `test_bl326` als bekannt
  (`BL-347`); ein Rot an dieser Stelle sagt nichts über die Punkte oben.
