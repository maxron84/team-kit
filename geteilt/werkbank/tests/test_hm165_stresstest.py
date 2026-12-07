from pathlib import Path

import stresstest


def test_lauf_hwinfo_pfad_ohne_datei(tmp_path, monkeypatch):
    """HWiNFO-Pfad ohne Datei: lauf geht weiter mit ab=None, Bericht meldet 'kein Protokoll beim Start'."""
    wurzel = tmp_path / "werkbank"
    wurzel.mkdir()
    pfad = (tmp_path / "nicht_da" / "hwinfo64.csv").as_posix()  # Closeout K28: Backslashes sind in TOML ungueltig
    (wurzel / "werkbank.toml").write_text(
        f'[stresstest]\nhwinfo = "{pfad}"\n', encoding="utf-8"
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
    monkeypatch.setattr("messkern.zusammenfassen", lambda p, v, b: {
        "anzahl": 0, "hitze": 0, "strombremse": 0, "leistungsgrenze": 0,
        "auslastung_mittel": None, "temperatur_spitze": None,
        "leistung_mittel": None, "leistung_spitze": None, "takt_mittel": None,
    })
    monkeypatch.setattr("kartenlast.karte", lambda *a: ([], None, []))

    code, meldung = stresstest.lauf(str(wurzel), ["karte"], 1)
    assert code in (0, 6)
    text = "".join(p.read_text(encoding="utf-8") for p in (tmp_path / "protokoll-notizen" / "stresstest").glob("*.md"))
    assert "kein Protokoll beim Start" in text
