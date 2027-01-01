"""Welle S122 (Kit-BL-777): Das Kit sieht sich jede Seite im echten Browser an, bevor der Mensch es tut.

DER ANLASS (2026-12-31, `Feld Q`, vier Kaskaden an einer Seite)
    Am PC fehlte das Menü, und niemand merkte es: Das Programm setzte hidden, der Knopf zum Öffnen stand nur auf dem Handy
    da. Nach Kaskade 2 nahm die Leiste dem Handy ein Viertel der Höhe und blieb im dunklen Design hell; der Fix dazu gab
    der Schrift im Menü die Farbe ihres Grundes, 1,0 zu 1. Jeder Sprung aus dem Menü endete mit der Überschrift unter der
    Leiste. Alle 94 Tests waren grün, denn die Brücke zu Node weiß nicht, wie eine Seite aussieht. Der Umbau der Leiste
    kostete eine eigene Kaskade.

WAS DER OWNER SAGTE
    „Es ist nicht schlecht, aber mobile first vor allem sieht für mich anders aus, und die Menüklappe oben verdeckt alles“
    Und: „Vor allem was erheblich Verzögerungen wie heute angeht, und allgemeine unnötige Verzögerungen, das ist
    selbstredend zu beheben.“

GEPRÜFT
    (1) An guten Seiten schweigt der Blick, auch an solchen, die ungewöhnlich gebaut sind.
    (2) Jeder eingebaute Fehler ist genau ein Befund, an der richtigen Stelle.
    (3) Nichts geht ins Netz oder an einen anderen Dienst auf diesem Rechner, und nach dem Lauf bleibt nichts zurück.
    (4) In einem Projekt wird daraus ein Fund mit einem Test, der mit dem Fehler rot ist und mit dem Fix, den der Fund
        nennt, grün: im Plan an der Stufe des Stils, bei Harry und nach einem Frank-Fix.
    (5) Ohne Firefox, oder wenn er nicht antwortet, hält nichts an, und der Satz sagt, dass niemand hinsah.

WELLE S124 (Kit-BL-785)
    An einer Kopie von `Feld Q` plante das Modell einen Knopf unten rechts, der erst beim Rollen kommt, mit
    background: none, wie ihn die Knöpfe in der Leiste haben. Über dem Text der Seite war er nicht zu lesen, und der
    Blick nannte die Seite gut. Seither rollt er und sieht nach, ob der Text der Seite durch etwas scheint (durch), und
    ob ein Knopf, der erst beim Rollen kommt, am Ende der Seite die letzte Zeile verdeckt (Kit-BL-788).

WELLE S131 (Kit-BL-803)
    In Kaskade 6 von `Feld Q` blieben am PC unter der Leiste 161 Pixel leer, auf dem Handy 44: main hielt mit padding-top
    mehr als doppelt so viel frei, wie die Leiste hoch war. Der Owner sah es in der Handabnahme sofort, der Blick nicht
    (luecke). Ein großer Anfang mit viel Luft ist keine Lücke: Gemessen wird gegen das Handy und gegen den Rest der Seite.

WELLE S132 (Kit-BL-808)
    In einer Probe mit einer erfundenen Werkstatt standen auf dem Handy zwei Karten nebeneinander, und in ihnen
    „Inspektio“ und darunter „n“: Die Karte des Kits riet bei langen Wörtern zu overflow-wrap: anywhere. Der Blick nannte
    die Seite gut (wort). Was der Browser mit Strich trennt, ist kein Fehler, und eine Adresse darf brechen.
"""
import http.server
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

import absturzprobe
import axel
import bauauftrag
import blickprobe
import brueckennamen
import doppel
import jsteile
import planer
import seitenprobe
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
from test_bl626_bl633_s90_das_kit_probiert_selbst_aus import _commit, _schreibe

WERKBANK = Path(blickprobe.__file__).resolve().parent
b = blickprobe.blick()
pytestmark = s77.NODE  # in einem Projekt ohne JavaScript beweisen sie nichts
ABSATZ = "<p>Roggenbrot, Dinkelbrot und Semmeln gibt es jeden Tag frisch, solange der Vorrat reicht.</p>" * 6
TEILE = "".join(f'<section id="{n.lower()}"><h2>{n}</h2>{ABSATZ}</section>' for n in ("Brote", "Kuchen", "Kontakt"))
VERWEISE = "".join(f'<a href="#{n.lower()}">{n}</a>' for n in ("Brote", "Kuchen", "Kontakt"))
STIL = """:root { --grund: #fff; --schrift: #222; --akzent: #0b5c66; }
@media (prefers-color-scheme: dark) { :root { --grund: #1b1b1d; --schrift: #eee; --akzent: #f0b35a; } }
[hidden] { display: none !important; }
html { scroll-padding-top: 90px; }
body { margin: 0; background: var(--grund); color: var(--schrift); font-family: sans-serif; }
a { color: var(--akzent); }
.leiste { position: sticky; top: 0; background: var(--grund); padding: 8px 16px; display: flex; flex-wrap: wrap; }
#auf { min-height: 44px; }
#links { display: flex; flex-direction: column; width: 100%; }
main { padding: 16px; }
@media (min-width: 700px) {
  #auf { display: none; }
  #links, #links[hidden] { display: flex !important; flex-direction: row; width: auto; }
}
"""
SEITE = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">{b.VIEWPORT}<title>Backstube</title>
<link rel="stylesheet" href="stil/style.css"></head>
<body>
<header class="leiste"><b>Korn</b><button id="auf" type="button">Menü</button><nav id="links" hidden>{VERWEISE}</nav></header>
<main><h1>Guten Morgen</h1>{TEILE}</main>
<script type="module" src="main.js"></script>
</body></html>
"""
MAIN = """const links = document.getElementById("links");
document.getElementById("auf").addEventListener("click", () => {
  links.hidden = !links.hidden;
});
"""
GUT = {"index.html": SEITE, "stil/style.css": STIL, "main.js": MAIN}


@pytest.fixture(scope="module")
def auge(tmp_path_factory):
    """Ein Browser für alle Tests dieser Datei, jeder gibt ihm seinen eigenen Ordner. Antwortet keiner, liegt das nicht am
    Kit, und sie überspringen sich."""
    try:
        blick = b.Browserblick(tmp_path_factory.mktemp("leer")).__enter__()
    except b.KeinBrowser as e:
        pytest.skip(str(e))
    yield blick
    blick.ende()


BROWSER = pytest.mark.usefixtures("auge")


@pytest.fixture
def geliehen(auge, monkeypatch):
    """Auch die Werkbank sieht mit diesem Browser, statt für jede Probe einen zu starten; das spart je Lauf eine Sekunde."""
    class Geliehen:
        def __init__(self, ordner):
            auge.ordner, auge.ansichten = Path(ordner).resolve(), 0
            auge.gelesen.clear()

        def __enter__(self):
            return auge

        def __exit__(self, *a):
            pass
    monkeypatch.setattr(b, "Browserblick", Geliehen)


@pytest.fixture
def sieh(auge, tmp_path):
    def sieh(dateien, *kaputt, seite="index.html", speicher=None):
        """Die Befunde [(Art, Satz)] zu einer Seite, mit (Datei, alt, neu) darin geändert."""
        for name, text in _mit(dateien, kaputt).items():
            _schreibe(tmp_path, name, text)
        auge.ordner = tmp_path.resolve()
        auge.gelesen.clear()
        return [(x.art, x.satz) for x in b.schau(auge, seite, speicher)]
    return sieh


def _mit(dateien, kaputt):
    dateien = dict(dateien)
    for datei, alt, neu in kaputt:
        assert alt in dateien[datei], (datei, alt)
        dateien[datei] = dateien[datei].replace(alt, neu)
    return dateien


def _eine(stil, rumpf):
    return {"index.html": f"<!doctype html><html lang='de'><head>{b.VIEWPORT}<title>x</title><style>body {{ margin: 0; "
                          f"font-family: sans-serif }} {stil}</style></head><body>{rumpf}</body></html>"}


def _stil(alt, neu):
    return "stil/style.css", alt, neu


# --- (1) an guten Seiten schweigt er --------------------------------------------------------------------------------

GUTE = {
    "Klappe auf dem Handy, Zeile am PC, hell und dunkel": GUT,
    "Klappe mit Höhe, Durchsicht und Übergang": _eine(
        "body { padding-top: 60px } html { scroll-padding-top: 70px } header { position: fixed; top: 0; left: 0; right: 0; "
        "background: #234; color: #fff; padding: 8px 16px } header a { color: #fff; display: block; padding: 4px } nav { "
        "max-height: 0; overflow: hidden; opacity: 0; transition: max-height .4s, opacity .4s } nav.offen { max-height: "
        "300px; opacity: 1 } button { height: 44px } main { padding: 16px } @media (min-width: 768px) { button { display: "
        "none } nav { max-height: none; opacity: 1; display: flex } }",
        f'<header><button type="button" onclick="document.querySelector(\'nav\').classList.toggle(\'offen\')">Menü</button>'
        f"<nav>{VERWEISE}</nav></header><main><h1>Backstube</h1>{TEILE}</main>"),
    "Inhaltsverzeichnis am Rand nur am PC, Telefon nur auf dem Handy": _eine(
        "aside { display: none } @media (min-width: 1000px) { .seite { display: grid; grid-template-columns: 200px 1fr } "
        "aside { display: block } .ruf { display: none } }",
        f'<div class="seite"><aside>{VERWEISE}</aside><main><h1>Handbuch</h1><a class="ruf" href="tel:0301234">Anrufen</a>'
        f"{TEILE}</main></div>"),
    "Spielbrett": _eine(
        ".brett { display: grid; grid-template-columns: repeat(8, 1fr); width: min(90vw, 32rem); aspect-ratio: 1 }",
        '<h1>Reversi</h1><div class="brett">' + '<button type="button" class="zelle" aria-label="Feld"></button>' * 64
        + '</div><button type="button">Neues Spiel</button>'),
    "App über den ganzen Bildschirm": _eine(
        "html, body { height: 100% } .app { position: fixed; inset: 0; display: flex; flex-direction: column; background: "
        "#102030; color: #fff } .liste { flex: 1; overflow: auto }",
        f'<div class="app"><h1>Musik</h1><div class="liste">{ABSATZ * 4}</div><button type="button">Weiter</button></div>'),
    "Leiste unten auf dem Handy, oben am PC": _eine(
        "body { padding-bottom: 64px } .tab { position: fixed; bottom: 0; left: 0; right: 0; height: 56px; background: #fff; "
        "display: flex } .oben { display: none } @media (min-width: 768px) { .tab { display: none } .oben { display: flex } }",
        f'<nav class="oben">{VERWEISE}</nav><h1>Backstube</h1>{TEILE}<p>Musterweg 1</p><nav class="tab">{VERWEISE}</nav>'),
    "Verlauf, Schrift auf dem Bild, Tabelle im eigenen Kasten, Fenster": _eine(
        ".held { background: linear-gradient(#024, #357); color: #fff } .bild { position: relative } .bild svg { display: "
        "block; width: 100% } .bild p { position: absolute; bottom: 0; color: #fff } .tabelle, pre { overflow-x: auto } td { "
        "white-space: nowrap; padding: 8px 24px } .leise { color: #767676 } .wort { overflow-wrap: anywhere }",
        '<div class="held"><h1>Korn</h1></div><div class="bild"><svg viewBox="0 0 100 40"><rect width="100" height="40"/>'
        '</svg><p>Unser Laden</p></div><p class="leise">leise, aber zu lesen</p><h2 class="wort">' + "Brot" * 30 + '</h2>'
        '<div class="tabelle"><table><tr>' + "<td>Montag bis Freitag</td>" * 6 + "</tr></table></div><pre>" + "npm run " * 40
        + '</pre><button type="button" onclick="document.querySelector(\'dialog\').showModal()">Mehr</button>'
        "<dialog><p>Ein Fenster</p></dialog>"),
    "Weißes Blatt auf immer dunklem Grund": _eine(
        "html { color-scheme: dark } body { background: #223 } main { background: #fff; color: #222 }",
        f"<main><h1>Rechnung</h1>{ABSATZ}</main>"),
    "Eigenes Kreuz, gesperrter Knopf, Feld in einer Klappe": _eine(
        ".kreuz input { position: absolute; opacity: 0; width: 1px; height: 1px } button:disabled { color: #bbb; background: "
        "#eee } input { max-width: 100% }",
        '<h1>Bestellen</h1><form><label for="n">Name</label><input id="n"><label class="kreuz"><input type="checkbox" '
        'name="frei"><span>Glutenfrei</span></label><details><summary>Mehr</summary><textarea id="w"></textarea></details>'
        '<button disabled>Bestellen</button></form>'),
    "Beim Rollen eingeblendet, Bahn zur Seite, Sprung nur mit der Tastatur": _eine(
        ".skip { position: absolute; left: -9999px } .skip:focus { left: 8px } .r { opacity: 0; transform: translateY(20px); "
        "transition: .6s } .r.da { opacity: 1; transform: none } .bahn { display: flex; overflow-x: auto } .bahn a { flex: 0 0"
        " 80%; padding: 24px 0 }",
        '<a class="skip" href="#inhalt">Zum Inhalt</a><main id="inhalt"><h1>Korn</h1><div class="bahn"><a href="a.html">Eins'
        '</a><a href="b.html">Zwei</a><a href="c.html">Drei</a></div>' + "".join(
            f'<section class="r"><h2>Teil {i}</h2>{ABSATZ}<a href="mailto:a{i}@example.org">Schreib {i}</a></section>'
            for i in range(3)) + "</main><script>const o = new IntersectionObserver((e) => e.forEach((x) => x.isIntersecting "
        "&& x.target.classList.add('da'))); document.querySelectorAll('.r').forEach((e) => o.observe(e));</script>"),
}

DRUCK = {"kopieren": 'navigator.clipboard.writeText("a")', "voll": "document.documentElement.requestFullscreen()",
         "ton": 'new Audio("data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA=").play()',
         "fenster": 'const w = window.open("b.html"); w.focus(); w.document.title = "x"',
         "frage": 'this.title = prompt("Name?").trim()', "maus": "this.requestPointerLock()"}
GUTE |= {
    "Knöpfe, die Firefox nur einem Menschen erlaubt": _eine(
        "#w { width: 50% }", "<h1>Korn</h1>" + "".join(
            f'<div class="{k}"><button type="button" class="{k}">{k}</button></div>' for k in DRUCK) + '<div id="w">x</div><script>'
        + "".join(f'document.querySelector("button.{k}").onclick = function () {{ {tut}; }};' for k, tut in DRUCK.items())
        + "new ResizeObserver(([e]) => { e.target.style.height = `${(e.target.offsetHeight + 1) % 90}px`; })"
        ".observe(document.getElementById('w'));</script>"),
    "Ein Fenster über allem, bis man das Spiel startet": _eine(
        ".start { position: fixed; inset: 0; background: #fff }",
        f'<nav>{VERWEISE}</nav><h1>Spiel</h1>{TEILE}<div class="start"><button type="button" onclick='
        '"this.parentElement.remove()">Spiel starten</button></div>'),
    "Untermenü, das am PC beim Zeigen aufgeht": _eine(
        "ul { list-style: none; margin: 0; padding: 0 } @media (min-width: 768px) { .m { display: flex; gap: 16px } .m li { "
        "position: relative } .m ul { position: absolute; background: #fff } .m .a { display: none } .m li:hover > .a { "
        "display: block } .m .b { opacity: 0; visibility: hidden } .m li { &:focus-within .b { opacity: 1; visibility: "
        "visible } } a:hover { opacity: .8 } }",
        '<nav><ul class="m"><li><a href="brote.html">Brote</a><ul class="a"><li><a href="roggen.html">Roggen</a></li></ul>'
        '</li><li><a href="kuchen.html">Kuchen</a><ul class="b"><li><a href="torte.html">Torten</a></li></ul></li></ul></nav>'
        f"<h1>Korn</h1>{TEILE}"),
    "Eine Seite, die offline geht, mit Kamera und 3D": _eine(
        "", "<h1>Korn</h1><canvas></canvas><button type='button' onclick='navigator.mediaDevices.getUserMedia({ video: true })'>"
        "Kamera</button><script>navigator.serviceWorker.register('sw.js').then((r) => r.update()); const gl = "
        "document.querySelector('canvas').getContext('webgl'); gl.clearColor(0, 0, 0, 1);</script>") | {
        "sw.js": 'self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim())); self.addEventListener("fetch", '
                 '(e) => e.respondWith(caches.open("v1").then((c) => c.match(e.request).then((r) => r || fetch(e.request).then('
                 "(n) => { c.put(e.request, n.clone()); return n; })))));"},
    "Ein Hinweis unten, den ein Knopf schließt": _eine(
        "body { padding-bottom: 0 } .hinweis { position: fixed; left: 0; right: 0; bottom: 0; height: 40%; background: #eee; "
        "color: #222 }", f'<h1>Laden</h1>{TEILE}<p>Musterweg 1</p><div class="hinweis" id="h"><p>Heute geschlossen</p><button '
        'type="button" onclick="document.getElementById(\'h\').hidden = true">Gut</button></div>'),
}


# Welle S124 (Kit-BL-785): was über der Seite schwebt und trotzdem zu lesen ist, oder gar nicht gelesen werden will
KOPF = '<header class="kopf"><b>Backstube Korn</b></header>'
FEST = ".kopf { position: fixed; top: 0; left: 0; right: 0; padding: 16px; %s } main { padding-top: 64px } "
HOCH = "#hoch { position: fixed; right: 16px; bottom: 16px; padding: 8px; border: 1px solid #888; color: #222; %s } "
KNOPF = ('<button id="hoch" type="button" hidden>Nach oben</button><script>const k = document.getElementById("hoch"); '
         'addEventListener("scroll", () => { k.hidden = scrollY < 100; }); k.onclick = () => scrollTo(0, 0);</script>')
LANG = f"<main><h1>Guten Morgen</h1>{TEILE}</main>"
GUTE |= {
    "Knopf nach oben mit Grund": _eine(HOCH % "background: #fff", LANG + KNOPF),
    "Knopf, dessen Grund ein eigenes Element malt": _eine(
        HOCH % "background: none" + "#hoch i { position: absolute; inset: 0; background: #fff; pointer-events: none; z-index: "
        "-1 }", LANG + KNOPF.replace("Nach oben", "<i></i>Nach oben")),
    "Leiste, die beim Rollen einen Grund bekommt": _eine(
        FEST % "" + ".kopf.voll { background: #fff }", KOPF + LANG + "<script>addEventListener('scroll', () => "
        "document.querySelector('.kopf').classList.toggle('voll', scrollY > 8));</script>"),
    "Leiste aus Milchglas": _eine(FEST % "background: rgba(255, 255, 255, .2); backdrop-filter: blur(8px)", KOPF + LANG),
    "Leiste mit Verlauf": _eine(FEST % "background: linear-gradient(#fff 70%, transparent)", KOPF + LANG),
    "Leiste, die ihren Grund im Vorspann hat": _eine(
        FEST % "" + ".kopf::before { content: ''; position: absolute; inset: 0; background: #fff; z-index: -1 }", KOPF + LANG),
    "Leiste, die sich mit Absicht mischt": _eine(FEST % "mix-blend-mode: difference; color: #fff", KOPF + LANG),
    "Wasserzeichen": _eine(".w { position: fixed; top: 40%; left: 10%; font-size: 4rem; opacity: .08; pointer-events: none }",
                           '<div class="w">Entwurf</div>' + LANG),
    "Der Inhalt schiebt sich über den Kopf": _eine(
        ".held { position: sticky; top: 0; padding: 48px 16px; z-index: 0 } main { position: relative; z-index: 1; background: "
        "#fff }", '<div class="held"><h1>Korn</h1><p>Brot aus Roggen, jeden Tag.</p></div>' + LANG.replace("h1>", "h2>")),
    "Der Fuß liegt darunter und wird aufgedeckt": _eine(
        "main { background: #fff; position: relative; margin-bottom: 96px; z-index: 1 } footer { position: fixed; bottom: 0; "
        "left: 0; right: 0; height: 96px }", LANG + "<footer>Korn, Musterweg 1</footer>"),
    "Unter der letzten Zeile bleibt Platz für den Knopf": _eine(
        HOCH % "background: #fff" + "body { padding-bottom: 72px } footer { text-align: right; padding: 0 32px 32px }",
        LANG + '<footer><a href="impressum.html">Impressum</a></footer>' + KNOPF),
    "Ein Hinweis, der beim Rollen kommt und sich schließen lässt": _eine(
        "#hoch { position: fixed; left: 0; right: 0; bottom: 0; background: #eee; color: #222; padding: 24px }",
        LANG + '<footer><a href="impressum.html">Impressum</a></footer>' + KNOPF.replace(
            '<button id="hoch" type="button" hidden>Nach oben</button>',
            '<div id="hoch" hidden>Heute geschlossen <button type="button">Gut</button></div>')),
    "Punkte über einer Zeichenfläche": _eine(
        "#s { position: fixed; top: 8px; left: 8px } canvas { display: block; width: 100%; height: 1600px }",
        '<div id="s">Punkte 12</div><canvas></canvas><p>Mit den Pfeilen steuern.</p>'),
}


# Welle S131 (Kit-BL-803): Luft unter der Leiste, die gewollt ist
ANFANG = _stil("main { padding: 16px; }", "main { padding: 16px; } .anfang { padding: 40px 0; } section { padding: 48px 0; }")
ANFANG_PC = "@media (min-width: 700px) {", "@media (min-width: 1000px) { .anfang { padding: %s 0; } %s }\n@media (min-width: 700px) {"
MIT_ANFANG = ("index.html", "<h1>Guten Morgen</h1>", '<div class="anfang"><h1>Guten Morgen</h1><p>Seit vier Uhr wach.</p></div>')
GUTE |= {
    "Ein großer Anfang mit viel Luft, wie zwischen den Abschnitten": _mit(GUT, [
        MIT_ANFANG, ANFANG, _stil(ANFANG_PC[0], ANFANG_PC[1] % ("140px", "section { padding: 64px 0; }"))]),
    "Ein großer Anfang, auf dem Handy auch": _mit(GUT, [MIT_ANFANG, ANFANG, _stil(ANFANG_PC[0], ANFANG_PC[1] % ("130px", ""))]),
    "Ein Anfang mit eigenem Grund": _mit(GUT, [MIT_ANFANG, ANFANG, _stil(ANFANG_PC[0], ANFANG_PC[1] % (
        "200px", "main { padding-top: 0; } .anfang { background: #0b5c66; color: #fff; }"))]),
    "Eine Zeichnung zwischen Leiste und Überschrift": _mit(GUT, [
        ("index.html", "<h1>Guten Morgen</h1>", '<svg class="bild" viewBox="0 0 10 10" aria-hidden="true"><circle cx="5" cy="5" '
         'r="4"/></svg><h1>Guten Morgen</h1>'),
        _stil("main { padding: 16px; }", "main { padding: 16px; } .bild { display: none; }"),
        _stil(ANFANG_PC[0], "@media (min-width: 1000px) { .bild { display: block; width: 220px; } }\n" + ANFANG_PC[0])]),
}


# Welle S132 (Kit-BL-808): Wörter auf zwei Zeilen, die dort stehen dürfen. ch und monospace: gleich breit auf jedem Rechner
ENG = "h1, p { font-family: monospace; width: 4.5ch; overflow-wrap: anywhere } "
GUTE |= {
    "Ein Wort, das der Browser mit Strich trennt": _eine(ENG + "h1 { hyphens: auto }", "<h1>Guten Morgen</h1>"),
    "Mit Strich getrennt in Spalten, die mitwachsen könnten": _eine(
        "body { width: 20ch } body, h2 { font: 16px monospace } .k { display: grid; grid-template-columns: auto auto; } "
        ".f { display: flex } h2 { overflow-wrap: anywhere; hyphens: auto }",
        '<h1>Rad</h1><div class="k"><h2>Laufräderwerkstatt</h2><h2>Elektrofahrräder</h2></div><div class="f"><h2>'
        "Inspektionstermine</h2><h2><span>Fahrradreparaturen</span></h2></div>"),
    "Eine Adresse, ein Name im Code und ein Wort, das nirgends Platz hat": _eine(
        "p, li { font-family: monospace; width: 12ch; overflow-wrap: anywhere }",
        "<h1>Kontakt</h1><p>werkstatt@example.org</p><p>example.org/preise/winterangebot</p><p><code>kundennummerAlt</code></p>"
        "<ul><li>Donaudampfschifffahrtsgesellschaftskapitän</li></ul>"),
    "Ein Wort mit Bindestrich und eines mit weicher Trennstelle": _eine(
        "h2 { font-family: monospace; width: 9ch; overflow-wrap: anywhere }",
        "<h1>Rad</h1><h2>Werkstatt-Termine</h2><h2>Fahrrad&shy;werkstatt</h2>"),
}


@pytest.mark.parametrize("name", GUTE)
def test_an_einer_guten_seite_meldet_er_nichts(sieh, name):
    assert sieh(GUTE[name]) == []


# --- (2) jeder Fehler ist genau ein Befund ---------------------------------------------------------------------------

OHNE_BREITE = _stil("  #links, #links[hidden] { display: flex !important; flex-direction: row; width: auto; }\n",
                    "  #links { flex-direction: row; width: auto; }\n")
DURCHSICHTIG = _stil("a { color: var(--akzent); }", "a { color: var(--grund); }")
FEHLER = {
    "breite": ([OHNE_BREITE], "Tablet und PC: „Brote“, „Kuchen“ und „Kontakt“ sind nicht zu erreichen, in der Breite Handy "
               "schon; #links trägt hidden, und nichts öffnet es"),
    "breite-schmal": ([_stil("#links { display: flex; flex-direction: column; width: 100%; }",
                             "#links, #auf { display: none; }")],
                      "Handy: „Brote“, „Kuchen“ und „Kontakt“ sind nicht zu erreichen, in der Breite Tablet schon; #links "
                      "trägt "
                      "hidden, und nichts öffnet es"),
    "klein": ([("index.html", b.VIEWPORT, "")], f"Handy: Der Seite fehlt {b.VIEWPORT}, und ein Handy zeigt sie winzig"),
    "leiste": ([("index.html", "<b>Korn</b>", "<b>Korn</b>" + "<p>Montag bis Freitag</p>" * 5)],
               "Handy: .leiste klebt am Fenster und nimmt "),
    "verdeckt": ([_stil("position: sticky;", "position: fixed; left: 0; right: 0;"),
                  _stil("main { padding: 16px; }", "main { padding: 0; } h1 { margin: 0 0 60px; font-size: 1rem; }")],
                 "Handy: „Guten Morgen“ (h1) liegt immer unter .leiste, auch wenn man rollt"),
    "verdeckt-ende": ([("index.html", "<script type", '<footer><a href="impressum.html">Impressum</a></footer>'
                        + KNOPF.replace("<script>", "<script type='module'>") + "<script type"),
                       _stil("main { padding: 16px; }", "main { padding: 16px; } footer { text-align: right; padding: 0 32px 32px; } "
                             + HOCH % "background: var(--grund); color: var(--schrift); width: 200px; height: 48px")],
                      "Handy: „Impressum“ (footer > a) liegt immer unter #hoch, auch wenn man rollt"),
    "durch": ([_stil("top: 0; background: var(--grund);", "top: 0;")],
              "Handy: .leiste schwebt über der Seite und hat keinen eigenen Grund: Beim Rollen scheint ihr Text durch "
              "die Schrift"),
    # wie im Feld: Der Knopf kommt erst beim Rollen
    "durch-knopf": ([("index.html", "<script type", KNOPF.replace("<script>", "<script type='module'>") + "<script type"),
                     _stil("main { padding: 16px; }", "main { padding: 16px; } " + HOCH % "background: none")],
                    "Handy: „Nach oben“ (#hoch) schwebt über der Seite und hat keinen eigenen Grund"),
    # die Leiste hat einen Grund, das Menü, das unter ihr aufgeht, keinen
    "durch-menue": ([_stil("flex-direction: column; width: 100%; }", "flex-direction: column; position: absolute; top: "
                           "100%; left: 0; right: 0; padding: 16px; }"),
                     _stil("flex-direction: row; width: auto; }", "flex-direction: row; position: static; }"),
                     _stil("scroll-padding-top: 90px", "scroll-padding-top: 200px")],
                    "Handy, nach „Menü“: #links schwebt über der Seite und hat keinen eigenen Grund"),
    "quer": ([_stil("main { padding: 16px; }", "main { padding: 16px; } h1 { width: 500px; }")],
             "Handy: Die Seite lässt sich um 156 Pixel zur Seite schieben; über den Rand ragt „Guten Morgen“ (h1)"),
    "wort": ([_stil("main { padding: 16px; }", "main { padding: 16px; } h1 { font-family: monospace; width: 4.5ch; "
                    "overflow-wrap: anywhere; }")],
             "Handy: „Guten“ (h1) bricht ohne Trennstrich mitten durch, in „Gute“ und „n“"),
    "kontrast": ([_stil("main { padding: 16px; }", "main { padding: 16px; } h1 { color: #bbb; }"),
                  _stil("--grund: #1b1b1d", "--grund: #1a1a1a")],
                 "Handy: „Guten Morgen“ (h1) hebt sich kaum ab, 1,9 zu 1: #bbbbbb auf #ffffff. Nötig sind 4,5 zu 1, "),
    "hell": ([_stil(".leiste { position: sticky; top: 0; background: var(--grund);",
                    ".leiste { position: sticky; top: 0; background: #eee; color: #222; --akzent: #0b5c66;")],
             "Handy, dunkel: Die Seite ist dunkel (#1b1b1d), und .leiste bleibt hell (#eeeeee)"),
    "sprung": ([_stil("html { scroll-padding-top: 90px; }\n", "")],
               "Handy: Wer #brote und #kuchen anspringt, sieht den Anfang nicht: „Brote“ liegt dann unter .leiste (60 Pixel"),
    # wie im Feld: Am PC klebt die Leiste mit fixed, und main hält viel mehr frei, als sie hoch ist
    "luecke": ([_stil("@media (min-width: 700px) {", "@media (min-width: 1000px) { .leiste { position: fixed; left: 0; right: "
                      "0; } main { padding-top: 16rem; } }\n@media (min-width: 700px) {")],
               "PC: Zwischen .leiste (35 Pixel hoch) und „Guten Morgen“ bleiben "),
    "luecke-doppelt": ([_stil("@media (min-width: 700px) {", "@media (min-width: 1000px) { main { padding-top: 12rem; } }\n"
                              "@media (min-width: 700px) {")],
                       "PC: Zwischen .leiste (35 Pixel hoch) und „Guten Morgen“ bleiben "),
    "browser": ([("main.js", "const links",
                  'document.querySelector("h1").insertAdjacentHTML("beforeend", "!").weg();\nconst links')],
                "Handy: TypeError: "),
    "browser-spaeter": ([("main.js", "links.hidden = !links.hidden;", "links.weg();")], "Handy, nach „Menü“: TypeError: "),
}


@pytest.mark.parametrize("art", FEHLER)
def test_jeder_fehler_ist_genau_ein_befund(sieh, art):
    """Auch wenn er einen zweiten nach sich zieht: Scheitert der Code, geht das Menü nicht auf; verdeckt eine Leiste das
    halbe Handy, endet jeder Sprung unter ihr."""
    kaputt, satz = FEHLER[art]
    (gefunden, gesagt), = sieh(GUT, *kaputt)
    assert gefunden == art.split("-")[0] and gesagt.startswith(satz), gesagt
    assert gefunden != "browser" or " (main.js:" in gesagt


KARTEN = _eine(".karten { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; padding: 20px } .karte { "
               "min-width: 0; padding: 20px } h3 { font: 20px monospace; %s } @media (min-width: 700px) { .karten { "
               "grid-template-columns: 1fr } }",
               '<h1>Werkstatt</h1><div class="karten">' + "".join(f'<div class="karte"><h3>{n}</h3></div>' for n in (
                   "Inspektion", "Laufräder", "Umbau", "Elektroräder")) + "</div>")


@pytest.mark.parametrize("stil, woerter", [
    ("overflow-wrap: anywhere", ["Inspektion", "Elektroräder"]), ("word-break: break-all", ["Inspektion", "Elektroräder"]),
    ("overflow-wrap: break-word", ["Inspektion", "Elektroräder"]), ("overflow-wrap: anywhere; hyphens: auto", []),
    ("overflow-wrap: anywhere; font-size: 12px", [])])
def test_zwei_schmale_karten_auf_dem_handy(sieh, stil, woerter):
    """Wie in der Probe: je Karte 110 Pixel für das Wort, zehn Zeichen brauchen 120. „Laufräder“ passt gerade noch."""
    seite = {"index.html": KARTEN["index.html"].replace("%s", stil)}
    saetze = [satz for art, satz in sieh(seite) if art == "wort"]
    assert [re.search("„(.+?)“", s).group(1) for s in saetze] == woerter, saetze


def test_die_karte_raet_zum_trennen_mit_strich():
    """Sie hatte es anders gesagt, und das Modell hielt sich daran."""
    karte = (WERKBANK / "wissen" / "web" / "raster.md").read_text(encoding="utf-8")
    beispiel = karte.split("```css")[1].split("```")[0]
    assert beispiel.count("hyphens: auto;\n  overflow-wrap: anywhere;") == beispiel.count("overflow-wrap") == 1
    assert "trennt `hyphens: auto` mit Strich" in karte and "`overflow-wrap: anywhere` ohne `hyphens: auto`" in karte


def test_zwei_farbpaare_sind_zwei_befunde_und_der_vorschlag_reicht(sieh):
    """Nach dem Frank-Fix im Feld war die Schrift im Menü hell wie ihr Grund, in beiden Designs."""
    saetze = [s for _, s in sieh(GUT, DURCHSICHTIG)]
    assert len(saetze) == 2 and "nach „Menü“: „Brote“" in saetze[0] and "1,0 zu 1: #ffffff auf #ffffff" in saetze[0]
    assert ", dunkel" in saetze[1] and "#1b1b1d auf #1b1b1d" in saetze[1]
    hell, dunkel = (s.rpartition(" ")[2] for s in saetze)
    besser = [_stil("--akzent: #0b5c66;", f"--akzent: {hell};"), _stil("--akzent: #f0b35a;", f"--akzent: {dunkel};")]
    assert sieh(GUT, *besser) == []


def test_die_schrift_auf_einer_hellen_flaeche_gehoert_zu_ihr(sieh):
    """Im Feld blieb die Leiste im dunklen Design hell, und ihre Schrift wurde es auch: Das ist eine Ursache."""
    (art, satz), = sieh(GUT, _stil(".leiste { position: sticky; top: 0; background: var(--grund);",
                                   ".leiste { position: sticky; top: 0; background: #eee;"))
    assert art == "hell" and "nach „Menü“" not in satz, satz


@pytest.mark.parametrize("kopf, bleibt", [
    ('<link rel="stylesheet" href="https://example.org/rahmen.css">', []),
    ('<style>@import url("//example.org/rahmen.css");</style>', []),
    ('<link href="https://fonts.example.org/css?family=x" rel="stylesheet">', ["quer"]),
    ('<link rel="canonical" href="https://example.org/">', ["quer"])])
def test_ohne_ihren_stil_aus_dem_netz_sagt_er_nichts_zum_aussehen(sieh, kopf, bleibt):
    seite = _eine("h1 { width: 500px }", "<h1>Korn</h1>")
    seite["index.html"] = seite["index.html"].replace("<title>", kopf + "<title>")
    assert [art for art, _ in sieh(seite)] == bleibt


def test_mit_dem_was_sie_gespeichert_hat(sieh):
    """Eine leere Liste passt immer; mit einem Eintrag ragt sie hinaus."""
    seite = _eine("li { white-space: nowrap }", '<h1>Liste</h1><ul></ul><script>const ul = document.querySelector("ul");'
                  'for (const x of JSON.parse(localStorage.liste || "[]")) ul.append(Object.assign('
                  'document.createElement("li"), { textContent: x }))</script>')
    assert sieh(seite) == []
    (art, satz), = sieh(seite, speicher={"liste": json.dumps(["Sauerteigbrot mit Roggen und Dinkel " * 3])})
    assert art == "quer" and "(li)" in satz


# --- (3) nichts geht hinaus, nichts bleibt zurück ---------------------------------------------------------------------

def test_nichts_erreicht_einen_anderen_dienst(sieh):
    angekommen = []

    class Fremd(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            angekommen.append(self.path)
            self.send_response(200)
            self.send_header("Content-Length", "0")
            self.end_headers()
        do_POST = do_CONNECT = do_GET

        def log_message(self, *a):
            pass
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fremd)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    ort = f"127.0.0.1:{server.server_address[1]}"
    try:
        assert sieh(_eine("", f'<h1>Fremdes</h1><img src="http://{ort}/bild.png" alt="Bild"><script src="http://{ort}/x.js">'
                              f'</script><script type="module">navigator.sendBeacon("http://{ort}/b", "x"); new WebSocket('
                              f'"ws://{ort}/ws"); await fetch("http://{ort}/api");</script>')) == [], (
            "dass hier kein Netz ist, ist kein Fehler der Seite")
    finally:
        server.shutdown()
        server.server_close()
    assert angekommen == []


@BROWSER
def test_nach_dem_lauf_ist_nichts_mehr_da(tmp_path):
    with b.Browserblick(tmp_path) as blick:
        heim, lauf = Path(blick.heim), blick.lauf
        assert heim.is_dir() and lauf.poll() is None
        profil = (heim / "profil" / "user.js").read_text(encoding="utf-8")
    assert not heim.exists() and lauf.poll() is not None and blick.server is None
    for vorgabe in ('"network.proxy.failover_direct", false', '"layers.acceleration.disabled", true',
                    '"network.proxy.allow_hijacking_localhost", true', '"media.peerconnection.enabled", false'):
        assert vorgabe in profil


@BROWSER
@pytest.mark.skipif(os.name == "nt", reason="das Programm hier ist ein Skript für die Shell")
def test_ein_firefox_aus_einem_snap_bekommt_einen_ordner_den_er_sieht(tmp_path, monkeypatch):
    """Unter Ubuntu ist /usr/bin/firefox ein Skript, das den Snap ruft; der sieht weder /tmp noch einen anderen HOME."""
    echt, falsch = b.firefox(), tmp_path / "firefox"
    falsch.write_text(f'#!/bin/sh\n# exec /snap/bin/firefox\necho "$HOME $*" > "{tmp_path}/gerufen"\nexec "{echt}" "$@"\n',
                      encoding="utf-8")
    falsch.chmod(0o755)
    monkeypatch.setenv("HOME", str(tmp_path / "heim"))
    monkeypatch.setenv("WERKBANK_BROWSER", str(falsch))
    with b.Browserblick(tmp_path) as blick:
        ablage = tmp_path / "heim" / "snap" / "firefox" / "common"
        assert Path(blick.heim).parent == ablage
    gerufen = (tmp_path / "gerufen").read_text(encoding="utf-8")
    assert gerufen.startswith(f"{tmp_path / 'heim'} --headless ") and f"--profile {ablage}" in gerufen
    assert list(ablage.iterdir()) == []


@BROWSER
@pytest.mark.skipif(os.name == "nt", reason="ein harter Abbruch geht hier über ein Signal")
def test_wird_der_test_hart_beendet_schliesst_sich_der_browser_selbst(tmp_path):
    code = ("import sys, time; sys.path.insert(0, sys.argv[1]); import browserblick as b\n"
            "x = b.Browserblick(sys.argv[2]).__enter__(); print(x.lauf.pid, x.heim, flush=True); time.sleep(60)")
    lauf = subprocess.Popen([sys.executable, "-B", "-c", code, str(WERKBANK / "js"), str(tmp_path)], stdout=subprocess.PIPE,
                            text=True)
    pid, heim = lauf.stdout.readline().split()
    lauf.kill()
    lauf.wait()
    lauf.stdout.close()
    try:
        bis = time.monotonic() + 20
        while time.monotonic() < bis and _lebt(int(pid)):
            time.sleep(0.1)
        assert not _lebt(int(pid))
    finally:
        shutil.rmtree(heim, ignore_errors=True)


def _lebt(pid):
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    stat = Path(f"/proc/{pid}/stat")
    return not stat.is_file() or stat.read_text(encoding="utf-8", errors="replace").rpartition(")")[2].split()[0] != "Z"


# --- (4) im Projekt ---------------------------------------------------------------------------------------------------

def _projekt(wurzel, *kaputt, dateien=GUT):
    for name, text in _mit(dateien, kaputt).items():
        _schreibe(wurzel, f"src/{name}", text)
    _schreibe(wurzel, "package.json", '{"type": "module"}\n')
    _schreibe(wurzel, "werkbank.toml", '[techstack]\nstack = "js"\n')
    (wurzel / "tests").mkdir(exist_ok=True)
    for name in jsteile.BRUECKE + jsteile.BLICK:
        shutil.copy(WERKBANK / "js" / name, wurzel / "tests" / name)
    return wurzel


@pytest.fixture(autouse=True)
def _nur_src(monkeypatch):
    monkeypatch.delenv("TEAM_PRODUKTIVCODE", raising=False)
    monkeypatch.delenv("WERKBANK_BROWSER", raising=False)


# Art: (Titel, Dateien, was der Fund rät, [(Datei, alt, neu)]: genau dieser Rat, auf das kaputte Projekt angewandt)
RAT = {
    "breite": ("index.html: Auf dem Tablet und am PC sind „Brote“, „Kuchen“ und „Kontakt“ nicht zu erreichen",
               ["src/stil/style.css", "src/main.js", "src/index.html"],
               "@media (min-width: 700px) { #links[hidden] { display: flex !important; } }",
               [_stil("  #auf { display: none; }",
                      "  #auf { display: none; }\n  #links[hidden] { display: flex !important; }")]),
    "klein": ("index.html: Auf dem Handy ist die ganze Seite winzig", ["src/index.html"], b.VIEWPORT,
              [("index.html", '<meta charset="utf-8">', f'<meta charset="utf-8">{b.VIEWPORT}')]),
    "leiste": ("index.html: Auf dem Handy verdeckt .leiste dauernd einen großen Teil der Seite",
               ["src/stil/style.css", "src/index.html"], "(position: static) und erst in @media (min-width: 700px)",
               [_stil("position: sticky;", "position: static;")]),
    "verdeckt": ("index.html: „Guten Morgen“ liegt unter .leiste", ["src/stil/style.css", "src/index.html"],
                 "position: sticky statt fixed", [_stil("position: fixed; left: 0; right: 0;", "position: sticky;")]),
    "verdeckt-ende": ("index.html: „Impressum“ liegt unter #hoch", ["src/stil/style.css", "src/index.html"],
                      "unten so viel frei (padding-bottom)", [_stil("body { margin: 0;", "body { margin: 0; padding-bottom: 66px;")]),
    "durch": ("index.html: Der Text der Seite scheint durch .leiste", ["src/stil/style.css", "src/index.html"],
              "die Variable, die auch body nimmt", [_stil("position: sticky; top: 0;", "position: sticky; top: 0; "
                                                         "background: var(--grund);")]),
    "quer": ("index.html: Auf dem Handy ragt „Guten Morgen“ über den Rand", ["src/stil/style.css", "src/index.html"],
             "(max-width: 100%)", [_stil("width: 500px;", "max-width: 100%;")]),
    "wort": ("index.html: Auf dem Handy bricht „Guten“ mitten durch", ["src/stil/style.css", "src/index.html"],
             "Dazu steht im Stil hyphens: auto", [_stil("width: 4.5ch;", "width: 4.5ch; hyphens: auto;")]),
    "kontrast": ("index.html: „Guten Morgen“ ist kaum zu lesen", ["src/stil/style.css", "src/index.html"],
                 "mindestens 4,5 zu 1", [_stil("h1 { color: #bbb; }", "")]),
    "hell": ("index.html: Im dunklen Design bleibt .leiste hell", ["src/stil/style.css", "src/index.html"],
             "aus denselben Variablen wie die Seite",
             [_stil("background: #eee; color: #222; --akzent: #0b5c66;", "background: var(--grund);")]),
    "sprung": ("index.html: Ein Sprung zu „Brote“ und „Kuchen“ endet unter .leiste",
               ["src/stil/style.css", "src/index.html"], "html { scroll-padding-top: 68px; }",
               [_stil("body { margin: 0;", "html { scroll-padding-top: 68px; }\nbody { margin: 0;")]),
    "luecke": ("index.html: Am PC klafft unter .leiste eine Lücke", ["src/stil/style.css", "src/index.html"],
               "bekommt position: sticky (mit top: 0), und dieses padding-top entfällt",
               [_stil(" .leiste { position: fixed; left: 0; right: 0; } main { padding-top: 16rem; }", "")]),
    "luecke-doppelt": ("index.html: Am PC klafft unter .leiste eine Lücke", ["src/stil/style.css", "src/index.html"],
                       "was ihn ein zweites Mal frei hält, entfällt", [_stil(" main { padding-top: 12rem; }", "")]),
    "browser": ("index.html: Der Browser meldet beim Öffnen einen Fehler im Code: TypeError",
                ["src/main.js", "src/index.html"], "fängt ab, was fehlschlagen darf",
                [("main.js", '.insertAdjacentHTML("beforeend", "!").weg()', '.insertAdjacentHTML("beforeend", "!")')]),
}


def _gerichtet(wurzel, art):
    """Das kaputte Projekt mit genau dem Rat, den der Fund gibt."""
    gut = _projekt(wurzel, *FEHLER[art][0])
    for datei, alt, neu in RAT[art][3]:
        text = (gut / "src" / datei).read_text(encoding="utf-8")
        assert alt in text, alt
        (gut / "src" / datei).write_text(text.replace(alt, neu), encoding="utf-8")
    return gut


def _rot(monkeypatch, wurzel, test):
    """Ob der Test des Funds in diesem Projekt scheitert, hier ausgeführt und mit dem Browser dieser Datei."""
    monkeypatch.setitem(sys.modules, "browserblick", b)
    monkeypatch.setattr(b, "WURZEL", wurzel)
    b._saetze.cache_clear()
    raum = {}
    exec(compile(test, "test_hm7.py", "exec"), raum)
    lauf, = [f for name, f in raum.items() if name.startswith("test_")]
    try:
        lauf()
    except AssertionError:
        return True
    return False


@pytest.mark.usefixtures("geliehen")
@pytest.mark.parametrize("art", RAT)
def test_der_fund_sagt_wie_und_sein_test_wird_damit_gruen(tmp_path, monkeypatch, art):
    titel, dateien, rat, _ = RAT[art]
    schlecht = _projekt(tmp_path / "schlecht", *FEHLER[art][0])
    funde, satz = blickprobe.probe(schlecht, ["src/index.html"], {"src/index.html": ["src/main.js"]})
    p, = [seitenprobe.Panne(a, seite, was=was, dateien=wo) for a, seite, was, wo in funde]
    f = seitenprobe.fund(p)
    assert (p.art, seitenprobe.titel(p), p.dateien) == (art.split("-")[0], titel, dateien), p
    assert satz.startswith("im Browser "), satz
    assert f["titel"] == titel and f["Schweregrad"] == seitenprobe.ARTEN[p.art] and rat in f["Erwartung"][0], f
    assert "src/index.html im Browser öffnen, so breit wie " in f["Reproschritte"][0] and f["Realität"][0].endswith(".")
    test = seitenprobe.reproducer(p, "HM-7")
    assert test.startswith('"""Reproducer zu HM-7, geschrieben von der Seitenprobe des Kits (Kit-BL-777): ')
    assert max(map(len, test.splitlines())) <= 120 and brueckennamen.richten(test, schlecht) == (test, [])
    assert _rot(monkeypatch, schlecht, test) and not _rot(monkeypatch, _gerichtet(tmp_path / "gut", art), test)


@BROWSER
@pytest.mark.parametrize("art", ["breite", "browser"])
def test_die_ganze_probe_und_der_test_im_projekt(tmp_path, art):
    """Wie bei Harry und Frank: die Seitenprobe mit der Brücke, und pytest im Projekt mit dem Helfer von dort."""
    schlecht = _projekt(tmp_path / "schlecht", *FEHLER[art][0])
    pannen, satz = seitenprobe.probe(schlecht)
    p, = pannen
    assert (p.art, seitenprobe.titel(p)) == (art, RAT[art][0]) and " Ansichten, 1 Fehler" in satz, satz
    for ort, code in ((schlecht, 1), (_gerichtet(tmp_path / "gut", art), 0)):
        _schreibe(ort, "tests/test_hm7.py", seitenprobe.reproducer(p, "HM-7"))
        lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_hm7.py"],
                              cwd=ort, capture_output=True, text=True, check=False, encoding="utf-8")
        assert lauf.returncode == code and ("1 passed", "1 failed")[code] in lauf.stdout, (ort.name, lauf.stdout)
        assert not code or FEHLER[art][1][:16] in lauf.stdout, lauf.stdout


LISTE = {"index.html": f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">{b.VIEWPORT}<title>Einkauf</title>
<link rel="stylesheet" href="stil/style.css"></head>
<body><h1>Einkauf</h1><form><label>Ware <input id="ware" required></label><button>Eintragen</button></form><ul></ul>
<script type="module" src="main.js"></script></body></html>
""", "stil/style.css": "li { min-width: 500px; }\n", "main.js": """const waren = JSON.parse(localStorage.getItem("waren") || "[]");
const zeichne = () => document.querySelector("ul").replaceChildren(...waren.map((ware) => {
  const li = document.createElement("li");
  li.textContent = ware;
  return li;
}));
document.querySelector("form").addEventListener("submit", (ereignis) => {
  ereignis.preventDefault();
  const ware = document.getElementById("ware").value.trim();
  if (!ware) return;
  waren.push(ware);
  localStorage.setItem("waren", JSON.stringify(waren));
  zeichne();
});
zeichne();
"""}


@pytest.mark.usefixtures("geliehen")
def test_was_erst_mit_einem_eintrag_hinausragt_zeigt_auch_der_test(tmp_path, monkeypatch):
    """Eine leere Liste passt auf jedes Handy. Ohne den Eintrag wäre der Test für Frank von Anfang an grün."""
    wurzel = _projekt(tmp_path, dateien=LISTE)
    p, = seitenprobe.probe(wurzel)[0]
    assert (p.art, p.was[0].wahl) == ("quer", "li")
    assert "2. Etwas eintragen, das die Seite sich merkt, und sie neu laden" in seitenprobe.fund(p)["Reproschritte"]
    test = seitenprobe.reproducer(p, "HM-7")
    assert "GEMERKT = {\n    \"waren\": \"[" in test and "befunde(SEITE, \"quer\", speicher=GEMERKT) == []" in test
    assert _rot(monkeypatch, wurzel, test)
    _schreibe(wurzel, "src/stil/style.css", "li { max-width: 100%; overflow-wrap: anywhere; }\n")
    assert not _rot(monkeypatch, wurzel, test)


@pytest.mark.usefixtures("geliehen")
def test_bei_vielen_seiten_ist_nach_einer_minute_schluss(tmp_path, monkeypatch):
    wurzel = _projekt(tmp_path, OHNE_BREITE)
    monkeypatch.setattr(blickprobe, "ZEIT_S", -1)
    funde, satz = blickprobe.probe(wurzel, ["src/index.html"] * 2, {})
    assert funde == [] and satz == "im Browser 0 Ansichten (nach -1 s beendet, 2 Seiten nicht angesehen)"


@pytest.mark.usefixtures("geliehen")
def test_ein_knopf_der_nichts_tut_ist_ein_fund_und_nicht_zwei(tmp_path):
    """Die Brücke meldet den Knopf. Dass man das Menü nicht erreicht, ist dieselbe Ursache."""
    pannen, _ = seitenprobe.probe(_projekt(tmp_path, ("main.js", MAIN, 'document.getElementById("links");\n')))
    assert [p.art for p in pannen] == ["tot"]


@pytest.mark.usefixtures("geliehen")
def test_harry_meldet_es_und_nach_einem_frank_fix_faellt_es_auf(git_repo, capsys):
    """Im Feld machte der Frank-Fix die Schrift im Menü unsichtbar, und niemand sah nach."""
    _projekt(git_repo, OHNE_BREITE)
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _commit(git_repo, "kaskade 1")
    assert absturzprobe.harry(git_repo, "plans/team-kaskade-1-x.md") == 1
    aus = capsys.readouterr().out
    assert f"Fund HM-1: {RAT['breite'][0]}" in aus and "im Browser " in aus and "(Kit-BL-722)" in aus, aus
    test, = (git_repo / "plans/frank/hm-1/stufe-1/tests").glob("test_hm1_*.py")
    assert 'assert befunde(SEITE, "breite") == []' in test.read_text(encoding="utf-8")
    assert absturzprobe.harry(git_repo, "plans/team-kaskade-1-x.md") == 0, "steht schon im Beutebuch"
    capsys.readouterr()
    _schreibe(git_repo, "src/stil/style.css", _mit(GUT, [DURCHSICHTIG])["stil/style.css"])
    _commit(git_repo, "fix(uat)")
    gerufen = []

    def beheben(wurzel, hm):
        gerufen.append(hm)
        _schreibe(wurzel, "src/stil/style.css", STIL)
        _commit(wurzel, "fix")
        return 0, "", "erledigt (x)"
    assert absturzprobe.nach_fix(git_repo, beheben) == (["HM-2"], True) and gerufen == ["HM-2"]
    aus = capsys.readouterr().out
    assert "Nach dem Fix bedient das Kit jede Seite: Seitenprobe: " in aus and "„Brote“ ist kaum zu lesen" in aus, aus


@pytest.mark.usefixtures("geliehen")
def test_im_plan_geht_es_an_die_stufe_mit_dem_stil(tmp_path, capsys):
    """Bevor etwas gebaut ist, stehen die Vorlagen aller Stufen in der Kopie; das Projekt selbst ist noch leer."""
    wurzel = _projekt(tmp_path)
    schnitt, texte = [], []
    for nr, (name, inhalt) in enumerate(_mit(GUT, [OHNE_BREITE]).items(), 1):
        (wurzel / "src" / name).unlink()
        schnitt.append({"nr": nr, "titel": name, "datei": f"src/{name}", "neu": True, "funktionen": [], "inhalt": "x"})
        texte.append(f"**Umsetzung:** neu\n\n```{Path(name).suffix[1:]}\n{inhalt}```\n")
    offen = planer._app_proben(wurzel, schnitt, texte, "js")
    assert [(i, seitenprobe.titel(p)) for i, p in offen] == [(1, RAT["breite"][0])], capsys.readouterr().err
    auftrag = planer.BROWSER_VORAB.replace("{funde}", planer._app_fund(offen[0][1]))
    assert "in der Breite von Handy, Tablet und PC angesehen" in auftrag and RAT["breite"][2] in auftrag


def test_der_helfer_gehoert_dem_kit(tmp_path):
    """Er ist weder Code des Programms noch ein Test, den jemand ändert, und ein Test am alten Stand findet ihn."""
    wurzel = _projekt(tmp_path)
    assert {f"tests/{n}" for n in jsteile.BLICK} <= set(doppel.bruecke_heute(wurzel))
    quellen = {n: (WERKBANK / n).read_text(encoding="utf-8") for n in ("ordnen.py", "aufbau_sprachen.py")}
    assert "jsteile.BRUECKE + jsteile.BLICK" in quellen["ordnen.py"] and '"browserblick.py"' in quellen["aufbau_sprachen.py"]
    was = [b.Befund("quer", "x", name="Korn", mehr={"ab": 768})]
    p = seitenprobe.Panne("quer", "src/index.html", was=was, dateien=["x"])
    assert axel.fehlende_namen(wurzel, seitenprobe.reproducer(p, "HM-7")) == []


# --- (5) ohne Browser hält nichts an ----------------------------------------------------------------------------------

@pytest.mark.parametrize("fall, satz", [
    ("aus", "nicht im Browser angesehen, Firefox fehlt, kein Fehler"),
    ("ohne Helfer", "nicht im Browser angesehen, tests/browserblick.py fehlt (das nächste Update legt es hin), kein Fehler"),
    ("stumm", "nicht im Browser angesehen, Firefox antwortet nach 1 s nicht, kein Fehler"),
    ("endet", "nicht im Browser angesehen, Firefox startet und endet gleich wieder, kein Fehler")])
def test_ohne_browser_sagt_der_satz_dass_niemand_hinsah(tmp_path, monkeypatch, fall, satz):
    wurzel = _projekt(tmp_path / "p", OHNE_BREITE)
    if fall == "ohne Helfer":
        (wurzel / "tests" / "browserblick.py").unlink()
    elif fall == "aus":
        monkeypatch.setenv("WERKBANK_BROWSER", "aus")
    elif os.name == "nt":
        pytest.skip("das Programm hier ist ein Skript für die Shell")
    else:
        monkeypatch.setattr(b, "START_S", 1)
        falsch = tmp_path / "firefox"
        falsch.write_text("#!/bin/sh\n" + ("exec sleep 30\n" if fall == "stumm" else "exit 1\n"), encoding="utf-8")
        falsch.chmod(0o755)
        monkeypatch.setenv("WERKBANK_BROWSER", str(falsch))
    pannen, text = seitenprobe.probe(wurzel)
    assert pannen == [] and text.endswith(satz), text


def test_ohne_browser_ueberspringt_sich_der_test_im_projekt(tmp_path):
    wurzel = _projekt(tmp_path)
    _schreibe(wurzel, "tests/test_hm7.py", 'from browserblick import befunde, braucht_browser\n\n\n@braucht_browser\n'
              'def test_x():\n    assert befunde("src/index.html") == []\n')
    lauf = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_hm7.py"],
                          cwd=wurzel, capture_output=True, text=True, check=False, encoding="utf-8",
                          env={**os.environ, "WERKBANK_BROWSER": "aus"})
    assert lauf.returncode == 0 and "1 skipped" in lauf.stdout, lauf.stdout


def test_die_karte_zeigt_eine_seite_die_in_jeder_breite_gut_ist(sieh):
    """Das Modell schreibt seinen Stil nach der Karte; ihr Beispiel hält darum, was der Blick verlangt."""
    text = (WERKBANK / "wissen" / "js" / "css.md").read_text(encoding="utf-8")
    assert bauauftrag.schaetze(text) <= 1500 and "Kit-BL-777" in text
    stil, = re.findall(r"```css\n(.*?)```", text, re.DOTALL)
    kopf = re.search(r'<header\s+class="kopf">.*?</header>', text, re.DOTALL).group(0).replace("…", VERWEISE)
    brett = '<div class="brett">' + '<button type="button" class="zelle" aria-label="Feld"></button>' * 64 + "</div>"
    seite = _eine(stil, f"{kopf}<main><h1>Reversi</h1>{brett}{TEILE}</main><script>document.querySelector('.auf').onclick ="
                  " () => document.querySelector('.links').toggleAttribute('hidden')</script>")
    assert "\n[hidden] {\n  display: none !important;" in stil and "position: sticky" in stil
    assert sieh(seite) == []
