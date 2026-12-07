"""HM-58: die Ladezeit des ERSTEN Ladens zählt auch bei Fehler oder Strg+C."""
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import bau  # noqa: E402
import bauauftrag  # noqa: E402
import bausteine  # noqa: E402
import lmsteuerung  # noqa: E402
from modellwahl import MODELL_TURBO  # noqa: E402


class _Sitzung:
    def __init__(self, fehler):
        self.fehler = fehler

    def __enter__(self):
        return SimpleNamespace(modell=self.modell)

    def __exit__(self, *a):
        return False

    def modell(self, ziel):
        time.sleep(0.2)
        raise self.fehler


def _lauf():
    return SimpleNamespace(
        modell=None, modelle=[], laden_s=None, versuche=[], bestand_s=0.0, rot_s=0.0,
        start=time.monotonic(), ziele=[], text=None, festhalten=lambda: None)


def _vorbereiten(monkeypatch, fehler):
    monkeypatch.setattr(bau, "_klartext", lambda *a, **k: None)
    monkeypatch.setattr(bau, "_log", lambda *a, **k: None)
    monkeypatch.setattr(bau, "_zustand_pruefen", lambda *a: [])
    monkeypatch.setattr(bau, "_stand", lambda w: "s")
    monkeypatch.setattr(bau, "_merk_lesen", lambda: "s")
    monkeypatch.setattr(bausteine, "abnahme", lambda *a, **k: {"code": 1, "ausgabe": "", "gesammelt": 1})
    # K40 Nachlauf (HM-238): baue nimmt auch den Stack am Ende, auch als Schlüsselwort; vorher wie nachher grün
    monkeypatch.setattr(bauauftrag, "baue", lambda *a, **k: "x")
    monkeypatch.setattr(bauauftrag, "modell_fuer", lambda t: MODELL_TURBO)
    monkeypatch.setattr(bauauftrag, "passt", lambda *a: True)
    monkeypatch.setattr(lmsteuerung, "Sitzung", lambda url=None: _Sitzung(fehler))


@pytest.mark.parametrize("fehler", [lmsteuerung.LmStudioFehler("weg"), KeyboardInterrupt()])
def test_laden_s_bei_abbruch(monkeypatch, tmp_path, fehler):
    _vorbereiten(monkeypatch, fehler)
    lauf = _lauf()
    auftrag = SimpleNamespace(abnahme=[], lesen=[], aendern=[])
    with pytest.raises(type(fehler)):
        bau._ablauf(tmp_path, auftrag, lauf, False)
    # Uhr unter Windows: 15,6-ms-Schritte (HM-54)
    assert lauf.laden_s >= 0.15


def test_zusammenfassung_nennt_modellzeit():
    lauf = _lauf()
    lauf.laden_s = 61.0
    auftrag = SimpleNamespace(stufe=7)
    zeilen = bau._zusammenfassung(lauf, auftrag, bau.EXIT_LMSTUDIO, "weg", None)
    dauer = [z for z in zeilen if z.startswith("Dauer:")]
    assert dauer and "Modell 61 s" in dauer[0]
    assert not any(z.startswith("Versuche:") for z in zeilen)
