"""HM-85: Module aus messstand/ und Pakete unter tests/ sind der Importprüfung bekannt.

Im Kit (Skizze H, Welle S5a/S5d) ist messstand/ weiterer Code aus TEAM_WEITERER_CODE, wie in `Feld H`, wenn es die
Werkbank des Kits faehrt; in `Feld H` stand er fest in der Prüfung."""
import abnahmetest


def _wurzel(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "messstand").mkdir()
    (tmp_path / "messstand" / "messen_hm85.py").write_text("X = 1\n", encoding="utf-8")
    (tmp_path / "messstand" / "paket_hm85").mkdir()
    (tmp_path / "tests" / "helpers_hm85").mkdir(parents=True)
    return tmp_path


def test_messstand_modul_und_paket(tmp_path, monkeypatch):
    monkeypatch.setenv("TEAM_WEITERER_CODE", "messstand")
    test = ("import sys\nsys.path.insert(0, 'messstand')\nimport messen_hm85\nimport paket_hm85\n\n\n"
            "def test_a():\n    assert messen_hm85.X\n")
    assert abnahmetest.importfehler(test, _wurzel(tmp_path), []) == []


def test_tests_paket(tmp_path):
    test = "from helpers_hm85 import x\n\n\ndef test_a():\n    assert x\n"
    assert abnahmetest.importfehler(test, _wurzel(tmp_path), []) == []


def test_unbekannt_bleibt_fehler(tmp_path):
    test = "import gibtsnicht_hm85\n"
    assert abnahmetest.importfehler(test, _wurzel(tmp_path), []) == ["Unbekanntes Modul: gibtsnicht_hm85"]
