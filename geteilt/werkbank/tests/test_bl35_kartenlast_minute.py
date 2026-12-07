"""Abnahme K28, Stufe 2 (Lücke aus K27): Die Kartenphase hält die Zeit. Jede Anfrage schickt max_tokens ANTWORT_TOKEN
(1024) statt eines Anteils am Fenster, die Aufgabe verlangt die Zahlen von 1 bis 20. Mit dem Tempo aus K27 (72K: 1886
Token/s einlesen und 39 schreiben, Turbo 1950 und 112) bleibt jede Anfrage unter einer Minute."""
import bauauftrag
import kartenlast
from attrappe_server import Attrappe, stueck
from modellwahl import MODELL_TURBO, MODELL_GROSS

USAGE = {"prompt_tokens": 27000, "completion_tokens": 90, "completion_tokens_details": {"reasoning_tokens": 10}}
GUT = [stueck({"content": "eins\nzwei"}), stueck({}, finish="stop"), stueck(usage=USAGE), b"data: [DONE]\n\n"]
TEMPO_K27 = {MODELL_TURBO: (1950, 112), MODELL_GROSS: (1886, 39)}


def test_antwort_hoechstens_1024_token():
    assert kartenlast.ANTWORT_TOKEN == 1024
    assert not hasattr(kartenlast, "ANTEIL_ANTWORT")


def test_jede_anfrage_schickt_1024():
    for modell in (MODELL_TURBO, MODELL_GROSS):
        with Attrappe("eigen", stuecke=GUT) as server:
            liste = kartenlast.anfragen(server.url, modell, -1.0)
            koerper = server.anfragen[0]["koerper"]
        assert len(liste) == 1 and liste[0]["fehler"] is None
        assert koerper["max_tokens"] == 1024 and koerper["model"] == modell


def test_aufgabe_bis_20():
    assert "von 1 bis 20 als Wörter" in kartenlast.FRAGE and "300" not in kartenlast.FRAGE
    assert kartenlast.auftrag_text(MODELL_GROSS, 1).endswith(kartenlast.FRAGE)


def test_unter_einer_minute_mit_dem_tempo_aus_k27():
    for modell, (lesen, schreiben) in TEMPO_K27.items():
        auftrag = bauauftrag.schaetze(kartenlast.auftrag_text(modell, 1))
        assert auftrag / lesen + kartenlast.ANTWORT_TOKEN / schreiben < 60, modell
