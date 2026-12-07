import subprocess
from pathlib import Path

import pytest

import bausteine
import bau
import frank


def test_behebe_wiederaufbau_nach_gerolltem_fix(tmp_path, monkeypatch, git_repo):
    """HM-125: Plan und Reproducer existieren, aber der Fix-Commit wurde per
    git reset --hard entfernt. Frank muss den Fix neu bauen, nicht mit
    Exit 3 'Fix-Commit fehlt' abbrechen."""
    wurzel = git_repo
    hm = "HM-42"

    def git(*args):
        subprocess.run(["git", "-C", str(wurzel), *args], check=True, capture_output=True)

    # Beutebuch: HM-42 mit Status "Fix-Plan liegt vor"
    (wurzel / frank.BEUTEBUCH).parent.mkdir(parents=True, exist_ok=True)
    (wurzel / frank.BEUTEBUCH).write_text(
        "# Beutebuch\n\n"
        "### HM-42 Test-Titel\n"
        "- **Status**: Fix-Plan liegt vor\n"
        "- **Reproducer-Test**: `tests/test_hm42.py`\n"
        "- **Ort des Fixes**: `src/axel.py`\n",
        encoding="utf-8", newline="\n",
    )

    # CHANGELOG
    (wurzel / frank.CHANGELOG).write_text(
        "# Changelog\n\n## [Unreleased]\n\n### Fixes\n",
        encoding="utf-8", newline="\n",
    )

    # Ermittlungsakte (erste Zeile endet mit (Bezug: HM-42))
    (wurzel / frank.AKTEN).mkdir(parents=True, exist_ok=True)
    (wurzel / frank.AKTEN / "AX-1.md").write_text(
        "# AX-1 — Test-Titel (Bezug: HM-42)\n\n"
        "## Root-Cause\n\nUrsache: Code.\n\n"
        "## Warum Franks Versuche scheiterten\n\nVersuch 1: traf den Fehler nicht.\n\n"
        "## Schrittweiser Fix-Plan\n\n1. Fix anwenden\n\n"
        "## Neuer Test\n\n"
        "tests/test_hm42.py: rot ohne Fix\n",
        encoding="utf-8", newline="\n",
    )

    # Frank-Plan (kommittiert, aber kein Commit mit "Werkbank-Plan:" in der Nachricht)
    (wurzel / frank.ORDNER).mkdir(parents=True, exist_ok=True)
    (wurzel / frank.ORDNER / "hm-42.md").write_text(
        "# Frank lokal: HM-42\n\n"
        "Geschrieben von werkbank.py frank aus plans/beutebuch.md.\n\n"
        "## Stufe 1: Test-Titel (HM-42)\n\n"
        "Behebe den Fund unten im Code. Der Abnahmetest zeigt den Fehler: "
        "Er schlägt jetzt fehl und wird mit dem Fix grün. "
        "Alle anderen Tests bleiben grün.\n\n"
        "- **Status**: Fix-Plan liegt vor\n"
        "- **Reproducer-Test**: `tests/test_hm42.py`\n"
        "- **Ort des Fixes**: `src/axel.py`\n"
        "\n```bauauftrag\n"
        "aendern: src/axel.py\n"
        "lesen: plans/ermittlungsakten/AX-1.md\n"
        "abnahme: tests/test_hm42.py\n"
        "```\n",
        encoding="utf-8", newline="\n",
    )

    # Reproducer-Test
    (wurzel / "tests").mkdir(parents=True, exist_ok=True)
    (wurzel / "tests" / "test_hm42.py").write_text(
        "def test_ok():\n    assert True\n", encoding="utf-8", newline="\n",
    )

    # Quelldatei, die der Fund nennt
    (wurzel / "src").mkdir(parents=True, exist_ok=True)
    (wurzel / "src" / "axel.py").write_text("# axel\n", encoding="utf-8", newline="\n")

    # Alles in einem Commit (simuliert den früheren auftrag_anlegen ohne Werkzeug-Commit)
    git("add", "-A")
    git("commit", "-q", "-m", "docs: HM-42 Auftrag und Reproducer-Test")

    # Werkzeug muss existieren
    werkzeug = wurzel / "team" / "tools" / "beutebuch.py"
    werkzeug.parent.mkdir(parents=True, exist_ok=True)
    werkzeug.write_text("# werkzeug\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(frank, "WERKZEUG", werkzeug)

    # Bausteine und Bau mocken
    monkeypatch.setattr(bausteine, "unsauber", lambda w: False)

    def git_mock(wurzel_, *args):
        if "log" in args:
            return ""
        if "--short=7" in args:
            return "abc1234"
        return "abc1234567890"

    monkeypatch.setattr(bausteine, "git", git_mock)
    monkeypatch.setattr(bau, "baue_stufe", lambda plan, stufe, wurzel=None: 0)
    monkeypatch.setattr(bausteine, "smoke_test", lambda w: (0, "", None))
    monkeypatch.setattr(bausteine, "committe", lambda w, d, m: None)
    monkeypatch.setattr(frank, "status_setzen", lambda w, h, c: None)

    code, meldung = frank._behebe(wurzel, hm)

    # Erwartung: Frank baut den Fix neu statt mit "Fix-Commit fehlt" zu brechen
    assert code != frank.EXIT_FALSCH, f"Exit {code}: {meldung}"
