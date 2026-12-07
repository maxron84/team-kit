"""Abnahme K25, Stufe 11 (BL-34): frank.ort_namen nimmt die Funktionen aus der Zeile Ort des Fixes (Wörter in
Backticks ohne Pfad und Endung, bei modul.name der Name, ohne Klammer, jeder einmal); plan_text schreibt je Name eine
Zeile funktion in den Zaun, die bauauftrag.lies wieder liest. Ohne Namen wie bisher. Unter tmp_path."""
import bauauftrag
import frank

ORT = ("- **Ort des Fixes**: `src/bausteine.py` (`an_sich_selbst`, `bausteine.abnahme`, `tests/test_x.py`, "
       "`sweep.py`, `a(b)`, `an_sich_selbst`); Muster: `tests/test_y.py`\n")
BLOCK = "- **Status**: an Frank übergeben\n" + ORT + "- **Reproducer-Test**: `tests/test_hm9_x.py`"
F = {"hm": "HM-9", "titel": "t", "block": BLOCK, "reproducer": "tests/test_hm9_x.py"}


def test_namen_aus_dem_ort():
    assert frank.ort_namen(BLOCK) == ["an_sich_selbst", "abnahme", "a"]


def test_ohne_ort_oder_nur_dateien():
    assert frank.ort_namen("- **Ort des Fixes**: `src/a.py`, `src/b.py`\n") == []
    assert frank.ort_namen("- **Status**: offen\n- **Erwartung**: `f` gilt.\n") == []


def test_plan_text_mit_funktion_zeilen(tmp_path):
    text = frank.plan_text(F, ["src/bausteine.py"], [])
    assert text.endswith("```bauauftrag\naendern: src/bausteine.py\nfunktion: an_sich_selbst\nfunktion: abnahme\n"
                         "funktion: a\nabnahme: tests/test_hm9_x.py\n```\n")
    (tmp_path / "plans" / "frank").mkdir(parents=True)
    (tmp_path / "plans" / "frank" / "hm-9.md").write_text(text, encoding="utf-8")
    assert bauauftrag.lies(tmp_path, "plans/frank/hm-9.md", 1).funktionen == ["an_sich_selbst", "abnahme", "a"]


def test_plan_text_ohne_namen_wie_bisher():
    f = dict(F, block="- **Ort des Fixes**: `src/a.py`")
    assert frank.plan_text(f, ["src/a.py"], []).endswith("```bauauftrag\naendern: src/a.py\nabnahme: "
                                                         "tests/test_hm9_x.py\n```\n")
