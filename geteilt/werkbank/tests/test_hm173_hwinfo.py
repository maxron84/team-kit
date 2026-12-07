import hwinfo


def test_hm173_zwei_zeilen_mit_mehr_feldern(tmp_path):
    pfad = tmp_path / "protokoll.csv"
    inhalt = (
        'Date,Time,"CPU Package [°C]",\n'
        "8.11.2026,14:26:1.477,40.0,7.5,\n"
        "8.11.2026,14:26:3.467,41.0,7.5,\n"
    )
    pfad.write_bytes(inhalt.encode("cp1252"))

    kopf, zeilen = hwinfo.lies(str(pfad), 0)
    assert len(zeilen) == 2

    ergebnis = hwinfo.pruefen(kopf, zeilen)
    assert dict(ergebnis["temperaturen"])["Prozessor"] == 41.0


def test_hm173_weniger_felder_zahlen_nicht(tmp_path):
    pfad = tmp_path / "protokoll.csv"
    inhalt = (
        'Date,Time,"CPU Package [°C]",\n'
        "9.11.2026,14:27:0.000,39.0\n"
    )
    pfad.write_bytes(inhalt.encode("cp1252"))

    kopf, zeilen = hwinfo.lies(str(pfad), 0)
    assert len(zeilen) == 0


def test_hm173_kopf_am_ende_zahlt_nicht(tmp_path):
    pfad = tmp_path / "protokoll.csv"
    inhalt = (
        'Date,Time,"CPU Package [°C]",\n'
        "8.11.2026,14:26:1.477,40.0,7.5,\n"
        'Date,Time,"CPU Package [°C]",\n'
    )
    pfad.write_bytes(inhalt.encode("cp1252"))

    kopf, zeilen = hwinfo.lies(str(pfad), 0)
    assert len(zeilen) == 1


def test_hm173_gruppenzeile_am_ende_zahlt_nicht(tmp_path):
    pfad = tmp_path / "protokoll.csv"
    inhalt = (
        'Date,Time,"CPU Package [°C]",\n'
        "8.11.2026,14:26:1.477,40.0,7.5,\n"
        "CPU Package,CPU Package,,\n"
    )
    pfad.write_bytes(inhalt.encode("cp1252"))

    kopf, zeilen = hwinfo.lies(str(pfad), 0)
    assert len(zeilen) == 1


def test_hm173_docstring_nennt_regel():
    assert "mindestens so viele" in hwinfo.lies.__doc__
