"""Abnahme K13, Stufe 11 (BL-19): Mit --lokal schreibt das lokale Modell jeden fehlenden Abnahmetest;
danach prüft das Verb weiter wie ohne Modell. Ohne Karte: Attrappen von Server und lms, Test-Repo
unter tmp_path."""
import json
from pathlib import Path

import aushaertung
from attrappe_server import Attrappe, stueck

LMS = Path(__file__).resolve().parent / "attrappe_lms.py"
PLAN = "plans/team-kaskade-9-probe.md"
ORDNER = "plans/team-kaskade-9-probe"
QUELLE = ORDNER + "/stufe-1/tests/test_a.py"
GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
OHNE = "def test_a():\n    x = 1\n"


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _aufbau(repo, test=None):
    (repo / "plans").mkdir()
    (repo / "src").mkdir()
    (repo / "src" / "modul.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text('[tool.pytest.ini_options]\npythonpath = ["src"]\n',
                                         encoding="utf-8")  # S63 (Kit-BL-550): wie die Karte tests.md
    (repo / PLAN).write_text(
        "# Kaskade 9 — Probe\n\n**Plan:** Kaskade 9 — Probe\n**Typ:** Bau\n**Stufen:** 1\n**Auftrag:** Probe\n"
        "**Vorbild:** keins\nRALPH_CAP=1\nBUDGET_EMPFEHLUNG_USD=10\n\n---\n\n## Stufe 1 — Titel\n\n"
        "`f()` liefert 1.\n\n```bauauftrag\naendern: src/modul.py\nabnahme: tests/test_a.py\n```\n\n"
        "## Red-Team-Fokus\n\n```fokus\nnaht: modul.f: f liefert 1.\n```\n", encoding="utf-8")
    for name in ("team.config.sh", "team.config.ps1"):
        (repo / name).write_text("TEAM_PLAN_ORDNER_BESTAND='team-kaskade-9-probe/'\n", encoding="utf-8")
    if test is not None:
        (repo / QUELLE).parent.mkdir(parents=True)
        (repo / QUELLE).write_text(test, encoding="utf-8")


def _lauf(tmp_path, monkeypatch, antworten, lokal=True):
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}))
    monkeypatch.setenv("WERKBANK_LMS", str(LMS))
    monkeypatch.setenv("ATTRAPPE_LMS_ZUSTAND", str(zustand))
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        monkeypatch.setenv("WERKBANK_URL", a.url)
        code = aushaertung.verb(PLAN, lokal=lokal)
        anfragen = list(a.anfragen)
    return code, anfragen, json.loads(zustand.read_text())


def test_lokal_schreibt_den_test(git_repo, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    code, anfragen, lms = _lauf(tmp_path, monkeypatch, [GUT, "OK"])
    out = capsys.readouterr().out
    assert code == 0, out
    assert (git_repo / QUELLE).read_text(encoding="utf-8") == GUT
    assert f"Abnahmetest geschrieben: {QUELLE}\n" in out and f"Plan bereit: {PLAN}\n" in out
    assert (git_repo / ORDNER / "sequenz.md").exists() and len(anfragen) in (1, 2)  # K15: Gegenleser


def test_lokal_ohne_form_ist_exit_6(git_repo, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    code, anfragen, lms = _lauf(tmp_path, monkeypatch, [OHNE] * 3)
    assert code == 6 and len(anfragen) == 3
    assert ("werkbank: aushaertung: Abnahmetest nach 3 Versuchen nicht in Form: Ohne Zusicherung: test_a"
            in capsys.readouterr().err)
    assert not (git_repo / QUELLE).exists() and not (git_repo / ORDNER / "sequenz.md").exists()


def test_lokal_ohne_fehlende_tests_fragt_nicht(git_repo, tmp_path, monkeypatch):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo, test=GUT)
    code, anfragen, lms = _lauf(tmp_path, monkeypatch, [])
    assert (code, anfragen, lms["aufrufe"]) == (0, [], [])


def test_ohne_lokal_bleibt_exit_7(git_repo, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(git_repo)
    _aufbau(git_repo)
    code, anfragen, lms = _lauf(tmp_path, monkeypatch, [GUT], lokal=False)
    assert (code, anfragen) == (7, [])
    assert capsys.readouterr().out == f"Abnahmetests fehlen: {QUELLE}\n"
