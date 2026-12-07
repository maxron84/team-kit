"""Abnahme K21, Stufe 5 (BL-25): Bausteine des Dreisatzes: die CHANGELOG-Zeile, ihr Platz unter ### Fixes im
Abschnitt ## [Unreleased], der Status über das Werkzeug des Kits. Unter tmp_path."""
import pytest

import frank

F = {"hm": "HM-7", "titel": "`rechner`: add zieht ab", "reproducer": "tests/test_hm7_add.py"}
LOG = ("# Changelog\n\n## [Unreleased]\n\n### Added\n\n- neu\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n\n"
       "## [0.1.0] — 2026-10-01\n\n### Fixes\n\n- **ganz alt.** y\n")
ZEILE = ("- **`rechner`: add zieht ab (HM-7, abc1234).** Behoben von Frank lokal (werkbank.py frank); "
         "Nachweis `tests/test_hm7_add.py`.")
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — x\n- **Status**: an Frank übergeben\n- **Stand**: 2026-11-01 — alt\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n\n### HM-9 — y\n- **Status**: an Frank übergeben\n")


def _buch(wurzel):
    (wurzel / "plans").mkdir()
    (wurzel / "plans" / "beutebuch.md").write_text(BUCH, encoding="utf-8", newline="\n")


def test_zeile():
    assert frank.changelog_zeile(F, "abc1234") == ZEILE


def test_zeile_kommt_oben_unter_fixes():
    neu = frank.changelog_neu(LOG, ZEILE)
    assert "### Fixes\n\n" + ZEILE + "\n- **alt (HM-1, 1111111).** x\n" in neu
    assert neu.count(ZEILE) == 1
    assert neu.endswith("## [0.1.0] — 2026-10-01\n\n### Fixes\n\n- **ganz alt.** y\n")
    assert frank.changelog_neu(LOG.replace("\n", "\r\n"), ZEILE) == neu


def test_leere_fixes_vor_der_naechsten_version():
    log = "## [Unreleased]\n\n### Fixes\n\n## [0.1.0]\n"
    assert frank.changelog_neu(log, ZEILE) == "## [Unreleased]\n\n### Fixes\n\n" + ZEILE + "\n\n## [0.1.0]\n"


def test_ohne_unreleased_oder_fixes():
    with pytest.raises(frank.FrankFalsch, match="Unreleased"):
        frank.changelog_neu("# Changelog\n\n## [0.1.0]\n\n### Fixes\n", ZEILE)
    with pytest.raises(frank.FrankFalsch, match="Fixes"):
        frank.changelog_neu("## [Unreleased]\n\n### Added\n\n## [0.1.0]\n\n### Fixes\n", ZEILE)


def test_status_ueber_das_werkzeug(tmp_path):
    _buch(tmp_path)
    frank.status_setzen(tmp_path, "HM-7", "abc1234")
    text = (tmp_path / "plans" / "beutebuch.md").read_text(encoding="utf-8")
    assert "### HM-7 — x\n- **Status**: erledigt (Frank-Fix, abc1234)\n" in text
    assert "### HM-9 — y\n- **Status**: an Frank übergeben\n" in text
    assert "- **Stand**: 2026-11-01 — alt\n" not in text


def test_status_unbekannter_fund(tmp_path):
    _buch(tmp_path)
    with pytest.raises(frank.FrankFalsch, match="HM-8"):
        frank.status_setzen(tmp_path, "HM-8", "abc1234")
