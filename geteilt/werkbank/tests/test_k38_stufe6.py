import planer


def test_naht_zeile_trägt_neue_form_modul_punkt_funktion():
    assert "naht: <modul>.<funktion>: <was sie zusichert, in ganzen Sätzen, mit jeder Bedingung>" in planer.FOKUS


def test_naht_zeile_trägt_nicht_mehr_alte_form_funktion():
    assert "naht: <Funktion>:" not in planer.FOKUS


def test_regeln_zeile_ergänzt_dateinamen_modul_py_in_aendern_oder_neu():
    assert ("mindestens eine, und der Dateiname "
            "<modul>.py steht in aendern oder neu einer Stufe;") in planer.FOKUS
