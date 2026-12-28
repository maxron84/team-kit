# Tests mit pytest

## Regel

- `tests/flutterbruecke.py` startet die App ohne Handy.
- `rufe(datei, name, …)` ruft eine Funktion, eine Konstante oder `Klasse.methode` (das Objekt zuerst). Ein `dict` wird
  zum Objekt, ein Text zum Wert eines `enum` oder zum `TextEditingController`, `date` zu DateTime; zurück kommen dict
  (`toJson`), Name und `"2026-12-24T00:00:00.000"`. Wirft der Code, kommt `DartFehler` („ArgumentError: …“).
- Eine Klasse, die sich selbst ändert: `r = objekt(datei, "Regal")`, dann `r.dazu("Momo")` und `r.titel`.
- `with app() as a:` startet die ganze App mit leerem Speicher, `app(gespeichert={…})` mit Daten. Sie hat dann geladen;
  mit `laedt=True` erst nach `a.geladen()`. Ohne App liest `gespeichert()` das Gerät, `ablegen({…})` legt etwas hin.
  `with zeige(datei, "Widget", name=wert) as a:` zeigt ein Widget; ein Rückruf ist `merker("name")`, seine Aufrufe
  stehen in `a.aufrufe["name"]`, je Aufruf die Liste der Argumente.
- Tun: `a.druecke(was)` (`mal=2`: schnell doppelt; in `app(langsam=True)`, ehe gespeichert ist), `a.schalte("Emil")`
  (der Haken dieser Zeile), `a.waehle_tag(date(2027, 1, 7))` (offener Kalender), `a.halte(was)`, `a.tippe(feld, text)`,
  `a.bestaetige()` (Taste Fertig), `a.wische("links", was)`, `a.ziehe(was, auf=…)`, `a.zurueck()`, `a.neustart()`,
  `a.warte(sekunden)`. Sehen: `a.zeigt(was)`, `a.texte()`, `a.haken(was)`, `a.feld(name)`, `a.fehler(name)` (darunter),
  `a.aktiv(was)`, `a.stil(was)`.
- `was` ist der ganze Text, der `tooltip`, die Beschriftung eines Felds oder `"#name"` für `ValueKey('name')`. Steht er
  mehrfach da: `bei="Text derselben Zeile"` oder `nr=0`.
- Hinter einem Dialog sieht man nichts. `druecke` rollt von selbst, `zeigt` nicht. `a.warte` wirkt auf Meldungen,
  nicht auf `DateTime.now()`: Heute gibt der Test als Argument.
- Flutters eigene Texte sind deutsch: „Abbrechen“, nicht „Cancel“.

## Beispiel

`tests/test_ausleihen.py`: die Tests der Ausleihen
```python
import json
from datetime import date

import pytest
from flutterbruecke import DartFehler, ablegen, app, gespeichert, merker, rufe, zeige

LISTE = "src/oberflaeche/ausleihen_liste.dart"
SEITE = "src/oberflaeche/ausleihen_seite.dart"
EMIL = {"titel": "Emil", "bis": "2026-12-24"}
DUNE = {"titel": "Dune", "bis": "2027-01-07", "art": "film"}


def test_die_frueheste_rueckgabe_steht_vorn():
    liste = rufe("src/logik/ausleihen.dart", "mitAusleihe", [DUNE], EMIL)
    assert [a["titel"] for a in liste] == ["Emil", "Dune"]


def test_alte_daten_ohne_art_sind_ein_buch():
    assert rufe("src/logik/ausleihen.dart", "Ausleihe.fromJson", EMIL)["art"] == "buch"


def test_ohne_titel_gibt_es_keine_ausleihe():
    with pytest.raises(DartFehler, match="ArgumentError"):
        rufe("src/logik/eingabe.dart", "neueAusleihe", "  ", date(2026, 12, 24), art="film")


def test_unlesbare_daten_bleiben_liegen():
    rufe("src/daten/speicher.dart", "speichern", [EMIL])
    ablegen({k: "kaputt" for k in gespeichert()})
    with pytest.raises(DartFehler, match="nicht lesbar"):
        rufe("src/daten/speicher.dart", "laden")
    assert gespeichert()["ausleihen.defekt"] == "kaputt"


def test_ein_knopf_meldet_seine_zeile():
    with zeige(LISTE, "AusleihenListe", ausleihen=[EMIL, DUNE], heute=date(2027, 1, 1),
               beiVerlaengern=merker("mehr"), beiZurueck=merker("zurück")) as a:
        assert a.texte() == ["Emil", "Buch bis 24.12.2026", "Dune", "Film bis 07.01.2027"]
        a.druecke("Zurückgeben", bei="Dune")
        assert a.aufrufe["zurück"] == [[1]] and a.aufrufe["mehr"] == []


def test_ein_neuer_titel_bleibt_nach_dem_neustart():
    with zeige(SEITE, "AusleihenSeite", heute=date(2027, 1, 1)) as a:
        a.druecke("Neue Ausleihe")
        a.tippe("Titel", "Momo")
        a.druecke("Spiel")
        a.druecke("Speichern")
        a.neustart()
        assert a.zeigt("Momo") and a.zeigt("Spiel bis 29.01.2027")


def test_abbrechen_behaelt_die_ausleihe():
    with app(gespeichert={"ausleihen": json.dumps([EMIL])}) as a:
        a.druecke("Zurückgeben")
        a.druecke("Abbrechen")
        assert a.zeigt("Emil")
        a.druecke("Zurückgeben")
        a.druecke("Ja")
        assert a.zeigt("Nichts ausgeliehen.")
```

## Nicht so

- `subprocess.run(["flutter", "test"])` oder eine `…_test.dart`: Flutter startet die Brücke.
- `assert "class Ausleihe" in quelltext`: prüft den Text, nicht das Programm.
- Einen Abnahmetest ändern, damit er grün wird: Er ist der Vertrag.
