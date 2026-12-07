import frank


def test_attrappen_string_ziel_setattr():
    test_quelle = (
        "import monkeypatch\n"
        "def test_f(monkeypatch):\n"
        "    monkeypatch.setattr(\"mymodul\", \"funktionsname\", lambda *a: None)\n"
        "    assert 1 == 1\n"
    )
    block = (
        "- **Ort des Fixes**: `src/mymodul.py` – `funktionsname`\n"
        "- **Realität**: `mymodul.funktionsname` wirft `ValueError`"
    )
    ergebnis = frank.attrappen(test_quelle, block)
    assert ergebnis == ["mymodul.funktionsname"]
