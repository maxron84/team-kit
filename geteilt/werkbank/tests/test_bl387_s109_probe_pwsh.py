"""Skizze H, Welle S109 (Kit-BL-387): die Probe für PowerShell, bevor das Kit PowerShell lernt.

DER ANLASS
    Der Owner am 2026-12-08, wörtlich: „Außerdem noch alles für Windows vorbereiten, Werkbank soll dort pwsh lernen, ins
    Backlog damit.“ und „Pwsh wird auf der Windowsmaschine integriert, nur zur Erinnerung, also nicht auf dieser hier.“
    Am 2026-12-16: „PowerShell ganz hinten dran, Windows Maschine.“ Wie vor jeder Sprache (Kit-BL-394) zeigt erst eine
    Probe, ob das lokale Modell sie trägt. Das erste Projekt darin rechnet mit boolescher Algebra (Kit-BL-636); fünf der
    zwölf Aufgaben kommen darum aus diesem Gebiet.

WAS HIER GEPRUEFT WIRD
    (1) Die zwölf Aufgaben unter proben/pwsh/: Rechnen, Text, eine Klasse, eine Wahrheitstabelle, JSON, die Pipeline, ein
        Programm mit Argumenten und Exit-Code, ein Ausdruck, einen Test schreiben, einen Fehler beheben, ein Lösungsweg,
        zufällige Aufgaben.
    (2) Jede ist mit ihrer Lösung grün und ohne sie (oder mit dem Code von vorher) rot. Geprüft wird mit einem Prüfskript
        in PowerShell, ohne Pester und ohne Module aus der Galerie; ein Test des Modells ist pytest und ruft pwsh.
    (3) Fehler, die in dieser Sprache leicht passieren, fallen auf.
    (4) Die rote Ausgabe, die das Modell liest, kommt ohne Farbe.
    (5) Die Anfrage nennt PowerShell und zäunt .ps1 als powershell ein; die Prüfung sieht das Modell erst, wenn sie rot
        ist.
"""
import shutil

import pytest

import probe
import wissen

PWSH = pytest.mark.skipif(shutil.which("pwsh") is None, reason="pwsh fehlt (die Probe für PowerShell braucht es)")
AUFGABEN = probe.aufgaben("pwsh")
LOESUNGEN = probe.PROBEN / "pwsh" / "loesungen"


def _loesung(name):
    return next(LOESUNGEN.glob(name + ".*")).read_text(encoding="utf-8")


def _pruefen(aufgabe, inhalt):
    ort = probe._ort(aufgabe)
    try:
        return probe.pruefen(aufgabe, inhalt, ort)
    finally:
        shutil.rmtree(ort, ignore_errors=True)


def test_die_aufgaben_fuer_powershell():
    assert [a["name"] for a in AUFGABEN] == ["01-rechnen", "02-text", "03-konto", "04-wahrheitstabelle",
                                             "05-einstellungen", "06-pipeline", "07-programm", "08-ausdruck",
                                             "09-test-schreiben", "10-fehler-beheben", "11-loesungsweg", "12-aufgaben"]
    for a in AUFGABEN:
        assert a["titel"] and a["auftrag"], a["name"]
        assert a["ziel"].endswith(".py" if a["name"] == "09-test-schreiben" else ".ps1"), a["name"]
        assert a["pruefungen"] or a["name"] == "10-fehler-beheben", a["name"]
        assert "Pester" not in str(a) and "Install-Module" not in str(a), a["name"]
        # Get-Date, Get-Random und das Netz: Keine Aufgabe hängt daran, wann und wo sie läuft
        assert not any(w in _loesung(a["name"]) for w in ("Get-Date", "Get-Random", "Invoke-WebRequest")), a["name"]
    assert "PowerShell 7" in probe.SPRACHEN["pwsh"] and "ohne Pester" in probe.SPRACHEN["pwsh"]
    assert probe.sprachen() == ["flutter", "js", "php", "pwsh"]
    assert {wissen.name(n) for n in ("pwsh", "PowerShell", "ps1")} == {"pwsh"}


@PWSH
@pytest.mark.parametrize("aufgabe", AUFGABEN, ids=[a["name"] for a in AUFGABEN])
def test_jede_aufgabe_ist_mit_ihrer_loesung_gruen_und_ohne_rot(aufgabe):
    gruen, ausgabe = _pruefen(aufgabe, _loesung(aufgabe["name"]))
    assert gruen, ausgabe[-1500:]
    rot, _ = _pruefen(aufgabe, aufgabe["dateien"].get(aufgabe["ziel"], ""))
    assert not rot, "ohne Lösung (oder mit dem Code von vorher) muss die Prüfung rot sein"


@PWSH
@pytest.mark.parametrize("name, alt, neu", [
    # die Datei fängt beim Laden schon an
    ("07-programm", "if ($MyInvocation.InvocationName -ne '.') {", "if ($true) {"),
    # -or liest die rechte Seite nicht mehr, wenn die linke schon wahr ist: Der Rest des Ausdrucks bleibt liegen
    ("08-ausdruck", "$rechts = Read-Und $Rest $Werte\n        $wert = $wert -or $rechts",
     "$wert = $wert -or (Read-Und $Rest $Werte)"),
    # -replace unterscheidet Groß und Klein nicht, -match auch nicht
    ("08-ausdruck", "$teil -cnotmatch '^[A-Z]$'", "$teil -notmatch '^\\S+$'"),
    ("05-einstellungen", "-Encoding utf8NoBOM", "-Encoding utf8BOM"),
    ("06-pipeline", "@{ Expression = 'Value'; Descending = $true }, @{ Expression = 'Name' }",
     "@{ Expression = 'Value'; Descending = $true }"),
    ("10-fehler-beheben", "$platz = $nummer", "$platz++")], ids=str)
def test_ein_fehler_in_der_loesung_ist_rot(name, alt, neu):
    loesung = _loesung(name)
    assert loesung.count(alt) == 1, name
    gruen, _ = _pruefen(next(a for a in AUFGABEN if a["name"] == name), loesung.replace(alt, neu))
    assert not gruen


@PWSH
def test_die_rote_ausgabe_kommt_ohne_farbe():
    gruen, ausgabe = _pruefen(AUFGABEN[0], "function Get-Summe { throw 'kaputt' }\n")
    assert not gruen and ausgabe and "\x1b" not in ausgabe


def test_die_anfrage_in_powershell():
    a = next(x for x in AUFGABEN if x["name"] == "11-loesungsweg")
    text = probe.anfrage(a, "pwsh")
    assert text.startswith(probe.EINLEITUNG.format(sprache=probe.SPRACHEN["pwsh"]))
    assert "=== DATEIEN ===\n--- src/baum.ps1 ---\n```powershell\n" in text
    assert text.endswith("=== ZIEL ===\nSchreibe den ganzen Inhalt von src/loesungsweg.ps1. Antworte nur mit einem "
                         "Codezaun ```powershell, ohne Text davor oder danach.\n")
    assert not any(p in text for p in a["pruefungen"]), "die Prüfung erst, wenn sie rot ist"
    assert probe.zaun("x.ps1") == "powershell"
