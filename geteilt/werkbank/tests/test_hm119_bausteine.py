"""Reproducer HM-119: Absoluter Ort (nach monkeypatch.chdir) unter tests/ zählt zum Test."""
import bausteine


def test_an_sich_selbst_absoluter_ort_hilfsmodul_unter_tests_zaeHLT_zum_test():
    """Liegt die innerste Stelle im Ordner tests/ der Wurzel und ist keine Datei test_*.py, zählt sie zum Test."""
    text_abs = (
        "/home/user/projekt/tests/test_foo.py:10: in test_foo\n"
        "    lade()\n"
        "/home/user/projekt/tests/hilfe.py:7: in lade\n"
        "    return d[\"fehlt\"]\n"
        "E   KeyError: 'fehlt'\n"
    )
    ziele = ["tests/test_foo.py"]
    assert bausteine.an_sich_selbst(text_abs, "KeyError: 'fehlt'", ziele) is True


def test_an_sich_selbst_absoluter_ort_src_bleibt_fremd_bibliothek_zaehlt_zum_test():
    """Ein absoluter Ort im Ordner src/ der Wurzel bleibt fremd. Eine Bibliothek, die der Test selbst aufruft, zählt
    zum Test (K30, Entscheid des Owners Nr. 4): Die innerste Stelle im Projekt ist dann die Testdatei."""
    ziele = ["tests/test_foo.py"]

    text_src = (
        "/home/user/projekt/tests/test_foo.py:10: in test_foo\n"
        "    lade()\n"
        "/home/user/projekt/src/bausteine.py:42: in lade\n"
        "    raise KeyError(\"fehlt\")\n"
        "E   KeyError: 'fehlt'\n"
    )
    assert bausteine.an_sich_selbst(text_src, "KeyError: 'fehlt'", ziele) is False

    text_lib = (
        "/home/user/projekt/tests/test_foo.py:10: in test_foo\n"
        "    lade()\n"
        "/usr/lib/python3.11/json/decoder.py:339: in decode\n"
        "    raise KeyError(\"fehlt\")\n"
        "E   KeyError: 'fehlt'\n"
    )
    assert bausteine.an_sich_selbst(text_lib, "KeyError: 'fehlt'", ziele) is True
