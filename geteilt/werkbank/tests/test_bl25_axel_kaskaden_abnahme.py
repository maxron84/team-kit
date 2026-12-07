"""Abnahme K30, Stufe 6 (Lücke aus K29): axel.kaskaden_abnahme erkennt den Abnahmetest einer Kaskade an seiner
Vorlage unter plans/team-kaskade-*/stufe-*/, die erste nach dem Namen; Franks Pläne, Ordner und fehlende Vorlagen
zählen nicht. Unter tmp_path."""
import axel


def _datei(wurzel, pfad):
    (wurzel / pfad).parent.mkdir(parents=True, exist_ok=True)
    (wurzel / pfad).write_text("def test_x():\n    assert True\n", encoding="utf-8")


def test_vorlage_einer_kaskade(tmp_path):
    _datei(tmp_path, "plans/team-kaskade-7-rechner/stufe-2/tests/test_alt.py")
    _datei(tmp_path, "plans/team-kaskade-3-anfang/stufe-1/tests/test_alt.py")
    erwartet = "plans/team-kaskade-3-anfang/stufe-1/tests/test_alt.py"
    assert axel.kaskaden_abnahme(tmp_path, "tests/test_alt.py") == erwartet


def test_kein_abnahmetest_einer_kaskade(tmp_path):
    _datei(tmp_path, "plans/frank/hm-7/stufe-1/tests/test_hm7_add.py")
    _datei(tmp_path, "tests/test_hm7_add.py")
    (tmp_path / "plans/team-kaskade-7-rechner/stufe-2/tests/test_ordner.py").mkdir(parents=True)
    assert axel.kaskaden_abnahme(tmp_path, "tests/test_hm7_add.py") is None
    assert axel.kaskaden_abnahme(tmp_path, "tests/test_ordner.py") is None
