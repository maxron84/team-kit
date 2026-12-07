"""HM-57: die Ladezeit des 64K-Modells in der Wiederholung zählt auch bei Fehler oder Strg+C."""
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bau  # noqa: E402
import bauauftrag  # noqa: E402
import lmsteuerung  # noqa: E402
from bauauftrag import MODELL_GROSS  # noqa: E402
from modellwahl import MODELL_TURBO  # noqa: E402


@pytest.mark.parametrize("fehler", [lmsteuerung.LmStudioFehler("weg"), KeyboardInterrupt()])
def test_laden_s_bei_abbruch(monkeypatch, fehler):
    monkeypatch.setattr(bau, "_klartext", lambda *a, **k: None)
    monkeypatch.setattr(bau, "_log", lambda *a, **k: None)
    monkeypatch.setattr(bau, "_versuch", lambda *a, **k: (_ for _ in ()).throw(bau._Gescheitert("rot")))
    monkeypatch.setattr(bauauftrag, "wiederholung", lambda *a, **k: "x")
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda t: MODELL_GROSS)

    def modell(ziel):
        time.sleep(0.2)
        raise fehler
    sitzung = SimpleNamespace(modell=modell)
    lauf = SimpleNamespace(modell=MODELL_TURBO, modelle=[MODELL_TURBO], laden_s=1.0, versuche=[],
                           neu_beginnen=lambda: None)
    with pytest.raises(type(fehler)):
        bau._reihe(lauf, "text", {}, "http://x", sitzung)
    # Uhr unter Windows: 15,6-ms-Schritte (HM-54)
    assert lauf.laden_s >= 1.15
    assert lauf.versuche[-1].laden_s >= 0.15
