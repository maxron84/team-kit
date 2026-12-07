"""HM-37: kaputte Einträge in Stichprobe, Sieb und Messlauf enden mit Exit 2 (Datei und Eintrag genannt),
nie mit Traceback; `messen --selbsttest` schreibt nie in die echte Messlauf-Datei."""
import json
import os
from pathlib import Path

import pytest

from k5_hilfe import messstand, lms_gerufen

KAPUTT = [{"aufgaben": [{"name": "x"}]}, {"aufgaben": [1]}, {"aufgaben": [{"benchmark": "quixbugs"}]},
          {"aufgaben": [{"benchmark": ["q"], "name": "x"}]}]


def _schreibe(pfad, inhalt):
    pfad.write_text(json.dumps(inhalt), encoding="utf-8")
    return pfad


def _pruefe(r, was):
    assert r.returncode == 2, (r.returncode, r.stderr[-800:])
    assert "Traceback" not in r.stderr
    assert was in r.stderr


@pytest.mark.parametrize("inhalt", KAPUTT)
def test_messen_kaputte_stichprobe(tmp_path, inhalt):
    datei = _schreibe(tmp_path / "s.json", inhalt)
    r = messstand(tmp_path, "messen", "--stichprobe", datei, "--nur", "quixbugs", "--messlauf", tmp_path / "m.jsonl",
                  "--arbeit", tmp_path / "arbeit")
    _pruefe(r, "s.json")
    assert lms_gerufen(tmp_path) == ""


@pytest.mark.parametrize("inhalt", KAPUTT)
def test_stichprobe_kaputtes_sieb(tmp_path, inhalt):
    datei = _schreibe(tmp_path / "sieb.json", inhalt)
    r = messstand(tmp_path, "stichprobe", "--sieb", datei, "--stichprobe", tmp_path / "s.json")
    _pruefe(r, "sieb.json")


@pytest.mark.parametrize("zeile", [{"benchmark": "quixbugs", "name": [], "lauf": 1},
                                   {"benchmark": "quixbugs", "name": "x", "lauf": []},
                                   {"benchmark": {}, "name": "x", "lauf": 1}])
def test_messlauf_unhashbare_felder(tmp_path, zeile):
    stich = _schreibe(tmp_path / "s.json", {"aufgaben": [{"benchmark": "quixbugs", "name": "x"}]})
    lauf = tmp_path / "m.jsonl"
    lauf.write_text(json.dumps(zeile) + "\n", encoding="utf-8")
    r = messstand(tmp_path, "messen", "--stichprobe", stich, "--messlauf", lauf, "--arbeit", tmp_path / "arbeit")
    _pruefe(r, "Zeile 1")
    r = messstand(tmp_path, "auswerten", "--stichprobe", stich, "--messlauf", lauf)
    _pruefe(r, "Zeile 1")


def test_selbsttest_lehnt_echte_messlauf_datei_ab(tmp_path):
    stich = _schreibe(tmp_path / "s.json", {"aufgaben": [{"benchmark": "quixbugs", "name": "x"}]})
    # Im Kit liegt der echte Messlauf je Maschine unter WERKBANK_HEIM (Welle S5d; in `Feld H` unter pruefstand/)
    echt = Path(os.environ["WERKBANK_HEIM"]) / "messlauf-k5.jsonl"
    r = messstand(tmp_path, "messen", "--selbsttest", "--stichprobe", stich, "--messlauf", echt,
                  "--arbeit", tmp_path / "arbeit")
    _pruefe(r, "--selbsttest")
