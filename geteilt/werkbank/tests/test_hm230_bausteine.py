import bausteine


def test_hidden_truthy_wird_nicht_gesammelt():
    """Ein testDone-Ereignis, dessen hidden-Feld einen wahreren Wert trägt (1), wird nicht gezählt."""
    zeile = '{"type": "testDone", "hidden": 1, "result": "success"}\n'
    zahlen = bausteine._zähl_json(zeile)
    assert zahlen["gesammelt"] == 0
