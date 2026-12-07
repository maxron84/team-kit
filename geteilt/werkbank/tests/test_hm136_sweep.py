"""Reproducer für HM-136: aus_teilen liefert bei 'KEIN FUND' in allen Teilen den ersten Teil mit leerem
Grund statt (None, 'alle Teile ohne Fund')."""
from types import SimpleNamespace

import sweep


def test_ohne_fund_gilt_erster_teil():
    a = SimpleNamespace(text="KEIN FUND")
    b = SimpleNamespace(text="KEIN FUND")
    assert sweep.aus_teilen([(a, ""), (b, "")]) == (a, "")
    assert sweep.aus_teilen([(a, ""), (SimpleNamespace(text="KEIN FUND."), "")]) == (a, "")
    form = SimpleNamespace(text="Ich glaube, da ist etwas.")
    assert sweep.aus_teilen([(a, ""), (form, "")]) == (form, "")
