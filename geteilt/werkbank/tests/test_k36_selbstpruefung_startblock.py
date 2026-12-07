"""Abnahme K36, Stufe 1: selbstpruefung._startblock nennt die erste Zeile ab 0 des ersten Knotens oberster Ebene
if __name__ == "__main__": (auch mit den Seiten getauscht); ohne ihn None."""
import ast

import selbstpruefung


def _start(text):
    return selbstpruefung._startblock(ast.parse(text))


def test_startblock_am_ende():
    text = 'import sys\n\n\ndef main():\n    return 0\n\n\nif __name__ == "__main__":\n    sys.exit(main())\n'
    assert _start(text) == 7


def test_seiten_getauscht_und_einfache_anfuehrung():
    assert _start("x = 1\nif '__main__' == __name__:\n    pass\n") == 1
    assert _start("if __name__ == '__main__':\n    pass\n") == 0


def test_der_erste_von_zweien():
    assert _start('x = 1\nif __name__ == "__main__":\n    pass\nif __name__ == "__main__":\n    pass\n') == 1


def test_ohne_startblock():
    assert _start("def main():\n    return 0\n") is None
    assert _start("") is None


def test_andere_bedingungen_zaehlen_nicht():
    for text in ('if __name__ != "__main__":\n    pass\n', 'if __name__ == "werkbank":\n    pass\n',
                 'if x == "__main__":\n    pass\n', 'if __name__ == "__main__" and x:\n    pass\n',
                 'if __name__ == "__main__" == x:\n    pass\n'):
        assert _start(text) is None, text


def test_nur_oberste_ebene():
    assert _start('def f():\n    if __name__ == "__main__":\n        pass\n') is None
