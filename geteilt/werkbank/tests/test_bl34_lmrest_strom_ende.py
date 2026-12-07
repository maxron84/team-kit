"""Abnahme K26, Stufe 6: Ist die Antwort leer, abgeschnitten oder endet der Strom ohne [DONE], legt auftrag eine Notiz
über strom_notiz an (Endgrund, Token, die letzten Zeilen samt [DONE]); eine brauchbare Antwort legt keine an. Strom
als Attrappe, Notizordner aus tests/conftest.py."""
import os
from pathlib import Path

import pytest

import lmrest
from attrappe_server import Attrappe, stueck

KURZ = {"prompt_tokens": 900, "completion_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 7}}


def _strom(*deltas, finish="stop"):
    return [stueck(d) for d in deltas] + [stueck({}, finish=finish), stueck(usage=KURZ), b"data: [DONE]\n\n"]


def _notizen():
    ordner = Path(os.environ["WERKBANK_NOTIZEN"]) / "strom"
    return sorted(ordner.glob("*.md")) if ordner.is_dir() else []


def test_leere_antwort_legt_notiz_an():
    with Attrappe("eigen", stuecke=_strom({"reasoning_content": "denke"})) as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="leere Antwort"):
            lmrest.auftrag(a.url, "m1", "x")
    notizen = _notizen()
    assert len(notizen) == 1
    text = notizen[0].read_text(encoding="utf-8")
    assert "- Modell: m1\n- Endgrund: stop\n- Strom bis [DONE]: ja\n" in text
    assert "- Token: prompt 900, ausgabe 30, denken 7\n" in text
    assert "    data: [DONE]\n" in text and "denke" in text


def test_abgeschnitten_legt_notiz_an():
    with Attrappe("eigen", stuecke=_strom({"content": "halb"}, finish="length")) as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="abgeschnitten"):
            lmrest.auftrag(a.url, "m1", "x")
    notizen = _notizen()
    assert len(notizen) == 1 and "- Endgrund: length\n" in notizen[0].read_text(encoding="utf-8")


def test_ohne_done_legt_notiz_an():
    with Attrappe("eigen", stuecke=[stueck({"content": "a"})]) as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="ohne"):
            lmrest.auftrag(a.url, "m1", "x")
    notizen = _notizen()
    assert len(notizen) == 1 and "- Strom bis [DONE]: nein\n" in notizen[0].read_text(encoding="utf-8")


def test_brauchbare_antwort_ohne_notiz():
    with Attrappe("eigen", stuecke=_strom({"content": "KEIN FUND"})) as a:
        assert lmrest.auftrag(a.url, "m1", "x").text == "KEIN FUND"
    assert _notizen() == []
