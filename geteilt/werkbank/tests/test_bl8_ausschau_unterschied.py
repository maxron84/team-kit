"""Abnahme K18, Stufe 5 (BL-8): der Unterschied zum vorhandenen Modell der Art, nur Fakten: Fenster, Datei,
Bild, Lizenz, Alter. Fuer Decision gibt es kein vorhandenes Modell."""
from datetime import date

import ausschau


def _zeile(**felder):
    z = {"quelle": "HF", "modell": "a/b", "neu": date(2026, 10, 26), "parameter": None, "fenster": 128000,
         "datei": 1099627104, "bild": False, "art": "Sprache", "lizenz": "mit", "de": False, "hf": None}
    z.update(felder)
    return z


def test_vorhandene_modelle():
    assert ausschau.VORHANDEN["Sprache"] == {"fenster": 262144, "datei": 12120016960, "bild": True,
                                              "lizenz": "apache-2.0", "neu": date(2026, 8, 28)}
    assert (ausschau.VORHANDEN["Embedding"]["fenster"], ausschau.VORHANDEN["Embedding"]["datei"]) == (2048, 84000000)
    assert "Decision" not in ausschau.VORHANDEN


def test_unterschied_sprache():
    assert ausschau.unterschied(_zeile()) == \
        "Fenster 128.000 statt 262.144; Datei 1,1 GB statt 12,1 GB; ohne Bild; Lizenz mit; neuer"
    gleich = _zeile(fenster=262144, datei=12120016960, bild=True, lizenz="apache-2.0", neu=date(2026, 8, 28))
    assert ausschau.unterschied(gleich) == "wie vorhanden"
    alt = _zeile(fenster=None, datei=None, lizenz=None, neu=date(2026, 1, 2), bild=True, quelle="OR")
    assert ausschau.unterschied(alt) == "Fenster unbekannt; Datei unbekannt; Lizenz unbekannt; älter"


def test_unterschied_embedding_und_decision():
    assert ausschau.unterschied(_zeile(art="Embedding", fenster=8192, datei=312000000, neu=None)) == \
        "Fenster 8.192 statt 2.048; Datei 312 MB statt 84 MB"
    assert ausschau.unterschied(_zeile(art="Decision")) == "kein vorhandenes Modell dieser Art"
