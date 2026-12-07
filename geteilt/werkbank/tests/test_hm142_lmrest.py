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


def test_nicht_dict_json_im_strom(monkeypatch, tmp_path):
    antwort = _StromAntwort([b"data: null\n", b"data: [DONE]\n"])
    monkeypatch.setattr("urllib.request.urlopen", lambda *a, **k: antwort)

    with pytest.raises(lmrest.AntwortUnbrauchbar):
        lmrest.auftrag("http://test", "model", "test")

    notizordner = Path(os.environ["WERKBANK_NOTIZEN"]) / "strom"
    dateien = list(notizordner.glob("*.md"))
    assert len(dateien) == 1
    text = dateien[0].read_text(encoding="utf-8")
    assert "Unbrauchbare Antwort" in text
    assert "model" in text
    assert "Token" in text
    assert "Dauer" in text
    assert "Zeilen des Stroms" in text
