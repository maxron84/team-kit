"""Welle S105 (Kit-BL-722): Das Kit lädt jede Seite in einem Projekt in JavaScript selbst und bedient sie.

DER ANLASS (2026-12-29, ein Durchlauf mit dem echten Modell, vom ersten Satz bis zur Abnahme)
    Ein fertiges Ratespiel zeigte nach dem Laden nur „Versuche: 0“. src/main.js übergab document.body als Wurzel, das
    Zeichnen leerte sie, und Überschrift, Feld und Knopf waren weg. Jeder Test war grün: Der zu src/main.js verglich
    dessen Text, der zu src/index.html ebenso. Harry und Marv prüften jeden Punkt „ohne Befund“. Dazu dauerte der Plan
    23 Minuten: Die Seite kam im Schnitt zuletzt, also bauten die Tests ihre Elemente nach und rechneten den Weg zu jedem
    im Kopf aus, 20 000 bis 36 000 Token lang.

GEPRÜFT
    (1) Die Griffe der Brücke: Selektoren am Ergebnis, die Seite des Projekts als Anfang für im_dom, wer auf ein Ereignis
        hört, wo ein Fehler entstand.
    (2) Die Seitenprobe: Eine gute Seite ist kein Fund; jeder eingebaute Fehler ist genau einer, mit einem Test, der mit
        ihm rot und ohne ihn grün ist. Was nur ein echter Browser kann, ist keiner.
    (3) Harry, der Frank-Fix, das Verb und der Plan melden, was sie findet, und richten es an der richtigen Stelle.
    (4) Im Schnitt kommt die Seite vor den Code, der sie braucht, und der Test zum Start lädt sie.
"""
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

import abnahmetest
import absturzprobe
import bauauftrag
import lmrest
import planer
import seitenprobe
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
from test_bl626_bl633_s90_das_kit_probiert_selbst_aus import _commit, _git, _schreibe

NODE = s77.NODE
WERKBANK = Path(seitenprobe.__file__).resolve().parent
SEITE = """<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Einkauf</title>
<link rel="stylesheet" href="stil/style.css"><link rel="icon" href="favicon.ico"></head>
<body>
  <main id="alles">
    <h1>Einkauf</h1>
    <form id="neu"><label for="ware">Ware</label><input id="ware" name="ware" maxlength="80">
      <label>Menge <input id="menge" type="number" min="1" max="99" value="1"></label>
      <select id="laden"><option value="">bitte wählen</option><option value="b">Bäcker</option></select>
      <button type="submit">Eintragen</button></form>
    <p id="stand">Noch <span id="zahl">0</span> Sachen</p>
    <ul id="liste"></ul>
    <button id="leeren" type="button">Alles löschen</button>
    <button id="hilfe" type="button">Hilfe</button>
    <dialog id="fenster"><p>So geht es.</p><form method="dialog"><button>Schließen</button></form></dialog>
    <a href="impressum.html">Impressum</a> <a href="https://example.org/">Fremd</a>
  </main>
  <script type="module" src="main.js"></script>
</body></html>
"""
IMPRESSUM = '<!doctype html><html lang="de"><head><title>Impressum</title></head><body><h1>Impressum</h1></body></html>\n'
STIL = "/* .liste { display: none; } */\n.weg { display: none; }\n@media (max-width: 9em) { h1 { display: none; } }\n"
MAIN = 'import { starte } from "./oberflaeche/liste.js";\n\nstarte(document, window.localStorage);\n'
LOGIK = """export function lade(speicher) {
  return JSON.parse(speicher.getItem("liste") ?? "[]");
}

export function dazu(liste, ware, menge) {
  if (!ware) throw new RangeError("Bitte eine Ware eingeben.");
  return [...liste, { ware, menge }];
}
"""
LISTE = """import { dazu, lade } from "../logik/liste.js";

export function starte(dok, speicher, liste = lade(speicher)) {
  const ul = dok.getElementById("liste");
  const zahl = dok.getElementById("zahl");
  const zeige = () => {
    speicher.setItem("liste", JSON.stringify(liste));
    zahl.textContent = String(liste.length);
    ul.replaceChildren(...liste.map((e, i) => {
      const li = dok.createElement("li");
      const weg = dok.createElement("button");
      weg.type = "button";
      weg.dataset.i = String(i);
      weg.textContent = "Löschen";
      li.append(`${e.menge} × ${e.ware} `, weg);
      return li;
    }));
  };
  dok.getElementById("neu").addEventListener("submit", (ereignis) => {
    ereignis.preventDefault();
    try {
      liste = dazu(liste, dok.getElementById("ware").value.trim(), Number(dok.getElementById("menge").value));
    } catch (fehler) {
      zahl.textContent = fehler.message;
      return;
    }
    zeige();
  });
  ul.addEventListener("click", (ereignis) => {
    const knopf = ereignis.target.closest("button");
    if (!knopf) return;
    liste = liste.filter((_, i) => i !== Number(knopf.dataset.i));
    zeige();
  });
  dok.getElementById("leeren").addEventListener("click", () => { liste = []; zeige(); });
  dok.getElementById("hilfe").addEventListener("click", () => dok.getElementById("fenster").showModal());
  zeige();
  return liste;
}
"""
GUT = {"package.json": '{"type": "module"}\n', "src/index.html": SEITE, "src/impressum.html": IMPRESSUM,
       "src/stil/style.css": STIL, "src/main.js": MAIN, "src/logik/liste.js": LOGIK, "src/oberflaeche/liste.js": LISTE,
       "werkbank.toml": '[techstack]\nstack = "js"\n'}
HILFE = '  dok.getElementById("hilfe").addEventListener("click", () => dok.getElementById("fenster").showModal());\n'


@pytest.fixture(autouse=True)
def _nur_src(monkeypatch):
    monkeypatch.delenv("TEAM_PRODUKTIVCODE", raising=False)


def _projekt(wurzel, *kaputt):
    """Das gute Projekt mit (Datei, alt, neu) darin geändert."""
    dateien = dict(GUT)
    for datei, alt, neu in kaputt:
        assert alt in dateien[datei], (datei, alt)
        dateien[datei] = dateien[datei].replace(alt, neu)
    for name, text in dateien.items():
        _schreibe(wurzel, name, text)
    (wurzel / "tests").mkdir(exist_ok=True)
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        shutil.copy(WERKBANK / "js" / name, wurzel / "tests" / name)
    return wurzel


# --- (1) die Griffe der Brücke ---------------------------------------------------------------------------------------

@pytest.fixture
def b(tmp_path):
    return s77._bruecke(_projekt(tmp_path))


@NODE
def test_was_dasteht_sagt_ein_selektor(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("#ware", "input", "Brot"), ("#neu", "submit")])
    assert lauf.text("#stand") == "Noch 1 Sachen", "samt dem Text der Kinder, mit den Leerzeichen dazwischen"
    assert lauf.text("#liste li") == "1 × Brot Löschen" and lauf.finde("#ware")["wert"] == "Brot"
    assert [k["daten"] for k in lauf.alle("#liste button")] == [{"i": "0"}]
    assert "$text" not in str(lauf.dom), "ein Vergleich mit dem Baum bleibt, wie er war"
    with pytest.raises(AssertionError, match=r"kein Element zu #weg auf der Seite; dort steht: body, main#alles, h1, "):
        lauf.text("#weg")
    assert lauf.titel == "Einkauf" and lauf.sichtbar("#neu, #weg") and not lauf.sichtbar("#weg")
    assert lauf.laedt == ["stil/style.css", "main.js"] == b.im_seite("src/index.html", module=False).laedt


@NODE
@pytest.mark.parametrize("wahl, zahl", [
    ("body", 1), ("main > h1", 1), ("body > h1", 0), ("body h1", 1), ("h1, form", 3), ("option:first-child", 1),
    ("option:last-child", 1), ("option:nth-child(2)", 1), ("main > :nth-child(odd)", 5), ("button:not([type])", 1),
    ("[for=ware]", 1), ('option[value="b"]', 1), ("a[href^='https']", 1), ("a[href$=html]", 1), ("a[href*=press]", 1),
    ("h1 + form", 1), ("h1 ~ ul", 1), ("h1 + ul", 0), ("input:enabled", 2), ("button:disabled", 0), ("ul:empty", 1),
    ("label input[type=number]", 1), ("main#alles > form#neu button", 1), ("MAIN", 0)])
def test_selektoren_wie_im_browser(b, wahl, zahl):
    lauf = b.im_seite("src/index.html", module=False)
    assert len(lauf.alle(wahl)) == zahl, [k["tag"] for k in lauf.alle(wahl)]


@NODE
def test_ein_selektor_den_sie_nicht_kennt_sagt_es(b):
    lauf = b.im_seite("src/index.html", module=False)
    for wahl in ("", "li:hover", "li >", "#a#", "[x", "a, "):
        with pytest.raises(b.BrueckenFehler, match="Selektor nicht verstanden"):
            lauf.alle(wahl)


@NODE
def test_im_dom_beginnt_auf_der_seite(b):
    """Der Test baut die Elemente nicht nach: Passen Seite und Code nicht zusammen, ist er rot."""
    b.WURZEL.joinpath("src/x.js").write_text(
        'import { starte } from "./oberflaeche/liste.js";\n\nexport function los(dok, liste, ul) {\n'
        "  starte(dok, window.localStorage, liste);\n  return ul.id;\n}\n", encoding="utf-8")
    lauf = b.im_dom("src/x.js", "los", b.DOKUMENT, [{"ware": "Brot", "menge": 2}], b.selektor("#liste"),
                    seite="src/index.html")
    assert lauf.wert == "liste" and lauf.text("#liste li") == "2 × Brot Löschen" and lauf.text("h1") == "Einkauf"
    lauf = b.im_dom("src/x.js", "los", b.DOKUMENT, [{"ware": "Brot", "menge": 2}], b.selektor("#liste"),
                    seite="src/index.html", ereignisse=[("#liste button", "click")])
    assert lauf.alle("#liste li") == [] and lauf.text("#zahl") == "0"
    with pytest.raises(b.JsFehler, match="ReferenceError: kein Element zu #gibtsnicht"):
        b.im_dom("src/x.js", "los", b.DOKUMENT, [], b.selektor("#gibtsnicht"), seite="src/index.html")


@NODE
def test_wer_hoert_und_wo_ein_fehler_entstand(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("#hilfe", "click"), ("h1", "click"), ("#ware", "input", "x")])
    assert lauf.zuhoerer == [1, 0, 0], "auf die Überschrift hört niemand"
    b.WURZEL.joinpath("src/x.js").write_text(
        'import { dazu } from "./logik/liste.js";\n\nexport function los() {\n  return dazu([], "", 1);\n}\n', encoding="utf-8")
    with pytest.raises(b.JsFehler) as fehler:
        b.rufe("src/x.js", "los")
    assert fehler.value.stellen == ["src/logik/liste.js:6", "src/x.js:4"] and str(fehler.value) == (
        "RangeError: Bitte eine Ware eingeben.")


# --- (2) die Seitenprobe ---------------------------------------------------------------------------------------------

@NODE
def test_an_einer_guten_seite_findet_sie_nichts(tmp_path):
    pannen, satz = seitenprobe.probe(_projekt(tmp_path))
    assert pannen == [], [seitenprobe.fund(p) for p in pannen]
    assert satz.startswith("Seitenprobe: 2 Seiten, ") and satz.endswith("kein Fehler"), satz


def _funktion(alt, neu):
    return ("src/oberflaeche/liste.js", alt, neu)


GANZ = [("src/main.js", "starte(document, window.localStorage)", "starte(document, window.localStorage, undefined)"),
        _funktion('const ul = dok.getElementById("liste");', "const ul = dok.body;")]
KAPUTT = {
    "weg": (GANZ, "index.html: Beim Laden verschwinden die Überschrift „Einkauf“, das Formular und 6 weitere Teile der Seite",
            ["src/index.html", "src/oberflaeche/liste.js"]),
    "weg-innen": ([("src/index.html", "<ul id=\"liste\"></ul>", ""), ("src/index.html", '<form id="neu">',
                                                                    '<form id="neu"><p id="liste"><input id="mehr"></p>')],
                  "index.html: Beim Laden verschwindet das Feld „mehr“", ["src/index.html", "src/oberflaeche/liste.js"]),
    "neu": ([_funktion("    ereignis.preventDefault();\n", "")],
            "index.html: Der Browser lädt die Seite neu, und alles ist weg: „Ware“, „Menge“ und „laden“ ausfüllen und "
            "„Eintragen“ drücken", ["src/oberflaeche/liste.js", "src/main.js", "src/index.html"]),
    "tot": ([_funktion(HILFE, "")], "index.html: Der Knopf „Hilfe“ tut nichts",
            ["src/oberflaeche/liste.js", "src/main.js", "src/index.html"]),
    "sichtbar": ([("src/stil/style.css", ".weg {", "#neu { display: flex; }\n.weg {"),
                  _funktion("liste = []; zeige();", 'liste = []; zeige(); dok.getElementById("neu").hidden = true;')],
                 "index.html: Das Formular bleibt zu sehen, obwohl das Programm es versteckt", ["src/stil/style.css"]),
    "bedienen": ([_funktion("liste = liste.filter((_, i) => i !== Number(knopf.dataset.i));", "liste.alle.pop();")],
                 "index.html: Die Seite stürzt ab: „Löschen“ drücken", ["src/oberflaeche/liste.js"]),
    "eingabe": ([_funktion("    } catch (fehler) {\n      zahl.textContent = fehler.message;\n      return;\n    }\n",
                           "    } finally {\n      zahl.textContent = \"\";\n    }\n")],
                "index.html: Die Seite stürzt ab, wenn im Feld „Ware“ nichts steht",
                ["src/oberflaeche/liste.js", "src/logik/liste.js"]),
    "laden": ([_funktion("JSON.stringify(liste)", "String(liste)")],
              "index.html: Mit dem, was sie gespeichert hat, stürzt die Seite beim Laden ab",
              ["src/logik/liste.js", "src/oberflaeche/liste.js", "src/main.js"]),
    "fehlt": ([("src/index.html", "stil/style.css", "style.css")],
              "index.html: Die Seite lädt style.css, und das gibt es nicht", ["src/index.html"]),
    "start": ([("src/index.html", 'id="zahl"', 'id="anzahl"')], "index.html: Die Seite stürzt beim Laden ab",
              ["src/oberflaeche/liste.js", "src/main.js"]),
    "haengt": ([_funktion("liste = []; zeige();", "while (liste) liste = [];")],
               "index.html: Die Seite hängt: „Alles löschen“ drücken",
               ["src/oberflaeche/liste.js", "src/main.js", "src/index.html"]),
}

GERICHTET = {"sichtbar": [("src/stil/style.css", ".weg {", "[hidden] { display: none !important; }\n.weg {")],
             "weg-innen": [("src/index.html", '<form id="neu">', '<form id="neu"><input id="mehr">')]}


@NODE
@pytest.mark.parametrize("art", KAPUTT)
def test_jeder_fehler_ist_ein_fund_mit_rotem_test(tmp_path, monkeypatch, art):
    kaputt, titel, dateien = KAPUTT[art]
    if art == "haengt":
        monkeypatch.setattr(seitenprobe._bruecke(tmp_path), "FRIST_S", 1)
    schlecht = _projekt(tmp_path / "schlecht", *kaputt)
    pannen, _ = seitenprobe.probe(schlecht)
    assert [(p.art, seitenprobe.titel(p)) for p in pannen] == [(art.split("-")[0], titel)]
    p, = pannen
    assert p.dateien == dateien
    f = seitenprobe.fund(p)
    assert f["Schweregrad"] == seitenprobe.ARTEN[p.art] and f["titel"] == titel and f["Reproschritte"][0].endswith(
        "src/index.html im Browser öffnen")
    assert f["Erwartung"][0].startswith('Zusicherung "') and f["Realität"][0]
    test = seitenprobe.reproducer(p, "HM-7")
    assert test.startswith('"""Reproducer zu HM-7, geschrieben von der Seitenprobe des Kits (Kit-BL-722): ')
    assert max(map(len, test.splitlines())) <= 120, test
    gut = _projekt(tmp_path / "gut", *GERICHTET.get(art, []))
    for ort, code in ((schlecht, 1), (gut, 0)):
        _schreibe(ort, "tests/test_hm7.py", test)
        if art == "haengt":
            pfad = ort / "tests" / "jsbruecke.py"
            pfad.write_text(pfad.read_text(encoding="utf-8").replace("FRIST_S = 60", "FRIST_S = 1"), encoding="utf-8")
        lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=ort,
                              capture_output=True, text=True, check=False)
        assert lauf.returncode == code, (ort.name, lauf.stdout)


@NODE
def test_wo_ein_fehler_herkommt_und_wer_ihn_faengt(tmp_path):
    """Wirft die Logik mit Absicht, richtet es, wer sie am DOM ruft; der Fund sagt, wie."""
    p, = seitenprobe.probe(_projekt(tmp_path, *KAPUTT["eingabe"][0]))[0]
    f = seitenprobe.fund(p)
    assert p.selbst and "schreibt er die Meldung in die Seite" in f["Erwartung"][-1]
    assert f["Realität"][0].startswith("RangeError: Bitte eine Ware eingeben (src/logik/liste.js:6). Der Mensch sieht keine")
    assert f["Realität"][1:] == ["Ebenso: in „Ware“ nur Leerzeichen."]
    assert f["Reproschritte"][-1].endswith("„Eintragen“ drücken, in „Ware“ steht dabei nichts")


@NODE
@pytest.mark.parametrize("zeile, satz", [
    ("new AudioContext().createOscillator().start();", "braucht AudioContext, das hat nur ein echter Browser"),
    ('dok.createElement("canvas").getContext("2d").fillRect(0, 0, 9, 9);', "braucht canvas, das hat nur ein echter Browser"),
    ('dok.getElementById("liste").innerHTML = "<b>x</b>";', "braucht innerHTML, das hat nur ein echter Browser"),
    ('dok.getElementById("liste").getBBox();', "braucht getBBox, das hat nur ein echter Browser")])
def test_was_nur_ein_browser_kann_ist_kein_fund(tmp_path, zeile, satz):
    ort = _projekt(tmp_path, _funktion(HILFE, f'  dok.getElementById("hilfe").addEventListener("click", () => {{ {zeile} }});\n'))
    pannen, text = seitenprobe.probe(ort)
    assert pannen == [] and f"nicht ganz geprüft: src/index.html {satz}" in text, text


def test_ohne_seite_und_ohne_node_sagt_sie_nichts_oder_warum(tmp_path, monkeypatch):
    _schreibe(tmp_path, "src/logik/x.js", "export const X = 1;\n")
    assert seitenprobe.probe(tmp_path) == ([], "")
    _projekt(tmp_path)
    monkeypatch.setattr(seitenprobe.shutil, "which", lambda name: None)
    assert seitenprobe.probe(tmp_path) == ([], "Seitenprobe: nicht gelaufen, node fehlt")


# --- (3) wer meldet und richtet --------------------------------------------------------------------------------------

@NODE
def test_harry_traegt_den_fund_ein_und_nach_dem_fix_ist_ruhe(git_repo, capsys):
    _projekt(git_repo, *GANZ)
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _commit(git_repo, "kaskade 1")
    assert absturzprobe.harry(git_repo, "plans/team-kaskade-1-x.md") == 1
    aus = capsys.readouterr().out
    assert "Seitenprobe: 2 Seiten, " in aus and "1 Fehler (Kit-BL-722)" in aus and f"Fund HM-1: {KAPUTT['weg'][1]}" in aus, aus
    test = (git_repo / "plans/frank/hm-1/stufe-1/tests").glob("test_hm1_*.py")
    assert "lauf.alle(wahl)" in next(test).read_text(encoding="utf-8")
    assert absturzprobe.harry(git_repo, "plans/team-kaskade-1-x.md") == 0
    assert "1 davon steht schon im Beutebuch (Kit-BL-722)" in capsys.readouterr().out
    gerufen = []

    def beheben(wurzel, hm):
        gerufen.append(hm)
        _projekt(wurzel)
        _commit(wurzel, "fix")
        return 0, "", "erledigt (x)"
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _git(git_repo, "rm", "-rq", "--cached", "plans/frank")
    shutil.rmtree(git_repo / "plans/frank")
    _commit(git_repo, "neu")
    assert absturzprobe.nach_fix(git_repo, beheben) == (["HM-1"], True) and gerufen == ["HM-1"]
    assert "Nach dem Fix bedient das Kit jede Seite: Seitenprobe: " in capsys.readouterr().out


@NODE
def test_das_verb_nennt_jeden_fehler(tmp_path, capsys):
    assert absturzprobe.main(_projekt(tmp_path, *KAPUTT["tot"][0])) == 6
    aus = capsys.readouterr().out
    assert "- index.html: Der Knopf „Hilfe“ tut nichts (hoch). Der Knopf „Hilfe“ (#hilfe) ist zu sehen" in aus
    assert "  Nachstellen: src/index.html im Browser öffnen → „Hilfe“ drücken\n" in aus
    assert absturzprobe.main(_projekt(tmp_path)) == 0
    shutil.rmtree(tmp_path / "src")
    assert absturzprobe.main(tmp_path) == 3 and "noch keine Seite unter src/" in capsys.readouterr().err


def _panne(art="weg", dateien=("src/index.html", "src/main.js"), **weiter):
    return seitenprobe.Panne(art, "src/index.html", was=["das Formular"], dateien=list(dateien), **weiter)


def test_welche_stufe_den_fund_bekommt():
    wo = {"src/logik/x.js": 0, "src/index.html": 1, "src/main.js": 2}
    assert planer._stellen(_panne(), wo, ["", "", ""]) == [1, 2], "Seite und Start richten es zusammen"
    assert planer._stellen(_panne("eingabe", ("src/main.js", "src/logik/x.js")), wo, ["", "", ""]) == [2]
    assert planer._stellen(_panne("tot", ("src/alt.js",)), wo, ["", "", ""]) == [None]


def test_im_plan_schreibt_das_modell_beide_stufen_neu(tmp_path, monkeypatch, capsys):
    """An den Vorlagen gefunden, geht der Fund an Seite und Start; bleibt nichts, sagt es die Annahme."""
    schnitt = [{"nr": 1, "titel": "Seite", "datei": "src/index.html", "neu": True, "funktionen": [], "inhalt": "x"},
               {"nr": 2, "titel": "Start", "datei": "src/main.js", "neu": True, "funktionen": [], "inhalt": "x"}]
    texte, folge = ["alte Seite", "alter Start"], [([_panne(meldung="Versuche: 0")], "Seitenprobe: 1 Seite, 1 Fehler"),
                                                  ([], "Seitenprobe: 1 Seite, kein Fehler")]
    monkeypatch.setattr(seitenprobe, "probe", lambda *_, **__: folge.pop(0))
    monkeypatch.setattr(planer, "_stufen", lambda schnitt, texte: [])
    monkeypatch.setattr(planer, "anfrage_vorlage", lambda *_: "Anfrage")
    monkeypatch.setattr(planer, "_richten", lambda a, wurzel, notizen, text, *_: text)
    anfragen = []

    def fragen(url, meldung, lesen, notizen, quelle, **_):
        anfragen.append((quelle, meldung))
        return f"neu {quelle.rpartition('#')[2]}", None
    monkeypatch.setattr(planer, "fragen", fragen)
    a = {"sprache": planer.sprache_js() if hasattr(planer, "sprache_js") else SimpleNamespace(name="js"), "plan": "p.md",
         "rumpf": ""}
    monkeypatch.setattr(planer, "_leser", lambda *_: lambda t, i, s: t)
    planer.app_vorab(tmp_path, a, "http://x", tmp_path, schnitt, texte)
    assert [q for q, _ in anfragen] == ["p.md#app-1", "p.md#app-2"] and texte == ["neu app-1", "neu app-2"]
    assert all('<div id="inhalt"></div>' in m and "bedient wie ein Mensch" in m for _, m in anfragen)
    assert a["app_vorab"] == (["index.html: Beim Laden verschwindet das Formular"], [])
    satz = planer.app_annahme(*a["app_vorab"], "js")
    assert satz.startswith("- Bevor etwas gebaut war, hat das Kit die Seite aus diesem Plan schon geladen und bedient. "
                           "Behoben ist: index.html: Beim Laden verschwindet das Formular.") and "(Kit-BL-722)" in satz
    assert "Seitenprobe: 1 Seite, kein Fehler (Kit-BL-722)" in capsys.readouterr().err


# --- (4) die Seite kommt vor dem Code, der sie braucht -----------------------------------------------------------------

def _stufe(nr, datei, inhalt="x", neu=True):
    return {"nr": nr, "titel": datei, "datei": datei, "neu": neu, "funktionen": [], "inhalt": inhalt}


def test_die_seite_kommt_vor_den_code_am_dom():
    schnitt = planer._seite_zuerst([
        _stufe(1, "src/logik/regeln.js"), _stufe(2, "src/oberflaeche/ansicht.js"), _stufe(3, "src/main.js"),
        _stufe(4, "src/index.html", "Das Gerüst, das Stufe 3 startet; Stufe 1 bleibt."), _stufe(5, "src/stil/style.css")])
    assert [(s["nr"], s["datei"]) for s in schnitt] == [
        (1, "src/logik/regeln.js"), (2, "src/index.html"), (3, "src/oberflaeche/ansicht.js"), (4, "src/main.js"),
        (5, "src/stil/style.css")]
    assert schnitt[1]["inhalt"] == "Das Gerüst, das Stufe 4 startet; Stufe 1 bleibt."
    bestand = [_stufe(1, "src/main.js", neu=False), _stufe(2, "src/index.html", neu=False)]
    assert [s["datei"] for s in planer._seite_zuerst(bestand)] == ["src/main.js", "src/index.html"], (
        "an einer Seite, die es gibt, weiß der Plan selbst, was zuerst kommt")


def test_schnitt_und_vorlage_sagen_es():
    assert "ein Attribut ohne Wert wie hidden steht mit leerem Text unter attribute" in planer.RUNDE_JS
    assert "Erst Logik und Daten, dann die Seite, dann die Module am DOM, danach src/main.js" in planer.SCHNITT_JS
    assert "nie document.body und nie eins, in dem schon etwas steht" in planer.VORLAGE_JS
    assert "starte(dok, zustand = anfang()), und src/main.js ruft starte(document)" in planer.VORLAGE_JS


def _js(tmp_path):
    _schreibe(tmp_path, "werkbank.toml", '[techstack]\nstack = "js"\n')
    return tmp_path


def test_der_testschreiber_bekommt_die_seite_auch_ohne_ihren_start(tmp_path):
    w = _js(tmp_path)
    _schreibe(w, "src/index.html", SEITE)
    auftrag = SimpleNamespace(aendern=[], neu=["src/oberflaeche/liste.js"], aufgabe="")
    assert abnahmetest.gelesene_js(w, auftrag) == ["src/index.html"]
    auftrag.neu = ["src/logik/liste.js"]
    assert abnahmetest.gelesene_js(w, auftrag) == []


NUR_TEXT = 'def test_start():\n    assert "starte(" in open("src/main.js", encoding="utf-8").read()  # im_seite(\n'
LAEDT = ('from jsbruecke import im_seite\n\n\ndef test_start():\n    assert im_seite("src/index.html").text("h1") == "Einkauf"\n')


@pytest.mark.parametrize("neu, stand, start", [
    (["src/main.js"], {}, ("src/main.js", "src/index.html")), (["src/logik/liste.js"], {}, None),
    (["src/index.html"], {}, None), (["src/zwei.js"], {"src/zwei.html": '<script type="module" src="zwei.js"></script>'},
                                     ("src/zwei.js", "src/zwei.html"))])
def test_wann_ein_test_die_seite_laden_muss(tmp_path, neu, stand, start):
    w = _js(tmp_path)
    _schreibe(w, "src/index.html", SEITE)
    assert abnahmetest.start_ohne_seite(w, SimpleNamespace(aendern=[], neu=neu), stand) == start
    assert abnahmetest.seite_fehler(LAEDT, start) == []
    assert bool(abnahmetest.seite_fehler(NUR_TEXT, start)) is (start is not None)


def test_ein_test_der_den_start_nur_als_text_liest_kommt_zurueck(tmp_path, monkeypatch):
    antworten, meldungen = [f"```python\n{NUR_TEXT}```\n", f"```python\n{LAEDT}```\n"], []

    def auftrag(url, modell, text, **_):
        meldungen.append(text)
        return SimpleNamespace(text=antworten.pop(0), prompt_token=1, ausgabe_token=1, denk_token=0, einlesen_s=0.0,
                               erzeugen_s=0.0, modell=modell)
    monkeypatch.setattr(lmrest, "auftrag", auftrag)
    monkeypatch.delenv("WERKBANK_OPENROUTER", raising=False)
    erg = abnahmetest.test_schreiben("http://x", planer.MODELL, "Schreib den Test.", start=("src/main.js", "src/index.html"))
    assert erg["text"] == LAEDT and erg["gruende"][0].startswith("Form: kein Test lädt die Seite, und src/main.js tut nur dort")
    assert 'Prüf mit im_seite("src/index.html") und lauf.text(…)' in meldungen[1]


def test_die_karten_zeigen_es():
    def karte(name):
        text = (WERKBANK / "wissen" / "js" / f"{name}.md").read_text(encoding="utf-8")
        assert bauauftrag.schaetze(text) <= 1500, name
        return " ".join(text.split())
    assert 'seite="src/index.html"' in karte("tests") and "`src/main.js` als Text vergleichen: grün, auch wenn" in karte("tests")
    assert "Geleert und neu gezeichnet wird nur ein eigenes, leeres Element der Seite" in karte("geruest")
    assert "[hidden] { display: none !important; }" in karte("css") and "steht nicht noch einmal in der Seite" in karte("seite")
