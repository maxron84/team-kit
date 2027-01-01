// Die Brücke von pytest zu JavaScript (vom T.E.A.M.-Kit, Kit-BL-395, Welle S75a). Nicht von Hand ändern: Ein Update
// des Kits legt sie neu ab. Aufruf: node tests/jsbruecke.mjs < auftrag.json, in der Wurzel des Projekts.
//
// Auftrag (JSON): {"modul": "src/x.js", "funktion": "f", "argumente": [...], "dom": false, "ereignisse": [[wahl, art,
// angabe]]}
// Antwort: eine Zeile JSON auf stdout: {"wert": …, "konsole": […]} oder {"fehler": {"name": …, "nachricht": …}}; mit
// "dom": true dazu "dom" (der Baum von document.body) und "aufrufe" (je Merker die Argumente seiner Aufrufe).
//
// Ein Argument kann ein Platzhalter sein: {"$document": true} ist das Dokument, {"$element": {"tag": "main", "id":
// "spiel"}} ein neues Element im body, {"$selektor": "#spiel"} das erste Element dazu, {"$merker": "klicks"} eine
// Funktion, die ihre Aufrufe merkt. Das DOM ist eine kleine Attrappe, kein Browser: Elemente, Text, Klassen, dataset,
// Attribute, Felder, Ereignisse mit Aufsteigen, querySelector mit Selektoren; innerHTML nur zum Leeren.
// Seit Welle S75d: {"seite": {"body": [...], "module": ["src/main.js"]}} baut statt eines Aufrufs den body der Seite,
// lädt ihre Module, schickt DOMContentLoaded und load und dann die Ereignisse; ein Element trägt auch "kinder".
// Seit Welle S77a: Zahlen, die JSON nicht kennt, gehen in beide Richtungen als {"$zahl": "NaN"} (auch "Infinity" und
// "-Infinity"), in jeder Tiefe; {"$undefiniert": true} ist undefined. Ist der Auftrag kein JSON, kommt
// {"bruecke": …}: Das liegt am Aufruf des Tests, nicht am Code.
// Seit Welle S105 (Kit-BL-715) handelt ein Ereignis wie der Mensch: "input" mit Text schreibt in ein Feld, wählt aus
// oder kreuzt an, "keydown" mit einer Taste drückt sie, "click" schickt ein Formular ab, und ein gesperrter Knopf tut
// nichts. "warte" stellt die Uhr vor, denn die Zeit steht, bis der Test sie vorstellt. Dazu "uhr" (der Anfang),
// "speicher" (localStorage am Anfang) und "antworten" (für confirm und prompt); in der Antwort "speicher" und "fokus".
// Ebenso (Kit-BL-722): "body" neben "modul" sind die Elemente einer Seite, die vor dem Aufruf dastehen, und "zuhoerer" in
// der Antwort sagt je Ereignis, wie viele Zuhörer es rief. "adresse" ist die Seite in der Adresszeile samt ?a=1 und #b.
// Was die Seite verließe, druckte oder abspielte, steht in der Konsole ("location: zwei.html", "print", "play: ton.mp3").
// Was nur ein echter Browser kann, etwa auf canvas zeichnen, nimmt alles an und tut nichts; "nur_browser" nennt es. Ins
// Netz geht hier nichts: fetch liest die Dateien neben der Seite, und eine fremde Adresse ist nicht zu erreichen.
// Seit Welle S124 (Kit-BL-786) rollt die Seite: "scroll" mit einer Zahl stellt sie dorthin, scrollTo und ihre
// Verwandten bewegen sie, und "gerollt" in der Antwort ist, wo sie am Ende steht. Höhen gibt es hier nicht.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const konsole = [];
for (const art of ["log", "info", "warn", "error", "debug"]) {
  // Welle S77a: Zahlen und andere einfache Werte, wie Node sie schreibt (NaN, nicht null)
  console[art] = (...teile) => konsole.push(teile.map((t) => (typeof t === "string" ? t
    : t === null || (typeof t !== "object" && typeof t !== "function") ? String(t) : JSON.stringify(t))).join(" "));
}

let gerufen = 0;  // wie viele Zuhörer das Ereignis gerade rief (Kit-BL-722)
const nurBrowser = new Set();

// Ein Ding, das nur ein echter Browser hat: Jeder Aufruf geht, jede Eigenschaft gibt es, als Zahl ist es 0
function schluckt(name = "", wartbar = true) {
  if (name) nurBrowser.add(name);
  return new Proxy(function nichts() {}, {
    get(_, n) {
      if (n === Symbol.toPrimitive) return () => 0;
      if (n === "then") return wartbar ? (f) => Promise.resolve(schluckt("", false)).then(f) : undefined;
      return schluckt();
    },
    set: () => true,
    apply: () => schluckt(),
    construct: () => schluckt(),
  });
}

const NICHTS_GEDRUECKT = { ctrlKey: false, shiftKey: false, altKey: false, metaKey: false, repeat: false, button: 0,
  clientX: 0, clientY: 0, pageX: 0, pageY: 0, offsetX: 0, offsetY: 0, screenX: 0, screenY: 0, pointerId: 1,
  pointerType: "mouse", isPrimary: true };

class Ereignis {
  constructor(type, eigenschaften = {}) {
    this.type = type;
    this.target = null;
    this.currentTarget = null;
    this.defaultPrevented = false;
    this.angehalten = false;
    this.sofort = false;
    this.isTrusted = true;
    this.timeStamp = performance.now();
    Object.assign(this, NICHTS_GEDRUECKT, eigenschaften);
    this.bubbles = eigenschaften.bubbles !== false;
  }
  composedPath() { const weg = []; for (let e = this.target; e; e = e.parentNode) weg.push(e); return weg; }
  getModifierState() { return false; }
  preventDefault() { this.defaultPrevented = true; }
  stopPropagation() { this.angehalten = true; }
  stopImmediatePropagation() { this.angehalten = true; this.sofort = true; }
}

// Was der Code selbst baut (new Event, new CustomEvent), steigt wie im Browser nur mit bubbles: true auf
class EigenesEreignis extends Ereignis {
  constructor(type, eigenschaften = {}) {
    super(type, { detail: null, ...eigenschaften, bubbles: eigenschaften.bubbles === true, isTrusted: false });
  }
}

class TextKnoten {
  constructor(text) {
    this.nodeType = 3;
    this.data = String(text);
    this.parentNode = null;
  }
  get textContent() { return this.data; }
  set textContent(wert) { this.data = String(wert); }
  get nodeValue() { return this.data; }
  set nodeValue(wert) { this.data = String(wert); }
  get nodeName() { return this.nodeType === 8 ? "#comment" : "#text"; }
  get isConnected() { return haengt(this); }
  get parentElement() { return this.parentNode?.nodeType === 1 ? this.parentNode : null; }
  cloneNode() { return Object.assign(new TextKnoten(this.data), { nodeType: this.nodeType }); }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
}
// Ein Kommentar hat keinen Text, den ein Mensch läse
function kommentar() { return Object.assign(new TextKnoten(""), { nodeType: 8 }); }
function haengt(knoten) { let e = knoten; while (e.parentNode) e = e.parentNode; return e === fenster; }

const WORT = "[\\p{L}\\p{N}_-]+";
const TEIL = new RegExp(`\\s*([>+~,])\\s*|(\\s+)|(\\*|${WORT})|#(${WORT})|\\.(${WORT})|`
  + `\\[\\s*(${WORT})\\s*(?:([~^$*]?=)\\s*(?:"([^"]*)"|'([^']*)'|([^\\]\\s]+)))?\\s*\\]|`
  + `:(${WORT})(?:\\(((?:[^()]|\\([^()]*\\))*)\\))?`, "uy");
const VERGLEICH = {
  "=": (a, b) => a === b, "^=": (a, b) => b !== "" && a.startsWith(b), "$=": (a, b) => b !== "" && a.endsWith(b),
  "*=": (a, b) => b !== "" && a.includes(b), "~=": (a, b) => a.split(/\s+/).includes(b),
};
const LAGE = {
  checked: (e) => (e.tagName === "OPTION" ? e.selected : e.checked === true), disabled: (e) => e.disabled,
  enabled: (e) => gesperrt(e) !== null && !e.disabled, empty: (e) => e.childNodes.length === 0,
  "first-child": (e) => !e.previousElementSibling, "last-child": (e) => !e.nextElementSibling,
  "nth-child": (e, n) => ({ odd: stelle(e) % 2 === 1, even: stelle(e) % 2 === 0 }[n] ?? stelle(e) === Number(n)),
  root: (e) => e.tagName === "HTML", not: (e, wahl) => !e.matches(wahl),
  "popover-open": (e) => e.offen === true, modal: (e) => e.modal === true && e.open,
};
function stelle(e) { return (e.parentNode?.children || []).indexOf(e) + 1; }

function teileSelektor(text) {
  // "main .zelle[data-z='3'], #a > b" -> Liste von Ketten aus [Verbinder, Bedingungen]
  const fehler = () => Object.assign(new Error(`Selektor nicht verstanden: ${text}`), { name: "SyntaxError" });
  const ketten = [[[" ", []]]];
  const wahl = String(text).trim();
  TEIL.lastIndex = 0;
  while (TEIL.lastIndex < wahl.length) {
    const m = TEIL.exec(wahl);
    if (!m) throw fehler();
    const [, zeichen, luecke, tag, id, klasse, name, wie, a, b, c, lage, darin] = m;
    const kette = ketten[ketten.length - 1];
    const bedingungen = kette[kette.length - 1][1];
    if (zeichen === ",") ketten.push([[" ", []]]);
    else if (zeichen || luecke) kette.push([zeichen || " ", []]);
    else if (tag) bedingungen.push((e) => tag === "*" || e.tagName === tag.toUpperCase());
    else if (id) bedingungen.push((e) => e.id === id);
    else if (klasse) bedingungen.push((e) => e.classList.contains(klasse));
    else if (name) {
      bedingungen.push((e) => e.hasAttribute(name) && (!wie || VERGLEICH[wie](e.getAttribute(name), a ?? b ?? c)));
    } else if (LAGE[lage]) bedingungen.push((e) => LAGE[lage](e, (darin || "").trim()));
    else throw fehler();
  }
  if (ketten.some((k) => k.some(([, bedingungen]) => !bedingungen.length))) throw fehler();
  return ketten;
}

function trifft(element, kette, i = kette.length - 1) {
  const [verbinder, bedingungen] = kette[i];
  if (!element || element.nodeType !== 1 || !bedingungen.every((b) => b(element))) return false;
  if (i === 0) return true;
  if (verbinder === ">") return trifft(element.parentNode, kette, i - 1);
  if (verbinder === "+") return trifft(element.previousElementSibling, kette, i - 1);
  const weiter = verbinder === "~" ? "previousElementSibling" : "parentNode";
  for (let e = element[weiter]; e && e.nodeType === 1; e = e[weiter]) if (trifft(e, kette, i - 1)) return true;
  return false;
}

// Welle S105 (Kit-BL-715): Eigenschaften, die im Browser ein Attribut spiegeln, als Text, Zahl oder Ja und Nein
const TEXTE = { type: "type", name: "name", placeholder: "placeholder", title: "title", href: "href", src: "src",
  alt: "alt", htmlFor: "for", min: "min", max: "max", step: "step", pattern: "pattern", role: "role", lang: "lang",
  method: "method", action: "action", autocomplete: "autocomplete", inputMode: "inputmode" };
for (const n of ["Label", "Live", "Pressed", "Checked", "Hidden", "Current", "Expanded", "Selected", "Disabled"]) {
  TEXTE[`aria${n}`] = `aria-${n.toLowerCase()}`;
}
const ZAHLEN = { tabIndex: "tabindex", maxLength: "maxlength", minLength: "minlength", colSpan: "colspan",
  rowSpan: "rowspan", rows: "rows", cols: "cols" };
const SCHALTER = { disabled: "disabled", hidden: "hidden", required: "required", readOnly: "readonly", open: "open",
  multiple: "multiple", noValidate: "novalidate", autofocus: "autofocus", defaultChecked: "checked" };
const FELDER = ["INPUT", "SELECT", "TEXTAREA"];
const MIT_WERT = ["BUTTON", "LI", "DATA", "METER", "PROGRESS"];
const FORM = { number: /^-?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?$/i, date: /^\d{4}-\d{2}-\d{2}$/,
  time: /^\d{2}:\d{2}(?::\d{2})?$/ };

// true oder false für alles, was der Browser sperren kann, sonst null
function gesperrt(e) { return [...FELDER, "BUTTON", "OPTION"].includes(e.tagName) ? e.disabled : null; }

function eigen(element, name, wert) {
  Object.defineProperty(element, name, { value: wert, writable: true, configurable: true, enumerable: true });
}

function stilVon(element) {
  const lies = () => new Map((element.getAttribute("style") || "").split(";").map((z) => z.split(/:(.*)/s))
    .filter((z) => z.length > 1).map(([k, v]) => [k.trim(), v.trim()]));
  const setze = (name, wert) => {
    const alle = lies();
    if (wert === "" || wert === null || wert === undefined) alle.delete(name); else alle.set(name, String(wert));
    if (alle.size) element.setAttribute("style", [...alle].map(([k, v]) => `${k}: ${v};`).join(" "));
    else element.removeAttribute("style");
  };
  const griffe = { setProperty: setze, removeProperty: (n) => setze(n, ""), getPropertyValue: (n) => lies().get(n) || "" };
  return new Proxy(griffe, {
    get(_, name) {
      if (name in griffe || typeof name !== "string") return griffe[name];
      return name === "cssText" ? element.getAttribute("style") || "" : lies().get(zuBindestrich(name)) || "";
    },
    set(_, name, wert) {
      if (name === "cssText") element.setAttribute("style", wert); else setze(zuBindestrich(name), wert);
      return true;
    },
  });
}

class Element {
  constructor(tag, dokument) {
    this.nodeType = 1;
    this.tagName = String(tag).toUpperCase();
    this.ownerDocument = dokument;
    this.childNodes = [];
    this.parentNode = null;
    this.attribute = new Map();
    this.zuhoerer = new Map();
    this.style = stilVon(this);
    if (this.tagName === "TEMPLATE") this.content = new Fragment("", dokument);
    const element = this;
    this.dataset = new Proxy({}, {
      get(_, name) { return typeof name === "string" ? element.attribute.get(`data-${zuBindestrich(name)}`) : undefined; },
      set(_, name, wert) { element.attribute.set(`data-${zuBindestrich(name)}`, String(wert)); return true; },
      deleteProperty(_, name) { element.attribute.delete(`data-${zuBindestrich(name)}`); return true; },
      has(_, name) { return element.attribute.has(`data-${zuBindestrich(name)}`); },
      ownKeys() {
        return [...element.attribute.keys()].filter((k) => k.startsWith("data-")).map((k) => zuKamel(k.slice(5)));
      },
      getOwnPropertyDescriptor(_, name) {
        const wert = element.attribute.get(`data-${zuBindestrich(name)}`);
        return wert === undefined ? undefined : { value: wert, enumerable: true, configurable: true, writable: true };
      },
    });
    this.classList = {
      add: (...k) => { const s = new Set(this.klassen()); k.forEach((x) => s.add(x)); this.className = [...s].join(" "); },
      remove: (...k) => { this.className = this.klassen().filter((x) => !k.includes(x)).join(" "); },
      contains: (k) => this.klassen().includes(k),
      toggle: (k, an) => {
        const soll = an === undefined ? !this.classList.contains(k) : Boolean(an);
        if (soll) this.classList.add(k); else this.classList.remove(k);
        return soll;
      },
      replace: (alt, neu) => {
        if (!this.classList.contains(alt)) return false;
        this.className = this.klassen().map((x) => (x === alt ? neu : x)).join(" ");
        return true;
      },
      forEach: (f) => this.klassen().forEach(f),
      [Symbol.iterator]: () => this.klassen()[Symbol.iterator](),
      get value() { return element.className; },
      get length() { return element.klassen().length; },
    };
  }
  klassen() { return (this.attribute.get("class") || "").split(/\s+/).filter(Boolean); }
  get id() { return this.attribute.get("id") || ""; }
  set id(wert) { this.attribute.set("id", String(wert)); }
  get className() { return this.attribute.get("class") || ""; }
  set className(wert) { this.attribute.set("class", String(wert)); }
  get children() { return this.childNodes.filter((k) => k.nodeType === 1); }
  get firstChild() { return this.childNodes[0] || null; }
  get lastChild() { return this.childNodes[this.childNodes.length - 1] || null; }
  get firstElementChild() { return this.children[0] || null; }
  get lastElementChild() { return this.children[this.children.length - 1] || null; }
  neben(liste, schritt) { const alle = this.parentNode?.[liste] || []; return alle[alle.indexOf(this) + schritt] || null; }
  get nextSibling() { return this.neben("childNodes", 1); }
  get previousSibling() { return this.neben("childNodes", -1); }
  get nextElementSibling() { return this.neben("children", 1); }
  get previousElementSibling() { return this.neben("children", -1); }
  hasChildNodes() { return this.childNodes.length > 0; }
  get nodeName() { return this.tagName; }
  get localName() { return this.tagName.toLowerCase(); }
  get isConnected() { return haengt(this); }
  getRootNode() { return haengt(this) ? this.ownerDocument : this; }
  contains(k) { for (let e = k; e; e = e.parentNode) if (e === this) return true; return false; }
  get childElementCount() { return this.children.length; }
  get parentElement() { return this.parentNode && this.parentNode.nodeType === 1 ? this.parentNode : null; }
  get textContent() { return this.childNodes.map((k) => k.textContent).join(""); }
  set textContent(wert) { this.replaceChildren(); if (wert !== "" && wert != null) this.appendChild(new TextKnoten(wert)); }
  get innerText() { return this.textContent; }
  set innerText(wert) { this.textContent = wert; }
  get innerHTML() { return this.childNodes.map((k) => (k.nodeType === 3 ? k.data : k.outerHTML)).join(""); }
  set innerHTML(wert) {
    if (wert !== "") throw new Error("innerHTML gibt es in der Brücke nur zum Leeren; Elemente mit createElement bauen");
    this.replaceChildren();
  }
  get outerHTML() {
    const attr = [...this.attribute].map(([k, v]) => ` ${k}="${v}"`).join("");
    return `<${this.tagName.toLowerCase()}${attr}>${this.innerHTML}</${this.tagName.toLowerCase()}>`;
  }
  setAttribute(name, wert) { this.attribute.set(String(name).toLowerCase(), String(wert)); }
  getAttribute(name) { const w = this.attribute.get(String(name).toLowerCase()); return w === undefined ? null : w; }
  hasAttribute(name) { return this.attribute.has(String(name).toLowerCase()); }
  removeAttribute(name) { this.attribute.delete(String(name).toLowerCase()); }
  toggleAttribute(name, an) {
    const soll = an === undefined ? !this.hasAttribute(name) : Boolean(an);
    if (soll) this.setAttribute(name, ""); else this.removeAttribute(name);
    return soll;
  }
  insertAdjacentElement(ort, e) {
    if (ort === "afterbegin") this.prepend(e); else if (ort === "beforeend") this.append(e);
    else if (ort === "beforebegin") this.before(e); else this.after(e);
    return e;
  }
  insertAdjacentText(ort, text) { this.insertAdjacentElement(ort, new TextKnoten(text)); }
  getAttributeNames() { return [...this.attribute.keys()]; }
  setAttributeNS(_, name, wert) { this.setAttribute(name, wert); }
  // Setzt Knoten, Texte und die Kinder eines Fragments vor das Kind vor, ohne vor ans Ende
  setzeEin(liste, vor = null) {
    const neu = liste.flatMap((k) => (k?.nodeType === 11 ? [...k.childNodes] : [k?.nodeType ? k : new TextKnoten(k)]));
    if (neu.includes(this)) throw new Error("ein Element kann nicht in sich selbst liegen");
    for (const k of neu) if (k.parentNode) k.parentNode.removeChild(k);
    const i = vor ? this.childNodes.indexOf(vor) : this.childNodes.length;
    if (i < 0) throw new Error("insertBefore: der Bezug ist kein Kind");
    this.childNodes.splice(i, 0, ...neu);
    for (const k of neu) k.parentNode = this;
    let formular = this;
    while (formular && formular.tagName !== "FORM") formular = formular.parentNode;
    if (formular) formular.benenne();
  }
  benenne() {  // formular.ware ist das Feld mit diesem Namen, wie im Browser
    for (const e of this.elements) {
      for (const n of [e.name, e.id]) {
        if (n && !(n in this)) Object.defineProperty(this, n, { get: () => this.elements[n], configurable: true });
      }
    }
  }
  appendChild(kind) {
    if (!kind?.nodeType) throw new TypeError("appendChild: das ist kein Knoten; für Text gibt es append und textContent");
    this.setzeEin([kind]);
    return kind;
  }
  append(...kinder) { this.setzeEin(kinder); }
  prepend(...kinder) { this.setzeEin(kinder, this.firstChild); }
  before(...neu) { this.parentNode.setzeEin(neu, this); }
  after(...neu) { this.parentNode.setzeEin(neu, this.nextSibling); }
  insertBefore(neu, vor) { this.setzeEin([neu], vor); return neu; }
  replaceChild(neu, alt) { this.setzeEin([neu], alt); return this.removeChild(alt); }
  removeChild(kind) {
    const i = this.childNodes.indexOf(kind);
    if (i < 0) throw new Error("removeChild: kein Kind");
    this.childNodes.splice(i, 1);
    kind.parentNode = null;
    return kind;
  }
  remove(i) {
    if (this.tagName === "SELECT" && i !== undefined) this.options[i]?.remove();
    else if (this.parentNode) this.parentNode.removeChild(this);
  }
  replaceChildren(...kinder) {
    for (const k of this.childNodes) k.parentNode = null;
    this.childNodes = [];
    this.append(...kinder);
  }
  replaceWith(...neu) {
    const eltern = this.parentNode;
    if (!eltern) return;
    let nach = this.nextSibling;
    while (nach && neu.includes(nach)) nach = nach.nextSibling;
    this.remove();
    eltern.setzeEin(neu, nach);
  }
  cloneNode(tief = false) {
    const kopie = new this.constructor(this.tagName, this.ownerDocument);
    for (const [k, v] of this.attribute) kopie.attribute.set(k, v);
    if (tief) kopie.append(...this.childNodes.map((k) => k.cloneNode(true)));
    if (tief && this.content) kopie.content = this.content.cloneNode(true);
    return kopie;
  }
  addEventListener(art, f, wie) {
    if (!this.zuhoerer.has(art)) this.zuhoerer.set(art, []);
    if (!this.zuhoerer.get(art).some((z) => z.f === f)) this.zuhoerer.get(art).push({ f, einmal: Boolean(wie?.once) });
  }
  removeEventListener(art, f) { this.zuhoerer.set(art, (this.zuhoerer.get(art) || []).filter((z) => z.f !== f)); }
  dispatchEvent(ereignis) {
    ereignis.target = this === fenster ? globalThis : this;
    const zaehlt = !/^(?:focus|blur)/.test(ereignis.type);  // auf dem Weg zum Klick; niemand meint ihn damit
    for (let aktuell = this; aktuell; aktuell = aktuell.parentNode) {
      const ort = aktuell === fenster ? globalThis : aktuell;
      ereignis.currentTarget = ort;
      for (const z of [...(aktuell.zuhoerer.get(ereignis.type) || [])]) {
        if (z.einmal) aktuell.removeEventListener(ereignis.type, z.f);
        if (zaehlt) gerufen += 1;
        if (typeof z.f === "function") z.f.call(ort, ereignis); else z.f.handleEvent(ereignis);
        if (ereignis.sofort) break;
      }
      const direkt = ort[`on${ereignis.type}`];  // knopf.onclick = …
      if (!ereignis.sofort && typeof direkt === "function") {
        if (zaehlt) gerufen += 1;
        direkt.call(ort, ereignis);
      }
      if (!ereignis.bubbles || ereignis.angehalten) break;
    }
    return !ereignis.defaultPrevented;
  }

  // --- Felder und Formulare, wie der Browser sie führt (Welle S105) ---
  get kreuzt() { return this.tagName === "INPUT" && ["checkbox", "radio"].includes(this.type); }
  get value() {
    if (this.tagName === "SELECT") return this.gewaehlt()?.value ?? "";
    if (this.tagName === "OPTION") return this.getAttribute("value") ?? this.textContent;
    if (this.tagName === "TEXTAREA") return this.wert ?? this.textContent;
    if (this.tagName === "INPUT") return this.wert ?? this.sauber(this.getAttribute("value") ?? (this.kreuzt ? "on" : ""));
    return MIT_WERT.includes(this.tagName) ? this.getAttribute("value") ?? "" : undefined;
  }
  set value(w) {
    const text = w === null ? "" : String(w);
    if (this.tagName === "SELECT") this.wahl = this.options.find((o) => o.value === text) || null;
    else if (this.tagName === "TEXTAREA") this.wert = text;
    else if (this.tagName === "INPUT" && !this.kreuzt) this.wert = this.sauber(text);
    else if ([...MIT_WERT, "OPTION", "INPUT"].includes(this.tagName)) this.setAttribute("value", text);
    else eigen(this, "value", w);
  }
  sauber(text) { return FORM[this.type] && !FORM[this.type].test(text) ? "" : text; }  // ein Zahlenfeld hält nur Zahlen
  get valueAsNumber() { return this.value === "" ? NaN : Number(this.value); }
  get checked() { return this.kreuzt ? this.an ?? this.hasAttribute("checked") : undefined; }
  set checked(w) {
    if (!this.kreuzt) { eigen(this, "checked", w); return; }
    this.an = Boolean(w);
    if (this.an) this.gruppe().forEach((r) => { if (r !== this) r.an = false; });
  }
  gruppe() {  // die Auswahlknöpfe mit demselben Namen
    if (this.type !== "radio" || !this.name) return [];
    let oben = this;
    while (oben.parentNode && oben.parentNode.nodeType === 1 && oben !== this.form) oben = oben.parentNode;
    return oben.alle().filter((e) => e.type === "radio" && e.name === this.name);
  }
  get options() { return this.tagName === "SELECT" ? this.alle().filter((e) => e.tagName === "OPTION") : undefined; }
  gewaehlt() {
    if (this.wahl === null || this.options.includes(this.wahl)) return this.wahl || undefined;
    return this.options.find((o) => o.hasAttribute("selected")) || this.options.find((o) => !o.disabled);
  }
  get selected() { return this.tagName === "OPTION" ? this.closest("select")?.gewaehlt() === this : undefined; }
  set selected(w) {
    if (this.tagName !== "OPTION") { eigen(this, "selected", w); return; }
    const auswahl = this.closest("select");
    if (!auswahl) this.toggleAttribute("selected", w); else if (w) auswahl.wahl = this;
  }
  get selectedIndex() { return this.options?.indexOf(this.gewaehlt()); }
  set selectedIndex(i) { this.wahl = this.options[i] || null; }
  get selectedOptions() { return this.options?.filter((o) => o.selected); }
  add(option, vor = null) { this.setzeEin([option], typeof vor === "number" ? this.options[vor] ?? null : vor); }
  get text() { return this.tagName === "OPTION" ? this.textContent.trim() : undefined; }
  set text(w) { if (this.tagName === "OPTION") this.textContent = w; else eigen(this, "text", w); }
  get labels() {
    return this.ownerDocument.querySelectorAll("label").filter((l) => (l.htmlFor ? l.htmlFor === this.id : l.contains(this)));
  }
  get files() { return this.type === "file" ? [] : undefined; }
  get defaultValue() { return this.tagName === "TEXTAREA" ? this.textContent : this.getAttribute("value") ?? ""; }
  set defaultValue(w) { this.setAttribute("value", w); }
  select() { this.setSelectionRange(0, String(this.value ?? "").length); }
  setSelectionRange(von, bis) { this.von = von; this.bis = bis; }
  get selectionStart() { return this.von ?? String(this.value ?? "").length; }
  set selectionStart(i) { this.von = i; }
  get selectionEnd() { return this.bis ?? String(this.value ?? "").length; }
  set selectionEnd(i) { this.bis = i; }
  stepUp(n = 1) { this.value = String((Number(this.value) || Number(this.min) || 0) + n * (Number(this.step) || 1)); }
  stepDown(n = 1) { this.stepUp(-n); }
  get form() {
    if (gesperrt(this) === null || this.tagName === "OPTION") return undefined;
    const id = this.getAttribute("form");
    return id ? this.ownerDocument.getElementById(id) : this.closest("form");
  }
  get elements() {  // die Felder und Knöpfe eines Formulars, auch unter ihrem Namen oder ihrer id
    if (this.tagName !== "FORM") return undefined;
    const liste = this.alle().filter((e) => [...FELDER, "BUTTON"].includes(e.tagName));
    for (const name of new Set(liste.flatMap((e) => [e.name, e.id]).filter((n) => n && !(n in liste)))) {
      const treffer = liste.filter((e) => e.name === name || e.id === name);
      if (treffer.length > 1) {
        Object.defineProperty(treffer, "value", { get: () => treffer.find((e) => e.checked)?.value ?? "" });
      }
      liste[name] = treffer.length > 1 ? treffer : treffer[0];
    }
    return liste;
  }
  get validity() {
    const w = this.value, m = {}, zahl = ["number", "range"].includes(this.type);
    if (this.eigeneMeldung) m.customError = true;
    if (FELDER.includes(this.tagName) && !this.disabled) {
      const leer = this.kreuzt ? !this.checked && !this.gruppe().some((r) => r.checked) : w === "";
      if (this.required && leer) m.valueMissing = true;
      if (w !== "" && zahl && this.min !== "" && Number(w) < Number(this.min)) m.rangeUnderflow = true;
      if (w !== "" && zahl && this.max !== "" && Number(w) > Number(this.max)) m.rangeOverflow = true;
      const schritt = this.step === "any" ? 0 : Number(this.step) || 1;
      const rest = zahl && w !== "" && schritt ? Math.abs((Number(w) - Number(this.min || 0)) / schritt) % 1 : 0;
      if (Math.min(rest, 1 - rest) > 1e-9) m.stepMismatch = true;
      if (w !== "" && this.pattern && !new RegExp(`^(?:${this.pattern})$`, "u").test(w)) m.patternMismatch = true;
      if (w !== "" && this.type === "email" && !/^[^\s@]+@[^\s@]+$/.test(w)) m.typeMismatch = true;
    }
    return { valid: !Object.keys(m).length, ...m };
  }
  setCustomValidity(text) { this.eigeneMeldung = String(text); }
  get validationMessage() { return this.validity.valid ? "" : this.eigeneMeldung || "Bitte dieses Feld richtig ausfüllen."; }
  get willValidate() { return FELDER.includes(this.tagName) && !this.disabled; }
  checkValidity() {
    if (this.tagName === "FORM") return this.elements.filter((e) => !e.checkValidity()).length === 0;
    if (this.validity.valid) return true;
    this.dispatchEvent(new Ereignis("invalid", { bubbles: false }));
    return false;
  }
  reportValidity() { return this.checkValidity(); }
  // Der Knopf, der abschickt, auch wenn der Mensch in einem Feld Enter drückt
  knopf() { return this.elements.find((e) => e.type === "submit" && !FELDER.slice(1).includes(e.tagName)); }
  requestSubmit(knopf = null) {
    if (!this.noValidate && !knopf?.hasAttribute("formnovalidate") && !this.checkValidity()) {
      const schuld = this.elements.filter((e) => !e.validity.valid).map((e) => `${e.id || e.name || "ein Feld"} (${
        Object.keys(e.validity).filter((k) => k !== "valid").join(", ")})`);
      konsole.push(`Der Browser schickt das Formular nicht ab und zeigt seine eigene Meldung: ${schuld.join("; ")}`);
      return;
    }
    if (this.dispatchEvent(new Ereignis("submit", { submitter: knopf }))) this.submit(knopf);
  }
  submit(knopf) {
    if (this.method === "dialog") { this.closest("dialog")?.close(knopf?.value); return; }
    const ziel = knopf?.getAttribute("formaction") || this.action;
    if (ziel && !ziel.startsWith("#")) {  // das Formular führt mit Absicht auf eine andere Seite
      const angaben = this.method.toLowerCase() === "post" ? "" : new URLSearchParams([...new Formulardaten(this)]).toString();
      globalThis.location.assign(angaben ? `${ziel.split("?")[0]}?${angaben}` : ziel);
      return;
    }
    throw Object.assign(new Error("Das Formular wurde abgeschickt, und der Browser lädt die Seite neu; was sie zeigte, ist "
      + "weg. Im Zuhörer zu submit fehlt ereignis.preventDefault()"), { name: "SeiteNeuGeladen" });
  }
  reset() {
    if (!this.dispatchEvent(new Ereignis("reset"))) return;
    for (const e of this.elements) { e.wert = undefined; e.an = undefined; e.wahl = undefined; }
  }
  show() { this.open = true; }
  // Welle S131 (Kit-BL-802): Ein Dialog nimmt den Fokus und gibt ihn beim Schließen zurück; Esc schließt ihn (esc)
  showModal() {
    if (this.open && this.modal) return;
    this.davor = this.ownerDocument.activeElement;
    this.modal = true;
    this.open = true;
    (this.querySelector("[autofocus]") || this.alle().find((e) => gesperrt(e) === false) || this).focus();
  }
  close(wert) {
    if (!this.open) return;
    this.open = false;
    this.modal = false;
    if (wert !== undefined) this.returnValue = wert;
    const zurueck = this.davor;
    this.davor = null;
    if (zurueck && haengt(zurueck)) zurueck.focus();
    this.dispatchEvent(new Ereignis("close", { bubbles: false }));
  }
  // popover (Welle S131): offen ist, was showPopover oder ein Knopf mit popovertarget öffnete. Ein Popover ohne
  // "manual" schließt, was sonst noch offen ist, und geht bei einem Klick daneben oder mit Esc wieder zu
  get popover() {
    const art = this.getAttribute("popover");
    return art === null ? null : ["manual", "hint"].includes(art.toLowerCase()) ? art.toLowerCase() : "auto";
  }
  set popover(art) { if (art === null) this.removeAttribute("popover"); else this.setAttribute("popover", art); }
  showPopover() { this.klappe(true); }
  hidePopover() { this.klappe(false); }
  togglePopover(soll) {
    this.klappe(typeof soll === "boolean" ? soll : !this.offen);
    return this.offen === true;
  }
  klappe(auf) {
    if (this.popover === null) {
      throw Object.assign(new Error("dem Element fehlt das Attribut popover"), { name: "NotSupportedError" });
    }
    if (Boolean(this.offen) === auf) return;
    const daten = { bubbles: false, oldState: auf ? "closed" : "open", newState: auf ? "open" : "closed" };
    if (!this.dispatchEvent(new Ereignis("beforetoggle", daten)) && auf) return;
    if (auf && this.popover === "auto") {
      for (const e of offenePopover(this.ownerDocument)) if (!e.contains(this)) e.hidePopover();
    }
    this.offen = auf;
    Promise.resolve().then(() => this.dispatchEvent(new Ereignis("toggle", daten)));
  }
  get popoverTargetElement() {
    const id = this.getAttribute("popovertarget");
    return this.ziel || (id ? this.ownerDocument.getElementById(id) : null);
  }
  set popoverTargetElement(e) { this.ziel = e; }
  focus() {
    const vorher = this.ownerDocument.activeElement;
    if (vorher === this || gesperrt(this)) return;
    this.ownerDocument.aktiv = this;
    for (const [e, arten] of [[vorher, ["blur", "focusout"]], [this, ["focus", "focusin"]]]) {
      if (e === this.ownerDocument.body) continue;  // ohne Fokus ist es der body, und der merkt davon nichts
      for (const art of arten) e.dispatchEvent(new Ereignis(art, { bubbles: art.length > 5 }));
    }
  }
  blur() { if (this.ownerDocument.activeElement === this) this.ownerDocument.body.focus(); }
  getBoundingClientRect() { return { x: 0, y: 0, left: 0, top: 0, right: 0, bottom: 0, width: 0, height: 0 }; }
  getClientRects() { return []; }
  checkVisibility() { return haengt(this); }
  animate() {
    const fertig = { finished: Promise.resolve(), playState: "finished", addEventListener() {} };
    for (const n of ["cancel", "finish", "pause", "play", "reverse"]) fertig[n] = () => {};
    return Object.defineProperty(fertig, "onfinish", { set: (f) => { if (f) Promise.resolve().then(() => f({})); } });
  }
  getContext() { return schluckt("canvas"); }
  toDataURL() { nurBrowser.add("canvas"); return "data:,"; }
  toBlob(f) { nurBrowser.add("canvas"); f(null); }
  attachShadow() { nurBrowser.add("attachShadow"); this.shadowRoot = new Fragment("", this.ownerDocument); return this.shadowRoot; }
  async play() { konsole.push(`play: ${this.src || this.querySelector("source")?.src || ""}`); this.paused = false; }
  pause() { this.paused = true; }
  load() {}
  async requestFullscreen() { this.ownerDocument.fullscreenElement = this; }

  // Ein Klick und was der Browser danach tut: ankreuzen, Formular abschicken oder leeren, ein label an sein Feld
  click(mehr = {}) {
    const ziel = this.closest("button, input, select, textarea, option, label, summary, a[href]");
    if (ziel && gesperrt(ziel)) return;
    const kreuz = ziel?.kreuzt ? ziel : null;
    const vorher = kreuz?.type === "radio" ? [...kreuz.gruppe(), kreuz].find((r) => r.checked) : kreuz?.checked;
    if (kreuz) kreuz.checked = kreuz.type === "radio" || !vorher;
    if (!this.dispatchEvent(new Ereignis("click", mehr))) {
      if (kreuz) kreuz.checked = kreuz.type !== "radio" && vorher;  // mit preventDefault bleibt es, wie es war
      if (kreuz?.type === "radio" && vorher) vorher.checked = true;
      return;
    }
    if (kreuz) { if (kreuz.type !== "radio" || vorher !== kreuz) kreuz.geaendert(); return; }
    if (!ziel) return;
    if (ziel.tagName === "LABEL") {
      const dazu = ziel.htmlFor ? `#${ziel.htmlFor}` : "";
      const feld = dazu ? ziel.ownerDocument.querySelector(dazu) : ziel.querySelector("input, select, textarea");
      if (feld) { feld.focus(); if (feld.kreuzt) feld.click(); }
    } else if (ziel.tagName === "OPTION") {
      const auswahl = ziel.closest("select");
      if (auswahl && !ziel.selected) { auswahl.wahl = ziel; auswahl.geaendert(); }
    } else if (ziel.tagName === "SUMMARY") {
      const mehrdazu = ziel.closest("details");
      if (mehrdazu) {
        // Welle S131 (Kit-BL-802): Von denen mit demselben name ist immer nur eines offen
        const name = mehrdazu.getAttribute("name");
        const zu = !mehrdazu.open && name ? ziel.ownerDocument.querySelectorAll("details").filter((e) => e !== mehrdazu
          && e.open && e.getAttribute("name") === name) : [];
        for (const e of [mehrdazu, ...zu]) {
          e.toggleAttribute("open");
          e.dispatchEvent(new Ereignis("toggle", { bubbles: false }));
        }
      }
    } else if (ziel.tagName === "A") {
      if (ziel.target !== "_blank" && !/^(?:mailto|tel|javascript):/.test(ziel.href)) globalThis.location.assign(ziel.href);
    }
    else if (ziel.form && ziel.type === "submit") ziel.form.requestSubmit(ziel);
    else if (ziel.form && ziel.type === "reset") ziel.form.reset();
    else if (["BUTTON", "INPUT"].includes(ziel.tagName) && ziel.popoverTargetElement?.popover) {
      const wie = (ziel.getAttribute("popovertargetaction") || "").toLowerCase();
      ziel.popoverTargetElement.togglePopover({ show: true, hide: false }[wie]);
    }
  }
  geaendert() { for (const art of ["input", "change"]) this.dispatchEvent(new Ereignis(art)); }
  // Was der Mensch in ein Feld schreibt, auswählt oder ankreuzt
  schreibe(angabe) {
    if (!FELDER.includes(this.tagName)) throw new TypeError(`${this.tagName.toLowerCase()} ist kein Feld zum Schreiben`);
    if (this.disabled || this.readOnly) return;
    this.focus();
    if (this.kreuzt) { if (Boolean(angabe) !== this.checked) this.click(); return; }
    if (this.tagName === "SELECT") {
      const o = this.options.find((x) => !x.disabled && [x.value, x.textContent.trim()].includes(String(angabe)));
      if (!o) throw Object.assign(new Error(`die Auswahl hat keinen Eintrag ${angabe}`), { name: "ReferenceError" });
      if (o.selected) return;
      this.wahl = o;
    } else this.value = this.maxLength > 0 ? String(angabe).slice(0, this.maxLength) : angabe;
    this.geaendert();
  }
  // Eine Taste drücken und loslassen; Enter in einem Feld schickt sein Formular ab, auf einem Knopf drückt es ihn
  taste(key) {
    if (this.dispatchEvent(new Ereignis("keydown", { key, code: key }))) {
      const knopf = this.form?.knopf();
      if (this.tagName === "BUTTON" && (key === "Enter" || key === " ")) this.click();
      else if (key === "Enter" && this.tagName === "INPUT" && this.form) {
        if (knopf) knopf.click(); else this.form.requestSubmit();
      } else if (key === "Escape") esc(this.ownerDocument);
    }
    this.dispatchEvent(new Ereignis("keyup", { key, code: key }));
  }
  matches(text) { return teileSelektor(text).some((kette) => trifft(this, kette)); }
  closest(text) {
    let aktuell = this;
    while (aktuell && aktuell.nodeType === 1) {
      if (aktuell.matches(text)) return aktuell;
      aktuell = aktuell.parentNode;
    }
    return null;
  }
  alle() { return this.children.flatMap((k) => [k, ...k.alle()]); }
  querySelectorAll(text) { const ketten = teileSelektor(text); return this.alle().filter((e) => ketten.some((k) => trifft(e, k))); }
  querySelector(text) { return this.querySelectorAll(text)[0] || null; }
  getElementsByClassName(k) { return this.alle().filter((e) => e.classList.contains(k)); }
  getElementsByTagName(t) { return this.alle().filter((e) => t === "*" || e.tagName === t.toUpperCase()); }
}
for (const n of ["offsetWidth", "offsetHeight", "offsetTop", "offsetLeft", "clientWidth", "clientHeight", "clientTop",
  "clientLeft", "scrollWidth", "scrollHeight"]) {
  Object.defineProperty(Element.prototype, n, { get: () => 0, set(w) { eigen(this, n, w); }, configurable: true });
}
for (const n of ["setPointerCapture", "releasePointerCapture", "hasPointerCapture", "normalize"]) {
  Element.prototype[n] = () => {};
}

// Welle S124 (Kit-BL-786): Rollen. Bis dahin stand scrollY fest auf 0, und kein Test sah einen Knopf, der erst beim
// Rollen kommt. Die Seite rollt an html, wie im Browser; nach dem Handgriff meldet ruhe() das Ereignis einmal.
const gerollt = new Set(), weiten = new WeakMap();
const wieWeit = (ding) => weiten.get(ding) || [0, 0];  // wie weit es gerollt ist: von links, von oben
function rolle(ding, x, y) {
  const alt = wieWeit(ding);
  const neu = [x, y].map((w, i) => (w === undefined || w === null ? alt[i] : Math.max(0, Number(w) || 0)));
  if (neu.every((w, i) => w === alt[i])) return;
  weiten.set(ding, neu);
  gerollt.add(ding);
}
function wohin(ding, [x, y], dazu = false) {  // scrollTo(x, y) oder scrollTo({ top, left, behavior })
  const ziel = x && typeof x === "object" ? [x.left, x.top] : [x, y];
  rolle(ding, ...ziel.map((w, i) => (w === undefined || w === null || !dazu ? w : wieWeit(ding)[i] + (Number(w) || 0))));
}
for (const [n, i] of [["scrollLeft", 0], ["scrollTop", 1]]) {
  Object.defineProperty(Element.prototype, n, { configurable: true, get() { return wieWeit(this)[i]; },
    set(w) { rolle(this, ...(i ? [null, w] : [w, null])); } });
}
for (const n of ["scrollTo", "scroll"]) Element.prototype[n] = function rollt(...a) { wohin(this, a); };
Element.prototype.scrollBy = function rolltWeiter(...a) { wohin(this, a, true); };
// Wo ein Element liegt, weiß hier niemand; nur html und body beginnen oben
Element.prototype.scrollIntoView = function zeigt(wie) {
  const html = this.ownerDocument?.documentElement;
  if ([html, this.ownerDocument?.body].includes(this) && wie !== false && wie?.block !== "end") rolle(html, null, 0);
};

for (const [liste, lesen, schreiben] of [
  [TEXTE, (e, a) => e.getAttribute(a) ?? "", (e, a, w) => e.setAttribute(a, w)],
  [ZAHLEN, (e, a) => (e.hasAttribute(a) ? Number(e.getAttribute(a)) : -1), (e, a, w) => e.setAttribute(a, Math.trunc(w))],
  [SCHALTER, (e, a) => e.hasAttribute(a), (e, a, w) => { e.toggleAttribute(a, Boolean(w)); }],
]) {
  for (const [name, attribut] of Object.entries(liste)) {
    Object.defineProperty(Element.prototype, name, {
      get() {
        if (name === "type" && !this.hasAttribute("type")) return { INPUT: "text", BUTTON: "submit" }[this.tagName] || "";
        return lesen(this, attribut);
      },
      set(wert) { schreiben(this, attribut, wert); },
      configurable: true,
    });
  }
}

class Fragment extends Element {
  constructor(_, dokument) { super("#fragment", dokument); this.nodeType = 11; }
  getElementById(id) { return this.alle().find((e) => e.id === id) || null; }
}

// Das Fenster: das letzte Ziel, bis zu dem ein Ereignis aufsteigt
const fenster = { zuhoerer: new Map(), parentNode: null };
for (const name of ["addEventListener", "removeEventListener", "dispatchEvent"]) fenster[name] = Element.prototype[name];

function zuBindestrich(name) { return String(name).replace(/[A-Z]/g, (b) => `-${b.toLowerCase()}`); }
function zuKamel(name) { return name.replace(/-([a-z])/g, (_, b) => b.toUpperCase()); }

class Dokument {
  constructor() {
    this.documentElement = new Element("html", this);
    this.head = new Element("head", this);
    this.body = new Element("body", this);
    this.documentElement.append(this.head, this.body);
    this.zuhoerer = new Map();
    this.readyState = "complete";
    this.parentNode = fenster;
    this.aktiv = null;
    this.nodeType = 9;
    this.titel = "";
    this.hidden = false;
    this.visibilityState = "visible";
    this.fullscreenElement = null;
    this.defaultView = globalThis;
    this.scrollingElement = this.documentElement;
    this.styleSheets = [];
    this.fonts = { ready: Promise.resolve(), load: async () => [], check: () => true, addEventListener() {} };
    this.kekse = new Map();
  }
  get cookie() { return [...this.kekse].map(([k, v]) => `${k}=${v}`).join("; "); }
  set cookie(text) {
    const [paar, ...regeln] = String(text).split(";");
    const [name, ...wert] = paar.split("=");
    if (regeln.some((r) => /^\s*max-age\s*=\s*(?:0|-)|^\s*expires\s*=.*\b1970\b/i.test(r))) this.kekse.delete(name.trim());
    else this.kekse.set(name.trim(), wert.join("=").trim());
  }
  get location() { return globalThis.location; }
  set location(ziel) { globalThis.location.assign(ziel); }
  get title() { return this.titelElement()?.textContent.trim() ?? this.titel; }  // Welle S121: steht im head der Seite
  set title(text) {
    this.titel = String(text);
    const e = this.titelElement();
    if (e) e.textContent = this.titel;
  }
  titelElement() { return this.head.children.find((e) => e.tagName === "TITLE"); }
  get scripts() { return this.getElementsByTagName("script"); }
  get forms() { return this.getElementsByTagName("form"); }
  get images() { return this.getElementsByTagName("img"); }
  get links() { return this.querySelectorAll("a[href]"); }
  createElementNS(_, tag) { return this.createElement(tag); }
  createComment() { return kommentar(); }
  createRange() { return schluckt("createRange"); }
  importNode(knoten, tief = false) { return knoten.cloneNode(tief); }
  adoptNode(knoten) { knoten.remove(); return knoten; }
  getElementsByClassName(k) { return this.documentElement.getElementsByClassName(k); }
  getElementsByTagName(t) { return this.documentElement.getElementsByTagName(t); }
  getElementsByName(n) { return this.documentElement.alle().filter((e) => e.getAttribute("name") === n); }
  elementFromPoint() { return this.body; }
  elementsFromPoint() { return [this.body]; }
  execCommand() { return true; }
  hasFocus() { return true; }
  async exitFullscreen() { this.fullscreenElement = null; }
  startViewTransition(f) { const fertig = Promise.resolve(f?.()); return { finished: fertig, ready: fertig, updateCallbackDone: fertig }; }
  get activeElement() { return this.aktiv && this.body.contains(this.aktiv) ? this.aktiv : this.body; }
  createElement(tag) { return new Element(tag, this); }
  createDocumentFragment() { return new Fragment("", this); }
  createTextNode(text) { return new TextKnoten(text); }
  getElementById(id) { return this.documentElement.alle().find((e) => e.id === id) || null; }
  querySelector(text) { return this.querySelectorAll(text)[0] || null; }
  querySelectorAll(text) {
    const oben = this.documentElement;
    return [...(oben.matches(text) ? [oben] : []), ...oben.querySelectorAll(text)];
  }
  addEventListener(art, f, wie) { Element.prototype.addEventListener.call(this, art, f, wie); }
  removeEventListener(art, f) { Element.prototype.removeEventListener.call(this, art, f); }
  dispatchEvent(ereignis) { return Element.prototype.dispatchEvent.call(this, ereignis); }
}

// Ein Element aus seiner Beschreibung: tag, id, klasse, daten oder attribute, kinder (Elemente oder Texte)
function neuesElement(dokument, b) {
  const e = dokument.createElement(b.tag || "div");
  for (const [k, v] of Object.entries(b.attribute || {})) e.setAttribute(k, v);
  if (b.id) e.id = b.id;
  if (b.klasse) e.className = b.klasse;
  for (const [k, v] of Object.entries(b.daten || {})) e.dataset[k] = v;
  for (const kind of b.kinder || []) (e.content || e).append(typeof kind === "string" ? kind : neuesElement(dokument, kind));
  return e;
}

// Der Text, wie ihn der Mensch liest: Was eine eigene Zeile oder Zelle hat, ist mit einem Leerzeichen getrennt, und was
// darin versteckt ist, fehlt
const ZEILE = new Set(("ADDRESS ARTICLE ASIDE BLOCKQUOTE BR CAPTION DD DETAILS DIALOG DIV DL DT FIELDSET FIGCAPTION FIGURE "
  + "FOOTER FORM H1 H2 H3 H4 H5 H6 HEADER HR LEGEND LI MAIN NAV OL OPTION P PRE SECTION SUMMARY TABLE TBODY TD TFOOT TH "
  + "THEAD TR UL").split(" "));
function versteckt(e) {
  return e.hidden || e.tagName === "TEMPLATE" || (e.tagName === "DIALOG" && !e.open) || (e.popover && !e.offen)
    || (e.parentNode?.tagName === "DETAILS" && !e.parentNode.open && e.tagName !== "SUMMARY")
    || /(?:^|;)\s*display\s*:\s*none/.test(e.getAttribute("style") || "");
}
function lesbar(e) {
  return e.childNodes.map((k) => (k.nodeType === 3 ? k.data : k.nodeType !== 1 || versteckt(k) ? ""
    : ZEILE.has(k.tagName) ? ` ${lesbar(k)} ` : lesbar(k))).join("");
}

function baum(element, ganz = false, allein = false) {  // ganz: Neben Kindern trägt $text den ganzen Text; allein: ohne Kinder
  const knoten = { tag: element.tagName.toLowerCase() };
  if (element.id) knoten.id = element.id;
  if (element.className) knoten.klasse = element.className;
  const daten = {};
  const attribute = {};
  for (const [k, v] of element.attribute) {
    if (k === "id" || k === "class") continue;
    if (k.startsWith("data-")) daten[zuKamel(k.slice(5))] = v; else attribute[k] = v;
  }
  if (Object.keys(daten).length) knoten.daten = daten;
  if (Object.keys(attribute).length) knoten.attribute = attribute;
  if (element.kreuzt) { if (element.checked) knoten.an = true; }
  else if (FELDER.includes(element.tagName) && element.value) knoten.wert = element.value;
  if (element.popover && element.offen) knoten.offen = true;  // Welle S131 (Kit-BL-802)
  if (allein) return knoten;
  if (element.children.length) {
    knoten.kinder = element.children.map((k) => baum(k, ganz));
    if (ganz) knoten.$text = lesbar(element);
  } else if (element.textContent) knoten.text = element.textContent;
  return knoten;
}

// Welle S77a (Kit-BL-576): {"$zahl": …} und {"$undefiniert": true} aus dem Auftrag wieder als Zahl und undefined, in
// jeder Tiefe; die Platzhalter für das DOM gelten nur oben (argument)
function wieder(w) {
  if (Array.isArray(w)) return w.map(wieder);
  if (w && typeof w === "object") {
    const schluessel = Object.keys(w);
    if (schluessel.length === 1 && typeof w.$zahl === "string") return Number(w.$zahl);
    if (schluessel.length === 1 && w.$undefiniert === true) return undefined;
    return Object.fromEntries(schluessel.map((k) => [k, wieder(w[k])]));
  }
  return w;
}

function alsJson(wert) {
  return JSON.stringify(wert === undefined ? null : wert, (_, w) => {
    if (w === undefined) return null;
    if (typeof w === "number" && !Number.isFinite(w)) return { $zahl: String(w) };  // Welle S77a
    if (typeof w === "function") return "<funktion>";
    if (typeof w === "bigint") return String(w);
    if (w instanceof Element) return baum(w);
    if (w instanceof TextKnoten) return w.data;
    if (w instanceof Map) return Object.fromEntries(w);
    if (w instanceof Set) return [...w];
    return w;
  });
}

class Speicher {
  constructor(anfang) { this.alles = new Map(Object.entries(anfang || {}).map(([k, v]) => [k, String(v)])); }
  get length() { return this.alles.size; }
  key(i) { return [...this.alles.keys()][i] ?? null; }
  getItem(k) { return this.alles.get(String(k)) ?? null; }
  setItem(k, v) { this.alles.set(String(k), String(v)); }
  removeItem(k) { this.alles.delete(String(k)); }
  clear() { this.alles.clear(); }
}

class Formulardaten {
  constructor(formular) {
    this.paare = (formular?.elements || []).filter((e) => e.name && !e.disabled && e.tagName !== "BUTTON"
      && !(e.kreuzt && !e.checked)).map((e) => [e.name, e.value]);
  }
  get(k) { return this.paare.find(([n]) => n === k)?.[1] ?? null; }
  getAll(k) { return this.paare.filter(([n]) => n === k).map(([, v]) => v); }
  has(k) { return this.paare.some(([n]) => n === k); }
  append(k, v) { this.paare.push([k, String(v)]); }
  set(k, v) { this.delete(k); this.append(k, v); }
  delete(k) { this.paare = this.paare.filter(([n]) => n !== k); }
  forEach(f) { this.paare.forEach(([k, v]) => f(v, k, this)); }
  entries() { return this.paare[Symbol.iterator](); }
  keys() { return this.paare.map(([k]) => k)[Symbol.iterator](); }
  values() { return this.paare.map(([, v]) => v)[Symbol.iterator](); }
  [Symbol.iterator]() { return this.entries(); }
}

// Die Adresszeile: #teil springt auf der Seite, jede andere Adresse steht in der Konsole, denn die Seite bleibt hier
class Adresse {
  constructor(anfang) { this.url = new URL(anfang, "http://localhost/"); this.verlauf = null; }
  assign(ziel, ersetzt = false) {
    const neu = new URL(ziel, this.url), alt = this.url;
    if (/#(?:top)?$/i.test(neu.href) && neu.href.split("#")[0] === alt.href.split("#")[0]) {  // "#" springt nach oben
      rolle(globalThis.document.documentElement, null, 0);
    }
    if (neu.hash === alt.hash || neu.href.split("#")[0] !== alt.href.split("#")[0]) {
      if (ziel !== "#" && neu.href !== alt.href) konsole.push(`location: ${ziel}`);
      return;
    }
    this.url = neu;
    if (ersetzt) this.verlauf?.replaceState(null);
    else this.verlauf?.pushState(null);
    Promise.resolve().then(() => meldeSprung(alt, neu));
  }
  replace(ziel) { this.assign(ziel, true); }
  reload() { konsole.push("location.reload"); }
  toString() { return this.url.href; }
}
for (const n of ["href", "pathname", "search", "hash", "origin", "host", "hostname", "protocol", "port"]) {
  Object.defineProperty(Adresse.prototype, n, {
    get() { return this.url[n]; },
    set(w) { this.assign(n === "hash" ? `#${String(w).replace(/^#/, "")}` : n === "search" ? `?${String(w).replace(/^\?/, "")}` : w); },
  });
}

function meldeSprung(alt, neu) {
  fenster.dispatchEvent(new Ereignis("hashchange", { oldURL: alt.href, newURL: neu.href, bubbles: false }));
}

class Verlauf {
  constructor(adresse) { this.adresse = adresse; this.stapel = [[adresse.url, null]]; this.ort = 0; }
  get length() { return this.stapel.length; }
  get state() { return this.stapel[this.ort][1]; }
  pushState(state, _, url) { this.ort += 1; this.stapel.length = this.ort; this.replaceState(state, _, url); }
  replaceState(state, _, url) {
    if (url !== undefined && url !== null) this.adresse.url = new URL(url, this.adresse.url);
    this.stapel[this.ort] = [this.adresse.url, structuredClone(state ?? null)];
  }
  go(n = 0) {
    const ziel = this.stapel[this.ort + n];
    if (!ziel || !n) return;
    this.ort += n;
    const alt = this.adresse.url;
    [this.adresse.url] = ziel;
    Promise.resolve().then(() => {
      fenster.dispatchEvent(new Ereignis("popstate", { state: ziel[1], bubbles: false }));
      if (alt.hash !== ziel[0].hash) meldeSprung(alt, ziel[0]);  // auch Zurück und Vor, wie im Browser (Welle S131)
    });
  }
  back() { this.go(-1); }
  forward() { this.go(1); }
}

// fetch liest nur, was neben der Seite liegt, wie der kleine Server, mit dem der Mensch sie öffnet; ins Netz geht nichts
async function hole(adresse, wie = {}) {
  const url = new URL(adresse?.url ?? adresse, globalThis.location?.href ?? "http://localhost/");
  if (url.origin !== "http://localhost") {
    nurBrowser.add("fetch ins Netz");
    throw new TypeError(`Failed to fetch: ${url.href} ist hier nicht zu erreichen, denn kein Test geht ins Netz`);
  }
  let inhalt = null;
  if ((wie.method || "GET").toUpperCase() === "GET") {
    try { inhalt = readFileSync(resolve(ordner, `.${decodeURIComponent(url.pathname)}`)); } catch { inhalt = null; }
  }
  const text = inhalt === null ? "" : inhalt.toString("utf8"), status = inhalt === null ? 404 : 200;
  const antwort = { ok: status === 200, status, statusText: status === 200 ? "OK" : "Not Found", url: url.href,
    headers: new Headers(), text: async () => text, json: async () => JSON.parse(text), blob: async () => new Blob([text]),
    arrayBuffer: async () => Uint8Array.from(inhalt ?? []).buffer };
  antwort.clone = () => ({ ...antwort });
  return antwort;
}
let ordner = ".";  // der Ordner, den dieser Server ausliefert, etwa src
globalThis.fetch = hole;

const EREIGNISSE = ["", "Custom", "Keyboard", "Mouse", "Pointer", "Input", "Submit", "Focus", "Touch", "Wheel", "Drag",
  "HashChange", "PopState", "Storage", "UI", "Animation", "Transition", "Clipboard", "Composition"];
const TAGS = { Input: "INPUT", Button: "BUTTON", Form: "FORM", Select: "SELECT", TextArea: "TEXTAREA", Option: "OPTION",
  Dialog: "DIALOG", Canvas: "CANVAS", Image: "IMG", Anchor: "A", Div: "DIV", Span: "SPAN", Template: "TEMPLATE",
  Label: "LABEL", LI: "LI", UList: "UL", OList: "OL", Table: "TABLE", TableRow: "TR", Details: "DETAILS", Audio: "AUDIO",
  Video: "VIDEO", Paragraph: "P", FieldSet: "FIELDSET" };
const NUR_BROWSER = ["AudioContext", "webkitAudioContext", "speechSynthesis", "SpeechSynthesisUtterance", "Notification",
  "Worker", "SharedWorker", "BroadcastChannel", "indexedDB", "caches", "WebSocket", "EventSource", "XMLHttpRequest",
  "DOMParser", "XMLSerializer", "FileReader", "MediaRecorder", "OffscreenCanvas", "PerformanceObserver", "XPathResult",
  "RTCPeerConnection", "getSelection", "Path2D", "ImageData", "createImageBitmap", "visualViewport"];

function welt(name, wert) { Object.defineProperty(globalThis, name, { value: wert, configurable: true, writable: true }); }

// Alles, was ein Skript im Browser sonst noch ohne import vorfindet
function wieImBrowser(dokument, adresse, titel) {
  const ort = new Adresse(adresse), art = (ist) => class { static [Symbol.hasInstance](x) { return Boolean(ist(x)); } };
  Object.defineProperty(globalThis, "location", { get: () => ort, set: (z) => { ort.assign(z); }, configurable: true });
  if (titel || !dokument.titelElement()) dokument.title = titel || "";
  for (const n of EREIGNISSE) welt(`${n}Event`, EigenesEreignis);
  for (const n of ["HTMLElement", "Element", "SVGElement"]) welt(n, Element);
  for (const [n, tag] of Object.entries(TAGS)) welt(`HTML${n}Element`, art((x) => x?.tagName === tag));
  welt("Node", Object.assign(art((x) => x?.nodeType), { ELEMENT_NODE: 1, TEXT_NODE: 3, COMMENT_NODE: 8, DOCUMENT_NODE: 9 }));
  welt("DocumentFragment", Fragment);
  welt("Document", Dokument);
  welt("Text", TextKnoten);
  welt("Comment", function Comment() { return kommentar(); });
  welt("Option", function Option(text = "", wert, vor = false, an = false) {
    const o = Object.assign(dokument.createElement("option"), { textContent: text });
    if (wert !== undefined) o.value = wert;
    if (vor || an) o.setAttribute("selected", "");
    return o;
  });
  welt("Image", function Image() { return dokument.createElement("img"); });
  welt("Audio", function Audio(src = "") { return Object.assign(dokument.createElement("audio"), src ? { src } : {}); });
  for (const n of NUR_BROWSER) {
    Object.defineProperty(globalThis, n, { get: () => schluckt(n), set(w) { welt(n, w); }, configurable: true });
  }
  const sieht = (mehr) => class {  // jedes beobachtete Element ist einmal zu sehen
    constructor(f) { this.f = f; }
    observe(target) { Promise.resolve().then(() => this.f([{ target, ...mehr }], this)); }
    unobserve() {}
    disconnect() {}
    takeRecords() { return []; }
  };
  welt("IntersectionObserver", sieht({ isIntersecting: true, intersectionRatio: 1 }));
  welt("ResizeObserver", sieht({ contentRect: { width: 0, height: 0 }, borderBoxSize: [], contentBoxSize: [] }));
  welt("MutationObserver", class { constructor() { nurBrowser.add("MutationObserver"); } observe() {} disconnect() {} takeRecords() { return []; } });
  welt("customElements", { define() { nurBrowser.add("customElements"); }, get() {}, whenDefined: () => new Promise(() => {}) });
  ort.verlauf = new Verlauf(ort);
  welt("history", ort.verlauf);
  const nav = { language: "de-DE", languages: ["de-DE", "de"], onLine: true, userAgent: "Bruecke", platform: "Linux",
    maxTouchPoints: 0, hardwareConcurrency: 4, cookieEnabled: true, vibrate: () => true, sendBeacon: () => true,
    clipboard: { writeText: async (t) => { konsole.push(`clipboard: ${t}`); }, readText: async () => "", write: async () => {} },
    share: async (w) => { konsole.push(`share: ${w?.url ?? w?.text ?? w?.title ?? ""}`); }, canShare: () => true };
  const fehlt = ["serviceWorker", "mediaDevices", "geolocation", "wakeLock", "permissions", "storage", "bluetooth", "usb"];
  welt("navigator", new Proxy(nav, { get: (o, n) => (n in o || !fehlt.includes(n) ? o[n] : schluckt(`navigator.${n}`)) }));
  for (const n of ["self", "top", "parent", "frames"]) welt(n, globalThis);
  for (const [n, w] of Object.entries({ innerWidth: 1280, innerHeight: 800, outerWidth: 1280, outerHeight: 800,
    devicePixelRatio: 1, screenX: 0, screenY: 0, isSecureContext: true })) welt(n, w);
  const html = dokument.documentElement;
  for (const [n, i] of [["scrollX", 0], ["pageXOffset", 0], ["scrollY", 1], ["pageYOffset", 1]]) {
    Object.defineProperty(globalThis, n, { get: () => wieWeit(html)[i], set(w) { welt(n, w); }, configurable: true });
  }
  for (const n of ["scrollTo", "scroll", "scrollBy"]) welt(n, (...a) => html[n](...a));
  welt("screen", { width: 1280, height: 800, availWidth: 1280, availHeight: 800, colorDepth: 24,
    orientation: { type: "landscape-primary", angle: 0, addEventListener() {}, lock: async () => {} } });
  for (const n of ["close", "stop", "focus", "blur", "moveTo", "resizeTo", "reportError"]) welt(n, () => {});
  welt("print", () => { konsole.push("print"); });
  welt("open", (ziel = "") => { konsole.push(`open: ${ziel}`); return null; });
  welt("getComputedStyle", (e) => { nurBrowser.add("getComputedStyle"); return e.style; });
  welt("CSS", { escape: (t) => String(t).replace(/[^\p{L}\p{N}_-]/gu, (z) => `\\${z}`), supports: () => true });
  welt("requestIdleCallback", (f) => setTimeout(() => f({ didTimeout: false, timeRemaining: () => 10 }), 1));
  welt("cancelIdleCallback", (nr) => clearTimeout(nr));
}

// Lässt fertig werden, was der Code angestoßen hat (await, Promise); ein Fehler darin gilt wie ein geworfener
const kurz = setImmediate;
const spaet = [];
process.on("unhandledRejection", (grund) => spaet.push(grund));
async function ruhe() {
  await new Promise((weiter) => { kurz(weiter); });
  if (spaet.length) throw spaet.shift();
  // Was der Code gerollt hat, meldet der Browser danach; eine Seite, die im Zuhörer immer weiter rollt, endet hier
  for (let n = 0; gerollt.size && n < 100; n += 1) {
    const [ding] = gerollt;
    gerollt.delete(ding);
    melde(ding);
    await new Promise((weiter) => { kurz(weiter); });
    if (spaet.length) throw spaet.shift();
  }
  gerollt.clear();
}
// Rollt die Seite, erfährt es das Dokument und dann das Fenster; ein Element erfährt es nur selbst
function melde(ding) {
  const seite = ding.ownerDocument.documentElement === ding;
  (seite ? ding.ownerDocument : ding).dispatchEvent(new Ereignis("scroll", { bubbles: seite }));
}

// Welle S105 (Kit-BL-715): Die Zeit steht, bis der Test sie vorstellt. Vorher lief setInterval in echt, der Lauf endete
// nie, und ein Programm mit einer Uhr galt nach 60 Sekunden als Endlosschleife.
class Uhr {
  constructor(anfang) {
    const Echt = Date, uhr = this;
    this.jetzt = anfang ? new Echt(anfang).getTime() : Echt.now();
    if (Number.isNaN(this.jetzt)) throw new TypeError(`uhr ist keine Zeit: ${anfang}`);
    this.start = this.jetzt;
    this.plan = new Map();
    this.nummer = 0;
    globalThis.Date = class Date extends Echt {
      constructor(...teile) { if (teile.length) super(...teile); else super(uhr.jetzt); }
      static now() { return uhr.jetzt; }
    };
    Object.defineProperty(performance, "now", { value: () => uhr.jetzt - uhr.start, configurable: true });
    globalThis.setTimeout = (f, ms, ...teile) => this.stelle(f, ms, teile, false);
    globalThis.setInterval = (f, ms, ...teile) => this.stelle(f, ms, teile, true);
    globalThis.requestAnimationFrame = (f) => this.stelle(() => f(uhr.jetzt - uhr.start), 16, [], false);
    for (const n of ["clearTimeout", "clearInterval", "cancelAnimationFrame"]) {
      globalThis[n] = (nr) => { this.plan.delete(nr); };
    }
  }
  stelle(f, ms, teile, immer) {
    const spanne = Math.max(immer ? 1 : 0, Number(ms) || 0);
    this.nummer += 1;
    this.plan.set(this.nummer, { nr: this.nummer, wann: this.jetzt + spanne, spanne, immer, f, teile });
    return this.nummer;
  }
  naechster(auchImmer = true) {
    return [...this.plan.values()].filter((t) => auchImmer || !t.immer).sort((a, b) => a.wann - b.wann || a.nr - b.nr)[0];
  }
  async vor(ms) {
    const ziel = this.jetzt + ms;
    for (let t = this.naechster(), n = 0; t && t.wann <= ziel; t = this.naechster(), n += 1) {
      if (n >= 100000) throw new RangeError("mehr als 100000 Aufrufe der Uhr in einem Schritt");
      this.jetzt = Math.max(this.jetzt, t.wann);
      if (t.immer) t.wann += t.spanne; else this.plan.delete(t.nr);
      t.f(...t.teile);
      await ruhe();
    }
    this.jetzt = ziel;
  }
  // Wartet auf das Ergebnis einer Funktion; hängt es an der Uhr, geht sie so weit vor wie nötig, hängt es an einem
  // Klick, kommt es nicht, und die Ereignisse des Tests sind dran
  async bis(versprechen) {
    let offen = true;
    const fertig = Promise.resolve(versprechen).finally(() => { offen = false; });
    fertig.catch(() => {});
    await ruhe();
    for (let t = this.naechster(false); offen && t; t = this.naechster(false)) {
      await this.vor(Math.max(0, t.wann - this.jetzt));
    }
    return offen ? undefined : fertig;
  }
}

function offenePopover(dokument) { return dokument.querySelectorAll("[popover]").filter((e) => e.offen && e.popover === "auto"); }

// Welle S131 (Kit-BL-802): Ein Klick daneben schließt ein Popover, außer auf dem Knopf, der es öffnete: Der klappt es zu
function daneben(dokument, e) {
  const knopf = e.closest("[popovertarget]")?.popoverTargetElement;
  for (const p of offenePopover(dokument)) if (!p.contains(e) && p !== knopf) p.hidePopover();
}

// Esc schließt, was zuletzt aufging: erst ein Popover, dann den Dialog; an dem kann cancel es verhindern
function esc(dokument) {
  const popover = offenePopover(dokument).pop();
  if (popover) { popover.hidePopover(); return; }
  const dialog = dokument.querySelectorAll("dialog").filter((e) => e.open && e.modal).pop();
  if (dialog?.dispatchEvent(new Ereignis("cancel", { bubbles: false }))) dialog.close();
}

// Lädt ein Modul der Seite. Wartet es ganz oben auf die Uhr (await), und sonst ist nichts mehr zu tun, geht sie weiter;
// vorher endete Node dann mit Code 13 (Welle S131, Kit-BL-802)
async function lade(modul, uhr) {
  const weiter = () => {
    const t = uhr.naechster(false);
    if (t) uhr.vor(Math.max(0, t.wann - uhr.jetzt));
  };
  process.on("beforeExit", weiter);
  try {
    return await import(pathToFileURL(resolve(modul)).href);
  } finally {
    process.off("beforeExit", weiter);
  }
}

// Ein Ereignis des Tests: [wahl, art] oder [wahl, art, angabe]
async function handle(dokument, uhr, [wahl, art, angabe]) {
  if (art === "warte") { await uhr.vor(Number(angabe) || 0); return; }
  let e = wahl === "document" ? dokument : wahl === "window" ? fenster : dokument.querySelector(wahl);
  if (!e) throw Object.assign(new Error(`kein Element zu ${wahl}`), { name: "ReferenceError" });
  // Wer das Formular selbst anklickt, meint seinen Knopf: Der hat oft keine id (Welle S106, Kit-BL-730)
  if (art === "click" && e.tagName === "FORM") e = e.knopf() || e;
  const mehr = angabe && typeof angabe === "object" ? angabe : {};
  if (art === "scroll" && angabe !== undefined && angabe !== null) {  // der Mensch rollt, Kit-BL-786
    const seite = [fenster, dokument, dokument.documentElement, dokument.body].includes(e);
    const ding = seite ? dokument.documentElement : e;
    if (angabe === mehr) rolle(ding, mehr.x ?? mehr.left ?? mehr.scrollX, mehr.y ?? mehr.top ?? mehr.scrollY);
    else rolle(ding, null, angabe);
    gerollt.delete(ding);
    melde(ding);
    await ruhe();
    return;
  }
  if ((art === "input" || art === "change") && angabe !== undefined && angabe !== mehr) e.schreibe(angabe);
  else if (e.nodeType === 1 && (art === "click" || art === "dblclick")) {
    for (let i = 0; i < (art === "click" ? 1 : 2); i += 1) {
      if (!gesperrt(e)) for (const vor of ["pointerdown", "mousedown"]) e.dispatchEvent(new Ereignis(vor, mehr));
      (e.closest("button, input, select, textarea, [tabindex]") || dokument.body).focus();
      if (!gesperrt(e)) for (const nach of ["pointerup", "mouseup"]) e.dispatchEvent(new Ereignis(nach, mehr));
      daneben(dokument, e);
      e.click(mehr);
      await ruhe();
    }
    if (art === "dblclick") e.dispatchEvent(new Ereignis("dblclick", mehr));
  } else if (art === "keydown" && typeof angabe === "string" && e.nodeType === 1) e.taste(angabe);
  else if (typeof angabe === "string" && art.startsWith("key")) {
    e.dispatchEvent(new Ereignis(art, { key: angabe, code: angabe }));
  } else if (art === "submit" && e.tagName === "FORM") e.requestSubmit();
  else if (art === "focus" && e.nodeType === 1) e.focus();
  else if (art === "blur" && e.nodeType === 1) { e.focus(); e.blur(); } else e.dispatchEvent(new Ereignis(art, mehr));
  await ruhe();
}

// Welle S121 (Kit-BL-772): was matchMedia sagt. Ohne breite und dunkel im Auftrag trifft nichts zu, wie bisher
function medium(text, breite, dunkel) {
  const px = (zahl, einheit) => Number(zahl) * (einheit === "px" ? 1 : 16);
  const teil = (t) => {
    const w = t.trim().replace(/^\(|\)$/g, "").trim().toLowerCase();
    if (/^(?:only\s+)?(?:screen|all)$/.test(w)) return true;
    let m = /^prefers-color-scheme\s*:\s*(dark|light)$/.exec(w);
    if (m) return typeof dunkel === "boolean" && (m[1] === "dark") === dunkel;
    if (typeof breite !== "number") return false;
    m = /^(min|max)-width\s*:\s*([\d.]+)(px|em|rem)$/.exec(w);
    if (m) return m[1] === "min" ? breite >= px(m[2], m[3]) : breite <= px(m[2], m[3]);
    m = /^width\s*(<=|>=|<|>)\s*([\d.]+)(px|em|rem)$/.exec(w);
    if (!m) return false;
    const grenze = px(m[2], m[3]);
    return { "<": breite < grenze, ">": breite > grenze, "<=": breite <= grenze, ">=": breite >= grenze }[m[1]];
  };
  return String(text).split(",").some((liste) => liste.trim().split(/\s+and\s+/i).every(teil));
}

// Wo im Projekt der Fehler entstand, das Innerste zuerst, etwa ["src/logik/regeln.js:12"]; leer, wenn nur die Brücke im
// Stapel steht
function stellenVon(e) {
  const wurzel = pathToFileURL(`${process.cwd()}/`).href;
  const alle = [...String(e?.stack || "").matchAll(/(file:\/\/[^\s()]+?):(\d+)/g)]
    .filter(([, datei]) => datei.startsWith(wurzel) && datei !== import.meta.url)
    .map(([, datei, zeile]) => `${decodeURI(datei.slice(wurzel.length))}:${zeile}`);
  return [...new Set(alle)];
}

// Erst wenn die Antwort draußen ist, endet Node, auch wenn der Code noch eine Uhr laufen hat
function antworte(antwort) { process.stdout.write(`${JSON.stringify(antwort)}\n`, () => process.exit(0)); }

async function lauf() {
  let auftrag;
  try {
    auftrag = JSON.parse(readFileSync(0, "utf8"));
  } catch (e) {  // Welle S77a (Kit-BL-577): Den Auftrag nicht lesen zu können, liegt am Aufruf, nicht am Code
    antworte({ bruecke: `der Auftrag ist kein JSON: ${e.message}` });
    return;
  }
  const aufrufe = {};
  let dokument = null;
  let uhr = null;
  let speicher = null;
  if (auftrag.dom || auftrag.seite) {
    dokument = new Dokument();
    dokument.documentElement.parentNode = dokument;  // Ereignisse steigen bis zum Dokument und zum Fenster auf
    for (const kind of auftrag.kopf || []) if (typeof kind !== "string") dokument.head.append(neuesElement(dokument, kind));
    for (const [e, tag] of [[dokument.documentElement, "html"], [dokument.head, "head"], [dokument.body, "body"]]) {
      for (const [k, v] of Object.entries(auftrag.eigen?.[tag] || {})) e.setAttribute(k, v);
    }
    globalThis.document = dokument;
    globalThis.window = globalThis;
    const [erster, ...weg] = (auftrag.adresse || auftrag.modul || "").split("/");
    ordner = weg.length ? erster : ".";
    wieImBrowser(dokument, auftrag.adresse ? `/${weg.join("/") || erster}` : "/", auftrag.titel);
    globalThis.FormData = Formulardaten;
    for (const n of ["addEventListener", "removeEventListener", "dispatchEvent"]) globalThis[n] = (...a) => fenster[n](...a);
    globalThis.matchMedia = (media) => ({ matches: medium(media, auftrag.breite, auftrag.dunkel), media, addEventListener() {},
      removeEventListener() {}, addListener() {}, removeListener() {} });
    if (typeof auftrag.breite === "number") for (const n of ["innerWidth", "outerWidth"]) welt(n, auftrag.breite);
    const antworten = [...(auftrag.antworten || [])];
    globalThis.alert = (text) => { konsole.push(`alert: ${text}`); };
    const frage = (art, sonst) => (text) => { konsole.push(`${art}: ${text}`); return antworten.length ? antworten.shift() : sonst; };
    globalThis.confirm = frage("confirm", true);
    globalThis.prompt = frage("prompt", null);
    speicher = new Speicher(auftrag.speicher);
    for (const [n, w] of [["localStorage", speicher], ["sessionStorage", new Speicher()]]) {
      Object.defineProperty(globalThis, n, { value: w, configurable: true, writable: true });
    }
  }
  const argument = (a) => {
    if (a && typeof a === "object" && !Array.isArray(a)) {
      if (a.$document) return dokument;
      if (a.$element) {
        const e = neuesElement(dokument, a.$element);
        dokument.body.appendChild(e);
        return e;
      }
      if (a.$selektor) {
        const e = dokument.querySelector(a.$selektor);
        if (!e && auftrag.body?.length) {  // auf einer Seite des Projekts ist es ein Fehler, sonst null wie im Browser
          throw Object.assign(new Error(`kein Element zu ${a.$selektor}`), { name: "ReferenceError" });
        }
        return e;
      }
      if (a.$merker) {
        aufrufe[a.$merker] = [];
        return (...werte) => { aufrufe[a.$merker].push(JSON.parse(alsJson(werte))); };
      }
    }
    return wieder(a);
  };
  try {
    let wert = null;
    if (dokument) uhr = new Uhr(auftrag.uhr);
    if (auftrag.seite) {
      for (const kind of auftrag.seite.body || []) {
        dokument.body.append(typeof kind === "string" ? kind : neuesElement(dokument, kind));
      }
      for (const m of auftrag.seite.module || []) await lade(m, uhr);
      dokument.dispatchEvent(new Ereignis("DOMContentLoaded"));
      fenster.dispatchEvent(new Ereignis("load"));
      await ruhe();
    } else {
      for (const kind of auftrag.body || []) {
        dokument.body.append(typeof kind === "string" ? kind : neuesElement(dokument, kind));
      }
      const modul = await import(pathToFileURL(resolve(auftrag.modul)).href);
      if (!(auftrag.funktion in modul)) {
        throw Object.assign(new Error(`${auftrag.modul} exportiert ${auftrag.funktion} nicht`), { name: "ReferenceError" });
      }
      const argumente = (auftrag.argumente || []).map(argument);
      const ziel = modul[auftrag.funktion];
      wert = typeof ziel !== "function" ? ziel : uhr ? await uhr.bis(ziel(...argumente)) : await ziel(...argumente);
    }
    await ruhe();
    const zuhoerer = [];
    let zwischen = {};  // localStorage vor dem Ereignis mit dieser Nummer, ab 0 (Welle S106, Kit-BL-728)
    for (const ereignis of auftrag.ereignisse || []) {
      if (zuhoerer.length === auftrag.zwischen) zwischen = Object.fromEntries(speicher.alles);
      gerufen = 0;
      await handle(dokument, uhr, ereignis);
      zuhoerer.push(gerufen);
    }
    const antwort = { wert: JSON.parse(alsJson(wert)), konsole, nur_browser: [...nurBrowser] };
    if (dokument) {
      const fokus = dokument.activeElement === dokument.body ? {} : baum(dokument.activeElement, true);
      Object.assign(antwort, { dom: baum(dokument.body, true), kopf: baum(dokument.head, true),
        html: baum(dokument.documentElement, false, true), aufrufe, speicher: Object.fromEntries(speicher.alles),
        fokus, zuhoerer, titel: String(dokument.title), zwischen, gerollt: dokument.documentElement.scrollTop });
    }
    antworte(antwort);
  } catch (e) {
    const name = (e && e.name) || "Error";
    const nachricht = e && e.message !== undefined ? e.message : String(e);
    antworte({ fehler: { name, nachricht, stellen: stellenVon(e), nur_browser: [...nurBrowser] }, konsole });
  }
}

await lauf();
