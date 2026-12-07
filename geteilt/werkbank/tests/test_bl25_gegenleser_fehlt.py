"""Abnahme K22, Stufe 3 (BL-25): Der Gegenleser kann eine fehlende Zusage melden (fehlt: "Zitat" Grund), nur mit
wörtlichem Zitat aus der Aufgabe; seine Vorlage ist wählbar, ohne Angabe bleibt alles wie bisher."""
import abnahmetest

AUFGABE = "Erwartung: frank entfernt nur die Marken der Tests, die der Fund nennt, und endet mit Exit 3."
TEST = "def test_marken():\n    assert True\n"


def test_fehlt_mit_zitat_ist_ein_einwand():
    antwort = 'fehlt: "endet mit Exit 3" kein assert prüft den Exit-Code'
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == [
        'fehlt: "endet mit Exit 3" kein assert prüft den Exit-Code']


def test_fehlt_mit_typografischen_zeichen_und_spiegelstrich():
    antwort = "- fehlt: „endet mit Exit 3“ Exit-Code fehlt"
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == ['fehlt: "endet mit Exit 3" Exit-Code fehlt']


def test_fehlt_ohne_belegtes_zitat_zaehlt_nicht():
    antwort = 'fehlt: "loescht alle Dateien" erfunden\nfehlt: "Exit 3" zu kurz\nfehlt: ohne Zitat'
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == []


def test_bisherige_einwaende_bleiben():
    antwort = 'test_marken: "entfernt nur die Marken" verlangt mehr\nOK'
    assert abnahmetest.einwaende(antwort, TEST, AUFGABE) == ['test_marken: "entfernt nur die Marken" verlangt mehr']


def test_vorlage_des_gegenlesers_waehlbar():
    eigene = abnahmetest.anfrage_gegenleser(AUFGABE, TEST, "EIGENER GEGENLESER")
    assert eigene.startswith("EIGENER GEGENLESER\n\n=== AUFGABE ===\n" + AUFGABE)
    assert abnahmetest.anfrage_gegenleser(AUFGABE, TEST).startswith(abnahmetest.AUFTRAG_GEGENLESER + "\n\n")
