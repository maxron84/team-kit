import bau
import bauauftrag
import lmrest
from bauauftrag import AUSGABE_TOKEN, GRENZE
from modellwahl import MODELL_TURBO


def test_teile_max_tokens_mindestens_ausgabe_token(monkeypatch):
    """GRENZE-Zusage: Jede Anfrage, die _teile ans Modell schickt, hat max_tokens >= AUSGABE_TOKEN."""
    grenze = GRENZE[MODELL_TURBO]
    # Text, der die GRENZE-Prüfung gerade noch besteht, aber durch die TEIL-Expansion
    # max_tokens unter AUSGABE_TOKEN drückt.
    text = "a" * (grenze * 3)

    aufgerufen = {}

    def _attrappe_auftrag(url, modell, text_arg, max_tokens=None, **kw):
        aufgerufen["max_tokens"] = max_tokens

        class _E:
            text = "ok"
            stopgrund = "stop"
            prompt_token = 1
            ausgabe_token = 1
            denk_token = 0
            einlesen_s = 0.1
            erzeugen_s = 0.1
            usd = 0.0
        return _E()

    def _attrappe_ergebnis(**kw):
        class _E:
            pass
        e = _E()
        for k, v_ in kw.items():
            setattr(e, k, v_)
        return e

    monkeypatch.setattr(lmrest, "auftrag", _attrappe_auftrag)
    monkeypatch.setattr(lmrest, "Ergebnis", _attrappe_ergebnis)
    monkeypatch.setattr(bau, "_klartext", lambda t: None)

    class _Lauf:
        modell = MODELL_TURBO
        anbieter = None

    class _V:
        nummer = 1
        denkstufe = "medium"
        teile = [["foo"], ["bar"]]
        messung = None

    bau._teile(_Lauf(), _V(), text, "http://irrelevant")

    assert aufgerufen["max_tokens"] >= AUSGABE_TOKEN
