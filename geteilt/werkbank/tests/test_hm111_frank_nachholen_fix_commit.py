import subprocess

import frank


def test_frank_nennt_fix_commit_nicht_head(git_repo):
    """Ein neuer Aufruf nennt in CHANGELOG und Status den Fix-Commit, nicht den späteren HEAD."""
    wurzel = git_repo

    (wurzel / "src").mkdir()
    (wurzel / "src" / "bausteine.py").write_text("# stub\n", encoding="utf-8")
    (wurzel / "tests").mkdir()
    (wurzel / "plans" / "frank").mkdir(parents=True)

    beutebuch = (
        "# Beutebuch\n\n"
        "## FUND\n\n"
        "### HM-111 test fund\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm111_fund.py`\n"
        "- **Dateien**: `src/bausteine.py`\n"
    )
    (wurzel / "plans" / "beutebuch.md").write_text(beutebuch, encoding="utf-8")

    changelog = "## [Unreleased]\n\n### Fixes\n\n## [1.0.0]\n"
    (wurzel / "CHANGELOG.md").write_text(changelog, encoding="utf-8")

    plan_text = (
        "# Frank lokal: HM-111\n\n"
        "Geschrieben von werkbank.py frank aus plans/beutebuch.md.\n\n"
        "## Stufe 1: test fund (HM-111)\n\n"
        "Behebe den Fund unten im Code. Der Abnahmetest zeigt den Fehler: "
        "Er schlägt jetzt fehl und wird mit dem Fix grün. Alle anderen Tests bleiben grün.\n\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm111_fund.py`\n"
        "- **Dateien**: `src/bausteine.py`\n\n"
        "\n```bauauftrag\n"
        "aendern: src/bausteine.py\n"
        "lesen: \n"
        "abnahme: tests/test_hm111_fund.py\n"
        "```\n"
    )
    (wurzel / "plans" / "frank" / "hm-111.md").write_text(plan_text, encoding="utf-8")

    (wurzel / "tests" / "test_hm111_fund.py").write_text(
        "def test_fund():\n    assert True\n", encoding="utf-8"
    )

    # Fix-Commit: enthält die Plan-Referenz im Commit-Text
    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(wurzel), "commit", "-q", "-m",
         "fix: HM-111\n\nWerkbank-Plan: plans/frank/hm-111.md"],
        check=True, capture_output=True,
    )
    fix_commit = subprocess.run(
        ["git", "-C", str(wurzel), "rev-parse", "--short=7", "HEAD"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()

    # Späterer Commit (z. B. docs vom Architekten), der HEAD ist
    (wurzel / "docs_extra.md").write_text("later change\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(wurzel), "add", "-A"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(wurzel), "commit", "-q", "-m", "docs: add extra notes"],
        check=True, capture_output=True,
    )
    head_commit = subprocess.run(
        ["git", "-C", str(wurzel), "rev-parse", "--short=7", "HEAD"],
        check=True, capture_output=True, text=True,
    ).stdout.strip()

    assert fix_commit != head_commit

    code, meldung = frank.frank(wurzel, "HM-111")

    changelog_text = (wurzel / "CHANGELOG.md").read_text(encoding="utf-8")
    beutebuch_text = (wurzel / "plans" / "beutebuch.md").read_text(encoding="utf-8")
    assert (fix_commit in changelog_text and fix_commit in beutebuch_text
            and head_commit not in changelog_text and head_commit not in beutebuch_text)
