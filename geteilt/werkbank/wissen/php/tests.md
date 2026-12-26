# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und sind pytest; die Brücke `tests/phpbruecke.py` legt das Kit ab. Sie startet php,
  den Server und MariaDB, nie der Test.
- `rufe(datei, funktion, *argumente)` ruft eine Funktion in einem eigenen Lauf von php. Ihr Ergebnis kommt als
  Python-Wert: eine Liste als list, ein Array mit Namen als Schlüsseln als dict, ein leeres immer als `[]`. Wirft sie
  oder warnt PHP, kommt `PhpFehler` mit „Art: Meldung“; ein Text, wo `int` steht, ist ein `TypeError`.
- Mit Datenbank: `with datenbank() as db:` gibt dem Test eine leere, nie die des Menschen; danach ist sie weg.
  `DB` als Argument ist die Verbindung, dazu `db=db`. Zuerst legt der Test die Tabellen an (`schema_anlegen`);
  `abfrage(db, sql, *werte)` liefert die Zeilen als Liste von dicts.
- `seite(pfad, get=…, post=…, db=db)` liefert `status`, `html`, `kopf` und `weiter` und folgt keiner
  Weiterleitung. Eine Warnung von PHP in der Seite ist `PhpFehler`. Ohne `db=` gibt es keine Datenbank.
- Ein Test, ein Fall; der Name sagt ihn. Verglichen wird der ganze Wert an seiner Stelle, im HTML ein ganzes Element.

## Beispiel

`tests/test_haushaltsbuch.py`: die Tests des Haushaltsbuchs
```python
import pytest
from phpbruecke import DB, PhpFehler, abfrage, datenbank, rufe, seite

EINGABE = "src/logik/eingabe.php"
SCHEMA = "src/daten/schema.php"
BUCHUNGEN = "src/daten/buchungen.php"


def test_ein_betrag_als_text_mit_punkt_und_komma():
    assert rufe("src/logik/geld.php", "betrag_text", -123456) == "-1.234,56 €"


def test_ein_betrag_ohne_zahl_ist_ein_fehler():
    with pytest.raises(PhpFehler, match="InvalidArgumentException: Kein Betrag: zwölf"):
        rufe("src/logik/geld.php", "betrag_aus_text", "zwölf")


def test_die_pruefung_nennt_jedes_falsche_feld():
    eingabe = {"datum": "2026-02-30", "betrag": "0", "text": "Brot"}
    assert rufe(EINGABE, "buchung_fehler", eingabe) == {"datum": "Kein Datum: 2026-02-30",
                                                       "betrag": "Eine Buchung über 0,00 € gibt es nicht"}


def test_eine_richtige_eingabe_hat_keinen_fehler():
    assert rufe(EINGABE, "buchung_fehler", {"datum": "2026-12-24", "betrag": "-3,5", "text": "Brot"}) == []


def test_eine_buchung_landet_in_der_datenbank():
    with datenbank() as db:
        rufe(SCHEMA, "schema_anlegen", DB, db=db)
        nummer = rufe(BUCHUNGEN, "buchung_anlegen", DB, "2026-12-24", -1234, "Brötchen", db=db)
        assert abfrage(db, "SELECT datum, betrag_cent, text FROM buchung WHERE id = ?", nummer) == [
            {"datum": "2026-12-24", "betrag_cent": -1234, "text": "Brötchen"}]


def test_die_liste_zeigt_die_neueste_zuerst_und_die_summe():
    with datenbank() as db:
        rufe(SCHEMA, "schema_anlegen", DB, db=db)
        abfrage(db, "INSERT INTO buchung (datum, betrag_cent, text) VALUES (?, ?, ?), (?, ?, ?)",
                "2026-12-01", 250000, "Gehalt", "2026-12-24", -1234, "Brötchen <frisch>")
        html = seite("/index.php", db=db).html
    assert html.index("<td>Brötchen &lt;frisch&gt;</td>") < html.index("<td>Gehalt</td>")
    assert '<td class="betrag">2.487,66 €</td>' in html


def test_das_formular_speichert_und_leitet_weiter():
    with datenbank() as db:
        rufe(SCHEMA, "schema_anlegen", DB, db=db)
        antwort = seite("/neu.php", post={"datum": "2026-12-24", "betrag": "-12,34", "text": "Brötchen"}, db=db)
        assert (antwort.status, antwort.weiter) == (303, "/index.php")
        assert abfrage(db, "SELECT datum, betrag_cent, text FROM buchung") == [
            {"datum": "2026-12-24", "betrag_cent": -1234, "text": "Brötchen"}]


def test_ein_falsches_formular_zeigt_die_meldung_und_speichert_nichts():
    with datenbank() as db:
        rufe(SCHEMA, "schema_anlegen", DB, db=db)
        antwort = seite("/neu.php", post={"datum": "2026-12-24", "betrag": "zwölf", "text": "Brot"}, db=db)
        assert antwort.status == 422
        assert "<li>Kein Betrag: zwölf</li>" in antwort.html and 'value="zwölf"' in antwort.html
        assert abfrage(db, "SELECT COUNT(*) AS anzahl FROM buchung") == [{"anzahl": 0}]
```

## Nicht so

- `subprocess.run(["php", …])`, `php -S` im Test oder PHPUnit: Die Brücke ruft PHP, mit Frist und klarer Meldung.
- `assert "zwölf" in antwort.html`: trifft auch das Feld des Formulars; prüfe das ganze Element.
- Einen Abnahmetest ändern, damit er grün wird: Er ist der Vertrag; geändert wird der Code.
