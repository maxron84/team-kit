import planer


def test_anfrage_schnitt_uebergibt_auftragstext_an_uebersicht(tmp_path, monkeypatch):
    """anfrage_schnitt übergibt den Auftragstext an uebersicht: uebersicht(wurzel, a['text'])."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "modul.py").write_text('"""Modul."""\n\ndef foo():\n    pass\n', encoding="utf-8")

    auftrag = "Der Auftragstext für die gestaffelte Ansicht"
    a = {"text": auftrag, "dateien": []}

    aufrufe = []

    def spy_uebersicht(wurzel, *args):
        aufrufe.append((wurzel, args))
        return "Übersicht\n"

    monkeypatch.setattr(planer, "uebersicht", spy_uebersicht)
    monkeypatch.setattr(planer, "_passt", lambda text, was: text)

    planer.anfrage_schnitt(a, tmp_path)

    assert aufrufe == [(tmp_path, (auftrag,))]
