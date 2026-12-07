import json

import bausteine


def test_leerer_text():
    ergebnis = bausteine._zähl_json("")
    assert ergebnis == {"gesammelt": 0, "bestanden": 0, "gescheitert": 0, "fehler": 0, "uebersprungen": 0}


def test_einzelner_test_ohne_typ_feld():
    zeile = json.dumps({"type": "testDone", "result": "success"})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis == {"gesammelt": 1, "bestanden": 1, "gescheitert": 0, "fehler": 0, "uebersprungen": 0}


def test_ergebnis_failure_zählt_gescheitert():
    zeile = json.dumps({"type": "testDone", "result": "failure"})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 1
    assert ergebnis["gescheitert"] == 1
    assert ergebnis["bestanden"] == 0


def test_ergebnis_error_zählt_fehler():
    zeile = json.dumps({"type": "testDone", "result": "error"})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 1
    assert ergebnis["fehler"] == 1
    assert ergebnis["bestanden"] == 0


def test_skipped_zählt_uebersprungen():
    zeile = json.dumps({"type": "testDone", "skipped": True})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 1
    assert ergebnis["uebersprungen"] == 1
    assert ergebnis["bestanden"] == 0


def test_hidden_true_wird_nicht_ggezählt():
    zeile = json.dumps({"type": "testDone", "result": "success", "hidden": True})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis == {"gesammelt": 0, "bestanden": 0, "gescheitert": 0, "fehler": 0, "uebersprungen": 0}


def test_hidden_false_wird_ggezählt():
    zeile = json.dumps({"type": "testDone", "result": "success", "hidden": False})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 1
    assert ergebnis["bestanden"] == 1


def test_hidden_fehlt_wird_ggezählt():
    zeile = json.dumps({"type": "testDone", "result": "success"})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 1
    assert ergebnis["bestanden"] == 1


def test_nicht_json_zeile_wird_ignoriert():
    text = "kein json hier\n{ungenügend json"
    ergebnis = bausteine._zähl_json(text)
    assert ergebnis == {"gesammelt": 0, "bestanden": 0, "gescheitert": 0, "fehler": 0, "uebersprungen": 0}


def test_json_liste_wird_ignoriert():
    zeile = json.dumps([1, 2, 3])
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 0


def test_falscher_typ_wird_ignoriert():
    zeile = json.dumps({"type": "testStart", "result": "success"})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 0


def test_mehrere_ereignisse_mischung():
    zeilen = [
        json.dumps({"type": "testDone", "result": "success"}),
        json.dumps({"type": "testDone", "result": "failure"}),
        json.dumps({"type": "testDone", "result": "error"}),
        json.dumps({"type": "testDone", "skipped": True}),
        json.dumps({"type": "testDone", "result": "success", "hidden": True}),
    ]
    text = "\n".join(zeilen)
    ergebnis = bausteine._zähl_json(text)
    assert ergebnis["gesammelt"] == 4
    assert ergebnis["bestanden"] == 1
    assert ergebnis["gescheitert"] == 1
    assert ergebnis["fehler"] == 1
    assert ergebnis["uebersprungen"] == 1


def test_leere_zeilen_werden_ignoriert():
    text = "\n\n" + json.dumps({"type": "testDone", "result": "success"}) + "\n\n"
    ergebnis = bausteine._zähl_json(text)
    assert ergebnis["gesammelt"] == 1
    assert ergebnis["bestanden"] == 1


def test_rückgabe_hat_genau_fünf_schlüssel():
    ergebnis = bausteine._zähl_json("")
    assert set(ergebnis.keys()) == {"gesammelt", "bestanden", "gescheitert", "fehler", "uebersprungen"}


def test_json_ohne_typ_feld_wird_ignoriert():
    zeile = json.dumps({"result": "success"})
    ergebnis = bausteine._zähl_json(zeile)
    assert ergebnis["gesammelt"] == 0


def test_weitere_ereignis_typen_werden_ignoriert():
    zeilen = [
        json.dumps({"type": "suiteStart"}),
        json.dumps({"type": "testStart"}),
        json.dumps({"type": "print", "message": "Hallo"}),
    ]
    text = "\n".join(zeilen)
    ergebnis = bausteine._zähl_json(text)
    assert ergebnis["gesammelt"] == 0
