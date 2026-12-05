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
des Owners vom 2026-12-05): ein Lauf für alle drei Pakete — Regeltexte,
Fix-Phase, CLI-Aufruf — statt eines je Paket.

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
  geteilt/tests/test_bl122_native_exitcode.py

# 4. Die ganze Bahn, danach die Kit-Suite
pwsh -File pwsh/kit-test.ps1
python -m pytest geteilt/tests -q
```

## Punkte

Je Punkt: der Eintrag mit seiner Welle, der Schritt oben, der ihn belegt, und
was dastehen muss.

- [ ] `BL-372` (Welle H5, gebaut 2026-12-05) — Schritt 3: der Ausgang 46 von
  `frank.ps1` an einer CLI-Attrappe.
  `test_bl351_372_374_…::test_der_teilfix_bleibt_und_der_lauf_geht_weiter[pwsh]`
  — Exit 46, der Teilfix-Commit bleibt, die Statusänderung ist committet
  (`team_eskalation_sichern`), `src/rest.py` verworfen, der Baum sauber, kein
  `.frank-attempts`. `test_bl351_372_374_…::test_ohne_commit_kein_rollback_und_kein_fehlversuch[pwsh]`
  — Exit 46, der Status im HEAD. Dazu die Fix-Phase:
  `test_bl351_372_374_…::test_pwsh_die_fixphase_nimmt_den_naechsten_fund` —
  `fixphase.ps1` liest 46 als Ausgang, Runde 2 fixt HM-8, der Bericht nennt
  „1 Fund(e) warten auf den Menschen" und HM-7 mit seinem Halbsatz.
- [ ] `BL-374` (Welle H5) — Schritt 3: `Team-Werkzeug` reicht einen Halbsatz
  mit Anführungszeichen und Umlauten unverändert an `beutebuch.py` weiter,
  `test_bl351_372_374_…::test_pwsh_reicht_den_halbsatz_unveraendert_weiter`.
- [ ] `BL-369` (Welle H5) — Schritt 3: `team_changelog_pruefen` in
  `pwsh/lib.psm1`, gerufen von `frank.ps1` und `ralph.ps1`.
  `test_bl369_…::test_frank_meldet_einen_eintrag_unter_der_version[pwsh]` —
  Exit 0, „Dreisatz verifiziert", und der Hinweis mit `CHANGELOG.md:` und
  `Kit-BL-369`; `test_bl369_…::test_frank_mit_eintrag_im_block_bleibt_still[pwsh]`
  — kein Hinweis; `test_bl369_…::test_ralph_meldet_eine_stufe_ohne_eintrag[pwsh]`
  — „Promise erhalten" und „nichts in den [Unreleased]-Block". Den Weg über
  `-Zurueck` in den Abschlussbericht von `vollautomatik.ps1` fährt Schritt 4.
- [ ] `BL-341` (Welle 4, gebaut 2026-12-05) — Schritt 3: die volle Suite
  nach dem letzten Fix, in `vollautomatik.ps1` (`Fix-Start-Merken`,
  `Voller-Smoke-Am-Phasenende`).
  `test_bl341_360_376_…::test_nach_dem_letzten_fix_misst_die_volle_suite[pwsh]`
  — Exit 44, „Volle Suite ROT am Ende der Fix-Phase" mit `Kit-BL-341`, „GATE
  ROT"; `test_bl341_360_376_…::test_ohne_commit_in_der_fixphase_keine_volle_suite[pwsh]`
  — Exit 0, keine volle Suite.
- [ ] `BL-360` (Welle H5, Teil 4) — Schritt 3: die Dauer im Bericht der
  pwsh-Bahn. `test_bl341_360_376_…::test_der_bericht_nennt_die_dauer_und_warnt_ab_drei_vierteln[pwsh]`
  — „Suite-Dauer: zuletzt …" und die Warnung ab 75 %;
  `test_bl341_360_376_…::test_ohne_messung_heisst_die_dauer_unbekannt[pwsh]`.
- [ ] `BL-376` (Welle H5) — Schritt 3:
  `test_bl341_360_376_…::test_ein_regulaeres_ende_in_der_letzten_runde_warnt_nicht[pwsh]`
  — keine Rundenlimit-Warnung; `test_bl341_360_376_…::test_arbeit_bis_zum_limit_warnt_wie_bisher[pwsh]`
  — die Warnung steht da.
- [ ] `BL-353` (Welle E, das Werkzeug) — Schritt 3, nur unter Windows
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
- [ ] `BL-375` (Welle H5, gebaut 2026-12-05) — Schritt 3: der Satz im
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
- [ ] Die ganze Bahn — Schritt 4: `kit-test.ps1` und die Kit-Suite sind grün.
  Erwartet ist kein failed; ein Rot ist ein Befund wie die Punkte oben — mit
  dem Fix zuerst. Darin auch `test_bl117` (der Prompt-Gleichstand am Lauf, in
  einer Installation mit beiden Bahnen) mit den geänderten Prompts von Frank
  und Ralph.
