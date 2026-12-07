"""Abnahme K31, Stufe 13: uebersicht nennt je Modul unter src/ Pfad und erste Zeile des Docstrings, darunter def mit
Argumenten, class und Werte; ein Modul, das kein Python ist, steht mit (nicht lesbar) da. stuecke zeigt jede Datei
ganz im Codezaun nach einer Zeile mit dem Pfad."""
import planer


def test_uebersicht(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "b.py").write_text('"""Modul b.\n\nMehr."""\nX = 1\n\n\nclass K:\n    pass\n\n\n'
                                          "def f(a, b=2, *rest):\n    pass\n", encoding="utf-8")
    (tmp_path / "src" / "a.py").write_text("def (\n", encoding="utf-8")
    assert planer.uebersicht(tmp_path) == ("src/a.py (nicht lesbar)\nsrc/b.py: Modul b.\n  X\n  class K\n"
                                           "  def f(a, b=2, *rest)\n")


def test_stuecke(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "notiz.md").write_text("# T\n", encoding="utf-8")
    z = "`" * 3
    assert planer.stuecke(tmp_path, ["src/a.py", "notiz.md"]) == (
        f"--- src/a.py ---\n{z}python\nx = 1\n{z}\n\n--- notiz.md ---\n{z}markdown\n# T\n{z}\n")
    assert planer.stuecke(tmp_path, []) == ""
