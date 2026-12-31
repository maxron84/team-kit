"""Welle S124 (Kit-BL-786, Kit-BL-787): In der Brücke rollt die Seite, und der Architekt weiß, was im_seite lädt.

DER ANLASS (2026-12-31)
    An einer Kopie von `Feld Q` sollte das Modell einen Knopf bauen, der erst da ist, wenn man nach unten gerollt hat, und
    der wieder nach oben führt. Sein Code war beim ersten Mal richtig. Aber scrollY stand in der Brücke fest auf 0, und
    scrollTo tat nichts: Kein Test konnte grün werden. Der Testschreiber dachte in vier Anläufen je 5 000 bis 11 000 Token
    lang nach und schrieb jedes Mal ("window", "scroll", 100). Nach 14 Minuten hielt der Plan an.
    Dreimal urteilte der Architekt dabei falsch: im_seite lade die Seite „ohne ihre Module“. Das sagte ihm sein Text über
    die Brücke, denn er nannte nur im_dom.

GEPRÜFT
    (1) Der Test rollt die Seite, der Code hört es und liest, wo sie steht; was der Code rollt, sagt lauf.gerollt.
    (2) Der Knopf aus dem Feld, so wie ihn das Modell schrieb, und seine Tests, so wie es sie schrieb.
    (3) Eine Seite, die sich im Zuhörer selbst weiterrollt, hält den Test nicht auf.
    (4) Ohne Rollen bleibt alles, wie es war; ein Ereignis scroll ohne Zahl bewegt nichts.
    (5) Der Rundgang des Kits rollt die Seite, wenn ihr Code darauf hört.
    (6) Testschreiber, Architekt und Wissen kennen den Griff, und der Architekt weiß, dass im_seite die Module lädt.
"""
import subprocess
import sys
from pathlib import Path

import pytest

import abnahmetest
import planer
import seitenprobe
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
from test_bl722_s105_das_kit_bedient_die_seite import _projekt, _schreibe

WERKBANK = Path(abnahmetest.__file__).resolve().parent

SEITE = """<!doctype html>
<html lang="de">
<head><meta charset="utf-8"><title>Backstube Korn</title><link rel="stylesheet" href="stil/style.css"></head>
<body>
  <header><a id="marke" href="#">Korn</a> <a id="hoch" href="#top">Hoch</a> <a id="zu-brote" href="#brote">Brote</a></header>
  <main><h1>Backstube Korn</h1><section id="brote"><h2>Brote</h2><p>Roggen</p></section></main>
  <ul id="liste"><li>Eins</li></ul>
  <button id="nach-oben" type="button" hidden>Nach oben</button>
  <p id="stand"></p>
  <script type="module" src="main.js"></script>
</body>
</html>
"""
# So schrieb ihn das Modell im Feld
MAIN = """export function nachObenVerdrahte(knopf) {
  window.addEventListener("scroll", () => {
    if (window.scrollY > 0) {
      knopf.removeAttribute("hidden");
    } else {
      knopf.setAttribute("hidden", "");
    }
  });
  knopf.addEventListener("click", () => {
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
}

nachObenVerdrahte(document.getElementById("nach-oben"));
"""
ROLLEN = """const stand = document.querySelector("#stand");
const sage = (wer) => { stand.textContent += `${wer} ${window.scrollY} `; };
export function hoere() {
  document.addEventListener("scroll", () => sage("Dokument"));
  window.onscroll = () => sage("Fenster");
}
export function beiKlick(name) {
  hoere();
  document.querySelector("h1").addEventListener("click", () => {
    const html = document.documentElement;
    ({
      zahlen: () => scrollTo(0, 250),
      weiter: () => { window.scrollTo(0, 100); window.scrollBy(0, 50); window.scrollBy({ top: 25, behavior: "smooth" }); },
      zurueck: () => window.scrollBy(0, -9000),
      eigenschaft: () => { html.scrollTop = 80; },
      element: () => document.scrollingElement.scroll({ top: 70 }),
      nirgends: () => window.scrollTo(0, 0),
      anfang: () => document.body.scrollIntoView({ behavior: "smooth" }),
      zumAbschnitt: () => document.querySelector("#brote").scrollIntoView(),
      hash: () => { location.hash = ""; },
      spaeter: () => setTimeout(() => scrollTo({ top: 33 }), 500),
    })[name]();
  });
}
export function immerWeiter() { window.addEventListener("scroll", () => window.scrollBy(0, 1)); }
export function liste() {
  const l = document.querySelector("#liste");
  l.addEventListener("scroll", () => { stand.textContent = `Liste ${l.scrollTop} Seite ${pageYOffset}`; });
  window.addEventListener("scroll", () => { stand.textContent += " und das Fenster"; });
}
export function wo() { return [scrollX, scrollY, pageXOffset, pageYOffset, document.documentElement.scrollTop]; }
export function krach() { window.addEventListener("scroll", () => { document.querySelector("#weg").hidden = true; }); }
"""


@pytest.fixture
def b(tmp_path):
    return s77._bruecke(_ort(tmp_path))


def _ort(tmp_path, main=MAIN):
    ort = _projekt(tmp_path)
    for name, text in {"src/index.html": SEITE, "src/main.js": main, "src/logik/rollen.js": ROLLEN,
                       "src/stil/style.css": "[hidden] { display: none !important; }\n"}.items():
        _schreibe(ort, name, text)
    return ort


# --- (1) und (2): der Knopf aus dem Feld ---

@s77.NODE
def test_der_knopf_kommt_beim_rollen_und_fuehrt_nach_oben(b):
    assert not b.im_seite("src/index.html").sichtbar("#nach-oben")
    unten = b.im_seite("src/index.html", ereignisse=[b.rolle(400)])
    assert unten.sichtbar("#nach-oben") and unten.gerollt == 400 and unten.zuhoerer == [1]
    assert not b.im_seite("src/index.html", ereignisse=[b.rolle(400), b.rolle(0)]).sichtbar("#nach-oben")
    oben = b.im_seite("src/index.html", ereignisse=[b.rolle(400), ("#nach-oben", "click")])
    assert oben.gerollt == 0 and not oben.sichtbar("#nach-oben"), "auch der Weg zurück meldet sich beim Code"


@s77.NODE
@pytest.mark.parametrize("ereignis", [
    ("window", "scroll", 100), ("document", "scroll", 100), ("html", "scroll", 100), ("body", "scroll", 100),
    ("window", "scroll", "100"), ("window", "scroll", {"y": 100}), ("window", "scroll", {"top": 100}),
    ("window", "scroll", {"scrollY": 100})])
def test_so_schrieb_es_das_modell_und_so_geht_es(b, ereignis):
    lauf = b.im_seite("src/index.html", ereignisse=[ereignis])
    assert lauf.sichtbar("#nach-oben") and lauf.gerollt == 100


@s77.NODE
@pytest.mark.parametrize("name, wo, sagt", [
    ("zahlen", 250, "Dokument 250 Fenster 250"), ("weiter", 175, "Dokument 175 Fenster 175"),
    ("zurueck", 0, "Dokument 0 Fenster 0"), ("eigenschaft", 80, "Dokument 80 Fenster 80"),
    ("element", 70, "Dokument 70 Fenster 70"), ("nirgends", 0, "Dokument 0 Fenster 0"),
    ("anfang", 0, "Dokument 0 Fenster 0"), ("zumAbschnitt", 40, ""), ("hash", 0, "Dokument 0 Fenster 0"),
    ("spaeter", 40, "")])
def test_was_der_code_rollt(b, name, wo, sagt):
    """Von 40 aus: Der Browser meldet einen Handgriff einmal, am Ende, und eine Stelle, an der sie schon steht, nie. Wo
    ein Abschnitt liegt, weiß die Brücke nicht; dorthin bewegt sich nichts."""
    lauf = b.im_dom("src/logik/rollen.js", "beiKlick", name, seite="src/index.html", ereignisse=[b.rolle(40), ("h1", "click")])
    assert (lauf.gerollt, lauf.text("#stand")) == (wo, f"Dokument 40 Fenster 40 {sagt}".strip())


@s77.NODE
def test_was_spaeter_rollt_kommt_mit_der_uhr(b):
    lauf = b.im_dom("src/logik/rollen.js", "beiKlick", "spaeter", seite="src/index.html",
                    ereignisse=[("h1", "click"), b.warte(500)])
    assert (lauf.gerollt, lauf.text("#stand")) == (33, "Dokument 33 Fenster 33")


@s77.NODE
@pytest.mark.parametrize("wahl, wo", [("#marke", 0), ("#hoch", 0), ("#zu-brote", 300)])
def test_ein_link_ohne_ziel_springt_nach_oben(b, wahl, wo):
    """Wie im Browser: # und #top sind der Anfang der Seite. Wo #brote liegt, weiß die Brücke nicht."""
    assert b.im_seite("src/index.html", ereignisse=[b.rolle(300), (wahl, "click")]).gerollt == wo


@s77.NODE
def test_ein_element_mit_eigenem_balken(b):
    lauf = b.im_dom("src/logik/rollen.js", "liste", seite="src/index.html", ereignisse=[b.rolle(60, "#liste")])
    assert lauf.text("#stand") == "Liste 60 Seite 0" and lauf.gerollt == 0, "die Seite selbst rollt dabei nicht"


@s77.NODE
def test_ein_fehler_beim_rollen_ist_einer_des_codes(b):
    with pytest.raises(b.JsFehler, match="TypeError") as fehler:
        b.im_dom("src/logik/rollen.js", "krach", seite="src/index.html", ereignisse=[b.rolle(10)])
    assert fehler.value.stellen[0].startswith("src/logik/rollen.js:")


# --- (3) und (4): was nicht hängt, und was bleibt ---

@s77.NODE
def test_eine_seite_die_sich_selbst_rollt_haelt_nichts_auf(b):
    lauf = b.im_dom("src/logik/rollen.js", "immerWeiter", seite="src/index.html", ereignisse=[b.rolle(10)])
    assert 10 < lauf.gerollt < 1000


@s77.NODE
def test_ohne_rollen_bleibt_alles_wie_es_war(b):
    assert b.im_dom("src/logik/rollen.js", "wo").wert == [0, 0, 0, 0, 0]
    lauf = b.im_dom("src/logik/rollen.js", "hoere", seite="src/index.html", ereignisse=[("window", "scroll")])
    assert lauf.text("#stand") == "Fenster 0" and lauf.gerollt == 0, "ein Ereignis ohne Zahl bewegt nichts"
    assert b.im_seite("src/index.html").gerollt == 0


# --- (5) der Rundgang des Kits ---

@s77.NODE
@pytest.mark.parametrize("main, tat", [
    (MAIN, []),
    (MAIN.replace("window.scrollTo({ top: 0, behavior: \"smooth\" });", "document.querySelector(\"#weg\").click();"),
     ["„Nach oben“ drücken"]),
    (MAIN.replace("knopf.removeAttribute(\"hidden\");", "knopf.nichts.hidden = false;"), ["nach unten rollen"])],
    ids=["gut", "der Knopf stürzt ab", "das Rollen stürzt ab"])
def test_der_rundgang_rollt_die_seite(tmp_path, main, tat):
    """Ein Knopf, der erst beim Rollen kommt, sah bisher niemand vor dem Menschen."""
    ort = _ort(tmp_path, main)
    pannen, _ = seitenprobe.probe(ort)
    assert [seitenprobe.titel(p) for p in pannen] == [f"index.html: Die Seite stürzt ab: {t}" for t in tat]
    for p in pannen:  # der Test zum Fund ist mit dem Fehler rot und ohne ihn grün
        test = seitenprobe.reproducer(p, "HM-7")
        assert "(\"window\", \"scroll\", 400)" in test
        _schreibe(ort, "tests/test_hm7.py", test)
        for text, code in ((main, 1), (MAIN, 0)):
            _schreibe(ort, "src/main.js", text)
            lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                                   "tests/test_hm7.py"], cwd=ort, capture_output=True, text=True, check=False,
                                  encoding="utf-8")
            assert lauf.returncode == code, lauf.stdout


# --- (6) wer davon weiß ---

def test_testschreiber_architekt_und_wissen_kennen_den_griff():
    regeln = abnahmetest.REGELN_BRUECKE
    assert "rolle(400) aus jsbruecke rollt die Seite" in regeln and "lauf.gerollt" in regeln
    assert "rolle(400)" in (WERKBANK / "wissen" / "js" / "tests.md").read_text(encoding="utf-8")
    assert "window.scrollY" in planer.VORLAGE_JS and "IntersectionObserver" in planer.VORLAGE_JS


@pytest.mark.parametrize("text", [planer.RUNDE_JS, planer.RUNDE_FRUEHER_JS])
def test_der_architekt_weiss_was_im_seite_laedt(text):
    """Dreimal in einer Kaskade: „im_seite, die laut Brücke ohne ihre Module steht“."""
    assert "im_seite(\"<datei>\", ereignisse=[…]) lädt die ganze Seite wie der Browser, mit ihren Modulen" in text
    vor, nach = text.split("ohne ihre Module")
    assert "im_dom" in vor[-120:] and "im_seite" not in nach[:60], "der Satz gilt nur für im_dom mit seite="
