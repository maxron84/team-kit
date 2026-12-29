"""Skizze H, Welle S92a (Kit-BL-652): Was ein Beispiel einer Karte einbindet, gibt es im Projekt oft nicht.

DER ANLASS
    Generalprobe zu Kit-BL-396, zweite Kaskade der Todoliste, 2026-12-27: Jede Aufgabe bekommt ein Datum. Die Karten
    zeigen das an ihrer Beispiel-App, mit import '../logik/datum.dart'. Das lokale Modell übernahm den import in zwei von
    fünf Stufen; die Datei gab es nicht, und beide Stufen fielen im ersten Versuch durch, eine nach 195 s. In PHP
    (logik/datum.php, logik/geld.php) und in JavaScript binden die Beispiele ebenso Dateien ihrer eigenen App ein.

WAS HIER GEPRUEFT WIRD
    (1) fremde: was die Beispiele einbinden oder ganz zeigen (Welle S93, Kit-BL-662) und das Projekt nicht hat, in Dart,
        PHP und JavaScript, ohne Pakete.
    (2) Die Anfrage einer Stufe nennt diese Dateien; was das Projekt oder eine frühere Stufe hat, nennt sie nicht, was
        erst eine spätere bringt, schon.
    (3) Fehlt nichts, steht kein Satz da.
"""
import re

import pytest

import planer
import wege
import wissen

SATZ = re.compile(r"Diese Dateien daraus gibt es hier nicht, binde sie nicht ein: ([^\n]*?)\. Was du daraus")


def _karten(sprache, *namen):
    return [(k, wissen.lesen(sprache, k)) for k in wissen.index(sprache) if k.datei[:-3] in namen]


# --- (1) fremde -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("sprache, namen, dateien", [
    ("flutter", ("eingaben", "fallen"), ["ausleihen.dart", "datum.dart", "eingabe.dart", "neue_ausleihe_seite.dart"]),
    ("flutter", ("dialoge",), ["fragen.dart"]), ("flutter", ("reiter",), []),
    ("php", ("fehler",), ["datum.php", "geld.php", "eingabe.php"]),
    ("pwsh", ("geruest", "fehler"), ["menue.ps1", "fahrtenbuch.ps1", "ausfuhr.ps1"]),  # Welle S112 (Kit-BL-387)
    ("js", ("geruest", "tests"), ["regeln.js", "ansicht.js", "spiel.js"])])
def test_was_die_beispiele_einbinden(sprache, namen, dateien):
    karten = _karten(sprache, *namen)
    assert wissen.fremde(karten, []) == dateien
    if not dateien:
        return
    assert wissen.fremde(karten, [f"src/logik/{dateien[0]}"]) == dateien[1:], "Was das Projekt hat, ist nicht fremd."


def test_pakete_und_anderer_text_zaehlen_nicht():
    k = wissen.Karte("Probe", ("probe",), "probe.md")
    text = ("# Probe\n\nAus `oberflaeche/` lädt `import '../logik/prosa.dart';` die Logik.\n\n```dart\n"
            "import 'dart:convert';\nimport 'package:shared_preferences/shared_preferences.dart';\n"
            "import '../logik/eins.dart' show Eins;\nimport 'eins.dart';\nfinal s = 'zwei.dart';\n```\n\n```javascript\n"
            "import fs from 'node:fs.js';\nimport \"./drei.js\";\n```\n\n```php\n<?php\n"
            "require_once __DIR__ . '/logik/vier.php';\ninclude 'fuenf.php';\necho 'sechs.php';\n```\n\n"
            "`src/logik/sieben.dart`: das Ganze\n```dart\nint x = 7;\n```\n\n`src/logik/acht.dart` steht nur im Satz.\n"
            "\n`tests/test_neun.py`: der Test\n```python\nx = 9\n```\n")
    assert wissen.fremde([(k, text)], []) == ["eins.dart", "drei.js", "vier.php", "fuenf.php", "sieben.dart"]


# --- (2) die Anfrage --------------------------------------------------------------------------------------------------

def _stufe(nr, datei, titel, neu=True, funktionen=(), inhalt="Zeigt ein Datum."):
    return {"nr": nr, "titel": titel, "neu": neu, "datei": datei, "funktionen": list(funktionen), "inhalt": inhalt}


def _anfrage(tmp_path, schnitt, nr, sprache="flutter", vorhanden=()):
    for d in vorhanden:
        (tmp_path / d).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / d).write_text("/// Da.\n", encoding="utf-8")
    a = {"text": "Jede Aufgabe trägt ein Datum, gewählt im Kalender.", "dateien": [], "sprache": wege.sprache(sprache)}
    return planer.anfrage_vorlage(a, tmp_path, schnitt, ["TEXT"] * (nr - 1), schnitt[nr - 1])


EINGABE = _stufe(1, "src/oberflaeche/eingabe.dart", "Eingabe mit Kalender")


def test_die_anfrage_nennt_was_es_nur_in_den_beispielen_gibt(tmp_path):
    text = _anfrage(tmp_path, [EINGABE], 1)
    assert "import '../logik/datum.dart';" in text, "Die Karte zeigt das Beispiel weiter ganz."
    m = SATZ.search(text)
    assert m and "datum.dart" in m.group(1).split(", ") and "ausleihen.dart" in m.group(1).split(", ")
    assert "schreibst du selbst in deine Datei" in text
    assert m.start() < text.index("--- wissen/flutter/"), "Der Satz steht vor den Karten."


def test_was_das_projekt_hat_nennt_sie_nicht(tmp_path):
    namen = SATZ.search(_anfrage(tmp_path, [EINGABE], 1, vorhanden=["src/logik/datum.dart"])).group(1).split(", ")
    assert "datum.dart" not in namen and "ausleihen.dart" in namen


def test_eine_fruehere_stufe_zaehlt_eine_spaetere_nicht(tmp_path):
    datum = _stufe(1, "src/logik/datum.dart", "Tage im Kalender", funktionen=["datumText"])
    danach = SATZ.search(_anfrage(tmp_path, [datum, dict(EINGABE, nr=2)], 2)).group(1).split(", ")
    assert "datum.dart" not in danach
    davor = SATZ.search(_anfrage(tmp_path, [EINGABE, dict(datum, nr=2)], 1)).group(1).split(", ")
    assert "datum.dart" in davor, "Was erst Stufe 2 anlegt, kann Stufe 1 noch nicht laden."


def test_die_eigene_datei_ist_nicht_fremd(tmp_path):
    datum = _stufe(1, "src/logik/datum.dart", "Tage im Kalender", funktionen=["datumText"])
    text = _anfrage(tmp_path, [datum], 1)
    assert "import 'datum.dart';" in text, "Die Karte logik lädt sie im Beispiel."
    assert "datum.dart" not in SATZ.search(text).group(1).split(", "), "Die Stufe legt sie selbst an."


def test_auch_in_php(tmp_path):
    seite = _stufe(1, "src/index.php", "Seite mit Formular", inhalt="Ein Formular nimmt einen Betrag an.")
    namen = SATZ.search(_anfrage(tmp_path, [seite], 1, "php", ["src/logik/geld.php"])).group(1).split(", ")
    assert "geld.php" not in namen and "datum.php" in namen


# --- (3) nichts fehlt -------------------------------------------------------------------------------------------------

def test_fehlt_nichts_steht_kein_satz_da(tmp_path):
    karten = _karten("flutter", "eingaben")
    alle = wissen.fremde(karten, [])
    assert "anderen App" not in wissen.abschnitt(karten, "flutter", None, wissen.fremde(karten, alle))
    assert wissen.abschnitt([], "flutter", None, alle) == "", "Ohne Karte kein Abschnitt."
    ohne = {"text": "Gib die Version aus.", "dateien": [], "sprache": wege.sprache("python")}
    s = _stufe(1, "src/version.py", "Version ausgeben", inhalt="Druckt die Version.")
    assert "anderen App" not in planer.anfrage_vorlage(ohne, tmp_path, [s], [], s)
