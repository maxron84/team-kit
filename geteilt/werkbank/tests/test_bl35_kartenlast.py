"""Abnahme K27, Stufe 10 (BL-35): kartenlast baut je Anfrage einen eigenen Auftrag über 60 % des Fensters, schickt
Anfragen bis zum Ende der Zeit (die erste immer), mit 20 % des Fensters für die Antwort; unbrauchbar mit Ergebnis,
fehler ohne Ergebnis oder ohne Server, nach einem Fehler endet die Reihe. karte verteilt die Zeit auf die Modelle und
lädt jedes über die Sitzung. Das Tempo selbst prüft der Test nicht: Die Uhr unter Windows misst grob."""
import bauauftrag
import kartenlast
import lmsteuerung
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO, MODELL_GROSS

USAGE = {"prompt_tokens": 27000, "completion_tokens": 900, "completion_tokens_details": {"reasoning_tokens": 100}}
GUT = [stueck({"content": "eins\nzwei"}), stueck({}, finish="stop"), stueck(usage=USAGE), b"data: [DONE]\n\n"]
LEER = [stueck({}, finish="stop"), stueck(usage=USAGE), b"data: [DONE]\n\n"]


class Sitzung:
    def __init__(self, fehler_bei=None):
        self.geladen = []
        self.fehler_bei = fehler_bei

    def modell(self, schluessel):
        if schluessel == self.fehler_bei:
            raise lmsteuerung.LmStudioFehler("nicht ladbar")
        self.geladen.append(schluessel)
        return 1.5


def test_auftrag_text():
    for modell in (MODELL_TURBO, MODELL_GROSS):
        a, b = kartenlast.auftrag_text(modell, 1), kartenlast.auftrag_text(modell, 2)
        fenster = lmsteuerung.FENSTER[modell]
        assert a.startswith("Anfrage 1, ") and b.startswith("Anfrage 2, ") and a.endswith(kartenlast.FRAGE)
        assert 0.55 * fenster < bauauftrag.schaetze(a) <= 0.6 * fenster + 1
        assert a.split("\n", 1)[1] == b.split("\n", 1)[1]


def test_anfragen_bis_zum_ende():
    with Attrappe("eigen", stuecke=GUT) as server:
        liste = kartenlast.anfragen(server.url, MODELL_TURBO, 0.3)
        koerper = server.anfragen[0]["koerper"]
    assert len(liste) >= 1
    assert all(e["modell"] == MODELL_TURBO and e["unbrauchbar"] is None and e["fehler"] is None for e in liste)
    assert all(e["prompt_token"] == 27000 and e["ausgabe_token"] == 900 and e["von"] <= e["bis"] for e in liste)
    # K28: eine Antwort hat höchstens kartenlast.ANTWORT_TOKEN (1024)
    assert koerper["max_tokens"] == kartenlast.ANTWORT_TOKEN
    assert koerper["messages"][0]["content"][0]["text"].startswith("Anfrage 1, ")


def test_unbrauchbar_mit_ergebnis():
    # Das Ende liegt schon zurück: genau die erste Anfrage. Bei 0 s könnte die Uhr unter Windows (15,6 ms)
    # für die erste 0 s messen, dann folgte eine zweite (Halt vor Stufe 11).
    with Attrappe("eigen", stuecke=LEER) as server:
        liste = kartenlast.anfragen(server.url, MODELL_TURBO, -1.0)
    assert len(liste) == 1
    assert liste[0]["unbrauchbar"] == "leere Antwort" and liste[0]["fehler"] is None
    assert liste[0]["prompt_token"] == 27000


def test_fehler_endet_die_reihe():
    liste = kartenlast.anfragen("http://127.0.0.1:9", MODELL_TURBO, 30)
    assert len(liste) == 1 and liste[0]["fehler"] and liste[0]["prompt_token"] is None
    with Attrappe("http", status=500, text='{"error":"kaputt"}') as server:
        liste = kartenlast.anfragen(server.url, MODELL_TURBO, 30)
    assert len(liste) == 1 and "HTTP 500" in liste[0]["fehler"] and liste[0]["unbrauchbar"] is None
    assert liste[0]["prompt_token"] is None


def test_karte_laedt_jedes_modell():
    sitzung = Sitzung()
    with Attrappe("eigen", stuecke=GUT) as server:
        liste, laden, fehler = kartenlast.karte(server.url, sitzung, 0.4, (MODELL_TURBO, MODELL_GROSS))
    assert sitzung.geladen == [MODELL_TURBO, MODELL_GROSS] and laden == {MODELL_TURBO: 1.5, MODELL_GROSS: 1.5}
    assert fehler == [] and {e["modell"] for e in liste} == {MODELL_TURBO, MODELL_GROSS}


def test_karte_endet_beim_ladefehler():
    sitzung = Sitzung(fehler_bei=MODELL_GROSS)
    with Attrappe("eigen", stuecke=GUT) as server:
        liste, laden, fehler = kartenlast.karte(server.url, sitzung, 0.2, (MODELL_TURBO, MODELL_GROSS))
    assert fehler == [f"{MODELL_GROSS}: nicht ladbar"] and laden == {MODELL_TURBO: 1.5}
    assert liste and {e["modell"] for e in liste} == {MODELL_TURBO}
