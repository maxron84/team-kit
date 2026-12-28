"""Skizze H, Welle S98 (Kit-BL-698): Was die Durchsicht von plan fand.

DER ANLASS (2026-12-28)
    Wie test_bl697…: Für die Überarbeitung des ganzen Kits (Kit-BL-687) las das Kit seinen Planweg durch, mit den
    Anfragen aus dem Feld daneben. Vieles davon kostete je einen Versuch, eine halbe bis vier Minuten, weil plan eine
    brauchbare Antwort ablehnte, statt sie zu richten; das andere zeigte dem Modell Falsches oder Veraltetes.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest

import abnahmetest
import bau
import bauauftrag
import bausteine
import dienstfelder
import planer
import wege
import wissen

FLUTTER = wege.SPRACHEN["flutter"]


def _wurzel(tmp_path, **dateien):
    for name, text in dateien.items():
        pfad = tmp_path / name.replace("__", "/")
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(text, encoding="utf-8")
    return tmp_path


def _datei(wurzel, name, text):
    pfad = Path(wurzel) / name
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")


# --- Der Schnitt ---------------------------------------------------------------------------------------------------

def test_der_schnitt_nimmt_was_gemeint_ist(tmp_path):
    _datei(tmp_path, "src/rechner.py", "def addiere(a, b):\n    return a\n")
    schnitt = planer.schnitt_lesen(
        "## Stufe 1 — Rechnen\n- **aendern:** `src/rechner.py`\n- funktion: `addiere(a, b)`, Rechner.teile\n"
        "- inhalt: Zählt zusammen,\n  auch negative Zahlen.\n\nEin Satz danach zählt nicht.\n"
        "## Stufe 2 — Speichern\naendern: src/speicher.py\nfunktion: sichern\ninhalt: Legt ab.\n"
        "## Stufe 3 — Mehr\nneu: src/rechner.py\nfunktion: teile\ninhalt: Teilt.\n", tmp_path)
    assert [(s["datei"], s["neu"], s["funktionen"]) for s in schnitt] == [
        ("src/rechner.py", False, ["addiere", "Rechner"]), ("src/speicher.py", True, ["sichern"]),
        ("src/rechner.py", False, ["teile"])]
    assert schnitt[0]["inhalt"] == "Zählt zusammen, auch negative Zahlen."


def test_ein_verschreiber_im_pfad_legt_keine_zweite_datei_an(tmp_path):
    _datei(tmp_path, "src/rechner.py", "def addiere(a, b):\n    return a\n")
    for pfad, satz in (("src/rechnr.py", "die Datei gibt es nicht"), ("lib/neu.py", "ist keine Datei"),
                       ("src/unter/neu.py", "Unterordner")):
        with pytest.raises(planer.NichtInForm, match=satz):
            planer.schnitt_lesen(f"## Stufe 1: X\naendern: {pfad}\nfunktion: f\ninhalt: x\n", tmp_path)


def test_neu_fuer_eine_datei_die_es_gibt_ohne_funktion_bleibt_ein_fehler(tmp_path):
    _datei(tmp_path, "src/rechner.py", "x = 1\n")
    with pytest.raises(planer.NichtInForm, match="die Datei gibt es schon"):
        planer.schnitt_lesen("## Stufe 1: X\nneu: src/rechner.py\ninhalt: x\n", tmp_path)


# --- Der Fokus ------------------------------------------------------------------------------------------------------

def test_eine_gute_naht_genuegt():
    schnitt = [{"datei": "src/logik/spiel.js", "nr": 1, "titel": "T", "inhalt": "I", "neu": True, "funktionen": []}]
    zeilen = planer.fokus_lesen("```fokus\nnaht: spiel.ziehe: prüft 'den' Zug\nnaht: index.html: zeigt es\n"
                                "marv: ein Zug daneben\n```\n", schnitt)
    assert zeilen == ['naht: spiel.ziehe: prüft "den" Zug', "marv: ein Zug daneben"]


def test_die_anfrage_bietet_nur_module_an_die_die_pruefung_annimmt():
    a = {"text": "x", "sprache": wege.SPRACHEN["js"]}
    schnitt = [{"datei": d, "nr": i, "titel": "T", "inhalt": "I", "neu": True, "funktionen": []}
               for i, d in enumerate(("src/logik/spiel.js", "src/index.html", "src/stil/spiel.css"), 1)]
    text = planer.anfrage_fokus(a, schnitt, ["", "", ""])
    assert f"=== MODULE ===\n{planer.MODULE}spiel\n" in text


# --- Was das Modell liest -------------------------------------------------------------------------------------------

AUFTRAG = ("# Auftrag\n\nPlan Kaskade 1 — Zettel\nTyp feature\nVorbild keins\nAuftrag Ein Zettel\n\n---\n\n"
           "## Schnittstelle\n\nDer Knopf heißt „**Eintragen**“.\n")


def test_das_modell_liest_die_gerichteten_zitate(tmp_path):
    _datei(tmp_path, "plans/team-kaskade-1-zettel/auftrag.md", AUFTRAG)
    a = planer.auftrag_lesen(tmp_path, "plans/team-kaskade-1-zettel/auftrag.md")
    zitat = re.search(r"Der Knopf heißt [^\n]+", a["rumpf"]).group(0)
    assert zitat in a["text"] and a["text"].count("Der Knopf heißt") == 1


def test_die_zweite_stufe_sieht_die_datei_wie_die_erste_sie_hinterlaesst(tmp_path):
    _datei(tmp_path, "src/rechner.py", "def addiere(a, b):\n    return a - b\n\n\ndef teile(a, b):\n    return a\n")
    schnitt = [{"nr": n, "titel": "T", "datei": "src/rechner.py", "neu": False, "funktionen": [f], "inhalt": "I"}
               for n, f in ((1, "addiere"), (2, "teile"))]
    texte = ["Text.\n\n```python\ndef addiere(a, b):\n    return a + b\n```\n"]
    a = {"text": "x", "dateien": ["src/rechner.py"]}
    text = planer.anfrage_vorlage(a, tmp_path, schnitt, texte, schnitt[1]).split("=== DATEIEN ===")[1]
    assert "--- src/rechner.py (mit den Änderungen der früheren Stufen) ---" in text
    assert "return a + b" in text and "return a - b" not in text and "def teile" in text
    erste = planer.anfrage_vorlage(a, tmp_path, schnitt, [], schnitt[0]).split("=== DATEIEN ===")[1]
    assert "--- src/rechner.py ---" in erste and "return a - b" in erste


def test_die_dritte_karte_passt_und_ist_nie_die_schwaechste():
    """Im Feld bekam eine Stufe, die Häkchen in Zeilen setzt, die Karte zu den Reitern statt der zur Oberfläche: Die
    richtige lag 5 Token über der Grenze, und „umschalten“ im Auftrag gab der falschen einen Punkt."""
    for name in ("zustand", "eingaben", "oberflaeche", "dialoge"):
        drei = [(k, wissen.lesen("flutter", k)) for k in wissen.index("flutter") if k.datei in
                ("zustand.md", "eingaben.md", f"{name}.md")]
        assert bauauftrag.schaetze(wissen.abschnitt(drei, "flutter")) <= wissen.GRENZE_ANFRAGE_TOKEN, name
    karten = wissen.auswahl("flutter", "Ein Balken zeigt es.", "eine Seite mit Zustand und einem Eingabefeld",
                            datei="src/oberflaeche/liste_seite.dart")
    assert [k.datei for k, _ in karten] == ["zustand.md", "eingaben.md"], "ein Stichwort im Auftrag genügt nicht"
    karten = wissen.auswahl("flutter", "", "eine Seite mit Zustand, einem Eingabefeld und einer Checkbox",
                            datei="src/oberflaeche/liste_seite.dart")
    assert [k.datei for k, _ in karten] == ["zustand.md", "eingaben.md", "oberflaeche.md"]


# --- Vorhandene Tests -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("satz, darf", [
    ("Geänderte Datei: `tests/test_liste.py`", True),
    ("- Geänderte Datei: tests/test_liste.py, der Rest bleibt", True),
    ("Der Test tests/test_liste.py prüft die Reihenfolge.", True),
    ("tests/test_liste.py ändert sich, alle anderen Tests bleiben grün.", True),
    ("Der Test in `tests/test_liste.py` bleibt, wie er ist.", False),
    ("- `tests/test_liste.py` bleibt grün.\n- Geänderte Datei: src/liste.py", False),
    ("tests/test_liste.py ist unverändert.", False),
    ("tests/test_liste.py wird nicht geändert.", False),
    ("Nichts davon.", False)])
def test_ein_satz_der_einen_test_bewahrt_erlaubt_nicht_ihn_zu_aendern(satz, darf):
    assert planer.darf_aendern({"text": f"# Auftrag\n\nVorher ein Satz. {satz}\nDanach einer.\n"},
                               "tests/test_liste.py") is darf


def _projekt(repo, tests):
    _datei(repo, "pyproject.toml", '[tool.pytest.ini_options]\npythonpath = ["src"]\n')
    _datei(repo, "tests/test_alt.py", tests)
    for befehl in (["add", "-A"], ["commit", "-q", "-m", "x"]):
        subprocess.run(["git", "-C", str(repo), *befehl], check=True)


def test_was_schon_vor_der_kaskade_rot_ist_haelt_plan_gleich_an(git_repo, monkeypatch):
    _projekt(git_repo, "def test_jahr():\n    assert 2026 == 2027, 'neues Jahr'\n")
    monkeypatch.chdir(git_repo)
    satz = planer.bestand_vorher(git_repo, planer.PY)()
    assert "Vorhandene Tests sind schon vor dieser Kaskade rot: 1 rot: tests/test_alt.py::test_jahr" in satz
    assert "neues Jahr" in satz and "geschrieben ist noch nichts" in satz


def test_ein_gruener_bestand_erspart_dem_bau_seinen_lauf(git_repo, monkeypatch):
    _projekt(git_repo, "def test_x():\n    pass\n")
    monkeypatch.chdir(git_repo)
    assert planer.bestand_vorher(git_repo, planer.PY)() == "" and bau.gemerkt(git_repo)
    monkeypatch.setattr(bausteine, "smoke_test", lambda *a: pytest.fail("noch ein Lauf"))
    assert planer.bestand_vorher(git_repo, planer.PY)() == ""


# --- Der Testschreiber ----------------------------------------------------------------------------------------------

def test_ein_satz_vor_dem_zaun_macht_aus_dem_test_keinen_fehler():
    kern = "def test_x():\n    assert 1\n"
    assert abnahmetest.test_text(f"Hier ist der Test:\n\n```python\n{kern}```\n\nEr prüft alles.") == kern
    assert abnahmetest.test_text(f"```\n{kern}```") == kern and abnahmetest.test_text(kern) == kern
    mit_zaun = f'TEXT = """\n```python\ndef f():\n    pass\n```\n"""\n\n\n{kern}'
    assert abnahmetest.test_text(mit_zaun) == mit_zaun, "ein Zaun im Test bleibt"


def test_ein_feld_aus_der_aufgabe_ist_nicht_erfunden(monkeypatch, tmp_path):
    monkeypatch.setattr(dienstfelder, "echte_felder", lambda wurzel: {"name", "punkte"})
    test = 'ANTWORT = {"name": "A", "punkte": 3, "serie": 2, "quatsch": 1}\n'
    assert dienstfelder.erfundene_felder(test, tmp_path) == ["quatsch", "serie"]
    assert dienstfelder.erfundene_felder(test, tmp_path, "Neu ist das Feld `serie`.") == ["quatsch"]


def test_keine_vorgabe_nennt_dateien_die_es_im_projekt_nicht_gibt():
    import frank
    for name, text in {**{n: getattr(abnahmetest, n) for n in dir(abnahmetest) if n.startswith("AUFTRAG_TEST")},
                       **{n: getattr(frank, n) for n in dir(frank) if n.startswith("TESTSCHREIBER")}}.items():
        assert "import bausteine" not in text and "stehen in tests/conftest.py" not in text, name
        if name not in ("AUFTRAG_TEST", "TESTSCHREIBER"):
            assert abnahmetest.MODULE_SATZ not in text, f"{name}: der Satz für Python steht noch darin"


def test_in_flutter_bekommt_der_testschreiber_nur_die_karte_zu_den_tests(tmp_path):
    _datei(tmp_path, "werkbank.toml", '[techstack]\nstack = "flutter"\n')
    text = abnahmetest._wissen(tmp_path, "eine Seite mit Zustand, Eingabefeld, Dialog und Checkbox")
    assert re.findall(r"--- wissen/flutter/(\w+)\.md ---", text) == ["tests"]


# --- Bash -----------------------------------------------------------------------------------------------------------

def test_ein_name_mit_strich_gilt_auch_im_auftrag(tmp_path):
    _datei(tmp_path, "plans/plan.md", "# Plan\n\n## Stufe 1 — X\n\nText.\n\n```bauauftrag\naendern: src/status.sh\n"
                                      "funktion: status-lesen\nabnahme: tests/test_a.py\n```\n")
    assert bauauftrag.lies(tmp_path, "plans/plan.md", 1).funktionen == ["status-lesen"]


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
