"""Abnahme K28, Stufe 1 (Lücke aus K27): messen übernimmt aus der Zustandsdatei des inneren bau auch verdraengt. Jedes
Modell darin, das nicht in sitzung.benutzt steht, kommt je einmal zu sitzung.zurueck; eines, das die Sitzung selbst
geladen hat, nicht. geladen bleibt wie in K27, die innere Datei ist danach weg."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "messstand"))
import messen  # noqa: E402


class Sitzung:
    def __init__(self, benutzt=(), zurueck=()):
        self.benutzt = list(benutzt)
        self.zurueck = list(zurueck)
        self.gemerkt = 0

    def _merken(self):
        self.gemerkt += 1


def _innen(tmp_path, daten):
    innen = tmp_path / "bau.json"
    innen.write_text(json.dumps(daten), encoding="utf-8")
    return innen


def test_verdraengtes_handmodell_kommt_zu_zurueck(tmp_path):
    innen = _innen(tmp_path, {"geladen": ["m72"], "verdraengt": ["hand", "hand", 7]})
    sitzung = Sitzung(["m44"])
    messen._innen_uebernehmen(sitzung, tmp_path / "bau.sperre")
    assert sitzung.zurueck == ["hand"]
    assert sitzung.benutzt == ["m44", "m72"] and sitzung.gemerkt == 1
    assert not innen.exists()


def test_eigenes_modell_kommt_nicht_zurueck(tmp_path):
    _innen(tmp_path, {"geladen": ["m72"], "verdraengt": ["m44", "m72"]})
    sitzung = Sitzung(["m44"])
    messen._innen_uebernehmen(sitzung, tmp_path / "bau.sperre")
    assert sitzung.zurueck == []
    assert sitzung.benutzt == ["m44", "m72"]


def test_schon_in_zurueck_bleibt_einmal(tmp_path):
    _innen(tmp_path, {"geladen": [], "verdraengt": ["hand"]})
    sitzung = Sitzung([], ["hand"])
    messen._innen_uebernehmen(sitzung, tmp_path / "bau.sperre")
    assert sitzung.zurueck == ["hand"] and sitzung.gemerkt == 1


def test_verdraengt_nicht_in_form(tmp_path):
    for daten in ({"verdraengt": "hand"}, {"verdraengt": None}, {"geladen": ["m72"]}):
        _innen(tmp_path, daten)
        sitzung = Sitzung()
        messen._innen_uebernehmen(sitzung, tmp_path / "bau.sperre")
        assert sitzung.zurueck == [], daten
