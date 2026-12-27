"""Abnahme K14, Stufe 7 (BL-10): aushaertung meldet einen Plan über GRENZE_DATEI Token mit einer
Hinweis-Zeile vor den übrigen Zeilen; der Exit-Code bleibt. Test-Repo unter tmp_path, verb direkt."""
import aushaertung
import textmass

PLAN = "plans/team-kaskade-9-probe.md"
ORDNER = "plans/team-kaskade-9-probe"
Q1 = ORDNER + "/stufe-1/tests/test_a.py"
KOPF = ("# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n"
        "**Auftrag:** Probe\n**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n")
LAGE = "\n## Lage\n\n" + "Ein Satz. " * 2500 + "\n"
STUFE = "\n## Stufe 1 — Titel 1\n\nText.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_a.py\n```\n"
FOKUS = "\n## Red-Team-Fokus\n\n```fokus\nnaht: modul.f: f liefert 1.\nbewusst: kein Commit\n```\n"
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
SH = 'TEAM_PLAN_ORDNER_BESTAND="${TEAM_PLAN_ORDNER_BESTAND:-kickoff.md team-kaskade-9-probe/}"\n'
PS1 = "$TEAM_PLAN_ORDNER_BESTAND = Team-Wert 'TEAM_PLAN_ORDNER_BESTAND' 'kickoff.md team-kaskade-9-probe/'\n"


def _aufbau(repo, lage="", test=GUT):
    (repo / "plans").mkdir(exist_ok=True)
    (repo / PLAN).write_text(KOPF + lage + STUFE + FOKUS, encoding="utf-8")
    if test is not None:
        (repo / Q1).parent.mkdir(parents=True, exist_ok=True)
        (repo / Q1).write_text(test, encoding="utf-8")
    (repo / "team.config.sh").write_text(SH, encoding="utf-8")
    (repo / "team.config.ps1").write_text(PS1, encoding="utf-8")
    return textmass.mass((repo / PLAN).read_text(encoding="utf-8"))["token"]


def _hinweis(token):
    return f"Hinweis: Plan {PLAN}: {token} Token, höchstens 8192 (kürzen, nie still)\n"


def test_langer_plan_hinweis_exit_0(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    token = _aufbau(git_repo, lage=LAGE)
    assert token > textmass.GRENZE_DATEI
    assert aushaertung.verb(PLAN) == 0
    assert capsys.readouterr().out == _hinweis(token) + f"Plan bereit: {PLAN}\nSequenz: {ORDNER}/sequenz.md\n"


def test_langer_plan_hinweis_auch_bei_exit_7(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    token = _aufbau(git_repo, lage=LAGE, test=None)
    assert aushaertung.verb(PLAN) == 7
    assert capsys.readouterr().out == _hinweis(token) + f"Abnahmetests fehlen: {Q1}\n"


def test_kurzer_plan_ohne_hinweis(git_repo, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    assert aushaertung.verb(PLAN) == 0
    assert capsys.readouterr().out == f"Plan bereit: {PLAN}\nSequenz: {ORDNER}/sequenz.md\n"


def test_kein_hinweis_zu_einem_plan_des_modells(git_repo, monkeypatch, capsys):
    """Welle S92: Sechs Stufen mit ganzem Code sind länger, und den Plan des Modells kürzt niemand von Hand."""
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, lage=LAGE)
    with (git_repo / PLAN).open("a", encoding="utf-8") as f:
        f.write("\n## Annahmen\n\n- Geschrieben von werkbank.py plan mit lokal/modell aus auftrag.md.\n")
    assert aushaertung.verb(PLAN) == 0
    assert capsys.readouterr().out == f"Plan bereit: {PLAN}\nSequenz: {ORDNER}/sequenz.md\n"
