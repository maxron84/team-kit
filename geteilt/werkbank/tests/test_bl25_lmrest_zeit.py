"""Abnahme K30, Stufe 14 (Lücke aus K29): Eine Zeitüberschreitung vor dem Strom nennt die gemessene Zeit seit dem
Senden, nicht pause_s; Windows gibt einen Verbindungsaufbau schon nach rund 21 s auf. Die Schnittstelle als
Attrappe, die sofort scheitert."""
import re
import urllib.error

import pytest

import lmrest


@pytest.mark.parametrize("fehler", [urllib.error.URLError(TimeoutError("timed out")), TimeoutError("timed out")])
def test_meldung_nennt_die_gemessene_zeit(monkeypatch, fehler):
    def urlopen(anfrage, timeout=None):
        raise fehler

    monkeypatch.setattr(lmrest.urllib.request, "urlopen", urlopen)
    with pytest.raises(lmrest.AntwortUnbrauchbar) as info:
        lmrest.auftrag("http://127.0.0.1:9", "modell", "text")
    meldung = str(info.value)
    assert re.fullmatch(r"\d+\.\d s ohne neues Stueck von http://127\.0\.0\.1:9", meldung), meldung
    assert float(meldung.split(" s ")[0]) < 30
    assert not meldung.startswith(f"{lmrest.PAUSE_S} s")
