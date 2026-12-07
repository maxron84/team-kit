"""Abnahme K30, Stufe 10 (Lücke aus K29, Entscheid des Owners Nr. 4): frank.attrappen nennt jede Funktion aus dem Fund,
die ein Test durch eine Attrappe ersetzt: aus dem Ort des Fixes (Datei und Name) oder als modul.name in Backticks in
der Realität. Andere Attrappen und die Schnittstellen zu LM Studio zählen nicht. Reine Funktion."""
import frank

BLOCK = ("- **Status**: an Frank übergeben\n"
         "- **Realität**: `frank._urteil(erg)` lässt Code 0 durch; `lmsteuerung.Sitzung` und `pruefen` laufen.\n"
         "- **Ort des Fixes**: `src/axel.py` (`pruefer`)\n"
         "- **Reproducer-Test**: `tests/test_hm7_x.py`\n")


def _test(*zeilen):
    return "import axel\nimport frank\nimport lmsteuerung\n\n\ndef test_x(monkeypatch):\n" + "".join(
        f"    {z}\n" for z in zeilen) + "    assert False\n"


def test_funktion_aus_der_realitaet():
    test = _test('monkeypatch.setattr(frank, "_urteil", lambda erg: None)',
                 'monkeypatch.setattr(frank, "_laufen", lambda *a: {})')
    assert frank.attrappen(test, BLOCK) == ["frank._urteil"]


def test_funktion_aus_dem_ort_auch_als_text():
    assert frank.attrappen(_test('monkeypatch.setattr("axel.pruefer", lambda *a: None)'), BLOCK) == ["axel.pruefer"]
    assert frank.attrappen(_test('setattr(axel, "pruefer", None)'), BLOCK) == ["axel.pruefer"]


def test_was_nicht_zaehlt():
    assert frank.attrappen(_test('monkeypatch.setattr(lmsteuerung, "Sitzung", object)'), BLOCK) == []
    assert frank.attrappen(_test('monkeypatch.setattr(frank, "pruefer", None)'), BLOCK) == []
    assert frank.attrappen(_test('monkeypatch.setattr(frank, "_urteil", None)'), "") == []
    assert frank.attrappen("def test_x(:\n", BLOCK) == []


def test_grund_fuer_den_testschreiber():
    assert frank.ATTRAPPE.startswith("Der Test ersetzt eine Funktion aus dem Fund durch eine Attrappe")
    assert ("lmrest", "auftrag") in frank.FREIE_ATTRAPPEN and ("lmsteuerung", "Sitzung") in frank.FREIE_ATTRAPPEN
