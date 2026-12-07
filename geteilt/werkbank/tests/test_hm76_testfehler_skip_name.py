"""HM-76: testfehler erkennt skip/xfail auch als Name (from pytest import ...) und importorskip."""
import abnahmetest


def test_skip_als_name():
    text = "from pytest import skip\n\ndef test_a():\n    skip('x')\n    assert True\n"
    assert "skip" in abnahmetest.testfehler(text)


def test_skip_mit_alias():
    text = "from pytest import skip as ueberspringe\n\ndef test_a():\n    ueberspringe('x')\n    assert True\n"
    assert "skip" in abnahmetest.testfehler(text)


def test_importorskip():
    text = "import pytest\n\ndef test_a():\n    pytest.importorskip('nichtda')\n    assert True\n"
    assert "skip" in abnahmetest.testfehler(text)


def test_xfail_als_name_ohne_strict():
    text = "from pytest import xfail\n\ndef test_a():\n    xfail('x')\n    assert True\n"
    assert "xfail ohne strict" in abnahmetest.testfehler(text)


def test_gueltiger_test_und_gewoehnliche_namen_bleiben_durch():
    text = "def test_a():\n    skip = 1\n    assert skip == 1\n"
    assert abnahmetest.testfehler(text) == []
    text = "import pytest\n\n@pytest.mark.xfail(strict=True)\ndef test_a():\n    assert False\n"
    assert abnahmetest.testfehler(text) == []
