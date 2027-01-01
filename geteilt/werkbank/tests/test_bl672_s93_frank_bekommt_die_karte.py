"""Welle S93 (Kit-BL-672): Frank bekommt die Karte, die zu seinem Fund passt.

DER ANLASS (2026-12-28, Generalprobe zu Flutter)
    „Wenn ich aus Versehen eine Aufgabe wegwische, ist sie sofort weg.“ Frank baute ein „Rückgängig“ in die Meldung, im
    ersten Versuch grün. Eine abgehakte Aufgabe kam damit ohne ihren Haken zurück, und die Meldung blieb für immer
    stehen: In Flutter verschwindet eine Meldung mit Knopf nicht von selbst. Beides steht in der Karte `dialoge`, nur
    bekam Frank keine. Planer und Testschreiber haben ihre seit S9a und S10a, und eine Stufe bringt ihren Code aus dem
    Plan mit.

GEPRÜFT
    Welche Karte es ist: zuerst die, die die Meldung des roten Tests zitiert, sonst die nach dem Titel des Funds, dann
    nach dem, was er beschreibt; in Flutter nur aus denen zum Ordner der Datei, nie die zu den Tests. Dass sie in der
    Anfrage an das Modell steht, vor der Aufgabe, mit dem Satz, dass der Fix nur ändert, was der Fund verlangt. Und dass
    jede andere Stufe ihre Anfrage behält, Zeichen für Zeichen.
"""
from pathlib import Path

import pytest

import bau
import bauauftrag
import frank
import kitpfade
import wissen
from modellwahl import MODELL_TURBO
from test_bau import NEU, _commit, _git, _schreibe, projekt  # noqa: F401  (projekt ist eine Fixture)
from test_kit_s9a_wissen import _ordner

HAUPTSEITE = "src/oberflaeche/hauptseite.dart"
WISCHEN = ("- **Angreifer**: Mensch (Frank-Fix)\n- **Status**: an Frank übergeben\n"
           "- **Reproschritte**: 1. Aufgabe in der Liste nach links wischen\n"
           "- **Erwartung**: Zusicherung \"Die gelöschte Aufgabe ist wiederherstellbar\": Unten erscheint eine\n"
           "  Meldung mit einem Knopf „Rückgängig“.\n"
           "- **Realität**: Die Aufgabe ist sofort und endgültig weg.\n"
           "- **Ort des Fixes**: `src/oberflaeche/hauptseite.dart`\n- **Reproducer-Test**: `tests/test_hm2.py`\n")


def _namen(karten):
    return [k.datei for k, _ in karten]


def _auftrag(plan, titel="Wischen löscht ohne Rückfrage (HM-2)", aufgabe=WISCHEN, aendern=(HAUPTSEITE,)):
    return bauauftrag.Bauauftrag(plan=plan, stufe=1, titel=titel, aufgabe=aufgabe, aendern=list(aendern))


# --- welche Karte -----------------------------------------------------------------------------------------------------

def test_der_titel_des_funds_entscheidet_dann_was_er_beschreibt(tmp_path, monkeypatch):
    monkeypatch.setattr(wissen, "ORDNER", _ordner(tmp_path, [
        ("a.md", "A", "Datei, Pfad", "a"), ("b.md", "B", "Rückfrage", "b"), ("tests.md", "Tests", "Test, Pfad", "t")]))
    assert _namen(wissen.zum_fund("test", "Löscht ohne Rückfrage", "Eine Datei, ein Pfad")) == ["b.md"]
    assert _namen(wissen.zum_fund("test", "Löscht zu viel", "Eine Datei, ein Pfad")) == ["a.md"]
    assert _namen(wissen.zum_fund("test", "Der Test", "ein Test")) == [], "die Karte zu den Tests bekommt Frank nie"
    assert wissen.zum_fund("test", "nichts davon", "gar nichts") == []
    assert wissen.zum_fund("gibt es nicht", "Rückfrage", "") == []


def test_eine_zitierte_meldung_geht_vor(tmp_path, monkeypatch):
    monkeypatch.setattr(wissen, "ORDNER", _ordner(tmp_path, [
        ("tests.md", "Tests", "Test", "„setState() called after dispose()“"), ("a.md", "A", "Rückfrage", "a"),
        ("b.md", "B", "nirgends", "Sonst kommt „setState() called after dispose()“.")]))
    ausgabe = "E  DartFehler: setState() called after dispose(): _SeiteState#1\n"
    assert _namen(wissen.zum_fund("test", "Rückfrage fehlt", "", ausgabe)) == ["b.md"]
    assert _namen(wissen.zum_fund("test", "Rückfrage fehlt", "", "E  assert False\n")) == ["a.md"]


def test_in_flutter_nur_karten_zu_den_ordnern_der_dateien():
    titel = "Wischen löscht ohne Rückfrage"
    assert _namen(wissen.zum_fund("flutter", titel, WISCHEN, "", [HAUPTSEITE])) == ["dialoge.md"]
    # „löschen“ und „Meldung“ passen auch hier zu den Dialogen, in src/daten/ gibt es aber keine
    text = "speichern verschluckt einen Fehler, die Meldung fehlt"
    assert _namen(wissen.zum_fund("flutter", text, "", "", ["src/daten/speicher.dart"])) == ["speicher.md"]
    # Liegt der Fix in zwei Ordnern, zählen die Karten zu beiden
    beide = ["src/daten/speicher.dart", HAUPTSEITE]
    assert _namen(wissen.zum_fund("flutter", "Löschen ohne Rückfrage", "", "", beide)) == ["dialoge.md"]


# nach den Karten für Texte und für den Browser fragt Frank nie: bau nimmt die Sprache der Datei
@pytest.mark.parametrize("sprache", [s for s in wissen.sprachen() if s not in (wissen.DEUTSCH, wissen.WEB)])
def test_jede_sprache_hat_eine_karte_fuer_einen_fehler_ohne_meldung(sprache):
    karten = wissen.zum_fund(sprache, "Ungültige Eingabe endet ohne Meldung", "Realität: Es erscheint keine Meldung.")
    assert len(karten) == 1 and _namen(karten) != ["tests.md"]


# --- die Anfrage ------------------------------------------------------------------------------------------------------

@pytest.fixture
def texte(monkeypatch):
    monkeypatch.setattr(bau.bausteine, "git", lambda wurzel, *a: "src/main.dart\n" + HAUPTSEITE + "\n")
    return "Regeln.\n\n=== AUFGABE ===\nDer Fund.\n"


def test_die_karte_steht_vor_der_aufgabe(tmp_path, texte, capsys):
    text = bau.mit_karte(tmp_path, _auftrag("plans/frank/hm-2.md"), texte, "", "flutter", MODELL_TURBO)
    assert text.startswith("Regeln.\n\n=== WISSEN ===\n") and text.endswith(
        f"\n{bau.NUR_DER_FUND}\n=== AUFGABE ===\nDer Fund.\n")
    assert "--- wissen/flutter/dialoge.md ---" in text and text.count("--- wissen/") == 1
    assert "persist: false" in text and "setzt die Liste" in text, "die zwei Sätze, die Frank fehlten"
    assert "Diese Dateien daraus gibt es hier nicht" in text and "fragen.dart" in text  # die Datei des Beispiels
    assert "karte wissen/flutter/dialoge.md" in "".join(capsys.readouterr())


def test_jede_andere_stufe_bleibt_wie_sie_war(tmp_path, texte):
    for plan in ("plans/team-kaskade-1-liste.md", "plans/frankfix.md", "plans/frank.md"):
        assert bau.mit_karte(tmp_path, _auftrag(plan), texte, "", "flutter", MODELL_TURBO) == texte, plan


def test_ohne_passende_karte_oder_ohne_platz_bleibt_sie_auch(tmp_path, texte, monkeypatch):
    fund = _auftrag("plans/frank/hm-2.md", titel="xyz", aufgabe="- **Realität**: xyz\n")
    assert bau.mit_karte(tmp_path, fund, texte, "", "flutter", MODELL_TURBO) == texte
    assert bau.mit_karte(tmp_path, _auftrag("plans/frank/hm-2.md"), texte, "", "cobol", MODELL_TURBO) == texte
    monkeypatch.setitem(bauauftrag.GRENZE, MODELL_TURBO, bauauftrag.schaetze(texte) + 5)
    assert bau.mit_karte(tmp_path, _auftrag("plans/frank/hm-2.md"), texte, "", "flutter", MODELL_TURBO) == texte


def test_ein_kaputter_index_haelt_frank_nicht_auf(tmp_path, texte, monkeypatch, capsys):
    ordner = _ordner(tmp_path, [("a.md", "A", "Rückfrage", "a")])
    (ordner / "test" / "a.md").unlink()
    monkeypatch.setattr(wissen, "ORDNER", ordner)
    assert bau.mit_karte(tmp_path, _auftrag("plans/frank/hm-2.md"), texte, "", "test", MODELL_TURBO) == texte
    assert "ohne karte: wissen/test/index.md" in "".join(capsys.readouterr())


def test_was_die_auswahl_bekommt(tmp_path, texte, monkeypatch):
    """Titel, Meldung und Dateien des Funds; aus seinem Text nur, was er beschreibt: Status, Angreifer und der Name des
    Tests stehen in jedem Fund und sagen nichts über ihn."""
    rufe = []
    monkeypatch.setattr(bau.wissen, "zum_fund", lambda *a: rufe.append(a) or [])
    auftrag = _auftrag("plans/frank/hm-2.md", aendern=("src/daten/speicher.dart", HAUPTSEITE))
    auftrag.neu = ["src/oberflaeche/neu.dart"]
    assert bau.mit_karte(tmp_path, auftrag, texte, "E  assert False", "flutter", MODELL_TURBO) == texte
    (sprache, titel, block, ausgabe, dateien), = rufe
    assert (sprache, titel, ausgabe) == ("flutter", "Wischen löscht ohne Rückfrage (HM-2)", "E  assert False")
    assert dateien == ["src/daten/speicher.dart", HAUPTSEITE, "src/oberflaeche/neu.dart"]
    assert block.startswith("- **Reproschritte**") and "„Rückgängig“" in block and "endgültig weg" in block
    assert not any(wort in block for wort in ("Angreifer", "Status", "test_hm2", "Ort des Fixes"))


def test_im_bau_steht_die_karte_in_der_anfrage(projekt, monkeypatch, capsys):  # noqa: F811
    """Vom Plan, den Frank schreibt, bis zur Anfrage, ohne Modell (--trocken); danach dieselbe Stufe in einem anderen
    Plan, ohne Karte."""
    fund = {"hm": "HM-1", "titel": "Unbekannte Option endet ohne Meldung", "reproducer": "tests/test_neu.py",
            "block": "- **Realität**: Es erscheint keine Meldung, Exit 0.\n- **Ort des Fixes**: `src/rechner.py`"}
    text = frank.plan_text(fund, ["src/rechner.py"], [])
    for plan in (kitpfade.frank_ordner() + "/hm-1.md", "plans/anders.md"):
        _schreibe(projekt, plan, text)
        _schreibe(projekt, plan[:-3] + "/stufe-1/tests/test_neu.py", NEU)
    _commit(projekt, "zwei Pläne")
    monkeypatch.chdir(projekt)
    assert bau.baue_stufe(kitpfade.frank_ordner() + "/hm-1.md", 1, trocken=True) == 0
    mit = capsys.readouterr().out
    assert mit.count("\n=== WISSEN ===\n") == 1 and mit.count("\n--- wissen/python/") == 1
    assert mit.index("=== WISSEN ===") < mit.index("=== AUFGABE ===") and bau.NUR_DER_FUND in mit
    assert bau.baue_stufe("plans/anders.md", 1, trocken=True) == 0
    ohne = capsys.readouterr().out
    assert "=== WISSEN ===" not in ohne and "=== AUFGABE ===" in ohne
    assert _git(projekt, "status", "--short") == "" and not list(Path(projekt).glob("*.orig"))
