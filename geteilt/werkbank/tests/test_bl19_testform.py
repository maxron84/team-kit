"""Abnahme K13, Stufe 3 (BL-19): abnahmetest prüft die Form eines Abnahmetests — mindestens ein Test,
jeder mit Zusicherung, kein skip, kein xfail ohne strict, keine Denkmarke — und holt den Test aus
einer Antwort im Codezaun."""
import abnahmetest

GUT = '''import pytest

import modul


def test_eins():
    assert modul.f() == 1


def test_fehler():
    with pytest.raises(ValueError):
        modul.f(-1)


class TestZwei:
    def test_drei(self):
        assert modul.g()


@pytest.mark.xfail(strict=True)
def test_vier():
    assert modul.h()
'''


def test_gueltiger_test():
    assert abnahmetest.testfehler(GUT) == []


def test_syntax_und_kein_test():
    assert abnahmetest.testfehler("def test_a(:\n    assert 1\n") == ["Syntax"]
    assert abnahmetest.testfehler("import modul\n\n\ndef hilfe():\n    assert modul.f()\n") == ["Kein Test"]


def test_denkmarke():
    # Die Marken aus Teilen, damit diese Datei selbst keine trägt.
    auf, zu = "<" + "think>", "</" + "THINK>"
    assert abnahmetest.testfehler(auf + "erst denken" + zu + "\n" + GUT) == ["Denkmarke", "Syntax"]
    assert abnahmetest.testfehler(GUT + "# " + zu + "\n") == ["Denkmarke"]


def test_ohne_zusicherung():
    text = ("def test_a():\n    x = 1\n\n\ndef test_b():\n    assert True\n\n\n"
            "class TestC:\n    def test_d(self):\n        pass\n")
    assert abnahmetest.testfehler(text) == ["Ohne Zusicherung: test_a", "Ohne Zusicherung: test_d"]


def test_xfail_und_skip():
    roh = "import pytest\n\n\n@pytest.mark.xfail\ndef test_a():\n    assert False\n"
    assert abnahmetest.testfehler(roh) == ["xfail ohne strict"]
    assert abnahmetest.testfehler(roh.replace("xfail", "xfail(strict=False)")) == ["xfail ohne strict"]
    skip = ("import pytest\n\n\n@pytest.mark.skipif(True, reason='x')\ndef test_a():\n"
            "    pytest.skip('y')\n    assert True\n")
    assert abnahmetest.testfehler(skip) == ["skip"]
    beides = roh.replace("def test_a", "@pytest.mark.skip\ndef test_a")
    assert abnahmetest.testfehler(beides) == ["xfail ohne strict", "skip"]


def test_text_aus_der_antwort():
    assert abnahmetest.test_text("```python\r\nimport x\r\n```") == "import x\n"
    assert abnahmetest.test_text("\n\n  import x\n\n") == "import x\n"
    assert abnahmetest.test_text("import x\n```") == "import x\n```\n"
    assert abnahmetest.test_text("```\n" + GUT + "\n```\n") == GUT
