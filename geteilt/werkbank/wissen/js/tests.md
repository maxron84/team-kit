# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und sind pytest; den Code rufen sie über die Brücke zu Node. `rufe(modul,
  funktion, *argumente)` lädt das Modul in einem eigenen Lauf von Node, ruft die exportierte Funktion und liefert ihr
  Ergebnis als Python-Wert (Listen, dicts, Zahlen, Texte, True, False, None). Wirft sie, kommt `JsFehler` mit
  `name` und `nachricht`.
- Code am DOM: `im_dom(modul, funktion, *argumente, ereignisse=[(selektor, art)])` mit den Platzhaltern
  `element(tag, id=…, klasse=…, kinder=[…], **daten)` (ein neues Element im body), `DOKUMENT` und `merker(name)`
  (eine Funktion, die ihre Aufrufe merkt). Der Lauf trägt `wert`, `dom` (der Baum von body: tag, id, klasse, daten,
  attribute, kinder oder text), `aufrufe` und `konsole`.
- Die ganze Seite: `im_seite("src/index.html", ereignisse=[…])` baut ihren body, lädt ihre Module wie der Browser
  und schickt dann die Ereignisse.
- Jeder Aufruf ist ein neuer Lauf: Nichts bleibt im Modul von einem Aufruf zum nächsten.
- Den Stil liest der Test als Text, `(WURZEL / "src" / "stil" / "style.css").read_text(encoding="utf-8")`, mit
  `WURZEL = Path(__file__).resolve().parents[1]`.
- Ein Test, ein Fall; der Name sagt ihn. Verglichen wird der ganze Wert an seiner Stelle.
- Braucht ein Test einen Zustand mitten im Ablauf, gibt er ihn `starte` als letztes Argument mit (Karte `geruest`):
  klein gebaut, die Vorbedingung mit der Funktion des Programms geprüft. Den Weg vom Anfang dorthin klickt er nicht
  nach (Kit-BL-593).
- Node startet der Test nie selbst; das tut die Brücke.

## Beispiel

```python
from pathlib import Path

import pytest
from jsbruecke import DOKUMENT, JsFehler, element, im_dom, im_seite, merker, rufe

WURZEL = Path(__file__).resolve().parents[1]


def test_ein_feld_am_rand_liegt_auf_dem_brett():
    assert rufe("src/logik/regeln.js", "imBrett", 7, 7) is True


def test_ein_besetztes_feld_ist_ein_fehler():
    zustand = {"brett": [["schwarz"]], "amZug": "weiss"}
    with pytest.raises(JsFehler, match="RangeError") as fehler:
        rufe("src/logik/regeln.js", "setzeStein", zustand, 0, 0)
    assert fehler.value.nachricht == "Feld 0,0 ist nicht frei"


def test_zeichne_legt_je_feld_eine_zelle_an():
    zustand = {"brett": [["", "weiss"]], "amZug": "schwarz"}
    lauf = im_dom("src/oberflaeche/ansicht.js", "zeichne", zustand, element("div", id="brett"), DOKUMENT)
    zellen = lauf.dom["kinder"][0]["kinder"]
    assert [z["daten"] for z in zellen] == [{"z": "0", "s": "0"}, {"z": "0", "s": "1"}]
    assert zellen[1]["klasse"] == "zelle weiss"


def test_ein_klick_meldet_die_lage_der_zelle():
    wurzel = element("div", id="brett", kinder=[element("button", klasse="zelle", z=2, s=3)])
    lauf = im_dom("src/oberflaeche/ansicht.js", "verdrahte", wurzel, merker("klicks"), ereignisse=[(".zelle", "click")])
    assert lauf.aufrufe["klicks"] == [[2, 3]]


def test_starte_beginnt_mit_dem_zustand_aus_dem_test():
    zustand = {"brett": [["schwarz", ""]], "amZug": "weiss"}
    lauf = im_dom("src/oberflaeche/spiel.js", "starte", element("div", id="brett"), element("p", id="stand"),
                  DOKUMENT, zustand)
    assert lauf.dom["kinder"][1]["text"] == "Am Zug: weiss"


def test_die_seite_setzt_mit_einem_klick_einen_stein():
    lauf = im_seite("src/index.html", ereignisse=[("#brett .zelle", "click")])
    main = lauf.dom["kinder"][0]
    assert main["kinder"][1] == {"tag": "p", "id": "stand", "attribute": {"aria-live": "polite"},
                                 "text": "Am Zug: weiss"}
    assert main["kinder"][2]["kinder"][0]["klasse"] == "zelle schwarz"


def test_der_stil_faerbt_die_steine():
    stil = (WURZEL / "src" / "stil" / "style.css").read_text(encoding="utf-8")
    assert ".zelle.schwarz {" in stil and ".zelle.weiss {" in stil
```

## Nicht so

- `subprocess.run(["node", …])` oder `node --test`: Die Brücke ruft Node, mit Frist und klarer Meldung.
- Den Code in Python nachbauen und den Nachbau prüfen.
- `assert "weiss" in str(lauf.dom)`: trifft auch, was nicht gemeint ist; prüfe den Wert an seiner Stelle.
