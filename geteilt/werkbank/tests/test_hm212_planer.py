"""HM-212 war ein Fehlalarm (Closeout K32): vorlage_lesen lehnt einen leeren Codeblock auch bei neu=True ab, wie seit
dem Fix zu HM-203. Streng seit HM-215."""
import pytest

import planer


def test_vorlage_lesen_leerer_codeblock_neu_wahr():
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist leer"):
        planer.vorlage_lesen("```python\n```", neu=True)
