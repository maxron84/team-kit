import planer


def test_hm228_flache_uebersicht_unterordner_im_schnitt(tmp_path):
    """Die flache Übersicht zeigt src/sub/bar.py; schnitt_lesen muss den Pfad akzeptieren."""
    wurzel = tmp_path
    (wurzel / "src").mkdir()
    (wurzel / "src" / "sub").mkdir()
    (wurzel / "src" / "foo.py").write_text('"""Modul foo."""\n', encoding="utf-8")
    (wurzel / "src" / "sub" / "bar.py").write_text(
        '"""Modul bar."""\ndef ba():\n    """Ba."""\n', encoding="utf-8"
    )

    assert "src/sub/bar.py" in planer.uebersicht(wurzel)

    stufen = planer.schnitt_lesen(
        "## Stufe 1 \u2014 Test\naendern: src/sub/bar.py\nfunktion: ba\ninhalt: X",
        wurzel,
    )
    assert stufen[0]["datei"] == "src/sub/bar.py"
