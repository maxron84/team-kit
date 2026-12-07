import selbstpruefung


def test_neuer_name_vor_startblock_zwei_leerzeilen():
    text = '"""Doc."""\nimport os\n\ndef alpha():\n    pass\n\nif __name__ == "__main__":\n    pass\n'
    code = "def beta():\n    pass\n"
    ergebnis = selbstpruefung.einsetzen(text, code, False)
    assert "    pass\n\n\ndef beta():" in ergebnis
