import pytest

import frank


def test_annotierte_zuweisung_zählt_als_obener_name(tmp_path):
    """HM-140: Ein oberer Wert via annotierter Zuweisung (AnnAssign) muss in plan_text als funktion: erscheinen."""
    wurzel = tmp_path / "repo"
    src = wurzel / "src"
    src.mkdir(parents=True)
    (src / "modul.py").write_text("MAX_WIEDERHOLUNGEN: int = 5\n", encoding="utf-8")

    akten = wurzel / "plans" / "ermittlungsakten"
    akten.mkdir(parents=True)
    (akten / "AX-1.md").write_text(
        "# AX-1 — Test (Bezug: HM-140)\n\n"
        "## Schrittweiser Fix-Plan\n\n"
        "1. `MAX_WIEDERHOLUNGEN` korrigieren\n\n",
        encoding="utf-8", newline="\n",
    )

    f = {
        "hm": "HM-140",
        "titel": "Test",
        "status": "an Frank übergeben",
        "block": "Test",
        "dateien": ["src/modul.py"],
        "reproducer": "tests/test_hm140_axel.py",
    }

    text = frank.plan_text(f, ["src/modul.py"], ["plans/ermittlungsakten/AX-1.md"], wurzel)
    assert "funktion: MAX_WIEDERHOLUNGEN" in text
