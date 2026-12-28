"""Skizze H, Welle S87 (Kit-BL-605 bis Kit-BL-612): Was Kaskade 2 in `Feld N` zeigte, dem ersten Projekt in PHP.

DER ANLASS (2026-12-26)
    plan für Kaskade 2 hielt dreimal nach je rund 12 Minuten am Wortlaut-Abgleich (Exit 6). Vier Texte, die der
    Auftrag in „…“ nannte, standen im HTML einer Seite, und der Abgleich sah in PHP nur Zeichenketten. Ein fünfter war
    ein Beispiel für einen Wert, den eine Funktion erst ausrechnet („etwa“ davor). Die Runden fragten die falschen
    Stufen (die Eingabeprüfung und den Stil), und der Berater fuhr denselben Plan ein drittes Mal unverändert, weil er
    es für einen Fehler des Modells hielt. Der Owner hielt das Projekt an: „Projekt angehalten, bitte analysieren und
    handeln.“
    (1) BL-605: Das HTML einer Seite in PHP ist ihr Text und zählt für den Wortlaut wie eine Zeichenkette.
    (2) BL-606: Ein Text in „…“ direkt nach „etwa“ oder „z. B.“ ist ein Beispiel. Den verlangt kein Code Zeichen für
        Zeichen; ob der Code ihn trifft, prüft der Abnahmetest.
    (3) BL-607: Ein fehlender Text geht an eine Stufe der Datei, die sein Punkt der Schnittstelle nennt.
    (4) BL-608: unberuehrter_code las die Datei einer Stufe Zeichen für Zeichen und nahm so keine ersetzte heraus.
    (5) BL-609: Nach einem Halt am Wortlaut sagt der Hinweis des Kits dem Berater, wie er Kit und Auftrag unterscheidet.
    (6) BL-610 (aus der Probe mit dem echten Modell, nach den Fixes): Im Fokus schrieb das Modell jede Naht mit dem
        Ordner unter src davor (naht: logik/datum.heute: …); jetzt fällt auch ein Ende des Ordners weg.
    (7) BL-611 (aus derselben Probe): Ein Test aus Kaskade 1 lud die Startseite ohne db=, und die neue Startseite
        öffnete eine Verbindung; im Projekt hätte sie über einstellungen.ini die Datenbank des Menschen geöffnet. Jetzt
        zeigt die Brücke ohne db= auf keine Datenbank.
    (8) BL-612 (aus derselben Probe): Das lokale Modell verschrieb einen Namen der Schnittstelle achtmal in Folge, im
        Schnitt wie im Code, auch nach zwei Runden mit dem roten Test. Jetzt setzt das Kit einen knapp verfehlten
        Namen der Schnittstelle selbst richtig, im Code nur außerhalb von Zeichenketten und Kommentaren.
"""
import shutil
from pathlib import Path

import abnahmetest
import consultant
import phpteile
import planer
import pytest
import selbstpruefung
from test_bl582_s84a_php_und_mariadb import DATEIEN, MARIADB, _projekt, _pytest

PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
SPRACHE = planer.wege.SPRACHEN["php"]
URL = "http://127.0.0.1:9"  # keine Runde fragt hier ein Modell: rest ist 0
KIT = Path(planer.__file__).resolve().parents[2]

SEITE = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/eintraege.php';

$liste = eintraege();
?>
<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <title>Einkaufsliste</title>
</head>
<body>
  <h1>Einkaufsliste</h1>
  <p><a href="/neu.php">Neuer Eintrag</a></p>
  <?php if ($liste === []): ?>
    <p>Noch keine Einträge.</p>
  <?php else: ?>
    <p><?= count($liste) ?> Einträge</p>
    <table>
      <tr class="letzte"><td>Gesamt</td><td><?= htmlspecialchars((string) array_sum($liste)) ?></td></tr>
    </table>
  <?php endif; ?>
</body>
</html>
"""
LOGIK = """<?php
declare(strict_types=1);

// Der Preis als Text, etwa 1.234,56 €.
function preis_text(int $cent): string
{
    return number_format($cent / 100, 2, ',', '.') . ' €';
}

function eintrag_fehler(string $text): string
{
    return "Kein Eintrag: {$text}";
}
"""
STIL = ".gesamt { font-weight: bold; }\n.preis { text-align: right; }\n"
AUFTRAG = """## Lage

- Die Seite `src/index.php` gibt es schon.

## Schnittstelle

- `src/logik/preis.php`: die Funktionen `preis_text(int $cent): string` (den Preis als Text, etwa „1.234,56 €“) und
  `eintrag_fehler(string $text): string` (die Meldung „Kein Eintrag: {text}“).
- `src/index.php`: die Überschrift h1 „Einkaufsliste“ bleibt; dazu ein Link „Neuer Eintrag“, ohne Einträge der Satz
  „Noch keine Einträge.“, sonst „{anzahl} Einträge“ und eine Tabelle mit der letzten Reihe „Gesamt“.
- `src/stil/style.css`: der Stil mit den Klassen `gesamt` und `preis`.

## Entscheide

- Keine.
"""
SCHNITT = [{"nr": 1, "datei": "src/logik/preis.php", "neu": False, "funktionen": ["preis_text", "eintrag_fehler"]},
           {"nr": 2, "datei": "src/index.php", "neu": False, "funktionen": []},
           {"nr": 3, "datei": "src/stil/style.css", "neu": True, "funktionen": []}]


def _texte(seite=SEITE):
    return [f"## Stufe 1 — Preis\n\n```php\n{LOGIK}```\n", f"## Stufe 2 — Seite\n\n```php\n{seite}```\n",
            f"## Stufe 3 — Stil\n\n```css\n{STIL}```\n"]


def _runden(tmp_path, texte, rumpf=AUFTRAG):
    a = {"rumpf": rumpf, "plan": "plans/team-kaskade-2-liste.md", "sprache": SPRACHE}
    return planer.wortlaut_runden(URL, a, tmp_path, tmp_path / "notizen", SCHNITT, texte, {1: 0, 2: 0, 3: 0})


# --- (1) BL-605: das HTML einer Seite ----------------------------------------------------------------------------

@PHP
def test_das_html_einer_seite_ist_ihr_text():
    ketten = phpteile.zeichenketten(SEITE)
    assert ketten[0] == "/daten/eintraege.php", "die Zeichenketten in PHP wie bisher, vorn"
    html = " ".join(" ".join(k.split()) for k in ketten[1:])
    for text in ("<h1>Einkaufsliste</h1>", "Neuer Eintrag", "<p>Noch keine Einträge.</p>", "<td>Gesamt</td>"):
        assert text in html, text
    assert "<p><> Einträge</p>" in phpteile.muster(SEITE)[-1], "jeder Block in PHP dazwischen als <>"
    assert "$liste" not in html and "count(" not in html, "PHP ist kein Text der Seite"
    oben = "<!doctype html>\n<p><?= $n ?> Einträge</p>\n"
    assert phpteile.zeichenketten(oben) == ["<!doctype html>\n<p>", " Einträge</p>\n"], "HTML ganz oben bleibt HTML"
    assert phpteile.muster(oben) == ["<!doctype html> <p><> Einträge</p>"]
    assert phpteile.zeichenketten(LOGIK) == [",", ".", " €", "Kein Eintrag: "], "ohne HTML keine Kette dazu"


@PHP
def test_der_wortlaut_findet_die_texte_der_seite():
    stuecke = [("zitat", t) for t in ("Einkaufsliste", "Neuer Eintrag", "Noch keine Einträge.", "Gesamt",
                                      "{anzahl} Einträge", "Kein Eintrag: {text}")]
    codes = [planer._code_der_vorlage(t) for t in _texte()]
    assert selbstpruefung.fehlende(stuecke, codes, "php") == []
    nur_im_kommentar = [("zitat", "1.234,56 €")]
    assert selbstpruefung.fehlende(nur_im_kommentar, codes, "php") == [("zitat", "1.234,56 €", 0)], \
        "ein Kommentar ist kein Text, den das Programm ausgibt"


@PHP
def test_plan_haelt_nicht_mehr_am_wortlaut(tmp_path):
    assert _runden(tmp_path, _texte()) == []
    ohne = SEITE.replace("<p>Noch keine Einträge.</p>", "<p>Leer.</p>")
    assert _runden(tmp_path, _texte(ohne)) == ["Stufe 2: „Noch keine Einträge.“"], "fehlt er wirklich, hält plan"


# --- (2) BL-606: ein Beispiel ------------------------------------------------------------------------------------

def test_ein_beispiel_verlangt_kein_code():
    rumpf = ("## Schnittstelle\n"
             "- `src/logik/preis.php`: `preis_text(int $cent): string` gibt den Preis aus, etwa „1.234,56 €“ oder "
             "„0,00 €“; die Meldung „Kein Eintrag: {text}“.\n"
             "- Die Seite zeigt z. B. „3 Einträge“, zum Beispiel: „Gesamt“, beispielsweise „Milch“; die Überschrift "
             "„Einkaufsliste“ bleibt.\n"
             "- Etwa zehn Zeilen; die Meldung „Noch keine Einträge.“\n")
    assert selbstpruefung.wortlaut(rumpf) == [("zitat", "Kein Eintrag: {text}"), ("zitat", "Einkaufsliste"),
                                              ("zitat", "Noch keine Einträge.")]
    assert ("zitat", "1.234,56 €") not in selbstpruefung.wortlaut(AUFTRAG)
    assert ("zitat", "Gesamt") in selbstpruefung.wortlaut(AUFTRAG), "ohne „etwa“ davor bleibt ein Text, wie er war"


# --- (3) BL-607: die Stufe der Datei -----------------------------------------------------------------------------

def test_jeder_text_mit_der_datei_seines_punkts():
    assert selbstpruefung.dateien(AUFTRAG) == {
        "1.234,56 €": {"src/logik/preis.php"}, "Kein Eintrag: {text}": {"src/logik/preis.php"},
        "Einkaufsliste": {"src/index.php"}, "Neuer Eintrag": {"src/index.php"},
        "Noch keine Einträge.": {"src/index.php"}, "{anzahl} Einträge": {"src/index.php"}, "Gesamt": {"src/index.php"}}
    rumpf = ("## Schnittstelle\n\n- Die Seite zeigt „Gesamt“.\n- `src/a.php` und `src/b.php`: „Neu“\n```text\n"
             "- `src/c.php`: „Im Zaun“\n```\n- `src/b.php`: „Neu“\n\n## Entscheide\n\n- `src/d.php`: „Danach“\n")
    assert selbstpruefung.dateien(rumpf) == {"Neu": {"src/a.php", "src/b.php"}}, \
        "ohne Datei kein Eintrag; die erste Datei des Punkts; ohne Zaun und ohne die Abschnitte danach"
    rumpf = ("## Schnittstelle\nVorweg nennt `src/a.php` „Vorweg“.\n\n- `src/b.php`: „B“\n  weiter „B2“\nfaul „B3“\n\n"
             "Ein Absatz „Absatz“ mit `src/c.php`.\n- `src/d.php`: „D“\n\n  eingerückt „D2“\n")
    assert selbstpruefung.dateien(rumpf) == {"B": {"src/b.php"}, "B2": {"src/b.php"}, "B3": {"src/b.php"},
                                             "D": {"src/d.php"}, "D2": {"src/d.php"}}, \
        "nur Punkte der Liste; ein Absatz nach einer Leerzeile beendet den Punkt, eine Einrückung nicht"


@PHP
def test_ein_fehlender_text_geht_an_die_stufe_seiner_datei(tmp_path):
    ohne = SEITE.replace("<td>Gesamt</td>", "<td>Alles</td>")
    assert _runden(tmp_path, _texte(ohne)) == ["Stufe 2: „Gesamt“"], "nicht an den Stil, auch wenn .gesamt dort steht"
    ohne_datei = AUFTRAG.replace("- `src/index.php`: die", "- Die Seite: die")
    assert _runden(tmp_path, _texte(ohne), ohne_datei) == ["Stufe 3: „Gesamt“"], "ohne Datei wie bisher der ähnlichste"


@PHP
def test_die_stufe_fuer_ein_stueck():
    datei_von = {"Gesamt": {"src/index.php"}}
    texte = ["```php\n$a = 'x';\n```\n", "```php\n$b = 'Gesamtsumme';\n```\n", "```css\n.gesamt {}\n```\n"]
    schnitt = [{"datei": "src/index.php"}, {"datei": ["src/index.php"]}, {"datei": "src/stil/style.css"}]
    assert planer._stufe_fuer("Gesamt", 2, datei_von, schnitt, texte, SPRACHE) == 1, "die ähnlichste der Datei"
    assert planer._stufe_fuer("Gesamt", 0, datei_von, schnitt, texte, SPRACHE) == 0, "gehört i dazu, bleibt es"
    assert planer._stufe_fuer("Neu", 2, datei_von, schnitt, texte, SPRACHE) == 2, "ohne Datei bleibt i"
    assert planer._stufe_fuer("Gesamt", 2, {"Gesamt": {"src/x.php"}}, schnitt, texte, SPRACHE) == 2


# --- (4) BL-608: die Datei einer Stufe als Text -------------------------------------------------------------------

def test_die_dateien_einer_stufe():
    assert planer._datei_liste({"datei": "src/index.php"}) == ["src/index.php"]
    assert planer._datei_liste({"datei": ["src/a.php", "src/b.php"]}) == ["src/a.php", "src/b.php"]
    assert planer._datei_liste({}) == []


def test_der_schnitt_traegt_die_datei_als_text(tmp_path):
    text = "## Stufe 1 — Seite\naendern: src/index.php\ninhalt: Die Seite zeigt die Liste.\n"
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "index.php").write_text(SEITE, encoding="utf-8")
    schnitt = planer.schnitt_lesen(text, tmp_path, SPRACHE)
    assert schnitt[0]["datei"] == "src/index.php", "so kommt er in unberuehrter_code an"


@PHP
def test_eine_ersetzte_seite_zaehlt_nicht_als_unberuehrt(tmp_path):
    (tmp_path / "src" / "logik").mkdir(parents=True)
    (tmp_path / "src" / "index.php").write_text(SEITE, encoding="utf-8")
    (tmp_path / "src" / "logik" / "preis.php").write_text(LOGIK, encoding="utf-8")
    stuecke = [("zitat", "Einkaufsliste"), ("zitat", "Kein Eintrag: {text}")]
    neu = [{"nr": 1, "datei": "src/logik/neu.php", "neu": True, "funktionen": ["neu"]}]
    assert planer.offene_stuecke(stuecke, tmp_path, neu, SPRACHE) == [], "beide stehen im unberührten Code"
    seite = [{"nr": 1, "datei": "src/index.php", "neu": False, "funktionen": []}]
    assert planer.offene_stuecke(stuecke, tmp_path, seite, SPRACHE) == [("zitat", "Einkaufsliste")], \
        "die Stufe ersetzt die Seite"
    funktion = [{"nr": 1, "datei": "src/logik/preis.php", "neu": False, "funktionen": ["eintrag_fehler"]}]
    assert planer.offene_stuecke(stuecke, tmp_path, funktion, SPRACHE) == [("zitat", "Kein Eintrag: {text}")], \
        "die Stufe ersetzt die Funktion"


# --- (6) BL-610: eine Naht mit dem Ordner unter src -------------------------------------------------------------

def test_eine_naht_mit_dem_ordner_unter_src():
    schnitt = [{"datei": "src/logik/preis.php"}, {"datei": "src/daten/eintraege.php"}, {"datei": "src/index.php"}]
    fokus = ("```fokus\nnaht: logik/preis.preis_text: gibt den Preis aus.\nnaht: daten.eintraege.summe: summiert.\n"
             "naht: src/logik/preis.eintrag_fehler: meldet.\nbewusst: logik/preis bleibt klein.\n```\n")
    assert planer.fokus_lesen(fokus, schnitt) == ["naht: preis.preis_text: gibt den Preis aus.",
                                                  "naht: eintraege.summe: summiert.",
                                                  "naht: preis.eintrag_fehler: meldet.",
                                                  "bewusst: logik/preis bleibt klein."]
    assert planer._mit_enden({"src/logik", "src", "."}) == {"src/logik", "logik", "src"}


def test_eine_naht_mit_dem_ordner_statt_der_datei():
    schnitt = [{"datei": "src/daten/eintraege.php", "funktionen": ["eintraege", "summe"]},
               {"datei": "src/logik/preis.php", "funktionen": ["preis_text", "summe"]},
               {"datei": "src/index.php", "funktionen": []}]
    fokus = "```fokus\nnaht: daten.eintraege: liest.\nnaht: logik.preis_text: gibt aus.\nbewusst: daten.summe: zwei.\n```"
    assert planer.fokus_lesen(fokus, schnitt) == ["naht: eintraege.eintraege: liest.",
                                                  "naht: preis.preis_text: gibt aus.", "bewusst: daten.summe: zwei."]
    with pytest.raises(planer.NichtInForm, match="naht daten.summe: zwei. nennt keine Datei"):
        planer.fokus_lesen("```fokus\nnaht: daten.summe: zwei.\n```", schnitt)  # zwei Stufen nennen summe


def test_der_fokus_nennt_die_module():
    schnitt = [{"nr": 1, "titel": "Preis", "datei": "src/logik/preis.php", "neu": True, "funktionen": ["preis_text"],
                "inhalt": "x"},
               {"nr": 2, "titel": "Liste", "datei": "src/daten/eintraege.php", "neu": True, "funktionen": ["eintraege"],
                "inhalt": "y"}]
    text = planer.anfrage_fokus({"text": "AUFTRAG", "sprache": SPRACHE}, schnitt, ["T1", "T2"])
    assert ("=== MODULE ===\n<modul> in naht: ist der Name einer Datei aus dem Schnitt, ohne Ordner und ohne Endung: "
            "preis, eintraege\n") in text
    with pytest.raises(planer.NichtInForm, match="ohne Ordner und ohne Endung: eintraege, preis"):
        planer.fokus_lesen("```fokus\nnaht: x.y: z.\n```", schnitt)


# --- (7) BL-611: ohne db= keine Datenbank -------------------------------------------------------------------------

OHNE_DB_TEST = '''import pytest
from phpbruecke import DB, PhpFehler, abfrage, datenbank, rufe, seite


def test_ohne_db_liest_kein_test_die_datenbank_des_menschen():
    with datenbank() as mensch:
        with open("einstellungen.ini", "w", encoding="utf-8") as f:
            f.write(f'dsn = "{mensch.dsn}"\\nbenutzer = "{mensch.benutzer}"\\npasswort = "{mensch.passwort}"\\n')
        with pytest.raises(PhpFehler, match="Der Test gab kein db= mit"):
            seite("/index.php")
        with pytest.raises(PhpFehler, match="Der Test gab kein db= mit"):
            rufe("src/daten/verbindung.php", "verbindung")
        with pytest.raises(PhpFehler, match="Die Brücke hat keine Datenbank"):
            rufe("src/daten/schema.php", "schema_anlegen", DB)
        with datenbank() as db:
            assert seite("/index.php", db=db).status == 200
        assert abfrage(mensch, "SHOW TABLES") == [], "die Datenbank des Menschen bleibt leer"
'''


@MARIADB
def test_ohne_db_fasst_kein_test_die_datenbank_des_menschen(tmp_path):
    dateien = {n: t for n, t in DATEIEN.items() if not n.startswith("tests/")}
    dateien["tests/test_ohne_db.py"] = OHNE_DB_TEST
    _projekt(tmp_path, dateien)
    lauf = _pytest(tmp_path)
    assert lauf.returncode == 0 and "1 passed" in lauf.stdout, lauf.stdout[-2500:] + lauf.stderr[-800:]


def test_der_testschreiber_prueft_keinen_fall_ohne_datenbank():
    assert ("Ohne db=db hat ein Aufruf keine Datenbank, auch nicht die echte aus einstellungen.ini: Code, der die "
            "Datenbank öffnet, scheitert dann. Einen Fall ohne Datenbank (etwa ohne DB_DSN) prüft darum kein Test "
            "(Kit-BL-611).") in abnahmetest.AUFTRAG_TEST_PHP
    assert "Ohne db=db" not in abnahmetest.AUFTRAG_TEST, "nur in PHP"


# --- (8) BL-612: die Namen der Schnittstelle ---------------------------------------------------------------------

VERSCHRIEBEN = """## Stufe 2 — Einträge lesen

**Umsetzung:** Neue Datei `src/daten/eintraege.php` mit `eintrag(PDO $db): array` (alles aus der Tabelle eintrag).

```php
<?php
declare(strict_types=1);

// Alle Einträge aus der Tabelle eintrag (sie heißt so).
function eintrag(PDO $db): array
{
    $db->exec('INSERT INTO eintrag (text) VALUES (1)');
    return $db->query('SELECT id FROM eintrag')->fetchAll();
}

$alle = eintrag($db);
```
"""


def test_die_namen_der_schnittstelle():
    assert selbstpruefung.namen(AUFTRAG) == {"preis_text", "eintrag_fehler"}
    for falsch in ("preis_txt", "preis_texte", "preistext"):
        assert selbstpruefung.naechster_name(falsch, {"preis_text", "eintrag_fehler"}) == "preis_text", falsch
    assert selbstpruefung.naechster_name("preis_text", {"preis_text"}) is None, "ein richtiger Name bleibt"
    assert selbstpruefung.naechster_name("preis", {"preis_text"}) is None, "zu weit weg"
    assert selbstpruefung.naechster_name("eintrage", {"eintraege", "eintrag"}) is None, "zwei nah: keiner"
    assert selbstpruefung.naechster_name("heut", {"heute"}) == "heute"
    assert selbstpruefung.naechster_name("haute", {"heute"}) == "heute"
    assert selbstpruefung.naechster_name("hautx", {"heute"}) is None, "unter acht Zeichen nur eines"


@PHP
def test_ein_verschriebener_name_im_code_aber_nie_im_sql():
    neu, tausch = selbstpruefung.namen_richten(VERSCHRIEBEN, {"eintraege"}, frozenset(), phpteile.maske_code)
    assert tausch == {"eintrag": "eintraege"}
    assert "function eintraege(PDO $db): array" in neu and "$alle = eintraege($db);" in neu
    for bleibt in ("INSERT INTO eintrag (text)", "FROM eintrag'", "Tabelle eintrag (sie heißt so)",
                   "(alles aus der Tabelle eintrag)"):
        assert bleibt in neu, bleibt
    assert "`eintraege(PDO $db): array`" in neu, "außerhalb des Zauns die Form name("
    assert selbstpruefung.namen_richten(VERSCHRIEBEN, {"eintraege"}, frozenset({"eintrag"}),
                                        phpteile.maske_code) == (VERSCHRIEBEN, {}), "ein bekannter Name bleibt"
    assert selbstpruefung.namen_richten(VERSCHRIEBEN, {"eintraege"}) == (VERSCHRIEBEN, {}), "ohne Maske nichts"
    zwei = VERSCHRIEBEN.replace("$alle = eintrag($db);", "$alle = eintraege($db);")
    assert selbstpruefung.namen_richten(zwei, {"eintraege"}, frozenset(), phpteile.maske_code) == (zwei, {}), \
        "steht der richtige Name schon im Code, sind es zwei Funktionen"


@PHP
def test_der_planer_richtet_schnitt_und_vorlage(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "index.php").write_text("<?php\nfunction eintraegee(): int\n{\n    return 1;\n}\n",
                                                encoding="utf-8")
    rumpf = "## Schnittstelle\n\n- `src/daten/eintraege.php`: `eintraege(PDO $db): array`, `array_summe(array $a)`.\n"
    a = {"rumpf": rumpf, "plan": "plans/team-kaskade-2-liste.md", "sprache": SPRACHE}
    schnitt = [{"nr": 1, "titel": "Einträge", "datei": "src/daten/eintraege.php", "neu": True,
                "funktionen": ["eintrag"], "inhalt": "`eintrag(PDO $db): array` liest die Tabelle eintrag (alle)."}]
    planer._schnitt_richten(a, tmp_path, tmp_path / "notizen", schnitt)
    assert schnitt[0]["funktionen"] == ["eintraege"]
    assert schnitt[0]["inhalt"] == "`eintraege(PDO $db): array` liest die Tabelle eintrag (alle)."
    text = planer._richten(a, tmp_path, tmp_path / "notizen", VERSCHRIEBEN, "stufe-1", [])
    assert "function eintraege(PDO $db)" in text and "INSERT INTO eintrag (text)" in text
    protokoll = (tmp_path / "notizen" / "protokoll.jsonl").read_text(encoding="utf-8")
    assert protokoll.count("Namen wie in der Schnittstelle (Kit-BL-612): eintrag zu eintraege") == 2
    assert {"array_sum", "count", "eintraegee"} <= planer._bekannte_namen(tmp_path, SPRACHE)
    summe = "```php\n<?php\n$x = array_sum([1]);\n$y = eintraegee();\n```\n"
    assert planer._richten(a, tmp_path, tmp_path / "notizen", summe, "stufe-2", []) == summe, \
        "eine Funktion von PHP oder aus dem Projekt bleibt, auch knapp neben einem Namen der Schnittstelle"
    fremd = "```php\n<?php\nfunction eintrag(): int\n{\n    return 1;\n}\n```\n"
    assert planer._richten(a, tmp_path, tmp_path / "notizen", VERSCHRIEBEN, "stufe-3", [fremd]) == VERSCHRIEBEN, \
        "definiert eine andere Stufe den Namen, bleibt er"


# --- (5) BL-609: der Hinweis nach einem Halt am Wortlaut ----------------------------------------------------------

def test_der_hinweis_nach_einem_halt_am_wortlaut():
    auftrag = {"zeile": "x", "freigabe": "A", "kaskade": 2, "eingabe": (3, "A"), "art": "plan", "halte": 1}
    eintrag = {"quelle": "plans/team-kaskade-2-liste.md", "art": "plan", "ergebnis": "fehler", "exit": 6,
               "grund": "Wortlaut nach 2 Runden nicht in den Vorlagen: Stufe 2: „Gesamt“"}
    lage = {"kaskade": 2, "plan": "plans/team-kaskade-2-liste.md", "schritt": "Schritt 2: …", "zeile": "", "text": ""}
    text = consultant.Fahrer.hinweis(auftrag, "bash x", 1, 700, False, [eintrag], lage,
                                     "werkbank: plan: Entwurf: notizen/plan/team-kaskade-2-liste-1.md")
    assert consultant.WORTLAUT_HALT in text, text
    assert text.index(consultant.WORTLAUT_HALT) < text.index("Die Freigabe A gilt weiter"), text
    anders = dict(eintrag, grund="Schnitt nach 3 Versuchen nicht in Form: Stufe 1: Titel fehlt")
    assert consultant.WORTLAUT_HALT not in consultant.Fahrer.hinweis(auftrag, "bash x", 1, 700, False, [anders], lage)
    assert consultant.WORTLAUT_HALT not in consultant.Fahrer.hinweis(auftrag, "bash x", 130, 700, True, [eintrag],
                                                                     lage), "nach Strg+C nicht"
    for teil in ("unter === STUFEN ===", "liegt es am Kit: Fahr denselben Befehl nicht noch einmal", "./kit-melden.sh",
                 "Platzhalter wie {name}", "„etwa“ davor"):
        assert teil in consultant.WORTLAUT_HALT, teil


def _text(*teile):
    pfad = KIT.joinpath(*teile)
    if not pfad.is_file():
        pytest.skip(f"{pfad.name} liegt hier nicht (Installation des Projekts)")
    return " ".join(pfad.read_text(encoding="utf-8").split())


def test_berater_und_howto_kennen_das_beispiel():
    regeln = _text("bootstrap", "consultant.md")
    assert "Dann steht „etwa“ oder „z. B.“ direkt davor, und `plan` sucht ihn nicht" in regeln
    assert "Ein Text im HTML einer Seite in PHP zählt wie eine Zeichenkette (Kit-BL-605)." in regeln
    howto = _text("doku", "howto-lokal-mit-cline.md")
    for teil in ("**Ein Beispiel ist kein fester Text.**", "gibt den Preis als Text aus, etwa „1.234,56 €“.",
                 "Steht er dort Zeichen für Zeichen, liegt es am Kit: Der Berater fährt den Plan nicht noch einmal"):
        assert teil in howto, teil
