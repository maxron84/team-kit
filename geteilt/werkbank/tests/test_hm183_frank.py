import subprocess
from pathlib import Path

import pytest

import bausteine
import frank


def _git(wurzel, *args):
    return subprocess.run(
        ["git", "-C", str(wurzel), *args],
        check=True, capture_output=True, text=True
    ).stdout.strip()


def test_hm183_suite_abbruch_fix_zuruckgenommen(tmp_path, monkeypatch):
    """Bricht die volle Suite nach dem Fix ab (Strg+C), ist der Fix zurückgenommen, und der Abbruch geht weiter."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()

    def git(*args):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)

    git("init", "-q")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    git("config", "core.autocrlf", "false")
    git("config", "commit.gpgsign", "false")

    # Basis-Commit: Beutebuch, Reproducer-Test, Quelle, CHANGELOG
    (wurzel / "src").mkdir()
    (wurzel / "src" / "bausteine.py").write_text("# stub\n", encoding="utf-8")
    (wurzel / "tests").mkdir()
    (wurzel / "tests" / "test_hm1.py").write_text("def test_x():\n    pass\n", encoding="utf-8")
    (wurzel / "plans").mkdir()
    (wurzel / "plans" / "beutebuch.md").write_text(
        "## Fund\n\n"
        "### HM-1: Test-Fund\n\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm1.py`\n"
        "- **Ort des Fixes**: `src/bausteine.py` (`baue_stufe`)\n",
        encoding="utf-8",
    )
    (wurzel / "CHANGELOG.md").write_text(
        "## [Unreleased]\n\n### Fixes\n\n", encoding="utf-8"
    )
    git("add", "-A")
    git("commit", "-q", "-m", "start")
    base_commit = _git(wurzel, "rev-parse", "HEAD")

    # Fix-Commit mit Plan
    (wurzel / "plans" / "frank").mkdir(parents=True)
    (wurzel / "plans" / "frank" / "hm-1.md").write_text("# Plan\n", encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "Werkbank-Plan: plans/frank/hm-1.md")

    # Patches
    monkeypatch.setattr(bausteine, "unsauber", lambda w: False)

    werkzeug_pfad = tmp_path / "beutebuch.py"
    werkzeug_pfad.write_text("# stub\n", encoding="utf-8")
    monkeypatch.setattr(frank, "WERKZEUG", werkzeug_pfad)

    def _smoke_kw(w):
        raise KeyboardInterrupt

    orig_smoke = bausteine.smoke_test
    bausteine.smoke_test = _smoke_kw
    try:
        # Der Abbruch muss weiterpropagieren
        with pytest.raises(KeyboardInterrupt):
            frank._behebe(wurzel, "HM-1")
    finally:
        bausteine.smoke_test = orig_smoke

    # Nach dem Abbruch ist der Fix zurückgenommen: HEAD zeigt den Commit vor dem Fix
    assert _git(wurzel, "rev-parse", "HEAD") == base_commit
