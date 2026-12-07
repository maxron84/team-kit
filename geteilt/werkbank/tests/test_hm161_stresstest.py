import kartenlast
import last
import lmrest
import lmsteuerung
import messkern
import stresstest

import pytest


def test_lauf_ruft_phase_fuer_misch(tmp_path, monkeypatch):
    """lauf ruft für jede Komponente aus zeitplan stresstest.phase auf, auch für misch, und baut keine Phase selbst nach."""
    aufrufe = []

    def _phase(name, sekunden, sitzung, url):
        aufrufe.append(name)
        return {"name": name, "anfragen": [], "meldungen": [], "platte": None, "fehler": [],
                "von": 0.0, "bis": 1.0}

    monkeypatch.setattr(stresstest, "phase", _phase)
    monkeypatch.setattr(stresstest, "lage", lambda: [])
    monkeypatch.setattr(stresstest, "verlauf_lesen", lambda: [])
    monkeypatch.setattr(stresstest, "verlauf_schreiben", lambda eintrag: None)
    monkeypatch.setattr(last, "platte", lambda *a, **kw: (0, 0, []))
    monkeypatch.setattr(last, "last", lambda *a, **kw: [])
    monkeypatch.setattr(kartenlast, "anfragen", lambda *a, **kw: [])

    class _Sitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            pass

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **kw: None)

    class _Karte:
        proben = []

        def __init__(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    monkeypatch.setattr(messkern, "Karte", _Karte)
    monkeypatch.setattr(messkern, "auslagern", lambda: None)
    monkeypatch.setattr(messkern, "einmal", lambda: None)
    monkeypatch.setattr(
        messkern, "zusammenfassen",
        lambda proben, von, bis: {
            "anzahl": 0, "hitze": 0, "strombremse": 0, "leistungsgrenze": 0,
            "auslastung_mittel": None, "temperatur_spitze": None,
            "leistung_mittel": None, "leistung_spitze": None, "takt_mittel": None,
        },
    )

    stresstest.lauf(str(tmp_path), ["misch"], 1)
    assert "misch" in aufrufe


def test_phase_misch_faden_oserror_weitergeben(tmp_path, monkeypatch):
    """Wirft ein Faden der Mischphase in phase einen OSError, reicht phase ihn an den Aufrufer weiter."""

    def _platte_fehler(sekunden):
        raise OSError("No space left on device")

    monkeypatch.setattr(last, "platte", _platte_fehler)
    monkeypatch.setattr(last, "last", lambda *a, **kw: [])
    monkeypatch.setattr(kartenlast, "anfragen", lambda *a, **kw: [])

    class _Sitzung:
        def __init__(self, url=None):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def modell(self, name):
            pass

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **kw: None)

    with pytest.raises(OSError, match="No space left on device"):
        stresstest.phase("misch", 1, _Sitzung(), "http://127.0.0.1:9/test")
