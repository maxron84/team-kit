"""Skizze H, Welle S106 (Kit-BL-730): Drei Stolpersteine in JavaScript, über die das Modell in einem Plan fiel.

DER ANLASS
    Im Plan der Einkaufsliste (2026-12-29) stimmte der Code, und trotzdem brauchten drei Antworten eine zweite: Der
    Start lud seinen Zustand aus dem Browser, das Kit verlangte ihn als Argument, und das Modell dachte 106 Sekunden
    darüber nach. Ein Test las den Inhalt eines Felds mit lauf.wert("#einkauf"), einer klickte auf das Formular, weil
    dessen Knopf keine id hat; beide gingen in eine Runde.

WAS HIER GEPRUEFT WIRD
    (1) Ein Start, der lädt, was der Browser sich gemerkt hat, braucht kein Argument für den Zustand; jeder andere schon.
    (2) lauf.text liest auch, was in einem Feld steht.
    (3) Ein Klick auf das Formular drückt seinen Knopf.
"""
import shutil
from pathlib import Path

import pytest

import abnahmetest
import planer
import wissen

NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
ORDNER_JS = Path(planer.__file__).resolve().parent / "js"


@pytest.mark.parametrize("kopf", [
    'import { laden, speichern } from "./daten/einkauf.js";\n',
    'import {\n  laden,\n  speichern,\n} from "../daten/einkauf.js";\n',
    "const da = localStorage.getItem(\"liste.stand\");\n",
])
def test_was_der_browser_sich_merkt_laedt_der_start_selbst(kopf):
    assert planer.naht_fehler(kopf + "\nexport function starte(wurzel, dok) {\n}\n") == ""


@pytest.mark.parametrize("kopf", ["", 'import { anfang } from "./logik/daten.js";\n'])
def test_jeder_andere_start_nimmt_seinen_zustand_als_argument(kopf):
    assert planer.naht_fehler(kopf + "\nexport function starte(wurzel, dok) {\n}\n") == planer.NAHT_SATZ


@pytest.fixture
def b(tmp_path, monkeypatch):
    """Die Brücke in einem Projekt mit einer Seite, die ihren Knopf und das Abschicken zählt."""
    (tmp_path / "tests").mkdir()
    (tmp_path / "src").mkdir()
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(ORDNER_JS / name, tmp_path / "tests" / name)
    shutil.copyfile(ORDNER_JS / "package.json", tmp_path / "package.json")
    (tmp_path / "src/index.html").write_text(
        '<body><form id="neu" novalidate><input id="was"><textarea id="dazu">alt</textarea><button>Los</button></form>'
        '<form id="leer"><p>ohne Knopf</p></form><p id="stand"></p>'
        '<script type="module" src="main.js"></script></body>', encoding="utf-8")
    (tmp_path / "src/main.js").write_text(
        'const stand = document.getElementById("stand");\nconst neu = document.getElementById("neu");\n'
        'neu.querySelector("button").addEventListener("click", () => { stand.textContent += "gedrückt "; });\n'
        'neu.addEventListener("submit", (ereignis) => {\n  ereignis.preventDefault();\n'
        '  stand.textContent += `abgeschickt: ${document.getElementById("was").value} `;\n});\n', encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path / "tests"))
    monkeypatch.delitem(__import__("sys").modules, "jsbruecke", raising=False)
    import jsbruecke
    yield jsbruecke
    __import__("sys").modules.pop("jsbruecke", None)


@NODE
def test_was_in_einem_feld_steht_liest_text_mit(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("#was", "input", "Brot  und Milch")])
    assert lauf.text("#was") == "Brot und Milch" and lauf.text("#dazu") == "alt" and lauf.text("#stand") == ""
    assert b.im_seite("src/index.html", ereignisse=[("#dazu", "input", "")]).text("#dazu") == ""


@NODE
@pytest.mark.parametrize("wahl", ["#neu", "#neu button"])
def test_ein_klick_auf_das_formular_drueckt_seinen_knopf(b, wahl):
    lauf = b.im_seite("src/index.html", ereignisse=[("#was", "input", "Brot"), (wahl, "click")])
    assert lauf.text("#stand") == "gedrückt abgeschickt: Brot"


@NODE
def test_ohne_knopf_tut_ein_klick_auf_das_formular_nichts(b):
    assert b.im_seite("src/index.html", ereignisse=[("#leer", "click")]).text("#stand") == ""


def test_der_testschreiber_erfaehrt_es():
    assert "ist, was der Mensch dort liest, auch in einem Feld, lauf.finde" in abnahmetest.REGELN_BRUECKE
    karte = " ".join(wissen.lesen("js", wissen.karte("js", "tests")[0]).split())
    assert "was der Mensch dort liest, auch in einem Feld," in karte and "`lauf.wert`, das Ergebnis der Funktion" in karte
