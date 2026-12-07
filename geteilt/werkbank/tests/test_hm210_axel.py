import os
from pathlib import Path
from unittest.mock import MagicMock

import abnahmetest
import axel
import bauauftrag


def test_hm210_protokoll_je_runde_eine_zeile(tmp_path, monkeypatch):
    """Je Runde steht eine Zeile im Protokoll: In Runde 2 liefert modell_fuer None,
    aber die Protokollzeile wird trotzdem geschrieben."""
    wurzel = tmp_path / "repo"
    wurzel.mkdir()
    notizen = Path(os.environ["WERKBANK_NOTIZEN"])
    notizen.mkdir(parents=True, exist_ok=True)

    sitzung = MagicMock()

    monkeypatch.setattr(abnahmetest, "anfrage_test", lambda *a, **k: "test text")

    def test_schreiben(*a, **k):
        return {
            "text": "",
            "fehler": ["Prüfung fehlgeschlagen"],
            "versuche": 1,
            "prompt_token": 10,
            "ausgabe_token": 5,
            "denk_token": 0,
            "einlesen_s": 1.0,
            "erzeugen_s": 2.0,
        }
    monkeypatch.setattr(abnahmetest, "test_schreiben", test_schreiben)

    aufrufe = {"n": 0}

    def modell_fuer(text):
        aufrufe["n"] += 1
        return "small-model" if aufrufe["n"] == 1 else None
    monkeypatch.setattr(bauauftrag, "modell_fuer", modell_fuer)

    monkeypatch.setattr(axel, "pruefer", lambda *a, **k: (lambda test: [], {}))

    f = {"hm": "HM-210", "block": "test", "titel": "Test", "dateien": ["src/axel.py"]}
    auftrag = MagicMock()
    auftrag.abnahme = [MagicMock(ziel="tests/test_hm210_axel.py")]
    auftrag.aendern = ["src/axel.py"]
    auftrag.neu = "tests/test_hm210_axel.py"
    auftrag.plan = "plans/hm-210.md"
    auftrag.aufgabe = "Test schreiben"

    akte = {"ursache": "Test", "test": "tests/test_hm210_axel.py",
            "grund": "Test fehlerhaft", "warum": "-", "plan": "1. fix"}

    liste = [(1, "antwort", "ausgabe")]

    axel.neuer_test(str(wurzel), "http://test", sitzung, f, auftrag, akte, "", liste)

    zeilen = []
    for pfad in sorted(notizen.rglob("*")):
        if pfad.is_file():
            zeilen.extend(pfad.read_text(encoding="utf-8").strip().splitlines())
    assert len(zeilen) == 2
