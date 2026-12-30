"""Welle S43 (Kit-BL-487): die Handabnahme nach einer Kaskade. Der Owner am 2026-12-16, nach Kaskade 7 in `Feld K`:
„Läuft, mir fällt gerade ein, zwischen der Implementierung echter Features findet keine Aufforderung an den User
statt, UATs durchzuführen, es wird einfach weiter drauflos entwickelt.“

Nach der Buchung nennt stand Schritt 5, wenn die Kaskade den Produktivcode geändert hat: werkbank.py handabnahme legt
<Plan-Ordner>/kaskade-<N>-handabnahme.md an und sagt dem Berater, was er dem Menschen vorlegt. Der Mensch probiert aus
und antwortet mit A (passt), B (etwas stimmt nicht, sein Satz geht in den nächsten Auftrag) oder C (später, die
nächste Handabnahme umfasst auch diese Kaskade). Hat die nächste Kaskade schon begonnen, aber keine Stufe gebaut,
wartet sie: Im Feld war der Auftrag von Kaskade 8 schon committet und plan für sie gelaufen, als der Owner den
Wunsch schrieb.
"""
import subprocess
import sys
from pathlib import Path

import pytest

import aushaertung
import handabnahme
import stand

WURZEL = Path(__file__).resolve().parents[3]
WERKBANK = Path(__file__).resolve().parents[1]  # im Kit geteilt/werkbank, im Projekt team/werkbank
LEDGER = '2026-12-16 | {n} | 0.0000 | lokal | produkt | {rolle} | Notiz | {{"v":2}}\n'
AGENTS = ("# AGENTS.md\n\n| Was | Wert |\n|---|---|\n| Zweck | Ein Werkzeug im Terminal |\n"
          "| Produktivcode | `src/` |\n| Tests | `tests/` |\n| Auslieferung | Keine: läuft aus dem Ordner |\n")


def _git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout


def _schreibe(repo, name, text, anhaengen=False):
    pfad = Path(repo) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "a" if anhaengen else "w", encoding="utf-8") as f:
        f.write(text)


def _commit(repo, nachricht):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


def _auftrag(n, titel="Hilfe", zusage="Der Befehl --hilfe zeigt die Hilfe. Ein leerer Wert endet mit Exit 1."):
    return (f"**Plan:** Kaskade {n} — {titel}\n**Typ:** Bau\n**Auftrag:** {zusage}\n**Vorbild:** keins\n---\n"
            "## Lage\n\nNeu.\n\n## Schnittstelle\n\n- `bash src/werkzeug.sh --hilfe` zeigt die Hilfe\n"
            "- `bash src/werkzeug.sh \"\"` endet mit Exit 1\n")


def _kaskade(repo, n, geaendert=True, gebucht=True, name="hilfe"):
    """Eine abgeschlossene Kaskade n: Auftrag, Plan, eine gebaute Stufe (am Produktivcode, wenn geaendert, sonst nur
    an einem Test), Fragen, Doc mit „Für Menschen“, mit gebucht die Buchung im Ledger; alles committet,
    .ralph-plan zeigt auf den Plan. Liefert den Plan."""
    plan = f"plans/team-kaskade-{n}-{name}.md"
    if not (Path(repo) / "AGENTS.md").exists():
        _schreibe(repo, "AGENTS.md", AGENTS)
        _schreibe(repo, "src/werkzeug.sh", "echo start\n")
        _commit(repo, "start")
    _schreibe(repo, f"plans/team-kaskade-{n}-{name}/auftrag.md", _auftrag(n))
    _commit(repo, f"docs(plan): Auftrag Kaskade {n}")
    _schreibe(repo, plan, f"# Kaskade {n} — Hilfe\n\n## Stufe 1 — Hilfe\n")
    _commit(repo, f"docs(plan): Plan Kaskade {n}")
    _schreibe(repo, "src/werkzeug.sh" if geaendert else f"tests/test_k{n}.py", f"# Stufe von Kaskade {n}\n",
              anhaengen=True)
    _commit(repo, f"feat(stufe-1): Kaskade {n}")
    _schreibe(repo, f"plans/kaskade-{n}-abschluss-fragen.md", "# Fragen\n")
    _schreibe(repo, f"plans/kaskade-{n}-abschluss.md", f"# Kaskade {n} — Abschluss-Protokoll\n\n## 0. Für Menschen\n\n"
              "Das Werkzeug zeigt jetzt eine Hilfe.\n\n## 1. Ist-Stand\n\nx\n")
    _schreibe(repo, ".budget-ledger", LEDGER.format(n=n, rolle="architekt"), anhaengen=True)
    if gebucht:
        _schreibe(repo, ".budget-ledger", LEDGER.format(n=n, rolle="roles"), anhaengen=True)
    _schreibe(repo, ".ralph-plan", plan + "\n")
    _commit(repo, f"docs: Abschluss Kaskade {n}")
    return plan


def _stand(repo, capsys):
    assert stand.stand(repo) == 0
    return capsys.readouterr().out


def _schritt(aus):
    return aus.split("Nächster Schritt laut Briefing: ", 1)[1].split("\n", 1)[0]


def _antworten(repo, n, antwort):
    pfad = Path(repo) / handabnahme.datei(n)
    if not pfad.exists():
        _schreibe(repo, handabnahme.datei(n), handabnahme.vorlage({"n": n, "umfasst": [n]}))
    text = pfad.read_text(encoding="utf-8")
    pfad.write_text(text.replace("Antwort:\n", f"Antwort:\n\n{antwort}\n"), encoding="utf-8")
    _commit(repo, f"docs(plan): Handabnahme nach Kaskade {n}")


# --- stand: Schritt 5 nach der Buchung --------------------------------------------------------------------------------

def test_nach_der_buchung_kommt_die_handabnahme(git_repo, capsys):
    _kaskade(git_repo, 1)
    aus = _stand(git_repo, capsys)
    assert ("Handabnahme nach Kaskade 1: offen, umfasst Kaskade 1 (plans/kaskade-1-handabnahme.md noch nicht "
            "angelegt).") in aus, aus
    schritt = _schritt(aus)
    assert schritt.startswith("Schritt 5: die Handabnahme nach Kaskade 1. Der Mensch probiert aus, was gebaut ist, "
                              "bevor die nächste Kaskade beginnt (Kit-BL-487)."), schritt
    assert ("Dann fährst du selbst werkbank.py handabnahme, wie stand, ohne Freigabe; dem Menschen gibst du diesen "
            "Befehl nicht (Kit-BL-491). Es legt plans/kaskade-1-handabnahme.md an") in schritt, schritt  # seit S45
    assert schritt.endswith("Erst danach der Auftrag der nächsten Kaskade."), schritt
    assert "Befehl für den Menschen" not in aus and "Selbst fahren" not in aus, "ausprobieren kann nur der Mensch"
    assert stand.lage_aus_text(aus)["zeile"] == "", "werkbank.py fahren hat nichts zu fahren"


def test_vor_der_buchung_sagt_schritt_4_was_danach_kommt(git_repo, capsys):
    _kaskade(git_repo, 1, gebucht=False)
    aus = _stand(git_repo, capsys)
    schritt = _schritt(aus)
    assert schritt.startswith("Schritt 4: Doc und Fragen committen, dann die Kosten buchen"), schritt
    assert ("(Kit-BL-459). Danach die Handabnahme (Schritt 5): Der Mensch probiert aus, was gebaut ist (Kit-BL-487). "
            "Bevor die nächste beginnt") in schritt, schritt
    assert schritt.endswith(stand.OFFEN_VORLEGEN), schritt
    assert f"Befehl für den Menschen, wörtlich: {aushaertung.befehl_buchen(1, 'produkt')}" in aus, aus


def test_ohne_aenderung_am_produktivcode_keine_handabnahme(git_repo, capsys):
    _kaskade(git_repo, 1, geaendert=False)
    aus = _stand(git_repo, capsys)
    assert "Handabnahme nach Kaskade 1: nicht nötig, der Produktivcode blieb seit ihrem Plan gleich." in aus, aus
    assert _schritt(aus).startswith("Schritt 4: Die Kosten von Kaskade 1 sind gebucht"), aus
    assert "Will er etwas Neues, beginnt die nächste Kaskade mit dem Auftrag (Kit-BL-462)." in _schritt(aus)


def test_die_alte_signatur_bleibt():
    """Feldtests rufen naechster_schritt mit zehn Argumenten und gebucht; ohne hand bleibt alles wie vor S43."""
    da = {"auftrag": True, "plan": True, "sequenz": True, "fragen": True, "doc": True}
    alt = stand.naechster_schritt("plans/team-kaskade-1-x.md", da, 1, 1, [], False, 1, "2", "", "produkt",
                                  gebucht=True)
    assert alt.startswith("Schritt 4: Die Kosten von Kaskade 1 sind gebucht") and alt.endswith(stand.OFFEN_VORLEGEN)
    assert "Handabnahme" not in alt


# --- das Verb -----------------------------------------------------------------------------------------------------

def _schritte(repo, schritte="1. --hilfe\n", n=1):
    """Legt die Handabnahme nach Kaskade n an und trägt Schritte ein, die passen; liefert die Datei."""
    assert handabnahme.main([str(n)], repo) == 0
    datei = Path(repo) / handabnahme.datei(n)
    datei.write_text(datei.read_text(encoding="utf-8").replace("## Schritte\n", f"## Schritte\n\n{schritte}"),
                     encoding="utf-8")
    return datei


def test_das_verb_legt_die_datei_an_und_sagt_was_vorzulegen_ist(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    datei = git_repo / "plans" / "kaskade-1-handabnahme.md"
    assert datei.read_text(encoding="utf-8") == handabnahme.vorlage({"n": 1, "umfasst": [1]})
    for teil in ("Datei: plans/kaskade-1-handabnahme.md — eben angelegt.",
                 "Umfasst: Kaskade 1; abgenommen ist bisher keine.",
                 "- Kaskade 1 — Hilfe: Der Befehl --hilfe zeigt die Hilfe. Ein leerer Wert endet mit Exit 1.",
                 "  - `bash src/werkzeug.sh --hilfe` zeigt die Hilfe",
                 "Für Menschen (Doc von Kaskade 1): Das Werkzeug zeigt jetzt eine Hilfe.",
                 "Geändert im Produktivcode seit Kaskade 1: src/werkzeug.sh",
                 "Das Projekt (AGENTS.md): Zweck: Ein Werkzeug im Terminal; Produktivcode: `src/`; Auslieferung: "
                 "Keine: läuft aus dem Ordner",
                 "Das Programm des Projekts startest du nicht selbst"):
        assert teil in aus, (teil, aus)
    assert "**Wie war es?**" not in aus, "seit Welle S118 erst mit dem Leitfaden, wenn die Schritte passen"
    schritte = datei.read_text(encoding="utf-8").replace("## Schritte\n", "## Schritte\n\n1. --hilfe\n")
    datei.write_text(schritte, encoding="utf-8")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    for teil in ("Datei: plans/kaskade-1-handabnahme.md — liegt da, ohne Antwort.",
                 "**Kaskade 1 ist fertig: Probier aus, was gebaut ist, bevor die nächste beginnt.**",
                 "**Wie war es?**\n- **A** — passt, alles wie beschrieben.\n- **B** — etwas stimmt nicht: schreib "
                 "mir in einem Satz, was.\n- **C** — jetzt nicht, später; dann fragt dich die nächste Handabnahme "
                 "wieder.\n",
                 'git add plans/kaskade-1-handabnahme.md && git commit -m "docs(plan): Handabnahme nach Kaskade 1"'):
        assert teil in aus, (teil, aus)
    assert datei.read_text(encoding="utf-8") == schritte, "ein zweiter Aufruf überschreibt nichts"
    assert stand.lage_aus_text(_stand(git_repo, capsys))["schritt"].startswith("Schritt 5: die Handabnahme")


def test_ohne_kaskade_mit_doc_endet_das_verb_mit_exit_2(git_repo, capsys):
    assert handabnahme.main([], git_repo) == handabnahme.EXIT_AUFRUF
    assert "keine Kaskade mit Doc" in capsys.readouterr().out
    assert not list((git_repo).glob("plans/*handabnahme*"))


def test_das_verb_steht_in_der_hilfe_und_nimmt_eine_nummer(git_repo):
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "--hilfe"],
                       capture_output=True, text=True, encoding="utf-8")
    assert "  handabnahme [<N>]             Nach dem Closeout, ohne Modell (Welle S43)" in r.stdout, r.stdout[-3000:]
    _kaskade(git_repo, 1)
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "handabnahme",
                        "plans/team-kaskade-1-hilfe.md"], cwd=git_repo, capture_output=True, text=True,
                       encoding="utf-8")
    assert r.returncode == 0 and "Handabnahme nach Kaskade 1 (Kit-BL-487)" in r.stdout, r.stdout + r.stderr


# --- die Antwort ----------------------------------------------------------------------------------------------------

def test_die_antwort_wird_gelesen():
    assert handabnahme.antwort("# H\n\n## Schritte\n\n1. x\n\n## Ergebnis\n\nAntwort:\n\nB — Die Hilfe fehlt.\n") \
        == "B — Die Hilfe fehlt."
    assert handabnahme.antwort("## Ergebnis\n\nAntwort:\n") == ""
    for wert, b, satz in (("A", "A", "A"), ("**B** — Die Hilfe fehlt.", "B", "Die Hilfe fehlt."),
                          ("c: später", "C", "später"), ("Alles gut", "?", "Alles gut"), ("", "", "")):
        assert handabnahme.buchstabe(wert) == b, wert
        assert handabnahme.ohne_buchstabe(wert) == satz, wert


def test_eine_antwort_b_geht_in_den_naechsten_auftrag(git_repo, capsys):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "B — Die Hilfe nennt den Schalter --frage nicht.")
    aus = _stand(git_repo, capsys)
    assert ("Handabnahme nach Kaskade 1: B, etwas stimmt nicht — „Die Hilfe nennt den Schalter --frage nicht.“ "
            "(plans/kaskade-1-handabnahme.md)") in aus, aus
    schritt = _schritt(aus)
    assert schritt.startswith("Schritt 4: Die Kosten von Kaskade 1 sind gebucht"), schritt
    assert schritt.endswith(" Die Handabnahme nach Kaskade 1 fand: „Die Hilfe nennt den Schalter --frage nicht.“ Hat "
                            "Frank es noch nicht behoben, schlägst du ihn als A vor (Frank-Fix), wenn es ein Fehler "
                            "an einer Stelle ist, den ein Test zeigen kann (Kit-BL-756). Sonst beginnt der Auftrag "
                            "der nächsten Kaskade damit: als A empfohlen, sein Satz wörtlich unter Lage "
                            "(Kit-BL-487)."), schritt
    _kaskade(git_repo, 2, name="frage")
    h = handabnahme.lage(git_repo)
    assert (h["n"], h["umfasst"], h["bis"], h["befund"]) == (2, [2], 1, "Die Hilfe nennt den Schalter --frage nicht.")
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert ("Bei der letzten Handabnahme (nach Kaskade 1) fand der Mensch: „Die Hilfe nennt den Schalter --frage "
            "nicht.“ Prüf mit ihm, ob das jetzt passt.") in aus, aus


def test_c_heisst_spaeter_und_die_naechste_umfasst_beide(git_repo, capsys):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "C")
    assert _schritt(_stand(git_repo, capsys)).endswith(
        " Die Handabnahme nach Kaskade 1 steht aus (C, später): Die nächste umfasst auch diese Kaskade (Kit-BL-487).")
    _kaskade(git_repo, 2, name="frage")
    aus = _stand(git_repo, capsys)
    assert "Handabnahme nach Kaskade 2: offen, umfasst Kaskade 1 bis 2" in aus, aus
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    assert "Umfasst: Kaskade 1 bis 2; abgenommen ist bisher keine." in aus and "- Kaskade 1 — Hilfe: " in aus, aus
    _antworten(git_repo, 2, "A — passt")
    _kaskade(git_repo, 3, name="mehr")
    assert handabnahme.lage(git_repo)["umfasst"] == [3], "A deckt die Kaskaden bis zu ihr"


def _wartet(aus):
    assert "Handabnahme nach Kaskade 1: offen, umfasst Kaskade 1" in aus, aus
    assert _schritt(aus).startswith("Schritt 5 von Kaskade 1 fehlt noch: die Handabnahme. Kaskade 2 hat noch keine "
                                    "Stufe gebaut und wartet darauf"), aus
    assert _schritt(aus).endswith("Erst danach geht Kaskade 2 weiter, mit dem Schritt, den stand dann nennt."), aus
    assert "Befehl für den Menschen" not in aus, "Plan und Bau fährt fahren erst nach der Handabnahme"


def test_hat_die_naechste_noch_nichts_gebaut_wartet_sie(git_repo, capsys):
    _kaskade(git_repo, 1)
    _schreibe(git_repo, "plans/team-kaskade-2-frage/auftrag.md", _auftrag(2, "Frage", "Mehr."))
    _commit(git_repo, "docs(plan): Auftrag Kaskade 2")
    aus = _stand(git_repo, capsys)
    assert aus.startswith("Kaskade 2: Plan plans/team-kaskade-2-frage.md (die nächste Kaskade"), aus
    _wartet(aus)
    _schreibe(git_repo, "plans/team-kaskade-2-frage.md", "# Kaskade 2 — Frage\n\n## Stufe 1 — Frage\n")
    _schreibe(git_repo, "plans/team-kaskade-2-frage/sequenz.md", "# Sequenz\n")
    _schreibe(git_repo, f"plans/team-kaskade-2-frage/{aushaertung.skriptname()}", "echo sequenz\n")
    _commit(git_repo, "docs(plan): Plan Kaskade 2")
    _wartet(_stand(git_repo, capsys))  # Plan und Sequenz liegen, keine Stufe ist gebaut
    _antworten(git_repo, 1, "A")
    aus = _stand(git_repo, capsys)
    assert "Handabnahme nach Kaskade 1:" not in aus and _schritt(aus).startswith("Schritt 3: "), aus
    assert "Befehl für den Menschen, wörtlich: " in aus, aus


def test_baut_die_naechste_schon_bleibt_es_beim_hinweis(git_repo, capsys):
    _kaskade(git_repo, 1)
    _schreibe(git_repo, "plans/team-kaskade-2-frage/auftrag.md", _auftrag(2, "Frage", "Mehr."))
    _schreibe(git_repo, "plans/team-kaskade-2-frage.md", "# Kaskade 2 — Frage\n\n## Stufe 1 — a\n\n## Stufe 2 — b\n")
    _schreibe(git_repo, "plans/team-kaskade-2-frage/sequenz.md", "# Sequenz\n")
    _commit(git_repo, "docs(plan): Plan Kaskade 2")
    _schreibe(git_repo, "src/werkzeug.sh", "# Stufe 1 von Kaskade 2\n", anhaengen=True)
    _commit(git_repo, "feat(stufe-1): Kaskade 2")
    aus = _stand(git_repo, capsys)
    assert "Handabnahme nach Kaskade 1: offen, umfasst Kaskade 1" in aus, aus
    assert _schritt(aus).startswith("Schritt 3: "), "mitten im Bau hält die Handabnahme nichts an"


# --- Briefing, Anleitung, TEAM.md -----------------------------------------------------------------------------------

def _text(*teile):
    pfad = WURZEL.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (Installation des Projekts)")
    return " ".join(pfad.read_text(encoding="utf-8").split())


def test_briefing_anleitung_und_team_md_sagen_es():
    howto = _text("doku", "howto-lokal-mit-cline.md")
    # seit Welle S103 fünf Schritte, dieselben wie in stand (bis dahin zählte die Anleitung sieben)
    assert "5. **Ausprobieren (Handabnahme):** Hat die Kaskade am Programm etwas geändert" in howto
    assert "Danach ist `git status` leer, und es folgt Schritt 5." in howto
    assert "Erst danach beginnt die nächste Kaskade mit dem Auftrag." in howto
    team = _text("bootstrap", "TEAM.md")
    assert "`werkbank.py handabnahme` kurze Schritte, und das Kit macht daraus deinen Leitfaden" in team  # Welle S118
