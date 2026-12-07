"""Abnahme K31, Stufe 18: fragen fragt das 72K bis zu dreimal: Eine unbrauchbare Antwort und eine nicht in Form zählen
als Versuch, die nächste Anfrage trägt den vorigen Text und die Fehler; je Anfrage eine Zeile im Protokoll (art plan).
Nach drei Versuchen ohne Form: (None, Fehler)."""
from types import SimpleNamespace

import lmrest
import planer
import protokoll


def _erg(text):
    return SimpleNamespace(text=text, prompt_token=10, ausgabe_token=5, denk_token=1, einlesen_s=0.5, erzeugen_s=1.0)


def _lesen(text):
    if text != "gut":
        raise planer.NichtInForm(f"nicht gut: {text}")
    return "WERT"


def test_dritter_versuch_gilt(tmp_path, monkeypatch):
    anfragen, antworten = [], [lmrest.AntwortUnbrauchbar("leer"), _erg("schlecht"), _erg("gut")]

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        anfragen.append((modell, text, denkstufe))
        antwort = antworten.pop(0)
        if isinstance(antwort, Exception):
            raise antwort
        return antwort

    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    assert planer.fragen("http://x", "ANFRAGE", _lesen, tmp_path, "plans/p.md#schnitt") == ("WERT", [])
    assert [m for m, _, _ in anfragen] == [planer.MODELL] * 3 and anfragen[0][1:] == ("ANFRAGE", "medium")
    assert "=== DEIN VORIGER TEXT ===\nschlecht" in anfragen[2][1] and "nicht gut: schlecht" in anfragen[2][1]
    zeilen = protokoll.lies(tmp_path)
    assert [(z["art"], z["quelle"], z["versuch"], z["ergebnis"]) for z in zeilen] == [
        ("plan", "plans/p.md#schnitt", 1, "fehler"), ("plan", "plans/p.md#schnitt", 2, "fehler"),
        ("plan", "plans/p.md#schnitt", 3, "ok")]
    assert zeilen[2]["prompt_token"] == 10 and zeilen[0]["prompt_token"] is None and zeilen[0]["exit"] == 6


def test_nach_drei_versuchen_none(tmp_path, monkeypatch):
    monkeypatch.setattr(lmrest, "auftrag", lambda *a, **k: _erg("schlecht"))
    assert planer.fragen("http://x", "ANFRAGE", _lesen, tmp_path, "q") == (None, ["nicht gut: schlecht"])
    assert len(protokoll.lies(tmp_path)) == 3
