import abnahmetest


def _test_code():
    return "def test_foo():\n    assert True\n"


def _aufgabe():
    return 'Die Aufgabe lautet: "Die Datei bleibt unverändert" muss geprüft werden.'


def test_fehlt_kleine_guillemets():
    """fehlt: «…» ergibt einen Einwand."""
    antwort = 'fehlt: «Die Datei bleibt unverändert» kein assert'
    ergebnis = abnahmetest.einwaende(antwort, _test_code(), _aufgabe())
    assert len(ergebnis) == 1


def test_fehlt_große_guillemets():
    """fehlt: »…« ergibt einen Einwand."""
    antwort = 'fehlt: »Die Datei bleibt unverändert« kein assert'
    ergebnis = abnahmetest.einwaende(antwort, _test_code(), _aufgabe())
    assert len(ergebnis) == 1


def test_fehlt_großschreibung():
    """Fehlt: (groß) ergibt einen Einwand."""
    antwort = 'Fehlt: "Die Datei bleibt unverändert" kein assert'
    ergebnis = abnahmetest.einwaende(antwort, _test_code(), _aufgabe())
    assert len(ergebnis) == 1
