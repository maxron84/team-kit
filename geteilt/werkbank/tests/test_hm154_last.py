import os

import last


def test_hm154_orphanierteplatte(monkeypatch, tmp_path):
    """Wenn os.urandom zwischen mkstemp und try/finally einen Fehler wirft, bleibt die Datei nicht zurück."""

    def fehlerhaft(*args, **kwargs):
        raise OSError("simulated")

    monkeypatch.setattr(os, "urandom", fehlerhaft)

    try:
        last.platte(1, ordner=str(tmp_path))
    except OSError:
        pass

    rest = list(tmp_path.glob("werkbank-platte-*"))
    assert not rest
