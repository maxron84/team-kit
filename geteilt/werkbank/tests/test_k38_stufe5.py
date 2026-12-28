import inspect
import re

import planer


def test_lauf_fokus_lesen_mit_schnitt():
    """_lauf übergibt fragen 'lambda t: fokus_lesen(t, schnitt)' statt des nackten fokus_lesen; seit Welle S96 steht
    es in _fokus_fragen, das _schritte ruft."""
    quelle = inspect.getsource(planer._fokus_fragen)
    assert "_fokus_fragen(url, a, notizen, schnitt, texte)" in inspect.getsource(planer._schritte)
    assert re.search(
        r"anfrage_fokus\(a,\s*schnitt,\s*texte\),\s*lambda\s+t:\s*fokus_lesen\(t,\s*schnitt\)",
        quelle,
    ), (
        "In _fokus_fragen wird fokus_lesen nicht über 'lambda t: fokus_lesen(t, schnitt)' "
        "an fragen übergeben"
    )
