"""Abnahme K25, Stufe 14 (BL-34): tests_zusammen macht aus den Testdateien der Teile eine: jede import-Zeile einmal
oben, dann der Rest in der Folge; ein Name, der schon steht, fällt weg, eine Testfunktion bekommt _2; ein Teil, der
kein Python ist, kommt unverändert dazu. Ohne Karte."""
import abnahmetest

A = "import pytest\nimport rechner\n\n\ndef _hilfe():\n    return 1\n\n\ndef test_a():\n    assert rechner.add(1, 1) == 2\n"
B = ("import rechner\nfrom pathlib import Path\n\n\ndef _hilfe():\n    return 2\n\n\ndef test_a():\n    assert Path\n\n\n"
     "def test_b():\n    assert True\n")


def test_eine_datei_aus_zwei_teilen():
    text = abnahmetest.tests_zusammen([A, B])
    assert text == ("import pytest\nimport rechner\nfrom pathlib import Path\n\n\ndef _hilfe():\n    return 1\n\n\n"
                    "def test_a():\n    assert rechner.add(1, 1) == 2\n\n\ndef test_a_2():\n    assert Path\n\n\n"
                    "def test_b():\n    assert True\n")
    assert abnahmetest.testfehler(text) == []


def test_kaputter_teil_kommt_unveraendert_dazu():
    text = abnahmetest.tests_zusammen([A, "def test_x(:\n"])
    assert text.endswith("\n\n\ndef test_x(:\n") and "Syntax" in abnahmetest.testfehler(text)


def test_crlf_und_dekoratoren():
    c = "import pytest\r\n\r\n\r\n@pytest.mark.parametrize('x', [1])\r\ndef test_c(x):\r\n    assert x\r\n"
    text = abnahmetest.tests_zusammen([c, c])
    assert "\n\n\n@pytest.mark.parametrize('x', [1])\ndef test_c_2(x):\n    assert x\n" in text and "\r" not in text
    assert text.count("import pytest") == 1
