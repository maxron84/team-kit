"""Abnahme K26, Stufe 1: akte_namen liest die Funktionen aus dem Abschnitt Schrittweiser Fix-Plan einer Akte, nur Namen
oberster Ebene der übergebenen Dateien, jeden einmal, in seiner Folge; plan_text schreibt sie mit wurzel als Zeilen
funktion nach denen aus dem Ort. Ohne wurzel wie bisher. Unter tmp_path."""
import frank

CODE = "import os\n\nGRENZE = 3\n\n\ndef ermittle():\n    pass\n\n\ndef _teile():\n    pass\n\n\nclass Fall:\n    pass\n"
AKTE = ("# AX-5 — Titel (Bezug: HM-7)\n\n## Root-Cause\n\nIn `ermittle` und `Fall` liegt es.\n\n"
        "## Schrittweiser Fix-Plan\n\n1. In `src/axel.py`, Funktion `ermittle()`, die Zeile `rohtext = erg.text` "
        "einfügen; `axel._teile`, `ermittle` und `GRENZE` bleiben, `fehlt` gibt es nicht.\n"
        "```python\nablage = x\n```\n\n## Neuer Test\n\nkein neuer Test: `Fall`\n")
BUCH = ("### HM-7 — Titel\n- **Status**: Fix-Plan liegt vor\n- **Erwartung**: x.\n"
        "- **Ort des Fixes**: `src/axel.py` (`teiltexte`)\n- **Reproducer-Test**: `tests/test_hm7_x.py`\n")


def test_namen_nur_aus_dem_fix_plan_und_nur_oberster_ebene():
    assert frank.akte_namen(AKTE, {"src/axel.py": CODE}) == ["ermittle", "_teile", "GRENZE"]
    assert frank.akte_namen(AKTE.replace("\n", "\r\n"), {"src/axel.py": CODE}) == ["ermittle", "_teile", "GRENZE"]


def test_ohne_abschnitt_oder_ohne_datei_keine_namen():
    assert frank.akte_namen("# AX-1\n\n## Root-Cause\n\n`ermittle`\n", {"src/axel.py": CODE}) == []
    assert frank.akte_namen(AKTE, {}) == []
    assert frank.akte_namen(AKTE, {"src/kaputt.py": "def (:\n"}) == []


def test_plan_text_mit_wurzel_nennt_ort_dann_akte(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "axel.py").write_text(CODE, encoding="utf-8")
    (tmp_path / "plans" / "ermittlungsakten").mkdir(parents=True)
    (tmp_path / "plans" / "ermittlungsakten" / "AX-5.md").write_text(AKTE, encoding="utf-8")
    f = frank.fund(BUCH, "HM-7")
    lesen = ["plans/ermittlungsakten/AX-5.md"]
    text = frank.plan_text(f, ["src/axel.py"], lesen, tmp_path)
    zeilen = [z for z in text.splitlines() if z.startswith("funktion: ")]
    assert zeilen == ["funktion: teiltexte", "funktion: ermittle", "funktion: _teile", "funktion: GRENZE"]
    ohne = frank.plan_text(f, ["src/axel.py"], lesen)
    assert [z for z in ohne.splitlines() if z.startswith("funktion: ")] == ["funktion: teiltexte"]
    assert ohne == frank.plan_text(f, ["src/axel.py"], lesen, None)
