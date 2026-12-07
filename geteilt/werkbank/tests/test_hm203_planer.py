"""HM-203: Ein Codezaun, der nur Leerraum enthält, trägt keinen Code und muss abgewiesen werden. Streng seit HM-215
(nach dem Closeout K32): vorlage_lesen lehnt ihn ohne neu, mit neu=True und mit neu=False ab."""
import pytest

import planer


def test_vorlage_lesen_leerer_codezaun_wirft_nichtinform():
    text = "**Umsetzung:** test\n\n```python\n\n```\n"
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist leer"):
        planer.vorlage_lesen(text)
