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

**Stand 2026-12-07, nach Welle S4:** Zwei Läufe sind abgeräumt, der erste
mit 21 Punkten (belegt am 2026-12-04 und 2026-12-05, Stand `4cc915e`), der
zweite mit 13 Punkten (belegt am 2026-12-05 und 2026-12-06, Stand `2183ed4`).
Ihre Belege stehen im [Archiv](backlog-archiv.md), je Eintrag „Auf Windows
belegt"; die Fallen beider Läufe stehen unten unter **Nach dem Lauf**.
Abgeräumt ist auch der Punkt der Werkbank aus Skizze H (Frage 7): Ihre Suite
ist unter Windows grün, nach einem Fix in den Tests von `Feld H`; der Beleg
steht in [`roadmap-skizzen.md`](roadmap-skizzen.md) unter Frage 7. Offen ist
die pwsh-Hälfte von Welle S1, der Programm-Stufe im Bau (`BL-352`, gebaut am
2026-12-06 auf der Linux-Maschine): fünf Punkte unten. Dazu die pwsh-Hälfte
von Welle S2, den Prüfrollen lokal (`BL-354`, gebaut am selben Tag): vier
Punkte. Und zwei aus der Abnahmekaskade nach S2 (Kaskade 44 in `Feld H`,
am selben Tag unter Linux gelaufen): die pwsh-Fälle eines Testfixes, den die
Kaskade auslöste, und `kit-test.ps1` für das Kriterium aus Frage 6.
Dazu die pwsh-Hälfte von Welle S3, dem Zuruf (`BL-354` Ebene 3, gebaut am
selben Tag): vier Punkte. Und die pwsh-Hälfte von Welle S4, dem Architekten
im Loop (`BL-354`, mit `BL-379`, gebaut am 2026-12-07): drei Punkte.
Dazu Python 3.11 als Mindeststand des ganzen Kits (vor Welle S5): ein Punkt.
Und die pwsh-Hälfte von Welle S5a, der Werkbank des local kit (`install
-Lokal`): drei Punkte.
Dazu Welle S5b, die Prüfrollen der Werkbank: ein Punkt. Dazu Welle S5c, der Architekt der Werkbank: ein
Punkt. Dazu Welle S5d, die Werkzeuge rund ums Modell: ein Punkt. Dazu Welle S6, der Rückkanal
als Pflicht (mit `BL-378`): ein Punkt. Dazu Welle S7a, der Berater ohne Käfig: ein Punkt. Dazu Welle S7b, die Stützen und das Briefing: ein
Punkt. Dazu Welle S7c, die Nachbesserung aus der Probe an K44: ein Punkt. Dazu Welle S7d, die Zahlen in
„Für Menschen“: ein Punkt. Dazu je ein Punkt für die Wellen S7e, S7f, S8a bis S8c2, S9a und S9b (Wissen je Sprache), S9c (Mindestqualität im Bau), S10a (Bash prüfbar), S10b (die Selbstprüfung über die früheren Tests), S11a (der Selbsttest mit 0 USD), S11b (ein Test ersetzt jede Quelle), S11c (Karten mit dem Präfix des Projekts, die Karte zum Titel) S12a (den Ablauf prüft nur der Test der Stufe mit dem Startblock), S13a (der Startblock eines neuen Skripts als Platzhalter), S13b (kein Befehl aus einer Zeichenkette über `eval`), S14a (der Fokus nimmt eine Naht mit der Endung des Skripts an) S15a (`-Lokal` legt `AGENTS.md` statt `CLAUDE.md` an) und S15b (`kit-test.ps1` fährt die Tests des Kits in der Installation mit `-Lokal`).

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
  geteilt/tests/test_bl229_pwsh_dateien_parsen.py `
  geteilt/tests/test_bl352_die_programmstufe_im_bau.py `
  geteilt/tests/test_bl354_die_pruefrollen_lokal.py `
  geteilt/tests/test_bl354_s3_der_zuruf.py `
  geteilt/tests/test_bl354_s4_der_architekt.py `
  geteilt/tests/test_bl354_s5_python_311.py `
  geteilt/tests/test_bl354_s5a_die_werkbank_im_kit.py `
  geteilt/tests/test_bl354_s5b_die_pruefrollen_der_werkbank.py `
  geteilt/tests/test_bl354_s5c_der_architekt_der_werkbank.py `
  geteilt/tests/test_bahn_kopfzeile.py `
  geteilt/tests/test_bl223_hilfe_und_zurueckweisung.py `
  geteilt/tests/test_bl275_modulvariablen_sind_exportiert.py `
  geteilt/tests/test_bl328_rollenumgebung_erreicht_die_suite_nicht.py `
  geteilt/tests/test_bl200_konfig_abgleich.py `
  geteilt/tests/test_bl112_prompt_gleichstand.py `
  geteilt/tests/test_bl330_pruefen_ohne_start.py `
  geteilt/tests/test_bl330_333_336_startpruefung.py `
  geteilt/tests/test_bl341_360_376_ende_der_fixphase.py

# 4. Die ganze Bahn, danach die Kit-Suite
pwsh -File pwsh/kit-test.ps1
python -m pytest geteilt/tests -q
```

## Punkte

Je Punkt: der Eintrag mit seiner Welle, der Schritt oben, der ihn belegt, und
was dastehen muss.

- [ ] `BL-352` (Welle S1, gebaut 2026-12-06) — Schritt 3, zuerst die Syntax:
  `test_bl229_…` parst jede `.ps1` und `.psm1`. Blind geschrieben sind
  `Team-WerkzeugDirekt`, `team_programmstufe` und `team_programm_changelog` in
  `pwsh/lib.psm1` (dazu die drei Werte in `team_startpruefung`), die Weiche in
  `pwsh/entry/ralph.ps1`, Exit 47 und `Bau-Weg-Zusatz` in
  `pwsh/entry/vollautomatik.ps1`, `$abnahmeSatz` in `pwsh/redteam.ps1` und
  `$axelAbnahme` in `pwsh/entry/axel.ps1`. Dazu `test_bl275_…` (die vier neuen
  Exporte), `test_bl328_…` (die drei Werte in `$env:` der Startprüfung) und
  `test_bl200_…` (die drei Werte in beiden Vorlagen). Erwartet: grün.
- [ ] `BL-352` — Schritt 3: Ralph lokal auf der pwsh-Bahn. Das Werkzeug läuft
  über `Team-WerkzeugDirekt` als eigener Prozess, der Stdout erbt.
  `test_bl352_…::test_ralph_lokal_quittiert_schaltet_weiter_und_traegt_ein[pwsh]`
  — Exit 0, die Zeile „Attrappe: …" der Attrappe in der Ausgabe (die Ausgabe
  des Programms kommt bei der Rolle an), `.ralph-state` auf 2, die CLI lief
  nicht, die Commits `docs(stufe1): CHANGELOG` und `feat(stufe1): Der
  Zaehler`. `test_bl352_…::test_ralph_lokal_nicht_quittiert_haelt_mit_47` —
  die fünf `[pwsh-…]`-Fälle je Exit 47 mit Grund, `.ralph-state` auf 1, kein
  Rückfall auf die CLI, kein Rollback.
  `test_bl352_…::test_ralph_vorab_endet_mit_2_und_das_programm_lief_nicht` —
  die fünf `[pwsh-…]`-Fälle je Exit 2, weder Programm noch CLI liefen.
  `test_bl352_…::test_ralph_entfernt_ruft_weiter_die_cli[pwsh]` und
  `test_bl352_…::test_ralph_lokal_baut_entfernt_und_der_deckel_greift[pwsh]`
  — „0.0421 USD gekostet", „SOFT-CAP", Exit 1, `.ralph-state` bleibt.
- [ ] `BL-352` — Schritt 3: die Vollautomatik und die Startprüfung.
  `test_bl352_…::test_vollautomatik_stoppt_bei_47_mit_eigener_zeile[pwsh]` —
  Exit 47, „Lokale Stufe nicht quittiert (Kit-BL-352)", kein Sweep danach.
  `test_bl352_…::test_pruefen_nennt_den_weg_des_baus[pwsh]` — `--pruefen`
  nennt „der Bau entfernt" bzw. „der Bau lokal, je Stufe: …", und `lokal` ohne
  Befehl endet mit Exit 2.
- [ ] `BL-352` — Schritt 3: der Leseschutz der Abnahmequellen.
  `test_bl352_…::test_die_pruefrollen_sehen_die_quellen_als_fremd` — die zwei
  `[…-pwsh]`-Fälle: `$TEAM_PLAN_ORDNER_FREMD` ist `a.md */stufe-*/*` bei
  `lokal` und `a.md` bei `entfernt`.
- [ ] `BL-352` — Schritt 4: `kit-test.ps1` grün, darin die Dateizahl an
  einer frischen Installation (311 nach S1, 312 nach S2, 313 nach S3 — wie im README) und das Update, dessen Konfig-Abgleich die drei
  neuen Werte nennt (`BL-200`). Danach die Kit-Suite im Klon ohne neues Rot.
- [ ] `BL-354` (Welle S2, gebaut 2026-12-06) — Schritt 3, zuerst die Syntax:
  `test_bl229_…` parst jede `.ps1` und `.psm1`. Blind geschrieben sind
  `team_log_frei`, `team_weg_der_rolle` und `team_programmrolle` in
  `pwsh/lib.psm1` (dazu die zehn Werte, ihre Exporte und die Wege und Ordner
  in `team_startpruefung`),
  die Weichen in `pwsh/redteam.ps1`, `pwsh/entry/frank.ps1` und
  `pwsh/entry/axel.ps1`, `Rollen-Weg-Zusatz` und die Ausgänge 2, 46 und 47 in
  `pwsh/entry/vollautomatik.ps1`, 46 in `Deute-Exit`
  (`pwsh/entry/halbautomatik.ps1`) und der neue Abschnitt in
  `pwsh/entry/team.config.ps1`. Dazu `test_bl275_…` (die zehn neuen
  Exporte), `test_bl328_…` (die neuen Werte in `$env:` der Startprüfung) und
  `test_bl200_…` (die zehn Werte in beiden Vorlagen). Erwartet: grün.
- [ ] `BL-354` — Schritt 3: die Rollen lokal auf der pwsh-Bahn. Das Werkzeug
  läuft über `Team-WerkzeugDirekt` und erbt Stdout.
  `test_bl354_…::test_harry_lokal_sweept_ueber_das_programm[pwsh]` — Exit 0,
  „Lokal geprüft: 1 neue(r) Fund(e)“, die Zeile „Attrappe harry: …“ in der
  Ausgabe, `.harry-state` auf dem HEAD davor, die CLI lief nicht.
  `test_bl354_…::test_marv_lokal_vorab_abgelehnt_endet_mit_2[pwsh]` — Exit 2.
  `test_bl354_…::test_frank_lokal` — die vier `[pwsh-…]`-Fälle: Exit 0 mit
  „lokal erledigt (Dreisatz verifiziert)“, 1, 46 und 43, kein
  `.frank-attempts`, die Commits des Programms bleiben.
  `test_bl354_…::test_axel_lokal` — die zwei `[pwsh-…]`-Fälle, Exit 0 und 46.
  `test_bl354_…::test_ein_lauf_in_derselben_sekunde_ueberschreibt_kein_log[pwsh]`
  — `team_log_frei` gibt den Pfad, dann `-2.json`, dann `-3.json`.
- [ ] `BL-354` — Schritt 3: die Vollautomatik ganz lokal.
  `test_bl354_…::test_vollautomatik_ganz_lokal_bis_zum_abschlussbericht[pwsh]`
  — `--pruefen` nennt „lokal über ihr Programm: Harry, Marv, Frank, Axel“;
  der Lauf endet mit Exit 0 und „ABSCHLUSSBERICHT“, Axel liefert die Akte,
  Frank fixt, der Bericht nennt „ABDECKUNG 1: Fund HM-1“, fünf Rollenlogs mit
  `team_weg` `lokal`, die CLI lief nie.
- [ ] `BL-354` — Schritt 4: `kit-test.ps1` grün, darin die Dateizahl an einer
  frischen Installation (wie im README) und das Update, dessen
  Konfig-Abgleich die zehn neuen Werte nennt (`BL-200`).
- [ ] Die drei Kit-Tests, die an ihrem Wirt hingen (CHANGELOG, `### Fixed`,
  gefunden beim Update von `Feld H` vor der Abnahmekaskade, 2026-12-06) —
  Schritt 3: `test_bl341_360_376_…` mit seinen `[pwsh]`-Fällen. Blind
  geschrieben ist auf der pwsh-Bahn der eigene Name der vollen Suite je Aufruf
  (`voll-<id>.ps1` statt `voll.ps1`).
  `test_bl341_360_376_…::test_ein_paralleler_lauf_wird_nicht_ueberrannt[pwsh]`
  — „Es läuft noch ein Verifikationslauf“ und „NICHT gemessen“, Exit 0;
  `test_bl341_360_376_…::test_nach_dem_letzten_fix_misst_die_volle_suite[pwsh]`
  — Exit 44. Erwartet: grün wie vor dem Fix.
- [ ] `BL-354` Ebene 3 (Welle S3, gebaut 2026-12-06, mit `BL-377`, `BL-380`,
  `BL-381`) — Schritt 3, zuerst die Syntax: `test_bl229_…` parst jede `.ps1`
  und `.psm1`. Blind geschrieben sind in `pwsh/lib.psm1` die Herkunft je Weg
  (`$script:_TEAM_WEG_ENV` vor der Konfiguration, `$script:TEAM_WEG_QUELLE`),
  `team_plan_ordner_fremd_nachziehen`, `team_zuruf_lesen`,
  `team_weg_zurufen`, `Team-BedienungPruefen -MitZuruf`, `team_zuruf_option`,
  `team_weg_quelle_text`, `team_weg_ist_programm`, `team_weg_wort`,
  `team_weg_pruefen`, `--weg` und `TEAM_PROGRAMM_OPENROUTER` in
  `team_programmstufe` und `team_programmrolle` und die neuen Werte in
  `team_startpruefung`; dazu die Zurufe in `ralph.ps1`, `harry.ps1`,
  `marv.ps1` (als `-Zuruf` an `redteam.ps1`, das das Modul neu lädt),
  `frank.ps1`, `axel.ps1`, `fixphase.ps1` (als Argument an
  `vollautomatik.ps1`), `vollautomatik.ps1` (`Herkunft-Klammer`,
  `Herkunft-Komma`, `$zurufArgs` an `Rolle-Starten`), `halbautomatik.ps1`
  (`Zuruf-Programme-Pruefen`) und `team-status.ps1` (Abschnitt „Wege“, die
  CLI-Zeile aus `BL-381`). Dazu `test_bl275_…` (drei neue Exporte:
  `TEAM_PROGRAMM_OPENROUTER`, `TEAM_WEG_ZURUF`, `TEAM_WEG_ROLLEN`),
  `test_bl328_…` (die neuen Werte in `$env:` der Startprüfung),
  `test_bl200_…` (`TEAM_PROGRAMM_OPENROUTER` in beiden Vorlagen) und
  `test_bl223_…` (jeder Einstieg weist ein unbekanntes Argument weiter mit 2
  ab). Erwartet: grün.
- [ ] `BL-354` Ebene 3 — Schritt 3: die Einstiege nehmen den Zuruf.
  `test_bl354_s3_…::test_ralph_nimmt_den_zuruf_lokal[pwsh]` — Exit 0, „Stufe
  1 lokal (Zuruf --lokal;“, das Programm lief, die CLI nicht.
  `test_bl354_s3_…::test_ralph_openrouter_setzt_den_schalter[pwsh]` — das
  Programm sah `WERKBANK_OPENROUTER=1`, das Log trägt `openrouter`.
  `test_bl354_s3_…::test_ralph_entfernt_ruft_die_cli_trotz_lokal[pwsh]`,
  `test_bl354_s3_…::test_ralph_ohne_programm_oder_mit_falschem_zuruf_endet_mit_2`
  (die drei `[pwsh-…]`-Fälle je Exit 2 mit Grund),
  `test_bl354_s3_…::test_nach_47_nennt_das_kit_openrouter[pwsh]` (die Zeile
  nennt `.\ralph.cmd --openrouter`),
  `test_bl354_s3_…::test_die_rollen_nehmen_den_zuruf` (die drei
  `[pwsh-…]`-Fälle: Harry über `redteam.ps1`, Frank, Axel) und
  `test_bl354_s3_…::test_ein_vertippter_weg_faellt_nicht_auf_die_cli[pwsh]`.
  Dazu die auf den neuen Vertrag umgestellten Fälle
  `test_bl352_…::test_ralph_lokal_baut_entfernt_und_der_deckel_greift[pwsh]`
  (jetzt `openrouter` mit Schlüssel) und
  `test_bl352_…::test_pruefen_nennt_den_weg_des_baus[pwsh]` („der Bau lokal
  (Umgebung, TEAM_WEG_RALPH), je Stufe: …“).
- [ ] `BL-354` Ebene 3 — Schritt 3: die Automatiken reichen den Zuruf weiter.
  `test_bl354_s3_…::test_die_vollautomatik_reicht_den_zuruf_weiter[pwsh]` —
  `--pruefen` nennt „Wege beim Start: alle lokal (Zuruf --lokal)“, der Lauf
  endet mit 0, jede Rolle lief über ihr Programm, die CLI nie, der
  Abschlussbericht nennt „Bau (Ralph): lokal (Zuruf --lokal)“ und keine
  Zeile „Agenten-CLI des Loops“.
  `test_bl354_s3_…::test_die_vollautomatik_lokal_ohne_programm_startet_nicht[pwsh]`,
  `test_bl354_s3_…::test_halbautomatik_und_fixphase_reichen_den_zuruf_weiter[pwsh]`
  und `test_bl354_s3_…::test_team_status_nennt_wege_und_herkunft[pwsh]` (dort
  auch „Marv: lokal (Umgebung, TEAM_WEG_MARV)“ — `Team-Default` lässt den
  Wert aus der Umgebung gewinnen).
- [ ] `BL-354` Ebene 3 — Schritt 4: `kit-test.ps1` grün, darin die Dateizahl
  an einer frischen Installation (wie im README) und das Update, dessen
  Konfig-Abgleich `TEAM_PROGRAMM_OPENROUTER` nennt (`BL-200`).
- [ ] Die Abnahmekaskade nach S2 (Skizze H, Frage 6; Kaskade 44 in `Feld H`,
  gelaufen am 2026-12-06 unter Linux) — Schritt 4: `kit-test.ps1` grün. Das
  Kriterium verlangt `kit-test.sh` und `kit-test.ps1`; alles andere ist unter
  Linux belegt (Skizze H, Frage 6). Derselbe Lauf wie die zwei Punkte zu
  Schritt 4 darüber; grün hakt alle drei ab, und erst dann ist die Abnahme
  ganz bestanden.
- [ ] `BL-354` Welle S4 (gebaut 2026-12-07, mit `BL-379`) — Schritt 3, zuerst
  die Syntax: `test_bl229_…` parst `pwsh/entry/architekt.ps1` und das
  geänderte `pwsh/lib.psm1`. Blind geschrieben sind der Einstieg
  `architekt.ps1` (der Zuruf über `team_zuruf_lesen`, Verb und Ziel,
  `.ralph-plan` über `Get-Content -TotalCount 1`, `team_lock architekt`, die
  Logs unter `.team-logs/architekt/`, die Meldungen je Exit), `architekt.cmd`,
  in `pwsh/lib.psm1` `team_programm_des_architekten`, `team_programmarchitekt`
  (über `Team-WerkzeugDirekt`, die Pfade und `TEAM_PROGRAMM_OPENROUTER` als
  Umgebung), der Architekt in `team_weg_zurufen` und die vier neuen Werte mit
  `Team-Default` und Export (`TEAM_WEG_ARCHITEKT`, `TEAM_PROGRAMM_PLAN`,
  `TEAM_PROGRAMM_AUSHAERTUNG`, `TEAM_PROGRAMM_ABSCHLUSS`); dazu der Abschnitt
  in `team.config.ps1` und das Muster in `pwsh/install.ps1`. Dazu
  `test_bl275_…` (die vier Exporte), `test_bl200_…` (die vier Werte in beiden
  Vorlagen), `test_bahn_kopfzeile.py` und `test_bl223_…`. Erwartet: grün.
- [ ] `BL-354` Welle S4 — Schritt 3: der Architekt auf der pwsh-Bahn.
  `test_bl354_s4_…::test_entfernt_ist_claude_in_der_sitzung_und_der_einstieg_lehnt_ab[pwsh]`
  — Exit 2, „Claude in deiner Sitzung“, das Programm lief nicht, kein
  Ledger. `test_bl354_s4_…::test_plan_lokal_auf_zuruf[pwsh]` — Exit 0, der
  Plan liegt, „(Zuruf --lokal;“, genau ein Log unter `.team-logs/architekt/`
  und keins daneben, eine Architektenzeile `lokal` unter Kaskade 8.
  `test_bl354_s4_…::test_ein_programmweg_ohne_programm_endet_mit_2[pwsh]`
  („TEAM_PROGRAMM_PLAN ist leer“),
  `test_bl354_s4_…::test_aushaertung_exit_7_ist_46_mit_der_meldung_der_werkbank[pwsh]`
  (Exit 46, die Meldung der Attrappe, „(Konfiguration;“),
  `test_bl354_s4_…::test_abschluss_nimmt_ohne_plan_den_aktiven[pwsh]` (der
  Plan aus `.ralph-plan`), `test_bl354_s4_…::test_ueber_openrouter_auf_zuruf[pwsh]`
  (das Programm sah `WERKBANK_OPENROUTER=1`, gebucht unter `api`),
  `test_bl354_s4_…::test_die_bedienung` (die sechs `[pwsh-…]`-Fälle je Exit 2
  mit Grund) und `test_bl354_s4_…::test_die_hilfe_kommt_aus_dem_dateikopf[pwsh]`.
- [ ] `BL-354` Welle S4 — Schritt 4: `kit-test.ps1` grün, darin die Dateizahl
  an einer frischen Installation (jetzt mit `architekt.ps1` und
  `architekt.cmd`) und das Update, dessen Konfig-Abgleich
  `TEAM_WEG_ARCHITEKT` und die drei Befehle nennt (`BL-200`). Derselbe Lauf
  wie die Punkte zu Schritt 4 darüber.
- [ ] Python 3.11 als Mindeststand (Skizze H, vor Welle S5, gebaut
  2026-12-07) — Schritt 2: `pwsh/pruefe-windows.ps1` und danach
  `pwsh/kit-einrichten.ps1` nehmen das Python der Maschine (3.12) und melden
  es als „ok“. Schritt 3: `test_bl354_s5_python_311.py` grün; dort sind die
  pwsh-Stellen nur am Text geprüft — blind geschrieben sind der Vergleich
  `-ge 11` in `Finde-Python` (`pwsh/install.ps1`) und in
  `kit-einrichten.ps1`, die Meldungen „Python 3.11+“ und „gebraucht wird 3.11
  oder neuer“ und im Abgleich der konfigurierten Interpreter der neue Fall
  „ist Python X.Y — zu alt“. Schritt 4: `kit-test.ps1` grün (die Installation
  findet dasselbe Python).
- [ ] Die Werkbank des local kit, Verbgruppe (a) (Skizze H, Welle S5a, gebaut
  2026-12-07) — Schritt 3: zuerst `test_bl229_…` (parst `pwsh/install.ps1`,
  `pwsh/kit-test.ps1`, `pwsh/entry/team-test.ps1`, `pwsh/lib.psm1`). Blind
  geschrieben sind in `pwsh/install.ps1` der Schalter `-Lokal`,
  `Werkbank-Gewollt`, `Kopiere-Werkbank`, `Werkbank-Toml`,
  `Werkbank-Gitignore` (`/notizen/`, oder die Warnung bei einem versionierten
  `notizen/`), `Werkbank-Selbsttest` (eigener pytest-Lauf), die Zeile
  `TEAM_PROGRAMM_BAU` am Ende einer frisch geschriebenen Konfiguration und der
  Hinweis darauf beim `-Update -Lokal`; in `team-test.ps1` der zweite Lauf
  `team/werkbank/tests` ohne Argumente; in `lib.psm1` die vier Ordner in
  `team_programmstufe`. Dazu
  `test_bl354_s5a_…::test_ralph_lokal_baut_mit_der_werkbank_des_kits[pwsh]` —
  Exit 0, „Stufe 1 lokal gebaut und quittiert“, `.ralph-state` auf 2, die
  Commits `docs(stufe1): CHANGELOG` und `feat(stufe1): Der Zaehler` mit dem
  Trailer `Werkbank-Plan:`. Erwartet: grün.
- [ ] Welle S5a — die Suite der Werkbank unter Windows, im Kit:
  `python -m pytest geteilt/werkbank/tests -q`. In `Feld H` war sie unter
  Windows grün (Skizze H, Frage 7); im Kit sind die Ordner aus der
  Konfiguration (`kitpfade.py`), der leere Bestand und die Hilfe neu.
  Erwartet: 840 passed.
- [ ] Welle S5a — Schritt 4: `kit-test.ps1` mit dem neuen Schritt 6d
  (Installation mit `-Lokal`, fünf Prüfungen, `PruefungenSoll` 84) grün.
- [ ] Welle S5b, die Prüfrollen der Werkbank (gebaut 2026-12-07) — Schritt 3:
  `test_bl354_s5b_…` (unter Windows auch der Weg durchs Werkzeug: Marv lokal
  über die Werkbank des Kits, „nichts zu tun“) und die Suite der Werkbank
  (`python -m pytest geteilt/werkbank/tests -q`, erwartet 1205 passed). Blind
  geschrieben sind in `pwsh/install.ps1` `Werkbank-Zeilen` (fünf Befehle statt
  einem; beim `-Update -Lokal` nur die fehlenden) und in `pwsh/lib.psm1`
  `TEAM_WEITERER_CODE` in `team_programmrolle`.
- [ ] Welle S5c, der Architekt der Werkbank (gebaut 2026-12-07) — Schritt 3:
  `test_bl354_s5c_…` (beide Läufe durchs Werkzeug) und die Suite der Werkbank
  (`python -m pytest geteilt/werkbank/tests -q`, erwartet 1648 passed), dazu
  `test_kit_s5c_architekt.py::test_die_sequenz_ist_die_des_kits[pwsh]` (die
  Sequenz in pwsh: `Set-Content`, `.\vollautomatik.cmd --pruefen &&` …,
  `Remove-Item Env:TEAM_REDTEAM_FOCUS`). Blind geschrieben sind die drei
  Befehle des Architekten in `Werkbank-Zeilen` (`pwsh/install.ps1`).
- [ ] Welle S5d, die Werkzeuge rund ums Modell (gebaut 2026-12-07) — Schritt 3:
  `test_bl354_s5d_…` (`-Lokal` legt den Messstand; die Verben durchs Programm,
  ohne Karte) und die Suite der Werkbank (`python -m pytest
  geteilt/werkbank/tests -q`; unter Linux 2095 passed und 12 skipped — die 12
  sind Fälle der Windows-Dateinamen im Messstand, `test_hm41_…` und
  `test_hm42_…`, unter Windows laufen sie mit). Blind geschrieben sind in
  `pwsh/install.ps1` die zwei Schleifen von `Kopiere-Werkbank`, die
  `messstand/` und `messstand/ergebnisse/` legen, und in `kit-test.ps1`,
  Schritt 6d, die zwei Dateien des Messstands in der ersten Prüfung.
- [ ] Welle S6, der Rückkanal als Pflicht (gebaut 2026-12-07) — Schritt 3:
  `test_bl354_s6_…` (unter Windows laufen `team-status` und das Update über die
  bash-Bahn des Tests; die pwsh-Hälften prüft erst `kit-test.ps1`) und die Suite
  der Werkbank (unter Linux 2098 passed, 12 skipped). Blind geschrieben sind in
  `pwsh/entry/team-status.ps1` der Block „Kit-Stand (Welle S6)“ nach der
  Schreibzone und in `pwsh/install.ps1` im Abschnitt „Im Projekt geaendert und
  ersetzt“ der Aufruf `kit_stand.py tests-zu` (`Kit-BL-378`). Von Hand
  belegen: In einer Installation eine Zeile an `team/lib.psm1`
  anhängen, dann `.\team-status.cmd` (der Block nennt `geaendert
  team/lib.psm1`) und `install.ps1 -Update` mit einem Test unter `tests/`, der
  `smoke_warten` importiert, nach einer Änderung an `team/tools/smoke_warten.py`.
- [ ] Welle S7a, der Berater ohne Käfig (gebaut 2026-12-07) — Schritt 3:
  `test_bl354_s7a_…` und die Suite der Werkbank (unter Linux 2183 passed, 12
  skipped). Blind ist nichts geschrieben — `install.ps1` legt
  `consultant.py` mit allen Modulen der Werkbank —, aber unter Windows lief der
  Berater nur in `Feld H`: dort `consultant` einmal von Hand starten, die
  Ansage lesen (Cline, kein Käfig) und mit Strg+C beenden.
- [ ] Welle S7b, die Stützen des Beraters und sein Briefing (gebaut 2026-12-07) —
  Schritt 3: `test_bl354_s7b_…` und die Suite der Werkbank (unter Linux 2189
  passed, 12 skipped). Blind geschrieben ist in `pwsh/install.ps1`
  `Werkbank-Berater` (legt `.clinerules\consultant.md` aus
  `bootstrap\consultant.md`, gefüllt mit `Fuelle-Datei`, nur wenn es fehlt),
  gerufen nach `Werkbank-Toml` in Einrichtung und Update. Von Hand belegen: In
  einer Installation mit `-Lokal` nennt das Briefing `.\architekt.cmd` und
  `python team/werkbank/werkbank.py stand`, ohne `{{`.
- [ ] Welle S7c, die Nachbesserung aus der Probe an K44 (gebaut 2026-12-07) —
  Schritt 3: `test_bl354_s7c_…` und die Suite der Werkbank (unter Linux 2199
  passed, 12 skipped). Blind ist nichts geschrieben — die Nachbesserung liegt
  in Python und im Briefing —, aber den Vergleich der Ordner
  (`consultant.gleicher_ordner`) prüft Linux nur mit Schrägstrichen: Unter
  Windows nennt Cline den Ordner mit Laufwerksbuchstaben (`c:\…`), und der
  Vergleich muss Groß- und Kleinschreibung übergehen. Von Hand belegen:
  `consultant` im Projekt starten und Cline in einem anderen Ordner öffnen —
  Cline zeigt die Meldung mit dem Ordner des Projekts, das Terminal einmal
  `[consultant] Cline ist in …`; dann Cline im Ordner des Projekts mit einer
  neuen Aufgabe — der Berater antwortet.
- [ ] Welle S7d, die Zahlen in „Für Menschen“ (gebaut 2026-12-07) — Schritt 3:
  `test_bl354_s7d_…` und die Suite der Werkbank (unter Linux 2207 passed, 12
  skipped). Blind ist nichts geschrieben: Die Prüfung liegt ganz in Python
  (`abschluss.zahlenfehler`), mit Ziffern, Komma und Punkt wie unter Linux; von
  Hand ist nichts zu belegen.
- [ ] Welle S7e, eine Verantwortung je Kaskade (`BL-388`, `BL-389`, gebaut
  2026-12-08) — Schritt 3: `test_bl388_bl389_s7e_…` und die Suite der
  Werkbank. Blind geschrieben ist in `pwsh/install.ps1` der Zweig mit
  `$Update` in `Werkbank-Berater`: Er füllt die Vorlage in einen Ordner unter
  `GetTempPath()`, ruft `Basis-Werkzeug briefing … --bahn ps1` und räumt den
  Ordner weg, außer bei Exit 10 (dann liegt dort der Vorschlag). Von Hand
  belegen: In einer Installation mit `-Lokal` eine frühere Fassung des
  Briefings einsetzen (`git show <commit>:bootstrap/consultant.md`, gefüllt)
  und committen, dann `install.ps1 -Update -Lokal` — die Zeile „auf die
  jetzige Fassung gehoben“, danach gleicht das Briefing der Vorlage. Dieselbe
  frühere Fassung mit einer eigenen Zeile darunter: Das Briefing bleibt, die
  Ausgabe nennt `Copy-Item -LiteralPath '…\consultant.md.vorschlag'`, und der
  Vorschlag trägt die neue Regel und die Zeile des Projekts.
- [ ] Welle S8a, die Werkbank lernt Bash: der Stack und der Bau (`BL-385`,
  `BL-390`, gebaut 2026-12-08) — Schritt 3: `test_bl385_bl390_s8a_…` und die
  Suite der Werkbank mit `test_kit_s8a_bash.py`. Blind ist nichts geschrieben,
  alles liegt in Python. Aber `bash -n` braucht unter Windows ein `bash` im
  PATH (Git Bash): Fehlt es, überspringt `bau` die Syntaxprüfung und sagt es
  im Log („syntax uebersprungen: bash fehlt“), und die beiden Tests mit `bau`
  in Bash überspringen. Von Hand belegen: In einem Projekt mit
  `stack = "bash"` baut `bau` eine Stufe an einer `.sh`, mit Git Bash im
  PATH.
- [ ] Welle S7f, der Selbsttest ganz lokal und `stand` vor dem Plan
  (`BL-391`, `BL-392`, gebaut 2026-12-08) — Schritt 3: `test_bl391_s7f_…`
  und die Suite der Werkbank mit `test_kit_s7f_stand.py`. Blind geschrieben
  sind die sechs Wege auf `lokal` in Schritt 6 von `pwsh/kit-test.ps1`
  (`$paare`). Ungeprüft ist auch die pwsh-Bahn der Tests, die jetzt
  `kopiere_konfig` nehmen — `test_bl117` kopiert `team.config.ps1` mit BOM,
  `wege_der_vorgabe` setzt dort `Team-Wert '…' 'entfernt'`. Von Hand belegen:
  `pwsh/kit-test.ps1` läuft durch Schritt 6 („alle Wege lokal — in BEIDEN
  Konfigurationen“), und die Suite bleibt dort grün.
- [ ] Welle S8b1, `plan` für Bash (`BL-385`, gebaut 2026-12-08) — Schritt 3:
  die Suite der Werkbank mit `test_kit_s8b1_bashteile.py` und
  `test_kit_s8b1_plan_bash.py`. Blind ist nichts geschrieben, alles liegt in
  Python. Aber `bash -n` und die Selbstprüfung (Tests rufen `bash`) brauchen
  unter Windows ein `bash` im PATH (Git Bash); ohne es überspringen die Tests
  mit `bash`. `bashteile` liest Zeilenenden CRLF wie LF. Von Hand belegen:
  ein ganzer Lauf von `plan` in einem Projekt mit `stack = "bash"`, mit Git
  Bash im PATH.
- [ ] Welle S8b2, `aushaertung` und `funktion:` in `bau` für Bash (`BL-385`,
  gebaut 2026-12-08) — Schritt 3: die Suite der Werkbank mit
  `test_kit_s8b2_bash.py`. Blind ist nichts geschrieben; der Test mit `bau`
  braucht `bash` im PATH (Git Bash), sonst überspringt er. Von Hand ist
  nichts zu belegen, was Schritt 3 nicht schon zeigt.
- [ ] Welle S8c1, Harry und Marv lesen Bash (`BL-385`, gebaut 2026-12-08) —
  Schritt 3: die Suite der Werkbank mit `test_kit_s8c1_sweep_bash.py`. Blind
  ist nichts geschrieben, und die Tests brauchen kein `bash`: Sie lesen
  Skripte nur als Text.
- [ ] Welle S8c2, Frank und Axel lesen Bash (`BL-385`, gebaut 2026-12-08) —
  Schritt 3: die Suite der Werkbank mit `test_kit_s8c2_frank_axel_bash.py`.
  Blind ist nichts geschrieben; die Tests lesen Skripte nur als Text. Unter
  Windows prüfen, dass `PROZESS_NAMEN` in `axel.py` auch dort lädt
  (`dir(os)` unterscheidet sich je System, an den Namen des Tests ändert
  das nichts).
- [ ] Welle S9a, das Wissen je Sprache (`BL-397`, gebaut 2026-12-09) —
  Schritt 3: `test_bl397_s9a_…` (darin
  `test_bl397_s9a_…::test_lokal_legt_jede_karte_und_das_briefing_nennt_den_weg`,
  unter Windows über die bash-Bahn des Tests) und die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s9a_wissen.py`; die Syntaxprüfung der
  Beispiele in Bash braucht Git Bash im PATH, sonst überspringt sie. Blind
  geschrieben ist in `pwsh/install.ps1`, in `Kopiere-Werkbank`, die Schleife
  über die Ordner unter `geteilt\werkbank\wissen\` nach
  `team/werkbank/wissen/<sprache>/`. Von Hand belegen: `install.ps1` mit
  `-Lokal` in ein leeres Repo — `team\werkbank\wissen\bash\` trägt
  `index.md` und zehn Karten, `team\.kit-stand` nennt sie, und
  `python team\werkbank\werkbank.py wissen bash quoting` zeigt die Karte mit
  Umlauten.
- [ ] Welle S9b, die Karten für Python (`BL-397`, gebaut 2026-12-09) —
  Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s9b_wissen_python.py`. Blind ist nichts
  geschrieben: `Kopiere-Werkbank` legt jeden Ordner unter `wissen\`, also auch
  `python\`. Von Hand belegen: In einer Installation mit `-Lokal` nennt
  `python team\werkbank\werkbank.py wissen` die Sprachen bash und python.
- [ ] Welle S9c, die Mindestqualität im Bau (`BL-397`, gebaut 2026-12-09) —
  Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s9c_guete.py`. Blind ist nichts
  geschrieben, alles liegt in Python. Unter Windows überspringen die Fälle mit
  der Attrappe von `shellcheck` (ein Skript mit Shebang, das Windows nicht
  direkt startet) und die Fälle mit den echten Werkzeugen, wenn `shellcheck`
  oder `ruff` fehlen. Von Hand belegen: Mit `ruff` im PATH (etwa
  `pipx install ruff`) baut `bau` in einem Python-Projekt eine Stufe, und
  eine Antwort mit einem ungenutzten import scheitert mit
  „Mindestqualität, neu durch diese Änderung: ruff …: Zeile …: F401“; ohne
  `ruff` nennt die Ausgabe `[bau] guete uebersprungen: ruff fehlt`.
- [ ] Welle S10a, Bash prüfbar (`BL-400` bis `BL-402`, gebaut 2026-12-09) —
  Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s10a_bash_pruefbar.py`. Blind ist nichts
  geschrieben, alles liegt in Python und in den Karten. Mit Git Bash im PATH
  laufen die Fälle mit `bash` (der Wächter, die Prüfung der Vorlage). Von Hand
  belegen: Das Briefing in einer Installation mit `-Lokal` nennt für pwsh
  `Remove-Item Env:OPENROUTER_API_KEY` und `; "Exit $LASTEXITCODE"`.
- [ ] Welle S10b, die Selbstprüfung über die früheren Tests (`BL-399`, gebaut
  2026-12-09) — Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s10b_selbst_frueher.py`. Blind ist nichts
  geschrieben, alles liegt in Python; die Fälle mit `pruefe_frueher` fahren
  pytest in einer Wegwerf-Kopie, unter Windows ebenso. Von Hand ist nichts zu
  belegen, was Schritt 3 nicht schon zeigt.
- [ ] Welle S11a, der Selbsttest mit 0 USD (`BL-403`, gebaut 2026-12-09) —
  Schritt 4: die Kit-Suite mit `test_bl29_ledger_domaene_rolle.py`. Blind ist
  nichts geschrieben, der Test liegt in Python. Von Hand ist nichts zu
  belegen, was Schritt 4 nicht schon zeigt.
- [ ] Welle S11b, ein Test ersetzt jede Quelle (`BL-404`, gebaut 2026-12-09) —
  Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s11b_quellen.py`. Blind ist nichts
  geschrieben, alles liegt in Python. Ohne Git Bash im PATH fallen die Fälle
  mit `bash` aus; mit ihm zeigt der Pfad ins Leere die Form
  `C:/…/nicht-die-echte-maschine/…`, und Git Bash muss ihn als fehlende Datei
  lesen (`test_rot_wenn_der_test_eine_datei_quelle_nicht_ersetzt`).
- [ ] Welle S11c, Karten mit dem Präfix des Projekts und die Karte zum Titel
  (`BL-405`, `BL-406`, gebaut 2026-12-09) — Schritt 3: die Suite der Werkbank
  mit `geteilt/werkbank/tests/test_kit_s11c_karten.py`. Blind ist nichts
  geschrieben; das Präfix kommt aus dem Namen des Ordners, unter Windows mit
  demselben Ergebnis. Von Hand ist nichts zu belegen, was Schritt 3 nicht
  schon zeigt.
- [ ] Welle S12a, den Ablauf prüft nur der Test der Stufe mit dem Startblock
  (`BL-408`, gebaut 2026-12-09) — Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s12a_ablauf.py`. Blind ist nichts
  geschrieben, alles liegt in Python; ohne Git Bash im PATH fallen die Fälle
  mit `bash` aus. Von Hand ist nichts zu belegen, was Schritt 3 nicht schon
  zeigt.
- [ ] Welle S13a, der Startblock eines neuen Skripts ist ein Platzhalter
  (`BL-410`, gebaut 2026-12-10) — Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s13a_platzhalter.py`. Blind ist nichts
  geschrieben, alles liegt in Python; ohne Git Bash im PATH fallen die Fälle
  mit `bash` aus. Von Hand ist nichts zu belegen, was Schritt 3 nicht schon
  zeigt.
- [ ] Welle S13b, kein Befehl aus einer Zeichenkette über `eval`
  (`BL-411`, gebaut 2026-12-10) — Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s13b_eval.py`. Blind ist nichts
  geschrieben; die Prüfung liest nur Text. Von Hand ist nichts zu belegen, was
  Schritt 3 nicht schon zeigt.
- [ ] Welle S14a, der Fokus nimmt eine Naht mit der Endung des Skripts an
  (`BL-413`, gebaut 2026-12-10) — Schritt 3: die Suite der Werkbank mit
  `geteilt/werkbank/tests/test_kit_s14a_fokus.py`. Blind ist nichts
  geschrieben; die Prüfung liest nur Text. Von Hand ist nichts zu belegen, was
  Schritt 3 nicht schon zeigt.
- [ ] Welle S15a, `install.ps1 -Lokal` legt `AGENTS.md` statt `CLAUDE.md` an
  (`BL-420`, gebaut 2026-12-11). **Blind geschrieben:** `$Regeln`, die Weiche
  in A.0, der Default der Technik, die Schleife der Platzhalter, die Liste
  „Nicht ersetzt“ und die Schlussmeldung in `pwsh/install.ps1`; unter Linux
  prüft `test_bl420_s15a_agents_statt_claude.py` sie nur am Quelltext. Von
  Hand: `install.ps1 <leeres Repo> -NichtInteraktiv -OhneSelbsttest -Lokal`
  legt `AGENTS.md` an (ohne `{{`, mit `.\kit-melden.cmd`), keine `CLAUDE.md`,
  und die Schlussmeldung nennt `notepad "...\AGENTS.md"`; ohne `-Lokal` bleibt
  es bei `CLAUDE.md`.
- [ ] Welle S15b, `kit-test.ps1` fährt in Schritt 6d auch `team/tests` in
  der Installation mit `-Lokal`, über `Suite-Mitschnitt` (`BL-423`, gebaut
  2026-12-11). **Blind geschrieben:** der Block nach der Suite der Werkbank
  in `pwsh/kit-test.ps1`, dazu `PruefungenSoll = 85` und sieben
  Suite-Durchgänge; unter Linux prüfen ihn
  `test_bl423_s15b_kit_tests_im_local_kit.py`, `test_bl179` und `test_bl230`
  nur am Quelltext. Von Hand: `kit-test.ps1` ganz fahren; Schritt 6d zeigt den
  Lauf eingerückt und meldet „Regressionstests in der Installation mit -Lokal
  grün“, das Ergebnis nennt sieben Suite-Durchgänge.
- [ ] Welle S19, `__pycache__/` zählt in pwsh als Laufzeit, und die Warnung
  beim Rollenstart nennt es nicht (`BL-432`, gebaut 2026-12-12). **Blind
  geschrieben:** das Muster `$TEAM_GUARD_LAUFZEIT` und der Filter in
  `team_guard_begin` in `pwsh/lib.psm1`. Schritt 4: die Kit-Suite mit
  `geteilt/tests/test_bl432_s19_pycache_ist_laufzeit.py` (drei Fälle auf der
  pwsh-Bahn) und `test_bl269_laufzeitartefakte_an_allen_stellen.py`, Fall
  `test_beide_bahnen_rendern_dasselbe_muster`. Grün heißt: Das Muster trifft
  `tests/__pycache__/`, beide Bahnen rendern dasselbe, und der Wächter warnt
  nicht wegen des Caches.

- [ ] Welle S24, `install.ps1 -Lokal` und das Update tragen `__pycache__/` in
  die `.gitignore` ein (`BL-443`, gebaut 2026-12-13). **Blind geschrieben:**
  der Block in `Werkbank-Gitignore` (`pwsh/install.ps1`). Schritt 4: eine
  Installation mit `-Lokal` in ein leeres Repo, dann `-Update`: Die Zeile
  `__pycache__/` steht genau einmal in der `.gitignore`, `/notizen/` ebenso,
  und `git status` zeigt einen Cache unter `tests/` nicht mehr.
- [ ] Welle S33, die Sequenz als ein Befehl auch unter Windows (`BL-460`,
  `BL-461`, gebaut 2026-12-14). **Blind geschrieben:** die Zweige `pwsh` von
  `skript()`, `befehl()` und `befehl_plan()` in
  `geteilt/werkbank/aushaertung.py`: `aushaertung` schreibt
  `<planstamm>/sequenz.ps1` mit BOM, `stand` nennt dazu „Befehl für den
  Menschen, wörtlich:“ mit `pwsh -NoProfile -File …; "Exit $LASTEXITCODE"`.
  Unter Linux prüft `test_bl460_bl461_s33_ein_befehl.py` den Zweig nur am
  Text. Schritt 3: die Suite der Werkbank mit dieser Datei. Von Hand, bei der
  ersten Kaskade unter Windows: Die Zeile aus `stand` im Schritt 2 fährt Plan
  und Aushärtung, die im Schritt 3 die Sequenz; ein Exit 46 des Abschlusses
  kommt als „Exit 46“ an, `entladen` läuft danach, auch nach Strg+C, und ein
  zweiter Start nach einem Halt lässt `.ralph-state` stehen.
- [ ] Welle S35, die volle Suite am Ende der Bauphase, wenn die Werkbank
  gebaut hat (`BL-464`, gebaut 2026-12-14). **Blind geschrieben:** der Zweig
  `Bauphase` in `Voller-Smoke-Am-Phasenende` (`pwsh/entry/vollautomatik.ps1`).
  Schritt 4: die Kit-Suite mit `geteilt/tests/test_bl232_verifikation_waechst_mit.py`,
  Fall `test_bl232_verifikation_waechst_mit.py::test_pwsh_nach_dem_bau_der_werkbank_misst_die_volle_suite`:
  Exit 44, „Volle Suite ROT am Ende der Bauphase“ und „Kit-BL-464“.
- [ ] Welle S37, der Berater fährt auf Freigabe (`BL-463`, gebaut 2026-12-15).
  **Blind geschrieben:** die Zweige `pwsh` von `befehl_abschluss()` und
  `befehl_buchen()` in `geteilt/werkbank/aushaertung.py`: `stand` nennt im
  Closeout `.\architekt.cmd abschluss …; "Exit $LASTEXITCODE"` und
  `.\team-status.cmd --rollen-abschluss …; if ($LASTEXITCODE -eq 0) { git add
  .budget-ledger; git commit … }`. Unter Linux prüft
  `test_bl463_s37_der_berater_faehrt.py` den Zweig nur am Text;
  `werkbank.py fahren` lehnt unter Windows ab (die Werkbank kann dort noch
  kein pwsh, `Kit-BL-387`). Von Hand, bei der ersten Kaskade unter Windows:
  Die Zeilen des Closeouts aus `stand` fahren Abschluss und Buchung, und
  `git status` ist danach leer.
- [ ] Welle S36, nach einem Strg+C im lokalen Bau fährt derselbe Befehl der
  Sequenz weiter (`BL-469`, gebaut 2026-12-15). **Blind geschrieben:** das
  Feld `Weg` in `Team-AbgebrocheneAufrufe` und die Zweige `$lokal` in
  `team_wiederanlauf_pruefen` (`pwsh/lib.psm1`). Schritt 4: die Kit-Suite mit
  `geteilt/tests/test_bl469_s36_abbruch_lokal.py`, je Fall die Bahn `pwsh`:
  `test_bl469_s36_abbruch_lokal.py::test_ein_lokaler_stub_auf_sauberem_baum_haelt_die_sequenz_nicht_an`
  (`--pruefen` Exit 0, „Lokal gelaufen“, der Start danach vermerkt den Stub),
  `test_bl469_s36_abbruch_lokal.py::test_ein_stub_eines_anderen_wegs_bleibt_eine_kostenluecke`
  (Exit 3, „UNBEKANNT“) und
  `test_bl469_s36_abbruch_lokal.py::test_ein_lokaler_stub_auf_schmutzigem_baum_haelt_an_wie_bisher`
  (Exit 2, dann 42).

- [ ] Welle S54, die Suite der Werkbank läuft beim Installieren sichtbar
  (`BL-524`, gebaut 2026-12-20). **Blind geschrieben:** `Pytest-Mitschnitt`
  mit `-Ordner` und `Werkbank-Selbsttest` in `pwsh/install.ps1`,
  `Suite-Mitschnitt` mit `-Ordner` und der Lauf der Werkbank-Suite in der
  Installation in `pwsh/kit-test.ps1`. Unter Linux prüft
  `test_bl179_selbsttest_laeuft_sichtbar.py` nur die Bauart am Text. Von Hand:
  `install.ps1 <leeres Repo> -Lokal`; nach „Regressionstests grün“ steht
  „Suite der Werkbank, einige Minuten:“, dann eingerückte Punkte, dann „[ok]
  Suite der Werkbank gruen (N passed)“; ein roter Fall endet mit „[x] … NICHT
  gruen“ und dem Log. In `kit-test.ps1` stehen die Punkte vor „Suite der
  Werkbank in der Installation grün“.

- [ ] Welle S55, die Bahnen per Update umstellen (`BL-525`, `BL-526`, gebaut
  2026-12-20). **Blind geschrieben:** in `pwsh/install.ps1` `Sage-Bahnen`,
  `$unveraendertVorher` und das Entfernen der abgewählten Bahn im Update.
  Unter Linux prüft `test_bl525_bl526_s55_bahnen_umstellen.py` die
  pwsh-Fassung nur am Text. Von Hand: `install.ps1 <leeres Repo>
  -NichtInteraktiv -OhneSelbsttest`, committen, dann `-Update -NurPwsh
  -OhneSelbsttest`: Die bash-Bahn samt `team.config.sh` ist weg, und dort
  steht „Bahn abgewaehlt: nur noch die pwsh-Bahn (Kit-BL-526)“. Nach dem
  Commit-Vorschlag ist `git status` leer; `-Update -BeideBahnen` holt die
  bash-Bahn zurück. Eine geänderte Datei bleibt mit „[!] Geblieben“. Am Ende
  jeder Installation steht „Bahnen: …“.
- [ ] Welle S56, `install.ps1 -Lokal` in einem Rutsch (`BL-421`, `BL-529` bis
  `BL-531`, gebaut 2026-12-20). **Blind geschrieben:** in `pwsh/install.ps1`
  `Frage` mit `$script:LokalStill`, `Lokal-Erklaerung`, die vier Fragen,
  `Werkbank-Wege-Lokal`, `Ersetze-Einmal` und der kurze Schluss mit Commit.
  Unter Linux prüft `test_bl421_bl529_bl531_s56_lokal_in_einem_rutsch.py` die
  pwsh-Fassung nur am Text und ihre zwei Muster mit Pythons `re`. Von Hand, in
  einem leeren Repo: `install.ps1 <Repo> -Lokal -NurPwsh -OhneSelbsttest`, als
  Antworten einen Zweck, `bash` und zweimal Enter. Dann stehen in `AGENTS.md`
  der Zweck, „Bash 5 unter src/, Tests mit pytest“, `python -m pytest -q
  tests` und „Keine: läuft aus dem Ordner im Terminal, nur CLI.“ mit richtigen
  Umlauten; in `team.config.ps1` alle sechs `TEAM_WEG_…` auf `'lokal'`, mit
  BOM wie vorher; in `werkbank.toml` `stack = "bash"`. `git log -1` zeigt
  „chore: T.E.A.M. eingerichtet“, `git status` ist leer, am Ende stehen
  „[ok] Committet“ und `cd "…"; python team/werkbank/werkbank.py consultant`.
  Ein zweiter Lauf committet nichts. Mit `-NichtInteraktiv` bleibt alles wie
  bisher, ohne Commit.
- [ ] Welle S74, die Probe einer Sprache (`BL-394`, gebaut 2026-12-22).
  **Blind geschrieben:** in `pwsh/install.ps1`, in `Kopiere-Werkbank`, die
  Schleife über die Ordner unter `geteilt\werkbank\proben\` nach
  `team/werkbank/proben/<sprache>/`, mit `loesungen\`. Von Hand, in einem
  leeren Repo: `install.ps1 <Repo> -Lokal -OhneSelbsttest`; dann trägt
  `team\werkbank\proben\js\` zehn Aufgaben und `loesungen\` zehn Lösungen.
  Die Suite der Werkbank mit `test_bl394_s74_probe_einer_sprache.py`; ohne
  Node.js überspringen die Fälle, die Node brauchen.
- [ ] Welle S75, das Frontend in HTML, CSS und JavaScript (`BL-395`, gebaut 2026-12-23).
  **Blind geschrieben:** in `pwsh/install.ps1` `Sprache-Aus` (die Antwort `js` oder `javascript` auf Frage 2),
  `Werkbank-Js` (die Brücke nach `tests\`, die `package.json`, nur wenn sie fehlt; ein Hinweis, wenn Node fehlt
  oder `"type": "module"` fehlt), ihr Aufruf nach dem Ersetzen des Stacks und im Update, und in `Kopiere-Werkbank`
  die Schleife über `geteilt\werkbank\js\`. Von Hand, in einem leeren Repo mit Node.js 20: `install.ps1 <Repo>
  -Lokal -NurPwsh -OhneSelbsttest`, als Antworten einen Zweck, `js` und zweimal Enter. Dann steht in
  `werkbank.toml` `stack = "js"`, in `AGENTS.md` „JavaScript als ES-Module unter src/, dazu index.html und
  style.css, Tests mit pytest über die Brücke zu Node“, unter `tests\` liegen `jsbruecke.py` und
  `jsbruecke.mjs`, im Repo die `package.json` mit `"type": "module"`, und `team\werkbank\js\` trägt alle drei.
  Ein `-Update` legt die Brücke neu ab und lässt eine geänderte `package.json` stehen. Die Suite der Werkbank mit
  den Tests `test_bl395_s75*.py`; ohne Node.js überspringen die Fälle, die Node brauchen.
- [ ] Welle S84, PHP mit MariaDB (`BL-582`, gebaut 2026-12-25).
  **Blind geschrieben:** in `pwsh/install.ps1` `Sprache-Aus` (die Antwort `php` auf Frage 2), die Vorgaben für
  Technik und Auslieferung, `Werkbank-Php` (die Brücke nach `tests\`, `/einstellungen.ini` in `.gitignore`, ein
  Hinweis, wenn PHP fehlt), ihr Aufruf nach dem Ersetzen des Stacks und im Update, und in `Kopiere-Werkbank` die
  Schleife über `geteilt\werkbank\php\`. Von Hand, in einem leeren Repo mit PHP 8.4: `install.ps1 <Repo> -Lokal
  -NurPwsh -OhneSelbsttest`, als Antworten einen Zweck, `php` und zweimal Enter. Dann steht in `werkbank.toml`
  `stack = "php"`, unter `tests\` liegen `phpbruecke.py` und `phpbruecke.php`, `.gitignore` trägt
  `/einstellungen.ini` genau einmal (auch nach einem `-Update`), und `team\werkbank\php\` trägt die Brücke und
  `phpteile.php`. Offen auch ohne pwsh: Der Server von MariaDB zum Wegwerfen der Brücke kennt nur Linux
  (`mariadbd` mit Socket); unter Windows überspringen die Tests mit Datenbank, solange es dafür keinen Weg gibt.
- [ ] Welle S86, die Datenbank zum Ausprobieren (`BL-602`, gebaut 2026-12-26).
  **Blind geschrieben:** in `pwsh/install.ps1` `Werkbank-Datenbank` (der Hinweis auf
  `python team/werkbank/werkbank.py datenbank`, wenn einem Projekt in PHP `einstellungen.ini` fehlt) und ihr Aufruf am
  Ende der frischen Einrichtung mit `-Lokal` und im Update. Von Hand, im Repo aus S84 ohne `einstellungen.ini`:
  `install.ps1 <Repo> -Update -OhneSelbsttest`; am Ende steht „[!] Die Datenbank zum Ausprobieren fehlt noch
  (einstellungen.ini)“ mit dem Befehl, und liegt eine Datei `einstellungen.ini` im Repo, fehlt der Hinweis. Offen
  auch ohne pwsh: `werkbank.py datenbank` selbst kennt unter Windows weder `sudo` noch den Socket von MariaDB; dort
  legt das Kit die Datenbank noch nicht an.
- [ ] Welle S86b, root bekommt kein Programm, und `.gitignore` im frischen Projekt (`BL-603`, `BL-604`,
  gebaut 2026-12-26).
  **Blind geschrieben:** in `pwsh/install.ps1` trägt `Werkbank-Gitignore` jetzt `/einstellungen.ini` und
  `/einstellungen.sql` ein (nicht mehr `Werkbank-Php`, das vor dem Anlegen der `.gitignore` lief), und
  `Werkbank-Datenbank` sagt, dass der Befehl die Zeile für root nur zeigt. Von Hand, in einem frischen Repo ohne
  `.gitignore` (`git init`, ein leerer Commit): `install.ps1 <Repo> -Lokal -NurPwsh -OhneSelbsttest`, Antworten
  wie bei S84. Dann trägt `.gitignore` beide Zeilen genau einmal, auch nach einem `-Update`.
- [ ] Welle S89, der Selbsttest auf mehrere Prozesse verteilt (`BL-623`, gebaut 2026-12-27).
  **Blind geschrieben:** in `pwsh/install.ps1` in `Kopiere-Werkbank` nur die Schleife über
  `geteilt\werkbank\pytest_plugin\`; `team\werkbank\pytest_plugin\kit_verteilt.py` liegt nach
  `install.ps1 <Repo> -Update -OhneSelbsttest` in einem Projekt mit `-Lokal`, sonst nicht. Offen auch ohne pwsh:
  `install.ps1` fährt beide Suiten weiter einen Test nach dem anderen. Was `install.sh` in `verteilt_schalter` tut
  (nur mit Werkbank, mit `pytest-xdist` und ab vier Kernen; `-p kit_verteilt -n <Hälfte der Kerne, höchstens 8>
  --dist loadfile -o tmp_path_retention_policy=failed`, der Ordner des Plugins in `PYTHONPATH`) und in
  `nochmal_einzeln` (rote Dateien noch einmal allein, höchstens fünf), fehlt dort; vorher auf der Windows-Maschine
  messen, ob beide Suiten verteilt dieselben Ergebnisse liefern.
- [ ] Welle S92, eine App in Flutter (`BL-396`, gebaut 2026-12-27).
  **Blind geschrieben:** in `pwsh/install.ps1` `Sprache-Aus` (die Antworten `flutter` und `dart` auf Frage 2), die
  Vorgaben für Technik und Auslieferung, `Werkbank-Flutter` (die Brücke nach `tests\`, dann
  `python -X utf8 team/werkbank/flutterprojekt.py`), ihr Aufruf nach `Werkbank-Gitignore`, frisch und im Update, in
  `Kopiere-Werkbank` die Schleife über `geteilt\werkbank\flutter\`, die zwei Zeilen zum virtuellen Handy am Schluss,
  und dass der Hinweis zu `lib/` und `test/` (Kit-BL-169) mit `-Lokal` und `flutter` schweigt. Vorher in den
  Einstellungen von Windows den Entwicklermodus anschalten: Ohne ihn darf niemand Verweise anlegen, und `lib` ist einer
  auf `src`. Von Hand, in einem leeren Repo
  mit Flutter 3.50: `install.ps1 <Repo> -Lokal -NurPwsh -OhneSelbsttest`, als Antworten einen Zweck, `flutter` und
  zweimal Enter. Dann steht in `werkbank.toml` `stack = "flutter"`, unter `tests\` liegen `flutterbruecke.py`,
  `flutterbruecke_app.dart` und `flutterbruecke_rufe.dart`, im Repo `pubspec.yaml`, `android\`, `web\`, `fonts\` und
  der Verweis `lib`; ein `-Update` ändert daran nichts. Danach die Suite der Werkbank mit den Tests
  `test_bl396_s92_*.py`. Dann im Repo, sobald es eine Seite gibt, `python -X utf8 team/werkbank/werkbank.py app`: Der
  Browser zeigt die App, `r` lädt sie neu, Strg+C beendet sie, und kein Prozess `dart` bleibt übrig. Zuletzt
  `python -X utf8 team/werkbank/werkbank.py android`: je Aufruf ein Schritt; geschrieben und geprüft ist der Weg für
  Linux, von Windows kennt er nur die Ordner. Offen auch ohne pwsh: Die Brücke beendet einen hängenden Lauf mit den
  Gruppen von Prozessen, die es nur unter Linux gibt.
- [ ] Welle S96 und S97, die Karte ausgelastet und der Strom für den ganzen Rechner (`BL-693` bis `BL-696`, gebaut
  2026-12-28).
  **Blind geschrieben:** in `geteilt/werkbank/prozessor.py` der Weg über `GetSystemTimes`, mit dem die Werkbank unter
  Windows den Verbrauch des Prozessors aus seiner Auslastung schätzt, und in `ladung.py` der harte Verweis unter
  `%USERPROFILE%\.lmstudio\models\werkbank-text\`: Er geht nur auf demselben Laufwerk wie das Modell, sonst bleibt es
  wie bisher bei einem Platz. Von Hand, in einem Projekt mit `-Lokal`:
  `python -X utf8 team/werkbank/werkbank.py einstellen` nennt das geladene Modell mit seinem Fenster,
  `… werkbank.py strom` nennt Karte, Prozessor und Grundlast, und während eines `plan` zeigt `lms ps` mehr als einen
  Platz.
- [ ] Welle S98, Funde aus dem ersten Feld in Flutter und aus der Durchsicht (`BL-689` bis `BL-692`, `BL-697`,
  `BL-698`, gebaut 2026-12-28).
  **Blind geschrieben:** in `pwsh/entry/ralph.ps1` der Satz, wenn LM Studio nicht antwortet (Exit 4 des Baus), in
  `pwsh/entry/vollautomatik.ps1` der Satz zu einem abgelehnten Fund, und in `geteilt/werkbank/aushaertung.py` die Zeile
  mit `.cmd`, mit der eine fehlende Sequenz nachgeholt wird. `test_bl352_die_programmstufe_im_bau.py` prüft beide
  Bahnen. Von Hand, in einem Projekt mit `flutter`: `python -X utf8 team/werkbank/werkbank.py app` zeigt die App im
  Browser in einem Rahmen, der 412 Punkte breit ist, `… werkbank.py app --breit` über das ganze Fenster.
- [ ] Welle S99, schnellere Updates und die Funde am Installer (`BL-685`, `BL-700` bis `BL-703`, gebaut 2026-12-28).
  **Blind geschrieben:** in `pwsh/install.ps1` alles, was `bash/install.sh` in derselben Welle bekam: `Sprache-Klaeren`,
  die Sprache des Projekts für den Selbsttest der Werkbank (`WERKBANK_TESTS_SPRACHE`), die Brücken über `Kopiere`,
  `--test-ordner` an `kit_stand.py`, die Liste der Dateien, die das Kit nicht mehr hat, `--ergaenzen` beim zweiten Lauf,
  der Halt in einem Ordner eines fremden Repositorys und der Schluss des Updates.
  Dazu `Schritt-Ausfuehren` in `pwsh/entry/halbautomatik.ps1`, die Kultur beim Lesen von „40.00“ in `pwsh/lib.psm1` und
  `pwsh/entry/team-status.ps1` und die Anführungszeichen in der Meldung zur abgelaufenen Anmeldung.
  **Zuerst** eine Einrichtung mit `-Lokal`, in der jemand antwortet: Auf „PowerShell“ als Sprache fragt der Installer
  noch einmal (`BL-387` baut sie erst). Danach ein `-Update` in ein Projekt in Python: Der Selbsttest überspringt, was
  Flutter, Node oder PHP braucht, auch wenn nichts davon installiert ist, und ist grün. Dann eine Zeile in
  `tests\jsbruecke.py` eines Projekts in JavaScript ändern: Das nächste `-Update` nennt die Datei und legt sie unter
  `backups\` ab. Der Selbsttest läuft unter Windows weiter einer nach dem anderen (`BL-623`).
  Die Kodierung: `python team/werkbank/werkbank.py stand | python -c "import sys;
  print(sys.stdin.buffer.read().decode('utf-8'))"` zeigt „Nächster Schritt“ ohne Fehler. Und `halbautomatik.cmd ralph`
  zeigt die Zeilen der Rolle, während sie läuft, und endet mit ihrem Exit-Code.
- [ ] Welle S100, das Team mit Claude Code (`BL-704` bis `BL-708`, dazu `BL-384`, `BL-386`, `BL-424`, gebaut 2026-12-28).
  **Blind geschrieben:** in `pwsh/lib.psm1` der Aufruf der CLI (`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`,
  `BASH_MAX_TIMEOUT_MS`, `--disallowedTools`), die Freigaben für `smoke_warten.py` in `Team-AllowedTools` und
  „Not logged in“ als Pause; in `pwsh/redteam.ps1`, `axel.ps1` und `frank.ps1` das Ergebnis aus dem letzten Versuch; in
  `pwsh/entry/vollautomatik.ps1` der ausgefallene zweite Durchgang; in `halbautomatik.ps1` die Sätze zu Exit 42 und 5;
  in `team-status.ps1` die Zeile des Architekten; in `pwsh/install.ps1` `Pruefbefehl-Klaeren` und die Zwischenspeicher.
  **Nicht übertragen:** Der Smoke-Test läuft in dieser Bahn weiter in Wörter zerlegt (`cd app && …` geht nicht), seine
  rote Ausgabe bleibt nicht liegen, und auf einen Lauf in einem fremden Projekt wartet sie noch.
  `test_bl706_bl707_s100_wie_das_kit_ruft_und_prueft.py`, `test_bl292`, `test_bl316` und `test_bl354_s3` prüfen beide
  Bahnen. Von Hand, nach Zustimmung des Owners: ein Sweep mit der echten CLI. Greift die Freigabe mit
  Anführungszeichen (`start --befehl "…"`) unter Windows nicht, lehnt die CLI den Smoke-Test ab, und das steht im Log.
- [ ] Wellen S101 bis S104, Berater, Kleines und Anleitung (`BL-710`, `BL-711`, gebaut 2026-12-28). **Blind
  geschrieben:** in `pwsh/scripts/team-init.ps1` sucht der Kurzbefehl das Kit zuerst unter
  `%USERPROFILE%\Projects\team-kit`, dann wie bisher unter `Source`; in `pwsh/install.ps1` zwei Sätze in der Hilfe zu
  `-Update` und zwei am Ende der Einrichtung. Schritt 3: `team-init` aus einem frischen Klon unter `Projects` aufrufen,
  und `install.ps1 -Hilfe` zeigt den Absatz zu `-Update` ohne Fehler.
- [ ] Welle S105, das Kit bedient jede Seite im Browser (`BL-713` bis `BL-724`, gebaut 2026-12-29). Nur Python und Node,
  keine Zeile PowerShell; unter Windows lief davon noch nichts. Schritt 3 fährt die Tests dazu (`test_bl715_…`,
  `test_bl722_…`, `test_bl724_…`), sie brauchen `node`. Von Hand, in einem Projekt mit `js`: `python -X utf8
  team/werkbank/werkbank.py absturzprobe` lädt jede Seite unter `src` und sagt in Sekunden, was sie fand. Zu achten ist
  auf Pfade mit `\` in den Meldungen und auf eine Seite, die eine Datei neben sich mit `fetch` liest.
- [ ] Welle S106, Protokolle der Selbsttests (`BL-731`) und Seiten im Browser (`BL-725` bis `BL-730`, gebaut
  2026-12-29). **Blind geschrieben:** in `pwsh/install.ps1` räumen drei Stellen ihr Protokoll weg, wenn der Selbsttest
  grün war (`Remove-Item` hinter der Meldung). Schritt 3: Nach `install.ps1 <Ziel> -Update` liegt kein neues
  `team-*-pytest-*.log` unter `%TEMP%`. Der Rest ist Python und Node; die Tests `test_bl725_…` bis `test_bl730_…`
  brauchen `node`.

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
  räumt die Bau-Maschine mit der nächsten Welle ab. Ein Punkt ohne Eintrag im
  Archiv — wie der der Werkbank — legt seinen Beleg dort ab, wo der Entscheid
  steht, der ihn verlangt hat.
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
