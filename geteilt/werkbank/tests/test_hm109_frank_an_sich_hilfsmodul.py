"""Reproducer HM-109: Ein Hilfsmodul unter tests/ zählt zum Test, nicht als fremd."""
import bausteine


def test_an_sich_selbst_erkent_hilfsmodul_unter_tests():
    """Eigener Code unter tests/ zählt zum Test; nur src/ und Bibliotheken sind fremd."""
    # Innerste Stelle in einer Hilfsdatei unter tests/ → zählt als "an sich selbst".
    text_tests = (
        "tests/test_foo.py:10: in test_foo\n"
        "    lade()\n"
        "tests/hilfe.py:7: in lade\n"
        "    return d[\"fehlt\"]\n"
        "E   KeyError: 'fehlt'\n"
    )
    ziele = ["tests/test_foo.py"]
    assert bausteine.an_sich_selbst(text_tests, "KeyError: 'fehlt'", ziele) is True

    # Innerste Stelle in src/ → zählt als fremd, nicht "an sich selbst".
    text_src = (
        "tests/test_foo.py:10: in test_foo\n"
        "    lade()\n"
        "src/bausteine.py:42: in lade\n"
        "    raise KeyError(\"fehlt\")\n"
        "E   KeyError: 'fehlt'\n"
    )
    assert bausteine.an_sich_selbst(text_src, "KeyError: 'fehlt'", ziele) is False
