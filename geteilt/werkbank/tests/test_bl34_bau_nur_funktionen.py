"""Abnahme K25, Stufe 5 (BL-34): Nennt der Auftrag funktion-Zeilen, scheitert ein Versuch, der in einer Datei aus
aendern etwas außerhalb dieser Funktionen ändert (import-Zeilen ausgenommen), mit dem Grund für den nächsten Versuch;
ohne funktion-Zeilen wie bisher. Modell, Abnahme und Tests sind Attrappen, unter tmp_path."""
from pathlib import Path
from types import SimpleNamespace

import pytest

import aenderung
import bau
from modellwahl import MODELL_TURBO

ALT = "import os\n\n\ndef f():\n    return 1\n\n\ndef g():\n    return 2\n"
ROT = {"code": 1, "gesammelt": 1}
GRUEN = {"code": 0, "ausgabe": "1 passed", "gesammelt": 1, "bestanden": 1, "gescheitert": 0, "fehler": 0,
         "uebersprungen": 0}


class _Halt(Exception):
    """Der Versuch kam bis vor den Commit."""


def _halt():
    raise _Halt


def _block(alt, neu):
    return f"datei: src/a.py\n<<<<<<< SEARCH\n{alt}\n=======\n{neu}\n>>>>>>> REPLACE\n"


def _versuch(tmp_path, monkeypatch, antwort, funktionen):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text(ALT, encoding="utf-8")
    monkeypatch.setattr(bau.lmrest, "auftrag",
                        lambda *a, **k: SimpleNamespace(text=antwort, ausgabe_token=1, stopgrund="stop"))
    monkeypatch.setattr(bau.bausteine, "abnahme", lambda wurzel, ziele, *_, **__: dict(GRUEN))
    # K40 Nachlauf (HM-239): _tests_der_aenderung nimmt auch den Stack am Ende; vorher wie nachher grün
    monkeypatch.setattr(bau, "_tests_der_aenderung", lambda wurzel, pfade, *_, **__: [])
    stand = aenderung.Stand()
    stand.vorher["src/a.py"] = ALT.encode("utf-8")
    lauf = SimpleNamespace(wurzel=Path(tmp_path), aendern=["src/a.py"], neu=[], ziele=["tests/test_neu.py"],
                           diff=lambda: "", fremd_bewegt=_halt, modell=MODELL_TURBO, modelle=[MODELL_TURBO],
                           stand=stand, auftrag=SimpleNamespace(funktionen=funktionen))
    return bau._versuch(lauf, bau._Versuch(1, None), "t", ROT, "u")


def test_aenderung_ausserhalb_scheitert(tmp_path, monkeypatch):
    with pytest.raises(bau._Gescheitert) as fehler:
        _versuch(tmp_path, monkeypatch, _block("    return 2", "    return 20"), ["f"])
    assert "außerhalb von funktion: f" in str(fehler.value) and "src/a.py" in str(fehler.value)


def test_genannte_funktion_und_import_gehen_durch(tmp_path, monkeypatch):
    antwort = _block("    return 1", "    return 10") + _block("import os", "import os\nimport sys")
    with pytest.raises(_Halt):
        _versuch(tmp_path, monkeypatch, antwort, ["f"])


def test_ohne_funktion_wie_bisher(tmp_path, monkeypatch):
    with pytest.raises(_Halt):
        _versuch(tmp_path, monkeypatch, _block("    return 2", "    return 20"), [])
