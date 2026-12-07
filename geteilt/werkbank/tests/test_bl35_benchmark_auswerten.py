"""Abnahme K28, Stufe 12 (BL-35): wh rechnet die Energie der Karte aus den Proben des Messkerns; auswerten liefert je
Modell gelöst, zu groß, Zeit, Token in allen Formen, Tempo, leere und abgeschnittene Antworten, Wh und Cent je
gelöster Aufgabe; ohne Messung oder ohne gelöste Aufgabe None."""
import benchmark


def _probe(leistung):
    return {"leistung": leistung, "temperatur": 60.0, "takt": 2700.0, "auslastung": 99.0, "speicher": 15000.0,
            "speicher_gesamt": 16303.0, "leistungsgrenze": False, "strombremse": False, "hitze": False}


def test_wh_aus_den_proben():
    proben = [(0.0, _probe(300.0)), (10.0, _probe(200.0)), (20.0, _probe(100.0)), (99.0, _probe(999.0))]
    assert benchmark.wh(proben, 0.0, 36.0) == 2.0
    assert benchmark.wh([], 0.0, 36.0) is None
    assert benchmark.wh([(0.0, _probe(None))], 0.0, 36.0) is None


def _zeile(exit, sekunden, prompt, ausgabe, denk, einlesen, erzeugen, versuche, leer=0, ab=0, wh=1.0, zu_gross=False):
    return {"exit": exit, "sekunden": sekunden, "prompt_token": prompt, "ausgabe_token": ausgabe, "denk_token": denk,
            "einlesen_s": einlesen, "erzeugen_s": erzeugen, "versuche": versuche, "leer": leer, "abgeschnitten": ab,
            "wh": wh, "zu_gross": zu_gross}


def test_auswerten():
    zeilen = [_zeile(0, 60.0, 10000, 1000, 400, 5.0, 10.0, 1, wh=2.0),
              _zeile(0, 120.0, 20000, 3000, 600, 10.0, 40.0, 2, leer=1, wh=3.0),
              _zeile(6, 180.0, 30000, 1000, 1000, 15.0, 10.0, 3, ab=2, wh=5.0),
              _zeile(3, 0.0, 0, 0, 0, 0, 0, 0, wh=0.0, zu_gross=True)]
    k = benchmark.auswerten(zeilen, 0.35)
    assert (k["aufgaben"], k["geloest"], k["zu_gross"], k["versuche"], k["minuten"]) == (4, 2, 1, 6, 6.0)
    assert (k["auftrag"], k["ausgabe"], k["denken"], k["denkanteil"]) == (60000, 5000, 2000, 40.0)
    assert k["token_je_geloeste"] == 32500
    assert (k["einlesen"], k["schreiben"], k["erstes_stueck"]) == (2000.0, 83.3, 5.0)
    assert (k["leer"], k["abgeschnitten"]) == (1, 2)
    assert (k["wh"], k["wh_je_geloeste"], k["cent_je_geloeste"]) == (10.0, 5.0, 0.175)


def test_ohne_messung_und_ohne_geloeste():
    k = benchmark.auswerten([_zeile(6, 60.0, 100, 10, 0, 1.0, 1.0, 3, wh=None)], 0.35)
    assert k["geloest"] == 0 and k["wh"] is None
    assert k["wh_je_geloeste"] is None and k["cent_je_geloeste"] is None and k["token_je_geloeste"] is None
    assert benchmark.auswerten([], 0.35)["aufgaben"] == 0
