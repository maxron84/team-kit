import inspect
import re

import planer


def test_lauf_fokus_lesen_mit_schnitt():
    """_lauf übergibt fragen 'lambda t: fokus_lesen(t, schnitt)' statt des nackten fokus_lesen."""
    quelle = inspect.getsource(planer._lauf)
    assert re.search(
        r"anfrage_fokus\(a,\s*schnitt,\s*texte\),\s*lambda\s+t:\s*fokus_lesen\(t,\s*schnitt\)",
        quelle,
    ), (
        "In _lauf wird fokus_lesen nicht über 'lambda t: fokus_lesen(t, schnitt)' "
        "an fragen übergeben"
    )
