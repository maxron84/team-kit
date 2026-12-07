"""HM-103: Frank prüft den erzeugten Plan mit bauauftrag.lies vor dem Auftrags-Commit."""
from pathlib import Path

import pytest

import bauauftrag
import bausteine
import frank


def _beutebuch_zaun():
    """Beutebuch mit Fund HM-103, dessen Block einen ungeschlossenen Codezaun enthält."""
    return (
        "# Beutebuch\n"
        "\n"
        "## HM-103\n"
        "### HM-103: Unbrauchbarer Plan blockiert Fund\n"
        "- **Angreifer**: Harry\n"
        "- **Schweregrad**: mittel\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm103_reproducer.py`\n"
        "- **Stand**: 2026-11-03\n"
        "\n"
        "Reproschritte:\n"
        "1. Aufruf `python src/werkbank.py frank HM-103`\n"
        "```\n"
        "offener Zaun ohne Schluss\n"
        "\n"
        "Datei: `src/frank.py`\n"
    )


def _beutebuch_pfad():
    """Beutebuch mit Fund HM-103, dessen Block einen src/-Pfad nennt, den _schluessel_pfad ablehnt."""
    return (
        "# Beutebuch\n"
        "\n"
        "## HM-103\n"
        "### HM-103: Unbrauchbarer Plan blockiert Fund\n"
        "- **Angreifer**: Harry\n"
        "- **Schweregrad**: mittel\n"
        "- **Status**: an Frank übergeben\n"
        "- **Reproducer-Test**: `tests/test_hm103_reproducer.py`\n"
        "- **Stand**: 2026-11-03\n"
        "\n"
        "Dateien: `src/conftest.py`, `src/frank.py`\n"
    )


def _changelog():
    return (
        "# Changelog\n"
        "\n"
        "## [Unreleased]\n"
        "\n"
        "### Fixes\n"
    )


@pytest.fixture
def wurzel(git_repo, monkeypatch, tmp_path):
    """Repo mit Fund HM-103 (offener Zaun), Reproducer-Test, src/frank.py und CHANGELOG."""
    r = git_repo

    werkzeug_pfad = tmp_path / "beutebuch.py"
    werkzeug_pfad.write_text("# werkzeug\n", encoding="utf-8")
    monkeypatch.setattr(frank, "WERKZEUG", werkzeug_pfad)

    (r / "src").mkdir(parents=True, exist_ok=True)
    (r / "src" / "frank.py").write_text("# placeholder\n", encoding="utf-8")

    (r / "tests").mkdir(parents=True, exist_ok=True)
    (r / "tests" / "test_hm103_reproducer.py").write_text(
        "def test_fehler():\n    assert False\n", encoding="utf-8")

    (r / "plans").mkdir(parents=True, exist_ok=True)
    (r / "plans" / "beutebuch.md").write_text(_beutebuch_zaun(), encoding="utf-8")

    (r / "CHANGELOG.md").write_text(_changelog(), encoding="utf-8")

    bausteine.committe(r, ["src/frank.py", "tests/test_hm103_reproducer.py",
                           "plans/beutebuch.md", "CHANGELOG.md"], "setup")
    return r


def test_exit3_sauberer_baum_ungeschlossener_zaun(wurzel):
    """Fund mit offenem Zaun im Block: frank endet mit Exit 3, kein Plan-Commit, Reproducer bleibt in tests/."""
    code, meldung = frank.frank(wurzel, "HM-103")
    assert code == 3, f"erwartet Exit 3, bekommen {code}: {meldung}"

    plan = wurzel / "plans" / "frank" / "hm-103.md"
    assert not plan.exists(), "Plan existiert nach Fehlschlag (nicht aufgeräumt)"

    assert (wurzel / "tests" / "test_hm103_reproducer.py").exists(), \
        "Reproducer-Test wurde aus tests/ entfernt"

    anzahl = bausteine.git(wurzel, "rev-list", "--count", "HEAD").strip()
    assert anzahl == "2", f"erwartet 2 Commits (start aus git_repo, setup), gefunden {anzahl}"

    assert not bausteine.unsauber(wurzel), "Baum ist nach Fehlschlag nicht sauber"


def test_zweiter_aufruf_keine_stille_wiederverwendung(wurzel):
    """Zweiter Aufruf nach Fehlschlag: kein stiller Wiederverwendung eines kaputten Plans."""
    code1, _ = frank.frank(wurzel, "HM-103")
    assert code1 == 3

    code2, meldung2 = frank.frank(wurzel, "HM-103")
    assert code2 == 3, f"zweiter Aufruf: erwartet Exit 3, bekommen {code2}: {meldung2}"

    assert not (wurzel / "plans" / "frank" / "hm-103.md").exists()
    assert (wurzel / "tests" / "test_hm103_reproducer.py").exists()
    assert not bausteine.unsauber(wurzel)


def test_ablehnender_src_pfad_exit3(wurzel):
    """Fund mit src/conftest.py: _schluessel_pfad ablehnt Testkonfiguration, frank endet mit Exit 3."""
    (wurzel / "src" / "conftest.py").write_text("# testkonfiguration\n", encoding="utf-8")
    (wurzel / "plans" / "beutebuch.md").write_text(_beutebuch_pfad(), encoding="utf-8")
    bausteine.committe(wurzel, ["src/conftest.py", "plans/beutebuch.md"], "setup2")

    code, meldung = frank.frank(wurzel, "HM-103")
    assert code == 3, f"erwartet Exit 3, bekommen {code}: {meldung}"

    assert not (wurzel / "plans" / "frank" / "hm-103.md").exists()
    assert (wurzel / "tests" / "test_hm103_reproducer.py").exists()
    assert not bausteine.unsauber(wurzel)
