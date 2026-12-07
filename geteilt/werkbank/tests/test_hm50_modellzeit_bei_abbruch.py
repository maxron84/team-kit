"""HM-50: die Modellzeit eines Versuchs zählt auch, wenn die Anfrage mit Fehler oder Strg+C endet."""
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bau  # noqa: E402
import lmrest  # noqa: E402
from modellwahl import MODELL_TURBO  # noqa: E402


@pytest.mark.parametrize("fehler", [lmrest.ServerNichtErreichbar("weg"), KeyboardInterrupt()])
def test_anfrage_s_bei_abbruch(monkeypatch, fehler):
    def auftrag(*a, **k):
        time.sleep(0.2)
        raise fehler
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(bau, "_klartext", lambda *a, **k: None)
    monkeypatch.setattr(bau, "_log", lambda *a, **k: None)
    v = bau._Versuch(1, 0.0)
    lauf = SimpleNamespace(wurzel=Path("."), modell=MODELL_TURBO, modelle=[MODELL_TURBO])
    with pytest.raises(type(fehler)):
        bau._versuch(lauf, v, "auftrag", {}, "http://x")
    # Die Uhr unter Windows zählt in 15,6-ms-Schritten (HM-54): Schlaf 0,2 s kann 0,187 s messen.
    assert v.anfrage_s >= 0.15
