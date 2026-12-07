import selbstpruefung


def test_hm226_doppelter_name_nur_letzter_gilt():
    """Zeigt der Code einen Namen mehrmals, gilt der letzte: nur der letzte foo wird eingefügt."""
    ergebnis = selbstpruefung.einsetzen(
        "def bar():\n    pass\n",
        "def foo():\n    return 1\n\ndef foo():\n    return 2\n",
        False,
    )
    assert "def foo():\n    return 2" in ergebnis
    assert "def foo():\n    return 1" not in ergebnis
