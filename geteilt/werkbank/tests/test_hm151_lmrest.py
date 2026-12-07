import os
from pathlib import Path

import pytest

import lmrest


class _StromAntwort:
    def __init__(self, zeilen):
        self._zeilen = zeilen

    def __iter__(self):
        return iter(self._zeilen)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _strom(zeilen, monkeypatch):
    antwort = _StromAntwort(zeilen)
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: antwort)


def _notizen():
    return list((Path(os.environ["WERKBANK_NOTIZEN"]) / "strom").glob("*.md"))


def test_usage_als_liste_bricht_ab(monkeypatch):
    _strom([b'data: {"choices": [], "usage": [1]}\n', b"data: [DONE]\n"], monkeypatch)
    with pytest.raises(lmrest.AntwortUnbrauchbar):
        lmrest.auftrag("http://test", "model", "test")
    assert len(_notizen()) == 1


def test_choices_eintrag_nicht_dict_bricht_ab(monkeypatch):
    _strom([b'data: {"choices": [1]}\n', b"data: [DONE]\n"], monkeypatch)
    with pytest.raises(lmrest.AntwortUnbrauchbar):
        lmrest.auftrag("http://test", "model", "test")
    assert len(_notizen()) == 1


def test_delta_nicht_dict_bricht_ab(monkeypatch):
    _strom([b'data: {"choices": [{"delta": "x"}]}\n', b"data: [DONE]\n"], monkeypatch)
    with pytest.raises(lmrest.AntwortUnbrauchbar):
        lmrest.auftrag("http://test", "model", "test")
    assert len(_notizen()) == 1


def test_usage_als_objekt_liefert_ergebnis(monkeypatch):
    _strom(
        [
            b'data: {"choices": [{"delta": {"content": "Hallo"}}]}\n',
            b'data: {"choices": [], "usage": {"prompt_tokens": 10, "completion_tokens": 5}}\n',
            b"data: [DONE]\n",
        ],
        monkeypatch,
    )
    ergebnis = lmrest.auftrag("http://test", "model", "test")
    assert ergebnis.prompt_token == 10
    assert ergebnis.ausgabe_token == 5
