import bausteine


def test_an_sich_relativer_ort(tmp_path):
    """HM-138: an_sich nennt die erste Zeile der Meldung unverändert (relativer Ort)."""
    wurzel = tmp_path / "src" / "projekt"
    (wurzel / "tests").mkdir(parents=True)
    (wurzel / "tests" / "hilfe.py").write_text(
        "def lade():\n    return {}['fehlt']\n", encoding="utf-8"
    )
    (wurzel / "tests" / "test_foo.py").write_text(
        "def test_foo():\n    import hilfe\n    hilfe.lade()\n", encoding="utf-8"
    )
    erg = bausteine.abnahme(wurzel, ["tests/test_foo.py"])
    assert erg["an_sich"] == ["test_foo: KeyError: 'fehlt'"]


def test_an_sich_absoluter_ort(tmp_path):
    """HM-138: an_sich nennt die erste Zeile der Meldung unverändert (absoluter Ort nach Ordnerwechsel)."""
    wurzel = tmp_path / "src" / "projekt"
    (wurzel / "tests").mkdir(parents=True)
    (wurzel / "tests" / "hilfe.py").write_text(
        "def lade():\n    return {}['fehlt']\n", encoding="utf-8"
    )
    (wurzel / "tests" / "test_foo.py").write_text(
        f"import os\n\n"
        f"def test_foo():\n"
        f"    os.chdir({str(tmp_path)!r})\n"
        f"    import hilfe\n"
        f"    hilfe.lade()\n", encoding="utf-8"
    )
    erg = bausteine.abnahme(wurzel, ["tests/test_foo.py"])
    assert erg["an_sich"] == ["test_foo: KeyError: 'fehlt'"]
