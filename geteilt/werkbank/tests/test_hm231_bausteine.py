import json

import pytest

import bausteine


def test_zahl_json_flutter_machine(tmp_path, monkeypatch):
    """_zähl_json erkennt Flutter-Machine-Format (HM-231): Die Schlüssel gesammelt, bestanden,
    gescheitert, fehler, uebersprungen spiegeln die durchgeführten Tests wider. Seit Welle S92 über den Stack dart:
    flutter fährt pytest (Kit-BL-396)."""
    zeilen = [
        {"event": "testStart", "test": {"name": "test one", "suite": {"id": 1, "name": "suite"}}},
        {"event": "testDone", "id": "1", "result": "success", "hidden": False},
        {"event": "testDone", "id": "2", "result": "failure", "hidden": False},
        {"event": "testDone", "id": "3", "result": "error", "hidden": False},
        {"event": "testDone", "id": "4", "skipped": True, "hidden": False},
        {"event": "done"},
    ]
    ausgabe = "\n".join(json.dumps(z) for z in zeilen)

    def pruefe(wurzel, befehl, frist_s, rein=True):
        return 0, ausgabe, 0.1

    monkeypatch.setattr(bausteine, "pruefe", pruefe)

    ergebnis = bausteine.abnahme(tmp_path, ["test/"], stack="dart")

    assert ergebnis["gesammelt"] == 4
    assert ergebnis["bestanden"] == 1
    assert ergebnis["gescheitert"] == 1
    assert ergebnis["fehler"] == 1
    assert ergebnis["uebersprungen"] == 1
