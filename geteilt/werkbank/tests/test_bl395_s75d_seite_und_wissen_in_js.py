"""Skizze H, Welle S75d (Kit-BL-395): die Seite in der Brücke, das Wissen in JavaScript und die Handabnahme einer Seite.

DER ANLASS
    Nach S75c prüfen alle Rollen JavaScript. Drei Lücken blieben: Das Modul, das die Seite beim Laden startet
    (src/main.js, so verlangt es der Planer), ließ sich mit keinem Test prüfen — rufe lädt es ohne DOM, im_dom legt die
    Elemente erst nach dem Laden an; ein Element der Brücke trug keine Kinder, also kein Klick in einer Wurzel mit
    Zellen. Für JavaScript gab es keine Karten unter wissen/, und die Handabnahme sagte nicht, dass der Mensch eine
    Seite über einen kleinen Server öffnet: Per Doppelklick (file://) lädt der Browser keine Module.

WAS HIER GEPRUEFT WIRD
    (1) Die Brücke: element(..., kinder=[...]); im_seite baut den body der Seite (ohne head und Skripte), lädt ihre
        Module, schickt DOMContentLoaded und load, dann die Ereignisse, die bis zum Dokument aufsteigen; ein Skript
        ohne type="module" oder ohne src und ein Modul außerhalb des Projekts sind ValueError.
    (2) Die Karten in JavaScript: ihre Beispiele ergeben zusammen ein Projekt, und die Tests der Karte tests.md sind
        darin grün; sie nennen den Start src/main.js wie der Planer.
    (3) Die Handabnahme einer Seite nennt den Server und die Adresse; Dienstfelder und LM-Zeiten lesen auch .js.
"""
import shutil
import subprocess
import sys
from pathlib import Path

from test_bl395_s75a_stack_und_bau_in_js import JS, NODE, _toml
from test_bl487_s43_handabnahme import _commit, _kaskade

import dienstfelder
import handabnahme
import kitpfade
import lmzeiten
import planer
import wissen

# Welle S79 (Kit-BL-587): die Beispiele der Karten in den Ordnern nach Aufgabe
ORT = {("zustand.md", 0): "src/logik/regeln.js", ("dom.md", 0): "src/oberflaeche/ansicht.js",
       ("geruest.md", 0): "src/oberflaeche/spiel.js", ("geruest.md", 1): "src/main.js", ("seite.md", 0): "src/index.html",
       ("css.md", 0): "src/stil/style.css", ("tests.md", 0): "tests/test_karten.py", ("stil.md", 0): "src/logik/zuege.js",
       ("fehler.md", 0): "src/oberflaeche/fehler.js", ("fallen.md", 0): "src/logik/fallen.js",
       ("speicher.md", 0): "src/daten/partien.js"}  # seit Welle S106


def _schreibe(wurzel, pfad, text):
    (Path(wurzel) / pfad).parent.mkdir(parents=True, exist_ok=True)
    (Path(wurzel) / pfad).write_text(text, encoding="utf-8", newline="\n")


def _bruecke(wurzel):
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(JS / name, Path(wurzel) / "tests" / name)
    shutil.copyfile(JS / "package.json", Path(wurzel) / "package.json")


def _pytest(wurzel):
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=wurzel,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)


# --- (1) die Brücke -------------------------------------------------------------------------------------------------

MODUL = ("export function zaehle(wurzel) {\n  return wurzel.querySelectorAll('.zelle').length;\n}\n\n"
         "export function verdrahte(wurzel, beiKlick) {\n  wurzel.addEventListener('click', (e) => {\n"
         "    const zelle = e.target.closest('.zelle');\n    if (zelle) beiKlick(Number(zelle.dataset.z));\n  });\n}\n")
START = ("import { verdrahte } from './modul.js';\n\n"
         "const anzeige = document.getElementById('stand');\n"
         "document.addEventListener('DOMContentLoaded', () => { anzeige.textContent = 'bereit'; });\n"
         "window.addEventListener('load', () => console.log('geladen'));\n"
         "document.addEventListener('click', () => console.log('Klick beim Dokument'));\n"
         "verdrahte(document.getElementById('brett'), (z) => { anzeige.textContent = `Zelle ${z}`; });\n")
SEITE = ('<!doctype html>\n<html lang="de">\n<head>\n  <meta charset="utf-8">\n  <title>Probe</title>\n'
         '  <link rel="stylesheet" href="style.css">\n  <script type="module" src="start.js"></script>\n</head>\n'
         '<body>\n  <main class="spiel">\n    <h1>  Probe  </h1>\n    <p id="stand"></p>\n'
         '    <div id="brett"><button class="zelle" data-z="4">x</button><br><img src="a.png" alt=""></div>\n'
         '  </main>\n</body>\n</html>\n')
TEST_SEITE = '''import pytest
from jsbruecke import JsFehler, element, im_dom, im_seite, merker


def test_kinder_eines_elements():
    wurzel = element("div", id="brett", kinder=[element("button", klasse="zelle", z=2), "Text",
                                                element("p", kinder=[element("button", klasse="zelle", z=5)])])
    lauf = im_dom("src/modul.js", "verdrahte", wurzel, merker("k"), ereignisse=[("p .zelle", "click")])
    assert lauf.aufrufe == {"k": [[5]]}
    assert lauf.dom["kinder"][0]["kinder"][0] == {"tag": "button", "klasse": "zelle", "daten": {"z": "2"}}
    assert im_dom("src/modul.js", "zaehle", wurzel).wert == 2


def test_die_seite_wie_im_browser():
    lauf = im_seite("src/index.html")
    assert lauf.wert is None and lauf.konsole == ["geladen"]
    assert lauf.dom == {"tag": "body", "kinder": [{"tag": "main", "klasse": "spiel", "kinder": [
        {"tag": "h1", "text": "Probe"}, {"tag": "p", "id": "stand", "text": "bereit"},
        {"tag": "div", "id": "brett", "kinder": [
            {"tag": "button", "klasse": "zelle", "daten": {"z": "4"}, "text": "x"}, {"tag": "br"},
            {"tag": "img", "attribute": {"src": "a.png", "alt": ""}}]}]}]}


def test_ein_klick_in_der_seite_steigt_bis_zum_dokument():
    lauf = im_seite("src/index.html", ereignisse=[("#brett .zelle", "click")])
    assert lauf.dom["kinder"][0]["kinder"][1]["text"] == "Zelle 4"
    assert lauf.konsole == ["geladen", "Klick beim Dokument"]


def test_ein_modul_das_beim_laden_scheitert():
    with pytest.raises(JsFehler) as fehler:
        im_seite("src/kaputt.html")
    assert fehler.value.name == "TypeError"


@pytest.mark.parametrize("seite, grund", [
    ("src/klassisch.html", 'ein <script> ohne type="module"'),
    ("src/eingebettet.html", "ein <script> ohne src; der Code gehört in ein Modul"),
    ("src/draussen.html", "das Modul ../../start.js liegt nicht im Projekt"),
])
def test_was_die_bruecke_nicht_laedt(seite, grund):
    with pytest.raises(ValueError, match=grund):
        im_seite(seite)
'''


@NODE
def test_die_bruecke_laedt_die_seite(tmp_path):
    (tmp_path / "tests").mkdir()
    _bruecke(tmp_path)
    _schreibe(tmp_path, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    for pfad, text in {"src/modul.js": MODUL, "src/start.js": START, "src/index.html": SEITE,
                       "src/kaputt.html": '<p>x</p><script type="module" src="start.js"></script>\n',
                       "src/klassisch.html": '<script src="start.js"></script>\n',
                       "src/eingebettet.html": '<script type="module">import "./start.js";</script>\n',
                       "src/draussen.html": '<script type="module" src="../../start.js"></script>\n',
                       "tests/test_seite.py": TEST_SEITE}.items():
        _schreibe(tmp_path, pfad, text)
    lauf = _pytest(tmp_path)
    assert lauf.returncode == 0, lauf.stdout[-3000:] + lauf.stderr[-1000:]
    assert "7 passed" in lauf.stdout, lauf.stdout[-500:]


# --- (2) das Wissen in JavaScript -----------------------------------------------------------------------------------

def test_die_karten_in_javascript():
    assert "js" in wissen.sprachen()
    assert sorted(k.datei for k in wissen.index("js")) == sorted(
        f"{t}.md" for t in ("geruest", "zustand", "dom", "seite", "css", "speicher", "fehler", "tests", "stil", "fallen"))
    assert {(k.datei, i) for k in wissen.index("js")
            for i, _ in enumerate(wissen.codebloecke(wissen.lesen("js", k)))} == set(ORT)


def test_die_karten_nennen_den_start_wie_der_planer():
    assert '<script type="module" src="main.js"></script>' in planer.VORLAGE_JS
    assert "src/main.js" in planer.SCHNITT_JS
    assert '<script type="module" src="main.js"></script>' in wissen.lesen("js", wissen.karte("js", "seite")[0])
    assert "`main.js` (der Start)" in wissen.lesen("js", wissen.karte("js", "geruest")[0])


def test_der_testschreiber_bekommt_die_karte_tests_in_javascript():
    karten = wissen.auswahl("js", "", "die Seite zeichnet das Brett", pflicht=("tests.md",))
    assert karten[0][0].datei == "tests.md"
    assert "So programmiert dieses Projekt in JavaScript:" in wissen.abschnitt(karten, "js")


@NODE
def test_die_beispiele_der_karten_ergeben_ein_projekt_mit_gruenen_tests(tmp_path):
    (tmp_path / "tests").mkdir()
    _bruecke(tmp_path)
    _schreibe(tmp_path, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    for k in wissen.index("js"):
        for i, (_, code) in enumerate(wissen.codebloecke(wissen.lesen("js", k))):
            _schreibe(tmp_path, ORT[(k.datei, i)], code)
    lauf = _pytest(tmp_path)
    assert lauf.returncode == 0, lauf.stdout[-3000:] + lauf.stderr[-1000:]
    # seit Welle S82 (Kit-BL-593) sieben: starte beginnt mit dem Zustand aus dem Test
    assert "7 passed" in lauf.stdout, lauf.stdout[-500:]


# --- (3) Handabnahme, Dienstfelder, LM-Zeiten -----------------------------------------------------------------------

def test_die_handabnahme_einer_seite_nennt_server_und_adresse(git_repo, capsys):
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    assert "Seite im Browser" not in capsys.readouterr().out, "nur im Stack js"
    _toml(git_repo, "js")
    _schreibe(git_repo, "src/index.html", "<!doctype html>\n")  # Welle S78a (Kit-BL-583): Server erst mit der Seite
    _commit(git_repo, "stack js")
    (git_repo / handabnahme.datei(1)).unlink()
    assert handabnahme.main([], git_repo) == 0
    aus = capsys.readouterr().out
    satz = handabnahme.SEITE.format(ordner=kitpfade.produktivcode().rstrip("/"))
    assert satz in aus and f"{kitpfade.PYTHON} -m http.server -d src 8000" in satz
    assert aus.index("1. Schreib höchstens") < aus.index(satz) < aus.index("2. Trag sie in einem Aufruf ein")
    schritte = "## Schritte\n\n```\npython3 -m http.server -d src 8000\n```\n\n```\nhttp://localhost:8000/\n```\n"
    assert handabnahme.schritte_fehler(schritte, git_repo) == []


def test_dienstfelder_und_lm_zeiten_lesen_auch_module(tmp_path):
    _schreibe(tmp_path, "src/wetter.js", 'export const FELDER = ["temperatur", `wind`];\n'
                                         'export const URL = "http://127.0.0.1:1234/v1/chat/completions";\n')
    assert {"temperatur", "wind"} <= dienstfelder.code_texte(tmp_path)
    assert lmzeiten.programm_nutzt_modell(tmp_path) is True
    (tmp_path / "src" / "wetter.js").write_text("export const A = 1;\n", encoding="utf-8")
    assert lmzeiten.programm_nutzt_modell(tmp_path) is False
