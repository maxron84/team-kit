import subprocess
from pathlib import Path

import pytest

import bau
import bausteine
import frank


def _git(wurzel, *args):
    subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)


def test_hm102_scheitert_baum_bliebt_sauber(git_repo, monkeypatch):
    """status_setzen scheitert → der Baum bleibt sauber, ein Folgeaufruf wird nicht
    mit „Baum nicht sauber" blockiert."""
    wurzel = git_repo

    # Quelle, Reproducer-Test, Beutebuch, CHANGELOG und Plan anlegen
    (wurzel / "src").mkdir()
    (wurzel / "src" / "quelldatei.py").write_text("# source\n", encoding="utf-8")

    (wurzel / "tests").mkdir(exist_ok=True)
    (wurzel / "tests" / "test_hm102_reproducer.py").write_text(
        "def test_pass():\n    assert True\n", encoding="utf-8"
    )

    (wurzel / "plans").mkdir()
    beutebuch = (
        "# Beutebuch\n\n"
        "## Vorlage\n\n"
        "### HM-000 Beispieltitel\n\n"
        "- **Status**: erledigt\n\n"
        "## Funde\n\n"
        "### HM-102 Ein Fund\n\n"
        "- **Angreifer**: Harry\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm102_reproducer.py`\n\n"
        "Behebe `src/quelldatei.py`.\n"
    )
    (wurzel / "plans" / "beutebuch.md").write_text(beutebuch, encoding="utf-8")

    changelog = (
        "# Changelog\n\n"
        "## [Unreleased]\n\n"
        "### Fixes\n\n"
        "- **Alt** (HM-001, abc1234). Behoben.\n\n"
        "## [1.0.0] - 2026-01-01\n"
    )
    (wurzel / "CHANGELOG.md").write_text(changelog, encoding="utf-8")

    (wurzel / "plans" / "frank").mkdir()
    (wurzel / "plans" / "frank" / "hm-102.md").write_text("# Plan\n", encoding="utf-8")

    _git(wurzel, "add", "-A")
    _git(wurzel, "commit", "-q", "-m", "setup")

    # Falls baue_stufe aufgerufen wird (Pfad „Fix committen, CHANGELOG zurücksetzen"):
    # Fix committen, Exit 0.
    def _baue_stufe(plan, stufe, wurzel=None):
        src = Path(wurzel) / "src" / "quelldatei.py"
        src.write_text("# source - fixed\n", encoding="utf-8")
        _git(wurzel, "add", "-A")
        _git(wurzel, "commit", "-q", "-m", "fix")
        return 0

    monkeypatch.setattr(bau, "baue_stufe", _baue_stufe)
    monkeypatch.setattr(bausteine, "smoke_test", lambda w: (0, "", ""))

    # Werkzeug fehlt → status_setzen wirft FrankFalsch
    monkeypatch.setattr(frank, "WERKZEUG", Path(wurzel) / "keins_tool.py")

    # Erster Aufruf: scheitert (FrankFalsch)
    with pytest.raises(frank.FrankFalsch):
        frank.behebe(wurzel, "HM-102")

    # Der Baum muss sauber bleiben: keine modifizierten oder neuen Dateien
    status = subprocess.run(
        ["git", "-C", str(wurzel), "status", "--porcelain"],
        capture_output=True, text=True,
    ).stdout.strip()
    assert status == "", f"Baum nicht sauber nach fehlgeschlagenem Aufruf: {status}"

    # Zweiter Aufruf: nicht mit „Baum nicht sauber" blockiert
    with pytest.raises(frank.FrankFalsch) as exc_info:
        frank.behebe(wurzel, "HM-102")
    assert "Baum nicht sauber" not in str(exc_info.value), (
        f"Folgeaufruf wurde blockiert: {exc_info.value}"
    )
