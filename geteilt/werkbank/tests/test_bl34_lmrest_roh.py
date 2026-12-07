"""Abnahme K25, Stufe 2 (BL-34): Das Ergebnis trägt den Rohtext der Antwort vor dem Bereinigen (roh) und das Ende
des Denkens aus reasoning_content oder reasoning (denken, höchstens DENKEN_ENDE Zeichen), auch bei leerer Antwort.
Strom als Attrappe."""
import pytest

import lmrest
from attrappe_server import Attrappe, stueck

KURZ = {"prompt_tokens": 900, "completion_tokens": 30, "completion_tokens_details": {"reasoning_tokens": 7}}
SCHLUSS = "<" + "/think>"


def _strom(*deltas):
    return [stueck(d) for d in deltas] + [stueck({}, finish="stop"), stueck(usage=KURZ), b"data: [DONE]\n\n"]


def test_leere_antwort_traegt_rohtext_und_denken():
    roh = "KEIN FUND\n" + SCHLUSS
    with Attrappe("eigen", stuecke=_strom({"reasoning_content": "erst denken"}, {"content": roh})) as a:
        with pytest.raises(lmrest.AntwortUnbrauchbar, match="leere Antwort") as fehler:
            lmrest.auftrag(a.url, "m", "x")
    e = fehler.value.ergebnis
    assert e.roh == roh and e.denken == "erst denken"


def test_reasoning_und_brauchbare_antwort():
    with Attrappe("eigen", stuecke=_strom({"reasoning": "a"}, {"reasoning": "b"}, {"content": "KEIN FUND"})) as a:
        e = lmrest.auftrag(a.url, "m", "x")
    assert (e.text, e.roh, e.denken) == ("KEIN FUND", "KEIN FUND", "ab")


def test_nur_das_ende_des_denkens():
    lang = "x" * (lmrest.DENKEN_ENDE + 50) + "ENDE"
    with Attrappe("eigen", stuecke=_strom({"reasoning_content": lang}, {"content": "ok"})) as a:
        e = lmrest.auftrag(a.url, "m", "x")
    assert e.denken == lang[-lmrest.DENKEN_ENDE:] and e.denken.endswith("ENDE") and lmrest.DENKEN_ENDE == 2000
