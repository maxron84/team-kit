import planer


def test_hm200_abnahme_pfad_stufenzahl():
    """Der Abnahme-Pfad je Stufe referenziert die tatsächliche Stufenanzahl (len(schnitt)),
    nicht den Auftragswert a['n']."""
    a = {
        "kopf": {"Plan": "P", "Typ": "T", "Auftrag": "A", "Vorbild": "V"},
        "rumpf": "R",
        "n": 5,
        "pfad": "/proj",
    }
    schnitt = [
        {"nr": 1, "neu": True, "datei": "src/x.py", "titel": "T1"},
        {"nr": 2, "neu": True, "datei": "src/y.py", "titel": "T2"},
    ]
    texte = ["tx1", "tx2"]
    fokus = ["f1"]

    ergebnis = planer.plan_text(a, schnitt, texte, fokus)

    assert "abnahme: tests/test_k2_stufe1.py" in ergebnis and "abnahme: tests/test_k2_stufe2.py" in ergebnis
