# Regel-Inventar — `bootstrap/CLAUDE.md.vorlage`

Der **Sicherheitsgurt** aus [Anhang A.10](anhang-a.md) für den Umbau der
Regeldatei (`BL-56`). Jede tragende Aussage der Vorlage ist hier klassifiziert:

| Klasse | Bedeutung | darf ins Wiki wandern? |
|---|---|---|
| **NORM** | geltendes Recht — die Regel selbst | **nein** |
| **HERLEITUNG** | warum die Regel so lautet (Feld-Beleg) | ja, mit Vorbehalt* |
| **HISTORIE** | wann/von wem gebaut, was vorher galt | ja |

\* **Vorbehalt:** Zwei Belege sind **testgeschützt** und dürfen die Regeldatei
nicht verlassen — [`test_bl49`](../geteilt/tests/test_bl49_regler_gegenprobe.py)
verlangt „das Verstellen"/„sieben", [`test_bl17`](../geteilt/tests/test_bl17_doku_gegen_verifikation.py)
verlangt „PYTHONPATH". Begründung beider Docstrings: *Eine Regel ohne ihren
Beleg wird als Büroaufwand gelesen und nicht angewandt.* Sie sind unten als
HERLEITUNG geführt, aber mit `⚓` markiert.

**Wozu das gut ist:** Der Gurt verbietet keine Änderung — er macht sie
**sichtbar**. Wer eine Regel umformuliert oder streicht, bekommt in
[`kit-regelinventar.py`](../geteilt/kit-regelinventar.py) rot und muss die betroffene
Zeile hier **benannt** nachziehen. Im Feld hat genau das gehalten, als `BL-55`
eine Regel bewusst umkehrte.

**Die Spalte „Träger"** nennt die Datei, die eine Aussage **ausliefert**.
Die Spalte „Abschnitt" bleibt daneben die **Sachgruppe** — sie sagt, worum es
geht, nicht wo es steht. Beim Dreischnitt (`BL-56`) wandern Regeln aus der
Regeldatei in die Rollen-Briefings; ohne diese Spalte ginge jede verschobene
Regel rot, und der Gurt würde den Umbau **blockieren**, statt ihn sichtbar zu
machen. Erlaubte Träger: `Regeldatei`, `TEAM.md`, `anhang-a`,
`rolle-architekt`, `rolle-ralph`, `rolle-harry`, `rolle-marv`, `rolle-frank`,
`rolle-axel`.

Die drei Träger tragen verschiedene Adressaten — der Zuschnitt aus `BL-56`:
**Regeldatei** = was Rollen befolgen, **`TEAM.md`** = was der Stakeholder an
seiner Maschine tut, **`anhang-a`** = warum es so gebaut ist. `HERLEITUNG` und
`HISTORIE` landen regulär in `anhang-a` (Doku-Hygiene-Regel 1).

**Geprüft wird zweierlei** (Stufe 9 in `kit-test.sh`):
1. Jedes **NORM**-Zitat kommt wörtlich in **seinem Träger** vor.
2. Jeder Abschnitt der Regeldatei ist hier vertreten — und kein Abschnitt hier,
   den es nicht mehr gibt.

**Abdeckung:** Vollständig für **NORM** — jede geltende Regel ist erfasst. Für
HERLEITUNG/HISTORIE sind die Blöcke erfasst, die beim Umbau zur Disposition
stehen; erschöpfend ist diese Spalte bewusst nicht.

---

| Abschnitt | Klasse | Träger | Zitat |
|---|---|---|
| Projekt-Spezifika | NORM | Regeldatei | Muss als erster Abschnitt stehen |
| Projekt-Spezifika | NORM | Regeldatei | Jeder Befehl, den die Doku einem Menschen nennt, muss in der Verifikation **buchstabengetreu** vorkommen |
| Projekt-Spezifika | NORM | Regeldatei | Der Smoke-Test darf keine Umgebung setzen, die die Doku nicht nennt |
| Projekt-Spezifika | NORM | Regeldatei | **Auch was die Sitzung vererbt, gehört zur Umgebung** |
| Projekt-Spezifika | HERLEITUNG | Regeldatei | ⚓ er setzte still ein `PYTHONPATH`, das der Anwender nie hat |
| Projekt-Spezifika | HERLEITUNG | anhang-a | Wer eine Krücke in die Verifikation einbaut, damit sie grün wird, hat die Verifikation abgeschafft |
| Das Team (Rollen) | NORM | Regeldatei | Jede Instanz sollte wissen, **welche Rolle sie gerade ausfüllt** |
| Das Team (Rollen) | NORM | Regeldatei | Nimmt **keine** Features aus späteren Stufen vorweg. |
| Das Team (Rollen) | NORM | Regeldatei | Spec ist Wahrheit vor Annahmen. |
| Das Team (Rollen) | NORM | Regeldatei | **Rührt keinen Produktivcode an.** |
| Das Team (Rollen) | NORM | Regeldatei | Out-of-Loop-Fixes sind **Franks** Aufgabe. |
| Das Team (Rollen) | NORM | Regeldatei | Der Architekt greift **nur im Ausnahmefall** selbst zum Produktivcode |
| Das Team (Rollen) | NORM | Regeldatei | jede Rolle einen sauber definierten Übergabepunkt |
| Das Team (Rollen) | NORM | Regeldatei | Braucht eine Erklärung mehr als zehn Zeilen, steht zuerst **TL;DR** |
| Rohmaterial des Stakeholders — nur lesen | NORM | Regeldatei | **Jede Rolle liest dort nur.** |
| Rohmaterial des Stakeholders — nur lesen | NORM | Regeldatei | **Was aus dem Rohmaterial entsteht, gehört an seinen Platz im Projekt** |
| Rohmaterial des Stakeholders — nur lesen | NORM | Regeldatei | Wer Rohmaterial braucht, listet die Ordner ausdrücklich auf und liest jede Datei über ihren Pfad. |
| Rohmaterial des Stakeholders — nur lesen | NORM | Regeldatei | **`.obsidian/` ist tabu.** |
| Rohmaterial des Stakeholders — nur lesen | HERLEITUNG | Regeldatei | Ob eine Änderung von der Rolle oder vom Stakeholder stammt, ist nicht zu unterscheiden |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | Regeldatei | **Code-Fix committen** mit klarem Präfix |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | Regeldatei | Dieser Block ist die **Single Source of Truth** für alle Out-of-Loop-Fixes. |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | Regeldatei | **Der Eintrag steht im Block, nie unter einer Versionsnummer** |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | Regeldatei | **Ein bewusst offener Rest wird ein neuer Fund `offen`** |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | Regeldatei | Ralph liest den `[Unreleased]`-Block vor jeder Stufe und baut ein dort gelistetes Problem **nicht erneut**. |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Kein Produktivcode.** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | Ein Fund wird sauber dokumentiert und **an Frank übergeben** (Finder ≠ Fixer). |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Der Prüfumfang ist nicht automatisch ein einzelner Ordner** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **neue Dateien anlegen ja, Bestehendes ändern oder löschen nein** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Notizen aus der Auto-Memory sind keine Quelle** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | nennt eine versionierte Stelle, eine Erlaubnis gilt nur, wenn sie im Prompt |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Pflicht: `Reproducer-Test`-Zeile setzen**, mit dem Pfad **in Backticks** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Reproducer-Tests nach der Fund-Nummer benennen** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | `xfail` mit **`strict=True`** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | HERLEITUNG | Regeldatei | Ohne `strict` sind **beide** Ausgänge stumm |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **führt er ihn aus und zitiert die Ausgabe** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Ist der Fund selbst eine Testlücke, legt der Finder den Reproducer als roten Test der fehlenden Zusicherung ab** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Dasselbe gilt für das Verhalten eines Fremdsystems, das der Plan gemessen hat** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **zitiert der Fund die Planstelle und sagt, warum die Messung nicht trägt** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | rolle-harry | mit **`strict=True`** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | rolle-marv | mit **`strict=True`** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | rolle-harry | bei einer Testlücke der Test der fehlenden Zusicherung, nie der grüne |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | rolle-marv | bei einer Testlücke der Test der fehlenden Zusicherung, nie der grüne |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | **Reproducer scharfstellen.** |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | muss dieser Test **rot** werden — geprüft, nicht vermutet |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | **Führt mein Fix einen zentralen Wert ein oder ändert ihn** |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | Rot ist der Beleg |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | bei einem Wert aus dem Plan (`## Verträge`) nennt er die Planstelle |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | nie unter einer Version |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | **Backslash-Code** (Regex, Pfade) schreibe ich mit dem Werkzeug zum Bearbeiten von Dateien |
| Franks Dreisatz — Out-of-Loop-Fixes  ✅ erprobt | NORM | rolle-frank | Vor dem Commit: `{{PYTHON}} team/tools/steuerzeichen.py pruefen` |
| Das Team (Rollen) | NORM | rolle-ralph | **Backslash-Code** (Regex, Pfade) schreibe ich mit dem Werkzeug zum Bearbeiten von Dateien |
| Das Team (Rollen) | NORM | rolle-ralph | Vor dem Commit: `{{PYTHON}} team/tools/steuerzeichen.py pruefen` |
| Das Team (Rollen) | NORM | rolle-ralph | trage meine Stufe dort ein, nie unter einer Version |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | HERLEITUNG | Regeldatei | eine **neue** Testdatei ist nie vorab referenziert, ihr regelkonformer Fix würde also stillschweigend zurückgerollt |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Reproduktion selbst eine Messreihe ist** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Ebenso nicht an Frank geht ein Fund, dessen Erwartung einen Wert aus den Verträgen des Plans umstellt** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | NORM | Regeldatei | **Und nicht an Frank geht ein Fund, dessen Fix einen Entscheid oder einen Lauf braucht, den nur der Mensch liefern kann** |
| Harry & Marv — Read-Only Red Team  ✅ erprobt (manuell **und** automatisiert) | HERLEITUNG | Regeldatei | Frank hat keine Wartezeit |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Vor jedem Stufenschnitt beantworte ich eine Frage:** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Zahl gleichzeitig zu erfüllender Kopplungen** |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | **Axel denkt, Frank tippt.** |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | **Nie im Dauer-Loop** (ein Fall pro Aufruf). |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | **Modell:** **immer stark** |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | **Auth:** **Abo-first mit aufruf-lokalem API-Fallback** |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | **Ermittlungsakte** in |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | Nur wenn **selbst Axel** nicht weiterkommt: `an Mensch eskaliert`. |
| Axel — Read-Only Forensiker  ✅ erprobt (manuell) | NORM | Regeldatei | **Frank eskaliert auch selbst an den Menschen** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **1. Skizze zuerst.** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Eine Kaskade, eine Verantwortung** (`Kit-BL-388`): Trägt ein Strang mehrere Fähigkeiten, wird er vor dem Aushärten geschnitten |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | schneide ich ihn vor dem Aushärten, je Verantwortung eine Kaskade |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | Nur die **jeweils nächste** Kaskade wird so ausgehärtet; alles Fernere bleibt Skizze. |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Jeder ausgehärtete Plan trägt einen Abschnitt `## Verträge`** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **keine Rolle ändert die Abnahmetests unter dem Planstamm.** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **trägt der Plan genau einen `fokus`-Zaun** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **trägt der Plan je Stufe genau einen `bauauftrag`-Zaun** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Die Programme committen nicht** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Plant ein Programm, nennt die Sequenz seine Befehle:** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Im local kit trägt der Plan je Stufe genau einen `bauauftrag`-Zaun** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Plane ich über ein Programm** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Plant ein Programm, nennt die Scharfschalt-Sequenz seine Befehle** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **3. Nummerierung erst bei der Aushärtung.** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **4. Scharfschalt-Sequenz ist Pflicht-Ausgabe** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Seine eigene Sitzung bucht er davor selbst** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | Der Architekt **gibt die Sequenz nur aus** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Der Fokus wird bei JEDER Kaskade gesetzt** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **Ohne Fokus startet die Vollautomatik nicht** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **„welche bestehenden Verträge berührt das Neue?"** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | Jeder davon gehört in den |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Den Fokus setze ich bei jeder Kaskade** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Ich buche selbst, der Mensch schreibt nichts ab** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Platzhalter stehen in keinem kopierfertigen Block ohne Anführungszeichen** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Die Abnahme belegt jeden Punkt aus dem Log** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Jeder Plan hat einen Abschnitt `## Verträge`** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Ein Fund, dessen Erwartung einen dieser Werte umstellt, kommt zu mir, nicht zu Frank.** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Baut ein Programm die Stufen (`TEAM_WEG_RALPH=lokal`), schreibe ich die Abnahmetests vor dem Bau** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Sweepen Harry und Marv lokal (`TEAM_WEG_HARRY`/`TEAM_WEG_MARV=lokal`), schreibe ich ihren Fokus in den Plan** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Sie gilt dem Reproducer-Fall und den neuen Fällen** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **erst auf einer Suite, die am HEAD grün ist** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Was ohne den Menschen laufen kann, läuft ohne ihn:** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | **Jede Stufe, die Laufzeitverhalten baut, nennt ihre Belege:** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | ich zähle die Nähte auf |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | **5. Abschluss-Doc ist Pflicht pro gebauter Kaskade** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | rolle-architekt | Textvolumen-gebundene Prosa-Arbeit (Doku umbauen, verdichten, umziehen) plane ich als **eigene Handarbeit** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | Wert probeweise auf **zwei fremde Werte** (höher/niedriger), Suite laufen lassen, danach **nachweislich zurücksetzen** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | Regeldatei | den eines **dritten** Projekts: Es wird **benannt**, nicht präfigiert |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | HERLEITUNG | Regeldatei | ⚓ Im Feld fand `grep` **fünf** Stellen, das Verstellen **sieben** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | HERLEITUNG | anhang-a | Prosa-Stufen **3,23 / 3,97 / 4,68 USD** gegenüber **2,16 / 2,35 USD** für Code-Stufen |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | HERLEITUNG | anhang-a | Im Feld stand eine Skizze drei Kaskaden lang auf einer Prämisse, die der zitierte Eintrag selbst widerlegte |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | NORM | Regeldatei | Diese `CLAUDE.md` ist **geltendes Recht**, kein Bautagebuch. |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | NORM | Regeldatei | Geltende Regel → hierher. Herleitung/Historie → ein eigenes Historien-Doc, **wörtlich verschoben**, nie ersatzlos gestrichen. |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | NORM | Regeldatei | **Rollen-Briefings statt Volltext.** |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | NORM | Regeldatei | **Fund-/Aufgabenlisten archivieren**, sobald sie überwiegend abgeschlossen sind |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | NORM | Regeldatei | **Leitplanke: kürzt Text, nie Geltung.** |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | NORM | Regeldatei | dafür braucht es einen eigenen, benannten Entscheid |
| Doku-Hygiene — die Regeldatei bleibt Regelquelle  ✅ erprobt | HERLEITUNG | anhang-a | einen **zweiten Voll-Read** (im Feld ~20–30 Aufrufe je Kaskade) |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | **Permission-Mode:** `bypassPermissions` |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | **Zustand:** [`.ralph-state`](.ralph-state) = nächste auszuführende Stufe. |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | Sonst **hält der Loop mit Exit 47 an** — kein Rückfall auf die CLI, kein Rollback |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | **Harry, Marv und Axel bleiben in Test- und Plan-Ordner, sonst hält der Lauf mit Exit 47 an** |
| Loop-Mechanik & Auth (Ralph) | NORM | TEAM.md | Der Key gehört **nie** per `export` in `.bashrc` & Co. |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | sie weicht Guard/Read-Only-Regeln **nicht** auf |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | reichen 42 **unverändert als eigenen Exit 42** durch |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | endet mit dem Pausen-Exit `42` statt über die API, und der Mensch meldet |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | Der Read-Only-Guard läuft dabei auf **jedem** Pfad (auch Pause) |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | Der Smoke-Test läuft im **Vordergrund**, nie als Hintergrund-Task, nie als Monitor und nie mit einem |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | Die Rolle erhöht das Zeitlimit ihres Werkzeugs auf diesen Wert in **Sekunden** |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | die Rolle **nie** mit `run_in_background` oder einer anderen |
| Loop-Mechanik & Auth (Ralph) | HERLEITUNG | anhang-a | Eine Auflage, die die Rolle nicht einhalten *kann*, erzeugt genau das Verhalten, das sie verbieten soll. |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | **Kein** Aufweichen echter Fehler — die Bremse misst ausschließlich Fortschritt. |
| Loop-Mechanik & Auth (Ralph) | NORM | Regeldatei | **Nach dem letzten Fix misst sie auch ohne ihn** |
| Loop-Mechanik & Auth (Ralph) | NORM | TEAM.md | **Die Arbeit ist in diesem Fall meistens fertig** |
| Loop-Mechanik & Auth (Ralph) | HERLEITUNG | TEAM.md | ein **~13,8-USD-Leerlauf-Lauf** vollständig über API |
| Kostenkontrolle | NORM | Regeldatei | **Modell** und **Auth** sind zwei getrennte Achsen |
| Kostenkontrolle | NORM | Regeldatei | ein überschrittener **Soft-Cap** ist nur ein **Hinweis** |
| Kostenkontrolle | NORM | Regeldatei | Das starke/teure Modell (Axel, Architekt) läuft **nie im Dauer-Loop** |
| Kostenkontrolle | NORM | TEAM.md | Nur aktivieren, wenn das Budget es erzwingt, und Axel möglichst **ausnehmen**. |
| Kostenkontrolle | NORM | rolle-architekt | **bricht das Tool ab** und nennt Alt-, Neu- und Summenwert |
| Kostenkontrolle | NORM | rolle-architekt | Schalter des Werkzeugs — `--kaskade`, `--addieren`, `--ersetzen` — hänge ich hinten an |
| Kostenkontrolle | NORM | rolle-architekt | **nie** stillschweigend als abgerechneter Betrag ausgegeben |
| Kostenkontrolle | NORM | Regeldatei | beides **nach** dem Lauf im Architekten-Closeout, **nie** in einer Loop-Stufe |
| Kostenkontrolle | NORM | rolle-architekt | **maschinelle Wahrheit ist die committete `.budget-ledger` plus das Kontostand-Werkzeug** |
| Kostenkontrolle | HERLEITUNG | anhang-a | und **vervielfacht** die Kosten, statt zu sparen |
| Kostenkontrolle | HERLEITUNG | anhang-a | eine **einzelne** Architekten-Session kostete laut Konsole **~16 USD** |
| Kostenkontrolle | HERLEITUNG | anhang-a | ein Gate, das man regelmäßig umgeht, ist wirkungslos |
| Kostenkontrolle | NORM | rolle-architekt | **eine** Domäne ist der Normalfall |
| Kostenkontrolle | NORM | anhang-a | **Rollenwechsel = neue Sitzung.** |
| Kostenkontrolle | NORM | anhang-a | Eine Nachbesserungsschleife ist kein Grund, die Sitzung offen zu |
| Kostenkontrolle | NORM | anhang-a | Reine Dateirotation zählt seit |
| Kostenkontrolle | NORM | anhang-a | **(1) Modell je Antwort** |
| Kostenkontrolle | NORM | anhang-a | **(2) Deduplikation über die Nachrichten-ID** |
| Kostenkontrolle | NORM | anhang-a | **(5) Den bereits gebuchten Abschnitt ausnehmen** |
| Kostenkontrolle | NORM | rolle-architekt | **Ein Closeout je Sitzung.** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | anhang-a | bekommt **mindestens** den Ansatz der ersten |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | anhang-a | ab etwa drei gekoppelten Ansprüchen die |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | anhang-a | **Das Turn-Profil ist die Diagnose.** |
| Kaskaden-Planungsregeln (verbindlich für den Architekten)  ✅ erprobt | NORM | anhang-a | *Mit welchem Befehl wird diese Zusicherung rot — |
| Kostenkontrolle | HISTORIE | anhang-a | Die frühere feste Trennung `produkt` ↔ `team` stammt aus dem **Ursprungsprojekt** |
| Anhang A — Loop-Infrastruktur | NORM | Regeldatei | **Der `team/`-Ordner gehört der Infrastruktur, nicht dem Projekt.** |
| Anhang A — Loop-Infrastruktur | NORM | Regeldatei | **Team-Tests laufen getrennt** |
| Anhang A — Loop-Infrastruktur | NORM | Regeldatei | Diese Datei bleibt **Regelquelle** |

---

## Verwandte Seiten

- [Anhang A.10](anhang-a.md) — Doku-Konsolidierung, die Lehre hinter diesem Inventar
- [`kit-regelinventar.py`](../geteilt/kit-regelinventar.py) — der Prüfer
- `plans/backlog.md`, `BL-56` — der Entscheid, für den dieses Inventar die Vorbedingung ist
