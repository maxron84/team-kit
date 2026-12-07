import selbstpruefung


def test_hm214_tupel_zuweisung_ersetzt_jeden_namen():
    datei = "def a():\n    return 1\n\ndef b():\n    return 2\n"
    code = "a = b = 42\n"
    ergebnis = selbstpruefung.einsetzen(datei, code, False)
    assert "def a()" not in ergebnis and "def b()" not in ergebnis
