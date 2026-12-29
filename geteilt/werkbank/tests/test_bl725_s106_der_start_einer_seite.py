"""Skizze H, Welle S106 (Kit-BL-725): Eine Stufe kann den Start einer Seite umbauen.

DER ANLASS
    In der zweiten Kaskade eines kleinen Spiels im Browser wollte der Mensch seine besten fünf Spiele sehen. Dafür
    muss src/main.js jedes gewonnene Spiel speichern, und das steht in form.addEventListener("submit", …), einer
    Anweisung oberster Ebene. Eine Stufe mit aendern durfte aber nur Deklarationen und import tragen. Der Plan lief
    zweimal, und jede Antwort des Modells kam zurück: „der Code einer Stufe trägt nur Deklarationen und import, hier
    auch: form.addEventListener("submit", beimRaten);“. Nach je fünf Minuten war Schluss, ohne einen Weg daran vorbei.

WAS HIER GEPRUEFT WIRD
    (1) jsteile.startet erkennt ein Modul, das beim Laden selbst etwas tut; einsetzen nimmt dann einen Code mit
        Anweisungen als die ganze Datei; unvollstaendig sagt, wenn das Modell nur schrieb, was sich ändert.
    (2) Der Schnitt streicht die Namen der Zeile funktion an so einem Modul, die Anfrage sagt es dem Modell, ein
        halber Code kommt zurück, höchstens zweimal, und jedes andere Modul bleibt, wie es war.
    (3) Ein ganzer Lauf: Der Plan entsteht, ohne Zaun an src/main.js, und bau darf jede Zeile darin ändern.
"""
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import aushaertung
import bauauftrag
import jsteile
import lmrest
import lmsteuerung
import planer
import selbstpruefung
import wege

JS = wege.SPRACHEN["js"]
S = chr(0x2014)
Z = "`" * 3
ORT = "plans/team-kaskade-2-bestenliste/auftrag.md"
PLAN = "plans/team-kaskade-2-bestenliste.md"
NODE = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js fehlt")
BRUECKE = Path(planer.__file__).resolve().parent / "js"
SEITE = ("<!DOCTYPE html>\n<html lang=\"de\">\n<body>\n  <form id=\"formular\"><input id=\"eingabe\">"
         "<button>Raten</button></form>\n  <p id=\"antwort\"></p>\n  <button id=\"neu\">Neu</button>\n"
         "  <script type=\"module\" src=\"main.js\"></script>\n</body>\n</html>\n")
MAIN = """// main.js: verbindet Eingabe und Anzeige.
import { rate } from "./logik/spiel.js";

let versuche = 0;

const form = document.getElementById("formular");
const eingabe = document.getElementById("eingabe");
const neu = document.getElementById("neu");

form.addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  versuche += 1;
  document.getElementById("antwort").textContent = rate(eingabe.value);
});

neu.addEventListener("click", () => {
  versuche = 0;
});
"""
MAIN_NEU = MAIN.replace("rate(eingabe.value);", "`${rate(eingabe.value)} (${versuche})`;")
SPIEL = "// spiel.js: die Regel.\nexport function rate(text) {\n  return text === \"7\" ? \"richtig\" : \"falsch\";\n}\n"
NUR_DIE_AENDERUNG = ("form.addEventListener(\"submit\", (ereignis) => {\n  ereignis.preventDefault();\n"
                     "  versuche += 1;\n});\n")


def _text(code):
    return f"**Umsetzung:** zählt.\n\n{Z}javascript\n{code}{Z}\n"


def _schnitt(funktion="funktion: zeige\n", art="aendern", datei="src/main.js"):
    return f"## Stufe 1 {S} Der Start\n{art}: {datei}\n{funktion}inhalt: zeigt die Zahl der Versuche.\n"


@pytest.fixture
def w(tmp_path):
    w = tmp_path / "projekt"
    (w / "src" / "logik").mkdir(parents=True)
    (w / "tests").mkdir()
    (w / "src" / "main.js").write_text(MAIN, encoding="utf-8")
    (w / "src" / "logik" / "spiel.js").write_text(SPIEL, encoding="utf-8")
    (w / "src" / "index.html").write_text(SEITE, encoding="utf-8")
    (w / "werkbank.toml").write_text('[techstack]\nstack = "js"\n', encoding="utf-8")
    (w / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests"]\n', encoding="utf-8")
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copyfile(BRUECKE / name, w / "tests" / name)
    shutil.copyfile(BRUECKE / "package.json", w / "package.json")
    return w


# --- (1) die Teile --------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, startet", [
    (MAIN, True), ("starte(document);\n", True), ("// Der Start\nstarte(document);\n", True),
    ("if (window.x) {\n  a();\n}\n", True), ("await lade();\n", True),
    (SPIEL, False), ("", False), ("function a() {}\nexport { a };\n", False), ("export default 3;\n", False),
    ("const { a, b } = x;\n", False), ("const a = 1, b = 2;\n", False), ('"use strict";\nfunction a() {}\n', False),
    ("function a( {\n", False),  # lässt sich nicht zerlegen
])
def test_wer_startet(text, startet):
    assert jsteile.startet(text) is startet


def test_ein_langes_modul_bleibt_bei_seinen_teilen():
    zeile = "starte(document);\n"
    assert jsteile.startet(zeile + "// x\n" * (jsteile.START_ZEILEN - 2))
    assert not jsteile.startet(zeile + "// x\n" * (jsteile.START_ZEILEN - 1))


def test_ein_code_mit_anweisungen_ist_die_ganze_datei():
    assert jsteile.einsetzen(MAIN, MAIN_NEU, neu=False) == MAIN_NEU
    assert jsteile.einsetzen(MAIN, MAIN_NEU.replace("\n", "\r\n"), neu=False) == MAIN_NEU
    nur_teile = jsteile.einsetzen(MAIN, "let versuche = 5;\n", neu=False)
    assert nur_teile == MAIN.replace("let versuche = 0;", "let versuche = 5;"), "Teile ersetzen Teile wie bisher"
    with pytest.raises(jsteile.TeilFalsch, match=r"nur Deklarationen und import, hier auch: console\.log"):
        jsteile.einsetzen(SPIEL, SPIEL + "console.log(rate(\"7\"));\n", neu=False)


@pytest.mark.parametrize("code, satz", [
    (MAIN_NEU, ""),
    (NUR_DIE_AENDERUNG, "form steht nicht darin, wird aber benutzt"),
    ("let versuche = 1;\n", "keine Anweisung oberster Ebene steht darin, die Seite täte beim Laden nichts"),
    # ein Umbau, der die Namen in eine Funktion zieht, ist ganz
    ("import { starte } from \"./oberflaeche/spiel.js\";\n\nstarte(document);\n", ""),
    # ein Name, der jetzt aus einem import kommt, ist da
    ("import { form } from \"./oberflaeche/spiel.js\";\n\nform.addEventListener(\"submit\", () => {});\n", ""),
    ("document.title = \"x\";\n", ""),
])
def test_was_einem_halben_code_fehlt(code, satz):
    assert jsteile.unvollstaendig(MAIN, code) == satz


def test_was_sich_nicht_zerlegen_laesst_sagt_warum():
    assert "endet nicht" in jsteile.unvollstaendig(MAIN, "starte(document;\n")


# --- (2) der Schnitt und die Vorlage --------------------------------------------------------------------------------

def test_der_schnitt_streicht_die_namen_am_start(w):
    for zeile in ("funktion: zeige\n", ""):
        s, = planer.schnitt_lesen(_schnitt(zeile), w, JS)
        assert (s["neu"], s["funktionen"], s["start"]) == (False, [], True)
    s, = planer.schnitt_lesen(_schnitt("", "neu"), w, JS)
    assert s["neu"] is False and s["start"], "neu für eine Datei, die es gibt, heißt aendern (Kit-BL-698)"


def test_jedes_andere_modul_bleibt_wie_es_war(w):
    s, = planer.schnitt_lesen(_schnitt("funktion: rate\n", datei="src/logik/spiel.js"), w, JS)
    assert s["funktionen"] == ["rate"] and "start" not in s
    with pytest.raises(planer.NichtInForm, match="aendern ohne Zeile funktion"):
        planer.schnitt_lesen(_schnitt("", datei="src/logik/spiel.js"), w, JS)
    s, = planer.schnitt_lesen(_schnitt("", "neu", "src/logik/neu.js"), w, JS)
    assert s["neu"] and "start" not in s


def test_ein_start_den_erst_eine_fruehere_stufe_anlegt(w):
    (w / "src" / "main.js").unlink()
    text = _schnitt("", "neu") + _schnitt("funktion: zeige\n").replace("Stufe 1", "Stufe 2")
    erste, zweite = planer.schnitt_lesen(text, w, JS)
    assert erste["neu"] and "start" not in erste
    assert not zweite["neu"] and zweite["start"] and zweite["funktionen"] == []


def test_die_anfrage_sagt_es(w):
    s, = planer.schnitt_lesen(_schnitt(), w, JS)
    a = {"text": "x", "rumpf": "x", "dateien": [], "sprache": JS}
    anfrage = planer.anfrage_vorlage(a, w, [s], [], s)
    assert "aendern: src/main.js\ninhalt: zeigt die Zahl der Versuche.\nsrc/main.js startet die Seite: Es trägt" in anfrage
    assert "Dein Code ist die ganze neue Datei" in anfrage and "neu.addEventListener" in anfrage, "die Datei steht dabei"
    for runde in (planer.anfrage_runde(a, w, [s], [_text(MAIN_NEU)], s, "def test_a():\n    pass\n", "rot"),
                  planer.anfrage_runde_frueher(a, w, [s], [_text(MAIN_NEU)], s, 1, "def test_a():\n    pass\n", "rot")):
        assert "Dein Code ist die ganze neue Datei" in runde
    anderes, = planer.schnitt_lesen(_schnitt("funktion: rate\n", datei="src/logik/spiel.js"), w, JS)
    assert "startet die Seite: Es" not in planer.anfrage_vorlage(a, w, [anderes], [], anderes)


@NODE
def test_die_vorlage_darf_und_ein_halber_code_kommt_zurueck(w):
    s, = planer.schnitt_lesen(_schnitt(), w, JS)
    sprache = planer._fuer(JS, s)
    assert sprache.seite and planer.vorlage_lesen(_text(MAIN_NEU), False, sprache)
    with pytest.raises(planer.NichtInForm, match="nur Deklarationen und import"):
        planer.vorlage_lesen(_text(MAIN_NEU), False, JS)
    a = {"sprache": JS}
    assert planer.mit_tabellen(w, a, [s], [], s, _text(MAIN_NEU)) == _text(MAIN_NEU)
    for _ in range(2):
        with pytest.raises(planer.NichtInForm, match=r"nicht die ganze neue Datei src/main\.js: form steht nicht darin"):
            planer.mit_tabellen(w, a, [s], [], s, _text(NUR_DIE_AENDERUNG))
    assert planer.mit_tabellen(w, a, [s], [], s, _text(NUR_DIE_AENDERUNG)), "danach gilt der Text"


@NODE
def test_verglichen_wird_mit_dem_stand_vor_der_stufe(w):
    """Legt eine Stufe davor den Start an, zählt ihr Code, nicht der Platte."""
    (w / "src" / "main.js").unlink()
    text = _schnitt("", "neu") + _schnitt().replace("Stufe 1", "Stufe 2")
    schnitt = planer.schnitt_lesen(text, w, JS)
    with pytest.raises(planer.NichtInForm, match="form steht nicht darin"):
        planer.mit_tabellen(w, {"sprache": JS}, schnitt, [_text(MAIN)], schnitt[1], _text(NUR_DIE_AENDERUNG))


def test_die_kopie_bekommt_die_ganze_datei(w):
    assert selbstpruefung._vorlagen_einsetzen(w, [planer.Stufe(("src/main.js", MAIN_NEU, False))]) is None
    assert (w / "src" / "main.js").read_text(encoding="utf-8") == MAIN_NEU


# --- (3) ein ganzer Lauf --------------------------------------------------------------------------------------------

class _Sitzung:
    def __init__(self, url=None, **_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def modell(self, schluessel):
        return 0.0


TEST = """from jsbruecke import im_seite


def test_der_start_zeigt_die_zahl():
    seite = im_seite("src/index.html", ereignisse=[("#eingabe", "input", "3"), ("#formular", "submit")])
    assert seite.text("#antwort") == "falsch (1)"
"""


@NODE
def test_ein_ganzer_lauf_mit_dem_umbau_des_starts(w, monkeypatch):
    (w / ORT).parent.mkdir(parents=True)
    (w / ORT).write_text(f"**Plan:** Kaskade 2 {S} Zahl der Versuche\n**Typ:** Produkt\n**Auftrag:** zeigt die Zahl.\n"
                         "**Vorbild:** keins\n---\n\n## Schnittstelle\n\n- src/main.js zeigt die Zahl der Versuche.\n",
                         encoding="utf-8")
    vorgaben, anfragen = planer.vorgaben(JS, w), []
    antworten = {"schnitt": [_schnitt()], "vorlage": [_text(NUR_DIE_AENDERUNG), _text(MAIN_NEU)],
                 "fokus": [f"{Z}fokus\nnaht: main.seite: zeigt die Zahl.\n{Z}\n"] * 3}

    def auftrag(url, modell, text, max_tokens=0, denkstufe=""):
        was = next(x for x in ("runde", "vorlage", "schnitt", "fokus") if text.startswith(vorgaben[x]))
        anfragen.append((was, text))
        return SimpleNamespace(text=antworten[was].pop(0), prompt_token=1, ausgabe_token=1, denk_token=0,
                               einlesen_s=0.0, erzeugen_s=0.0)

    def abnahme_lokal(wurzel, plan, stufe, **weiter):
        quelle = wurzel / bauauftrag.lies(wurzel, plan, stufe, "js").abnahme[0].quelle
        quelle.parent.mkdir(parents=True, exist_ok=True)
        quelle.write_text(TEST, encoding="utf-8")
        return {"code": 0, "geschrieben": [str(quelle)], "uebersprungen": [], "fehler": []}

    monkeypatch.setattr(lmsteuerung, "Sitzung", _Sitzung)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.setattr(abnahmetest, "abnahme_lokal", abnahme_lokal)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    code, meldung = planer.lauf(w, ORT)
    assert code == 0, meldung
    vorlagen = [t for was, t in anfragen if was == "vorlage"]
    assert len(vorlagen) == 2 and "form steht nicht darin, wird aber benutzt" in vorlagen[1]
    plan = (w / PLAN).read_text(encoding="utf-8")
    assert "aendern: src/main.js\nabnahme:" in plan, "kein Zaun: Er hielte bau von jeder Anweisung ab"
    stufe = bauauftrag.lies(w, PLAN, 1, "js")
    assert stufe.aendern == ["src/main.js"] and not stufe.funktionen
    fehler, hinweise = aushaertung.funktion_pruefen(w, PLAN)
    assert not fehler and not hinweise, "Am Start der Seite fehlt keine Zeile funktion"
    assert (w / "src" / "main.js").read_text(encoding="utf-8") == MAIN, "Das Repo bleibt, wie es ist"
