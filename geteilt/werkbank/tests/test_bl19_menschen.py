"""Abnahme K12, Stufe 8 (BL-19): Das lokale Modell schreibt den Text „Für Menschen“; bis zu drei
Versuche, jeder weitere bekommt den vorigen Text und seine Fehler. Ohne Karte: die Server-Attrappe."""
import abschluss
import bauauftrag
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO

GUT = ("Die Frage war, ob lange Testausgaben kürzer werden können. Das Programm fasst Wiederholungen "
       "jetzt zusammen. Beide großen Aufgaben passen nun. Die Prüfer kosteten wenig.")
OHNE_FORM = "Commit 3738998ab ist gebaut. Das ist gut. Mehr nicht."
ANFRAGE = abschluss.auftrag_menschen("Thema", "Auftrag", "| T |", "1. Abnahme und Qualitäts-Gates:\nja")


def _strom(text):
    return [stueck({"content": text}), stueck({}, finish="stop"),
            stueck(usage={"prompt_tokens": 100, "completion_tokens": 20,
                          "completion_tokens_details": {"reasoning_tokens": 5}}),
            b"data: [DONE]\n\n"]


def _lauf(antworten):
    with Attrappe("drehbuch", drehbuch=[_strom(t) for t in antworten]) as a:
        erg = abschluss.menschen(a.url, MODELL_TURBO, ANFRAGE)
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


def test_zweiter_versuch_bekommt_text_und_fehler():
    erg, anfragen = _lauf([OHNE_FORM, GUT])
    assert (erg["text"], erg["versuche"], erg["prompt_token"]) == (GUT, 2, 200)
    assert _text(anfragen[1]) == abschluss.wiederholung_menschen(ANFRAGE, OHNE_FORM, ["Hash"])


def test_drei_versuche_ohne_form():
    erg, anfragen = _lauf([OHNE_FORM] * 3)
    assert (erg["text"], erg["fehler"], erg["versuche"]) == (None, ["Hash"], 3)
    assert len(anfragen) == 3 and erg["prompt_token"] == 300


def test_leere_antwort_zaehlt_als_versuch():
    erg, anfragen = _lauf(["", GUT])
    assert (erg["text"], erg["versuche"]) == (GUT, 2)
    assert _text(anfragen[1]) == abschluss.wiederholung_menschen(ANFRAGE, "", ["Antwort unbrauchbar"])
