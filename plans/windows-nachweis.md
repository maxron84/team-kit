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
- [ ] Die ganze Bahn — Schritt 4: `kit-test.ps1` und die Kit-Suite sind grün.
  Erwartet ist kein failed; ein Rot ist ein Befund wie die Punkte oben — mit
  dem Fix zuerst. Darin auch `test_bl117` (der Prompt-Gleichstand am Lauf, in
  einer Installation mit beiden Bahnen) mit den geänderten Prompts von Frank
  und Ralph.
