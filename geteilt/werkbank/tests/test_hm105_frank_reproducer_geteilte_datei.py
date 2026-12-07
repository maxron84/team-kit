"""HM-105: Reproducer-Datei mit fremden Tests – die xfail-Marken fremder Funde dürfen nicht still verloren gehen."""
import frank
import bausteine


def test_hm105_frank_reproducer_geteilte_datei(git_repo):
    """Frank muss die xfail-Marke des fremden Tests erhalten: nur der Fund-Test wird entmarkt, oder die Datei wird abgelehnt."""
    wurzel = git_repo

    (wurzel / "plans").mkdir()
    beutebuch = (
        "# Beutebuch\n\n"
        "### HM-105: Geteilte Reproducer-Datei\n"
        "- **Angreifer**: Marv\n"
        "- **Schweregrad**: mittel\n"
        "- **Status**: an Frank übergeben\n"
        "- **Fundstelle**: `src/modul.py`\n"
        "- **Reproducer-Test**: `tests/test_fund_ablauf.py`\n"
        "- **Stand**: 2026-11-03\n"
    )
    (wurzel / "plans" / "beutebuch.md").write_text(beutebuch, encoding="utf-8")

    (wurzel / "src").mkdir()
    (wurzel / "src" / "modul.py").write_text("def los():\n    return 1\n", encoding="utf-8")

    (wurzel / "tests").mkdir()
    test_inhalt = (
        '"""Reproducer für HM-105."""\n'
        "import pytest\n"
        "\n"
        "\n"
        "def test_hm105_fehler(tmp_path):\n"
        "    assert False\n"
        "\n"
        "\n"
        "@pytest.mark.xfail(strict=True)\n"
        "def test_fremder_fund(tmp_path):\n"
        "    assert False\n"
    )
    (wurzel / "tests" / "test_fund_ablauf.py").write_text(test_inhalt, encoding="utf-8")

    bausteine.git(wurzel, "add", "-A")
    bausteine.git(wurzel, "commit", "-q", "-m", "setup")

    f = frank.fund(beutebuch, "HM-105")
    aendern, lesen = frank.pruefe(f, wurzel)
    code, meldung = frank.auftrag_anlegen(wurzel, f, aendern, lesen)

    if code == 3:
        assert (wurzel / "tests" / "test_fund_ablauf.py").read_text(encoding="utf-8").count("xfail") == 1
    else:
        quelle = wurzel / "plans" / "frank" / "hm-105" / "stufe-1" / "tests" / "test_fund_ablauf.py"
        assert "xfail" in quelle.read_text(encoding="utf-8")
