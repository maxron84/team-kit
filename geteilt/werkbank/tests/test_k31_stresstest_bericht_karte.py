"""Abnahme K31, Stufe 3: Der Bericht nennt unter Komponenten, Minuten und Maßstab die Karte aus kopf und den Maßstab
ihrer Kartenwerte, den ersten Lauf derselben Karte; ohne karte unbekannt, ohne erster_karte ist dieser Lauf der erste
dieser Karte. Die Zeile Komponenten bleibt."""
import stresstest

KOPF = {"zeit": "2026-11-10T20:00:00+01:00", "komponenten": ["karte"], "minuten": 20,
        "erster": "2026-11-07T17:53:10+01:00", "lage": [("Werkbank-Lauf", "keiner", "")]}


def test_karte_mit_erstem_lauf_dieser_karte():
    kopf = dict(KOPF, karte="NVIDIA GeForce RTX 5060 Ti", erster_karte="2026-11-09T23:40:26+01:00")
    zeilen = stresstest.bericht(kopf, [], [], [], None).split("\n")
    i = zeilen.index("Komponenten: karte; 20 Minuten; Maßstab: erster Lauf 2026-11-07T17:53:10+01:00")
    assert zeilen[i + 2] == ("Karte: NVIDIA GeForce RTX 5060 Ti; Maßstab der Kartenwerte: erster Lauf dieser Karte "
                             "2026-11-09T23:40:26+01:00")


def test_ohne_karte():
    zeilen = stresstest.bericht(KOPF, [], [], [], None).split("\n")
    assert "Karte: unbekannt; Maßstab der Kartenwerte: dieser Lauf ist der erste dieser Karte" in zeilen
    assert zeilen[0] == "# Stresstest 2026-11-10T20:00:00+01:00: GRÜN"
