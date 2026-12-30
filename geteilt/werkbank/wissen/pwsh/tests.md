# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und sind pytest; die Brücke `tests/pwshbruecke.py` legt das Kit ab. Sie startet
  pwsh, nie der Test.
- `rufe(datei, funktion, …)` ruft eine Funktion, die Werte der Reihe nach oder mit dem Namen des Parameters:
  `rufe(EINGABE, "ConvertTo-Tag", "", Heute="2026-12-24")`; ein Schalter ist `HinUndZurueck=True`. Zurück kommen Zahl,
  Text, `True`, `None`; ein Objekt und eine Hashtable als dict, ein Datum als Text `"2026-12-24T00:00:00"`.
- Eine Liste holt `liste(…)`: Dann ist auch ein einzelner Eintrag eine Liste und keiner die leere.
- `objekt(Tag="2026-12-24", Meter=900)` ist als Argument ein `[pscustomobject]`, ein dict eine Hashtable. Braucht der
  Code dort ein `[datetime]`, gibt der Test `date(2026, 12, 24)` mit (`from datetime import date`).
- Wirft der Code, kommt `PwshFehler` mit „Art: Meldung“, die Art ohne Namensraum:
  `match="ArgumentException: Keine Zahl"`.
- `bediene(datei, funktion, …, eingabe=[…])` gibt jedem `Read-Host` die nächste Antwort. `lauf.ausgabe` ist alles, was
  im Fenster stünde, samt den Fragen, `lauf.rot` davon das Rote, `lauf.wert` die Rückgabe. `eingabe` reicht bis zu der
  Antwort, die das Menü beendet; fragt der Code öfter, ist es `PwshFehler`.
- `starte("src/fahrtenbuch.ps1", "-Pfad", pfad, eingabe=[…])` startet das ganze Programm: `code`, `ausgabe`, `fehler`.
  Die Fragen stehen dabei nicht in `ausgabe`.
- Dateien liegen unter `tmp_path`: `str(tmp_path / "fahrten.json")` geht als Pfad an die Funktion. Die Daten des
  Menschen liest und schreibt kein Test.
- Ein Test, ein Fall; der Name sagt ihn. Verglichen wird der ganze Wert, die Schlüssel eines dict groß und klein genau
  wie im Code. Heute gibt der Test mit.

## Beispiel

`tests/test_fahrtenbuch.py`: die Tests des Fahrtenbuchs
```python
import json

import pytest
from pwshbruecke import PwshFehler, bediene, liste, objekt, rufe, starte

FAHRTEN, EINGABE, ANZEIGE = "src/logik/fahrten.ps1", "src/logik/eingabe.ps1", "src/logik/anzeige.ps1"
DATEN, MENUE = "src/daten/fahrten.ps1", "src/oberflaeche/menue.ps1"
BERLIN = {"Tag": "2026-12-24", "Meter": 12500, "Zweck": "Arbeit"}
KIEL = {"Tag": "2026-12-01", "Meter": 900, "Zweck": "Privat"}


@pytest.mark.parametrize("text, meter", [("12,5", 12500), (" 3 ", 3000), ("0,001", 1)])
def test_kilometer_werden_meter(text, meter):
    assert rufe(EINGABE, "ConvertTo-Meter", text) == meter


@pytest.mark.parametrize("text, satz", [("", "Keine Zahl: "), ("1.5", "Keine Zahl: 1.5"), ("0", "mehr als 0")])
def test_was_keine_strecke_ist(text, satz):
    with pytest.raises(PwshFehler, match=f"ArgumentException: .*{satz}"):
        rufe(EINGABE, "ConvertTo-Meter", text)


def test_ohne_tag_ist_es_heute():
    assert rufe(EINGABE, "ConvertTo-Tag", "", Heute="2026-12-24") == "2026-12-24T00:00:00"


def test_die_fahrten_stehen_nach_tagen():
    assert liste(FAHRTEN, "Add-Fahrt", [objekt(**BERLIN)], "2026-12-01", 900, "Privat") == [KIEL, BERLIN]


def test_die_letzte_fahrt_laesst_sich_streichen():
    assert liste(FAHRTEN, "Remove-Fahrt", [objekt(**KIEL)], Nummer=1) == []


def test_die_tabelle():
    assert liste(ANZEIGE, "Format-Tabelle", [objekt(Zweck="Arbeit", Km="1,0")]) == [
        "Zweck  | Km ", "-------+----", "Arbeit | 1,0"]


def test_eine_kaputte_datei_bleibt_liegen(tmp_path):
    pfad = tmp_path / "fahrten.json"
    pfad.write_text("{kaputt", encoding="utf-8")
    with pytest.raises(PwshFehler, match="InvalidDataException: .*nicht lesbar"):
        rufe(DATEN, "Read-Fahrten", str(pfad))
    assert pfad.read_text(encoding="utf-8") == "{kaputt"


def test_eine_fahrt_eintragen(tmp_path):
    pfad = tmp_path / "fahrten.json"
    lauf = bediene(MENUE, "Start-Menue", str(pfad), Heute="2026-12-24",
                   eingabe=["1", "", "weit", "12,5", "Arbeit", "2", "0"])
    assert "Keine Zahl: weit" in lauf.rot and "Arbeit | 1       | 12,5 km" in lauf.ausgabe
    assert json.loads(pfad.read_text(encoding="utf-8")) == [BERLIN]


def test_das_programm_startet_und_endet(tmp_path):
    lauf = starte("src/fahrtenbuch.ps1", "-Pfad", str(tmp_path / "neu.json"), eingabe=["2", "0"])
    assert (lauf.code, lauf.fehler) == (0, "") and "Noch keine Fahrten." in lauf.ausgabe
```

## Nicht so

- `subprocess.run(["pwsh", …])`: Das tut die Brücke, mit Umlauten und Fristen.
- Einen Abnahmetest ändern, damit er grün wird: Er ist der Vertrag.
