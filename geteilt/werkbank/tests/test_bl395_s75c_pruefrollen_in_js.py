"""Skizze H, Welle S75c (Kit-BL-395): Die Prüfrollen lesen ein Projekt in JavaScript.

DER ANLASS
    Nach S75a und S75b plant und baut die Werkbank Module in JavaScript, ihre Seite und ihren Stil. Harry, Marv, Frank,
    Axel und die Aushärtung kannten aber nur Python und Bash: Frank nahm keine Seite als Datei eines Funds und schrieb
    den Reproducer-Test „eines Python-Projekts“ mit import; Harry und Marv sahen ein Modul neben seiner Seite als
    Python im Zaun python; die Köpfe der Abschnitte im Diff und die Teile eines Punkts kannten keine Funktion in
    JavaScript; Axel meldete jedes Attribut der Brücke (lauf.dom, e.value.nachricht) als im Code fehlend; die
    Aushärtung fand die Namen aus funktion: weder im Modul noch in einer Vorlage im Zaun javascript.

WAS HIER GEPRUEFT WIRD
    (1) wege: die Sprache einer Gruppe aus Modul und Seite ist JavaScript, der Zaun je Datei der ihrer Art, Seite und
        Stil zählen nur im Stack js.
    (2) Frank: pruefe, ort_namen, akte_namen, zitat_namen, code_aus_erwartung, raise_zeilen und der Testschreiber in
        JavaScript; behebe führt einen Fund an einem Modul durch Test, bau und volle Suite (über die Brücke).
    (3) Harry und Marv: die Dateien eines Punkts samt Seite, der Auftrag, die Köpfe im Diff, die Teile eines Moduls,
        das Doppel an einer Seite.
    (4) Axel: der Auftrag, fehlende_namen mit der Brücke, die Kandidaten eines Doppels, der Bestandstest.
    (5) Die Aushärtung: funktion: im Modul oder in einer Vorlage im Zaun javascript; ein Hinweis nur für ein Modul
        ohne funktion, nie für eine Seite.
"""
import shutil
import subprocess
from pathlib import Path

import pytest
from test_bl395_s75a_stack_und_bau_in_js import JS, NODE, _toml

import abnahmetest
import aushaertung
import axel
import bau
import bauauftrag
import bausteine
import frank
import sweep
import wege

REGELN = ("// Die acht Richtungen auf dem Brett\n"
          "export const RICHTUNGEN = [[-1, -1], [-1, 0], [-1, 1], [0, -1], [0, 1], [1, -1], [1, 0], [1, 1]];\n\n"
          "export function imBrett(z, s) {\n  return z >= 0 && z < 8 && s >= 0 && s <= 8;\n}\n\n"
          "export function zaehle(brett, farbe) {\n  if (!Array.isArray(brett)) throw new TypeError('kein Brett');\n"
          "  return brett.flat().filter((f) => f === farbe).length;\n}\n")
GUT = REGELN.replace("s <= 8", "s < 8")
SEITE = '<!doctype html>\n<main id="brett"></main>\n<script type="module" src="spiel.js"></script>\n'
BUCH = ("# Beutebuch\n\n## Funde\n\n### HM-7 — imBrett nimmt Spalte 8\n- **Angreifer**: Marv (lokal)\n"
        f"- **Status**: {frank.OFFEN}\n- **Reproschritte**: `rufe('src/regeln.js', 'imBrett', 0, 8)`\n"
        "- **Erwartung**: Zusicherung \"imBrett prüft die Grenzen\": `regeln.imBrett` gibt für (0, 8) false; "
        "Zitat `s >= 0 && s <= 8`\n- **Realität**: true\n"
        "- **Ort des Fixes**: `src/regeln.js` (`imBrett`), `regeln.js`\n"
        "- **Reproducer-Test**: `tests/test_hm7_regeln.py`\n")
AKTE = "# Akte HM-7\n\n## Schrittweiser Fix-Plan\n\n1. In `imBrett` die Grenze prüfen; `zaehle` bleibt.\n"
ROT = ("from jsbruecke import rufe\n\n\ndef test_spalte_acht():\n"
       "    assert rufe('src/regeln.js', 'imBrett', 0, 8) is False\n")
PYPROJECT = '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'
LOG = "# Changelog\n\n## [Unreleased]\n\n### Fixes\n\n- **alt (HM-1, 1111111).** x\n"


def _schreibe(wurzel, pfad, text):
    (Path(wurzel) / pfad).parent.mkdir(parents=True, exist_ok=True)
    (Path(wurzel) / pfad).write_text(text, encoding="utf-8", newline="\n")


def _projekt(wurzel, stack="js", bruecke=True):
    """Ein Projekt in JavaScript: Modul, Seite, werkbank.toml und (mit bruecke) die Brücke unter tests/."""
    for pfad, text in {"src/regeln.js": REGELN, "src/index.html": SEITE, "src/stil.css": "main { color: red; }\n",
                       "src/rechner.py": "def f():\n    return 1\n"}.items():
        _schreibe(wurzel, pfad, text)
    if stack:
        _toml(wurzel, stack)
    if bruecke:
        for name in ("jsbruecke.py", "jsbruecke.mjs"):
            _schreibe(wurzel, f"tests/{name}", (JS / name).read_text(encoding="utf-8"))
        shutil.copyfile(JS / "package.json", Path(wurzel) / "package.json")
    return Path(wurzel)


# --- (1) wege -------------------------------------------------------------------------------------------------------

def test_sprache_zaun_und_endungen():
    js, py = wege.SPRACHEN["js"], wege.SPRACHEN["python"]
    assert wege.sprache_aus_dateien(["src/regeln.js", "src/index.html", "src/stil.css (x)"]) is js
    assert wege.sprache_aus_dateien(["src/index.html"]) is js
    assert wege.sprache_aus_dateien(["src/regeln.js", "src/a.py"]) is py
    assert wege.sprache_aus_dateien(["src/a.sh", "src/index.html"]) is py
    assert [wege.zaun(p) for p in ("src/index.html", "src/stil.css", "src/regeln.js (imBrett)", "src/a.py",
                                   "src/a.sh")] == ["html", "css", "javascript", "python", "bash"]
    # seit Welle S84a mit .php, seit Welle S92 mit .dart, seit Welle S110 mit .ps1
    assert wege.endungen("js") == (".py", ".sh", ".js", ".php", ".dart", ".ps1", ".html", ".css")
    assert wege.endungen() == wege.endungen("bash") == (".py", ".sh", ".js", ".php", ".dart", ".ps1")


def test_stack_oder_python(tmp_path):
    assert wege.stack_oder_python(tmp_path) == "python"
    _toml(tmp_path, "js")
    assert wege.stack_oder_python(tmp_path) == "js"
    _toml(tmp_path, "cobol")
    assert wege.stack_oder_python(tmp_path) == "python"
    (tmp_path / "werkbank.toml").write_text("[techstack\n", encoding="utf-8")
    assert wege.stack_oder_python(tmp_path) == "python"


# --- (2) Frank ------------------------------------------------------------------------------------------------------

def test_frank_nimmt_modul_und_seite_nur_im_stack_js(tmp_path):
    w = _projekt(tmp_path)
    f = frank.fund(BUCH.replace("`regeln.js`\n", "`regeln.js`, `src/index.html`, `src/stil.css`\n"), "HM-7")
    assert frank.pruefe(f, w) == (["src/regeln.js", "src/index.html", "src/stil.css"], [])
    _toml(w, "python")
    assert frank.pruefe(f, w) == (["src/regeln.js"], [])
    seite = frank.fund(BUCH.replace("`src/regeln.js` (`imBrett`)", "`src/index.html`"), "HM-7")
    with pytest.raises(frank.FrankFalsch, match="keine vorhandene Datei unter src/"):
        frank.pruefe(seite, w)


def test_frank_liest_die_teile_eines_moduls(tmp_path):
    w = _projekt(tmp_path)
    f = frank.fund(BUCH, "HM-7")
    assert frank.ort_namen(f["block"]) == ["imBrett"]
    assert frank.ort_namen("- **Ort des Fixes**: `src/a.js` (`$wert`), `index.html`, `stil.css`\n") == ["$wert"]
    inhalte = {"src/regeln.js": REGELN}
    assert frank.akte_namen(AKTE, inhalte) == ["imBrett", "zaehle"]
    assert frank.zitat_namen(f["block"], inhalte) == ["imBrett"]
    code = frank.code_aus_erwartung(w, f, [])
    assert "--- src/regeln.js: imBrett ---\n```javascript\nexport function imBrett(z, s) {" in code
    assert "zaehle" not in code
    assert frank.code_aus_erwartung(w, f, ["src/regeln.js"]) == ""


def test_frank_zeigt_wie_ein_modul_wirft(tmp_path):
    w = _projekt(tmp_path)
    f = frank.fund(BUCH.replace("- **Realität**: true", "- **Realität**: `TypeError` statt 0"), "HM-7")
    assert frank.raise_zeilen(w, f) == ("=== SO WIRFT DER CODE DIE GENANNTEN AUSNAHMEN ===\n"
                                        "src/regeln.js:9: if (!Array.isArray(brett)) throw new TypeError('kein "
                                        "Brett');\n\n")
    assert frank.raise_zeilen(w, frank.fund(BUCH, "HM-7")) == ""


def test_frank_schreibt_den_test_ueber_die_bruecke():
    for dateien in (["src/regeln.js"], ["src/index.html"], ["src/regeln.js", "src/stil.css"]):
        assert frank.testschreiber(dateien) is frank.TESTSCHREIBER_JS
    assert frank.testschreiber(["src/a.sh"]) is frank.TESTSCHREIBER_BASH
    assert frank.testschreiber(["src/a.py"]) is frank.TESTSCHREIBER
    text = frank.TESTSCHREIBER_JS
    assert "eines JavaScript-Projekts" in text and abnahmetest.REGELN_BRUECKE in text
    assert abnahmetest.REGELN_BRUECKE in abnahmetest.AUFTRAG_TEST_JS
    for alt in ("Python-Projekts", "import bausteine", "lmsteuerung", "Attrappe"):
        assert alt not in text, alt


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


@pytest.fixture
def js_frank(git_repo, monkeypatch):
    """Ein Projekt in JavaScript mit einem Fund an src/regeln.js; der Testschreiber ist eine Attrappe, die ROT
    schreibt."""
    _projekt(git_repo)
    for pfad, text in {"pyproject.toml": PYPROJECT, "plans/beutebuch.md": BUCH, "CHANGELOG.md": LOG,
                       "tests/test_zaehle.py": ("from jsbruecke import rufe\n\n\ndef test_zaehle():\n"
                                                "    assert rufe('src/regeln.js', 'zaehle', [[1, 2], [1]], 1) == 2\n"),
                       }.items():
        _schreibe(git_repo, pfad, text)
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-q", "-m", "projekt in js")

    def schreibe(wurzel, plan, stufe, **_):
        quelle = bauauftrag.lies(wurzel, plan, stufe).abnahme[0].quelle
        _schreibe(wurzel, quelle, ROT)
        return {"code": 0, "geschrieben": [quelle], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(abnahmetest, "abnahme_lokal", schreibe)
    return git_repo


def _bau(neu):
    """Attrappe für bau.baue_stufe: schreibt src/regeln.js, legt die Abnahme an und committet wie bau."""
    def baue(plan, stufe, trocken=False, wurzel=None, entfernt=False):
        auftrag = bauauftrag.lies(wurzel, plan, stufe)
        assert auftrag.aendern == ["src/regeln.js"] and auftrag.funktionen == ["imBrett"]
        _schreibe(wurzel, "src/regeln.js", neu)
        a = auftrag.abnahme[0]
        (wurzel / a.ziel).write_bytes((wurzel / a.quelle).read_bytes())
        bausteine.committe(wurzel, ["src/regeln.js", a.ziel], bau._nachricht(auftrag, 0.0, [], ["lokal/m"]))
        return 0
    return baue


@NODE
def test_frank_behebt_einen_fund_an_einem_modul(js_frank, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT))
    code, meldung = frank.behebe(js_frank, "HM-7")
    assert code == 0 and "HM-7 erledigt" in meldung, meldung
    assert "s < 8" in (js_frank / "src/regeln.js").read_text(encoding="utf-8")
    text = (js_frank / "plans/beutebuch.md").read_text(encoding="utf-8")
    assert "- **Status**: erledigt (Frank-Fix, " in text
    assert bausteine.unsauber(js_frank) == []


@NODE
def test_frank_ohne_fehler_im_modul_ist_der_test_nicht_rot(js_frank, monkeypatch):
    _schreibe(js_frank, "src/regeln.js", GUT)
    _git(js_frank, "commit", "-q", "-am", "schon richtig")
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT))
    code, meldung = frank.behebe(js_frank, "HM-7")
    assert code == 6 and "schlägt ohne Fix nicht fehl" in meldung, meldung


@NODE
def test_frank_ein_fix_der_die_suite_bricht(js_frank, monkeypatch):
    monkeypatch.setattr(bau, "baue_stufe", _bau(GUT.replace("=== farbe", "!== farbe")))
    code, meldung = frank.behebe(js_frank, "HM-7")
    assert code == 6 and "volle Suite nach dem Fix rot" in meldung, meldung
    assert "s <= 8" in (js_frank / "src/regeln.js").read_text(encoding="utf-8")


# --- (3) Harry und Marv ---------------------------------------------------------------------------------------------

def test_die_dateien_eines_punkts_samt_seite(tmp_path, monkeypatch):
    geaendert = ["src/spiel.js", "src/index.html", "src/stil.css", "tests/test_spiel.py"]
    punkt = "spiel.zeichne: hängt die Zellen an #brett in index.html"
    assert sweep.dateien(punkt, geaendert, wege.endungen("js")) == ["src/spiel.js", "src/index.html"]
    assert sweep.dateien(punkt, geaendert) == ["src/spiel.js"]
    gesehen = []
    monkeypatch.setattr(sweep, "dateien", lambda p, g, e=sweep.ENDUNGEN: gesehen.append(e) or [])
    for stack in ("js", "python"):
        _toml(tmp_path, stack)
        art, _ = sweep.pruefe_punkt(tmp_path, "marv", "plans/p.md", 1, punkt, ([], []), "a", "b", geaendert)
        assert art == "ungeprueft"
    assert gesehen == [wege.endungen("js"), wege.endungen("python")]


def test_der_auftrag_an_harry_mit_modul_und_seite():
    text = sweep.anfrage("harry", "spiel.zeichne: x", [], [], "", {"src/spiel.js": "export function zeichne() {}\n",
                                                                  "src/index.html": SEITE})
    assert "in einem JavaScript-Projekt" in text and "Python" not in text
    assert "--- src/spiel.js ---\n```javascript\nexport function zeichne" in text
    assert "--- src/index.html ---\n```html\n<!doctype html>" in text


def test_die_teile_und_koepfe_eines_moduls():
    assert sweep._knoten("src/regeln.js", REGELN) == [("RICHTUNGEN", 1, 2), ("imBrett", 4, 6), ("zaehle", 8, 11)]
    assert sweep._knoten("src/regeln.js", "export function a() {\n  return 1;\n} export function b() {}\n") == []
    assert sweep._knoten("src/index.html", SEITE) == []
    diff = ("diff --git a/src/regeln.js b/src/regeln.js\n--- a/src/regeln.js\n+++ b/src/regeln.js\n"
            "@@ -4,3 +4,3 @@ export const RICHTUNGEN = [[-1, -1]];\n export function imBrett(z, s) {\n"
            "-  return z >= 0 && z < 8 && s >= 0 && s <= 8;\n+  return z >= 0 && z < 8 && s >= 0 && s < 8;\n }\n")
    neu = sweep.funktionskoepfe(diff, {"src/regeln.js": REGELN}, {"src/regeln.js": GUT})
    assert "@@ -4,3 +4,3 @@ geändert: imBrett\n" in neu and "RICHTUNGEN = [[-1, -1]]" not in neu
    texte = sweep.teiltexte("marv", "regeln.imBrett: prüft die Grenzen", ([], []), neu, {"src/regeln.js": GUT})
    assert len(texte) == 1
    assert "--- src/regeln.js (imBrett) ---\n```javascript\nexport function imBrett(z, s) {" in texte[0]
    assert "filter((f)" not in texte[0] and "in einem JavaScript-Projekt" in texte[0]


def test_ein_doppel_an_einer_seite():
    buch = ("# Beutebuch\n\n## Funde\n\n### HM-5 — alt\n- **Status**: an Frank übergeben\n"
            "- **Erwartung**: Zusicherung \"das Brett hat 64 Felder\": 64\n"
            "- **Ort des Fixes**: `src/spiel.js`, `src/index.html`\n- **Reproducer-Test**: `tests/test_hm5_spiel.py`\n")
    fund = {"Erwartung": ['Zusicherung "das Brett hat 64 Felder": 64']}
    assert sweep.doppel(buch, fund, ["src/spiel.js", "src/index.html"]) == "HM-5"
    assert sweep.doppel(buch, fund, ["src/spiel.js"]) is None
    assert sweep.ziel("HM-7", ["src/index.html"]) == "tests/test_hm7_index.py"


# --- (4) Axel -------------------------------------------------------------------------------------------------------

TEST_BRUECKE = ("import pytest\nfrom jsbruecke import DOKUMENT, JsFehler, element, im_dom, rufe\n\n\n"
                "def test_brett():\n    lauf = im_dom('src/regeln.js', 'zaehle', [[1]], 1, ereignisse=[])\n"
                "    assert lauf.wert == 1 and lauf.dom and lauf.konsole == [] and lauf.aufrufe == {}\n"
                "    assert rufe('src/regeln.js', 'zaehle', [[1]], 1) == 1\n"
                "    assert element('main', id='brett', klasse='feld', farbe='weiss') and DOKUMENT\n"
                "    with pytest.raises(JsFehler) as e:\n        rufe('src/regeln.js', 'zaehle', None, 1)\n"
                "    assert e.value.name == 'TypeError' and 'Brett' in e.value.nachricht\n"
                "    assert rufe('src/regeln.js', 'RICHTUNGEN')['zeile'] == 0\n")


def test_axel_liest_ein_modul_und_seine_seite(tmp_path):
    w = _projekt(tmp_path)
    f = frank.fund(BUCH, "HM-7")
    text = axel.anfrage(f, "kein Versuch grün", "tests/test_hm7_regeln.py", ROT, [],
                        {"src/regeln.js": REGELN, "src/index.html": SEITE})
    assert "eines JavaScript-Projekts" in text and "Python-Projekts" not in text
    assert "--- src/regeln.js ---\n```javascript\n// Die acht" in text
    assert "--- src/index.html ---\n```html\n<!doctype html>" in text
    text = axel.anfrage_gruen(f, "grün", "tests/test_hm7_regeln.py", ROT, [], {"src/index.html": SEITE})
    assert "eines JavaScript-Projekts" in text and "```html\n<!doctype html>" in text
    assert axel.fehlende_namen(w, TEST_BRUECKE) == ["zeile"]
    assert axel.fehlende_namen(w, TEST_BRUECKE.replace("lauf.konsole", "lauf.ausgabe")) == ["ausgabe", "zeile"]
    (w / "tests" / "jsbruecke.py").unlink()
    assert {"wert", "dom", "konsole", "aufrufe", "nachricht", "klasse"} <= set(axel.fehlende_namen(w, TEST_BRUECKE))


def test_axel_doppel_kandidaten_an_einer_seite():
    buch = ("# Beutebuch\n\n## Funde\n\n### HM-3 — alt\n- **Status**: erledigt (Frank-Fix, abc1234)\n"
            "- **Ort des Fixes**: `src/index.html`\n- **Reproducer-Test**: `tests/test_hm3_index.py`\n\n"
            "### HM-4 — neu\n- **Status**: an Axel übergeben\n- **Ort des Fixes**: `src/index.html`\n"
            "- **Reproducer-Test**: `tests/test_hm4_index.py`\n")
    f = frank.fund(buch, "HM-4")
    assert [k["hm"] for k in axel.doppel_kandidaten(buch, f, stack="js")] == ["HM-3"]
    assert axel.doppel_kandidaten(buch, f) == []
    assert ".html" in axel._code_endungen("js") and ".html" not in axel._code_endungen()


def test_axel_schreibt_einen_bestandstest_in_javascript(tmp_path, monkeypatch):
    w = _projekt(tmp_path)
    _schreibe(w, "tests/test_alt.py", ROT)
    _schreibe(w, "plans/frank/hm-7.md", frank.plan_text(frank.fund(BUCH, "HM-7"), ["src/regeln.js"], []))
    auftrag = bauauftrag.lies(w, "plans/frank/hm-7.md", 1)
    akte = {"ursache": "Test", "test": "tests/test_alt.py", "grund": "verlangt true", "plan": "1. false"}
    monkeypatch.setattr(axel, "kaskaden_abnahme", lambda *_: None)
    monkeypatch.setattr(axel, "abgeschlossener_fund", lambda *_: None)
    monkeypatch.setattr(axel, "pruefer", lambda *_: (None, None))
    gesehen = []

    def anfrage_test(wurzel, auftrag, ziel, vorlage, zusatz):
        gesehen.append(vorlage)
        raise RuntimeError("halt")

    monkeypatch.setattr(abnahmetest, "anfrage_test", anfrage_test)
    with pytest.raises(RuntimeError, match="halt"):
        axel.neuer_test(w, "http://x", None, frank.fund(BUCH, "HM-7"), auftrag, akte, ROT, [(1, "a", "b")])
    assert gesehen == [axel.BESTANDSTEST.replace("eines Python-Projekts", "eines JavaScript-Projekts")]


# --- (5) Die Aushärtung ---------------------------------------------------------------------------------------------

PLAN_JS = ("# Plan\n\n## Stufe 1 — Grenzen\n\n```javascript\nexport function neueGrenze(z) {\n  return z < 8;\n}\n"
           "```\n\n"
           "```bauauftrag\naendern: src/regeln.js\nfunktion: imBrett\nfunktion: neueGrenze\nfunktion: RICHTUNGEN\n"
           "abnahme: tests/test_grenzen.py\n```\n\n"
           "## Stufe 2 — Seite\n\n```bauauftrag\naendern: src/index.html\nabnahme: tests/test_seite.py\n```\n\n"
           "## Stufe 3 — Zählen\n\n```bauauftrag\naendern: src/regeln.js\nabnahme: tests/test_zaehlen.py\n```\n\n"
           "## Stufe 4 — Fehlt\n\n```bauauftrag\naendern: src/regeln.js\nfunktion: gibtsNicht\n"
           "abnahme: tests/test_fehlt.py\n```\n")


def test_aushaertung_kennt_die_teile_eines_moduls(tmp_path):
    w = _projekt(tmp_path)
    _schreibe(w, "plans/plan.md", PLAN_JS)
    for n in range(1, 5):
        _schreibe(w, f"plans/plan/stufe-{n}/tests/test_x.py", "def test_x():\n    pass\n")
    fehler, hinweise = aushaertung.funktion_pruefen(w, "plans/plan.md")
    assert fehler == ["Stufe 4: funktion gibtsNicht steht in keiner Datei aus aendern und in keiner Vorlage"]
    assert hinweise == ["Stufe 3: ändert src/regeln.js ohne Zeile funktion (kein Zaun, keine Teile)"]
