"""BL-799 (Skizze H, Welle S128): Der Abgleich der Texte liest eine Seite wie der Mensch.

WAS DIE PROBE ZEIGTE (`Feld Q` an einer Kopie, Kaskade 6, 2027-01-01)
    Ein Abschnitt zog auf eine eigene Seite um. Die Anschrift darin stand in drei Zeilen, mit <br>, der Auftrag nannte
    sie in einer. Das Modell behielt die Umbrüche, in sieben von sieben Anfragen; der Abgleich fand den Text nicht und
    verlangte ihn als eine zusammenhängende Zeichenkette, und danach stand die Anschrift in einer Zeile. Auf der alten
    Seite verlangte er einen Link, der wegfallen sollte: Eine Zeile über einen alten Test nannte ihn.

GEPRÜFT
    Ein Umbruch zählt als Leerzeichen, eine Marke in der Zeile als nichts, zwei Blöcke bleiben getrennt, in HTML und in
    PHP, in der Vorlage und im Code, den keine Stufe ändert. So fragt der Abgleich das Modell nicht. Was ein Punkt über
    einen alten Test sagt, verlangt er nicht.
"""
import shutil

import pytest

import planer
import selbstpruefung
import wege

JS, PHP = wege.SPRACHEN["js"], wege.SPRACHEN["php"]
MIT_PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
ANSCHRIFT = "Bäckerei Korn Marktplatz 3 12345 Musterstadt"
SEITE = ("<!doctype html>\n<html lang=\"de\">\n<body>\n<section id=\"anfahrt\">\n<h2>Anfahrt</h2>\n"
         "<p>Bäckerei Korn<br>Marktplatz 3<br />\n  12345 Musterstadt</p>\n"
         "<p>Offen ab <strong>sieben</strong> Uhr, <a href=\"brot.html\">Brot</a> &amp; Kuchen.</p>\n</section>\n"
         "</body>\n</html>\n")
VORLAGE = f"**Umsetzung:** die Seite.\n\n```html\n{SEITE}```\n"


def _fehlt(text, code, sprache="js"):
    return [s for _, s, _ in selbstpruefung.fehlende([("zitat", text)], [code], sprache)] == [text]


@pytest.mark.parametrize("text, fehlt", [
    (ANSCHRIFT, False),
    ("Offen ab sieben Uhr, Brot & Kuchen.", False),
    ("<h2>Anfahrt</h2>", False),  # das HTML selbst wie bisher
    ("Anfahrt Bäckerei Korn", True),  # Überschrift und Absatz sind zwei Texte
    ("Bäckerei Korn Marktplatz 4 12345 Musterstadt", True),
])
def test_ein_text_auf_der_seite(text, fehlt):
    assert _fehlt(text, planer._code_der_vorlage(VORLAGE)) is fehlt


@MIT_PHP
def test_ein_text_auf_einer_seite_in_php_auch_mit_einem_wert():
    seite = "<?php\n$n = 3;\n?>\n<p>Bäckerei Korn<br>Marktplatz 3<br>12345 Musterstadt</p>\n<p>Es gibt <b><?= $n ?></b> Brote.</p>\n"
    assert not _fehlt(ANSCHRIFT, seite, "php")
    assert not _fehlt("Es gibt {anzahl} Brote.", seite, "php")
    assert _fehlt("Es gibt {anzahl} Kuchen.", seite, "php")


def test_der_abgleich_laesst_die_umbrueche_stehen(tmp_path, monkeypatch):
    monkeypatch.setattr(planer, "fragen", lambda *_a, **_k: pytest.fail("keine Runde: Der Text steht da"))
    a = {"rumpf": f"## Schnittstelle\n\n- `src/anfahrt.html`: im Abschnitt `anfahrt` „{ANSCHRIFT}“.\n", "sprache": JS,
         "plan": "plans/team-kaskade-2-anfahrt.md"}
    schnitt, texte = [{"nr": 1, "datei": "src/anfahrt.html", "neu": True, "funktionen": []}], [VORLAGE]
    assert planer.wortlaut_runden("http://x", a, tmp_path, tmp_path / "notizen", schnitt, texte, {1: 1}) == []
    assert texte == [VORLAGE] and "wortlaut" not in schnitt[0]


def test_auch_auf_einer_seite_die_keine_stufe_aendert(tmp_path):
    (tmp_path / "src").mkdir()
    (tmp_path / "src/anfahrt.html").write_text(SEITE, encoding="utf-8")
    stufe = [{"nr": 1, "datei": "src/index.html", "neu": False, "funktionen": []}]
    assert planer.offene_stuecke([("zitat", ANSCHRIFT), ("zitat", "Preise")], tmp_path, stufe, JS) == [("zitat", "Preise")]


def test_was_ein_alter_test_heute_prueft_verlangt_kein_code():
    rumpf = ("## Schnittstelle\n\n- `src/index.html`: Die Überschrift heißt „Willkommen“.\n"
             "- Geänderte Datei: `tests/test_start.py` — sie prüft heute den Link „Nach oben“ und\n"
             "  die Überschrift „Hallo“; ab jetzt gilt die neue.\n"
             "- `src/anfahrt.html`: Die Überschrift heißt „Anfahrt“.\n\n"
             "Geänderte Datei: tests/test_fuss.py — sie verlangt heute „Impressum unten“.\n\n"
             "Geänderte Datei: `src/fuss.html` — der Fuß zeigt „Stand 2027“.\n")
    assert [t for _, t in selbstpruefung.wortlaut(rumpf)] == ["Willkommen", "Anfahrt", "Stand 2027"]
