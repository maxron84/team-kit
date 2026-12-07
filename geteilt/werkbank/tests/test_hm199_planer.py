import pytest

from planer import NichtInForm, vorlage_lesen


def test_einrueckung_vor_ueberschrift_außerhalb_codezaun_wirft_nicht_in_form():
    """HM-199: '  # Überschrift' (2 Leerzeichen) außerhalb des Codezauns ist nach
    CommonMark eine gültige Markdown-Überschrift; vorlage_lesen muss NichtInForm werfen."""
    text = "```python\nx = 1\n```\n  # Überschrift\n"
    with pytest.raises(NichtInForm):
        vorlage_lesen(text)
