"""HM-40: `messen --selbsttest` nimmt einen eigenen Unterordner der --arbeit und fasst Repos und
Berichte eines echten Messlaufs nie an."""
import json
from pathlib import Path

from attrappe_server import Attrappe
from k5_hilfe import ATTRAPPE_LMS, baue, messstand, umgebung
from test_k5_messen import _aufgabe, _stichprobe, _strom, _zeilen
from test_k5_quixbugs import QUIXBUGS


def test_selbsttest_loescht_bericht_des_echten_laufs_nicht(tmp_path):
    daten = baue(tmp_path, QUIXBUGS)
    stichprobe = _stichprobe(tmp_path, _aufgabe("quixbugs", "addiere"))
    arbeit = tmp_path / "arbeit"
    zustand = tmp_path / "lms.json"
    zustand.write_text(json.dumps({"server": True, "geladen": [], "aufrufe": []}), encoding="utf-8")
    with Attrappe("eigen", stuecke=_strom("kein Block")) as a:
        env = umgebung(tmp_path, WERKBANK_URL=a.url, WERKBANK_LMS=ATTRAPPE_LMS, ATTRAPPE_LMS_ZUSTAND=zustand)
        r = messstand(tmp_path, "messen", "--stichprobe", stichprobe, "--messlauf", tmp_path / "messlauf.jsonl",
                      "--arbeit", arbeit, "--daten", daten, "--laeufe", 1, env=env)
    assert r.returncode == 0, r.stderr[-2000:]
    (x,) = _zeilen(tmp_path / "messlauf.jsonl")
    assert x["exit"] == 6 and Path(x["bericht"]).is_file()
    bericht = Path(x["bericht"])
    vorher = bericht.read_bytes()

    r = messstand(tmp_path, "messen", "--selbsttest", "--stichprobe", stichprobe, "--arbeit", arbeit,
                  "--daten", daten, "--laeufe", 1)
    assert r.returncode == 0, r.stderr[-2000:]
    assert bericht.is_file() and bericht.read_bytes() == vorher
    assert (arbeit / "messen" / "quixbugs" / "addiere" / "lauf-1").is_dir()
