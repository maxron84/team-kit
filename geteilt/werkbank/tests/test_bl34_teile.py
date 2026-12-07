"""Abnahme K25, Stufe 3 (BL-34): teile.gruppen zerlegt in höchstens TEILE zusammenhängende Gruppen; teile.ausserhalb
erkennt eine Änderung außerhalb der genannten Funktionen (import-Zeilen und Leerzeilen zählen nicht). Gegenprobe: ein
anderes TEILE verschiebt die Zahl der Gruppen mit."""
import teile

ALT = "import os\n\nX = 1\n\n\ndef f():\n    return 1\n\n\ndef g():\n    return 2\n"


def test_gruppen_hoechstens_vier_in_folge():
    assert teile.TEILE == 4
    assert teile.gruppen([1, 2, 3, 4, 5, 6]) == [[1, 2], [3, 4], [5], [6]]
    assert teile.gruppen(["a", "b"]) == [["a"], ["b"]]
    assert teile.gruppen([]) == []


def test_gegenprobe_anderes_teile(monkeypatch):
    for zahl, erwartet in ((2, [[1, 2, 3], [4, 5]]), (5, [[1], [2], [3], [4], [5]])):
        monkeypatch.setattr(teile, "TEILE", zahl)
        assert teile.gruppen([1, 2, 3, 4, 5]) == erwartet
    assert teile.gruppen([1, 2, 3], hoechstens=1) == [[1, 2, 3]]


def test_nur_genannte_funktion_und_import_geaendert():
    neu = ALT.replace("return 1", "return 10").replace("import os\n", "import os\nimport sys\n")
    assert teile.ausserhalb(ALT, neu, ["f"]) is False
    assert teile.ausserhalb(ALT, neu + "\n\ndef h():\n    return 3\n", ["f"]) is True
    assert teile.ausserhalb(ALT, ALT.replace("return 2", "return 20"), ["f"]) is True
    assert teile.ausserhalb(ALT, ALT.replace("X = 1", "X = 2"), ["f", "X"]) is False


def test_zeilenenden_und_kaputtes_python():
    assert teile.ausserhalb(ALT, ALT.replace("\n", "\r\n"), []) is False
    assert teile.ausserhalb(ALT, "def f(:\n", ["f"]) is False
