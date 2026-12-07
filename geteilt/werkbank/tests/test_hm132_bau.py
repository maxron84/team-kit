import types

import pytest

import bau
import bauauftrag
import lmrest
import lmsteuerung


def test_hm132_ende_gesetzt_bei_zulang(tmp_path, monkeypatch):
    """HM-132: v.ende bleibt None, wenn ZuLang aus _teile kommt — die Protokollzeile
    trägt keine endgültige Dauer."""
    monkeypatch.setattr("bauauftrag.max_tokens", lambda text, modell: 1000)

    def _auftrag(*args, **kwargs):
        raise lmrest.AntwortUnbrauchbar("leere Antwort", ergebnis=None)

    monkeypatch.setattr("lmrest.auftrag", _auftrag)

    class _SitzungAttrappe:
        def __init__(self, url=None):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *a):
            return False
        def modell(self, m):
            return 0.0

    monkeypatch.setattr("lmsteuerung.Sitzung", _SitzungAttrappe)

    lauf = types.SimpleNamespace(modell="local-model", anbieter=None)
    v = bau._Versuch(3, None)
    v.teile = [["funktion_a"], ["funktion_b"]]

    with pytest.raises(bau.ZuLang):
        bau._teile(lauf, v, "Auftragstext", "http://127.0.0.1:9999")

    assert v.ende is not None
