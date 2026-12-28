"""Abnahme K13, Stufe 4 (BL-19): der Auftrag an das lokale Modell für einen Abnahmetest — wörtliche
Regeln, die Aufgabe der Stufe, die Dateien vor dem Bau und der Name der Testdatei."""
from pathlib import Path

import abnahmetest
import bauauftrag

WURZEL = Path(__file__).resolve().parent.parent
AUFTRAG = """Du schreibst den Abnahmetest für einen Bauschritt in einem Python-Projekt. Unten stehen die Aufgabe, die Dateien, wie sie vor dem Bau sind, und der Name der Testdatei. Der Test soll jetzt fehlschlagen und grün werden, sobald die Aufgabe erfüllt ist.

Regeln:
- Antworte nur mit dem Inhalt der Testdatei, ohne Text davor oder danach.
- pytest: Jede Testfunktion heißt test_… und prüft mit assert oder pytest.raises.
- Prüfe, was die Aufgabe zusagt: Namen, Werte, Texte und Fehlerfälle, die dort stehen. Erfinde nichts dazu.
- Kein skip, kein xfail. Dateien schreibst du nur unter tmp_path.
- Die Module unter src/ werden direkt importiert, etwa import rechner für src/rechner.py. Eine Fixture, die der Test braucht, schreibt er selbst; aus einer conftest.py nimmt er nur, was unter DATEIEN steht."""


def _auftrag(**zaun):
    return bauauftrag.Bauauftrag(plan="plans/team-kaskade-9-probe.md", stufe=1, titel="T",
                                 aufgabe="## Stufe 1 — T\n\nText.", **zaun)


def test_regeln_woertlich():
    assert abnahmetest.AUFTRAG_TEST == AUFTRAG


def test_anfrage(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "src" / "b.py").write_bytes(b"y = 2\r\n")
    (tmp_path / "tests" / "conftest.py").write_text("import pytest\n", encoding="utf-8")
    auftrag = _auftrag(aendern=["src/a.py"], neu=["src/n.py"], lesen=["src/b.py", "src/fehlt.py"])
    assert abnahmetest.anfrage_test(tmp_path, auftrag, "tests/test_a.py") == (
        AUFTRAG + "\n\n=== AUFGABE ===\n## Stufe 1 — T\n\nText.\n\n=== DATEIEN ===\n"
        "--- src/b.py ---\n```python\ny = 2\n```\n\n"
        "--- src/a.py ---\n```python\nx = 1\n```\n\n"
        "--- tests/conftest.py ---\n```python\nimport pytest\n```\n\n"
        "=== TESTDATEI ===\ntests/test_a.py\n")


def test_conftest_nur_einmal_und_ohne_dateien(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "conftest.py").write_text("import pytest\n", encoding="utf-8")
    text = abnahmetest.anfrage_test(tmp_path, _auftrag(lesen=["tests/conftest.py"]), "tests/test_a.py")
    assert text.count("--- tests/conftest.py ---") == 1
    leer = abnahmetest.anfrage_test(tmp_path / "leer", _auftrag(), "tests/test_a.py")
    assert leer.endswith("Text.\n\n=== DATEIEN ===\n=== TESTDATEI ===\ntests/test_a.py\n")
