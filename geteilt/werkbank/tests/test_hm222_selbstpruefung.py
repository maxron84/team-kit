from selbstpruefung import einsetzen


def test_neuer_name_vor_nachfolger_vor_startblock():
    datei = '"""Doc"""\nimport os\n\ndef alpha():\n    pass\n\nif __name__ == "__main__":\n    alpha()\n\ndef alpha():\n    pass\n'
    code = 'def gamma():\n    pass\n\ndef alpha():\n    pass\n'
    ergebnis = einsetzen(datei, code, False)
    assert "import os\n\ndef gamma():\n    pass\n\n\ndef alpha():" in ergebnis
