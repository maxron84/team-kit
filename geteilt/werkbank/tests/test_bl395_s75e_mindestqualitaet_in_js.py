"""Skizze H, Welle S75e (Kit-BL-395): die Mindestqualität für JavaScript, geprüft von der Werkbank selbst.

DER ANLASS
    `BL-395` sagt: Mit der Welle kommen die Karten des Wissens und die Mindestqualität im Bau, wie für Bash und Python
    in Welle S9 — ein Werkzeug in der Tabelle der Sprachen. Für Bash ist es shellcheck, für Python ruff. Für
    JavaScript liegt ohne npm keins auf der Maschine. Darum prüft die Werkbank selbst, mit den Regeln aus den Karten
    unter wissen/js/ und der Vorgabe des Planers: kein var, === statt ==, kein HTML aus Text, kein document.write, kein
    eval, kein leeres catch, kein throw mit Text, kein import ohne .js, kein debugger, kein CommonJS.

WAS HIER GEPRUEFT WIRD
    (1) jsguete: jede Regel trifft, was sie meint, und nichts in Zeichenketten, Vorlagen, Kommentaren und regulären
        Ausdrücken; innerHTML = "" leert nur; Aufruf und Exit wie ein Werkzeug.
    (2) guete kennt die eigene Prüfung: das Python der Werkbank, ihr Modul; nur neue Befunde zählen.
    (3) Jedes Beispiel der Karten in JavaScript besteht die Prüfung.
    (4) bau: Ein Versuch, der var einführt, scheitert an der Mindestqualität, mit Zeile und Regel für das Modell.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, antwort_strom
from test_bl395_s75a_stack_und_bau_in_js import GITTER, GUT, NODE, js_projekt

import bau
import guete
import jsguete
import wege
import wissen

JS = wege.SPRACHEN["js"]


# --- (1) die Regeln -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("code, regel", [
    ("var a = 1;\n", "JS01"),
    ("for (var i = 0; i < 2; i += 1) {}\n", "JS01"),
    ("if (a == 1) {}\n", "JS02"),
    ("if (a != b) {}\n", "JS02"),
    ("el.innerHTML = '<b>' + name + '</b>';\n", "JS03"),
    ("el.innerHTML += 'x';\n", "JS03"),
    ("el.insertAdjacentHTML('beforeend', x);\n", "JS03"),
    ("document.write('x');\n", "JS04"),
    ("eval('1 + 1');\n", "JS05"),
    ("const f = new Function('a', 'return a');\n", "JS05"),
    ("try { f(); } catch (e) {}\n", "JS06"),
    ("try { f(); } catch { /* egal */ }\n", "JS06"),
    ("throw 'kaputt';\n", "JS07"),
    ("throw `kaputt ${a}`;\n", "JS07"),
    ("import { a } from './regeln';\n", "JS08"),
    ("export { a } from '../a';\n", "JS08"),
    ("const m = await import('./spaet');\n", "JS08"),
    ("debugger;\n", "JS09"),
    ("const fs = require('fs');\n", "JS10"),
    ("module.exports = { a };\n", "JS10"),
    ("function a() {\n  try { return JSON.parse(localStorage.getItem('x')); } catch { return []; }\n}\n", "JS11"),
])
def test_jede_regel_trifft(code, regel):
    assert [b[2] for b in jsguete.befunde(code)] == [regel], jsguete.befunde(code)


def test_was_keine_regel_trifft():
    code = ("import { a } from './regeln.js';\nimport * as b from '../b.mjs';\nimport { c } from 'node:fs';\n"
            "// var x; a == b; eval(x); debugger\n/* throw 'x'; el.innerHTML = '<b>'; */\n"
            "const s = \"var y == 1; require('x')\";\nconst re = /a==b/g;\nconst t = `${a} == ${b}`;\n"
            "let variabel = a === b && a !== b && a <= b && a >= b;\nel.innerHTML = \"\";\nel.innerHTML = '';\n"
            "el.outerHTML = ``;\nthrow new RangeError('x');\ntry { f(); } catch (e) { console.error(e); }\n"
            "const evaluate = 1;\nconst requireIt = () => 1;\nobj.debugger = 1;\n"
            "// import { x } from './ohne';\nconst hilfe = \"import { y } from './auch-ohne'\";\n")
    assert jsguete.befunde(code) == []


def test_zeile_und_spalte_und_ein_kaputtes_modul():
    assert jsguete.befunde("const a = 1;\nif (a == 1) {\n  var b = 2;\n}\n") == [
        (2, 7, "JS02", "== und != wandeln um: nimm === und !=="), (3, 3, "JS01", "var: nimm const oder let")]
    assert jsguete.befunde("const a = 'offen;\n") == [], "den Syntaxfehler meldet node --check"


def test_der_aufruf_wie_ein_werkzeug(tmp_path):
    (tmp_path / "gut.js").write_text("export const A = 1;\n", encoding="utf-8")
    (tmp_path / "schlecht.js").write_text("var a = 1;\n", encoding="utf-8")
    befehl = [sys.executable, str(guete.EIGENE["jsguete"])]
    r = subprocess.run([*befehl, "gut.js"], cwd=tmp_path, capture_output=True, text=True)
    assert (r.returncode, r.stdout) == (0, "")
    r = subprocess.run([*befehl, "schlecht.js"], cwd=tmp_path, capture_output=True, text=True)
    assert (r.returncode, r.stdout) == (1, "schlecht.js:1:1: JS01 var: nimm const oder let\n")
    assert guete.befunde(r.stdout) == [guete.Befund(1, "JS01", "var: nimm const oder let")]
    r = subprocess.run([*befehl], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 2 and "Aufruf" in r.stderr


# --- (2) guete ------------------------------------------------------------------------------------------------------

def test_guete_kennt_die_eigene_pruefung(tmp_path):
    assert JS.guete == ("jsguete",)
    assert guete.programm(JS) == sys.executable
    assert guete.befehl(JS, "py") == ["py", str(Path(jsguete.__file__).resolve())]
    assert guete.befehl(wege.SPRACHEN["bash"], "sc") == ["sc", *wege.SPRACHEN["bash"].guete[1:]]
    (tmp_path / "src").mkdir()
    datei = tmp_path / "src" / "a.js"
    vorher = b"var alt = 1;\n"
    datei.write_text("var alt = 1;\nexport function f(a) {\n  if (a == 1) return 2;\n  return 3;\n}\n",
                     encoding="utf-8")
    neu, hinweis = guete.neue(JS, tmp_path, "src/a.js", vorher)
    assert hinweis == "" and [b.text() for b in neu] == ["Zeile 3: JS02 == und != wandeln um: nimm === und !=="]
    assert guete.meldung("jsguete", "src/a.js", neu) == ("jsguete src/a.js: Zeile 3: JS02 == und != wandeln um: nimm "
                                                         "=== und !==")


# --- (3) die Karten -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("karte", wissen.index("js"), ids=lambda k: k.datei)
def test_jedes_beispiel_der_karten_besteht_die_mindestqualitaet(karte):
    for zaun, code in wissen.codebloecke(wissen.lesen("js", karte)):
        if zaun == "javascript":
            assert jsguete.befunde(code) == [], karte.datei


# --- (4) bau --------------------------------------------------------------------------------------------------------

VAR = GUT.replace("  return Array.from({ length: zeilen }, () => Array(spalten).fill(wert));\n",
                  "  var gitter = Array.from({ length: zeilen }, () => Array(spalten).fill(wert));\n  return gitter;\n")


@NODE
def test_ein_versuch_mit_var_scheitert_an_der_mindestqualitaet(tmp_path, js_projekt):
    assert VAR != GUT
    umg = Umg(tmp_path, js_projekt)
    vorher = umg.zustand_repo()
    with Attrappe("drehbuch", drehbuch=[antwort_strom(VAR)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6, r.stderr[-2000:]
    assert re.search(r"jsguete src/gitter\.js: Zeile \d+: JS01 var: nimm const oder let", r.stderr), r.stderr[-1500:]
    assert umg.zustand_repo() == vorher
    assert (js_projekt / GITTER).read_text(encoding="utf-8").count("var ") == 0
