"""Abnahme K32, Stufe 12: anfrage_runde beginnt mit RUNDE und trägt Auftrag, Schnitt, diese Stufe, die früheren
Texte, ihren Text, ihren Test, die rote Ausgabe und die Dateien; passt sie nicht ins Fenster, PlanFalsch."""
import pytest

import bauauftrag
import planer

A = {"text": "AUFTRAG-TEXT\n", "dateien": []}
SCHNITT = [{"nr": 1, "titel": "Eins", "datei": "src/eins.py", "neu": True, "funktionen": [], "inhalt": "f."},
           {"nr": 2, "titel": "Zwei", "datei": "src/a.py", "neu": False, "funktionen": ["g"], "inhalt": "g."}]


def test_anfrage_runde(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("def g():\n    return 0\n", encoding="utf-8")
    text = planer.anfrage_runde(A, tmp_path, SCHNITT, ["TEXT-EINS", "TEXT-ZWEI"], SCHNITT[1],
                                "def test_g():\n    assert False\n", "E   assert False\n1 failed")
    assert text.startswith(planer.RUNDE)
    for teil in ("=== AUFTRAG ===\nAUFTRAG-TEXT", "=== DIESE STUFE ===\n## Stufe 2", "TEXT-EINS",
                 "=== TEXT DIESER STUFE ===\nTEXT-ZWEI", "=== TEST ===\n```python\ndef test_g():",
                 "=== ROT ===\n```text\nE   assert False", "--- src/a.py ---"):
        assert teil in text, teil
    assert text.index("TEXT-EINS") < text.index("=== TEXT DIESER STUFE ===") < text.index("=== DATEIEN ===")


def test_zu_gross(tmp_path, monkeypatch):
    monkeypatch.setattr(bauauftrag, "passt", lambda text, modell=None: False)
    with pytest.raises(planer.PlanFalsch, match="Runde Stufe 1 zu gro"):
        planer.anfrage_runde(A, tmp_path, SCHNITT, ["T1", "T2"], SCHNITT[0], "t", "rot")
