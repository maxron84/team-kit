"""HM-205 (Rest von HM-204, Closeout K31): planer.fragen reicht ServerNichtErreichbar gleich bei der ersten Anfrage
an den Aufrufer weiter, ohne in den Notizordner zu schreiben wie in eine Datei; der Docstring sagt es so."""
import pytest

import lmrest
import planer


def test_server_weg_geht_an_den_aufrufer(tmp_path, monkeypatch):
    notizen = tmp_path / "notizen"
    notizen.mkdir()
    anfragen = []

    def weg(url, modell, meldung, **_):
        anfragen.append(meldung)
        raise lmrest.ServerNichtErreichbar("weg")

    monkeypatch.setattr(lmrest, "auftrag", weg)
    with pytest.raises(lmrest.ServerNichtErreichbar):
        planer.fragen("http://127.0.0.1:1", "prompt", lambda t: t, notizen, "quelle")
    assert len(anfragen) == 1
    assert notizen.is_dir()


def test_docstring_sagt_weitergereicht():
    text = " ".join(planer.fragen.__doc__.split())
    assert "ServerNichtErreichbar wird an den Aufrufer weitergereicht" in text
    assert "geht weiter" not in text
