"""Skizze H, Welle S75a (Kit-BL-395): Die Werkbank lernt JavaScript — der Stack, die Brücke und der Bau.

DER ANLASS
    Der Owner nach `Feld L` (2026-12-22): „Ich denke als nächstes kommt das Frontend lastige dran oder was meinst du?“
    Die Probe (Welle S74) löste zehn von zehn Aufgaben in HTML, CSS und JS im ersten Versuch. Der Weg: Das Produkt ist
    JavaScript (ES-Module unter src/, dazu die Seite und ihr Stil), die Tests bleiben pytest und rufen den Code über
    die Brücke zu Node (js/jsbruecke.py und js/jsbruecke.mjs, im Projekt unter tests/). So bleiben die Prüfungen der
    Werkbank an Tests, wie sie sind.

WAS HIER GEPRUEFT WIRD
    (1) stack nimmt js; die Tabelle trägt die Zeile js, dazu Seite und Stil als ganze Dateien (wege.GANZE).
    (2) Der Bauauftrag nennt ein JavaScript-Projekt und zäunt .js, .html und .css ein; funktion: darf $ tragen.
    (3) Die Selbstprüfung setzt ein Modul nach seinen Teilen ein, Seite und Stil als Ganzes.
    (4) Die Brücke: rufe, JsFehler, im_dom mit Elementen, Merkern und Ereignissen.
    (5) bau baut eine Stufe in JavaScript; ein Syntaxfehler scheitert an node --check vor den Tests; ohne package.json
        mit "type": "module" oder ohne Brücke lehnt bau ab.
    (6) install --lokal mit der Sprache js legt Brücke und package.json an, ein Update die Brücke neu.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, _commit, _git, _schreibe, antwort_strom, eigen

import bau
import bauauftrag
import bausteine
import jsteile
import selbstpruefung
import wege

WERKBANK = Path(bau.__file__).resolve().parent
JS = WERKBANK / "js"
KIT = WERKBANK.parents[1]
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
GITTER = "src/gitter.js"
ALT_JS = ("export function leeresGitter(zeilen, spalten, wert) {\n  return [];\n}\n\n"
          "export function groesse(gitter) {\n  return gitter.length;\n}\n")
TEST_GITTER = ("from jsbruecke import JsFehler, rufe\n\n\ndef test_groesse():\n"
               "    assert rufe('src/gitter.js', 'groesse', [[1], [2]]) == 2\n")
TEST_NEU = ("import pytest\nfrom jsbruecke import JsFehler, rufe\n\n\ndef test_leer():\n"
            "    assert rufe('src/gitter.js', 'leeresGitter', 2, 1, '.') == [['.'], ['.']]\n\n\n"
            "def test_falsch():\n    with pytest.raises(JsFehler, match='RangeError'):\n"
            "        rufe('src/gitter.js', 'leeresGitter', 0, 1, '.')\n")
QUELLE = "plans/plan/stufe-1/tests/test_leer.py"
PLAN_JS = ("# Plan\n\n## Stufe 1 — Leer\n\nleeresGitter legt das Gitter an.\n\n```bauauftrag\naendern: src/gitter.js\n"
           "funktion: leeresGitter\nabnahme: tests/test_leer.py\n```\n")
GUT = ("datei: src/gitter.js\n<<<<<<< SEARCH\n  return [];\n=======\n"
       "  if (!Number.isInteger(zeilen) || zeilen < 1) throw new RangeError('Größe');\n"
       "  return Array.from({ length: zeilen }, () => Array(spalten).fill(wert));\n>>>>>>> REPLACE\n")
KAPUTT = "datei: src/gitter.js\n<<<<<<< SEARCH\n  return [];\n=======\n  return [;\n>>>>>>> REPLACE\n"


def _toml(wurzel, stack):
    (Path(wurzel) / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")


# --- (1) der Stack ----------------------------------------------------------------------------------------------------

def test_stack_und_tabelle(tmp_path):
    _toml(tmp_path, "js")
    assert wege.stack(tmp_path) == "js"
    js = wege.SPRACHEN["js"]
    assert (js.name, js.endung, js.zaun, js.projekt, js.syntax, js.guete) == (
        "js", ".js", "javascript", "JavaScript", ("node", "--check"), ("jsguete",))  # Welle S75e: die eigene Prüfung
    assert wege.funktionen(js, "export function a() {}\nasync function b() {}\nexport default function c() {}\n"
                               "export const d = () => 1;\nlet e = 2;\n  function innen() {}\n") == list("abcde")
    assert wege.GANZE["js"] == {".html": "html", ".css": "css"}  # seit Welle S84a dazu php mit seinem Stil
    assert wege.sprache_aus_dateien(["src/a.js", "src/b.js"]) is js
    assert wege.sprache_aus_dateien(["src/a.js", "src/b.py"]).name == "python"


# --- (2) der Bauauftrag -----------------------------------------------------------------------------------------------

def test_der_bauauftrag_in_javascript():
    auftrag = bauauftrag.Bauauftrag(plan=PLAN, stufe=1, titel="Leer", aufgabe="leeresGitter.",
                                    aendern=[GITTER, "src/index.html", "src/style.css"])
    text = bauauftrag.baue(auftrag, {GITTER: ALT_JS, "src/index.html": "<p>x</p>\n", "src/style.css": "p {}\n"}, "",
                           stack="js")
    assert "in einem JavaScript-Projekt" in text and "Python-Projekt" not in text
    assert "```javascript\nexport function leeresGitter" in text
    assert "```html\n<p>x</p>" in text and "```css\np {}" in text
    assert bauauftrag.REGEL_JS in text and bauauftrag.REGEL_BASH not in text
    assert bauauftrag.REGEL_JS not in bauauftrag.baue(auftrag, {GITTER: ALT_JS, "src/index.html": "",
                                                                "src/style.css": ""}, "", stack="python")


def test_funktion_mit_dollar(tmp_path):
    _schreibe(tmp_path, PLAN, PLAN_JS.replace("funktion: leeresGitter", "funktion: $leer"))
    assert bauauftrag.lies(tmp_path, PLAN, 1, "js").funktionen == ["$leer"]


# --- (3) die Selbstprüfung ------------------------------------------------------------------------------------------

def test_die_vorlagen_in_javascript_seite_und_stil(tmp_path):
    _schreibe(tmp_path, GITTER, ALT_JS)
    _schreibe(tmp_path, "src/index.html", "<p>alt</p>\n")
    code = "export function leeresGitter(z, s, w) {\n  return [[w]];\n}\n"
    stufen = [(GITTER, code, False), ("src/index.html", "<main></main>\n", False), ("src/style.css", "main {}", True)]
    assert selbstpruefung._vorlagen_einsetzen(tmp_path, stufen) is None
    text = (tmp_path / GITTER).read_text(encoding="utf-8")
    assert "return [[w]];" in text and "export function groesse(gitter)" in text
    assert (tmp_path / "src/index.html").read_text(encoding="utf-8") == "<main></main>\n"
    assert (tmp_path / "src/style.css").read_text(encoding="utf-8") == "main {}\n"
    falsch = selbstpruefung._vorlagen_einsetzen(tmp_path, [(GITTER, "export function f( {\n", False)])
    assert falsch and falsch.startswith("src/gitter.js: Vorlage nicht einsetzbar:"), falsch


def test_zeichenketten_und_muster_in_javascript():
    code = "export function f(i, n) {\n  return `Rang ${i}. ${n}: Punkte`;\n}\n"
    assert selbstpruefung._zeichenketten(code, "js") == ["Rang ", ". ", ": Punkte"]
    assert selbstpruefung.muster(code, "js") == ["Rang <>. <>: Punkte"]
    assert selbstpruefung.fehlende([("zitat", "Rang {i}. {name}: Punkte")], [code], "js") == []


# --- (4) die Brücke -------------------------------------------------------------------------------------------------

def _bruecken_projekt(wurzel, module):
    (wurzel / "tests").mkdir(parents=True, exist_ok=True)
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(JS / name, wurzel / "tests" / name)
    shutil.copyfile(JS / "package.json", wurzel / "package.json")
    for pfad, text in module.items():
        _schreibe(wurzel, pfad, text)


def _pytest(wurzel, test):
    _schreibe(wurzel, "tests/test_bruecke.py", test)
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=wurzel,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)


KLICK = ("export function verdrahte(wurzel, beiKlick) {\n  wurzel.addEventListener('click', (e) => {\n"
         "    const zelle = e.target.closest('.zelle');\n"
         "    if (zelle) beiKlick(Number(zelle.dataset.z), Number(zelle.dataset.s));\n  });\n}\n\n"
         "export function zeichne(gitter, wurzel, dok) {\n  wurzel.replaceChildren();\n"
         "  gitter.forEach((zeile, z) => zeile.forEach((wert, s) => {\n    const e = dok.createElement('div');\n"
         "    e.className = 'zelle';\n    e.dataset.z = String(z);\n    e.dataset.s = String(s);\n"
         "    e.textContent = String(wert);\n    wurzel.append(e);\n  }));\n  console.log('gezeichnet');\n}\n\n"
         "export function beides(gitter, wurzel, dok, beiKlick) {\n  zeichne(gitter, wurzel, dok);\n"
         "  verdrahte(wurzel, beiKlick);\n  return wurzel;\n}\n\nexport const GROESSE = 8;\n")
TEST_BRUECKE = '''import pytest
from jsbruecke import DOKUMENT, JsFehler, element, im_dom, merker, rufe, selektor


def test_rufe_und_fehler():
    assert rufe("src/klick.js", "GROESSE") == 8
    with pytest.raises(JsFehler) as fehler:
        rufe("src/klick.js", "gibtsnicht")
    assert fehler.value.name == "ReferenceError" and "exportiert gibtsnicht nicht" in fehler.value.nachricht


def test_dom_merker_und_ereignisse():
    lauf = im_dom("src/klick.js", "beides", [["S", "."]], element("main", id="spiel"), DOKUMENT, merker("klicks"),
                  ereignisse=[("#spiel .zelle[data-s='1']", "click"), ("#spiel", "click")])
    assert lauf.dom == {"tag": "body", "kinder": [{"tag": "main", "id": "spiel", "kinder": [
        {"tag": "div", "klasse": "zelle", "daten": {"z": "0", "s": "0"}, "text": "S"},
        {"tag": "div", "klasse": "zelle", "daten": {"z": "0", "s": "1"}, "text": "."}]}]}
    assert lauf.aufrufe == {"klicks": [[0, 1]]}, "der Klick auf main trifft keine Zelle"
    assert lauf.konsole == ["gezeichnet"]
    assert lauf.wert["id"] == "spiel" and len(lauf.wert["kinder"]) == 2, "ein Element kommt als Baum zurück"


def test_selektor_und_fehler_im_dom():
    lauf = im_dom("src/klick.js", "zeichne", [[1]], element("section", klasse="a b"), DOKUMENT)
    assert lauf.dom["kinder"][0]["klasse"] == "a b"
    lauf = im_dom("src/klick.js", "verdrahte", element("main", id="m"), merker("k"), ereignisse=[("#m", "click")])
    assert lauf.aufrufe == {"k": []}
    with pytest.raises(JsFehler, match="kein Element zu #fehlt"):
        im_dom("src/klick.js", "verdrahte", element("main"), merker("k"), ereignisse=[("#fehlt", "click")])
    with pytest.raises(JsFehler) as fehler:
        im_dom("src/klick.js", "zeichne", [], selektor("#nichts"), DOKUMENT)
    assert fehler.value.name == "TypeError", "ein Selektor ohne Element ist null"
'''


@NODE
def test_die_bruecke(tmp_path):
    _bruecken_projekt(tmp_path, {"src/klick.js": KLICK})
    lauf = _pytest(tmp_path, TEST_BRUECKE)
    assert lauf.returncode == 0, lauf.stdout[-2500:] + lauf.stderr[-1000:]


def test_die_bruecke_ohne_node(tmp_path, monkeypatch):
    sys.path.insert(0, str(JS))
    try:
        import jsbruecke
    finally:
        sys.path.remove(str(JS))
    monkeypatch.setattr(jsbruecke.shutil, "which", lambda name: None)
    with pytest.raises(RuntimeError, match="Node.js fehlt"):
        jsbruecke.rufe("src/x.js", "f")
    assert json.loads((JS / "package.json").read_text(encoding="utf-8")) == {"private": True, "type": "module"}


# --- (5) bau --------------------------------------------------------------------------------------------------------

@pytest.fixture
def js_projekt(git_repo):
    """Ein kleines Projekt in JavaScript: src/gitter.js, ein Test über die Brücke, ein Plan mit Abnahmequelle."""
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _toml(git_repo, "js")
    _bruecken_projekt(git_repo, {GITTER: ALT_JS, "tests/test_gitter.py": TEST_GITTER, PLAN: PLAN_JS,
                                 QUELLE: TEST_NEU})
    _commit(git_repo, "projekt in js")
    return git_repo


@NODE
def test_bau_baut_eine_stufe_in_javascript(tmp_path, js_projekt):
    umg = Umg(tmp_path, js_projekt)
    with eigen(GUT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr[-2500:]
    assert "Array.from({ length: zeilen }" in (js_projekt / GITTER).read_text(encoding="utf-8")
    assert set(_git(js_projekt, "show", "--name-only", "--format=", "HEAD").split()) == {GITTER, "tests/test_leer.py"}


@NODE
def test_eine_aenderung_ausserhalb_von_funktion_scheitert(tmp_path, js_projekt):
    """Gegenprobe S75: bau prüft auch in einem Modul, dass der Versuch nur die Teile aus funktion: ändert."""
    auch = (GUT + "datei: src/gitter.js\n<<<<<<< SEARCH\n  return gitter.length;\n=======\n"
            "  return gitter.length + 0;\n>>>>>>> REPLACE\n")
    umg = Umg(tmp_path, js_projekt)
    vorher = umg.zustand_repo()
    with Attrappe("drehbuch", drehbuch=[antwort_strom(auch)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr[-2000:]
    assert "geändert außerhalb von funktion: leeresGitter (in src/gitter.js)" in r.stderr, r.stderr[-1500:]
    assert umg.zustand_repo() == vorher


@NODE
def test_ein_syntaxfehler_scheitert_an_node_vor_den_tests(tmp_path, js_projekt):
    umg = Umg(tmp_path, js_projekt)
    vorher = umg.zustand_repo()
    with Attrappe("drehbuch", drehbuch=[antwort_strom(KAPUTT)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr[-2000:]
    assert re.search(r"Syntax: node --check src/gitter\.js: .*SyntaxError", r.stderr), r.stderr[-1500:]
    assert umg.zustand_repo() == vorher


@pytest.mark.parametrize("weg", ["package.json", "tests/jsbruecke.mjs"])
def test_ohne_package_json_oder_bruecke_lehnt_bau_ab(tmp_path, js_projekt, weg):
    (js_projekt / weg).unlink()
    _commit(js_projekt, f"ohne {weg}")
    umg = Umg(tmp_path, js_projekt)
    with eigen(GUT) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT and "bau: abgelehnt: im Projekt in JavaScript fehlt" in r.stderr, \
        r.stderr[-800:]
    assert (weg.split("/")[-1] if weg != "package.json" else 'package.json mit "type": "module"') in r.stderr


def test_die_tests_einer_aenderung_an_einem_modul(tmp_path, monkeypatch):
    monkeypatch.delenv("TEAM_TEST_ORDNER", raising=False)
    for name, text in (("tests/test_gitter.py", "x = 1\n"), ("tests/test_ruf.py", "M = 'src/gitter.js'\n"),
                       ("tests/test_fremd.py", "M = 'src/andere.js'\n")):
        _schreibe(tmp_path, name, text)
    assert bau._tests_der_aenderung(tmp_path, [GITTER], "js") == ["tests/test_gitter.py", "tests/test_ruf.py"]
    assert bau._tests_der_aenderung(tmp_path, ["src/index.html"], "js") == []


# --- (6) der Installer ----------------------------------------------------------------------------------------------

def _installiere(ziel, *argumente, umgebung=None):
    ohne = {k: v for k, v in os.environ.items()
            if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    ohne.update(umgebung or {})
    return subprocess.run(["bash", str(KIT / "bash" / "install.sh"), str(ziel), *argumente], env=ohne,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
                          check=False)


def test_install_lokal_mit_js(git_repo):
    if not (KIT / "bash" / "install.sh").is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    r = _installiere(git_repo, "--lokal", "--nicht-interaktiv", "--ohne-selbsttest",
                     umgebung={"TEAM_INIT_SPRACHE": "javascript", "TEAM_INIT_ZWECK": "Ein Spiel im Browser."})
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert 'stack = "js"' in (git_repo / "werkbank.toml").read_text(encoding="utf-8")
    for name in jsteile.BRUECKE + jsteile.BLICK:  # der Blick in den Browser seit Welle S122 (Kit-BL-777)
        assert (git_repo / "tests" / name).read_bytes() == (JS / name).read_bytes(), name
    assert json.loads((git_repo / "package.json").read_text(encoding="utf-8"))["type"] == "module"
    assert jsteile.vorbereitung(git_repo) == ""
    # ein Update legt die Brücke neu ab und den Blick dazu, wenn es ihn noch nicht gab; die package.json bleibt
    (git_repo / "tests" / "browserblick.py").unlink()
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "installiert")
    (git_repo / "tests" / "jsbruecke.mjs").write_text("// alt\n", encoding="utf-8")
    (git_repo / "package.json").write_text('{"name": "spiel", "type": "module"}\n', encoding="utf-8")
    r = _installiere(git_repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    for name in ("jsbruecke.mjs", "browserblick.py"):
        assert (git_repo / "tests" / name).read_bytes() == (JS / name).read_bytes(), name
    assert (git_repo / "package.json").read_text(encoding="utf-8") == '{"name": "spiel", "type": "module"}\n'


def test_die_pwsh_fassung_kennt_js():
    ps1 = KIT / "pwsh" / "install.ps1"
    if not ps1.is_file():
        pytest.skip("install.ps1 liegt nur im Kit")
    text = ps1.read_text(encoding="utf-8")
    assert "function Werkbank-Js {" in text and "function Sprache-Aus([string]$Wert) {" in text
    assert "{ $_ -eq 'js' -or $_ -like 'javascript*' -or $_ -like 'html*' -or $_ -eq 'css' } { return 'js' }" in text
    assert text.count("Werkbank-Js\n") >= 2, "frisch und im Update"
    assert "geteilt\\werkbank\\js\\$name" in text and "geteilt\\werkbank\\js\\package.json" in text


def test_bausteine_der_vorlage_bleiben():
    assert bausteine.kopie  # die Kopie für die Tests nimmt, was git kennt: Brücke und package.json gehören dazu
