import kartenlast
import last
import lmrest
import lmsteuerung
import messkern
import stresstest
import werkbank


def test_misch_oserror_gibt_exit_1(tmp_path, monkeypatch):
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

    monkeypatch.setattr(stresstest, "lage", lambda: [])
    monkeypatch.setattr(stresstest, "verlauf_lesen", lambda: [])
    monkeypatch.setattr(stresstest, "verlauf_schreiben", lambda eintrag: None)

    assert werkbank._stresstest(["misch"], 1) == werkbank.EXIT_PROGRAMMFEHLER
