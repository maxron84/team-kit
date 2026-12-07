import frank


def test_ohne_xfail_formfeed():
    text = (
        "import pytest\n"
        "\x0c\n"
        "@pytest.mark.xfail(strict=True)\n"
        "def test_something():\n"
        "    assert True\n"
    )
    ergebnis = frank.ohne_xfail(text)
    assert "xfail" not in ergebnis
    assert "def test_something" in ergebnis
    assert "assert True" in ergebnis
    assert "import pytest" in ergebnis
