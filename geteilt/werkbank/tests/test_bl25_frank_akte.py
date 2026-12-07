"""Abnahme K24, Stufe 8 (BL-25): Mit Status Fix-Plan liegt vor nimmt Frank die neueste Akte zum Fund unter lesen;
ohne Akte lehnt er ab, andere Status als an Frank übergeben und Fix-Plan liegt vor ebenso. Unter tmp_path."""
import pytest

import frank

BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — `rechner`: add zieht ab\n- **Status**: {status}\n"
        "- **Reproschritte**: `src/rechner.py` `add(2, 3)`; `tests/test_alt.py` bleibt grün.\n"
        "- **Reproducer-Test**: `tests/test_hm7_add.py`\n")


@pytest.fixture
def wurzel(tmp_path):
    for name, inhalt in {"src/rechner.py": "x = 1\n", "tests/test_alt.py": "def test_a():\n    assert True\n",
                         "plans/ermittlungsakten/AX-1.md": "# AX-1 — alt (Bezug: HM-7)\n",
                         "plans/ermittlungsakten/AX-3.md": "# AX-3 — neu (Bezug: HM-7)\n\n## Root-Cause\n",
                         "plans/ermittlungsakten/AX-2.md": "# AX-2 — fremd (Bezug: HM-70)\n",
                         "plans/ermittlungsakten/AX-4.md": "# AX-4 — Bezug: HM-7 steht nicht am Ende\n",
                         "plans/ermittlungsakten/AX-x.md": "# AX-x — (Bezug: HM-7)\n",
                         "plans/ermittlungsakten/notiz.md": "# (Bezug: HM-7)\n"}.items():
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(inhalt, encoding="utf-8")
    return tmp_path


def _fund(status):
    return frank.fund(BUCH.format(status=status), "HM-7")


def test_neueste_akte_zum_fund(wurzel):
    assert frank.akte(wurzel, "HM-7") == "plans/ermittlungsakten/AX-3.md"
    assert frank.akte(wurzel, "HM-70") == "plans/ermittlungsakten/AX-2.md"
    assert frank.akte(wurzel, "HM-9") is None


def test_fix_plan_nimmt_die_akte_unter_lesen(wurzel):
    assert frank.pruefe(_fund(frank.FIX_PLAN), wurzel) == (
        ["src/rechner.py"], ["tests/test_alt.py", "plans/ermittlungsakten/AX-3.md"])
    assert frank.pruefe(_fund(frank.OFFEN), wurzel) == (["src/rechner.py"], ["tests/test_alt.py"])


def test_fix_plan_ohne_akte_abgelehnt(wurzel):
    for p in (wurzel / "plans/ermittlungsakten").glob("AX-*.md"):
        p.unlink()
    with pytest.raises(frank.FrankFalsch, match="keine Akte"):
        frank.pruefe(_fund(frank.FIX_PLAN), wurzel)


@pytest.mark.parametrize("status", ["an Axel übergeben", "an Mensch eskaliert", "erledigt (Frank-Fix, abc1234)"])
def test_andere_status_abgelehnt(wurzel, status):
    with pytest.raises(frank.FrankFalsch, match="nicht an Frank übergeben oder Fix-Plan liegt vor"):
        frank.pruefe(_fund(status), wurzel)
