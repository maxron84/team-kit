"""Abnahme K13, Stufe 9 (BL-19): Das Verb aushaertung prüft einen lokalen Plan, meldet offene Punkte
(Exit 7) und Fehler (Exit 3), schreibt sonst nur sequenz.md (Exit 0; seit Welle S33 daneben ihr Skript,
Kit-BL-460) und committet nichts. In einem Test-Repo unter tmp_path, verb direkt aufgerufen."""
import subprocess

import aushaertung

PLAN = "plans/team-kaskade-9-probe.md"
ORDNER = "plans/team-kaskade-9-probe"
Q1 = ORDNER + "/stufe-1/tests/test_a.py"
Q2 = ORDNER + "/stufe-2/tests/test_b.py"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1–2\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=2\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
STUFE = "\n## Stufe {n} — Titel {n}\n\nText.\n\n```bauauftrag\n{zaun}```\n"
FOKUS = "\n## Red-Team-Fokus\n\n```fokus\nnaht: modul.f: f liefert 1.\nbewusst: {bewusst}\n```\n"
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
SH = 'TEAM_PLAN_ORDNER_BESTAND="${TEAM_PLAN_ORDNER_BESTAND:-kickoff.md team-kaskade-9-probe/}"\n'
PS1 = "$TEAM_PLAN_ORDNER_BESTAND = Team-Wert 'TEAM_PLAN_ORDNER_BESTAND' 'kickoff.md team-kaskade-9-probe/'\n"


def _aufbau(repo, kopf=KOPF, zaun1="aendern: src/modul.py\nabnahme: tests/test_a.py\n",
            bewusst="kein Commit", tests=(GUT, GUT), sh=SH, ps1=PS1):
    (repo / "plans").mkdir(exist_ok=True)
    (repo / PLAN).write_text(kopf + STUFE.format(n=1, zaun=zaun1)
                             + STUFE.format(n=2, zaun="aendern: src/modul.py\nabnahme: tests/test_b.py\n")
                             + FOKUS.format(bewusst=bewusst), encoding="utf-8")
    for quelle, inhalt in zip((Q1, Q2), tests):
        if inhalt is not None:
            (repo / quelle).parent.mkdir(parents=True, exist_ok=True)
            (repo / quelle).write_text(inhalt, encoding="utf-8")
    (repo / "team.config.sh").write_text(sh, encoding="utf-8")
    (repo / "team.config.ps1").write_text(ps1, encoding="utf-8")


def _dateien(repo):
    return {p.relative_to(repo).as_posix() for p in repo.rglob("*") if p.is_file() and ".git" not in p.parts}


def _commits(repo):
    return subprocess.run(["git", "-C", str(repo), "rev-list", "--count", "HEAD"],
                          capture_output=True, text=True, check=True).stdout.strip()


def test_tests_fehlen(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, tests=(None, None))
    assert aushaertung.verb(PLAN) == 7
    assert capsys.readouterr().out == f"Abnahmetests fehlen: {Q1}, {Q2}\n"
    assert not (git_repo / ORDNER / "sequenz.md").exists()


def test_bereit_schreibt_nur_die_sequenz(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    vorher = _dateien(git_repo)
    assert aushaertung.verb(PLAN) == 0
    assert capsys.readouterr().out == f"Plan bereit: {PLAN}\nSequenz: {ORDNER}/sequenz.md\n"
    skript = ORDNER + "/" + aushaertung.skriptname()
    assert _dateien(git_repo) == vorher | {ORDNER + "/sequenz.md", skript} and _commits(git_repo) == "1"
    erwartet = aushaertung.sequenz(PLAN, aushaertung.fokus(git_repo, PLAN))
    assert (git_repo / ORDNER / "sequenz.md").read_bytes() == erwartet.encode("utf-8")
    (git_repo / ORDNER / "sequenz.md").write_text("alt\n", encoding="utf-8")
    assert aushaertung.verb(PLAN) == 0
    assert (git_repo / ORDNER / "sequenz.md").read_bytes() == erwartet.encode("utf-8")


def test_test_ohne_form(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, tests=("def test_a():\n    x = 1\n", GUT))
    assert aushaertung.verb(PLAN) == 3
    assert (f"werkbank: aushaertung: Abnahmetest nicht in Form: {Q1}: Ohne Zusicherung: test_a\n"
            in capsys.readouterr().err)


def test_kopf_und_schnitt(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, kopf=KOPF.replace("**Vorbild:** keins\n", ""))
    assert aushaertung.verb(PLAN) == 3
    assert "werkbank: aushaertung: Plankopf: es fehlt Vorbild\n" in capsys.readouterr().err
    _aufbau(git_repo, zaun1="aendern: src/a.py\naendern: src/b.py\nneu: src/c.py\nabnahme: tests/test_a.py\n")
    assert aushaertung.verb(PLAN) == 3
    assert "werkbank: aushaertung: Stufe 1: 3 Dateien zu ändern, höchstens 2\n" in capsys.readouterr().err


def test_fokus_mit_hochkomma(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, bewusst="Entscheid von Hans' Seite")
    assert aushaertung.verb(PLAN) == 3
    assert "werkbank: aushaertung: Fokus: Hochkomma: U+0027\n" in capsys.readouterr().err
    assert not (git_repo / ORDNER / "sequenz.md").exists()


def test_der_plan_ordner_muss_nicht_in_der_konfiguration_stehen(git_repo, monkeypatch, capsys):
    """Im Kit (Entscheid des Owners vor S4, mit S5): Die Pruefung auf TEAM_PLAN_ORDNER_BESTAND faellt — die
    Abnahmequellen schuetzt das Kit selbst (*/stufe-*/*). In `Feld H` war das Exit 7."""
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, ps1=PS1.replace(" team-kaskade-9-probe/", " team-kaskade-9-probe-alt/"))
    (git_repo / "team.config.sh").unlink()
    assert aushaertung.verb(PLAN) == 0
    assert "TEAM_PLAN_ORDNER_BESTAND" not in capsys.readouterr().out


def test_falscher_name_und_fehlender_plan(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    assert aushaertung.verb("plans/plan.md") == 3
    assert aushaertung.verb("plans/team-kaskade-9-fehlt.md") == 3
    err = capsys.readouterr().err
    assert "werkbank: aushaertung: Planname passt nicht: plans/plan.md\n" in err
    assert "werkbank: aushaertung: Plan fehlt: plans/team-kaskade-9-fehlt.md\n" in err
