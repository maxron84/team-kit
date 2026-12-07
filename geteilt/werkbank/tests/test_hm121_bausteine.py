"""Reproducer HM-121: Ein Hilfsmodul unter tests/ der Wurzel wird als fremd gezählt,
weil /src/ im absoluten Pfad steht (die Wurzel liegt selbst unter einem Ordner src)."""
import bausteine


def test_hilfsmodul_unter_tests_zaeht_zum_test_obwohl_src_im_pfad(tmp_path):
    """Wurzel unter tmp_path/src/projekt; hilfe.py unter tests/ der Wurzel.
    Der absolute Pfad enthält /src/, aber der Ort gehört zum Test (an sich selbst)."""
    wurzel = tmp_path / "src" / "projekt"
    (wurzel / "tests").mkdir(parents=True)
    (wurzel / "tests" / "hilfe.py").write_text(
        "def lade():\n    return {}['fehlt']\n", encoding="utf-8"
    )
    (wurzel / "tests" / "test_foo.py").write_text(
        "def test_foo():\n    import hilfe\n    hilfe.lade()\n", encoding="utf-8"
    )
    erg = bausteine.abnahme(wurzel, ["tests/test_foo.py"])
    assert erg["gescheitert"] == 1
    assert len(erg["an_sich"]) == 1 and erg["an_sich"][0].startswith("test_foo: ") and erg["an_sich"][0].endswith("'fehlt'")
