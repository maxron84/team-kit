import aushaertung


def test_naht_fehler_gueltig_eintrag():
    naehte = ["modul.funktion: alles passt"]
    staemme = ["modul"]
    assert aushaertung.naht_fehler(naehte, staemme) == []


def test_naht_fehler_leere_liste():
    assert aushaertung.naht_fehler([], ["modul"]) == []


def test_naht_fehler_kein_punkt():
    naehte = ["modulfunktion: text"]
    staemme = ["modul"]
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nicht in der Form modul.funktion: text" in fehler[0]


def test_naht_fehler_zwei_punkte():
    naehte = ["a.b.c: text"]
    staemme = ["a"]
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nicht in der Form modul.funktion: text" in fehler[0]


def test_naht_fehler_leerer_text():
    naehte = ["modul.funktion: "]
    staemme = ["modul"]
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nicht in der Form modul.funktion: text" in fehler[0]


def test_naht_fehler_kein_leerzeichen_nach_doppelpunkt():
    naehte = ["modul.funktion:text"]
    staemme = ["modul"]
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nicht in der Form modul.funktion: text" in fehler[0]


def test_naht_fehler_modul_nicht_in_staemme():
    naehte = ["anderes.funktion: text"]
    staemme = ["modul"]
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nennt keine Datei aus aendern oder neu einer Stufe" in fehler[0]


def test_naht_fehler_mehrerige_liste_teilweise_fehler():
    naehte = ["guter.ok: text", "fauler.text ohnPunkt"]
    staemme = ["guter"]
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nicht in der Form modul.funktion: text" in fehler[0]


def test_naht_fehler_mehrere_staemme():
    naehte = ["modul_a.fn1: text", "modul_b.fn2: text"]
    staemme = ["modul_a", "modul_b"]
    assert aushaertung.naht_fehler(naehte, staemme) == []


def test_naht_fehler_leere_staemme_liste():
    naehte = ["modul.funktion: text"]
    staemme = []
    fehler = aushaertung.naht_fehler(naehte, staemme)
    assert len(fehler) == 1
    assert "nennt keine Datei aus aendern oder neu einer Stufe" in fehler[0]
