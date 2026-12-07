"""Abnahme K26, Stufe 5: strom_notiz legt zu einer unbrauchbaren Antwort eine Notiz unter <Notizordner>/strom/ an:
Grund, Modell, Endgrund, ob der Strom bis [DONE] kam, Token, Dauer und die letzten STROM_ENDE Zeilen des Stroms, je
höchstens ZEILE_ENDE Zeichen; zwei Notizen, zwei Dateien; ohne Schreibrecht None. Notizordner aus tests/conftest.py."""
import os
from pathlib import Path

import lmrest

USAGE = {"prompt_tokens": 900, "completion_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 7}}


def test_notiz_mit_endgrund_token_und_letzten_zeilen():
    zeilen = [f"data: {k}" for k in range(25)] + ["x" * 400]
    pfad = lmrest.strom_notiz("m1", "leere Antwort", "stop", USAGE, zeilen, 12.34, True)
    assert pfad.parent == Path(os.environ["WERKBANK_NOTIZEN"]) / "strom"
    text = pfad.read_text(encoding="utf-8")
    assert text.startswith("# Unbrauchbare Antwort: leere Antwort\n\n- Modell: m1\n- Endgrund: stop\n")
    assert "- Strom bis [DONE]: ja\n" in text
    assert "- Token: prompt 900, ausgabe 30, denken 7\n" in text and "- Dauer: 12.3 s\n" in text
    assert lmrest.STROM_ENDE == 20 and lmrest.ZEILE_ENDE == 300
    assert "## Letzte 20 Zeilen des Stroms\n" in text
    assert "    data: 6\n" in text and "    data: 5\n" not in text
    assert ("    " + "x" * 300 + "\n") in text and "x" * 301 not in text


def test_ohne_endgrund_und_ohne_usage():
    pfad = lmrest.strom_notiz("m1", "Strom endet ohne [DONE]", None, [], ["data: a"], 1.0, False)
    text = pfad.read_text(encoding="utf-8")
    assert "- Endgrund: -\n" in text and "- Strom bis [DONE]: nein\n" in text
    assert "- Token: prompt -, ausgabe -, denken -\n" in text
    assert "## Letzte 1 Zeilen des Stroms\n\n    data: a\n" in text


def test_zwei_notizen_zwei_dateien_und_ohne_schreibrecht_none(tmp_path, monkeypatch):
    a = lmrest.strom_notiz("m", "g", "stop", {}, [], 0.0, True)
    b = lmrest.strom_notiz("m", "g", "stop", {}, [], 0.0, True)
    assert a != b and a.is_file() and b.is_file()
    datei = tmp_path / "eine-datei"
    datei.write_text("x", encoding="utf-8")
    monkeypatch.setenv("WERKBANK_NOTIZEN", str(datei))
    assert lmrest.strom_notiz("m", "g", "stop", {}, [], 0.0, True) is None
