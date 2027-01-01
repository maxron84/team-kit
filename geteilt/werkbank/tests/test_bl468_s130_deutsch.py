"""Welle S130 (Kit-BL-468): Karten für die deutsche Sprache.

DER ANLASS (2027-01-01)
    Der Owner, wörtlich: „Wir benötigen für geteilt/werkbank/wissen einen Abschnitt für die deutsche Sprache, nicht
    jedes Modell ist gut darin.“ Gewünscht hatte er es schon am 2026-12-14, der Entwurf lag seitdem in Kit-BL-468.
    Nachgezählt in 2381 Texten, die das Hausmodell als Berater geschrieben hat: 238 von
    1022 Zitaten schließen mit dem geraden Zeichen, und statt „ich committe“ (37-mal) steht dort 193-mal
    „committiere“, „commite“ oder „committle“.

GEPRÜFT
    (1) Die Karten halten ihre eigenen Regeln: Jedes Zitat öffnet mit „ und schließt mit “, und ihr Code rechnet richtig.
    (2) plan gibt einer Stufe, in der jemand etwas liest, genau eine Karte mit, nach denen der Programmiersprache und
        vor dem Auftrag; eine Stufe, die nur rechnet, speichert oder färbt, bekommt keine. Reicht das Fenster nicht,
        fällt sie zuerst weg. Der Plan nennt sie unter Annahmen.
    (3) Der Berater findet sie, auch unter anderem Namen, und sein Briefing nennt sie dort, wo er Texte schreibt.
    Ob ein Modell danach besser schreibt, zeigt kein Test: Das steht in plans/uebergabe-skizze-h.md, Welle S130.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import abschluss
import bauauftrag
import fakten
import planer
import wege
import wissen

KIT = Path(__file__).resolve().parents[3]
KARTEN = {k.datei[:-3]: wissen.lesen("deutsch", k) for k in wissen.index("deutsch")}
JS, PY = wege.SPRACHEN["js"], planer.PY


def _stufe(datei, titel, inhalt, nr=1):
    return {"nr": nr, "titel": titel, "datei": datei, "neu": True, "funktionen": [], "inhalt": inhalt}


# --- (1) die Karten -------------------------------------------------------------------------------------------------

def test_deutsch_hat_sieben_karten_die_fuer_eine_stufe_vorn():
    assert list(KARTEN) == ["programm", "website", "zahlen", "antworten", "schreibung", "grammatik", "stil"]
    assert wissen.TEXTE == ("programm.md", "website.md", "zahlen.md")


@pytest.mark.parametrize("name", [*KARTEN, "index"])
def test_jedes_zitat_schliesst_wie_die_karte_es_verlangt(name):
    text = KARTEN.get(name) or (wissen.ORDNER / "deutsch" / wissen.INDEX).read_text(encoding="utf-8")
    ohne = re.sub(r"(?ms)^```(?!text).*?^```$|`[^`\n]*`", "", text)
    if name == "schreibung":  # sie zeigt die Zeichen selbst und einmal den Fehler
        for zeigt in ("unten mit „ und schließt oben mit “", 'gerade Zeichen "', "hinter dem “", "endet es mit “",
                      '„Die Liste ist leer":'):
            assert ohne.count(zeigt) == 1, zeigt
            ohne = ohne.replace(zeigt, "")
    assert '"' not in ohne and "”" not in ohne and "..." not in ohne.replace("„Lädt...“", ""), name
    tiefe = 0
    for z in ohne:
        tiefe += {"„": 1, "“": -1}.get(z, 0)
        assert 0 <= tiefe <= 1, name
    assert tiefe == 0, name


def test_keine_karte_schreibt_selbst_was_sie_verbietet():
    """Außer in „Nicht so“, in der Tabelle und in den Zeilen, die den Fehler nennen, steht in keiner Karte einer."""
    for name, text in KARTEN.items():
        regel = re.sub(r"„[^“]*“|`[^`]*`", "", text.split("\n## Nicht so\n")[0]).lower()
        for wort in ("welcher ", "committier", "verifizier", "durchgeführt", "daß", "muß", "erfolgreich"):
            assert wort not in regel or name == "stil", f"{name}: {wort}"


def test_die_beispiele_der_zahlen_rechnen_richtig():
    bloecke = dict(wissen.codebloecke(KARTEN["zahlen"]))
    raum = {}
    exec(compile(bloecke["python"], "zahlen.md", "exec"), raum)
    assert [raum["euro"](c) for c in (123450, 5, 0, -1250)] == ["1.234,50 €", "0,05 €", "0,00 €", "-12,50 €"]
    if shutil.which("php"):
        r = subprocess.run(["php", "-r", bloecke["php"] + "echo euro(123450), '|', euro(5), '|', euro(-1250);"],
                           capture_output=True, text=True, encoding="utf-8", timeout=30)
        assert r.stdout == "1.234,50 €|0,05 €|-12,50 €", r.stderr
    if shutil.which("node"):
        code = bloecke["javascript"].replace("export ", "") + (
            "console.log(JSON.stringify([euro(123450), euro(5), datum('2026-12-31'), "
            "['Zebra', 'Ähre', 'Apfel', 'Öl'].sort(nachAlphabet)]));")
        r = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=30)
        soll = ["1.234,50 €", "0,05 €", "31.12.2026", ["Ähre", "Apfel", "Öl", "Zebra"]]
        assert json.loads(r.stdout) == soll, r.stderr


# --- (2) plan -------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("datei, titel, inhalt, karte", [
    ("src/oberflaeche/ausleihen_liste.dart", "Die Liste", "zeigt je Ausleihe eine Zeile", "programm"),
    ("src/oberflaeche/spiel.js", "Klicks und Anzeige", "zeichnet das Brett und zeigt, wer am Zug ist", "programm"),
    ("src/index.html", "Die Seite", "Titel, das leere Brett und der Knopf Neues Spiel", "programm"),
    ("src/index.php", "Alle Buchungen", "mit Datum und Betrag, darunter ein Formular mit dem Knopf Neu", "programm"),
    ("src/sichern.sh", "Sicherung anlegen", "fehlt der Ordner, eine Meldung auf stderr und Exit 1", "programm"),
    ("src/zettel.ps1", "Das Programm", "zeigt das Menü und fragt nach dem Namen", "programm"),
    ("src/impressum.html", "Impressum anlegen", "die Anschrift als Abschnitt", "website"),
    ("src/projekte.html", "Projekte", "drei Projekte je mit Überschrift, Absatz und Verweis", "website"),
    ("src/logik/betrag.php", "Beträge lesen und schreiben", "betrag_text(cent) liefert „1.234,50“", "zahlen"),
    ("src/logik/regeln.js", "Regeln des Bretts", "zugMoeglich(brett, zeile) liefert true oder false", None),
    ("src/daten/speicher.dart", "Speichern und laden", "lade und speichere; unlesbar liefert null", None),
    ("src/tabelle.py", "Tabelle rechnen", "zählt Punkte und Tore und sortiert", None),
    ("src/stil/style.css", "Der Stil", "Farben, Abstand, das Menü als Knopf auf dem Handy", None),
])
def test_wer_etwas_zeigt_bekommt_eine_karte(datei, titel, inhalt, karte):
    karten = planer._deutsch({"text": "Ein Programm mit Knopf, Meldung und Überschrift."}, _stufe(datei, titel, inhalt))
    assert [k.datei for k, _ in karten] == ([f"{karte}.md"] if karte else [])


SEITE = [_stufe("src/impressum.html", "Impressum anlegen", "die Anschrift als Abschnitt"),
         _stufe("src/stil/style.css", "Der Stil", "Farben und Abstand", 2)]
AUFTRAG = {"text": "**Plan:** Kaskade 1\n---\n## Schnittstelle\n- src/impressum.html (neu)\n", "dateien": [],
           "sprache": JS}


def test_sie_steht_nach_den_karten_der_sprache_und_vor_dem_auftrag(tmp_path):
    text = planer.anfrage_vorlage(AUFTRAG, tmp_path, SEITE, [], SEITE[0])
    stellen = [text.index(f"\n=== {x} ===\n") for x in ("WISSEN", "DEUTSCH", "AUFTRAG")]
    assert stellen == sorted(stellen)
    teil = text[stellen[1]:stellen[2]]
    assert teil.count("--- wissen/deutsch/") == 1 and KARTEN["website"].rstrip() in teil
    assert "Die Regeln oben und der Auftrag gehen vor" in teil and "bleibt Zeichen für Zeichen" in teil
    assert "=== DEUTSCH ===" not in planer.anfrage_vorlage(AUFTRAG, tmp_path, SEITE, ["TEXT"], SEITE[1])


def test_reicht_das_fenster_nicht_faellt_sie_zuerst_weg(tmp_path, monkeypatch, capsys):
    ganz = planer.anfrage_vorlage(AUFTRAG, tmp_path, SEITE, [], SEITE[0])
    sprache = len(planer._wissen(AUFTRAG, SEITE[0]))
    assert sprache
    ohne = ganz[:ganz.index("\n=== DEUTSCH ===\n")] + ganz[ganz.index("\n=== AUFTRAG ===\n"):]
    monkeypatch.setitem(bauauftrag.GRENZE, planer.MODELL, bauauftrag.schaetze(ohne) + 10)
    assert planer.anfrage_vorlage(AUFTRAG, tmp_path, SEITE, [], SEITE[0]) == ohne
    assert f"das Fenster trägt {sprache} von {sprache + 1} Karten des Wissens" in capsys.readouterr().err


def test_der_plan_nennt_sie_unter_annahmen(monkeypatch, tmp_path):
    zeilen = planer._wissen_annahme(AUFTRAG, SEITE).splitlines()
    assert len(zeilen) == 2 and zeilen[0].startswith("- Wissen in der Anfrage nach der Vorlage (werkbank.py wissen js ")
    assert zeilen[1] == "- Dazu für die Texte darin (werkbank.py wissen deutsch <thema>): Stufe 1: website."
    assert len(planer._wissen_annahme(AUFTRAG, SEITE[1:]).splitlines()) == 1
    monkeypatch.setattr(wissen, "ORDNER", tmp_path / "leer")
    assert planer._wissen_annahme(AUFTRAG, SEITE) == "" and planer._deutsch(AUFTRAG, SEITE[0]) == []


# --- (3) der Berater und der Abschluss --------------------------------------------------------------------------------

def test_die_mehrzahl_aus_dem_feld_steht_dort_wo_sie_gebraucht_wird():
    """„6 Läufe, 5 Hälte“ stand in den Antworten zum Abschluss, „sechs von sieben Läufern“ im Abschnitt für Menschen."""
    assert "ein Lauf, zwei Läufe, nach zwei Läufen; ein Halt, zwei Halte, mit zwei Halten" in abschluss.AUFTRAG_MENSCHEN
    assert "der Halt, die Halte;" in KARTEN["antworten"] and "der Lauf, die Läufe;" in KARTEN["antworten"]
    assert "ein Halt, zwei Halte; ein Lauf, nach zwei Läufen" in Path(fakten.__file__).read_text(encoding="utf-8")



@pytest.mark.parametrize("name", ["deutsch", "Deutsch", "de", "german"])
def test_das_verb_zeigt_eine_karte(name, capsys):
    assert wissen.main([name, "programm"]) == 0
    assert capsys.readouterr().out == KARTEN["programm"]


def test_das_verb_nennt_sie_bei_den_sprachen(capsys):
    assert wissen.main([]) == 0
    aus = capsys.readouterr().out
    assert re.search(r"(?m)^  deutsch +7 Karten$", aus) and "deutsch sagt, wie es Texte für Menschen schreibt:" in aus


@pytest.mark.skipif(not (KIT / "bootstrap" / "consultant.md").is_file(), reason="consultant.md liegt nur im Kit")
def test_das_briefing_nennt_sie_dort_wo_er_texte_schreibt():
    text = " ".join((KIT / "bootstrap" / "consultant.md").read_text(encoding="utf-8").split())
    satz = ("Texte, die der Mensch liest, schreibst du nach `werkbank.py wissen deutsch programm`, für eine Website "
            "nach `wissen deutsch website`; `plan` sucht sie Zeichen für Zeichen im Code:")
    assert satz in text and text.index("## Schritt 1: der Auftrag") < text.index(satz) < text.index("## Selbst fahren")
