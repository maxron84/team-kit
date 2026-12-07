import pytest

import aushaertung
import planer


def _fokus_text(*zeilen):
    """Ein Antworttext mit genau einem Fokus-Zaun aus den gegebenen Zeilen."""
    return "```fokus\n" + "\n".join(zeilen) + "\n```\n"


def test_ohne_schnitt_unchanged():
    """Ohne schnitt-Argument (oder schnitt=None) bleibt das Verhalten wie zuvor."""
    text = _fokus_text("naht: foo: prüft etwas", "bewusst: bar", "marv: baz")
    assert planer.fokus_lesen(text) == ["naht: foo: prüft etwas", "bewusst: bar", "marv: baz"]


def test_schnitt_none_gleiche_ergebnis():
    """schnitt=None verhält sich identisch zu fehlendem schnitt."""
    text = _fokus_text("naht: foo: prüft etwas")
    assert planer.fokus_lesen(text, schnitt=None) == ["naht: foo: prüft etwas"]


def test_mit_schnitt_ruft_naht_fehler(monkeypatch):
    """Mit schnitt wird aushaertung.naht_fehler(naehte, staemme) aufgerufen."""
    aufgerufen = []
    monkeypatch.setattr(
        aushaertung, "naht_fehler",
        lambda naehte, staemme: aufgerufen.append((naehte, staemme)) or []
    )
    text = _fokus_text("naht: planer: prüft das", "bewusst: ok")
    schnitt = [{"datei": "src/planer.py", "neu": False, "nr": 1,
                "titel": "T", "funktionen": [], "inhalt": "I"}]
    planer.fokus_lesen(text, schnitt=schnitt)
    assert aufgerufen == [(["planer: prüft das"], {"planer"})]


def test_naht_fehler_meldungen_kommen_in_nichtinform(monkeypatch):
    """Jede Meldung aus naht_fehler kommt in den NichtInForm-Text."""
    monkeypatch.setattr(
        aushaertung, "naht_fehler",
        lambda naehte, staemme: ["Naht fehlt für mod", "Naht falsch: x"]
    )
    text = _fokus_text("naht: planer: prüft das", "bewusst: ok")
    schnitt = [
        {"datei": "src/planer.py", "neu": False, "nr": 1, "titel": "T", "funktionen": [], "inhalt": "I"},
        {"datei": "src/mod.py", "neu": True, "nr": 2, "titel": "T", "funktionen": [], "inhalt": "I"},
    ]
    with pytest.raises(planer.NichtInForm) as exc:
        planer.fokus_lesen(text, schnitt=schnitt)
    assert "Naht fehlt für mod" in str(exc.value)
    assert "Naht falsch: x" in str(exc.value)


def test_naht_fehler_leer_bedeutet_in_ordnung(monkeypatch):
    """Leere Liste von naht_fehler erzeugt keinen zusätzlichen Fehler."""
    monkeypatch.setattr(aushaertung, "naht_fehler", lambda naehte, staemme: [])
    text = _fokus_text("naht: planer: prüft das", "bewusst: ok")
    schnitt = [{"datei": "src/planer.py", "neu": False, "nr": 1,
                "titel": "T", "funktionen": [], "inhalt": "I"}]
    assert planer.fokus_lesen(text, schnitt=schnitt) == ["naht: planer: prüft das", "bewusst: ok"]


def test_staemme_nur_pyc_dateien(monkeypatch):
    """staemme enthält nur die Stämme der .py-Dateien aus dem Schnitt."""
    aufgerufen = []
    monkeypatch.setattr(
        aushaertung, "naht_fehler",
        lambda naehte, staemme: aufgerufen.append((naehte, staemme)) or []
    )
    text = _fokus_text("naht: planer: prüft das")
    schnitt = [
        {"datei": "src/planer.py", "neu": False, "nr": 1, "titel": "T", "funktionen": [], "inhalt": "I"},
        {"datei": "src/ordner/helper.py", "neu": True, "nr": 2, "titel": "T", "funktionen": [], "inhalt": "I"},
        {"datei": "docs/readme.md", "neu": True, "nr": 3, "titel": "T", "funktionen": [], "inhalt": "I"},
    ]
    planer.fokus_lesen(text, schnitt=schnitt)
    assert aufgerufen[0][1] == {"planer", "helper"}


def test_keine_py_datei_kein_naht_fehler(monkeypatch):
    """Ohne .py-Dateien im Schnitt wird naht_fehler nicht aufgerufen."""
    aufgerufen = []
    monkeypatch.setattr(
        aushaertung, "naht_fehler",
        lambda naehte, staemme: aufgerufen.append((naehte, staemme)) or ["fehler"]
    )
    text = _fokus_text("naht: planer: prüft das")
    schnitt = [{"datei": "docs/readme.md", "neu": True, "nr": 1,
                "titel": "T", "funktionen": [], "inhalt": "I"}]
    planer.fokus_lesen(text, schnitt=schnitt)
    assert aufgerufen == []


def test_naehte_enthalten_kein_kennwort(monkeypatch):
    """naehte sind die naht-Zeilen ohne das Kennwort 'naht:' (gestrippt)."""
    aufgerufen = []
    monkeypatch.setattr(
        aushaertung, "naht_fehler",
        lambda naehte, staemme: aufgerufen.append((naehte, staemme)) or []
    )
    text = _fokus_text("naht:  foo : bar  ", "bewusst: x", "naht: qux: quux")
    schnitt = [{"datei": "src/foo.py", "neu": True, "nr": 1,
                "titel": "T", "funktionen": [], "inhalt": "I"}]
    planer.fokus_lesen(text, schnitt=schnitt)
    assert aufgerufen[0][0] == ["foo : bar", "qux: quux"]
