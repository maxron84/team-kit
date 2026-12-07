"""HM-56: Sitzung._aufraeumen wirft nie, auch wenn `lms ps` ausfaellt."""
import sys

import lmsteuerung
from lmsteuerung import LmStudioFehler, Sitzung


def _sitzung(monkeypatch, ps_faellt_aus=True):
    aufrufe = []

    def falscher_lms(lms, *args, pruefen=True):
        aufrufe.append(args)
        if args and args[0] == "ps" and ps_faellt_aus:
            raise LmStudioFehler("lms ps endete mit 1")
        return "[]"

    monkeypatch.setattr(lmsteuerung, "_lms", falscher_lms)
    s = Sitzung(url=lmsteuerung.VORGABE_URL, lms="lms", erreichbar_fn=lambda u: True)
    s.zurueck = ["x"]
    s.server_gestartet = True
    return s, aufrufe


def test_ps_faellt_aus_aufraeumen_wirft_nicht_und_stoppt_server(monkeypatch):
    s, aufrufe = _sitzung(monkeypatch)
    s._aufraeumen()
    assert ("server", "stop") in aufrufe
    assert s.zurueck == []
    assert s.server_gestartet is False


def test_ps_faellt_aus_strg_c_bleibt_erhalten(monkeypatch):
    s, aufrufe = _sitzung(monkeypatch)
    # Austritt mit Strg+C: __exit__ darf keine eigene Ausnahme werfen (sie verdeckte Strg+C)
    assert s.__exit__(KeyboardInterrupt, KeyboardInterrupt(), None) is False
    assert ("server", "stop") in aufrufe
