"""HM-66: formfehler deckt genau die Regeln des Auftrags (Abkuerzungen, und/oder, Listen, Nummern, Hash)."""
import abschluss

SATZ = "Das ist ein Satz mit 3,68 USD und 24.000 Token. "


def test_abkuerzung_und_oder_sind_kein_fehler():
    assert abschluss.formfehler("Das ist gut. Es dauert 24/7. Wir bauen z. B. das. Ende.") == []
    assert abschluss.formfehler("Es geht und/oder nicht bei 50 km/h. Das z. B. gilt. Auch d. h. hier. Ende...") == []
    assert abschluss.formfehler("Ein Satz\u2026 noch einer. Und ein dritter. Und ein vierter.") == []


def test_echte_satzzahl_bleibt_grenze():
    assert abschluss.formfehler("Eins. Zwei z. B. so.") == ["S\u00e4tze: 2"]
    assert abschluss.formfehler(SATZ * 11) == ["S\u00e4tze: 11"]


def test_liste_wird_erkannt():
    assert abschluss.formfehler("- eins.\n- zwei.\n- drei.") == ["Liste"]
    assert abschluss.formfehler("1. eins.\n2) zwei.\n* drei.") == ["Liste"]


def test_pfad_nur_mit_name_und_endung_oder_laufwerk():
    assert abschluss.formfehler("Datei src/bau.py ge\u00e4ndert. " + SATZ * 2) == ["Pfad"]
    assert abschluss.formfehler("Ordner C:\\temp geleert. " + SATZ * 2) == ["Pfad"]


def test_nummer_und_hash_unabhaengig_von_schreibweise():
    assert abschluss.formfehler("Fund hm-59 und HM 60 und bl20. " + SATZ * 2) == ["Nummer"]
    assert abschluss.formfehler("Commit 31390E2 steht. " + SATZ * 2) == ["Hash"]
