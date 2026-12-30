"""Skizze H, Welle S92 (Kit-BL-396): die Probe für Dart und Flutter, bevor das Kit sie lernt.

DER ANLASS
    Der Owner am 2026-12-23 zur Reihenfolge der Sprachen, wörtlich: „PHP vor Dart Flutter, also im nächsten Projekt.“
    Am 2026-12-27, nach dem Projekt in PHP: „Dann bereitest du alles vor für das nächste Feldprojekt und wartest auf
    meine Freigabe, Training des Teamkits nimmst du selbständig vor, soweit ich weiß kommen Dart und Flutter dran. Du
    kennst den Weg.“ Der Weg ist der von JavaScript (Welle S74, Kit-BL-394) und PHP (Welle S80, Kit-BL-582): Erst wenn
    das lokale Modell typische Aufgaben über die Werkbank trägt, lernt das Kit die Sprache.

WAS HIER GEPRUEFT WIRD
    (1) Die vierzehn Aufgaben unter proben/flutter/. Zehn in Dart allein, geprüft von einem Prüfskript ohne Pakete:
        eine Dauer als Text, Texte mit Umlauten, eine unveränderliche Klasse, ein Enum mit Terminen, JSON samt altem
        Stand, eine Datei als Speicher, Filtern und Sortieren, nie zweimal zugleich schreiben, ein Prüfskript
        schreiben, zwei Fehler beheben. Vier mit Widgets aus dem Paket material_ui, geprüft mit flutter test ohne Netz:
        Liste, Eingabe, eine ganze App, Laden und Speichern mit Anzeige.
    (2) Jede ist mit ihrer Lösung grün und ohne sie (oder mit dem Code von vorher) rot; typische Fehler fallen auf.
    (3) Die Anfrage nennt Dart, Flutter und material_ui und zäunt .dart als dart ein; die Prüfung sieht das Modell
        erst, wenn sie rot ist.
    (4) Der Befehl läuft ohne Netz und meldet nichts an den Hersteller; für PHP und JavaScript bleibt die Umgebung.
"""
import contextlib
import functools
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

import probe

AUFGABEN = probe.aufgaben("flutter")
LOESUNGEN = probe.PROBEN / "flutter" / "loesungen"
MIT_WIDGETS = ["11-liste", "12-eingabe", "13-seite", "14-laden"]


@functools.lru_cache(maxsize=None)
def _pakete_da():
    """Ob flutter pub get ohne Netz geht: Ein frisch installiertes Flutter hat material_ui noch nicht im Cache."""
    ort = probe._ort(next(a for a in AUFGABEN if a["name"] in MIT_WIDGETS))
    try:
        lauf = subprocess.run(["flutter", "--no-version-check", "pub", "get", "--offline"], cwd=ort,
                              env={**os.environ, **probe.STILL[".dart"]}, capture_output=True)
        return lauf.returncode == 0
    finally:
        shutil.rmtree(ort, ignore_errors=True)


def _brauche(aufgabe):
    werkzeug = "flutter" if aufgabe["name"] in MIT_WIDGETS else "dart"
    if shutil.which(werkzeug) is None:
        pytest.skip(f"{werkzeug} fehlt (die Probe braucht das Flutter SDK im PATH)")
    if werkzeug == "flutter" and not _pakete_da():
        pytest.skip("im Pub-Cache fehlen Pakete (material_ui): einmal flutter pub get mit Netz, dann geht --offline")


def _loesung(name):
    return (LOESUNGEN / f"{name}.dart").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def werkstatt():
    """Je Aufgabe ein Ordner; die mit Widgets teilen sich einen: flutter test übersetzt das Gerüst je Ordner einmal
    (rund 4 s), danach dauert ein Lauf gut 1 s."""
    gemeinsam = Path(tempfile.mkdtemp(prefix="werkbank-probe-widgets-"))

    @contextlib.contextmanager
    def ort(aufgabe):
        eigener = probe._ort(aufgabe)
        try:
            if aufgabe["name"] not in MIT_WIDGETS:
                yield eigener
                return
            shutil.copytree(eigener, gemeinsam, dirs_exist_ok=True)
            yield gemeinsam
        finally:
            shutil.rmtree(eigener, ignore_errors=True)
    yield ort
    shutil.rmtree(gemeinsam, ignore_errors=True)


def test_die_aufgaben_fuer_flutter():
    assert [a["name"] for a in AUFGABEN] == ["01-dauer", "02-text", "03-aufgabe", "04-prioritaet", "05-json",
                                             "06-speicher", "07-filter", "08-nacheinander", "09-test-schreiben",
                                             "10-fehler-beheben", *MIT_WIDGETS]
    for a in AUFGABEN:
        assert a["titel"] and a["ziel"].endswith(".dart") and a["auftrag"], a["name"]
        assert a["pruefungen"] or a["name"] == "10-fehler-beheben", a["name"]
        assert ("flutter" in a["befehl"]) == (a["name"] in MIT_WIDGETS), a["name"]
        assert "pub get --offline" in a["befehl"] or "flutter" not in a["befehl"], "ohne Netz"
        assert (LOESUNGEN / f"{a['name']}.dart").is_file(), a["name"]
        texte = [a["auftrag"], *a["dateien"].values(), *a["pruefungen"].values(), _loesung(a["name"])]
        assert not any("package:flutter/material.dart" in t for t in texte), f"{a['name']}: das alte Material"
        mit_material = "import 'package:material_ui/material_ui.dart';" in a["auftrag"]
        assert mit_material == (a["name"] in MIT_WIDGETS), a["name"]
    assert probe.sprachen() == ["flutter", "js", "php", "pwsh"]  # Welle S109 (Kit-BL-387): dazu PowerShell
    assert "Dart 3.14 und Flutter 3.50 mit dem Paket material_ui" in probe.SPRACHEN["flutter"]


@pytest.mark.parametrize("aufgabe", AUFGABEN, ids=[a["name"] for a in AUFGABEN])
def test_jede_aufgabe_ist_mit_ihrer_loesung_gruen_und_ohne_rot(aufgabe, werkstatt):
    _brauche(aufgabe)
    with werkstatt(aufgabe) as ort:
        gruen, ausgabe = probe.pruefen(aufgabe, _loesung(aufgabe["name"]), ort)
        assert gruen, ausgabe[-1500:]
        rot, _ = probe.pruefen(aufgabe, aufgabe["dateien"].get(aufgabe["ziel"], ""), ort)
        assert not rot, "ohne Lösung (oder mit dem Code von vorher) muss die Prüfung rot sein"


FEHLER = [  # (Aufgabe, was in der Lösung steht, der typische Fehler)
    ("01-dauer", "if (rest < 60) return", "return"),
    ("02-text", "text.runes.toList()", "text.codeUnits"),
    ("02-text", "return folge != 0 ? folge : a.$2.compareTo(b.$2);", "return folge;"),  # List.sort hält die Folge nicht
    ("03-aufgabe", "faellig: ohneFaellig ? null : faellig ?? this.faellig", "faellig: faellig ?? this.faellig"),
    ("04-prioritaet", "DateTime.utc(zeit.year, zeit.month, zeit.day)", "DateTime(zeit.year, zeit.month, zeit.day)"),
    ("05-json", "tag != null && _tagText(tag) == wert ? tag : null", "tag"),  # 30.02. wird sonst der 02.03.
    ("06-speicher", "final neu = File('${datei.path}.neu');", "final neu = datei;"),
    ("07-filter", "_tag(x).compareTo(_tag(y))", "x.compareTo(y)"),
    ("08-nacheinander", "    if (_laeuft) {\n", "    if (false) {\n"),
    ("08-nacheinander", "_schreiben(naechster, naechste)",  # wer wartet, wartet auch noch auf das nächste Schreiben
     "_schreiben(naechster, Completer<void>.sync()\n        ..future.then((_) => naechste.complete(_wartende?.future), "
     "onError: naechste.completeError))"),
    ("10-fehler-beheben", "t.day > letzter ? letzter : t.day", "t.day"),
    ("11-liste", "? const TextStyle(decoration: TextDecoration.lineThrough) : null", "? null : null"),
    ("12-eingabe", "    _fokus.requestFocus();\n", ""),
    ("12-eingabe", "    _titel.dispose();\n", ""),
    ("13-seite", "if (ja == true && mounted)", "if (mounted)"),
    ("14-laden", "    if (!mounted) return;\n    setState(() {\n", "    setState(() {\n"),
    ("14-laden", "[...await widget.speicher.laden()]", "await widget.speicher.laden()"),  # die Liste des Speichers
]


@pytest.mark.parametrize("name, alt, neu", FEHLER, ids=[f"{n}-{i}" for i, (n, _, _) in enumerate(FEHLER)])
def test_ein_typischer_fehler_ist_rot(name, alt, neu, werkstatt):
    aufgabe = next(a for a in AUFGABEN if a["name"] == name)
    _brauche(aufgabe)
    loesung = _loesung(name)
    assert loesung.count(alt) == 1, (name, loesung.count(alt))
    with werkstatt(aufgabe) as ort:
        gruen, ausgabe = probe.pruefen(aufgabe, loesung.replace(alt, neu), ort)
        assert not gruen, name
        assert "Error: " not in ausgabe, f"rot am Verhalten, nicht am Übersetzen: {ausgabe[-600:]}"


def test_die_anfrage_in_dart():
    a = next(x for x in AUFGABEN if x["name"] == "11-liste")
    text = probe.anfrage(a, "flutter")
    assert text.startswith(probe.EINLEITUNG.format(sprache=probe.SPRACHEN["flutter"]))
    assert "=== DATEIEN ===\n--- pubspec.yaml ---\n```yaml\nname: aufgaben" in text
    assert "--- lib/aufgabe.dart ---\n```dart\n/// Eine Aufgabe" in text
    assert text.endswith("=== ZIEL ===\nSchreibe den ganzen Inhalt von lib/aufgaben_liste.dart. Antworte nur mit einem "
                         "Codezaun ```dart, ohne Text davor oder danach.\n")
    assert "test/aufgaben_liste_test.dart" not in text, "die Prüfung erst, wenn sie rot ist"


@pytest.mark.parametrize("sprache, still", [("flutter", True), ("php", False), ("js", False)])
def test_die_umgebung(monkeypatch, sprache, still):
    gesehen = {}

    def lauf(befehl, **werte):
        gesehen.update(werte["env"])
        return subprocess.CompletedProcess(befehl, 0, "", "")
    dart = probe.STILL[".dart"]
    for name in dart:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HOME", "/heim/jemand")
    monkeypatch.setattr(probe.subprocess, "run", lauf)
    aufgabe = next(a for a in probe.aufgaben(sprache) if not a.get("datenbank"))
    ort = probe._ort(aufgabe)
    try:
        assert probe.pruefen(aufgabe, "", ort) == (True, "")
    finally:
        shutil.rmtree(ort, ignore_errors=True)
    assert all((gesehen.get(k) == v) == still for k, v in dart.items())
    assert gesehen["HOME"] == "/heim/jemand" and gesehen["PATH"] == os.environ["PATH"]
