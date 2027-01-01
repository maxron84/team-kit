"""Welle S105 (Kit-BL-722): Die Brücke kennt, was ein Skript im Browser vorfindet, damit an einer guten Seite nichts
auffällt.

DER ANLASS (2026-12-29)
    Seit die Seitenprobe jede Seite selbst bedient, wäre jede Lücke der Attrappe ein falscher Fund, und ein kritischer:
    „Die Seite stürzt beim Laden ab“. Von 200 üblichen Zeilen scheiterten 38, darunter scrollTo, <template>, SVG und
    document.getElementsByClassName. Dazu ging fetch in einem Test wirklich ins Netz.

GEPRÜFT
    (1) Jede dieser Zeilen geht, und was nur ein echter Browser kann, steht in lauf.nur_browser.
    (2) Zwei gute Seiten mit allem, was Websites haben, sind ohne Fund.
    (3) Adresszeile, Verlauf, Formulare mit Ziel, Vorlagen und Dateien neben der Seite verhalten sich wie im Browser; ins
        Netz geht nichts.
"""
import json

import pytest

import seitenprobe
import test_bl576_bl577_s77a_nan_ueber_die_bruecke as s77
from test_bl722_s105_das_kit_bedient_die_seite import _projekt, _schreibe

pytestmark = s77.NODE


ZEILEN = r'''
window.location.reload();
location.reload();
location.href = "zwei.html";
location.assign("zwei.html");
location.replace("zwei.html");
document.location = "zwei.html";
window.location = "zwei.html#a";
location.hash = "#spiel";
const p = new URLSearchParams(location.search); p.get("x");
const u = new URL("zwei.html", location.href); u.pathname.length;
const u2 = new URL(window.location.href); u2.searchParams.get("a");
history.pushState({}, "", "?a=1");
history.replaceState(null, "", "#b");
history.back();
window.open("zwei.html", "_blank");
window.print();
window.close();
window.scrollTo(0, 0);
window.scrollTo({ top: 0, behavior: "smooth" });
window.scrollY + window.innerWidth + window.innerHeight;
window.devicePixelRatio;
window.matchMedia("(max-width: 600px)").matches;
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {});
navigator.clipboard.writeText("x");
navigator.language.slice(0, 2);
navigator.onLine;
navigator.userAgent.includes("x");
navigator.vibrate(50);
navigator.serviceWorker.register("sw.js");
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");
crypto.randomUUID();
crypto.getRandomValues(new Uint8Array(4));
structuredClone({ a: 1 });
requestAnimationFrame(() => {});
window.requestAnimationFrame((t) => t);
cancelAnimationFrame(requestAnimationFrame(() => {}));
requestIdleCallback(() => {});
queueMicrotask(() => {});
performance.now();
window.performance.now();
setTimeout(() => {}, 10); clearTimeout(1);
const takt = setInterval(() => {}, 1000); clearInterval(takt);
sessionStorage.setItem("a", "1"); sessionStorage.getItem("a");
sessionStorage.removeItem("a"); sessionStorage.clear();
localStorage.length; localStorage.key(0);
localStorage.a = "1"; localStorage.a;
delete localStorage.a;
Object.keys(localStorage).length;
"a" in localStorage;
document.title = "Neu"; document.title.length;
document.documentElement.lang;
document.documentElement.style.setProperty("--farbe", "red");
document.documentElement.dataset.thema = "dunkel";
document.documentElement.classList.add("dunkel");
document.documentElement.setAttribute("data-theme", "dark");
document.head.append(document.createElement("style"));
document.head.appendChild(document.createElement("meta"));
document.body.classList.toggle("x", true);
document.activeElement === document.body;
document.readyState === "complete";
document.addEventListener("DOMContentLoaded", () => {});
window.addEventListener("load", () => {});
window.addEventListener("beforeunload", (e) => { e.preventDefault(); });
window.addEventListener("resize", () => {}, { passive: true });
window.addEventListener("hashchange", () => {});
window.addEventListener("popstate", () => {});
window.addEventListener("storage", () => {});
window.addEventListener("error", () => {});
document.addEventListener("visibilitychange", () => document.hidden);
document.visibilityState;
a.click();
a.focus({ preventScroll: true });
a.blur();
a.scrollIntoView({ block: "nearest" });
a.getBoundingClientRect().width;
a.offsetWidth + a.clientHeight;
a.scrollTop = 5;
a.closest("main").id;
a.matches("button");
a.contains(document.body);
a.parentElement.children.length;
a.parentNode.childNodes.length;
a.nextElementSibling; a.previousElementSibling;
a.nextSibling; a.firstChild.textContent;
a.firstElementChild; a.lastElementChild;
a.isConnected;
a.remove();
a.replaceWith(document.createElement("p"));
a.before("x"); a.after("y");
a.prepend("x");
a.insertAdjacentElement("afterend", document.createElement("p"));
a.insertAdjacentText("beforeend", "x");
a.insertBefore(document.createElement("i"), null);
a.replaceChildren("neu");
a.cloneNode(true).id;
a.toggleAttribute("disabled", true);
a.hasAttribute("id"); a.removeAttribute("id");
a.getAttributeNames().length;
a.innerText = "x";
a.outerHTML.length;
a.innerHTML = "";
a.style.display = "none";
a.style.setProperty("--x", "1"); a.style.removeProperty("--x");
a.style.cssText = "color: red";
a.classList.replace("a", "b"); a.classList.contains("b");
a.className = "x y";
a.dataset.nr = "1"; delete a.dataset.nr;
a.ariaLabel = "x"; a.title = "t";
a.tabIndex = 0;
a.animate([{ opacity: 0 }, { opacity: 1 }], 200);
a.dispatchEvent(new Event("click", { bubbles: true }));
a.dispatchEvent(new CustomEvent("neu", { detail: 1 }));
a.dispatchEvent(new MouseEvent("click"));
a.dispatchEvent(new KeyboardEvent("keydown", { key: "a" }));
a.setPointerCapture(1);
a.requestFullscreen();
a.attachShadow({ mode: "open" });
document.querySelectorAll("button").forEach((b) => b.id);
[...document.querySelectorAll("button")].map((b) => b.textContent);
document.getElementsByClassName("x").length; document.getElementsByTagName("button")[0].id;
document.getElementsByName("ware")[0].value;
document.createDocumentFragment().append("x");
document.createTextNode("x");
document.createElementNS("http://www.w3.org/2000/svg", "svg").setAttribute("viewBox", "0 0 1 1");
t.content.cloneNode(true).querySelector("li").textContent;
document.importNode(t.content, true);
t.content.firstElementChild.cloneNode(true);
f.reset();
f.requestSubmit;
f.elements.ware.value;
f.elements["ware"].value;
f.elements.length;
f.ware.value;
new FormData(f).get("ware");
Object.fromEntries(new FormData(f));
f.checkValidity(); f.reportValidity();
w.setCustomValidity("x"); w.validity.valid;
w.validationMessage.length;
w.select(); w.setSelectionRange(0, 1);
w.valueAsNumber; w.defaultValue;
w.form.id; w.labels.length;
s.selectedIndex; s.options.length;
s.selectedOptions[0].text; s.add(new Option("x", "y"));
d.showModal(); d.close("ok"); d.returnValue;
d.show(); d.open;
o.open = true;
o.addEventListener("toggle", () => {});
document.fonts.ready.then(() => {});
document.execCommand("copy");
document.cookie = "a=1"; document.cookie.length;
document.elementFromPoint(1, 1);
document.createRange();
window.getSelection().toString();
getComputedStyle(document.body).color;
window.getComputedStyle(a).getPropertyValue("--x");
new Intl.DateTimeFormat("de-DE").format(new Date());
new Intl.NumberFormat("de-DE", { style: "currency", currency: "EUR" }).format(1);
new Date().toLocaleDateString("de-DE", { weekday: "long" });
new AbortController().signal.aborted;
document.addEventListener("click", () => {}, { signal: new AbortController().signal });
new TextEncoder().encode("x"); btoa("x"); atob("eA==");
new Blob(["x"], { type: "text/plain" }).size;
URL.createObjectURL(new Blob(["x"]));
new FileReader().readAsText(new Blob(["x"]));
new Audio("x.mp3").play();
new Image().src = "x.png";
new AudioContext().createOscillator();
new (window.AudioContext || window.webkitAudioContext)();
new Notification("x"); Notification.requestPermission();
new Worker("w.js");
new BroadcastChannel("x").postMessage(1);
new MutationObserver(() => {}).observe(document.body, { childList: true });
new IntersectionObserver(() => {}).observe(document.body);
new ResizeObserver(() => {}).observe(document.body);
new SpeechSynthesisUtterance("x"); speechSynthesis.speak(new SpeechSynthesisUtterance("x"));
document.createElement("canvas").getContext("2d").fillRect(0, 0, 1, 1);
indexedDB.open("x", 1);
caches.open("x");
customElements.define("mein-ding", class extends HTMLElement {});
document.body instanceof HTMLElement;
w instanceof HTMLInputElement;
a.addEventListener("click", { handleEvent() {} });
a.onclick = () => {};
document.body.onkeydown = (e) => e.key;
window.onload = () => {};
globalThis.document === document; window === globalThis; self.document;
window.alert("x"); window.confirm("x"); window.prompt("x");
CSS.escape("a b"); CSS.supports("display: grid");
document.styleSheets.length;
new DOMParser().parseFromString("<p>x</p>", "text/html").body.textContent;
document.body.append(new Text("x"), new Comment("y"));
screen.width; screen.orientation;
Node.TEXT_NODE; document.body.nodeType; document.body.nodeName; document.body.tagName;
document.body.addEventListener("animationend", () => {}, { once: true });
document.startViewTransition(() => {});
a.popover = "auto"; a.showPopover();
a.checkVisibility();
a.append(...[1, 2].map((n) => document.createTextNode(String(n))));
'''


KLEIN = """<!doctype html><html lang="de"><head><title>T</title></head><body><main id="m">
<button id="a" type="button" class="a">A</button>
<form id="f"><input id="w" name="ware"><select id="s" name="l"><option value="1">eins</option></select></form>
<template id="t"><li>x</li></template><dialog id="d"><p>x</p></dialog><details id="o"><summary>x</summary>y</details></main>
<script type="module" src="main.js"></script></body></html>
"""


WEBSITE = {
    "src/index.html": r'''<!doctype html>
<html lang="de">
<head><meta charset="utf-8"><title>Tischlerei Holm</title><link rel="stylesheet" href="stil.css"><link rel="canonical" href="https://example.org/">
<link rel="icon" href="favicon.svg"></head>
<body>
<header id="top"><a href="index.html">Holm</a><button id="menue" type="button" aria-expanded="false" aria-controls="nav">Menü</button>
<nav id="nav" hidden><a href="kontakt.html">Kontakt</a> <a href="kontakt.html#weg">Anfahrt</a> <a href="#leistungen">Leistungen</a></nav>
<button id="thema" type="button">Dunkel</button>
<select id="sprache" aria-label="Sprache"><option value="de">Deutsch</option><option value="en">English</option></select></header>
<main><h1>Tischlerei Holm</h1><div id="logo"></div>
<form action="suche.html" method="get" role="search"><input type="search" name="q" aria-label="Suche"><button>Suchen</button></form>
<section id="leistungen" class="zeig"><h2>Leistungen</h2>
<div role="tablist"><button role="tab" id="t1" aria-selected="true">Möbel</button><button role="tab" id="t2" aria-selected="false">Treppen</button></div>
<div role="tabpanel" id="p1">Möbel nach Maß</div><div role="tabpanel" id="p2" hidden>Treppen aus Eiche</div></section>
<section class="zeig"><h2>Bilder</h2><figure id="bild">Bild 1</figure><button id="zurueck" type="button">‹</button><button id="vor" type="button">›</button></section>
<section><h2>Neues</h2><input id="filter" type="search" placeholder="Filtern"><p id="laden">Lädt …</p><ul id="neues"></ul><button id="mehr" type="button">Mehr laden</button></section>
<template id="eintrag"><li><strong></strong> <span></span></li></template>
<details><summary>Häufige Fragen</summary><p>Ja, wir liefern.</p></details>
<button popovertarget="hinweis">Hinweis</button><div id="hinweis" popover>Wir sind im Urlaub.</div>
<form id="brief" novalidate><label for="mail">E-Mail</label><input id="mail" type="email" name="mail" required><button type="submit">Abonnieren</button><p id="status" role="status"></p></form>
<button id="teilen" type="button">Teilen</button><button id="drucken" type="button">Drucken</button></main>
<dialog id="kekse"><p>Diese Seite merkt sich dein Thema.</p><button id="ok" type="button">Verstanden</button></dialog>
<footer><span id="jahr"></span> <a href="mailto:info@example.org">Mail</a> <a href="tel:+49123">Anruf</a> <a href="https://example.org" target="_blank" rel="noopener">Verband</a> <a href="#top" id="hoch">Nach oben</a></footer>
<script type="module" src="main.js"></script></body></html>
''',
    "src/kontakt.html": r'''<!doctype html><html lang="de"><head><title>Kontakt</title><link rel="stylesheet" href="stil.css"></head><body><h1>Kontakt</h1><p id="weg">Hinter dem Bahnhof</p><a href="index.html">Zurück</a></body></html>
''',
    "src/suche.html": r'''<!doctype html><html lang="de"><head><title>Suche</title><link rel="stylesheet" href="stil.css"></head><body><h1 id="titel">Suche</h1><ul id="treffer"></ul><a href="index.html">Zurück</a><script type="module" src="suche.js"></script></body></html>
''',
    "src/suche.js": r'''const wort = new URLSearchParams(window.location.search).get("q") ?? "";
document.querySelector("#titel").textContent = wort ? `Suche nach „${wort}“` : "Suche";
const antwort = await fetch("daten/neues.json");
const alle = await antwort.json();
const treffer = alle.filter((e) => e.titel.toLowerCase().includes(wort.toLowerCase()));
document.querySelector("#treffer").replaceChildren(...treffer.map((e) => Object.assign(document.createElement("li"), { textContent: e.titel })));
''',
    "src/daten/neues.json": r'''[{"titel": "Neue Säge", "text": "Seit März"}, {"titel": "Tag der offenen Tür", "text": "Im Mai"}, {"titel": "Lehrling gesucht", "text": "Ab August"}]
''',
    "src/stil.css": r'''.zeig { opacity: 0; } .zeig.da { opacity: 1; } [hidden] { display: none !important; } nav { display: flex; }
''',
    "src/main.js": r'''import { zeichneListe } from "./liste.js";
const $ = (wahl) => document.querySelector(wahl);
const dunkel = window.matchMedia("(prefers-color-scheme: dark)");
function setzeThema(name) {
  document.documentElement.dataset.thema = name;
  document.documentElement.style.setProperty("--grund", name === "dunkel" ? "#111" : "#fff");
  $("#thema").textContent = name === "dunkel" ? "Hell" : "Dunkel";
  localStorage.setItem("thema", name);
}
setzeThema(localStorage.getItem("thema") ?? (dunkel.matches ? "dunkel" : "hell"));
dunkel.addEventListener("change", (e) => setzeThema(e.matches ? "dunkel" : "hell"));
$("#thema").addEventListener("click", () => setzeThema(document.documentElement.dataset.thema === "dunkel" ? "hell" : "dunkel"));
$("#menue").addEventListener("click", () => {
  const auf = $("#menue").getAttribute("aria-expanded") === "true";
  $("#menue").setAttribute("aria-expanded", String(!auf));
  $("#nav").hidden = auf;
});
document.addEventListener("click", (e) => { if (!e.target.closest("header")) $("#nav").hidden = true; });
document.addEventListener("keydown", (e) => { if (e.key === "Escape") $("#nav").hidden = true; });
const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
svg.setAttribute("viewBox", "0 0 10 10");
svg.append(document.createElementNS("http://www.w3.org/2000/svg", "circle"));
$("#logo").append(svg);
const seher = new IntersectionObserver((liste, ich) => {
  for (const e of liste) if (e.isIntersecting) { e.target.classList.add("da"); ich.unobserve(e.target); }
}, { threshold: 0.2 });
document.querySelectorAll(".zeig").forEach((e) => seher.observe(e));
const reiter = [...document.querySelectorAll("[role=tab]")];
reiter.forEach((knopf, i) => knopf.addEventListener("click", () => {
  reiter.forEach((k, j) => {
    k.setAttribute("aria-selected", String(i === j));
    document.querySelectorAll("[role=tabpanel]")[j].hidden = i !== j;
  });
}));
let nr = 1;
const blaettern = (um) => { nr = ((nr - 1 + um + 3) % 3) + 1; $("#bild").textContent = `Bild ${nr}`; };
$("#vor").addEventListener("click", () => blaettern(1));
$("#zurueck").addEventListener("click", () => blaettern(-1));
let uhr = setInterval(() => blaettern(1), 4000);
document.addEventListener("visibilitychange", () => { clearInterval(uhr); if (!document.hidden) uhr = setInterval(() => blaettern(1), 4000); });
let alle = [];
let zahl = 2;
const zeige = () => {
  const wort = $("#filter").value.trim().toLowerCase();
  const passt = alle.filter((e) => e.titel.toLowerCase().includes(wort));
  zeichneListe(document, passt.slice(0, zahl));
  $("#mehr").hidden = passt.length <= zahl;
};
$("#filter").addEventListener("input", zeige);
$("#mehr").addEventListener("click", () => { zahl += 2; zeige(); });
fetch("daten/neues.json").then((a) => { if (!a.ok) throw new Error(`Status ${a.status}`); return a.json(); })
  .then((liste) => { alle = liste; $("#laden").remove(); zeige(); })
  .catch((f) => { $("#laden").textContent = `Das ging nicht: ${f.message}`; });
$("#brief").addEventListener("submit", (e) => {
  e.preventDefault();
  const feld = e.currentTarget.elements.mail;
  if (!feld.checkValidity()) { $("#status").textContent = feld.validationMessage; feld.focus(); return; }
  $("#status").textContent = `Danke, ${new FormData(e.currentTarget).get("mail")}.`;
  e.currentTarget.reset();
});
$("#sprache").addEventListener("change", (e) => { document.documentElement.lang = e.target.value; });
$("#teilen").addEventListener("click", async () => {
  if (navigator.share) await navigator.share({ title: document.title, url: location.href });
  else await navigator.clipboard.writeText(location.href);
});
$("#drucken").addEventListener("click", () => window.print());
$("#hoch").addEventListener("click", (e) => { e.preventDefault(); window.scrollTo({ top: 0, behavior: "smooth" }); });
$("#jahr").textContent = `© ${new Date().getFullYear()}`;
if (!document.cookie.includes("gesehen=1")) $("#kekse").showModal();
$("#ok").addEventListener("click", () => { document.cookie = "gesehen=1; max-age=31536000; path=/"; $("#kekse").close(); });
window.addEventListener("scroll", () => $("#top").classList.toggle("klein", window.scrollY > 50), { passive: true });
if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {});
''',
    "src/liste.js": r'''export function zeichneListe(dok, eintraege) {
  const vorlage = dok.getElementById("eintrag");
  const teile = eintraege.map((e) => {
    const neu = vorlage.content.cloneNode(true);
    neu.querySelector("strong").textContent = e.titel;
    neu.querySelector("span").textContent = e.text;
    return neu;
  });
  dok.getElementById("neues").replaceChildren(...teile);
}
''',
}


SPIEL = {
    "src/index.html": r'''<!doctype html><html lang="de"><head><title>Drei gewinnt</title><link rel="stylesheet" href="stil/style.css"></head><body>
<h1>Drei gewinnt</h1><nav><a href="#/spiel">Spiel</a> <a href="#/regeln">Regeln</a></nav>
<div id="seite"><p id="stand">X ist am Zug</p><div id="brett"><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button><button class="zelle"></button></div></div>
<section id="regeln" hidden><p>Drei in einer Reihe gewinnen.</p></section>
<canvas id="feuerwerk" width="200" height="100"></canvas><button id="neu">Neues Spiel</button><button id="ton">Ton an</button>
<audio id="klick" src="klick.mp3"></audio>
<script type="module" src="main.js"></script></body></html>
''',
    "src/stil/style.css": r'''#brett { display: grid; } #seite[hidden] { display: none; }
''',
    "src/main.js": r'''const brett = document.getElementById("brett");
let felder, amZug, ton = false;
const reihen = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
const sieger = () => reihen.map((r) => r.map((i) => felder[i])).find(([a, b, c]) => a && a === b && b === c)?.[0];
const stift = document.getElementById("feuerwerk").getContext("2d");
function zeichne() {
  brett.replaceChildren(...felder.map((wert, i) => {
    const k = document.createElement("button");
    k.className = "zelle"; k.dataset.i = i; k.textContent = wert; k.ariaLabel = `Feld ${i + 1}`;
    k.disabled = Boolean(wert || sieger());
    return k;
  }));
  document.getElementById("stand").textContent = sieger() ? `${sieger()} hat gewonnen` : `${amZug} ist am Zug`;
}
function feuerwerk(schritt = 0) {
  stift.clearRect(0, 0, 200, 100);
  stift.beginPath(); stift.arc(100, 50, schritt, 0, Math.PI * 2); stift.fill();
  if (schritt < 20) requestAnimationFrame(() => feuerwerk(schritt + 1));
}
function neu() { felder = Array(9).fill(""); amZug = "X"; zeichne(); }
brett.addEventListener("click", (e) => {
  const k = e.target.closest(".zelle");
  if (!k) return;
  felder[Number(k.dataset.i)] = amZug;
  amZug = amZug === "X" ? "O" : "X";
  if (ton) document.getElementById("klick").play();
  if (sieger()) { feuerwerk(); navigator.vibrate?.(100); }
  zeichne();
});
document.getElementById("neu").addEventListener("click", neu);
document.getElementById("ton").onclick = (e) => { ton = !ton; e.currentTarget.textContent = ton ? "Ton aus" : "Ton an"; };
function zeige() {
  const regeln = location.hash === "#/regeln";
  document.getElementById("regeln").hidden = !regeln;
  document.getElementById("seite").hidden = regeln;
  document.title = regeln ? "Regeln" : "Drei gewinnt";
}
window.addEventListener("hashchange", zeige);
neu(); zeige();
''',
    "src/klick.mp3": r'''x''',
}


def _seite(tmp_path, dateien):
    for name, text in {"werkbank.toml": '[techstack]\nstack = "js"\n', **dateien}.items():
        _schreibe(tmp_path, name, text)
    (tmp_path / "tests").mkdir(exist_ok=True)
    for name in ("jsbruecke.py", "jsbruecke.mjs"):
        _schreibe(tmp_path, f"tests/{name}", (s77.WERKBANK / "js" / name).read_text(encoding="utf-8"))
    return tmp_path


# --- (1) was ein Skript ohne import vorfindet -----------------------------------------------------------------------

def test_jede_uebliche_zeile_geht(tmp_path):
    zeilen = ZEILEN.strip().splitlines()
    eine = "".join(f"  [{json.dumps(z)}, (a, w, s, f, d, o, t) => {{ {z} }}],\n" for z in zeilen)
    code = ('const alt = document.querySelector("#m").cloneNode(true);\nconst pruefe = [\n' + eine + "];\n"
            'for (const [zeile, tu] of pruefe) {\n  document.querySelector("#m").replaceWith(alt.cloneNode(true));'
            '\n  try { tu(...["a", "w", "s", "f", "d", "o", "t"].map((id) => document.getElementById(id))); }\n'
            '  catch (e) { console.log(`FEHLT ${zeile} -> ${e.message}`); }\n}\n')
    ort = _seite(tmp_path, {"src/index.html": KLEIN, "src/main.js": code, "src/zwei.html": KLEIN})
    lauf = s77._bruecke(ort).im_seite("src/index.html")
    assert [z for z in lauf.konsole if z.startswith("FEHLT")] == [] and len(zeilen) > 190
    assert {"canvas", "AudioContext", "speechSynthesis", "indexedDB", "Worker", "navigator.serviceWorker"} <= set(
        lauf.nur_browser), lauf.nur_browser


# --- (2) an guten Seiten findet sie nichts -----------------------------------------------------------------------------

@pytest.mark.parametrize("dateien, dazu", [(WEBSITE, ""), (SPIEL, "braucht canvas, das hat nur ein echter Browser")],
                         ids=["website", "spiel"])
def test_an_einer_guten_seite_faellt_nichts_auf(tmp_path, dateien, dazu):
    pannen, satz = seitenprobe.probe(_seite(tmp_path, dateien))
    assert pannen == [], [seitenprobe.fund(p) for p in pannen]
    assert dazu in satz and ("nicht ganz geprüft" in satz) is bool(dazu), satz


# --- (3) wie im Browser -----------------------------------------------------------------------------------------------

@pytest.fixture
def b(tmp_path):
    return s77._bruecke(_seite(tmp_path, WEBSITE))


def test_die_adresszeile_steht_hinter_der_seite(b):
    lauf = b.im_seite("src/suche.html?q=tag#treffer")
    assert lauf.text("#titel") == "Suche nach „tag“" and lauf.text("#treffer") == "Tag der offenen Tür"
    assert b.im_seite("src/suche.html").text("#titel") == "Suche"


def test_ein_formular_mit_ziel_und_ein_link_fuehren_weg(b):
    lauf = b.im_seite("src/index.html", ereignisse=[("[name=q]", "input", "Säge"), ("[role=search]", "submit"),
                                                    ("#nav a", "click"), ("#teilen", "click"), ("#drucken", "click")])
    assert lauf.konsole == ["location: suche.html?q=S%C3%A4ge", "location: kontakt.html", "share: http://localhost/index.html",
                            "print"]


def test_vorlagen_datei_und_merker_der_seite(b):
    lauf = b.im_seite("src/index.html")
    assert [k["kinder"][0]["text"] for k in lauf.alle("#neues li")] == ["Neue Säge", "Tag der offenen Tür"]
    assert lauf.alle("template li") == [] and lauf.alle("#laden") == [] and "zeig da" in lauf.finde("#leistungen")["klasse"]
    lauf = b.im_seite("src/index.html", ereignisse=[("#mehr", "click"), ("#filter", "input", "lehr"), b.warte(4000)])
    assert lauf.text("#neues li") == "Lehrling gesucht Ab August" and lauf.text("#bild") == "Bild 2"


def test_der_text_ist_was_der_mensch_liest(b):
    """Zeilen und Zellen getrennt, Wörter im Satz zusammen, und nichts, was versteckt ist, außer es ist selbst gefragt."""
    lauf = b.im_seite("src/index.html", module=False)
    assert lauf.text("header") == "HolmMenü Dunkel Deutsch English" and lauf.text("#nav") == "Kontakt Anfahrt Leistungen"
    assert "Verstanden" not in lauf.text("body") and "Verstanden" in b.im_seite("src/index.html").text("body")
    assert lauf.text("details") == "Häufige Fragen" and "Eiche" not in lauf.text("#leistungen")
    assert [lauf.sichtbar(w) for w in ("summary", "details p", "#nav a", "#p1", "#p2", "dialog p", "template li")] == [
        True, False, False, True, False, False, False]
    lauf = b.im_seite("src/index.html", ereignisse=[("summary", "click"), ("#t2", "click"), ("#menue", "click")])
    assert lauf.text("details") == "Häufige Fragen Ja, wir liefern." and lauf.titel == "Tischlerei Holm"
    assert [lauf.sichtbar(w) for w in ("details p", "#nav a", "#p1", "#p2", "dialog p")] == [True, True, False, True, True]


def test_der_verlauf_und_der_sprung_auf_der_seite(tmp_path):
    ort = _seite(tmp_path, {**SPIEL, "src/zurueck.js": (
        "export async function gehe(melde) {\n  window.addEventListener('popstate', (e) => melde(e.state, location.search));\n"
        "  history.pushState({ a: 1 }, '', '?a=1');\n  history.pushState({ a: 2 }, '', '?a=2');\n  history.back();\n"
        "  await Promise.resolve();\n  return [history.length, location.pathname];\n}\n")})
    br = s77._bruecke(ort)
    lauf = br.im_seite("src/index.html", ereignisse=[("nav a:last-child", "click")])
    assert lauf.finde("#seite")["attribute"] == {"hidden": ""} and lauf.konsole == []
    lauf = br.im_dom("src/zurueck.js", "gehe", br.merker("m"), seite="src/index.html")
    assert lauf.wert == [3, "/index.html"] and lauf.aufrufe["m"] == [[{"a": 1}, "?a=1"]]


def test_ins_netz_geht_nichts(tmp_path):
    """Neben der Seite liegt die Datei, oder es ist 404; eine fremde Adresse ist nicht zu erreichen, auch nicht mit rufe."""
    ort = _seite(tmp_path, {"src/netz.js": (
        "export const hole = async (wo) => { const a = await fetch(wo); return [a.status, await a.text()]; };\n"),
        "src/daten/x.json": "[1]", "src/index.html": KLEIN, "src/main.js": "export const x = 1;\n"})
    br = s77._bruecke(ort)
    assert br.im_dom("src/netz.js", "hole", "daten/x.json", seite="src/index.html").wert == [200, "[1]"]
    assert br.im_dom("src/netz.js", "hole", "daten/y.json", seite="src/index.html").wert == [404, ""]
    for ruf in (br.rufe, br.im_dom):
        with pytest.raises(br.JsFehler, match="TypeError: Failed to fetch: https://example.org/ ist hier nicht zu erreichen"):
            ruf("src/netz.js", "hole", "https://example.org/")


@pytest.mark.parametrize("faengt", [True, False])
def test_eine_seite_die_das_netz_fragt_ist_kein_fund(tmp_path, faengt):
    """Ohne Antwort aus dem Netz fehlt, was erst sie füllt: kein Fund, aber die Zeile sagt es."""
    ort = _projekt(tmp_path, ("src/oberflaeche/liste.js", "  zeige();\n  return liste;",
                              '  fetch("https://example.org/").then((a) => a.json())' + ".catch(() => {})" * faengt
                              + ";\n  return liste;"))
    pannen, satz = seitenprobe.probe(ort)
    assert pannen == [] and "nicht ganz geprüft: src/index.html fragt etwas aus dem Netz, und hier gibt es keins" in satz
