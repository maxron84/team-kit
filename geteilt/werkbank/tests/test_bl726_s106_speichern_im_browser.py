"""Skizze H, Welle S106 (Kit-BL-726): Was ein Programm im Browser speichert: sein Ordner, seine Karte, eine Regel.

DER ANLASS
    Der Mensch wollte die besten fünf Spiele behalten, „auch wenn ich den Browser schließe“. Der Berater legte das
    Speichern zweimal von zweimal nach src/daten/, wie in PHP und Flutter; der Plan in JavaScript kannte den Ordner
    nicht und wies den ersten Schnitt ab, 34 und 62 Sekunden. Eine Karte zum Speichern gab es nur für Flutter. So stand
    im Entwurf catch { return []; } um JSON.parse, und der Schlüssel hieß „top“, wie er in jedem Projekt unter
    localhost:8000 heißen könnte.

WAS HIER GEPRUEFT WIRD
    (1) Der Schnitt nimmt src/daten/<name>.js, eine neue Seite steht danach, und der Testschreiber kennt den Ordner.
    (2) Die Karte speicher kommt zu einer Stufe, die speichert, und ihr Beispiel tut, was sie sagt.
    (3) jsguete meldet ein catch, nach dem das nächste Speichern überschreibt, was der Mensch hatte, und sonst keins.
    (4) Der Berater schreibt in keinen Auftrag mehr, dass Unlesbares still eine leere Liste wird, gleich in welcher
        Sprache: Im zweiten Anlauf stand dort „gibt null, wenn es nicht mehr zu lesen ist“, und der Auftrag geht der
        Karte vor.
"""
import shutil
from pathlib import Path

import pytest

import abnahmetest
import jsguete
import planer
import wege
import wissen

BRIEFING = Path(__file__).resolve().parents[3] / "bootstrap" / "consultant.md"

JS = wege.SPRACHEN["js"]
S = chr(0x2014)
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
ORDNER_JS = Path(planer.__file__).resolve().parent / "js"
LESEN = ("export function laden() {\n  try {\n    return JSON.parse(localStorage.getItem(\"top\"));\n  } catch%s {\n"
         "    %s\n  }\n}\n")


# --- (1) der Ordner -------------------------------------------------------------------------------------------------

def _schnitt(*dateien):
    return "".join(f"## Stufe {i} {S} T{i}\nneu: {d}\ninhalt: x.\n" for i, d in enumerate(dateien, 1))


def test_der_schnitt_nimmt_den_ordner_daten(tmp_path):
    s, = planer.schnitt_lesen(_schnitt("src/daten/spiele.js"), tmp_path, JS)
    assert s["neu"] and s["datei"] == "src/daten/spiele.js"
    with pytest.raises(planer.NichtInForm, match="was speichert oder lädt, nach src/daten/, eines am DOM nach "
                                                 "src/oberflaeche/, der Start ist src/main.js"):
        planer.schnitt_lesen(_schnitt("src/speicher/spiele.js"), tmp_path, JS)
    assert "(localStorage, fetch) src/daten/<name>.js" in planer.SCHNITT_JS


def test_eine_neue_seite_steht_hinter_den_daten(tmp_path):
    folge = planer.schnitt_lesen(_schnitt("src/logik/a.js", "src/daten/b.js", "src/oberflaeche/c.js", "src/index.html",
                                          "src/main.js"), tmp_path, JS)
    assert [s["datei"] for s in folge] == ["src/logik/a.js", "src/daten/b.js", "src/index.html", "src/oberflaeche/c.js",
                                           "src/main.js"]


def test_der_testschreiber_kennt_den_ordner(tmp_path):
    assert abnahmetest._SATZ_ORDNER in abnahmetest.REGELN_BRUECKE and "in src/daten/" in abnahmetest._SATZ_ORDNER
    (tmp_path / "src/daten").mkdir(parents=True)
    (tmp_path / "src/daten/spiele.js").write_text("export const a = 1;\n", encoding="utf-8")
    regeln = abnahmetest.regeln_bruecke(tmp_path)
    assert abnahmetest._SATZ_ORDNER in regeln and "src/daten/spiele.js" in regeln, "ein Projekt mit Ordnern"


# --- (2) die Karte --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("titel, inhalt", [
    ("Speichern und Laden", "src/daten/spiele.js"),
    ("Beste fünf Spiele", "src/logik/top.js mit laden und speichern in localStorage"),
    ("main.js verdrahtet Speichern und Laden der Bestenliste", "src/main.js"),
])
def test_wer_speichert_bekommt_die_karte(titel, inhalt):
    assert wissen.auswahl("js", titel, inhalt)[0][0].datei == "speicher.md"


@pytest.fixture
def b(tmp_path, monkeypatch):
    """Die Brücke in einem Projekt mit dem Beispiel der Karte als src/daten/partien.js."""
    (tmp_path / "tests").mkdir()
    (tmp_path / "src/daten").mkdir(parents=True)
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(ORDNER_JS / name, tmp_path / "tests" / name)
    shutil.copyfile(ORDNER_JS / "package.json", tmp_path / "package.json")
    (_, code), = wissen.codebloecke(wissen.lesen("js", wissen.karte("js", "speicher")[0]))
    (tmp_path / "src/daten/partien.js").write_text(code, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path / "tests"))
    monkeypatch.delitem(__import__("sys").modules, "jsbruecke", raising=False)
    import jsbruecke
    yield jsbruecke
    __import__("sys").modules.pop("jsbruecke", None)


@NODE
@pytest.mark.parametrize("vorher, wert", [({}, []), ({"steine.partien": '[{"zuege": 3}]'}, [{"zuege": 3}])])
def test_das_beispiel_laedt(b, vorher, wert):
    lauf = b.im_dom("src/daten/partien.js", "laden", speicher=vorher)
    assert lauf.wert == wert and lauf.speicher == vorher


@NODE
def test_das_beispiel_speichert(b):
    lauf = b.im_dom("src/daten/partien.js", "speichern", [{"zuege": 3}])
    assert lauf.speicher == {"steine.partien": '[{"zuege":3}]'}


@NODE
@pytest.mark.parametrize("text", ["{", '{"a": 1}', "null", "3"])
def test_das_beispiel_hebt_auf_was_es_nicht_lesen_kann(b, text):
    # ein Start wie auf der Karte: Er fängt den Fehler, zeigt ihn und beginnt leer
    (Path(b.__file__).parents[1] / "src/main.js").write_text(
        'import { laden } from "./daten/partien.js";\n\nexport function starte() {\n  let partien = [];\n  try {\n'
        "    partien = laden();\n  } catch (fehler) {\n    return [partien, fehler.message];\n  }\n"
        "  return [partien, \"\"];\n}\n",
        encoding="utf-8")
    lauf = b.im_dom("src/main.js", "starte", speicher={"steine.partien": text})
    assert lauf.wert == [[], "Die gespeicherten Partien sind nicht lesbar."]
    assert lauf.speicher == {"steine.partien": text, "steine.partien.defekt": text}


def test_ein_geratener_name_sagt_was_es_gibt(b):
    """Der Testschreiber riet lauf.ergebnis."""
    with pytest.raises(AttributeError, match=r"Lauf kennt ergebnis nicht\. Es gibt wert \(das Ergebnis der Funktion\)"):
        b.Lauf().ergebnis
    lauf = b.Lauf(wert=3)
    assert lauf.wert == 3 and __import__("copy").deepcopy(lauf) == lauf


# --- (3) die Regel --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, rumpf", [
    ("", "return [];"), (" (e)", "return null;"), ("", "// nichts da\n    return { spiele: [] };"),
])
def test_ein_catch_nach_dem_alles_verloren_ist(name, rumpf):
    (zeile, _, regel, meldung), = jsguete.befunde(LESEN % (name, rumpf))
    assert (zeile, regel) == (4, "JS11") and "zweiten Schlüssel" in meldung and "Karte speicher" in meldung


@pytest.mark.parametrize("code", [
    LESEN % (" (e)", "throw new Error(\"nicht lesbar\");"),
    LESEN % (" (e)", "melde(e);\n    return [];"),
    LESEN % (" (e)", "hinweis = \"nicht lesbar\";\n    return [];"),
    # catch als Antwort auf eine Frage, und gelesen wird woanders
    "function ganz(t) {\n  try {\n    BigInt(t);\n    return true;\n  } catch {\n    return false;\n  }\n}\n\n"
    "function b() {\n  return localStorage.getItem(\"x\");\n}\n",
    "function c(t) {\n  try {\n    return JSON.parse(t);\n  } catch {\n    return null;\n  }\n}\n",
])
def test_ein_catch_das_etwas_tut_oder_nichts_verliert(code):
    assert not [b for b in jsguete.befunde(code) if b[2] == "JS11"]


def test_jede_karte_haelt_die_regel():
    for karte in wissen.index("js"):
        for zaun, code in wissen.codebloecke(wissen.lesen("js", karte)):
            assert "JS11" not in {b[2] for b in jsguete.befunde(code)}, karte.datei


@pytest.mark.skipif(not BRIEFING.is_file(), reason="consultant.md liegt nur im Kit")
def test_der_berater_sagt_was_mit_unlesbarem_geschieht():
    text = BRIEFING.read_text(encoding="utf-8")
    assert ("Lässt sich das Gespeicherte nicht lesen, sagt es das dem Menschen und hebt es auf; es beginnt nie still "
            "von vorn.") in " ".join(text.split())
    # In der ersten Kaskade in PowerShell lagen die Geburtstage der Freunde unter src/ (Welle S115, Kit-BL-741)
    assert "Eine Datei dafür liegt in seinem Benutzerordner, nie unter `{{PRODUKTIVCODE}}`." in " ".join(text.split())
    # für jede Sprache, nicht nur im Teil für Flutter
    assert text.index("es beginnt nie still von vorn") < text.index("Nur für eine App in Flutter:")
