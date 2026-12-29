"""Skizze H, Welle S75a (Kit-BL-395): die Teile eines ES-Moduls in JavaScript (jsteile), wie bashteile für Bash.

DER ANLASS
    Der Owner nach `Feld L` (2026-12-22): „Ich denke als nächstes kommt das Frontend lastige dran oder was meinst du?“
    Die Probe (Welle S74, Kit-BL-394) löste zehn von zehn Aufgaben in HTML, CSS und JS im ersten Versuch. Damit lernt
    die Werkbank JavaScript: Eine Stufe ersetzt eine Funktion in einem Modul, wie in Python und Bash.
"""
import shutil
from pathlib import Path

import pytest

import jsteile

NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
LOESUNGEN = Path(jsteile.__file__).resolve().parent / "proben" / "js" / "loesungen"

MODUL = '''// Spiellogik
import { a } from "./a.js";
import { b } from "./b.js";

export const GROESSE = 8;

/**
 * Ein leeres Brett.
 */
export function neuesBrett(n = GROESSE) {
  const text = `Rang ${n}. ${"}"}: ${`x${1}`} Punkte`;
  const r = /[}/]+\\//g;
  return Array.from({ length: n }, () => Array(n).fill("."));
}

export const doppel = (x) => {
  return x * 2 / 1;
};

class Spiel {
  constructor() { this.z = 0; }
}

export default function () {
  return 1;
}

verdrahte(document.querySelector("#spiel"));
'''


def test_die_teile_eines_moduls():
    arten = [(t.art, t.name) for t in jsteile.teile(MODUL) if t.art != "leer"]
    assert arten == [("import", None), ("import", None), ("zuweisung", "GROESSE"), ("funktion", "neuesBrett"),
                     ("zuweisung", "doppel"), ("klasse", "Spiel"), ("funktion", "default"), ("anweisung", None)]
    brett = next(t for t in jsteile.teile(MODUL) if t.name == "neuesBrett")
    assert brett.zeilen[0] == "/**" and brett.zeilen[-1] == "}", "der Kommentar darüber gehört dazu"
    assert jsteile.namen(MODUL) == ["GROESSE", "neuesBrett", "doppel", "Spiel", "default"]
    assert "\n".join(z for t in jsteile.teile(MODUL) for z in t.zeilen) + "\n" == MODUL, "nichts geht verloren"


def test_ohne_semikolon_endet_die_anweisung_vor_der_naechsten_in_spalte_0():
    code = "const a = 1\nconst b = [\n  1,\n  2\n]\nexport function f() {\n  return a\n}\n"
    assert [(t.art, t.name, len(t.zeilen)) for t in jsteile.teile(code)] == [
        ("zuweisung", "a", 1), ("zuweisung", "b", 4), ("funktion", "f", 3)]
    weiter = "const c = a\n  + b;\nconst d = 2;\n"
    assert [(t.name, len(t.zeilen)) for t in jsteile.teile(weiter)] == [("c", 2), ("d", 1)]


def test_was_sich_nicht_zerlegen_laesst():
    for code, teil in (("function f() {\n  return 1;\n", "endet nicht"),
                       ('const a = "x;\n', "endet nicht in ihrer Zeile"),
                       ("const a = 1; const b = 2;\n", "zwei Anweisungen oberster Ebene in einer Zeile"),
                       ("const a = `x${1;\n", "endet nicht"),
                       ("/* offen\nconst a = 1;\n", "endet nicht"),
                       ("}\n", "schließt nichts")):
        with pytest.raises(jsteile.TeilFalsch, match=teil):
            jsteile.teile(code)
    assert jsteile.code_namen("function f( {\n") == []


def test_mehrere_namen_in_einer_deklaration_sind_kein_teil():
    assert [(t.art, t.name) for t in jsteile.teile("const a = 1, b = [1, 2];\n")] == [("anweisung", None)]
    assert jsteile.namen("let x;\nvar y = { a: 1, b: 2 };\n") == ["x", "y"]


def test_einsetzen_ersetzt_und_ergaenzt():
    alt = 'import { a } from "./a.js";\n\nexport const N = 8;\n\nexport function f() {\n  return 1;\n}\n\nstart();\n'
    code = ('import { b } from "./b.js";\nimport { a } from "./a.js";\n\nexport const M = 2;\n\n'
            "// neu\nexport function f() {\n  return 2;\n}\n\nexport function g() {\n  return M;\n}\n")
    assert jsteile.einsetzen(alt, code, False) == (
        'import { a } from "./a.js";\nimport { b } from "./b.js";\n\nexport const N = 8;\n\nexport const M = 2;\n\n'
        "// neu\nexport function f() {\n  return 2;\n}\n\nexport function g() {\n  return M;\n}\n\nstart();\n")
    assert jsteile.einsetzen(alt, "export const N = 9;\n", False).count("export const N = 9;") == 1
    assert jsteile.einsetzen("", "export function f() {}\n", True) == "export function f() {}\n"
    with pytest.raises(jsteile.TeilFalsch, match="nur Deklarationen und import"):  # an dem, was die Seite startet: S106
        jsteile.einsetzen(alt.replace("\nstart();\n", ""), "export function h() {}\n\nh();\n", False)


def test_einsetzen_in_ein_modul_ohne_funktion_und_ohne_import():
    assert jsteile.einsetzen("const a = 1;\n", "export function f() {\n  return a;\n}\n", False) == (
        "const a = 1;\n\nexport function f() {\n  return a;\n}\n")
    assert jsteile.einsetzen("start();\n", 'import { x } from "./x.js";\n', False) == (
        'import { x } from "./x.js";\n\nstart();\n')


def test_rest_ohne_die_genannten_teile_und_ohne_import():
    rest = jsteile._rest(MODUL, {"neuesBrett", "Spiel"})
    assert rest[:2] == ["export const GROESSE = 8;", "export const doppel = (x) => {"], rest
    assert "class Spiel {" not in rest and "verdrahte(document.querySelector(\"#spiel\"));" in rest
    assert all(z.strip() for z in rest) and not any(z.startswith("import") for z in rest)
    assert jsteile._rest("function f( {\n", set()) is None


def test_ausserhalb_der_genannten_teile():
    neu = MODUL.replace("return 1;", "return 2;")
    assert jsteile.ausserhalb(MODUL, neu, {"default"}) is False
    assert jsteile.ausserhalb(MODUL, neu, {"neuesBrett"}) is True
    neu_import = 'import { c } from "./c.js";\n' + MODUL
    assert jsteile.ausserhalb(MODUL, neu_import, {"neuesBrett"}) is False, "ein import zählt nicht"
    dazu = MODUL + "\nexport function neu() {}\n"
    assert jsteile.ausserhalb(MODUL, dazu, {"neu"}) is False and jsteile.ausserhalb(MODUL, dazu, {"x"}) is True
    assert jsteile.ausserhalb(MODUL, "function f( {\n", {"x"}) is False


def test_die_vorbereitung_eines_projekts(tmp_path):
    assert jsteile.vorbereitung(tmp_path) == ('im Projekt in JavaScript fehlt package.json mit "type": "module", '
                                              "tests/jsbruecke.py, tests/jsbruecke.mjs; install --lokal oder "
                                              "--update legt es an (Kit-BL-395)")
    (tmp_path / "package.json").write_text('{"type": "commonjs"}', encoding="utf-8")
    (tmp_path / "tests").mkdir()
    for name in jsteile.BRUECKE:
        (tmp_path / "tests" / name).write_text("x", encoding="utf-8")
    assert jsteile.vorbereitung(tmp_path).startswith('im Projekt in JavaScript fehlt package.json mit "type"')
    (tmp_path / "package.json").write_text('{\n  "type": "module"\n}\n', encoding="utf-8")
    assert jsteile.vorbereitung(tmp_path) == ""


def test_zeichenketten_und_muster():
    code = 'const a = "Liga bereit.";\nconst b = `Rang ${i}. ${name}: ${p} Punkte`;\nconst c = \'O\\\'Neil\\n\';\n'
    assert jsteile.zeichenketten(code) == ["Liga bereit.", "Rang ", ". ", ": ", " Punkte", "O'Neil\n"]
    assert jsteile.muster(code) == ["Liga bereit.", "Rang <>. <>: <> Punkte", "O'Neil"]
    assert jsteile.zeichenketten("const a = `x\n") == []


@NODE
def test_syntaxfehler():
    assert jsteile.syntaxfehler("export function f(a) {\n  return a + 1;\n}\n") is None
    fehler = jsteile.syntaxfehler("export function f(a) {\n  return a + ;\n}\n")
    assert fehler == "Zeile 2: SyntaxError: Unexpected token ';' (in: return a + ;)", fehler


def test_ohne_node(monkeypatch):
    monkeypatch.setattr(jsteile.shutil, "which", lambda name: None)
    assert jsteile.syntaxfehler("export const a = 1;\n") == "Node.js fehlt: node ist nicht im PATH."


@pytest.mark.parametrize("pfad", sorted(LOESUNGEN.glob("*.js")), ids=lambda p: p.name)
def test_jede_loesung_der_probe_laesst_sich_zerlegen_und_wieder_einsetzen(pfad):
    text = pfad.read_text(encoding="utf-8")
    assert "\n".join(z for t in jsteile.teile(text) for z in t.zeilen).rstrip("\n") == text.rstrip("\n")
    if pfad.name.startswith("09-"):  # ein Test: nur import und Aufrufe, kein Teil mit Namen
        assert jsteile.namen(text) == []
        return
    assert jsteile.namen(text), pfad.name
    assert jsteile.einsetzen(text, text, False) == text.rstrip("\n") + "\n"
