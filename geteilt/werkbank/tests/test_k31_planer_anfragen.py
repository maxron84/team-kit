"""Abnahme K31, Stufe 16: Die Anfragen nach Schnitt, Vorlage und Fokus tragen ihren Auftragstext, den Auftrag, den
Schnitt, die früheren Stufen und die Dateien; eine Anfrage, die nicht ins Fenster des 72K passt, ist PlanFalsch."""
import pytest

import bauauftrag
import planer

S = chr(0x2014)
A = {"text": "AUFTRAG-TEXT", "dateien": ["src/a.py"]}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/neu.py", "neu": True, "funktionen": [], "inhalt": "neu."},
           {"nr": 2, "titel": "Zwei", "datei": "src/b.py", "neu": False, "funktionen": ["y"], "inhalt": "y."}]


def _wurzel(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text('"""Modul a."""\ndef f():\n    pass\n', encoding="utf-8")
    (tmp_path / "src" / "b.py").write_text("y = 2\n", encoding="utf-8")
    return tmp_path


def test_texte():
    assert "## Stufe <n> " + S + " <Titel>" in planer.SCHNITT and "Höchstens 12 Stufen" in planer.SCHNITT
    assert "**Umsetzung:**" in planer.VORLAGE and "`" * 3 + "python" in planer.VORLAGE
    assert "etwa " + chr(92) + "u201e" in planer.VORLAGE
    assert "`" * 3 + "fokus" in planer.FOKUS and "naht:" in planer.FOKUS


def test_anfrage_schnitt(tmp_path):
    text = planer.anfrage_schnitt(A, _wurzel(tmp_path))
    assert text.startswith(planer.SCHNITT) and "=== AUFTRAG ===\nAUFTRAG-TEXT" in text
    assert "src/a.py: Modul a.\n  def f()" in text and "--- src/a.py ---" in text and "--- src/b.py ---" not in text


def test_anfrage_vorlage(tmp_path):
    wurzel = _wurzel(tmp_path)
    text = planer.anfrage_vorlage(A, wurzel, SCHNITT, ["TEXT-EINS"], SCHNITT[1])
    assert text.startswith(planer.VORLAGE)
    assert "=== DIESE STUFE ===\n## Stufe 2 " + S + " Zwei\naendern: src/b.py\nfunktion: y\ninhalt: y.\n" in text
    assert "=== FRÜHERE STUFEN ===\n## Stufe 1 " + S + " Eins\n\nTEXT-EINS\n" in text
    assert "--- src/a.py ---" in text and "--- src/b.py ---" in text
    erste = planer.anfrage_vorlage(A, wurzel, SCHNITT, [], SCHNITT[0])
    assert "=== FRÜHERE STUFEN ===\nkeine\n" in erste and "--- src/b.py ---" not in erste


def test_anfrage_fokus():
    text = planer.anfrage_fokus(A, SCHNITT, ["TEXT-EINS", "TEXT-ZWEI"])
    assert text.startswith(planer.FOKUS) and "=== STUFEN ===\n## Stufe 1 " + S + " Eins\n\nTEXT-EINS\n" in text
    assert "## Stufe 2 " + S + " Zwei\n\nTEXT-ZWEI\n" in text


def test_zu_gross():
    with pytest.raises(planer.PlanFalsch) as e:
        planer.anfrage_fokus(dict(A, text="x" * 200000), SCHNITT, [])
    assert "Anfrage Fokus zu groß" in str(e.value) and str(bauauftrag.GRENZE[planer.MODELL]) in str(e.value)
