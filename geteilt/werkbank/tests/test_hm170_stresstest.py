import pytest

import stresstest


def test_lauf_wirft_stresstestfalsch_bei_wert_ausserhalb(tmp_path, monkeypatch):
    """abfall_prozent = 0 (außerhalb über 0 bis 100): lauf wirft StresstestFalsch, kein Rückfall auf VORGABE."""
    wurzel = tmp_path / "werkbank"
    wurzel.mkdir()
    (wurzel / "werkbank.toml").write_text(
        '[stresstest]\nabfall_prozent = 0\n', encoding="utf-8"
    )

    monkeypatch.setattr("stresstest.lage", lambda: [])

    class _Sitzung:
        def __init__(self, url=None):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    monkeypatch.setattr("lmsteuerung.Sitzung", _Sitzung)

    class _Karte:
        def __init__(self):
            self.proben = []
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False

    monkeypatch.setattr("messkern.Karte", _Karte)
    monkeypatch.setattr("messkern.auslagern", lambda: None)
    monkeypatch.setattr("kartenlast.karte", lambda *a: ([], None, []))

    with pytest.raises(stresstest.StresstestFalsch):
        stresstest.lauf(str(wurzel), ["karte"], 1)
