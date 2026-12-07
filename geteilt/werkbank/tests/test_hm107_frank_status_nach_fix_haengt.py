import subprocess
from pathlib import Path

import frank


def test_hm107_frank_status_nach_fix_haengt(git_repo):
    """HM-107: Ein neuer Aufruf erkennt den committeten Fix und holt nur CHANGELOG und Status nach,
    oder endet mit Exit 3 und sagt, dass der Fix steht und nur der Status fehlt."""
    wurzel = git_repo

    (wurzel / "src").mkdir()
    (wurzel / "src" / "bausteine.py").write_text("# module\n", encoding="utf-8")
    (wurzel / "tests").mkdir()
    (wurzel / "plans").mkdir()
    (wurzel / "team" / "tools").mkdir(parents=True)
    (wurzel / "team" / "tools" / "beutebuch.py").write_text("import sys; sys.exit(1)\n", encoding="utf-8")

    beutebuch_text = (
        "## Funde\n\n"
        "### HM-107 Status haengt nach Fix\n\n"
        "- **Angreifer**: Architekt\n"
        "- **Schweregrad**: klein\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm107_frank_status_nach_fix_haengt.py`\n"
        "- **Datei**: `src/bausteine.py`\n"
    )
    (wurzel / "plans" / "beutebuch.md").write_text(beutebuch_text, encoding="utf-8")

    (wurzel / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n", encoding="utf-8"
    )

    def git(*args):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)

    git("add", "-A")
    git("commit", "-q", "-m", "initial")

    (wurzel / "plans" / "frank").mkdir()
    plan_text = (
        "# Frank lokal: HM-107\n\n"
        "Geschrieben von werkbank.py frank aus plans/beutebuch.md.\n\n"
        "## Stufe 1: Status haengt nach Fix (HM-107)\n\n"
        "Behebe den Fund unten im Code. Der Abnahmetest zeigt den Fehler: Er schlägt jetzt fehl und wird mit "
        "dem Fix grün. Alle anderen Tests bleiben grün.\n\n"
        "- **Angreifer**: Architekt\n"
        "- **Schweregrad**: klein\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm107_frank_status_nach_fix_haengt.py`\n"
        "- **Datei**: `src/bausteine.py`\n\n"
        "```bauauftrag\n"
        "aendern: src/bausteine.py\n"
        "abnahme: tests/test_hm107_frank_status_nach_fix_haengt.py\n"
        "```\n"
    )
    (wurzel / "plans" / "frank" / "hm-107.md").write_text(plan_text, encoding="utf-8")
    (wurzel / "tests" / "test_hm107_frank_status_nach_fix_haengt.py").write_text(
        "def test_stub():\n    assert True\n", encoding="utf-8"
    )
    (wurzel / "src" / "bausteine.py").write_text("# module\nFIXED = True\n", encoding="utf-8")

    git("add", "-A")
    git("commit", "-q", "-m", "fix(uat): HM-107")

    code, meldung = frank.frank(str(wurzel), "HM-107")
    assert code in (0, 3)
    if code == 0:
        changelog = (wurzel / "CHANGELOG.md").read_text(encoding="utf-8")
        beutebuch = (wurzel / "plans" / "beutebuch.md").read_text(encoding="utf-8")
        assert "HM-107" in changelog and "an Frank übergeben" not in beutebuch
    else:
        assert "Fix" in meldung and "Status" in meldung
