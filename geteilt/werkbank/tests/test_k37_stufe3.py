import planer


def test_datei_src_nennt_src():
    assert planer._genannte_ordner("Lege `src/name.py` an.") == {"src"}


def test_datei_in_unterordner():
    assert planer._genannte_ordner("Lege `src/ordner/name.py` an.") == {"src/ordner"}


def test_tief_geschachtelt():
    assert planer._genannte_ordner("Legt `src/a/b/c.py` an.") == {"src/a/b"}


def test_mehrere_dateien_gleicher_ordner():
    text = "Lege `src/foo.py` und `src/bar.py` an."
    assert planer._genannte_ordner(text) == {"src"}


def test_mehrere_ordner():
    text = "Lege `src/a.py` und `src/b/c.py` an."
    assert planer._genannte_ordner(text) == {"src", "src/b"}


def test_leerer_text():
    assert planer._genannte_ordner("") == set()


def test_pfad_ohne_backticks_wird_ignoriert():
    assert planer._genannte_ordner("Lege src/name.py an.") == set()


def test_nicht_py_datei_wird_ignoriert():
    assert planer._genannte_ordner("`src/name.txt`") == set()


def test_pfad_ausserhalb_src_wird_ignoriert():
    assert planer._genannte_ordner("`lib/name.py`") == set()


def test_ergebnis_ist_menge_ohne_schliessenden_schrägstrich():
    ergebnis = planer._genannte_ordner("`src/ordner/name.py`")
    assert isinstance(ergebnis, set)
    assert all(not o.endswith("/") for o in ergebnis)
