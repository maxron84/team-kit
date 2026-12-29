"""HM-42: Liegt die echte Messlauf-Datei da, darf `--selbsttest` auch über ihren Kurznamen (8.3)
nicht hineinschreiben. Der Test legt eine eigene 'echte' Datei unter tmp_path an."""
import ctypes
import os
import sys

import pytest

from k5_hilfe import WURZEL

sys.path.insert(0, str(WURZEL / "messstand"))
sys.path.insert(0, str(WURZEL))
import messstand as ms  # noqa: E402

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Kurznamen der Windows-Dateinamen")


def _kurzname(pfad):
    puffer = ctypes.create_unicode_buffer(1024)
    n = ctypes.windll.kernel32.GetShortPathNameW(str(pfad), puffer, 1024)
    return puffer.value if n else None


def _echte_datei(tmp_path):
    echt = tmp_path / "ergebnisse" / "messlauf-k5.jsonl"
    echt.parent.mkdir()
    echt.write_bytes(b'{"x": 1}\n')
    kurz = _kurzname(echt)
    if not kurz or kurz.lower() == str(echt).lower():
        pytest.skip("Datenträger vergibt keine Kurznamen")
    return echt, kurz


def test_kurzname_der_vorhandenen_datei_gilt_als_gleich(tmp_path):
    echt, kurz = _echte_datei(tmp_path)
    assert ms.gleiche_datei(kurz, echt)
    assert ms.gleiche_datei(str(echt).upper(), echt)


def test_andere_datei_bleibt_verschieden(tmp_path):
    echt, _ = _echte_datei(tmp_path)
    assert not ms.gleiche_datei(echt.parent / "selbsttest.jsonl", echt)


def test_messen_lehnt_kurznamen_ab_und_laesst_datei_unveraendert(tmp_path, monkeypatch, capsys):
    echt, kurz = _echte_datei(tmp_path)
    vorher = echt.read_bytes()
    werte = {**ms.vorgabe(), "messlauf": str(echt)}
    monkeypatch.setattr(ms, "vorgabe", lambda: werte)
    stich = tmp_path / "s.json"
    stich.write_text('{"aufgaben": []}', encoding="utf-8")
    code = ms.main(["messen", "--selbsttest", "--stichprobe", str(stich),
                    "--messlauf", kurz, "--arbeit", str(tmp_path / "a")])
    assert code == 2
    assert "schreibt nie in die echte Messlauf-Datei" in capsys.readouterr().err
    assert echt.read_bytes() == vorher
