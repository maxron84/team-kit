"""Abnahme K15, Stufe 4 (BL-28): Ein vom Modell geschriebener Test darf nur Module importieren, die es
gibt oder die seine Stufe neu anlegt."""
import abnahmetest


def _wurzel(tmp_path):
    (tmp_path / "src" / "paket_k15").mkdir(parents=True)
    (tmp_path / "src" / "rechner_k15.py").write_text("def f():\n    return 0\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "hilfe_k15.py").write_text("X = 1\n", encoding="utf-8")
    return tmp_path


def test_falscher_name_ist_ein_fehler(tmp_path):
    test = "import bauantrag\n\n\ndef test_a():\n    assert bauantrag.f()\n"
    assert abnahmetest.importfehler(test, _wurzel(tmp_path), []) == ["Unbekanntes Modul: bauantrag"]


def test_bekannte_module(tmp_path):
    test = ("import os\nimport sys\nfrom pathlib import Path\nimport pytest\nimport rechner_k15\n"
            "from paket_k15.teil import x\nimport hilfe_k15\nfrom . import nachbar\n\n\n"
            "def test_a():\n    assert rechner_k15.f() == 0\n")
    assert abnahmetest.importfehler(test, _wurzel(tmp_path), []) == []


def test_modul_aus_neu(tmp_path):
    w = _wurzel(tmp_path)
    test = "import modul_neu_k15\n\n\ndef test_a():\n    assert modul_neu_k15.f()\n"
    assert abnahmetest.importfehler(test, w, ["src/modul_neu_k15.py"]) == []
    assert abnahmetest.importfehler(test, w, ("src/anderes_k15.py",)) == ["Unbekanntes Modul: modul_neu_k15"]


def test_reihenfolge_einmal_und_punkte(tmp_path):
    test = ("import gibtsnicht_k15_a\nimport gibtsnicht_k15_b.unter\nfrom gibtsnicht_k15_a import y\n\n\n"
            "def test_a():\n    import gibtsnicht_k15_c\n    assert y\n")
    assert abnahmetest.importfehler(test, _wurzel(tmp_path), []) == [
        "Unbekanntes Modul: gibtsnicht_k15_a", "Unbekanntes Modul: gibtsnicht_k15_b",
        "Unbekanntes Modul: gibtsnicht_k15_c"]


def test_syntaxfehler_prueft_testfehler(tmp_path):
    assert abnahmetest.importfehler("def (:\n", _wurzel(tmp_path), []) == []
