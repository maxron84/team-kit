"""Abnahme K25, Stufe 20 (BL-34): Der Sweep zählt Punkte an den Menschen; gibt es einen, endet er mit Exit 7 und nennt die
Zahl am Ende der Zeile, sonst Exit 0 und dieselbe Zeile wie bisher. Der Stand rückt mit harry lokal trotzdem weiter.
pruefe_punkt ist eine Attrappe, Repo unter tmp_path."""
import subprocess

import pytest

import sweep

PLAN = "plans/team-kaskade-9-probe.md"
PLANTEXT = "# Kaskade 9 — Probe\n\n```fokus\nnaht: rechner rechnet\nnaht: die Hilfe\n```\n"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def repo(git_repo):
    (git_repo / ".gitignore").write_text("__pycache__/\n.pytest_cache/\n.ralph-plan\n.harry-state\n",
                                         encoding="utf-8")
    for name, inhalt in {"src/rechner.py": "x = 1\n", "plans/beutebuch.md": "# Beutebuch\n\n## Funde\n",
                         PLAN: PLANTEXT, "werkbank.toml": '[wege]\nharry = "lokal"\n'}.items():
        (git_repo / name).parent.mkdir(parents=True, exist_ok=True)
        (git_repo / name).write_text(inhalt, encoding="utf-8")
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "von")
    (git_repo / "src" / "rechner.py").write_text("x = 2\n", encoding="utf-8")
    _git(git_repo, "commit", "-q", "-am", "stand")
    (git_repo / ".ralph-plan").write_text(PLAN + "\n", encoding="utf-8")
    (git_repo / ".harry-state").write_text(_git(git_repo, "rev-parse", "HEAD~1"), encoding="utf-8")
    return git_repo


def _attrappe(monkeypatch, ergebnisse):
    monkeypatch.setattr(sweep, "pruefe_punkt", lambda w, r, p, i, *rest: ergebnisse[i])


def test_ein_punkt_an_menschen_ist_exit_7(repo, monkeypatch):
    _attrappe(monkeypatch, {1: ("an_menschen", "an den Menschen — Antwort unbrauchbar: leere Antwort"), 2: ("ohne", "geprüft")})
    vorher = (repo / ".harry-state").read_text(encoding="utf-8")
    code, meldung = sweep.sweep(repo, "harry")
    assert code == 7
    assert meldung.endswith("Funde 0, Vermutungen 0, ohne Befund 1, nicht geprüft 0, an den Menschen 1 (auch in Teilen ohne "
                            "Antwort)")
    # Im Kit setzt den Stand das Kit (Welle S2, S5b), nicht der Sweep.
    assert (repo / ".harry-state").read_text(encoding="utf-8") == vorher


def test_ohne_an_menschen_wie_bisher(repo, monkeypatch):
    _attrappe(monkeypatch, {1: ("ohne", "geprüft"), 2: ("ungeprueft", "nicht geprüft — x")})
    code, meldung = sweep.sweep(repo, "harry")
    assert code == 0 and meldung.endswith("Funde 0, Vermutungen 0, ohne Befund 1, nicht geprüft 1")
