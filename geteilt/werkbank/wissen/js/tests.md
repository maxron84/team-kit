# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und sind pytest; den Code rufen sie über die Brücke zu Node. `rufe(modul,
  funktion, *argumente)` lädt das Modul in einem eigenen Lauf von Node, ruft die exportierte Funktion und liefert ihr
  Ergebnis als Python-Wert (Listen, dicts, None …). Wirft sie, kommt `JsFehler` mit
  `name` und `nachricht`.
- Code am DOM: `im_dom(modul, funktion, *argumente, seite="src/index.html", ereignisse=[(selektor, art)])`. Der body
  der Seite steht da, ohne ihre Module; `DOKUMENT` ist das Dokument, `selektor("#brett")` ein Element der Seite,
  `merker(name)` eine Funktion, die ihre Aufrufe merkt (`lauf.aufrufe`). Ohne `seite` baut der Test selbst eins:
  `element(tag, id=…, klasse=…, kinder=[…], **daten)`.
- Was danach dasteht, fragt er mit einem Selektor: `lauf.text("#stand")` ist, was der Mensch dort liest, auch in
  einem Feld, `lauf.finde("#neu")` das Element (`tag`, `id`, `klasse`, `daten`, `attribute`, `kinder`, `wert`, `an`),
  `lauf.alle(".zelle")` jedes. Dazu `lauf.wert`, das Ergebnis der Funktion, und `lauf.konsole`.
- Die ganze Seite: `im_seite("src/index.html", ereignisse=[…])` baut ihren body, lädt ihre Module wie der Browser
  und schickt dann die Ereignisse. Nur so ist `src/main.js` zu prüfen.
- Was der Mensch tut: `("#zahl", "input", "25")` schreibt, wählt aus oder kreuzt an (`True`),
  `("body", "keydown", "ArrowLeft")` drückt eine Taste, `warte(1000)` stellt die Uhr vor, die sonst steht. Beide
  nehmen `uhr="2026-12-28T10:00"`, `speicher={…}` und `antworten=[False]` (`confirm`).
- Jeder Aufruf ist ein neuer Lauf: Nichts bleibt vom letzten.
- Nur den Stil liest der Test als Text.
- Ein Test, ein Fall; der Name sagt ihn.
- Braucht ein Test einen Zustand mitten im Ablauf, gibt er ihn `starte` als letztes Argument mit (Karte `geruest`):
  klein gebaut, die Vorbedingung mit der Funktion des Programms geprüft. Den Weg vom Anfang dorthin klickt er nicht
  nach (Kit-BL-593).

## Beispiel

```python
from pathlib import Path

import pytest
from jsbruecke import DOKUMENT, JsFehler, element, im_dom, im_seite, merker, rufe, selektor

WURZEL = Path(__file__).resolve().parents[1]


def test_ein_feld_am_rand_liegt_auf_dem_brett():
    assert rufe("src/logik/regeln.js", "imBrett", 7, 7) is True


def test_ein_besetztes_feld_ist_ein_fehler():
    zustand = {"brett": [["schwarz"]], "amZug": "weiss"}
    with pytest.raises(JsFehler, match="RangeError") as fehler:
        rufe("src/logik/regeln.js", "setzeStein", zustand, 0, 0)
    assert fehler.value.nachricht == "Feld 0,0 ist nicht frei"


def test_zeichne_legt_je_feld_eine_zelle_an():
    lage = {"brett": [["", "weiss"]], "amZug": "schwarz"}
    lauf = im_dom("src/oberflaeche/ansicht.js", "zeichne", lage, selektor("#brett"), DOKUMENT, seite="src/index.html")
    zellen = lauf.alle("#brett .zelle")
    assert [z["daten"] for z in zellen] == [{"z": "0", "s": "0"}, {"z": "0", "s": "1"}]
    assert zellen[1]["klasse"] == "zelle weiss"


def test_ein_klick_meldet_die_lage_der_zelle():
    wurzel = element("div", id="brett", kinder=[element("button", klasse="zelle", z=2, s=3)])
    lauf = im_dom("src/oberflaeche/ansicht.js", "verdrahte", wurzel, merker("klicks"), ereignisse=[(".zelle", "click")])
    assert lauf.aufrufe["klicks"] == [[2, 3]]


def test_starte_beginnt_mit_dem_zustand_aus_dem_test():
    zustand = {"brett": [["schwarz", ""]], "amZug": "weiss"}
    lauf = im_dom("src/oberflaeche/spiel.js", "starte", selektor("#brett"), selektor("#stand"), DOKUMENT, zustand,
                  seite="src/index.html")
    assert lauf.text("#stand") == "Am Zug: weiss"


def test_die_seite_setzt_mit_einem_klick_einen_stein():
    lauf = im_seite("src/index.html", ereignisse=[("#brett .zelle", "click")])
    assert lauf.text("h1") == "Brettspiel" and lauf.text("#stand") == "Am Zug: weiss"
    assert lauf.finde("#brett .zelle")["klasse"] == "zelle schwarz"


def test_der_stil_faerbt_die_steine():
    stil = (WURZEL / "src" / "stil" / "style.css").read_text(encoding="utf-8")
    assert ".zelle.schwarz {" in stil and ".zelle.weiss {" in stil
```

## Nicht so

- `subprocess.run(["node", …])` oder `node --test`: Node ruft nur die Brücke.
- Den Code in Python nachbauen und das prüfen.
- `lauf.dom["kinder"][0]["kinder"][2]` oder `"weiss" in str(lauf.dom)`: bricht oder trifft das Falsche; nimm
  `lauf.text`, `lauf.finde` und `lauf.alle`.
- `src/main.js` als Text vergleichen: grün, auch wenn die Seite leer bleibt.
