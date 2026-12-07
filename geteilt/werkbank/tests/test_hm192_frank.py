"""Reproducer für HM-192 (Rest von HM-183, Closeout K30): Bricht die Suite eines Fixes ohne Doku ab (Strg+C), nimmt
_behebe den Fix nur zurück, wenn er oben liegt; liegt ein anderer Commit darüber, ändert sich nichts."""
import subprocess

import pytest

import bausteine
import frank


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout.strip()


def _repo_mit_fix(tmp_path):
    """Repo wie im Reproducer zu HM-183: Basis-Commit, dann der Fix-Commit mit Werkbank-Plan, ohne Doku."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    _git(wurzel, "init", "-q")
    for schluessel, wert in (("user.name", "Test"), ("user.email", "test@example.invalid"),
                             ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        _git(wurzel, "config", schluessel, wert)
    (wurzel / "src").mkdir()
    (wurzel / "src" / "bausteine.py").write_text("# stub\n", encoding="utf-8")
    (wurzel / "tests").mkdir()
    (wurzel / "tests" / "test_hm1.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    (wurzel / "plans").mkdir()
    (wurzel / "plans" / "beutebuch.md").write_text(
        "## Fund\n\n### HM-1: Test-Fund\n\n- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm1.py`\n- **Ort des Fixes**: `src/bausteine.py` (`baue_stufe`)\n",
        encoding="utf-8")
    (wurzel / "CHANGELOG.md").write_text("## [Unreleased]\n\n### Fixes\n\n", encoding="utf-8")
    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "start")
    (wurzel / "plans" / "frank").mkdir()
    (wurzel / "plans" / "frank" / "hm-1.md").write_text("# Plan\n", encoding="utf-8")
    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "Werkbank-Plan: plans/frank/hm-1.md")
    return wurzel


@pytest.fixture
def abbruch(tmp_path, monkeypatch):
    """Die volle Suite bricht mit Strg+C ab; der Baum gilt als sauber, das Werkzeug ist ein Stummel."""
    werkzeug = tmp_path / "beutebuch.py"
    werkzeug.write_text("# stub\n", encoding="utf-8")
    monkeypatch.setattr(frank, "WERKZEUG", werkzeug)
    monkeypatch.setattr(bausteine, "unsauber", lambda w: [])

    def suite(wurzel):
        raise KeyboardInterrupt

    monkeypatch.setattr(bausteine, "smoke_test", suite)


def test_fremder_commit_bleibt(tmp_path, abbruch):
    wurzel = _repo_mit_fix(tmp_path)
    fix = _git(wurzel, "rev-parse", "HEAD")
    (wurzel / "notiz.md").write_text("fremd\n", encoding="utf-8")
    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "docs: fremd")
    oben = _git(wurzel, "rev-parse", "HEAD")
    with pytest.raises(KeyboardInterrupt):
        frank._behebe(wurzel, "HM-1")
    assert _git(wurzel, "rev-parse", "HEAD") == oben
    assert fix in _git(wurzel, "log", "--format=%H").split()
    assert (wurzel / "notiz.md").read_text(encoding="utf-8") == "fremd\n"


def test_fix_oben_zurueck(tmp_path, abbruch):
    wurzel = _repo_mit_fix(tmp_path)
    basis = _git(wurzel, "rev-parse", "HEAD~1")
    with pytest.raises(KeyboardInterrupt):
        frank._behebe(wurzel, "HM-1")
    assert _git(wurzel, "rev-parse", "HEAD") == basis
