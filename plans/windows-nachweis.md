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
dieser Name auch in den Schritten 3 und 5. Meldet Schritt 2 „Python startet
langsam" oder „AMD Software laeuft", erst die Ursache beheben: Sonst laufen
die Schritte 3 und 5 ein Vielfaches länger, und zeitkritische Fälle reißen
ihre Fristen (`BL-361`).

```powershell
# 1. Umgebung bereinigen: ohne CLAUDE*, TEAM_*, PSExecutionPolicyPreference
Get-ChildItem Env: | Where-Object { $_.Name -like 'CLAUDE*' -or $_.Name -like 'TEAM_*' -or $_.Name -eq 'PSExecutionPolicyPreference' } | ForEach-Object { Remove-Item "Env:$($_.Name)" }

# 1b. AMD Software beenden (BL-361): Sie fuehrt python.exe als Spiel und
#     bremst zeitweise jeden Start - die Messung in Schritt 2 sieht nur den
#     Moment; laeuft sie noch, nennt Schritt 2 sie beim Namen. Ihre
#     Autostart-Aufgaben StartCN und StartDVR holt ein AMD-Update zurueck.
Stop-Process -Name RadeonSoftware, cncmd -ErrorAction SilentlyContinue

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
  geteilt/tests/test_bl365_alte_steuerzeichen_halten_nicht_an.py `
  geteilt/tests/test_bl326_abgebrochener_rollenaufruf.py `
  geteilt/tests/test_bl348_roter_installer_selbsttest_ist_gefahren.py `
  geteilt/tests/test_bl349_350_team_status_spricht_auf_der_pwsh_bahn.py `
  geteilt/tests/test_bl143_architekt_bucht_abo.py `
  geteilt/tests/test_bl229_pwsh_dateien_parsen.py `
  geteilt/tests/test_bl330_333_336_startpruefung.py `
  geteilt/tests/test_bl330_pruefen_ohne_start.py `
  geteilt/tests/test_bl344_367_basis_nach_dem_update.py `
  geteilt/tests/test_bl355_357_rueckkanal_fuer_fremde.py `
  geteilt/tests/test_bl329_hilfe_aller_werkzeuge.py

# 4. kit-melden und --pruefen ueber die pwsh-Bahn, an einer Wegwerf-Installation
$probe = Join-Path ([IO.Path]::GetTempPath()) "kit-probe-$PID"
git init -q $probe
git -C $probe -c user.name=Probe -c user.email=probe@team-kit.local commit -q --allow-empty -m start
pwsh -File pwsh/install.ps1 $probe -NichtInteraktiv -NurPwsh -OhneSelbsttest
Push-Location $probe; .\kit-melden.cmd --hilfe; .\kit-melden.cmd --help
.\team-status.cmd --hilfe 2>&1 | Select-Object -First 2
git add -A; git -c user.name=Probe -c user.email=probe@team-kit.local commit -q -m inst
.\vollautomatik.cmd --pruefen; "Exit $LASTEXITCODE"
$env:TEAM_REDTEAM_FOCUS = 'x'; .\vollautomatik.cmd --pruefen && 'weiter'; "Exit $LASTEXITCODE"; Remove-Item Env:TEAM_REDTEAM_FOCUS
(Get-ChildItem .team-logs -Filter 'vollautomatik-*.log' -ErrorAction SilentlyContinue).Count
Pop-Location; Remove-Item -Recurse -Force $probe

# 5. Die ganze Bahn, danach die Kit-Suite
pwsh -File pwsh/kit-test.ps1
python -m pytest geteilt/tests -q
```

## Punkte

Je Punkt: der Eintrag mit seiner Welle, der Schritt oben, der ihn belegt, und
was dastehen muss.

- [x] Der Hook selbst — beim Start der Sitzung im Windows-Klon stand
  „Windows-Nachweis offen: …" in der Oberfläche, und Claude legte diese
  Befehle vor. Auf der Bau-Maschine belegt ist er nur mit gesetztem
  `OS=Windows_NT`. Er läuft in Git Bash; findet Claude Code keine, nimmt es
  PowerShell, und statt der Zahl erscheint ein Hook-Fehler.
  **Belegt 2026-12-05:** Claudes Seite am 2026-12-04 — der Kontext kam mit
  der Zahl 21 an, ohne Hook-Fehler, und Claude legte die Befehle vor. Die
  Zeile in der Oberfläche bestätigte der Owner am 2026-12-05: Beim Start der
  Sitzung stand „Windows-Nachweis offen: 3 …".
- [x] `BL-345` (Welle A, gebaut 2026-12-04) — Schritt 3:
  `test_bl345_cmd_liest_den_schraegstrich_nicht_als_schalter.py::test_unter_windows_laeuft_ein_relativer_pfad_mit_schraegstrich`
  ist grün, mit echtem `cmd.exe` und `sub/probe.cmd` ohne Anführungszeichen
  (vor dem Fix Exit 1, danach 0). Mit diesem Punkt steigt `Feld B` auf den
  Zwei-Schritt-Weg um.
  **Belegt 2026-12-04:** grün mit echtem `cmd.exe`, die Datei 21/21.
- [x] `BL-346` (Welle A) — Schritt 3: die pwsh-Fälle von
  `test_bl346_…::test_der_nachsatz_nennt_die_kennung_und_ihre_herkunft`
  (der Nachsatz in `lib.psm1`), dazu `test_bl112` und `test_bl117`, die beide
  Bahnen gegeneinander halten.
  **Belegt 2026-12-04:** der `[pwsh]`-Fall grün, `test_bl112` 12/12.
  `test_bl117` überspringt im Kit alle fünf Fälle (er braucht eine
  installierte Ablage mit beiden Bahnen); in einer Wegwerf-Installation mit
  beiden Bahnen 5/5 grün.
- [x] `BL-359` (Welle H1) — Schritt 3: der `OpenProcess`-Zweig der
  Lebendprüfung an einem echten Kind,
  `test_bl359_…::test_ein_zweites_start_neben_einem_laufenden_lauf_lehnt_ab`:
  Ein zweites `start` neben einem schlafenden Lauf endet mit 2.
  **Belegt 2026-12-04:** grün; die Datei 6/6, übersprungen nur der POSIX-Zweig.
- [x] `BL-360` (Welle H1, Teil 3) — Schritt 3: die pwsh-Fälle von
  `test_bl360_…` — die Dauer des letzten Laufs steht im Prompt
  (`team_smoke_letzte_dauer`), über der Frist steht der Zwei-Schritt-Weg
  vorn, `team_smoke_auffrischen` baut neu.
  **Belegt 2026-12-04:** die Datei 10/10 grün.
- [x] `BL-363` (Welle H1) — Schritt 3: die pwsh-Fälle von
  `test_bl363_…::test_die_selbstpruefung_sieht_die_addopts`; ein Hinweis des
  Werkzeugs bei Exit 0 kommt über `Team-Fehler` auf stderr an.
  **Belegt 2026-12-04:** `[pwsh]` grün, die Datei 14/14.
- [x] `BL-361` (Welle H7) — Schritt 2: Die Zeile „Python-Start: im Mittel …
  ms" steht da. Schritt 3: die zwei pwsh-Fälle von
  `test_bl361_…::test_die_probe_warnt_bei_einem_langsamen_start` (eine
  Interpreter-Attrappe, die bei jedem Start schläft, und eine, die sofort
  endet).
  **Rot 2026-12-04, Befund:** Schritt 2 meldete „git fehlt" und „Python fehlt"
  — beide „gefunden, aber nicht lauffaehig (Exit )", obwohl beide liefen —,
  die Messzeile fehlte, und beide Fälle in Schritt 3 waren rot. Ursache: Die
  Kandidatenschleife von `pwsh/pruefe-windows.ps1` las `$LASTEXITCODE` nach
  `… | Select-Object -First 1`; die Pipeline endet vorzeitig, und unter
  pwsh 7.7.0 bleibt der Wert leer. **Fix:** erst vollständig einsammeln,
  dann den Code lesen; Wächter und Attrappenfall in
  `test_bl122_native_exitcode.py`, am alten Stand rot. **Danach belegt
  2026-12-04:** „Python-Start: im Mittel 20 ms je Start", Schritt 2 mit 0 Fehlern
  und Exit 0, `test_bl361` 6/6.
  **Nachtrag 2026-12-05 (Entscheid des Owners):** Weil die Messung nur den
  Moment sieht, nennt die Probe eine laufende AMD Software jetzt auch bei
  schnellem Start beim Namen. Auf Windows gebaut und gefahren: `test_bl361`
  9/9, die drei neuen Fälle gegen den alten Stand rot.
- [x] `BL-365` (Welle H7) — Schritt 3: Franks Feldfall über `frank.ps1`,
  `test_bl365_…::test_frank_stoppt_nicht_mehr_an_einem_alten_byte[pwsh]`.
  **Belegt 2026-12-04:** `[pwsh]` grün, die Datei 7/7.
- [x] `BL-329` (Welle 2, Teil `kit-melden`) — Schritt 4:
  `.\kit-melden.cmd --hilfe` zeigt den Dateikopf (`Team-HilfeKopf`),
  `.\kit-melden.cmd --help` weiter die Hilfe von argparse.
  **Belegt 2026-12-04:** `--hilfe` druckt den Dateikopf („kit-melden.ps1 —
  Rueckkanal Feld -> Kit …"), `--help` die Hilfe von argparse („usage:
  kit_meldung.py …").
- [x] `BL-347` (Welle C, gebaut 2026-12-04) — Schritt 3:
  `test_bl326_abgebrochener_rollenaufruf.py` ohne failed. Die beiden
  `[bash]`-Fälle, die vorher mit `TimeoutExpired` in `_abschiessen()` endeten,
  sind grün:
  `test_bl326_…::test_ein_abgebrochener_aufruf_hinterlaesst_seinen_stub[bash]`
  und
  `test_bl326_…::test_auch_der_api_fallback_steht_vorher_als_stub_im_log[bash]`;
  dazu `test_bl326_…::test_das_aufraeumen_wartet_nicht_auf_einen_ueberlebenden_enkel`.
  **Belegt 2026-12-04:** `test_bl326` 30/30; beide `[bash]`-Fälle und der
  Enkel-Fall grün.
- [x] `BL-348` (Welle C) — Schritt 3: `test_bl348_…` grün, die bash-Fälle mit
  Git Bash. Schritt 5: In Schritt 2 von `kit-test.ps1` steht „[ok] der
  Installer hat seine Regressionstests wirklich gefahren (BL-127)" — der grüne
  Zweig der neuen Auswertung, die jetzt drei Zeilen liest. Den roten Zweig
  („gefahren, aber rot") fährt nur ein roter Installer-Selbsttest; belegt ist
  er am bash-Zwilling auf der Bau-Maschine.
  **Belegt 2026-12-04:** Schritt 3 — `test_bl348` 11/11, die bash-Fälle mit
  Git Bash. Schritt 5 — im Neulauf nach dem Fix (Stand `8c838c5`) steht in
  Schritt 2 von `kit-test.ps1` „[ok] der Installer hat seine
  Regressionstests wirklich gefahren (BL-127)".
- [x] `BL-349` (Welle B, gebaut 2026-12-04) — Schritt 3: alle Fälle von
  `test_bl349_350_…` grün, besonders
  `test_bl349_350_…::test_die_buchung_druckt_zeile_und_hinweis` (beide
  Buchungswege drucken „… angelegt: 6.9315 USD (abo)" und den Hinweis aus
  `BL-252`), `test_bl349_350_…::test_ein_rotes_werkzeug_mit_ausgabe_endet_rot`
  (Exit 3) und
  `test_bl349_350_…::test_rollen_abschluss_mit_roter_zweiter_haelfte_endet_rot`
  (Exit 1); dazu
  `test_bl143_…::test_die_meldung_nennt_die_achse_auch_ueber_den_wrapper[pwsh]`.
  **Belegt 2026-12-04:** `test_bl349_350` 6/6 mit den drei genannten Fällen,
  `test_bl143` 10/10 samt `[pwsh]`.
- [x] `BL-350` (Welle B) — Schritt 3: `test_bl229_…` mit allen vier Fällen
  grün; die Sonde prüft jetzt auch den Tokenstrom:
  `test_bl229_…::test_ein_block_der_mitten_in_der_zeile_endet_wird_gemeldet`
  meldet genau Zeile 4,
  `test_bl229_…::test_einzeiler_und_zeilenkommentare_gehen_durch` meldet
  nichts. Dazu `test_bl349_350_…::test_die_hilfe_druckt_nichts_auf_stderr`.
  Schritt 4: `.\team-status.cmd --hilfe` beginnt mit „team-status.ps1 —",
  keine Fehlerzeile davor.
  **Belegt 2026-12-04:** `test_bl229` 4/4 mit beiden genannten Fällen, der
  stderr-Fall grün; Schritt 4: Die erste Zeile ist „team-status.ps1 —
  Monitoring-Dashboard …", keine Fehlerzeile davor.
- [x] `BL-333` (Welle 3, gebaut 2026-12-04) — Schritt 3: die pwsh-Fälle von
  `test_bl330_333_336_…`. Ralph hält vor dem ersten Aufruf an, wenn der Plan
  nicht committet ist (Exit 2, die CLI-Attrappe bleibt ungerufen):
  `test_bl330_333_336_…::test_ralph_baut_nicht_auf_einem_ungetrackten_plan[pwsh]`
  und `test_bl330_333_336_…::test_ralph_baut_nicht_auf_einem_geaenderten_plan[pwsh]`;
  er warnt genau einmal vor einem schmutzigen Baum
  (`test_bl330_333_336_…::test_ralph_warnt_einmal_vor_einem_schmutzigen_baum[pwsh]`),
  meldet einen hinterlassenen Stash
  (`test_bl330_333_336_…::test_ralph_meldet_einen_hinterlassenen_stash[pwsh]`)
  und bleibt mit sauberem Plan still
  (`test_bl330_333_336_…::test_ralph_mit_sauberem_plan_bleibt_still[pwsh]`).
  Dazu die Vollautomatik:
  `test_bl330_333_336_…::test_ein_ungetrackter_plan_startet_keinen_bau[pwsh]`.
  **Belegt 2026-12-04:** alle sechs genannten `[pwsh]`-Fälle grün, die Datei
  42/42.
- [x] `BL-336` (Welle 3) — Schritt 3: ohne Fokus Exit 2
  (`test_bl330_333_336_…::test_ohne_fokus_startet_kein_lauf[pwsh]`), mit
  `TEAM_REDTEAM_OHNE_FOKUS=1` läuft sie
  (`test_bl330_333_336_…::test_ohne_fokus_auf_ansage_faehrt_der_lauf[pwsh]`),
  `AB_PHASE=4` braucht keinen
  (`test_bl330_333_336_…::test_nur_die_fixphase_braucht_keinen_fokus[pwsh]`),
  der wortgleiche Fokus steht vor Phase 1
  (`test_bl330_333_336_…::test_der_wortgleiche_fokus_steht_vor_phase_1[pwsh]`),
  und der Fokus des Laufs überlebt die Pause
  (`test_bl330_333_336_…::test_der_zeiger_traegt_den_fokus_des_laufs[pwsh]`,
  `test_bl330_333_336_…::test_die_wiederaufnahme_gibt_marv_den_fokus_des_laufs[pwsh]`).
  Schritt 5: Der Trockenlauf von `kit-test.ps1` (Schritt 9/9) läuft mit
  gesetztem Fokus durch.
  **Belegt 2026-12-05:** Schritt 3 am 2026-12-04 — alle sechs `[pwsh]`-Fälle
  grün. Schritt 5 am 2026-12-05 (Stand `e2ccee3`) — der Trockenlauf in
  Schritt 9/9 von `kit-test.ps1` lief mit gesetztem Fokus durch:
  „Vollautomatik läuft durch (Exit 0)", Ralph hat quittiert, Harry und Marv
  haben gesweept, der Abschlussbericht erscheint, keine echten CLI-Kosten.
- [x] `BL-330` (Welle 3) — Schritt 3: Die Warnung der Startprüfung steht vor
  „=== PHASE 1" und kehrt im Abschlussbericht wieder:
  `test_bl330_333_336_…::test_die_warnung_kehrt_im_abschlussbericht_wieder[pwsh]`.
  **Belegt 2026-12-04:** `[pwsh]` grün.
- [x] `--pruefen` (Folgepunkt aus `BL-330`, gebaut 2026-12-04, vierte
  Sitzung) — Schritt 3: alle `[pwsh]`-Fälle von
  `test_bl330_pruefen_ohne_start.py` grün. Besonders
  `test_bl330_pruefen_…::test_pruefen_laesst_den_stub_ungesichtet[pwsh]`
  (Exit 2, der Stub ohne `team_gesichtet`, danach hält der echte Start mit
  42 an — der Schalter `-NurLesen` in `team_wiederanlauf_pruefen`),
  `test_bl330_pruefen_…::test_pruefen_startet_nichts_und_schreibt_kein_lauf_log[pwsh]`
  (kein `vollautomatik-*.log`, der `Log`-Helfer schreibt nicht) und
  `test_bl330_pruefen_…::test_pruefen_verwirft_den_zeiger_nicht[von-vorn-pwsh]`.
  Schritt 4, an der echten Installation: Ohne Fokus stehen „Kein
  Red-Team-Fokus", „Ein Start hielte an" und `Exit 2`; mit Fokus „nichts zu
  melden", `weiter` und `Exit 0` (das `&&` von pwsh 7 an einer `.cmd`); die
  Zahl der Lauf-Logs darunter ist `0`.
  **Belegt 2026-12-04:** die Datei 20/20 mit den drei genannten Fällen.
  Schritt 4: ohne Fokus „Kein Red-Team-Fokus", „Ein Start hielte an" und
  `Exit 2`; mit Fokus „nichts zu melden", `weiter` und `Exit 0`; Lauf-Logs
  `0`.
- [x] `BL-344` und `BL-367` (Welle D und H3, gebaut 2026-12-04, vierte
  Sitzung) — Schritt 3: `test_bl344_367_basis_nach_dem_update.py` ohne
  failed. Der eine pwsh-Fall ist das Update durch `install.ps1`,
  `test_bl344_367_…::test_das_update_eines_bestandsprojekts[pwsh]`: Danach
  steht `/backups/` in der `.gitignore`, `backups/` nicht mehr, und die
  Ausgabe nennt `Kit-BL-367`. Die übrigen Fälle sind Python und laufen dort
  mit `git merge-file` und `git check-ignore` von Git for Windows.
  **Belegt 2026-12-04:** die Datei 15/15, der `[pwsh]`-Fall grün.
- [x] `BL-355` und `BL-357` (Welle F, gebaut 2026-12-04, vierte Sitzung) —
  Schritt 3: `test_bl355_357_rueckkanal_fuer_fremde.py` ohne failed; der
  Eingang gegen den Server auf 127.0.0.1 läuft auch unter Windows (die
  Proxy-Variablen nimmt der Test weg), übersprungen ist nur
  `test_bl355_357_…::test_mit_angemeldetem_gh_fragt_es_ueber_gh` (die
  `gh`-Attrappe ist ein sh-Skript). Von Hand, im Kit-Klon:
  `python geteilt/kit-eingang.py; "Exit $LASTEXITCODE"` nennt den Eingang
  (Exit 0 oder 3) oder sagt „NICHT geprüft" (Exit 2) — nie „nichts offen"
  ohne Antwort.
  **Belegt 2026-12-04:** 15 grün, übersprungen nur der `gh`-Fall.
  `kit-eingang.py`: „nichts offen — kein Pull Request, kein Issue" über die
  öffentliche API, Exit 0.
- [x] `BL-329`, der Folgepunkt (gebaut 2026-12-04, vierte Sitzung) —
  Schritt 3: `test_bl329_hilfe_aller_werkzeuge.py` ohne failed — jedes
  Werkzeug unter `team/tools/` mit `--hilfe`, `--help` und `-h` (Exit 0, der
  Kopf auf stdout, unter der Windows-Codepage ohne `UnicodeEncodeError`) und
  mit einem Bedienfehler (ein Satz, kein Traceback).
  **Belegt 2026-12-04:** 92/92 grün.
- [x] Die ganze Bahn — Schritt 5: `kit-test.ps1` und die Kit-Suite sind grün.
  Seit Welle C (`BL-347`, `BL-348`) ist das ein Signal: Erwartet ist kein
  failed, und ein Rot ist ein Befund wie die Punkte oben — mit dem Fix zuerst.
  **Rot 2026-12-04, Befund:** Im Lauf des Owners war die Kit-Suite rot mit genau
  zwei Fällen, beide aus `test_bl361` — der Befund dort, inzwischen gefixt.
  `kit-test.ps1` endete nach Lage der Spuren grün. **Neulauf nach dem Fix**
  (2026-12-04, Stand `8c838c5`), auf Anweisung des Owners in Schritt 6c
  abgebrochen: Schritte 1 bis 6b grün, ohne rote Zeile — drei
  Suite-Durchgänge in Installationen mit je 1979 grün und 542 übersprungen,
  die README-Zahlen gemessen (2521 Fälle). AMD Software lief dabei; der
  Python-Start lag vorher und nachher bei 20 ms. Steht aus: Schritt 5 ganz,
  nach Schritt 1b.
  **Belegt 2026-12-05** (Stand `e2ccee3`, nach Schritt 1b; AMD Software lief
  während des ganzen Laufs nicht, Schritt 2 mit 21 ms je Start und Exit 0):
  `kit-test.ps1` grün nach 82 min, die Schritte 1 bis 9 ohne rote Zeile,
  Schlusszeile „Selbstverifikation grün (pwsh-Bahn)"; die drei vollen
  Suite-Durchgänge mit je 1979 grün und 545 übersprungen, die README-Zahlen
  gemessen (2524 Fälle). Die Kit-Suite grün nach 26 min: 2490 passed,
  58 skipped, kein failed.
