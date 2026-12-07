"""HM-204 war ein Fehlalarm aus dem Wort „geht weiter“ (Closeout K31): fragen reicht ServerNichtErreichbar an den
Aufrufer weiter (HM-205)."""
import pytest

import lmrest
import planer


def test_fragen_reicht_server_nicht_erreichbar_weiter(tmp_path, monkeypatch):
    notizen = tmp_path / "notizen"

    def attrappe_auftrag(url, modell, meldung, **kwargs):
        raise lmrest.ServerNichtErreichbar("unreachable")

    monkeypatch.setattr(lmrest, "auftrag", attrappe_auftrag)
    with pytest.raises(lmrest.ServerNichtErreichbar):
        planer.fragen("http://x", "prompt", lambda t: t, notizen, "quelle")
