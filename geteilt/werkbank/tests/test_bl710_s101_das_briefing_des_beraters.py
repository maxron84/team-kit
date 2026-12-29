"""Welle S101 (Kit-BL-710): das Briefing des Beraters, halb so lang.

DER ANLASS (2026-12-28, Durchsicht des local kit, Kit-BL-687)
    463 Zeilen, 14.600 Token, ein Fünftel seines Fensters bei jeder Anfrage. Fast jede Regel kam aus einem echten Fehler,
    aber vieles sagen stand, fakten, handabnahme und die Hinweise des Vermittlers inzwischen selbst, genau dann, wenn es
    dran ist. Im Feld übersah er, was in Zeile 460 stand („Lies keine Datei ganz“), schrieb zwischendurch Englisch und
    fragte mit einem Werkzeug, das der Text nicht kannte.

GEPRÜFT
    Länge und Form, dass die Werkzeuge des Kits lesen, was der Text vorschreibt, und dass jede Regel noch dasteht. Ob
    ein Modell danach handelt, zeigt kein Test: Die Gespräche aus dem Feld, je mit altem und neuem Text nachgespielt,
    stehen in plans/uebergabe-skizze-h.md, Welle S101.
"""
import re
from pathlib import Path

import pytest

import fakten
import frankfix
import planer
import stand
import werkbank

KIT = Path(__file__).resolve().parents[3]
DATEI = KIT / "bootstrap" / "consultant.md"
pytestmark = pytest.mark.skipif(not DATEI.is_file(), reason="consultant.md liegt nur im Kit")
FUELL = {"PYTHON": "python3", "PRODUKTIVCODE": "src/", "TEST_ORDNER": "tests", "PLAN_ORDNER": "plans", "RUF": "./",
         "ENDUNG": ".sh", "TEMP": "/tmp", "ENDE": '; echo "Exit $?"'}


def _text():
    text = DATEI.read_text(encoding="utf-8")
    for name, wert in FUELL.items():
        assert "{{%s}}" % name in text, f"{name}: Fehlt ein Platzhalter, kann kein Update die Datei mehr heben"
        text = text.replace("{{%s}}" % name, wert)
    assert "{{" not in text
    return text


def _abschnitt(kopf):
    text = re.sub(r"(?ms)^```text\n.*?^```\n", "", _text())  # die Vorlage des Auftrags hat eigene Überschriften
    i = text.index(f"\n## {kopf}")
    j = text.find("\n## ", i + 4)
    return " ".join(text[i:j if j > 0 else None].split())


def test_er_passt_ins_fenster():
    zeilen = DATEI.read_text(encoding="utf-8").splitlines()
    assert len(zeilen) <= 270 and max(map(len, zeilen)) <= 120
    assert len("\n".join(zeilen).encode()) / 3 <= 8000, "mehr als 8000 Token: Was sagt ein Werkzeug schon selbst?"
    assert "Kit-BL" not in "\n".join(zeilen), "die Geschichte hinter einer Regel steht im Archiv, nicht hier"


# Je Abschnitt, was nicht fehlen darf: Jede dieser Regeln kam aus einem Fehler im Feld.
REGELN = {
    "Was immer gilt": ("Du schreibst Deutsch", "englische Anleitung von Cline", "nach einer Verdichtung", "fünf Schritte",
                       "aus einer Quelle, die du jetzt gelesen hast", "Was der Mensch sah, stimmt", "höchstens 60 Zeilen",
                       "`search_codebase`", "nur Dateien überstehen eine Verdichtung", "nie zum Abtippen", "`&&`"),
    "So antwortest du": ("Kurz und für Dummies", "Ausführlich", "höchstens eine Frage", "**A** ist deine Empfehlung",
                         "`ask_question`", "alle wie empfohlen", "nie aus einer Antwort heraus", "Jetzt du:",
                         'echo "Exit $?"'),
    "Deine Grenzen": ("`src/` und `tests` änderst du nie", "`team/`", "nie `git add -A`", "Nie `git reset`, nie pushen",
                      "auch eine, die git ignoriert", "startest du nicht", "Kosten buchst du nicht", "LM Studio steuert nur",
                      "werkbank.py suite", "beutebuch.py set", "Neue Funde trägst du nie ein", "nur in diesem Projekt"),
    "Was der Mensch sagt": ("„Specs“", "`AGENTS.md`", "neben einem „Weiter“", "im Auftrag wiederholst du sie nicht",
                            "werkbank.py android", "werkbank.py app", "root und Lizenzen von Google", "werkbank.py strom",
                            "`steckdose 85`", "werkbank.py diagramm", "`werkbank.py datenbank zurueck`",
                            "einstellen --laufendes", "nie in den Chat"),
    "Schritt 1: der Auftrag": ("**Vor der ersten Kaskade**", "was jeder von so einem Programm erwartet", "3 bis 5 Stufen",
                               "die höchste Nummer", "Zeichen für Zeichen", "Platzhalter", "erscheint nicht mehr",
                               "nennst du die Schreibweisen", "`Geänderte Datei: <Pfad>`", "der neue Code es noch liest",
                               "die Funktion, die ihn erzeugt", "ihre Reproschritte", "als letztes Argument",
                               "Nie aus dem Gedächtnis", "in keine Datei", "`src/logik/`", "speichert es nach jeder Änderung",
                               "Dateien öffnen oder ablegen"),
    "Selbst fahren": ("wörtlich in ihren vier Zeilen", "werkbank.py fahren", "Danach rufst du nichts weiter auf",
                      "ohne neue Frage", "Weiter mit K<N>.", "keine Freigabe", "hältst du den Plan gegen den Auftrag",
                      "nie im Code des Kits", "committest du nie", "bringt nichts Neues", "sieht ihn nur kein Test",
                      "schon vor der Kaskade rot"),
    "Handabnahme": ("werkbank.py handabnahme", "startest du dafür nicht", "ist es B", "den Frank-Fix vor"),
    "Frank-Fix": ("werkbank.py absturzprobe", "--ohne-datenbank", "fasst du nie an", "--verwerfen", "--geprueft",
                  "`Aus: <Notiz>`", "Ohne sein A schreibst du keine Zeile"),
    "Wo du nachliest": ("<Befehl> --hilfe", "nie ganz", "werkbank.py wissen", "höchstens drei", "Nach Exit 8"),
}


@pytest.mark.parametrize("kopf", REGELN)
def test_keine_regel_ging_verloren(kopf):
    text = _abschnitt(kopf)
    assert [r for r in REGELN[kopf] if r not in text] == []


def test_was_er_schreibt_lesen_die_werkzeuge(monkeypatch, tmp_path):
    """Der Kopf des Auftrags, der Block des Frank-Fix und die sechs Antworten, so wie sie im Text stehen."""
    (tmp_path / ".clinerules").mkdir()
    (tmp_path / ".clinerules" / "consultant.md").write_text(_text(), encoding="utf-8")
    monkeypatch.setattr(fakten, "WURZEL", tmp_path)
    for n, wort in ((1, "erfüllt oder nicht"), (2, "Versuche"), (3, "Status und Angreifer"), (4, "ausgeliefert"),
                    (5, "Was offen bleibt"), (6, "zehn Sätze")):
        assert wort in fakten.verlangt(n), n
    vorlage, block = re.findall(r"(?ms)^```text\n(.*?)^```", _text())
    for zeile in ("**Plan:** Kaskade <N> — <Titel>", "**Typ:** Bau", "**Auftrag:**", "**Vorbild:**", "## Lage",
                  "## Entscheide", "## Schnittstelle"):
        assert zeile in vorlage, zeile
    fund = (block.replace("<Titel in wenigen Worten>", "Leerer Eintrag").replace("<kritisch, hoch, mittel oder klein>", "mittel")
            .replace("<Aufruf mit Eingabe, oder was er in der App tat>", "Leerzeichen eingeben, Eintragen drücken")
            .replace("<was gelten soll>", "kein leerer Eintrag").replace("<was gelten muss>", "Die Liste bleibt leer.")
            .replace("<was das Programm stattdessen tut>", "Ein leerer Eintrag erscheint.").replace("<datei>", "logik/a.dart"))
    assert len(frankfix.eintraege(fund)) == 1, frankfix.eintraege(fund)


def test_werkzeuge_und_text_empfehlen_dasselbe():
    """Bis Welle S101 hieß B bei einer Vermutung je nach Stelle „nächste Kaskade“ oder „nicht weiter verfolgen“."""
    for text in (Path(stand.__file__).read_text(encoding="utf-8"), Path(fakten.__file__).read_text(encoding="utf-8"),
                 _abschnitt("Frank-Fix")):
        glatt = " ".join(re.sub(r'"\s*\n\s*"', "", text).split())
        assert re.search(r"B(:| —) die nächste Kaskade behebt (ihn|sie|es); C(:| —) nicht weiter verfolgen", glatt)


def test_die_hilfe_zu_einem_befehl_ist_kurz(capsys):
    """`werkbank.py <Befehl> --hilfe` endete mit Exit 2, und die ganze Hilfe ist ein Drittel seines Fensters."""
    assert werkbank.main(["strom", "--hilfe"]) == 0
    aus = capsys.readouterr().out
    assert aus.startswith("  strom [<cent>]") and "  datenbank" not in aus and len(aus) < 2500
    assert werkbank.hilfe_zu("unsinn") == "" and planer is not None
