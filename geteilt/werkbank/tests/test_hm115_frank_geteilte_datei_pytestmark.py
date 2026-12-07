from frank import _geteilte_datei


def test_pytestmark_multiple_tests_same_finding_not_rejected():
    """Ein Modul-pytestmark markiert jeden Test der Datei; er trennt nicht
    'Tests des Funds' von 'fremden Tests' und darf nicht zur Ablehnung führen."""
    text = (
        "import pytest\n"
        "pytestmark = pytest.mark.xfail(strict=True, reason=\"HM-115\")\n"
        "\n"
        "def test_alpha():\n"
        "    assert True\n"
        "\n"
        "def test_beta():\n"
        "    assert True\n"
    )
    assert _geteilte_datei(text) is False


def test_foreign_xfail_decorator_still_rejected():
    """Abgelehnt wird nur, was HM-105 meint: ein xfail eines fremden Funds
    (Dekorator an einer Funktion, die der Fund nicht nennt)."""
    text = (
        "import pytest\n"
        "\n"
        "def test_alpha():\n"
        "    assert True\n"
        "\n"
        "@pytest.mark.xfail(reason=\"HM-999\")\n"
        "def test_foreign():\n"
        "    assert True\n"
    )
    assert _geteilte_datei(text) is True
