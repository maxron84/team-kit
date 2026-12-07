"""Abnahme K26, Stufe 4: aushaertung nennt jede Stufe, die eine .py-Datei ohne Zeile funktion ändert, als Hinweis auf
stderr und bleibt bei Exit 0; ein unbekannter Name in funktion ist ein Fehler: Exit 3, keine sequenz.md. In einem
Test-Repo unter tmp_path, verb direkt aufgerufen."""
import aushaertung

PLAN = "plans/team-kaskade-9-probe.md"
ORDNER = "plans/team-kaskade-9-probe"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–2\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
STUFE = "\n## Stufe {n} — Titel {n}\n\nText.\n\n```bauauftrag\n{zaun}```\n"
FOKUS = "\n## Red-Team-Fokus\n\n```fokus\nnaht: modul.f: f liefert 1.\nbewusst: kein Commit\n```\n"
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
SH = 'TEAM_PLAN_ORDNER_BESTAND="${TEAM_PLAN_ORDNER_BESTAND:-kickoff.md team-kaskade-9-probe/}"\n'
PS1 = "$TEAM_PLAN_ORDNER_BESTAND = Team-Wert 'TEAM_PLAN_ORDNER_BESTAND' 'kickoff.md team-kaskade-9-probe/'\n"


def _aufbau(repo, zaun1):
    (repo / "plans").mkdir(exist_ok=True)
    (repo / "src").mkdir(exist_ok=True)
    (repo / "src" / "modul.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (repo / PLAN).write_text(KOPF + STUFE.format(n=1, zaun=zaun1)
                             + STUFE.format(n=2, zaun="aendern: src/modul.py\nfunktion: f\nabnahme: tests/test_b.py\n")
                             + FOKUS, encoding="utf-8")
    for quelle in (ORDNER + "/stufe-1/tests/test_a.py", ORDNER + "/stufe-2/tests/test_b.py"):
        (repo / quelle).parent.mkdir(parents=True, exist_ok=True)
        (repo / quelle).write_text(GUT, encoding="utf-8")
    (repo / "team.config.sh").write_text(SH, encoding="utf-8")
    (repo / "team.config.ps1").write_text(PS1, encoding="utf-8")


def test_hinweis_ohne_funktion_und_exit_0(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, "aendern: src/modul.py\nabnahme: tests/test_a.py\n")
    assert aushaertung.verb(PLAN) == 0
    err = capsys.readouterr().err
    assert ("werkbank: aushaertung: Hinweis: Stufe 1: ändert src/modul.py ohne Zeile funktion (kein Zaun, keine "
            "Teile)\n") in err
    assert "Stufe 2" not in err
    assert (git_repo / ORDNER / "sequenz.md").exists()


def test_unbekannter_name_exit_3(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, "aendern: src/modul.py\nfunktion: g\nabnahme: tests/test_a.py\n")
    assert aushaertung.verb(PLAN) == 3
    assert ("werkbank: aushaertung: Stufe 1: funktion g steht in keiner Datei aus aendern und in keiner Vorlage\n"
            in capsys.readouterr().err)
    assert not (git_repo / ORDNER / "sequenz.md").exists()
