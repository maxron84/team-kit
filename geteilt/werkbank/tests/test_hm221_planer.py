from pathlib import Path

import planer


def test_entwurf_grund_mit_zeilenende(tmp_path):
    notizen = tmp_path / "notizen"
    a = {"plan": "plans/team-kaskade-34-name.md"}
    schnitt = [{"nr": 1, "titel": "Test", "datei": "src/test.py", "neu": True, "funktionen": [], "inhalt": "x"}]
    grund = "Zeile eins\nZeile zwei"

    pfad = planer.entwurf(notizen, a, schnitt, [], None, grund)

    assert pfad is not None
    zeilen = pfad.read_text(encoding="utf-8").split("\n")
    assert zeilen[0] == "Entwurf von werkbank.py plan: plans/team-kaskade-34-name.md"
    assert zeilen[1].startswith("Halt: ") and "Zeile eins" in zeilen[1] and "Zeile zwei" in zeilen[1]
