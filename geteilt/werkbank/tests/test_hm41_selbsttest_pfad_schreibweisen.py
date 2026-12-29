"""HM-41: `--selbsttest` darf unter keiner Schreibweise in die echte Messlauf-Datei schreiben, auch
dann nicht, wenn es sie noch nicht gibt. Der Test legt eine eigene 'echte' Datei unter tmp_path
fest, die es nicht gibt, und fasst die Datei im Projekt nie an."""
import os
import sys

import pytest

from k5_hilfe import WURZEL

sys.path.insert(0, str(WURZEL / "messstand"))
sys.path.insert(0, str(WURZEL))
import messstand as ms  # noqa: E402

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Schreibweisen der Windows-Dateinamen")


@pytest.mark.parametrize("anhang", [".", " ", "...", "::$DATA"])
def test_schreibweisen_der_fehlenden_vorgabe_gelten_als_gleich(tmp_path, anhang):
    echt = tmp_path / "ergebnisse" / "messlauf-k5.jsonl"
    (tmp_path / "ergebnisse").mkdir()
    assert not echt.exists()
    assert ms.gleiche_datei(str(echt) + anhang, echt)


def test_andere_dateien_bleiben_verschieden(tmp_path):
    echt = tmp_path / "messlauf-k5.jsonl"
    assert not ms.gleiche_datei(tmp_path / "selbsttest-messlauf.jsonl", echt)
    assert not ms.gleiche_datei(tmp_path / "messlauf-k5.jsonl.bak", echt)


@pytest.mark.parametrize("anhang", [".", " ", "...", "::$DATA"])
def test_messen_lehnt_ab_und_legt_nichts_an(tmp_path, anhang, monkeypatch, capsys):
    echt = tmp_path / "messlauf-k5.jsonl"
    werte = {**ms.vorgabe(), "messlauf": str(echt)}
    monkeypatch.setattr(ms, "vorgabe", lambda: werte)
    stich = tmp_path / "s.json"
    stich.write_text('{"aufgaben": []}', encoding="utf-8")
    code = ms.main(["messen", "--selbsttest", "--stichprobe", str(stich),
                    "--messlauf", str(echt) + anhang, "--arbeit", str(tmp_path / "a")])
    assert code == 2
    assert "schreibt nie in die echte Messlauf-Datei" in capsys.readouterr().err
    assert not echt.exists()
