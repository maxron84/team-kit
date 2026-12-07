import benchmark


def test_vergleich_jetzt_nur_endliche_oder_none():
    kennzahlen = {
        "geloest": 3,
        "minuten": float("nan"),
        "einlesen": 1.0,
        "schreiben": 2.0,
        "token_je_geloeste": 100,
        "wh_je_geloeste": 0.1,
        "cent_je_geloeste": 0.04,
    }
    zeilen = benchmark.vergleich("kurz", "m", kennzahlen, [])
    minuten_zeile = next(z for z in zeilen if z[0] == "minuten")
    assert minuten_zeile[1] is None
