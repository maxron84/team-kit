"""Abnahme K13, Stufe 5 (BL-19): Das lokale Modell schreibt einen Abnahmetest; bis zu drei Versuche,
jeder weitere bekommt die vorige Antwort und ihre Fehler. Ohne Karte: die Server-Attrappe."""
import abnahmetest
import abschluss
import bauauftrag
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

GUT = "import modul\n\n\ndef test_eins():\n    assert modul.f() == 1\n"
OHNE = "def test_a():\n    x = 1\n"
ANFRAGE = "Schreib den Abnahmetest.\n"


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _lauf(antworten):
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        erg = abnahmetest.test_schreiben(a.url, MODELL_TURBO, ANFRAGE)
        anfragen = list(a.anfragen)
    return erg, anfragen


def _text(anfrage):
    return anfrage["koerper"]["messages"][0]["content"][0]["text"]


def test_erster_versuch_in_form():
    erg, anfragen = _lauf([GUT])
    assert (erg["text"], erg["fehler"], erg["versuche"]) == (GUT, [], 1)
    assert (erg["prompt_token"], erg["ausgabe_token"], erg["denk_token"]) == (100, 20, 5)
    (anfrage,) = anfragen
    assert anfrage["koerper"]["model"] == MODELL_TURBO
    assert anfrage["koerper"]["max_tokens"] == bauauftrag.max_tokens(_text(anfrage), MODELL_TURBO)  # K25 (BL-34)
    assert _text(anfrage) == ANFRAGE


def test_antwort_im_codezaun():
    erg, anfragen = _lauf(["```python\n" + GUT + "```"])
    assert (erg["text"], erg["versuche"], len(anfragen)) == (GUT, 1, 1)


def test_zweiter_versuch_bekommt_antwort_und_fehler():
    erg, anfragen = _lauf([OHNE, GUT])
    assert (erg["text"], erg["versuche"], erg["prompt_token"]) == (GUT, 2, 200)
    assert _text(anfragen[1]) == abschluss.wiederholung_menschen(
        ANFRAGE, OHNE.strip(), ["Ohne Zusicherung: test_a"], MODELL_TURBO)


def test_drei_versuche_ohne_form():
    erg, anfragen = _lauf([OHNE] * 3)
    assert (erg["text"], erg["fehler"], erg["versuche"]) == (None, ["Ohne Zusicherung: test_a"], 3)
    assert len(anfragen) == 3 and erg["prompt_token"] == 300


def test_leere_antwort_zaehlt_als_versuch():
    erg, anfragen = _lauf(["", GUT])
    assert (erg["text"], erg["versuche"]) == (GUT, 2)
    assert _text(anfragen[1]) == abschluss.wiederholung_menschen(  # seit Welle S81 sagt sie, warum (Kit-BL-591)
        ANFRAGE, "", [abnahmetest.LEER_SATZ], MODELL_TURBO)
