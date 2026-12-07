"""Abnahme K33, Stufe 3 (Entscheid des Owners): zaun_namen liest aus dem Text einer Stufe die Namen oberster Ebene im ersten
Codezaun python, in ihrer Folge, jeden einmal; import und Docstring bringen keinen; ohne Zaun python oder mit Code, der
kein Python ist, leer. Reine Textprüfung."""
import planer

Z = "`" * 3
CODE = ('"""Doc."""\nimport os\nfrom pathlib import Path\n\n\nX = 1\nY: int = 2\nP = Q = 3\n\n\n@staticmethod\n'
        "def a():\n    return X\n\n\nclass B:\n    pass\n\n\ndef a():\n    return 2\n")
STUFE_8 = ("import interview\n\n\ndef _parser():\n    return 1\n\n\ndef _interview():\n    return 2\n\n\n"
           "def main(argv=None):\n    return 3\n")


def test_namen_in_ihrer_folge_jeder_einmal():
    assert planer.zaun_namen(f"**Umsetzung:** so.\n\n{Z}python\n{CODE}{Z}\n") == ["X", "Y", "P", "Q", "a", "B"]


def test_import_und_mehrere_funktionen():
    text = f"**Umsetzung:** Verb.\n\n{Z}python\n{STUFE_8}{Z}\n"
    assert planer.zaun_namen(text) == ["_parser", "_interview", "main"]


def test_eingerueckt_und_crlf():
    code = "".join(("    " + z if z else z) + "\n" for z in STUFE_8.split("\n")[:-1])
    text = f"**Umsetzung:** so.\n\n{Z}python\n{code}{Z}\n".replace("\n", "\r\n")
    assert planer.zaun_namen(text) == ["_parser", "_interview", "main"]


def test_leer():
    assert planer.zaun_namen("**Umsetzung:** nichts.") == []
    assert planer.zaun_namen(f"{Z}text\ndef a():\n    pass\n{Z}\n") == []
    assert planer.zaun_namen(f"{Z}python\ndef a(:\n{Z}\n") == []
    assert planer.zaun_namen(f'{Z}python\n"""Nur Doc."""\nimport os\n{Z}\n') == []


def test_der_erste_zaun_python():
    text = f"{Z}text\nX = 1\n{Z}\n\n{Z}python\ndef b():\n    pass\n{Z}\n\n{Z}python\ndef c():\n    pass\n{Z}\n"
    assert planer.zaun_namen(text) == ["b"]
