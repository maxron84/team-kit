import selbstpruefung


def test_neue_knoten_gleiche_stelle_folge_des_codes():
    """Neue Knoten an derselben Stelle stehen in der Folge des Codes."""
    datei = 'if __name__ == "__main__":\n    pass\n'
    code = 'a = 1\nimport os\n'
    ergebnis = selbstpruefung.einsetzen(datei, code, False)
    assert ergebnis.index("a = 1") < ergebnis.index("import os")
