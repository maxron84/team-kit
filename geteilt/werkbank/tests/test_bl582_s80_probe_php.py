"""Skizze H, Welle S80 (Kit-BL-582): die Probe für PHP, bevor das Kit PHP lernt.

DER ANLASS
    Der Owner am 2026-12-23, wörtlich: „… vorher noch in den Backlog PHP als weitere Sprache einplanen.“ und „PHP vor
    Dart Flutter, also im nächsten Projekt.“ Am 2026-12-24, während Welle S79: „Du darfst updaten und nach Abschluss
    das PHP Training machen.“ Wie für JavaScript (Welle S74, Kit-BL-394) kommen vor der Welle einer Sprache zehn
    typische Aufgaben über die Werkbank: Erst wenn das lokale Modell sie trägt, lernt das Kit die Sprache.

WAS HIER GEPRUEFT WIRD
    (1) Die zehn Aufgaben unter proben/php/: Rechnen, Texte in UTF-8 ohne mbstring, eine Klasse, ein Enum, JSON,
        sicheres HTML, ein Formular, ein JSON-Dienst als Funktion, einen Test schreiben, einen Fehler beheben.
    (2) Jede ist mit ihrer Lösung grün und ohne sie (oder mit dem Code von vorher) rot; geprüft wird mit php -l und
        einem Prüfskript in PHP, ohne PHPUnit und ohne assert (zend.assertions ist auf der Maschine aus).
    (3) Die Anfrage nennt PHP und zäunt .php als php ein; die Prüfung sieht das Modell erst, wenn sie rot ist.
"""
import shutil

import pytest

import probe

PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt (die Probe für PHP braucht php-cli)")
AUFGABEN = probe.aufgaben("php")
LOESUNGEN = probe.PROBEN / "php" / "loesungen"


def test_die_aufgaben_fuer_php():
    assert [a["name"] for a in AUFGABEN] == ["01-rechnen", "02-text", "03-konto", "04-farbe", "05-einstellungen",
                                             "06-liste", "07-formular", "08-api", "09-test-schreiben",
                                             "10-fehler-beheben",
                                             # Welle S84b (Kit-BL-582): dazu drei mit MariaDB
                                             "11-buchungen", "12-monatssummen", "13-umbuchen"]
    assert [a["name"] for a in AUFGABEN if a.get("datenbank") == "mariadb"] == ["11-buchungen", "12-monatssummen",
                                                                             "13-umbuchen"]
    for a in AUFGABEN:
        assert a["titel"] and a["ziel"].endswith(".php") and a["befehl"] and a["auftrag"], a["name"]
        assert a["pruefungen"] or a["name"] == "10-fehler-beheben", a["name"]
    assert probe.sprachen() == ["flutter", "js", "php", "pwsh"]  # dazu Flutter (Welle S92), PowerShell (S109)
    assert "PHP 8.4" in probe.SPRACHEN["php"] and "ohne PHPUnit" in probe.SPRACHEN["php"]


@PHP
@pytest.mark.parametrize("aufgabe", AUFGABEN, ids=[a["name"] for a in AUFGABEN])
def test_jede_aufgabe_ist_mit_ihrer_loesung_gruen_und_ohne_rot(aufgabe):
    if aufgabe.get("datenbank") and not shutil.which("mariadb-install-db"):
        pytest.skip("MariaDB fehlt (die Aufgaben mit Datenbank brauchen mariadb-server)")
    loesung = next(LOESUNGEN.glob(aufgabe["name"] + ".*")).read_text(encoding="utf-8")
    ort = probe._ort(aufgabe)
    try:
        gruen, ausgabe = probe.pruefen(aufgabe, loesung, ort)
        assert gruen, ausgabe[-1500:]
        rot, _ = probe.pruefen(aufgabe, aufgabe["dateien"].get(aufgabe["ziel"], ""), ort)
        assert not rot, "ohne Lösung (oder mit dem Code von vorher) muss die Prüfung rot sein"
    finally:
        shutil.rmtree(ort, ignore_errors=True)


@PHP
def test_ein_fehler_in_der_loesung_ist_rot():
    """Gegenprobe: Ein Text in UTF-8, mit strlen gekürzt, und ein Eintrag ohne Maskierung fallen auf."""
    for name, alt, neu in (("02-text", "count($zeichen) <= $laenge", "strlen($text) <= $laenge"),
                           ("06-liste", "htmlspecialchars($eintrag, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')", "$eintrag"),
                           ("05-einstellungen", "JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE", "JSON_PRETTY_PRINT")):
        aufgabe = next(a for a in AUFGABEN if a["name"] == name)
        loesung = next(LOESUNGEN.glob(name + ".*")).read_text(encoding="utf-8")
        assert loesung.count(alt) == 1, name
        ort = probe._ort(aufgabe)
        try:
            assert not probe.pruefen(aufgabe, loesung.replace(alt, neu), ort)[0], name
        finally:
            shutil.rmtree(ort, ignore_errors=True)


def test_die_anfrage_in_php():
    a = next(x for x in AUFGABEN if x["name"] == "08-api")
    text = probe.anfrage(a, "php")
    assert text.startswith(probe.EINLEITUNG.format(sprache=probe.SPRACHEN["php"]))
    assert "=== DATEIEN ===\n--- src/daten.php ---\n```php\n<?php" in text
    assert text.endswith("=== ZIEL ===\nSchreibe den ganzen Inhalt von src/api.php. Antworte nur mit einem Codezaun "
                         "```php, ohne Text davor oder danach.\n")
    assert "tests/api_test.php" not in text, "die Prüfung erst, wenn sie rot ist"
    assert probe.zaun("x.php") == "php"
