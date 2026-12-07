"""HM-81: Die Fehlerzeile (Exit 5) nach drei zu langen Versuchen traegt die Summen der Versuche."""
from types import SimpleNamespace

import pytest

import lmrest
import notiz
import protokoll

PNG = b"\x89PNG\r\n\x1a\n" + b"x" * 8
LANG = "a" * 12291


class _Sitzung:
    def modell(self, name):
        return 2.5


def test_fehlerzeile_traegt_summen(tmp_path, monkeypatch):
    raw, notizen = tmp_path / "raw", tmp_path / "notizen"
    raw.mkdir()
    (raw / "b.png").write_bytes(PNG)
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **k: SimpleNamespace(
        text=LANG, prompt_token=100, ausgabe_token=50, denk_token=7,
        einlesen_s=1.0, erzeugen_s=2.0, stopgrund="stop"))
    with pytest.raises(lmrest.AntwortUnbrauchbar):
        notiz.erzeuge(raw / "b.png", raw, notizen, "http://127.0.0.1:1", _Sitzung)
    (zeile,) = protokoll.lies(notizen)
    assert zeile["ergebnis"] == "fehler" and zeile["exit"] == 5
    assert (zeile["prompt_token"], zeile["ausgabe_token"], zeile["denk_token"]) == (300, 150, 21)
    assert (zeile["einlesen_s"], zeile["erzeugen_s"], zeile["laden_s"]) == (3.0, 6.0, 2.5)
