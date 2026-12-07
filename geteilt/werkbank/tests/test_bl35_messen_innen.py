"""Abnahme K27, Stufe 1 (Lücke aus K26): messen übernimmt die Zustandsdatei des inneren bau neben dessen Sperre. Jedes
Modell darin unter geladen kommt zu sitzung.benutzt, die Sitzung schreibt ihre Zustandsdatei, die innere ist weg;
ohne innere Datei bleibt alles, eine kaputte zählt als leer. messen tut das nach jedem inneren bau."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "messstand"))
import lmsteuerung  # noqa: E402
import messen  # noqa: E402
from modellwahl import MODELL_TURBO  # noqa: E402


class Sitzung:
    def __init__(self, benutzt=()):
        self.benutzt = list(benutzt)
        self.vorher = set()
        self.gemerkt = 0

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def modell(self, schluessel):
        if schluessel not in self.benutzt:
            self.benutzt.append(schluessel)
        return 0.0

    def _merken(self):
        self.gemerkt += 1


def test_modell_des_inneren_bau_kommt_zur_sitzung(tmp_path):
    (tmp_path / "messen").mkdir()
    innen = tmp_path / "messen" / "bau.json"
    innen.write_text(json.dumps({"geladen": ["m72", "m44", 3], "verdraengt": ["m44"]}), encoding="utf-8")
    sitzung = Sitzung(["m44"])
    messen._innen_uebernehmen(sitzung, tmp_path / "messen" / "bau.sperre")
    assert sitzung.benutzt == ["m44", "m72"]
    assert sitzung.gemerkt == 1
    assert not innen.exists()


def test_ohne_innere_datei_bleibt_alles(tmp_path):
    sitzung = Sitzung(["m44"])
    messen._innen_uebernehmen(sitzung, tmp_path / "bau.sperre")
    assert sitzung.benutzt == ["m44"] and sitzung.gemerkt == 0


def test_kaputte_datei_zaehlt_als_leer(tmp_path):
    for inhalt in ("{kaputt", "[1, 2]", '{"geladen": "m72"}'):
        innen = tmp_path / "bau.json"
        innen.write_text(inhalt, encoding="utf-8")
        sitzung = Sitzung([])
        messen._innen_uebernehmen(sitzung, tmp_path / "bau.sperre")
        assert sitzung.benutzt == [] and sitzung.gemerkt == 1, inhalt
        assert not innen.exists(), inhalt


def test_messen_uebernimmt_nach_jedem_inneren_bau(tmp_path, monkeypatch):
    sitzung = Sitzung()
    monkeypatch.setattr(lmsteuerung, "Sitzung", lambda url=None: sitzung)
    arbeit = tmp_path / "arbeit"

    def ein_lauf(a, nummer, arbeit_, extra):
        (arbeit_ / "messen").mkdir(parents=True, exist_ok=True)
        (arbeit_ / "messen" / "bau.json").write_text(json.dumps({"geladen": ["m72"], "verdraengt": []}),
                                                    encoding="utf-8")
        return 0, "", {"benchmark": "b", "name": "a", "lauf": nummer, "versuche": 1, "sekunden": 1.0}

    monkeypatch.setattr(messen, "_ein_lauf", ein_lauf)
    code = messen.messen([{"benchmark": "b", "name": "a"}], {"b": [SimpleNamespace(benchmark="b", name="a")]},
                         tmp_path / "messlauf.jsonl", arbeit, 1, False, lambda _t: None, lambda _t: None)
    assert code == 0
    assert sitzung.benutzt == [MODELL_TURBO, "m72"]
    assert sitzung.gemerkt >= 1
    assert not (arbeit / "messen" / "bau.json").exists()
