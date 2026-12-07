"""Abnahme K12, Stufe 5 (BL-19): Formprüfung und Auftrag für den Text „Für Menschen“. Die Texte aus
K10 und K11 sind in Form, der aus K9 nennt eine Fundnummer."""
import re
from pathlib import Path

import abschluss
import bauauftrag

WURZEL = Path(__file__).resolve().parent.parent
SATZ = "Das ist ein Satz mit 3,68 USD und 24.000 Token. "


def _fuer_menschen(n):
    text = (WURZEL / f"plans/kaskade-{n}-abschluss.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    return re.search(r"^## 0\. Für Menschen\n\n(.*?)\n\n## 1", text, flags=re.S | re.M).group(1)


def test_saetze():
    assert abschluss.formfehler(SATZ * 3) == []
    assert abschluss.formfehler(SATZ * 10) == []
    assert abschluss.formfehler("Frage? Ja! Gut.") == []
    assert abschluss.formfehler(SATZ * 11) == ["Sätze: 11"]
    assert abschluss.formfehler(SATZ * 2) == ["Sätze: 2"]


def test_laenge_ueberschrift_hash_pfad_nummer():
    lang = "Wort " * 399 + "Ende. Zwei. Drei."
    assert abschluss.formfehler(lang) == [f"Zeichen: {len(lang)}"]
    assert abschluss.formfehler("# Titel\n" + SATZ * 3) == ["Überschrift"]
    assert abschluss.formfehler("Commit 31390e2 steht. " + SATZ * 2) == ["Hash"]
    assert abschluss.formfehler("Datei src/bau.py geändert. " + SATZ * 2) == ["Pfad"]
    assert abschluss.formfehler("Ordner C:\\temp geleert. " + SATZ * 2) == ["Pfad"]
    assert abschluss.formfehler("Fund HM-53 behoben. " + SATZ * 2) == ["Nummer"]
    assert abschluss.formfehler("Siehe BL-20 dort. " + SATZ * 2) == ["Nummer"]
    assert abschluss.formfehler("Das Wort deadbeef bleibt. " + SATZ * 2) == []   # keine Ziffer
    assert abschluss.formfehler("Die Zahl 1234567 bleibt. " + SATZ * 2) == []    # kein Buchstabe
    assert abschluss.formfehler("Der Befehl `bau` lief. " + SATZ * 2) == []      # Backticks erlaubt
    assert abschluss.formfehler("# T\nsrc/x.py " + SATZ * 11) == ["Sätze: 11", "Überschrift", "Pfad"]


def test_auftrag_menschen():
    a = abschluss.auftrag_menschen("Thema X", "Auftrag Y", "| T |", "1. Abnahme und Qualitäts-Gates:\nja")
    assert a == (abschluss.AUFTRAG_MENSCHEN + "\n\n=== THEMA ===\nThema X\n\n=== AUFTRAG ===\nAuftrag Y\n\n"
                 "=== TABELLEN ===\n| T |\n\n=== ANTWORTEN ===\n1. Abnahme und Qualitäts-Gates:\nja\n")
    for regel in ("Für Menschen", "Drei bis zehn Sätze", "2.000 Zeichen", "Commit-Hashes", "Dateipfade",
                  "HM-53", "BL-20", "nichts dazu erfinden"):
        assert regel in abschluss.AUFTRAG_MENSCHEN, regel
    assert not abschluss.AUFTRAG_MENSCHEN.endswith("\n")
    assert bauauftrag.modell_fuer(a) == bauauftrag.MODELL_TURBO


def test_wiederholung_menschen():
    assert abschluss.wiederholung_menschen("AUFTRAG\n", "alter Text", ["Hash", "Pfad"]) == (
        "AUFTRAG\n\n=== DEIN VORIGER TEXT ===\nalter Text\n\n=== FEHLER ===\nHash; Pfad\n"
        "Schreib den Text neu, ohne diese Fehler.\n")
