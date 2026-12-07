"""HM-169: Eine unbrauchbare Antwort ohne Ergebnis steht unter fehler, unbrauchbar bleibt None, und die Reihe endet."""
import kartenlast
import lmrest
import lmsteuerung


def test_unbrauchbar_ohne_ergebnis_endet_die_reihe(monkeypatch):
    aufrufe = 0

    def auftrag(url, modell, text, max_tokens=None):
        nonlocal aufrufe
        aufrufe += 1
        if aufrufe == 1:
            raise lmrest.AntwortUnbrauchbar("Modell antwortet mit HTTP 500: kaputt", ergebnis=None)
        return type("Ergebnis", (), {
            "prompt_token": 27000,
            "ausgabe_token": 900,
            "einlesen_s": 1.0,
            "erzeugen_s": 2.0,
        })()

    monkeypatch.setattr(lmrest, "auftrag", auftrag)

    liste = kartenlast.anfragen("http://127.0.0.1:9", lmsteuerung.MODELL_TURBO, 60)

    assert len(liste) == 1
    assert liste[0]["fehler"] == "Modell antwortet mit HTTP 500: kaputt"
    assert liste[0]["unbrauchbar"] is None
