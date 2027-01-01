"""Skizze H, Welle S131 (Kit-BL-802): Wissen aus MDN, denn der Browser ist hier Framework und Engine.

DER ANLASS (2027-01-01)
    Der Owner, wörtlich: „Als nächstes brauche ich ein Wissensmodul für MDN, als Ergänzung für das Web development, da
    wir ja nur den Browser als Framework und Engine verwenden wollen.“ Die Karten für JavaScript sagen, wie das Projekt
    programmiert; was der Browser schon mitbringt, sagten sie kaum, und das Modell baute es von Hand nach.

WAS HIER GEPRUEFT WIRD
    (1) Jedes Beispiel tut, was seine Karte verspricht: im echten Firefox, am Handy und am PC, und in der Brücke, mit der
        die Tests eines Projekts laufen. Der Code steht nur in der Karte; die Probe hier ruft ihn.
    (2) Eine Stufe bekommt höchstens eine Karte aus web, und nur, wenn sie davon handelt; sie nimmt den letzten der drei
        Plätze, und die Grenze an Token bleibt.
    (3) Die Brücke kennt popover: popovertarget, showPopover und der Text, den der Mensch nicht sieht, solange es zu ist.
"""
import itertools
import json
import queue
import re

import pytest

import bauauftrag
import blickprobe
import planer
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
import wege
import wissen
from test_bl722_s105_das_kit_bedient_die_seite import _projekt, _schreibe

pytestmark = s77.NODE
b = blickprobe.blick()
KARTEN = [k.datei[:-3] for k in wissen.index("web")]
STIL = """:root { --grund: #ffffff; --schrift: #222222; --fehler: #b3261e; }
[hidden] { display: none !important; }
body { margin: 0; }
"""
VORN = """const $ = (wahl) => document.querySelector(wahl);
const gemeldet = [];
const pruefe = (stimmt, was) => { if (!stimmt) gemeldet.push(was); };
const pause = (ms) => new Promise((fertig) => { setTimeout(fertig, ms); });
"""
HINTEN = """
document.body.dataset.ergebnis = gemeldet.join(" | ") || "gut";
if (ECHT) await fetch("/ergebnis", { method: "POST", body: document.body.dataset.ergebnis });
"""
# Je Karte: was die Seite dazu braucht, Dateien daneben, und die Probe. ECHT ist im Firefox wahr, in der Brücke nicht.
PROBEN = {
    "aufklappen": ("", {}, """
import { frageVorher } from "./oberflaeche/rueckfrage.js";
let geleert = 0;
const dialog = $("#rueckfrage");
frageVorher($("#leeren"), dialog, () => { geleert += 1; });
for (const [wert, danach] of [["nein", 0], ["ja", 1]]) {
  $("#leeren").click();
  pruefe(dialog.open, `der Dialog geht auf (${wert})`);
  dialog.querySelector(`[value=${wert}]`).click();
  await pause(50);
  pruefe(!dialog.open && geleert === danach, `nach ${wert} ist er zu, geleert wurde ${geleert}-mal`);
}
$("#leeren").click();
dialog.close();
await pause(50);
pruefe(geleert === 1, "schließen ohne Antwort nach einem Ja leert nicht noch einmal");
const [erste, zweite] = document.querySelectorAll("details");
erste.querySelector("summary").click();
await pause(50);
pruefe(erste.open, "die erste Antwort geht auf");
zweite.querySelector("summary").click();
await pause(50);
pruefe(!erste.open && zweite.open, "nur eine Antwort ist offen");
const auswahl = $("#sortieren");
pruefe(!auswahl.matches(":popover-open"), "die Auswahl ist am Anfang zu");
$("[popovertarget]").click();
pruefe(auswahl.matches(":popover-open"), "der Knopf öffnet sie");
$("[popovertarget]").click();
pruefe(!auswahl.matches(":popover-open"), "und schließt sie");
// Welle S132 (Kit-BL-806): In der Probe schloss ein Klick auf den Innenrand das Fenster
const { schliesseDaneben } = await import("./oberflaeche/fenster.js");
schliesseDaneben(dialog);
const klick = (ziel, x, y) => ziel.dispatchEvent(new MouseEvent("click", { bubbles: true, clientX: x, clientY: y }));
dialog.showModal();
const rand = dialog.getBoundingClientRect();
if (ECHT) {
  klick(dialog, rand.left + 4, (rand.top + rand.bottom) / 2);
  pruefe(dialog.open, "ein Klick auf den Innenrand lässt das Fenster offen");
}
klick(dialog.querySelector("p"), 0, 0);
pruefe(dialog.open, "ein Klick auf den Text auch");
klick(dialog, rand.left - 4, rand.top - 4);
pruefe(!dialog.open, "ein Klick daneben schließt es");
"""),
    "formular": ("", {}, """
import { hoereAufFormular } from "./oberflaeche/formular.js";
const form = $("#neu");
const eintraege = [];
hoereAufFormular(form, (eintrag) => eintraege.push(eintrag));
const schreibe = (wahl, wert) => {
  $(wahl).value = wert;
  $(wahl).dispatchEvent(new Event("input", { bubbles: true }));
};
const ab = () => form.querySelector("button").click();
const saetze = () => [...document.querySelectorAll(".fehler")].map((e) => e.textContent).join("|");
pruefe(saetze() === "|", "am Anfang steht keine Meldung da");
ab();
pruefe(eintraege.length === 0 && saetze() === "Der Titel fehlt.|", `leer geht es nicht ab: ${saetze()}`);
pruefe(document.activeElement === $("#titel"), "der Fokus steht im falschen Feld");
schreibe("#titel", "   ");
schreibe("#anzahl", "100");
ab();
pruefe(eintraege.length === 0 && saetze() === "Der Titel fehlt.|Die Anzahl ist eine Zahl von 1 bis 99.", saetze());
schreibe("#titel", " Strom ");
schreibe("#anzahl", "2");
ab();
pruefe(JSON.stringify(eintraege) === '[{"titel":"Strom","anzahl":2,"faellig":null}]', JSON.stringify(eintraege));
pruefe(saetze() === "|" && $("#titel").value === "" && $("#anzahl").value === "1", "danach ist es wie am Anfang");
"""),
    "raster": ("""<div class="seite"><h1>Donaudampfschifffahrtsgesellschaftskapitän</h1>
<div class="karten" id="allein"><div class="karte"><div class="karte-inhalt"><b>Eins</b><p>Text</p></div></div></div>
<div class="karten" id="vier">{vier}</div>
<div class="knoepfe">{knoepfe}</div></div>""".format(
        vier='<div class="karte"><div class="karte-inhalt"><b>Titel</b><p>Text</p></div></div>' * 4,
        knoepfe="<button>Ein Knopf mit Text</button>" * 5), {}, """
if (ECHT) {
  const breite = (e) => e.getBoundingClientRect().width;
  pruefe(Math.abs(breite($("#allein .karte")) - breite($("#allein"))) < 1, "eine Karte allein füllt die ganze Breite");
  const spalten = new Set([...document.querySelectorAll("#vier .karte")].map((e) => Math.round(e.getBoundingClientRect().x)));
  pruefe(innerWidth < 500 ? spalten.size === 1 : spalten.size >= 3, `${spalten.size} Spalten bei ${innerWidth} Pixeln`);
  pruefe(document.documentElement.scrollWidth <= innerWidth, "nichts ragt hinaus");
  const innen = getComputedStyle($("#allein .karte-inhalt")).display;
  pruefe(innen === (innerWidth < 500 ? "block" : "grid"), `der Inhalt richtet sich nach der Karte: ${innen}`);
}
"""),
    "design": ('<div class="karte"><a href="#x">Verweis</a></div>', {}, """
import { schalteUm, zeigeDesign } from "./oberflaeche/design.js";
const grund = () => getComputedStyle(document.body).backgroundColor;
const wurzel = document.documentElement;
if (ECHT) pruefe(grund() === "rgb(255, 255, 255)", `hell: ${grund()}`);
const geraet = (dunkel) => { globalThis.matchMedia = () => ({ matches: dunkel }); };
localStorage.removeItem("design");
geraet(false);
zeigeDesign(wurzel, localStorage);
pruefe(wurzel.dataset.design === undefined, "ohne Wahl gilt das Gerät");
schalteUm(wurzel, localStorage);
pruefe(wurzel.dataset.design === "dunkel", "am hellen Gerät macht der erste Klick dunkel");
if (ECHT) pruefe(grund() === "rgb(27, 27, 29)", `dunkel: ${grund()}`);
schalteUm(wurzel, localStorage);
pruefe(wurzel.dataset.design === "hell", "der zweite macht hell");
if (ECHT) pruefe(grund() === "rgb(255, 255, 255)", `wieder hell: ${grund()}`);
delete wurzel.dataset.design;
zeigeDesign(wurzel, localStorage);
pruefe(wurzel.dataset.design === "hell", "beim nächsten Öffnen gilt die letzte Wahl");
delete wurzel.dataset.design;
geraet(true);
schalteUm(wurzel, localStorage);
pruefe(wurzel.dataset.design === "hell", "am dunklen Gerät macht der erste Klick hell");
localStorage.removeItem("design");
"""),
    "bewegung": ('<p class="hinweis" hidden>Gespeichert</p><p class="laedt">Lädt</p>', {}, """
import { wackle, wechsle } from "./oberflaeche/bewegung.js";
let gezeichnet = 0;
wechsle(document, () => { gezeichnet += 1; });
await pause(400);
pruefe(gezeichnet === 1, `die neue Ansicht ist ${gezeichnet}-mal gezeichnet`);
const hinweis = $(".hinweis");
hinweis.hidden = false;
wackle(hinweis);
await pause(400);
if (ECHT) {
  const wert = (name) => getComputedStyle(hinweis)[name];
  pruefe(wert("opacity") === "1" && wert("display") === "block", "nach dem Erscheinen steht er da");
  hinweis.hidden = true;
  await pause(20);
  pruefe(wert("display") === "none", "verborgen ist er sofort weg");
  document.adoptedStyleSheets = [];  // der Blick schaltet beim Messen jede Bewegung ab
  await pause(50);
  hinweis.hidden = false;
  await pause(60);
  pruefe(Number(wert("opacity")) < 1, `er blendet ein: ${wert("opacity")}`);
  await pause(400);
  pruefe(wert("opacity") === "1", `und steht dann da: ${wert("opacity")}`);
}
"""),
    "ansichten": ("", {}, """
import { ansichtAus } from "./logik/adresse.js";
import { starteWege } from "./oberflaeche/wege.js";
pruefe(JSON.stringify(ansichtAus("#/eintrag/7")) === '{"name":"eintrag","id":"7"}', "die Adresse mit Nummer");
pruefe(ansichtAus("#/quatsch").name === "liste" && ansichtAus("").name === "liste", "Unbekanntes führt zur ersten");
const je = (titel) => ({ titel, zeichne: (wo, id) => { wo.textContent = `Hier steht: ${titel} ${id ?? ""}`.trim(); } });
starteWege(document, window, { liste: je("Liste"), eintrag: je("Eintrag"), hilfe: je("Hilfe") });
pruefe($("#titel").textContent === "Liste" && document.title === "Liste", "am Anfang die Liste");
$('#menue a[href="#/hilfe"]').click();
await pause(100);
pruefe($("#inhalt").textContent === "Hier steht: Hilfe", $("#inhalt").textContent);
pruefe($("#menue [aria-current]").textContent === "Hilfe", "der Verweis im Menü ist markiert");
pruefe(document.activeElement === $("#titel"), "der Fokus steht auf der Überschrift");
history.back();
await pause(200);
pruefe($("#titel").textContent === "Liste", `Zurück führt zur Liste: ${$("#titel").textContent}`);
"""),
    "bausteine": ("", {}, """
import { hoereAufListe, zeigeListe } from "./oberflaeche/karte.js";
const weg = [];
const liste = $("#liste");
hoereAufListe(liste, (id) => weg.push(id));
zeigeListe([{ id: 1, titel: "Miete <b>", datum: "31.12.2026" }, { id: 2, titel: "Strom", datum: "" }], liste, document);
pruefe(liste.children.length === 2, `${liste.children.length} Karten`);
pruefe(liste.querySelector(".karte-titel").textContent === "Miete <b>", "der Text bleibt Text");
pruefe(document.querySelectorAll(".karte").length === 2, "die Vorlage zählt nicht mit");
liste.querySelectorAll(".karte-weg")[1].click();
pruefe(weg.join() === "2", `gemeldet: ${weg.join()}`);
"""),
    "holen": ('<p id="stand" role="status"></p><ul id="liste"></ul><button type="button" id="nochmal" hidden>Nochmal</button>',
              {"daten/orte.json": '[{"name": "Kiel"}, {"name": "Köln"}]', "daten/falsch.json": '{"a": 1}'}, """
import { holeOrte } from "./daten/orte.js";
import { zeigeOrte } from "./oberflaeche/orte.js";
const zeige = (adresse) => zeigeOrte(() => holeOrte(adresse), $("#liste"), $("#stand"), $("#nochmal"), document);
const geht = zeige("daten/orte.json");
pruefe($("#stand").textContent === "Orte werden geladen …", "während es lädt, steht es da");
await geht;
pruefe($("#liste").children.length === 2 && $("#stand").textContent === "", "die Orte stehen da");
await zeige("daten/fehlt.json");
pruefe($("#stand").textContent === "Die Orte ließen sich nicht laden (404).", $("#stand").textContent);
pruefe(!$("#nochmal").hidden, "der Knopf für noch einmal ist da");
await zeige("daten/falsch.json");
pruefe($("#stand").textContent === "Die Datei mit den Orten ist beschädigt.", $("#stand").textContent);
"""),
    "dateien": ("", {}, """
import { alsCsv, ausCsv } from "./logik/csv.js";
import { hoereAufDatei, lade } from "./oberflaeche/datei.js";
const liste = [{ titel: "Miete", betrag: 712.5 }, { titel: "Äpfel", betrag: 3 }];
pruefe(alsCsv(liste).includes("Miete;712,5"), alsCsv(liste));
pruefe(JSON.stringify(ausCsv(alsCsv(liste))) === JSON.stringify(liste), "hin und zurück ist es dasselbe");
let satz = "";
try { ausCsv("Titel;Betrag\\nMiete;viel"); } catch (fehler) { satz = fehler.message; }
pruefe(satz === "Zeile 2 ist nicht lesbar: Miete;viel", satz);
const gelesen = [];
hoereAufDatei($("#datei"), (text) => gelesen.push(text));
if (ECHT) {
  const korb = new DataTransfer();
  korb.items.add(new File(["a;1"], "liste.csv"));
  $("#datei").files = korb.files;
}
$("#datei").dispatchEvent(new Event("change"));
await pause(100);
if (ECHT) pruefe(gelesen.join() === "a;1" && $("#datei").value === "", `gelesen: ${gelesen.join()}`);
lade("liste.csv", alsCsv(liste), document);
await pause(50);
"""),
    "bilder": ('<svg id="balken" width="36" height="100"></svg>', {"bilder/hof.webp": ""}, """
import { zeichneBalken } from "./oberflaeche/balken.js";
const flaeche = $("#balken");
zeichneBalken([1, 2, 4], flaeche, document);
pruefe(flaeche.children.length === 3, `${flaeche.children.length} Balken`);
pruefe(flaeche.lastElementChild.getAttribute("height") === "100", "der höchste füllt die Fläche");
if (ECHT) {
  pruefe(Math.round(flaeche.lastElementChild.getBoundingClientRect().height) === 100, "und ist zu sehen");
  const symbol = $(".symbol").getBoundingClientRect();
  pruefe(symbol.width > 10 && symbol.height > 10, `das Symbol ist ${symbol.width} mal ${symbol.height}`);
  pruefe(document.documentElement.scrollWidth <= innerWidth, "das Bild ragt nicht hinaus");
}
"""),
    "spielschleife": ('<div id="ball"></div><p id="stand"></p>', {}, """
import { BREITE, anfang, schritt } from "./logik/ball.js";
import { starteSchleife } from "./oberflaeche/schleife.js";
import { starte } from "./oberflaeche/spiel.js";
const nahe = (a, b, um) => Math.abs(a - b) <= um;
pruefe(nahe(schritt(anfang(), {}, 1 / 60).x, 22, 0.001), "ein Schritt sind zwei Pixel");
const rand = schritt({ x: BREITE - 1, richtung: 1, punkte: 0 }, {}, 1 / 60);
pruefe(rand.x === BREITE && rand.richtung === -1 && rand.punkte === 1, JSON.stringify(rand));
let schritte = 0;
let bilder = 0;
const halte = starteSchleife(() => { schritte += 1; }, () => { bilder += 1; });
await pause(500);
halte();
const davor = bilder;
pruefe(nahe(schritte, 29, ECHT ? 8 : 2), `${schritte} Schritte in einer halben Sekunde`);
await pause(100);
pruefe(bilder === davor, "angehalten ist angehalten");
starte($("#ball"), $("#stand"), document);
await pause(200);
pruefe(parseFloat($("#ball").style.getPropertyValue("--x")) > 30, $("#ball").style.getPropertyValue("--x"));
pruefe($("#stand").textContent === "Punkte: 0", $("#stand").textContent);
"""),
    "zeichenflaeche": ("", {}, """
import { beruehrt } from "./logik/treffer.js";
import { farbenAus, macheStift, zeichne } from "./oberflaeche/feld.js";
pruefe(beruehrt({ x: 0, y: 0, r: 5 }, { x: 10, y: 0, r: 5 }), "zwei Kreise, die sich gerade berühren");
pruefe(!beruehrt({ x: 0, y: 0, r: 5 }, { x: 11, y: 0, r: 5 }), "und zwei, die es nicht tun");
const flaeche = $("#feld");
const stift = macheStift(flaeche);
zeichne({ ziele: [{ x: 250, y: 60, r: 10, art: "ziel" }], spieler: { x: 50, y: 100, r: 20, art: "spieler" } },
  stift, farbenAus(flaeche));
if (ECHT) {
  const farbe = (x, y) => [...stift.getImageData(x * devicePixelRatio, y * devicePixelRatio, 1, 1).data].join();
  pruefe(farbe(50, 100) === "11,92,102,255", `der Spieler: ${farbe(50, 100)}`);
  pruefe(farbe(250, 60) === "179,38,30,255", `das Ziel: ${farbe(250, 60)}`);
  pruefe(farbe(150, 200) === "0,0,0,0", "daneben ist nichts");
  const { width, height } = flaeche.getBoundingClientRect();
  pruefe(Math.abs(width / height - 4 / 3) < 0.03, `${width} mal ${height}`);
}
"""),
    "steuerung": ('<div id="griff" class="griff"></div>', {}, """
import { eingabeAus } from "./logik/eingabe.js";
import { hoereAufTasten, hoereAufZiehen } from "./oberflaeche/tasten.js";
pruefe(JSON.stringify(eingabeAus(["ArrowLeft", "Space"])) === '{"x":-1,"schuss":true}', "links und Schuss");
pruefe(eingabeAus(["ArrowLeft", "KeyD"]).x === 0, "links und rechts heben sich auf");
const unten = hoereAufTasten(document, window);
const taste = (art, code) => {
  const ereignis = new KeyboardEvent(art, { code, key: code, bubbles: true, cancelable: true });
  document.body.dispatchEvent(ereignis);
  return ereignis.defaultPrevented;
};
pruefe(taste("keydown", "ArrowLeft") && !taste("keydown", "Tab"), "nur die Tasten des Spiels hält es auf");
pruefe(unten().join() === "ArrowLeft", unten().join());
taste("keyup", "ArrowLeft");
pruefe(unten().length === 0, "losgelassen");
taste("keydown", "Space");
window.dispatchEvent(new Event("blur"));
pruefe(unten().length === 0, "ohne Fokus ist keine unten");
const griff = $("#griff");
const zuege = [];
griff.setPointerCapture = () => {};  // ein erfundener Finger lässt sich nicht festhalten
hoereAufZiehen(griff, (x, y) => zuege.push(`${x} ${y}`));
const finger = (art, clientX, clientY) => griff.dispatchEvent(new PointerEvent(art, { clientX, clientY, pointerId: 1 }));
finger("pointermove", 5, 5);
finger("pointerdown", 10, 10);
finger("pointermove", 30, 5);
finger("pointerup", 30, 5);
finger("pointermove", 90, 90);
pruefe(zuege.join() === "20 -5", zuege.join());
"""),
    "ton": ("", {}, """
import { macheTon, spiele } from "./oberflaeche/ton.js";
const verlangt = [];
const ton = macheTon($("#ton"), (name) => verlangt.push(name));
ton("treffer");
$("#ton").click();
ton("vorbei");
pruefe(verlangt.join() === "treffer", verlangt.join());
pruefe($("#ton").getAttribute("aria-pressed") === "false", "der Knopf zeigt, dass der Ton aus ist");
spiele("treffer");
spiele("vorbei");
"""),
    "bedienbar": ('<h2 id="kopf" tabindex="-1">Liste</h2><ul id="zeilen"><li><button>1</button></li><li><button>2</button>'
                  '</li></ul>', {}, """
import { klappeAuf, loescheZeile } from "./oberflaeche/bedienung.js";
klappeAuf($("#mehr"), $("#termine"));
$("#mehr").click();
pruefe(!$("#termine").hidden && $("#mehr").getAttribute("aria-expanded") === "true", "aufgeklappt");
$("#mehr").click();
pruefe($("#termine").hidden && $("#mehr").getAttribute("aria-expanded") === "false", "zugeklappt");
loescheZeile($("#zeilen li"), $("#kopf"));
pruefe(document.activeElement.textContent === "2", "der Fokus geht zur nächsten Zeile");
loescheZeile($("#zeilen li"), $("#kopf"));
pruefe(document.activeElement === $("#kopf"), "und nach der letzten zur Überschrift");
if (ECHT) {
  const sprung = $(".sprung");
  pruefe(sprung.getBoundingClientRect().right < 0, "der Verweis zum Inhalt ist nicht zu sehen");
  sprung.focus();
  const { left } = sprung.getBoundingClientRect();
  pruefe(left >= 0 || !sprung.matches(":focus"), `mit dem Fokus schon: ${left}, ${document.hasFocus()}`);
  if (!sprung.matches(":focus")) document.body.dataset.ohneFokus = "ja";
}
"""),
}


def _seite(ordner, karte, echt):
    """Legt die Beispiele der Karte als Seite an: jedes JavaScript unter dem Pfad, den seine erste Zeile nennt, das HTML
    in den body, das CSS in den Stil, dazu die Probe."""
    dazu, dateien, probe = PROBEN[karte]
    koerper, stil = [], [STIL]
    for zaun, code in wissen.codebloecke((wissen.ORDNER / "web" / f"{karte}.md").read_text(encoding="utf-8")):
        if zaun == "html":
            koerper.append(code)
        elif zaun == "css":
            stil.append(code)
        else:
            pfad = re.match(r"// ([\w/]+\.js): \S", code)
            assert pfad, f"{karte}: die erste Zeile nennt die Datei und wozu sie da ist: {code.splitlines()[0]}"
            _schreibe(ordner, pfad[1], code)
    _schreibe(ordner, "index.html", f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">{b.VIEWPORT}<title>Probe</title>
<link rel="stylesheet" href="stil/style.css"></head><body>
{"".join(koerper)}{dazu}
<script type="module" src="probe.js"></script></body></html>
""")
    _schreibe(ordner, "stil/style.css", "\n".join(stil))
    importe = "".join(z + "\n" for z in probe.splitlines() if z.startswith("import "))
    rest = "\n".join(z for z in probe.splitlines() if not z.startswith("import "))
    _schreibe(ordner, "probe.js", f"{importe}const ECHT = {json.dumps(echt)};\n{VORN}{rest}{HINTEN}")
    for name, inhalt in dateien.items():
        _schreibe(ordner, name, inhalt)


# --- (1) jedes Beispiel tut, was die Karte verspricht ----------------------------------------------------------------

def test_jede_karte_hat_ihre_probe():
    assert sorted(PROBEN) == sorted(KARTEN)


@pytest.mark.parametrize("karte", KARTEN)
def test_das_beispiel_laeuft_in_der_bruecke(tmp_path, karte):
    _seite(_projekt(tmp_path) / "src", karte, False)
    bruecke = s77._bruecke(tmp_path)
    lauf = bruecke.im_seite("src/index.html", ereignisse=[bruecke.warte(50)] * 60)
    assert lauf.finde("body")["daten"].get("ergebnis") == "gut", lauf.konsole


@pytest.fixture(scope="module")
def firefox(tmp_path_factory):
    """Ein Firefox für alle Karten; was die Probe meldet, schickt sie an /ergebnis."""
    if not b.firefox():
        pytest.skip("Firefox fehlt")
    ort = tmp_path_factory.mktemp("web")
    for karte in KARTEN:
        _seite(ort / karte, karte, True)
    ergebnisse, davor = queue.Queue(), b._Antwort

    class Antwort(davor):
        def do_POST(self):
            if self._weg() != "/ergebnis":
                return super().do_POST()
            ergebnisse.put(self.rfile.read(int(self.headers["Content-Length"])).decode())
            return self._schicke(200)
    b._Antwort = Antwort
    try:
        with b.Browserblick(ort) as blick:
            yield blick, ergebnisse
    finally:
        b._Antwort = davor


@pytest.mark.parametrize("breite", (b.HANDY, b.PC))
@pytest.mark.parametrize("karte", KARTEN)
def test_das_beispiel_laeuft_im_echten_browser(firefox, karte, breite):
    blick, ergebnisse = firefox
    while not ergebnisse.empty():
        ergebnisse.get()
    fehler = blick.ansicht(f"{karte}/index.html", breite)["fehler"]
    assert fehler == [], fehler
    try:
        assert ergebnisse.get(timeout=10) == "gut"
    except queue.Empty:
        pytest.fail("die Probe meldet nichts")


# --- (2) welche Stufe welche Karte bekommt ---------------------------------------------------------------------------

JS = wege.SPRACHEN["js"]


def _stufe(titel, datei="src/oberflaeche/ansicht.js", inhalt="", nr=1):
    return {"nr": nr, "titel": titel, "datei": datei, "neu": True, "funktionen": [], "inhalt": inhalt}


def _gewaehlt(stufe, sprache=JS, auftrag=""):
    return [k.datei[:-3] for k, _ in planer._browser({"sprache": sprache, "text": auftrag}, stufe)]


@pytest.mark.parametrize("titel, inhalt, karte", [
    ("Rückfrage vor dem Löschen", "ein Dialog fragt nach", "aufklappen"),
    ("Formular für einen Eintrag", "Titel und Betrag, beides Pflichtfeld", "formular"),
    ("Spielschleife", "ruft schritt und zeichne", "spielschleife"),
    ("Steuerung", "Pfeiltasten und Leertaste", "steuerung"),
    ("Ansichten wechseln", "Liste und Hilfe über die Adresse", "ansichten"),
    ("Liste als CSV herunterladen", "", "dateien"),
    ("Seite: Menü-Klappe im HTML", "ein Knopf öffnet sie", "aufklappen"),
    ("Zwei Design-Sätze im Stil", "einer hell, einer dunkel", "design"),
    ("Mobile-First-Stil", "", "raster"),
    ("Seite mit allen Abschnitten", "Kopf, Leistungen, Kontakt, Fuß", "bedienbar"),
])
def test_eine_stufe_bekommt_was_der_browser_dafuer_mitbringt(titel, inhalt, karte):
    assert _gewaehlt(_stufe(titel, inhalt=inhalt)) == [karte]


@pytest.mark.parametrize("karte, titel", [
    ("aufklappen", ("Fenster öffnen und schließen", "Popup beim ersten Besuch", "Pop-up mit Hinweis", "Hamburger-Menü",
                    "Akkordeon für häufige Fragen", "Dropdown in der Leiste")),
    ("formular", ("Kontaktformular verdrahten", "Anmeldeformular prüfen", "Textfeld und Knopf", "Pflichtangaben melden",
                  "Auswahlliste für die Kategorie")),
    ("raster", ("Kacheln auf der Startseite", "Zweispaltig am PC", "Layout fürs Handy")),
    ("design", ("Dark Mode", "Darkmode umschalten", "Heller und dunkler Modus", "Nachtmodus")),
    ("bewegung", ("Sanftes Einblenden",)), ("ansichten", ("Reiter für Woche und Monat", "Zurück-Taste des Browsers")),
    ("dateien", ("Link kopieren", "Datei einlesen")), ("bilder", ("Icons in der Leiste", "Balkendiagramm")),
    ("ton", ("Soundeffekte",)),
])
def test_auch_ein_titel_aus_dem_alltag(karte, titel):
    """Welle S132 (Kit-BL-806): Die Stichworte kannten die Fachwörter; ein Mensch schreibt „Popup“ und „Nachtmodus“."""
    assert [_gewaehlt(_stufe(t)) for t in titel] == [[karte]] * len(titel)


@pytest.mark.parametrize("titel, inhalt", [
    ("Züge prüfen", "gueltigeZuege(zustand) liefert alle Felder, auf denen der Spieler setzen darf"),
    ("Punkte zählen", "zaehle(zustand) liefert die Steine je Farbe"),
    ("Spielstand speichern", "laden und speichern in localStorage"),
    # Wörter, die ein zu kurzes Stichwort träfe: form und Format, Bild und Bildschirm, Tempo und temporär, Import
    ("Beträge formatieren", "exportiert formatiere(cent) in einem festen Format, main.js importiert es"),
    ("Liste zeichnen", "zeichnet am Bildschirmrand, 360 Pixel breit; der alte Kopf fällt weg"),
    ("Steuern berechnen", "holt die Einträge, hat eine temporäre Kopie, ein Treffer zählt"),
    ("Zurücksetzen", "der Gegner zieht nach 300 ms, danach ist alles zurück am Anfang"),
    ("Kontakt", "Adresse und Telefon stehen untereinander, der Balken oben bleibt"),
])
def test_wer_nur_rechnet_speichert_oder_zeichnet_bekommt_keine(titel, inhalt):
    assert _gewaehlt(_stufe(titel, "src/logik/regeln.js", inhalt)) == []


def test_kein_wort_der_stufe_zaehlt_doppelt():
    """Zwei Treffer in der Stufe genügen für eine Karte; Bild und Bilder wären mit einem Wort schon zwei."""
    doppelt = [(k.datei, a, c) for k in wissen.index("web") for a, c in itertools.permutations(k.stichworte, 2)
               if wissen.trifft(a, c)]
    assert doppelt == []


def test_nur_was_im_browser_laeuft():
    stufe = _stufe("Farbschema, hell und dunkel", "src/stil/style.css")
    assert _gewaehlt(stufe) == _gewaehlt(stufe, wege.SPRACHEN["php"]) == ["design"]
    assert _gewaehlt(_stufe("Formular prüfen", "src/seiten/neu.php"), wege.SPRACHEN["php"]) == []
    assert _gewaehlt(_stufe("Formular prüfen", "src/formular.py"), wege.SPRACHEN["python"]) == []


def test_sie_nimmt_den_dritten_platz_und_der_plan_nennt_sie(tmp_path):
    stufe = _stufe("Rückfrage beim Klick auf Löschen", inhalt="Dialog, Knopf, Ereignis, Fehler, Speichern, Code-Stil")
    a = {"sprache": JS, "dateien": [], "text": "## Schnittstelle\n- src/oberflaeche/ansicht.js (neu): fragt nach.\n"}
    ohne = {**stufe, "titel": "Klick", "inhalt": "Knopf, Ereignis, Fehler, Speichern, Code-Stil"}
    assert len(planer._wissen(a, ohne)) == 3 and not planer._browser(a, ohne)
    assert len(planer._wissen(a, stufe)) == 2
    text = planer.anfrage_vorlage(a, _projekt(tmp_path), [stufe], [], stufe)
    assert text.count("\n--- wissen/js/") == 2 and text.count("\n--- wissen/web/aufklappen.md ---\n") == 1
    assert text.index("=== WISSEN ===") < text.index("=== BROWSER ===") < text.index("=== AUFTRAG ===")
    zeile = planer._wissen_annahme(a, [stufe, {**ohne, "nr": 2}])
    assert "(werkbank.py wissen web <thema>): Stufe 1: aufklappen.\n" in zeile


def test_was_das_beispiel_einbindet_und_hier_fehlt_nennt_die_anfrage(tmp_path):
    stufe = _stufe("Steuerung mit Pfeiltasten")
    a = {"sprache": JS, "dateien": [], "text": "## Schnittstelle\n- src/oberflaeche/ansicht.js (neu): Tasten.\n"}
    text = planer.anfrage_vorlage(a, _projekt(tmp_path), [stufe], [], stufe)
    assert "Diese Dateien daraus gibt es hier nicht, binde sie nicht ein: eingabe.js." in text


def test_passt_es_nicht_faellt_erst_deutsch_dann_der_browser_weg(tmp_path, monkeypatch, capsys):
    stufe = _stufe("Formular mit Meldung und Knopf", inhalt="Knopf, Ereignis, Fehler, Formular, Eingabefeld, Meldung")
    a = {"sprache": JS, "dateien": [], "text": "## Schnittstelle\n- src/oberflaeche/ansicht.js (neu): Formular.\n"}
    ganz = planer.anfrage_vorlage(a, _projekt(tmp_path), [stufe], [], stufe)
    assert all(f"=== {t} ===" in ganz for t in ("WISSEN", "BROWSER", "DEUTSCH"))
    for weg, bleibt in ((("DEUTSCH",), ("WISSEN", "BROWSER")), (("DEUTSCH", "BROWSER"), ("WISSEN",))):
        monkeypatch.setattr(bauauftrag, "passt", lambda text, *_, weg=weg: not any(f"=== {t} ===" in text for t in weg))
        text = planer.anfrage_vorlage(a, tmp_path, [stufe], [], stufe)
        assert all(f"=== {t} ===" in text for t in bleibt) and not any(f"=== {t} ===" in text for t in weg)
        assert "Karten des Wissens" in capsys.readouterr().err


# --- (3) popover, Esc und der Fokus in der Brücke --------------------------------------------------------------------

AUSWAHL = """<button type="button" id="auf" popovertarget="wahl">Sortieren</button>
<div id="wahl" popover><button type="button" id="name">Nach Name</button></div>
<button type="button" id="frage">Löschen</button><p id="daneben">Text</p><p id="stand"></p>
<dialog id="dialog"><form method="dialog"><button id="nein" value="nein">Abbrechen</button></form></dialog>"""
VERDRAHTET = """const $ = (wahl) => document.querySelector(wahl);
$("#wahl").addEventListener("toggle", (e) => { $("#stand").textContent += `${e.newState} `; });
$("#frage").addEventListener("click", () => $("#dialog").showModal());
$("#dialog").addEventListener("close", () => { $("#stand").textContent += "Dialog zu "; });
"""


@pytest.fixture
def auswahl(tmp_path):
    ort = _projekt(tmp_path)
    _schreibe(ort, "src/wahl.html", f'<!doctype html><html lang="de"><body>{AUSWAHL}'
                                    '<script type="module" src="wahl.js"></script></body></html>')
    _schreibe(ort, "src/wahl.js", VERDRAHTET)
    return lambda *ereignisse: s77._bruecke(ort).im_seite("src/wahl.html", ereignisse=list(ereignisse))


def test_ein_popover_ist_erst_zu_sehen_wenn_es_offen_ist(auswahl):
    zu, offen = auswahl(), auswahl(("#auf", "click"))
    assert not zu.sichtbar("#name") and "Nach Name" not in zu.text("body") and zu.alle("#wahl:popover-open") == []
    assert offen.sichtbar("#name") and "Nach Name" in offen.text("body") and offen.finde("#wahl:popover-open")
    assert offen.text("#stand") == "open"


@pytest.mark.parametrize("weg", [("#daneben", "click"), ("#auf", "click"), ("body", "keydown", "Escape")])
def test_ein_klick_daneben_der_knopf_und_esc_schliessen_es(auswahl, weg):
    lauf = auswahl(("#auf", "click"), weg)
    assert not lauf.sichtbar("#name") and lauf.text("#stand") == "open closed"


def test_ein_klick_darin_laesst_es_offen(auswahl):
    assert auswahl(("#auf", "click"), ("#name", "click")).sichtbar("#name")


def test_esc_schliesst_den_dialog_und_der_fokus_kommt_zurueck(auswahl):
    offen = auswahl(("#frage", "click"))
    assert offen.sichtbar("#nein") and offen.text("#stand") == ""
    zu = auswahl(("#frage", "click"), ("body", "keydown", "Escape"))
    assert not zu.sichtbar("#nein") and zu.text("#stand") == "Dialog zu"


# --- (4) was die Karten sonst noch brauchen: die Adresse im Verlauf, und eine Seite, die beim Laden wartet -----------

def _seite_mit(tmp_path, code):
    """Die Brücke zu einer Seite mit <p id="p"> und einem Verweis zu #b, deren main.js code ist."""
    ort = _projekt(tmp_path) / "src"
    _schreibe(ort, "index.html", '<!doctype html><html lang="de"><head><meta charset="utf-8"><title>T</title></head><body>'
              '<p id="p"></p><a id="v" href="#b">B</a><script type="module" src="main.js"></script></body></html>\n')
    _schreibe(ort, "main.js", code)
    return s77._bruecke(tmp_path)


@pytest.mark.parametrize("code, steht_da", [
    ("const pause = (ms) => new Promise((r) => setTimeout(r, ms));\nawait pause(100);\nawait pause(5000);\n"
     "document.getElementById('p').textContent = 'fertig';\n", "fertig"),
    ("document.getElementById('p').textContent = 'gleich';\n"
     "setTimeout(() => { document.getElementById('p').textContent = 'zu früh'; }, 50);\n", "gleich"),
])
def test_eine_seite_darf_beim_laden_auf_die_uhr_warten(tmp_path, code, steht_da):
    """Vorher endete Node mit Code 13. Die Uhr geht dabei nur weiter, solange das Laden auf sie wartet."""
    assert _seite_mit(tmp_path, code).im_seite("src/index.html").finde("#p")["text"] == steht_da


def test_ein_sprung_auf_der_seite_steht_im_verlauf(tmp_path):
    """Zurück führt wie im Browser dorthin, wo man war, und hashchange sagt es; replace legt keinen Schritt an."""
    bruecke = _seite_mit(tmp_path, "const p = document.getElementById('p');\nconst schritte = [];\n"
                         "addEventListener('hashchange', () => { schritte.push(location.hash || 'vorn');\n"
                         "  p.textContent = `${schritte.join(' ')} (${history.length})`; });\n"
                         "document.getElementById('v').addEventListener('keydown', () => history.back());\n"
                         "document.getElementById('v').addEventListener('dblclick', () => location.replace('#c'));\n")
    lauf = bruecke.im_seite("src/index.html", ereignisse=[("#v", "click")])
    assert lauf.finde("#p")["text"] == "#b (2)"
    lauf = bruecke.im_seite("src/index.html", ereignisse=[("#v", "click"), ("#v", "keydown")])
    assert lauf.finde("#p")["text"] == "#b vorn (2)"
    lauf = bruecke.im_seite("src/index.html", ereignisse=[("#v", "click"), ("#v", "dblclick"), ("#v", "keydown")])
    assert lauf.finde("#p")["text"] == "#b #c vorn (2)"
