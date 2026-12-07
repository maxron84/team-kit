import bauauftrag
import lmsteuerung

from bau import _auftragszeile, _festes_modell


def test_schluessel_in_fenster_laeuft_durch_auftragszeile(monkeypatch):
    monkeypatch.setitem(lmsteuerung.FENSTER, "meins", 128000)
    monkeypatch.delitem(bauauftrag.GRENZE, "meins", raising=False)
    monkeypatch.setenv("WERKBANK_MODELL", "meins")

    fest = _festes_modell()
    assert fest == "meins"

    zeile = _auftragszeile("irgendein auftragstext", True, fest)
    assert "Grenze" in zeile
