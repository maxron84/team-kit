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

**Stand 2026-12-05:** Der erste Lauf ist abgeräumt — 21 Punkte, belegt am
2026-12-04 und 2026-12-05 (Stand `4cc915e`); die Belege stehen im
[Archiv](backlog-archiv.md), je Eintrag „Auf Windows belegt". Die Punkte unten
stammen aus den Paketen danach. **Gefahren wird erst nach Welle 5** (Entscheid
des Owners vom 2026-12-05): ein Lauf für alle Pakete — Regeltexte,
Fix-Phase, CLI-Aufruf — statt eines je Paket. Welle 5 mit H6 (der
CLI-Aufruf) ist seit 2026-12-05 gebaut, ebenso die Mechanik aus `BL-351`
(vom Owner bestätigt, vor dem Windows-Lauf). Der Lauf kann kommen: Gebaut
und gepusht ist alles bis `6b75e1b`, gefahren wird am Stand von
`origin/master`. Was nach dem Lauf zu tun ist und welche Fallen ein Fix auf
der pwsh-Bahn kennt, steht ganz unten unter **Nach dem Lauf**.

**Gefahren am 2026-12-05 und 2026-12-06 — alle 13 Punkte belegt, am Stand
`2183ed4`.** Die Befunde des Laufs lagen alle in Tests oder im Selbsttest,
keiner im Kit: fünf rote Fälle in Schritt 3 aus vier Testdateien (Fix
`217e518`) und die Platzhaltersuche von `kit-test.ps1` in Schritt 4 (Fix
`2183ed4`). Sie stehen bei ihren Punkten; die Fallen daraus sind unten
nachgetragen. Die Belege stehen auch im Archiv, je Eintrag „Auf Windows
belegt".

## Befehle für die pwsh-Sitzung

Im Kit-Klon auf dem Stand dieser Datei, in einer **neuen** pwsh-Sitzung.
Nennt Schritt 2 den Interpreter anders als `python` (`python3`, `py`), gilt
dieser Name auch in den Schritten 3 und 4. Meldet Schritt 2 „Python startet
langsam" oder „AMD Software laeuft", erst die Ursache beheben: Sonst laufen
die Schritte 3 und 4 ein Vielfaches länger, und zeitkritische Fälle reißen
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
  geteilt/tests/test_bl351_372_374_frank_und_der_mensch.py `
  geteilt/tests/test_bl369_changelog_im_unreleased_block.py `
  geteilt/tests/test_bl341_360_376_ende_der_fixphase.py `
  geteilt/tests/test_bl353_die_konsole_des_menschen.py `
  geteilt/tests/test_bl375_die_auswerteregel_zieht_mit.py `
  geteilt/tests/test_bl275_modulvariablen_sind_exportiert.py `
  geteilt/tests/test_bl200_konfig_abgleich.py `
  geteilt/tests/test_bl112_prompt_gleichstand.py `
  geteilt/tests/test_bl229_pwsh_dateien_parsen.py `
  geteilt/tests/test_bl122_native_exitcode.py `
  geteilt/tests/test_bl337_mehrere_ergebnisse_einer_sitzung.py `
  geteilt/tests/test_bl362_370_die_umgebung_des_cli_aufrufs.py `
  geteilt/tests/test_bl351_die_gegenprobe_als_mechanik.py

# 4. Die ganze Bahn, danach die Kit-Suite
pwsh -File pwsh/kit-test.ps1
python -m pytest geteilt/tests -q
```

## Punkte

Je Punkt: der Eintrag mit seiner Welle, der Schritt oben, der ihn belegt, und
was dastehen muss.

- [x] `BL-372` (Welle H5, gebaut 2026-12-05) — Schritt 3: der Ausgang 46 von
  `frank.ps1` an einer CLI-Attrappe.
  `test_bl351_372_374_…::test_der_teilfix_bleibt_und_der_lauf_geht_weiter[pwsh]`
  — Exit 46, der Teilfix-Commit bleibt, die Statusänderung ist committet
  (`team_eskalation_sichern`), `src/rest.py` verworfen, der Baum sauber, kein
  `.frank-attempts`. `test_bl351_372_374_…::test_ohne_commit_kein_rollback_und_kein_fehlversuch[pwsh]`
  — Exit 46, der Status im HEAD. Dazu die Fix-Phase:
  `test_bl351_372_374_…::test_pwsh_die_fixphase_nimmt_den_naechsten_fund` —
  `fixphase.ps1` liest 46 als Ausgang, Runde 2 fixt HM-8, der Bericht nennt
  „1 Fund(e) warten auf den Menschen" und HM-7 mit seinem Halbsatz.
  **Rot 2026-12-05, Befund** (Stand `55ea8d2`): Beide `[pwsh]`-Fälle
  scheiterten, bevor `frank.ps1` lief — `KeyError` in `FRANK_PWSH.format()`.
  Die Vorlage geht durch `str.format` wie ihr bash-Zwilling, trug aber die
  Klammern des pwsh-Blocks einfach; `format` las den Block als Platzhalter.
  Ein Testfehler, nicht im Kit. **Fix:** die Klammern doppelt. Am Stand vor
  `BL-372` (`f2b4739`) sind beide Fälle auf beiden Bahnen rot — Exit 43 beim
  Teilfix, Exit 1 ohne Commit, das Feldbild.
  **Danach belegt 2026-12-05** (Stand `2183ed4`): beide `[pwsh]`-Fälle grün — Exit 46,
  der Teilfix bleibt, der Status ist committet, kein `.frank-attempts`; die
  Fix-Phase der pwsh-Bahn nimmt den nächsten Fund. Die Datei 17/17.
- [x] `BL-374` (Welle H5) — Schritt 3: `Team-Werkzeug` reicht einen Halbsatz
  mit Anführungszeichen und Umlauten unverändert an `beutebuch.py` weiter,
  `test_bl351_372_374_…::test_pwsh_reicht_den_halbsatz_unveraendert_weiter`.
  **Belegt 2026-12-05** (Stand `2183ed4`): grün, der Halbsatz kommt unverändert an.
- [x] `BL-369` (Welle H5) — Schritt 3: `team_changelog_pruefen` in
  `pwsh/lib.psm1`, gerufen von `frank.ps1` und `ralph.ps1`.
  `test_bl369_…::test_frank_meldet_einen_eintrag_unter_der_version[pwsh]` —
  Exit 0, „Dreisatz verifiziert", und der Hinweis mit `CHANGELOG.md:` und
  `Kit-BL-369`; `test_bl369_…::test_frank_mit_eintrag_im_block_bleibt_still[pwsh]`
  — kein Hinweis; `test_bl369_…::test_ralph_meldet_eine_stufe_ohne_eintrag[pwsh]`
  — „Promise erhalten" und „nichts in den [Unreleased]-Block". Den Weg über
  `-Zurueck` in den Abschlussbericht von `vollautomatik.ps1` fährt Schritt 4.
  **Belegt 2026-12-06** (Stand `2183ed4`): Schritt 3 am 2026-12-05 — die drei `[pwsh]`-Fälle
  grün, die Datei 22/22. Schritt 4 am 2026-12-06: Der Trockenlauf von
  `kit-test.ps1` läuft über den Weg mit `-Zurueck` durch (Exit 0);
  nachgefahren an einer frischen Installation, gibt Ralph dort den Hinweis
  „nichts in den [Unreleased]-Block". Ein Direktaufruf von
  `team_changelog_pruefen -Zurueck` mit einem Eintrag unter der alten Version
  gibt die drei Hinweiszeilen zurück, ohne Fehlplatz keine.
- [x] `BL-341` (Welle 4, gebaut 2026-12-05) — Schritt 3: die volle Suite
  nach dem letzten Fix, in `vollautomatik.ps1` (`Fix-Start-Merken`,
  `Voller-Smoke-Am-Phasenende`).
  `test_bl341_360_376_…::test_nach_dem_letzten_fix_misst_die_volle_suite[pwsh]`
  — Exit 44, „Volle Suite ROT am Ende der Fix-Phase" mit `Kit-BL-341`, „GATE
  ROT"; `test_bl341_360_376_…::test_ohne_commit_in_der_fixphase_keine_volle_suite[pwsh]`
  — Exit 0, keine volle Suite.
  **Rot 2026-12-05, Befund** (Stand `55ea8d2`): Beide genannten Fälle grün,
  aber `test_bl341_360_376_…::test_ein_paralleler_lauf_wird_nicht_ueberrannt`
  (nur bash, unter Git Bash) endete mit Exit 44 und „GATE ROT". Die bash-Bahn
  erkennt den Parallellauf an `ps -eo args=`; die MSYS-`ps` zeigt keine
  Kommandozeilen, und die Bibliothek fällt dort bewusst auf das alte Verhalten
  zurück (`BL-159`, `test_bl207`). Den pwsh-Zweig desselben Schutzes in
  `vollautomatik.ps1` prüfte kein Test. **Fix:** Der Fall läuft für beide
  Bahnen; bash überspringt ohne Kommandozeilen in `ps`, mit dem Grund aus
  `test_bl207`, und der pwsh-Zwilling liest `Win32_Process`. Gegenprobe: Mit
  abgeschaltetem Schutz in `vollautomatik.ps1` ist `[pwsh]` rot.
  **Danach belegt 2026-12-05** (Stand `2183ed4`): beide genannten `[pwsh]`-Fälle grün,
  ebenso der pwsh-Zwilling des Parallellaufs — „Es läuft noch ein
  Verifikationslauf", „NICHT gemessen", kein Gate; `[bash]` übersprungen mit
  dem Grund aus `test_bl207`. Die Datei 14 grün, 1 übersprungen.
- [x] `BL-360` (Welle H5, Teil 4) — Schritt 3: die Dauer im Bericht der
  pwsh-Bahn. `test_bl341_360_376_…::test_der_bericht_nennt_die_dauer_und_warnt_ab_drei_vierteln[pwsh]`
  — „Suite-Dauer: zuletzt …" und die Warnung ab 75 %;
  `test_bl341_360_376_…::test_ohne_messung_heisst_die_dauer_unbekannt[pwsh]`.
  **Belegt 2026-12-05** (Stand `2183ed4`): beide `[pwsh]`-Fälle grün.
- [x] `BL-376` (Welle H5) — Schritt 3:
  `test_bl341_360_376_…::test_ein_regulaeres_ende_in_der_letzten_runde_warnt_nicht[pwsh]`
  — keine Rundenlimit-Warnung; `test_bl341_360_376_…::test_arbeit_bis_zum_limit_warnt_wie_bisher[pwsh]`
  — die Warnung steht da.
  **Belegt 2026-12-05** (Stand `2183ed4`): beide `[pwsh]`-Fälle grün.
- [x] `BL-353` (Welle E, das Werkzeug) — Schritt 3, nur unter Windows
  gefahren: `test_bl353_…::test_ein_gruener_befehl_ist_gruen`,
  `test_bl353_…::test_ein_strg_c_in_der_eigenen_konsole_ist_rot` (Exit 3,
  „ROT" und „os.kill(pid, 0)"), `test_bl353_…::test_die_frist_bricht_ab_und_sagt_nicht_geprueft`,
  dazu die Vollautomatik: `test_bl353_…::test_die_vollautomatik_setzt_bei_roter_probe_das_gate`
  (Exit 44, „Konsolenprobe ROT"), `test_bl353_…::test_die_vollautomatik_mit_gruener_probe_endet_gruen`
  und `test_bl353_…::test_im_trockenlauf_keine_probe`. **Achtung:** Der rote
  Fall schickt ein Strg+C — nur in die eigene, verborgene Konsole der Probe.
  Bricht stattdessen die pwsh-Sitzung oder pytest selbst ab, hat das Ereignis
  die Probe verlassen: ein Befund, der Fix zuerst. Schritt 4: Der Trockenlauf
  in Schritt 9/9 von `kit-test.ps1` endet weiter mit Exit 0, im Log steht
  „Konsolenprobe übersprungen — Trockenlauf".
  **Belegt 2026-12-06** (Stand `2183ed4`): Schritt 3 am 2026-12-05 — alle sechs Fälle grün,
  die Datei 10 grün, 1 übersprungen (der Fall für Plattformen ohne die Lage).
  Das Strg+C blieb in der Probe: pytest und die pwsh-Sitzung liefen durch.
  Schritt 4 am 2026-12-06: Der Trockenlauf in Schritt 9/9 von `kit-test.ps1` endet
  mit Exit 0; nachgefahren an einer frischen Installation mit Smoke-Test,
  steht im Log „Konsolenprobe übersprungen — Trockenlauf (TEAM_DRY_RUN=1,
  Kit-BL-353)".
- [x] `BL-375` (Welle H5, gebaut 2026-12-05) — Schritt 3: der Satz im
  Text aus `BL-325` der pwsh-Bibliothek,
  `test_bl375_…::test_der_satz_steht_bei_ralph_und_frank[pwsh]` und
  `test_bl375_…::test_mit_pfad_nennt_der_prompt_die_regel[pwsh]`; Franks
  Quittung über `team_auswerteregel_pruefen`,
  `test_bl375_…::test_franks_quittung_nennt_die_liegengebliebene_regel[pwsh]`
  (Exit 0, der Hinweis mit `src/app.py:2:`),
  `test_bl375_…::test_mit_nachgezogener_regel_schweigt_die_quittung[pwsh]`
  und `test_bl375_…::test_ohne_die_werte_keine_pruefung[pwsh]`. Die zwei
  neuen Werte sind exportiert und kommen nach dem Laden an:
  `test_bl275_…::test_jede_exportierte_variable_existiert_nach_dem_laden`.
  **Belegt 2026-12-05** (Stand `2183ed4`): die fünf `[pwsh]`-Fälle grün, die Datei 17/17;
  `test_bl275` 8/8.
- [x] `BL-337` (Welle 5, gebaut 2026-12-05) — Schritt 3: `Team-ClaudeSchreiben`
  streamt `stream-json` Zeile fuer Zeile in die Nebendatei, `Team-ClaudeAbschluss`
  ruft `kosten.py normalisieren`. An der Attrappe (eine `.cmd` vor einem
  Python-Skript): `test_bl337_…::test_die_cli_bekommt_stream_json[pwsh]`,
  `test_bl337_…::test_das_promise_im_ersten_ergebnis_zaehlt[pwsh]` (Exit 0),
  `test_bl337_…::test_die_kosten_bleiben_kumulativ[pwsh]` (1.1271, nicht
  2.0771), `test_bl337_…::test_das_turn_profil_summiert_und_benennt_die_spaete_antwort[pwsh]`
  („24 Turns" und der Merker, kein zweites `*.json`),
  `test_bl337_…::test_eine_spaete_fehlerantwort_nach_dem_promise_loest_keinen_fallback_aus[pwsh]`
  (ein Aufruf, „Späte Fehlerantwort"), `test_bl337_…::test_ohne_promise_bleibt_der_fallback[pwsh]`
  (zwei Aufrufe) und Ralph am lebenden Objekt:
  `test_bl337_…::test_ralph_quittiert_mit_dem_promise_aus_dem_ersten_ergebnis[pwsh]`
  — Exit 0, `.ralph-state` auf 34, „Promise erhalten". Dazu die Texte:
  `test_bl337_…::test_der_laufzeit_baustein_sagt_was_die_cli_tut[pwsh-SMOKE_ZEILE]`,
  `…[pwsh-SMOKE_SUFFIX]`, `test_bl337_…::test_die_meldung_des_vierten_ausgangs_sagt_was_die_cli_tut[pwsh]`.
  **Rot 2026-12-05, Befund** (Stand `55ea8d2`): Alle genannten Fälle grün bis
  auf Ralph am lebenden Objekt — Exit 1, „Abo-Aufruf fehlgeschlagen", beide
  Logs nicht als JSON lesbar. Die Attrappe der pwsh-Bahn war unter Windows ein
  `.cmd`, und `cmd.exe` schnitt Ralphs mehrzeiliges Briefing an der ersten
  Zeile ab, samt allen Schaltern dahinter: Sie bekam nur
  `-p "# Briefing — Ralph (Bau-Loop)"`, ohne `--output-format`. Die übrigen
  Fälle tragen einen einzeiligen Prompt. Ein Testfehler: `BL-117` hat den
  pwsh-Stub aus genau diesem Grund als `.ps1` entschieden. **Fix:** Der
  Starter der Attrappe ist unter Windows eine `.ps1` vor demselben
  Python-Skript. Am Stand vor `BL-337` (`b74855b`) ist der Fall auf beiden
  Bahnen rot — Ralph sieht nur die späte Antwort (1.1271 USD, kein Promise),
  das Feldbild.
  **Danach belegt 2026-12-05** (Stand `2183ed4`): alle genannten `[pwsh]`-Fälle grün,
  Ralph am lebenden Objekt mit Exit 0 und „Promise erhalten". Die Datei
  38/38.
- [x] `BL-362` (Welle H6) — Schritt 3: **Das Entfernen haelt im Kindprozess**
  (die Meldung fand 14 Namen im Kind, als sie im PowerShell-Werkzeug der
  Sitzung entfernt wurden). `test_bl362_370_…::test_die_cli_sieht_die_sitzungsvariablen_nicht[pwsh]`
  — keiner der 17 Namen im Kind, `CLAUDE_CONFIG_DIR` und
  `CLAUDE_CODE_USE_BEDROCK` da, und der Aufrufer traegt danach wieder alle;
  `test_bl362_370_…::test_der_api_schluessel_kommt_im_fallback_an[pwsh]`;
  `test_bl362_370_…::test_team_status_nennt_die_sitzung[pwsh]` (eine Zeile
  mit `Kit-BL-362`) und `test_bl362_370_…::test_team_status_schweigt_ohne_sitzung[pwsh]`.
  **Rot 2026-12-05, Befund** (Stand `55ea8d2`): Alle genannten Fälle grün,
  aber `test_bl362_370_…::test_die_cli_sieht_die_sitzungsvariablen_nicht[bash]`
  war unter Git Bash rot: `CLAUDE_CONFIG_DIR=/gewollt/konfig` kam als
  `C:/Program Files/Git/gewollt/konfig` an. MSYS schreibt einen Wert mit
  führendem `/` für ein natives Programm um — auf dem Weg zur echten CLI
  gewollt, im Vergleich des Tests nicht. **Fix:** ein Testwert ohne
  führenden `/`. Am Stand vor `BL-362` (`b74855b`) ist der Fall auf beiden
  Bahnen rot — das Kind erbt alle 17 Namen.
  **Danach belegt 2026-12-05** (Stand `2183ed4`): die vier `[pwsh]`-Fälle grün — keiner
  der 17 Namen im Kind, `CLAUDE_CONFIG_DIR` und `CLAUDE_CODE_USE_BEDROCK` da,
  der Aufrufer trägt danach wieder alle; `[bash]` unter Git Bash ebenso. Die
  Datei 13/13.
- [x] `BL-370` (Welle H6) — Schritt 3:
  `test_bl362_370_…::test_die_cli_laeuft_ohne_auto_memory[pwsh]` — das Kind
  sieht `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, auch gegen eine `0` des Aufrufers.
  **Belegt 2026-12-05** (Stand `2183ed4`): `[pwsh]` grün.
- [x] `BL-351` (die Mechanik, gebaut 2026-12-05) — Schritt 3:
  `team_reproducer_gegenprobe` in `pwsh/lib.psm1`, gerufen von `frank.ps1`
  nach der Steuerzeichen-Pruefung, und `gegenprobe.py` unter Windows (zwei
  Arbeitsbaeume, der Befehl ueber `cmd.exe`).
  `test_bl351_die_gegenprobe_als_mechanik.py::test_frank_eskaliert_wenn_der_reproducer_ohne_fix_gruen_ist[pwsh]`
  — Exit 46, der Status `an Mensch eskaliert` mit `Kit-BL-351` im HEAD, der
  Fix-Commit bleibt, kein `.frank-attempts`, keine Arbeitsbaeume uebrig;
  `test_bl351_…::test_frank_quittiert_wenn_der_reproducer_ohne_fix_rot_ist[pwsh]`
  — Exit 0, „Gegenprobe bestanden"; `test_bl351_…::test_ohne_einzeltest_sagt_frank_es_und_quittiert[pwsh]`
  — „Gegenprobe NICHT gefahren". Dazu die Werkzeugfaelle unter Windows, vor
  allem `test_bl351_…::test_die_frist_heisst_nicht_geprueft` (der Baum wird mit
  `taskkill /T` beendet, der Test haelt seine 45 s). Schritt 4: Die
  Vorbelegung in `install.ps1` (`Einzeltest-Vorschlag`) laeuft in
  `kit-test.ps1` mit; in `team.config.ps1` einer frischen Installation mit
  pytest-Smoke-Test steht `$TEAM_EINZELTEST = Team-Wert 'TEAM_EINZELTEST'
  '<…> -m pytest -q {datei}'`.
  **Belegt 2026-12-06** (Stand `2183ed4`): Schritt 3 am 2026-12-05 — die drei `[pwsh]`-Fälle
  und die Werkzeugfälle unter Windows grün, darunter die Frist; die Datei
  19/19. Schritt 4 am 2026-12-06: `kit-test.ps1` grün mit der Vorbelegung; in
  `team.config.ps1` einer frischen Installation mit pytest-Smoke-Test steht
  `$TEAM_EINZELTEST = Team-Wert 'TEAM_EINZELTEST' 'python -m pytest -q {datei}'`,
  in `team.config.sh` derselbe Wert.
- [x] Die ganze Bahn — Schritt 4: `kit-test.ps1` und die Kit-Suite sind grün.
  Erwartet ist kein failed; ein Rot ist ein Befund wie die Punkte oben — mit
  dem Fix zuerst. Darin auch `test_bl117` (der Prompt-Gleichstand am Lauf, in
  einer Installation mit beiden Bahnen) mit den geänderten Prompts von Frank
  und Ralph, dazu `test_bl112` und `test_bl265` mit der korrigierten Praemisse
  aus `BL-41` (`BL-337`) in beiden Bibliotheken.
  **Rot 2026-12-05, Befund** (Stand `217e518`, nach dem Fix der vier Tests):
  Die Kit-Suite grün nach 26 min — 2707 passed, 60 skipped, kein failed.
  `kit-test.ps1` hielt nach 17 min in Schritt 3/9 an: „Ungefüllte
  Platzhalter" in `auswerteregel.py`, `changelog.py` und `gegenprobe.py`.
  Dort stehen wörtliche Klammern in f-Strings (`^{{commit}}`, `{{datei}}`),
  und PowerShells `-match` ignoriert die Schreibweise — `[A-Z]` trifft auch
  a-z; `grep -E` in `kit-test.sh` nicht. Ein Fehlalarm des Selbsttests, kein
  Fehler im Kit. **Fix:** beide Platzhaltersuchen von `kit-test.ps1` mit
  `-cmatch`; ein Wächter am Text aller pwsh-Dateien in
  `test_bl122_native_exitcode.py`, am alten Stand rot mit genau den beiden
  Stellen.
  **Danach belegt 2026-12-06** (Stand `2183ed4`, nach Schritt 1b; AMD Software lief
  während des ganzen Laufs nicht, Schritt 2 mit 16 ms je Start und Exit 0):
  `kit-test.ps1` grün nach 97 min, Schritt 3/9 „keine", die Schritte 1 bis 9
  ohne rote Zeile, Schlusszeile „Selbstverifikation grün (pwsh-Bahn)"; sechs
  Suite-Durchgänge, in der vollen Installation je 2182 grün und 562
  übersprungen, die README-Zahlen gemessen (2744 Fälle). Die Kit-Suite grün
  nach 25 min: 2708 passed, 60 skipped, kein failed. In einer frischen
  Installation mit beiden Bahnen `test_bl117` 5/5, `test_bl112` 12/12,
  `test_bl265` 17 grün (7 übersprungen, sie brauchen die Kit-Ablage). Ein
  erster Versuch von Schritt 4 an diesem Stand brach ab: Der PC wurde schlafen
  gelegt, beim Aufwachen kam ein Bluescreen (0x9F) — kein Befund am Kit.

## Nach dem Lauf

Nach dem Muster des ersten Laufs (`4cc915e`, `9b71677`):

- **Dauer.** Beim ersten Lauf brauchte `kit-test.ps1` 82 Minuten, die
  Kit-Suite 26. Schritt 4 läuft deshalb im eigenen pwsh-Fenster des Owners
  oder im Hintergrund, nie in einem Aufruf mit Zeitgrenze.
- **Abhaken** wie unter **Pflege** oben, dazu der Stand, an dem gefahren
  wurde. Sind alle Punkte belegt, gehen die Belege ins Archiv: Am Ende der
  Statuszelle jedes Eintrags steht „**Auf Windows belegt <Tag>**
  (`plans/windows-nachweis.md`, Stand `<hash>`): …“. Die abgehakten Punkte
  räumt die Bau-Maschine mit der nächsten Welle ab.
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
- Echte CLI-Läufe kosten Geld: nur nach Zustimmung des Owners.
