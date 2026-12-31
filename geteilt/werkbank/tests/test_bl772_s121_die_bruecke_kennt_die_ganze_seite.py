"""Welle S121 (Kit-BL-772): Die Brücke findet html, den head und die Skripte einer Seite, und ein Test sagt, ob das System
dunkel und das Fenster schmal ist.

DER ANLASS (2026-12-31)
    In `Feld Q` prüften zwei Stufen, dass die Seite genau ein Skript lädt und dass html das Design trägt. Richtig
    geschrieben, wie im Browser, und die Brücke fand beides nicht: „kein Element zu html auf der Seite“. Der Testschreiber
    suchte den Fehler bei sich, 253 und 195 Sekunden lang. Und ob die Seite dem dunklen Modus folgt, konnte kein Test
    sagen; einer nahm darum beide Antworten hin.
"""
import pytest

import abnahmetest
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
from test_bl722_s105_das_kit_bedient_die_seite import _projekt, _schreibe

pytestmark = s77.NODE

SEITE = """<!doctype html>
<html lang="de" class="ohne-wahl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Backstube Korn</title>
  <link rel="stylesheet" href="stil/style.css">
  <script type="module" src="main.js"></script>
</head>
<body data-seite="start">
  <main id="inhalt"><h1>Backstube</h1><svg><title>Ein Brot</title></svg><p class="ohne-wahl">Frisch</p></main>
  <footer id="fuss">Unten</footer>
  <script type="module" src="fuss.js"></script>
</body>
</html>
"""
MAIN = """const dunkel = matchMedia("(prefers-color-scheme: dark)").matches;
document.documentElement.dataset.design = dunkel ? "dunkel" : "hell";
document.querySelector('meta[name="viewport"]').dataset.gesehen = "ja";
document.body.dataset.breit = String(matchMedia("(min-width: 48em)").matches);
document.title = `${document.title} (${document.body.dataset.seite})`;
"""


@pytest.fixture
def b(tmp_path):
    ort = _projekt(tmp_path)
    for name, text in {"src/index.html": SEITE, "src/main.js": MAIN, "src/fuss.js": "export const x = 1;\n",
                       "src/logik/breite.js": """export function schmal() { return matchMedia("(width < 600px)").matches; }
export function sagt(text) { return [matchMedia(text).matches, innerWidth]; }
export function faerbe(f) { document.documentElement.dataset.farbe = f; }
"""}.items():
        _schreibe(ort, name, text)
    return s77._bruecke(ort)


def test_html_head_und_skripte_sind_zu_finden(b):
    lauf = b.im_seite("src/index.html")
    html = lauf.finde("html")
    assert html["daten"] == {"design": "hell"} and html["attribute"] == {"lang": "de"} and html["klasse"] == "ohne-wahl"
    assert [k["attribute"]["src"] for k in lauf.alle("script")] == ["main.js", "fuss.js"]
    assert [k["attribute"]["src"] for k in lauf.alle('body > script[type="module"]')] == ["fuss.js"]
    assert lauf.finde('meta[name="viewport"]')["daten"] == {"gesehen": "ja"}, "auch der Code findet, was im head steht"
    assert lauf.finde("link")["attribute"]["href"] == "stil/style.css"
    assert lauf.text("html[data-design=hell] #fuss") == "Unten"


def test_die_seite_vor_ihrem_modul_nennt_ihre_skripte(b):
    lauf = b.im_seite("src/index.html", module=False)
    assert len(lauf.alle("script")) == 2 and lauf.finde("html")["daten"] == {}
    assert lauf.titel == lauf.text("title") == "Backstube Korn", "der Titel im <svg> ist nicht der im Reiter"


def test_was_im_body_steht_bleibt_wie_es_war(b):
    """Tests in den Projekten zählen Kinder und nehmen das letzte; das Skript am Ende zählt dort weiter nicht."""
    lauf = b.im_seite("src/index.html", module=False)
    assert [k["tag"] for k in lauf.dom["kinder"]] == ["main", "footer"]
    assert [k["tag"] for k in lauf.alle("*")][:3] == ["body", "main", "h1"] and len(lauf.alle("body > *")) == 2
    assert lauf.finde("body > :last-child")["id"] == "fuss" and lauf.alle(":last-child")[0]["tag"] == "body"
    assert [k["tag"] for k in lauf.alle(".ohne-wahl")] == ["html", "p"], "in der Folge der Seite, wie im Browser"
    assert not lauf.sichtbar("meta, script, html") and lauf.sichtbar("html #fuss")
    with pytest.raises(AssertionError, match="kein Element zu #weg auf der Seite; dort steht: body, main#inhalt, h1, "):
        lauf.finde("#weg")


def test_der_body_traegt_seine_attribute(b):
    lauf = b.im_seite("src/index.html")
    assert lauf.titel == "Backstube Korn (start)" and lauf.dom["daten"]["seite"] == "start"


@pytest.mark.parametrize("dazu, design, breit", [
    ({}, "hell", "false"), ({"dunkel": True}, "dunkel", "false"), ({"dunkel": False, "breite": 1280}, "hell", "true"),
    ({"breite": 767}, "hell", "false"), ({"breite": 768}, "hell", "true")])
def test_dunkel_und_breite_sagt_der_test(b, dazu, design, breit):
    lauf = b.im_seite("src/index.html", **dazu)
    assert (lauf.finde("html")["daten"]["design"], lauf.dom["daten"]["breit"]) == (design, breit)


@pytest.mark.parametrize("text, gilt", [
    ("(max-width: 600px)", True), ("(min-width: 400px)", False), ("screen and (max-width: 30em)", True),
    ("(width >= 360px)", True), ("(min-width: 800px), (prefers-color-scheme: light)", True),
    ("(prefers-color-scheme: dark)", False), ("print", False), ("(hover: hover)", False)])
def test_was_match_media_auf_dem_handy_sagt(b, text, gilt):
    assert b.im_dom("src/logik/breite.js", "sagt", text, breite=360, dunkel=False).wert == [gilt, 360]


def test_ohne_angabe_trifft_nichts_zu(b):
    """Wie vor dieser Welle: Die Tests der Projekte rechnen damit."""
    assert b.im_dom("src/logik/breite.js", "schmal").wert is False
    assert b.im_dom("src/logik/breite.js", "sagt", "(prefers-color-scheme: light)").wert == [False, 1280]


def test_auch_ohne_seite_gibt_es_html(b):
    lauf = b.im_dom("src/logik/breite.js", "faerbe", "rot")
    assert lauf.finde("html")["daten"] == {"farbe": "rot"} and lauf.alle("script") == []


def test_eine_seite_ohne_ende_des_head(b, tmp_path):
    _schreibe(tmp_path, "src/kurz.html", "<!doctype html><html><head><title>Kurz</title><body><p>Da</p></body></html>")
    lauf = b.im_seite("src/kurz.html")
    assert lauf.text("p") == "Da" and lauf.titel == "Kurz"


def test_der_testschreiber_weiss_es():
    regeln = abnahmetest.REGELN_BRUECKE
    assert 'lauf.finde("html")["daten"], lauf.alle("script")' in regeln
    assert "dunkel=True ist ein System im dunklen Modus, breite=360 ein Handy, breite=1280 ein PC" in regeln
