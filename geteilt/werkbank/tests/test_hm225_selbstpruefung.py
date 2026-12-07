import selbstpruefung


def test_hm225_neue_imports_gleiche_stelle_code_folge():
    """Neue Knoten an derselben Stelle stehen in der Folge des Codes: x (Index 0) vor y (Index 3)."""
    ergebnis = selbstpruefung.einsetzen(
        "import a\nimport b\n",
        "import x\nimport b\nimport a\nimport y\n",
        False,
    )
    zeilen = ergebnis.strip("\n").split("\n")
    assert zeilen.index("import x") < zeilen.index("import y")
