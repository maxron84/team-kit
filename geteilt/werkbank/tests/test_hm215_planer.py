"""HM-215 (Rest von HM-212, Closeout K32): vorlage_lesen lehnt einen leeren Codeblock ab, ohne neu, mit neu=True und
mit neu=False, wie vor K32 Stufe 10 und wie der Fix zu HM-203."""
import pytest

import planer

TEXT = "**Umsetzung:** test\n\n```python\n\n```\n"


def test_ohne_argument_abgelehnt():
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist leer"):
        planer.vorlage_lesen(TEXT)


@pytest.mark.parametrize("neu", [True, False])
def test_mit_neu_abgelehnt(neu):
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist leer"):
        planer.vorlage_lesen(TEXT, neu=neu)
