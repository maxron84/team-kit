"""Skizze H, Welle S75b (Kit-BL-395): plan für ein Projekt in JavaScript — Schnitt, Vorlage, Wortlaut, Fokus und
Selbstprüfung.

DER ANLASS
    Nach der Probe (Welle S74: zehn von zehn) lernt die Werkbank JavaScript. plan kannte Python und Bash: je Stufe
    eine Datei src/<name>.py oder .sh, die Vorlage im Zaun python oder bash, das Einsetzen über den Syntaxbaum oder
    bashteile, der Wortlaut aus deren Zeichenketten.

WAS HIER GEPRUEFT WIRD
    (1) Mit stack = "js": der Schnitt nimmt src/<name>.js, .html und .css; eine Seite oder ein Stil ändert eine Stufe
        als Ganzes, ohne funktion; ein Name darf $ tragen. Die Vorlage steht im Zaun javascript (js gilt auch), besteht
        node --check und trägt bei aendern nur Teile; eine Seite steht im Zaun html. zaun_namen nennt die Teile, die
        Übersicht je Modul seine Teile, je Seite und Stil eine Zeile. Der Wortlaut findet Texte in der Seite, auch in
        einer, die keine Stufe ändert. Der Testschreiber bekommt die Vorgabe für JavaScript mit der Brücke.
    (2) Ein ganzer Lauf: neu src/logik/zaehlen.js, aendern src/regeln.js mit funktion istLeer, aendern src/index.html als
        Ganzes — die Selbstprüfung setzt alle drei in einer Wegwerf-Kopie ein, die Tests rufen den Code über die
        Brücke, alles grün.
"""
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import bauauftrag
import lmrest
import lmsteuerung
import planer
import selbstpruefung
import wege

JS = wege.SPRACHEN["js"]
S = chr(0x2014)
Z = "`" * 3
AUF, ZU = chr(0x201E), chr(0x201C)
ORT = "plans/team-kaskade-1-zaehlen/auftrag.md"
PLAN = "plans/team-kaskade-1-zaehlen.md"
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
BRUECKE = Path(planer.__file__).resolve().parent / "js"
REGELN = ("// regeln — die Regeln des Spiels.\n\nexport const LEER = \".\";\n\n"
          "export function istLeer(wert) {\n  return false;\n}\n")
SEITE = "<!DOCTYPE html>\n<html lang=\"de\">\n<body>\n  <h1>Spiel</h1>\n</body>\n</html>\n"
AUFTRAG = ("**Plan:** Kaskade 1 " + S + " Zählen\n**Typ:** Produkt\n**Auftrag:** zählt die Steine.\n"
           f"**Vorbild:** keins\n---\n\n## Schnittstelle\n\n- src/logik/zaehlen.js (neu) exportiert zaehle(gitter, wert).\n"
           f"- src/regeln.js: istLeer(wert) ist true genau für LEER.\n"
           f"- src/index.html zeigt die Überschrift {AUF}Reversi{ZU}.\n")
SCHNITT = (f"## Stufe 1 {S} Zählen\nneu: src/logik/zaehlen.js\ninhalt: zaehle zählt.\n\n"
           f"## Stufe 2 {S} Leer\naendern: src/regeln.js\nfunktion: istLeer\ninhalt: istLeer prüft LEER.\n\n"
           f"## Stufe 3 {S} Seite\naendern: src/index.html\ninhalt: die Überschrift Reversi.\n")
FOKUS = f"{Z}fokus\nnaht: zaehlen.zaehle: zählt jeden Wert, der gleich ist.\n{Z}\n"
ZAEHLEN = (f"**Umsetzung:** neu.\n\n{Z}javascript\n/** Zählt die Felder mit dem Wert. */\n"
           "export function zaehle(gitter, wert) {\n  return gitter.flat().filter((w) => w === wert).length;\n}\n"
           f"{Z}\n")
LEER = (f"**Umsetzung:** istLeer.\n\n{Z}js\nexport function istLeer(wert) {{\n  return wert === LEER;\n}}\n{Z}\n")
HTML = (f"**Umsetzung:** die Seite.\n\n{Z}html\n<!DOCTYPE html>\n<html lang=\"de\">\n<body>\n  <h1>Reversi</h1>\n"
        f"  <script type=\"module\" src=\"main.js\"></script>\n</body>\n</html>\n{Z}\n")
TEST_KOPF = ("from pathlib import Path\n\nfrom jsbruecke import rufe\n\n"
             "WURZEL = Path(__file__).resolve().parents[1]\n\n\n")
TESTS = {1: TEST_KOPF + "def test_zaehle():\n"
                        "    assert rufe('src/logik/zaehlen.js', 'zaehle', [['S', 'W'], ['S']], 'S') == 2\n",
         2: TEST_KOPF + "def test_leer():\n    assert rufe('src/regeln.js', 'istLeer', '.') is True\n"
                        "    assert rufe('src/regeln.js', 'istLeer', 'S') is False\n",
         3: TEST_KOPF + "def test_seite():\n    assert '<h1>Reversi</h1>' in (WURZEL / 'src' / 'index.html')"
                        ".read_text(encoding='utf-8')\n"}


def _wurzel(tmp_path):
    w = tmp_path / "projekt"
    (w / "src").mkdir(parents=True)
    (w / "tests").mkdir()
    (w / "src" / "regeln.js").write_text(REGELN, encoding="utf-8")
    (w / "src" / "index.html").write_text(SEITE, encoding="utf-8")
    (w / "werkbank.toml").write_text('[techstack]\nstack = "js"\n', encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(BRUECKE / name, w / "tests" / name)
    shutil.copyfile(BRUECKE / "package.json", w / "package.json")
    return w


# --- (1) die Teile von plan ---------------------------------------------------------------------------------------

def test_der_schnitt_in_javascript(tmp_path):
    w = _wurzel(tmp_path)
    schnitt = planer.schnitt_lesen(SCHNITT, w, JS)
    assert [(s["datei"], s["neu"], s["funktionen"]) for s in schnitt] == [
        ("src/logik/zaehlen.js", True, []), ("src/regeln.js", False, ["istLeer"]), ("src/index.html", False, [])]
    assert planer.schnitt_lesen(SCHNITT.replace("funktion: istLeer", "funktion: $leer, istLeer"), w, JS)[1][
        "funktionen"] == ["$leer", "istLeer"]
    with pytest.raises(planer.NichtInForm, match=r"src/logik/zaehlen\.ts ist keine Datei src/\[<ordner>/\]<name>\.js "
                                                 r"oder \.html oder \.css"):
        planer.schnitt_lesen(SCHNITT.replace("src/logik/zaehlen.js", "src/logik/zaehlen.ts"), w, JS)
    with pytest.raises(planer.NichtInForm, match=r"src/index\.html schreibt die Stufe als Ganzes, ohne Zeile funktion"):
        planer.schnitt_lesen(SCHNITT.replace("inhalt: die Überschrift", "funktion: h1\ninhalt: die Überschrift"), w, JS)
    with pytest.raises(planer.NichtInForm, match="aendern ohne Zeile funktion"):
        planer.schnitt_lesen(SCHNITT.replace("funktion: istLeer\n", ""), w, JS)
    with pytest.raises(planer.NichtInForm, match="keine Datei src/<name>.py"):
        planer.schnitt_lesen(SCHNITT, w)


@NODE
def test_die_vorlage_in_javascript_und_html():
    assert planer.vorlage_lesen(ZAEHLEN, True, JS).startswith("**Umsetzung:**")
    assert planer.vorlage_lesen(LEER, False, JS), "der Zaun js gilt wie javascript"
    with pytest.raises(planer.NichtInForm, match=r"besteht node --check nicht: Zeile 3: SyntaxError: Unexpected "
                                                 r"token '\)' \(in: return gitter"):
        planer.vorlage_lesen(ZAEHLEN.replace("=== wert", "=== "), True, JS)
    with pytest.raises(planer.NichtInForm, match="nur Deklarationen und import"):
        planer.vorlage_lesen(f"x\n\n{Z}javascript\nexport function f() {{}}\n\nf();\n{Z}\n", False, JS)
    with pytest.raises(planer.NichtInForm, match="nicht javascript"):
        planer.vorlage_lesen(ZAEHLEN.replace(f"{Z}javascript", f"{Z}python"), True, JS)
    seite = planer._fuer(JS, {"datei": "src/index.html"})
    assert (seite.zaun, seite.endung, seite.syntax) == ("html", ".html", ())
    assert planer.vorlage_lesen(HTML, False, seite)
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist javascript, nicht html"):
        planer.vorlage_lesen(ZAEHLEN, False, seite)
    assert planer._fuer(JS, {"datei": "src/logik/zaehlen.js"}) is JS and planer._fuer(planer.PY, {"datei": "a.html"}) is \
        planer.PY


def test_zaun_namen_fokus_und_uebersicht(tmp_path):
    assert planer.zaun_namen(ZAEHLEN, JS) == ["zaehle"]
    assert planer.zaun_namen(LEER, JS) == ["istLeer"]
    assert planer.zaun_namen(HTML, JS) == []
    schnitt = [{"datei": "src/logik/zaehlen.js"}, {"datei": "src/regeln.js"}, {"datei": "src/index.html"}]
    assert planer.fokus_lesen(FOKUS, schnitt) == ["naht: zaehlen.zaehle: zählt jeden Wert, der gleich ist."]
    w = _wurzel(tmp_path)
    assert planer.uebersicht(w, "", JS) == ("src/index.html: die Seite (HTML, als Ganzes)\n"
                                            "src/regeln.js: regeln — die Regeln des Spiels.\n  LEER =\n"
                                            "  export function istLeer(wert)\n")


def test_der_wortlaut_findet_texte_in_der_seite(tmp_path):
    w = _wurzel(tmp_path)
    (w / "src" / "index.html").write_text(SEITE.replace("Spiel", "Reversi"), encoding="utf-8")
    stuecke = [("zitat", "Reversi"), ("zitat", "Neu")]
    schnitt = [{"nr": 1, "datei": ["src/logik/zaehlen.js"], "neu": True, "funktionen": []}]
    assert planer.offene_stuecke(stuecke, w, schnitt, JS) == [("zitat", "Neu")], "unberührt in der Seite"
    ganz = [{"nr": 1, "datei": ["src/index.html"], "neu": False, "funktionen": []}]
    assert planer.offene_stuecke(stuecke, w, ganz, JS) == stuecke, "ersetzt die Stufe die Seite, wie bisher"
    codes = [planer._code_der_vorlage(HTML), planer._code_der_vorlage(ZAEHLEN)]
    assert codes[0].startswith('"<!DOCTYPE html>') and codes[1].startswith("/** Zählt")
    assert selbstpruefung.fehlende([("zitat", "Reversi")], codes, "js") == []


def test_stand_vor_einer_stufe(tmp_path):
    w = _wurzel(tmp_path)
    schnitt = planer.schnitt_lesen(SCHNITT, w, JS)
    stand = planer.stand_vor(w, schnitt, [ZAEHLEN, LEER, HTML], 4)
    assert stand["src/logik/zaehlen.js"].startswith("/** Zählt die Felder")
    assert "return wert === LEER;" in stand["src/regeln.js"] and "export const LEER" in stand["src/regeln.js"]
    assert "<h1>Reversi</h1>" in stand["src/index.html"]


def test_die_vorgaben_und_der_testschreiber(tmp_path):
    vorgaben = planer.vorgaben(JS)
    assert vorgaben["schnitt"] is planer.SCHNITT_JS and vorgaben["vorlage"] is planer.VORLAGE_JS
    assert "eines JavaScript-Projekts" in vorgaben["fokus"] and "das Modul <modul>.js steht" in vorgaben["fokus"]
    assert "Codeblock javascript (bei einer Seite html, bei einem Stil css);" in vorgaben["runde"]
    assert "Codeblock javascript" in vorgaben["runde_frueher"]
    assert "kein innerHTML" in vorgaben["vorlage"] and "import mit dem Pfad ab dieser Datei samt .js" in vorgaben["vorlage"]
    assert "\"../logik/regeln.js\"" in vorgaben["vorlage"] and "href=\"stil/<name>.css\"" in vorgaben["vorlage"]
    w = _wurzel(tmp_path)
    # seit Welle S81 mit den Pfaden des Projekts (Kit-BL-590); ohne Dateien bleibt es AUFTRAG_TEST_JS selbst
    assert abnahmetest.vorlage_fuer(w) == abnahmetest.AUFTRAG_TEST_JS.replace(abnahmetest.REGELN_BRUECKE,
                                                                             abnahmetest.regeln_bruecke(w))
    assert "from jsbruecke import JsFehler, rufe" in abnahmetest.AUFTRAG_TEST_JS
    assert "in einem JavaScript-Projekt" in abnahmetest.AUFTRAG_TEST_JS


# --- (2) ein ganzer Lauf --------------------------------------------------------------------------------------------

class _Sitzung:
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


@NODE
def test_ein_ganzer_lauf_in_javascript(tmp_path, monkeypatch):
    w = _wurzel(tmp_path)
    (w / "src" / "main.js").write_text('import { istLeer } from "./regeln.js";\n\nistLeer(".");\n', encoding="utf-8")
    (w / ORT).parent.mkdir(parents=True)
    (w / ORT).write_text(AUFTRAG, encoding="utf-8")
    vorgaben, anfragen, vorlagen = planer.vorgaben(JS, w), [], [ZAEHLEN, LEER, HTML]

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        for was in ("runde", "vorlage", "schnitt", "fokus"):
            if text.startswith(vorgaben[was]):
                anfragen.append(was)
                antwort = vorlagen.pop(0) if was == "vorlage" else {"schnitt": SCHNITT, "fokus": FOKUS}[was]
                return SimpleNamespace(text=antwort, prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                                       erzeugen_s=0.0)
        raise AssertionError(text[:120])

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "js").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(TESTS[stufe], encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    code, meldung = planer.lauf(w, ORT)
    assert code == 0, meldung
    assert anfragen == ["schnitt", "vorlage", "vorlage", "vorlage", "fokus"]
    plan = (w / PLAN).read_text(encoding="utf-8")
    assert "neu: src/logik/zaehlen.js\n" in plan and "aendern: src/regeln.js\nfunktion: istLeer\n" in plan
    assert "aendern: src/index.html\nabnahme:" in plan, "eine Seite ohne funktion"
    assert (w / "src" / "regeln.js").read_text(encoding="utf-8") == REGELN, "Das Repo bleibt, wie es ist."
    assert (w / "src" / "index.html").read_text(encoding="utf-8") == SEITE
