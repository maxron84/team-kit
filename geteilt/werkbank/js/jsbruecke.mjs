// Die Brücke von pytest zu JavaScript (vom T.E.A.M.-Kit, Kit-BL-395, Welle S75a). Nicht von Hand ändern: Ein Update
// des Kits legt sie neu ab. Aufruf: node tests/jsbruecke.mjs < auftrag.json, in der Wurzel des Projekts.
//
// Auftrag (JSON): {"modul": "src/x.js", "funktion": "f", "argumente": [...], "dom": false, "ereignisse": [[wahl, art]]}
// Antwort: eine Zeile JSON auf stdout: {"wert": …, "konsole": […]} oder {"fehler": {"name": …, "nachricht": …}}; mit
// "dom": true dazu "dom" (der Baum von document.body) und "aufrufe" (je Merker die Argumente seiner Aufrufe).
//
// Ein Argument kann ein Platzhalter sein: {"$document": true} ist das Dokument, {"$element": {"tag": "main", "id":
// "spiel"}} ein neues Element im body, {"$selektor": "#spiel"} das erste Element dazu, {"$merker": "klicks"} eine
// Funktion, die ihre Aufrufe merkt. Das DOM ist eine kleine Attrappe, kein Browser: Elemente, Text, Klassen, dataset,
// Attribute, Ereignisse mit Aufsteigen, querySelector mit einfachen Selektoren; innerHTML nur zum Leeren.
// Seit Welle S75d: {"seite": {"body": [...], "module": ["src/main.js"]}} baut statt eines Aufrufs den body der Seite,
// lädt ihre Module, schickt DOMContentLoaded und load und dann die Ereignisse; ein Element trägt auch "kinder".
// Seit Welle S77a: Zahlen, die JSON nicht kennt, gehen in beide Richtungen als {"$zahl": "NaN"} (auch "Infinity" und
// "-Infinity"), in jeder Tiefe; {"$undefiniert": true} ist undefined. Ist der Auftrag kein JSON, kommt
// {"bruecke": …}: Das liegt am Aufruf des Tests, nicht am Code.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const konsole = [];
for (const art of ["log", "info", "warn", "error", "debug"]) {
  // Welle S77a: Zahlen und andere einfache Werte, wie Node sie schreibt (NaN, nicht null)
  console[art] = (...teile) => konsole.push(teile.map((t) => (typeof t === "string" ? t
    : t === null || (typeof t !== "object" && typeof t !== "function") ? String(t) : JSON.stringify(t))).join(" "));
}

class Ereignis {
  constructor(type, eigenschaften = {}) {
    this.type = type;
    this.bubbles = eigenschaften.bubbles !== false;
    this.target = null;
    this.currentTarget = null;
    this.defaultPrevented = false;
    this.angehalten = false;
    Object.assign(this, eigenschaften);
  }
  preventDefault() { this.defaultPrevented = true; }
  stopPropagation() { this.angehalten = true; }
}

class TextKnoten {
  constructor(text) {
    this.nodeType = 3;
    this.data = String(text);
    this.parentNode = null;
  }
  get textContent() { return this.data; }
  set textContent(wert) { this.data = String(wert); }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
}

function teileSelektor(text) {
  // "main .zelle[data-z='3'], #a > b" -> Liste von Ketten aus [Verbinder, Teil]
  return text.split(",").map((kette) => {
    const schritte = [];
    const re = /\s*(>)?\s*([^\s>]+)/g;
    let m;
    while ((m = re.exec(kette.trim())) !== null) schritte.push([m[1] ? ">" : " ", m[2]]);
    return schritte;
  });
}

function passt(element, teil) {
  const re = /([#.]?[\w-]+|\[[^\]]+\]|\*)/g;
  let m;
  while ((m = re.exec(teil)) !== null) {
    const s = m[1];
    if (s === "*") continue;
    if (s[0] === "#") { if (element.id !== s.slice(1)) return false; continue; }
    if (s[0] === ".") { if (!element.classList.contains(s.slice(1))) return false; continue; }
    if (s[0] === "[") {
      const a = /^\[\s*([\w-]+)\s*(?:=\s*(["']?)(.*?)\2)?\s*\]$/.exec(s);
      if (!a) throw new Error(`Selektor nicht verstanden: ${s}`);
      if (!element.hasAttribute(a[1])) return false;
      if (a[3] !== undefined && element.getAttribute(a[1]) !== a[3]) return false;
      continue;
    }
    if (element.tagName !== s.toUpperCase()) return false;
  }
  return true;
}

function trifft(element, kette) {
  let i = kette.length - 1;
  if (!passt(element, kette[i][1])) return false;
  let aktuell = element;
  while (i > 0) {
    const verbinder = kette[i][0];
    i -= 1;
    if (verbinder === ">") {
      aktuell = aktuell.parentNode;
      if (!aktuell || aktuell.nodeType !== 1 || !passt(aktuell, kette[i][1])) return false;
    } else {
      do { aktuell = aktuell.parentNode; } while (aktuell && aktuell.nodeType === 1 && !passt(aktuell, kette[i][1]));
      if (!aktuell || aktuell.nodeType !== 1) return false;
    }
  }
  return true;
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
    this.style = {};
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
  knoten(k) { return typeof k === "string" || typeof k === "number" ? new TextKnoten(k) : k; }
  appendChild(kind) {
    if (kind.parentNode) kind.parentNode.removeChild(kind);
    kind.parentNode = this;
    this.childNodes.push(kind);
    return kind;
  }
  append(...kinder) { kinder.forEach((k) => this.appendChild(this.knoten(k))); }
  prepend(...kinder) {
    kinder.reverse().forEach((k) => {
      const knoten = this.knoten(k);
      if (knoten.parentNode) knoten.parentNode.removeChild(knoten);
      knoten.parentNode = this;
      this.childNodes.unshift(knoten);
    });
  }
  insertBefore(neu, vor) {
    if (vor === null || vor === undefined) return this.appendChild(neu);
    if (neu.parentNode) neu.parentNode.removeChild(neu);
    const i = this.childNodes.indexOf(vor);
    if (i < 0) throw new Error("insertBefore: der Bezug ist kein Kind");
    neu.parentNode = this;
    this.childNodes.splice(i, 0, neu);
    return neu;
  }
  removeChild(kind) {
    const i = this.childNodes.indexOf(kind);
    if (i < 0) throw new Error("removeChild: kein Kind");
    this.childNodes.splice(i, 1);
    kind.parentNode = null;
    return kind;
  }
  remove() { if (this.parentNode) this.parentNode.removeChild(this); }
  replaceChildren(...kinder) {
    for (const k of this.childNodes) k.parentNode = null;
    this.childNodes = [];
    this.append(...kinder);
  }
  replaceWith(...neu) {
    const eltern = this.parentNode;
    if (!eltern) return;
    const i = eltern.childNodes.indexOf(this);
    this.remove();
    neu.map((k) => this.knoten(k)).forEach((k, j) => {
      if (k.parentNode) k.parentNode.removeChild(k);
      k.parentNode = eltern;
      eltern.childNodes.splice(i + j, 0, k);
    });
  }
  addEventListener(art, f) {
    if (!this.zuhoerer.has(art)) this.zuhoerer.set(art, []);
    if (!this.zuhoerer.get(art).includes(f)) this.zuhoerer.get(art).push(f);
  }
  removeEventListener(art, f) {
    const liste = this.zuhoerer.get(art) || [];
    const i = liste.indexOf(f);
    if (i >= 0) liste.splice(i, 1);
  }
  dispatchEvent(ereignis) {
    ereignis.target = this;
    let aktuell = this;
    while (aktuell) {
      ereignis.currentTarget = aktuell;
      for (const f of [...(aktuell.zuhoerer?.get(ereignis.type) || [])]) f.call(aktuell, ereignis);
      if (!ereignis.bubbles || ereignis.angehalten) break;
      aktuell = aktuell.parentNode;
    }
    return !ereignis.defaultPrevented;
  }
  click() { this.dispatchEvent(new Ereignis("click")); }
  focus() {}
  blur() {}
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
  }
  createElement(tag) { return new Element(tag, this); }
  createTextNode(text) { return new TextKnoten(text); }
  getElementById(id) { return this.documentElement.alle().find((e) => e.id === id) || null; }
  querySelector(text) { return this.documentElement.querySelector(text); }
  querySelectorAll(text) { return this.documentElement.querySelectorAll(text); }
  addEventListener(art, f) { Element.prototype.addEventListener.call(this, art, f); }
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
  for (const kind of b.kinder || []) e.append(typeof kind === "string" ? kind : neuesElement(dokument, kind));
  return e;
}

function baum(element) {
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
  if (element.children.length) knoten.kinder = element.children.map(baum);
  else if (element.textContent) knoten.text = element.textContent;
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

async function lauf() {
  let auftrag;
  try {
    auftrag = JSON.parse(readFileSync(0, "utf8"));
  } catch (e) {  // Welle S77a (Kit-BL-577): Den Auftrag nicht lesen zu können, liegt am Aufruf, nicht am Code
    process.stdout.write(`${JSON.stringify({ bruecke: `der Auftrag ist kein JSON: ${e.message}` })}\n`);
    return;
  }
  const aufrufe = {};
  let dokument = null;
  const fenster = new Map();
  if (auftrag.dom || auftrag.seite) {
    dokument = new Dokument();
    dokument.documentElement.parentNode = dokument;  // Ereignisse steigen bis zum Dokument auf
    globalThis.document = dokument;
    globalThis.window = globalThis;
    globalThis.Event = Ereignis;
    globalThis.CustomEvent = Ereignis;
    globalThis.addEventListener = (art, f) => { if (!fenster.has(art)) fenster.set(art, []); fenster.get(art).push(f); };
    globalThis.removeEventListener = (art, f) => {
      const liste = fenster.get(art) || [];
      if (liste.includes(f)) liste.splice(liste.indexOf(f), 1);
    };
  }
  const argument = (a) => {
    if (a && typeof a === "object" && !Array.isArray(a)) {
      if (a.$document) return dokument;
      if (a.$element) {
        const e = neuesElement(dokument, a.$element);
        dokument.body.appendChild(e);
        return e;
      }
      if (a.$selektor) return dokument.querySelector(a.$selektor);
      if (a.$merker) {
        aufrufe[a.$merker] = [];
        return (...werte) => { aufrufe[a.$merker].push(JSON.parse(alsJson(werte))); };
      }
    }
    return wieder(a);
  };
  try {
    let wert = null;
    if (auftrag.seite) {
      for (const kind of auftrag.seite.body || []) {
        dokument.body.append(typeof kind === "string" ? kind : neuesElement(dokument, kind));
      }
      for (const m of auftrag.seite.module || []) await import(pathToFileURL(resolve(m)).href);
      dokument.dispatchEvent(new Ereignis("DOMContentLoaded"));
      for (const f of [...(fenster.get("load") || [])]) f(new Ereignis("load"));
    } else {
      const modul = await import(pathToFileURL(resolve(auftrag.modul)).href);
      if (!(auftrag.funktion in modul)) {
        throw Object.assign(new Error(`${auftrag.modul} exportiert ${auftrag.funktion} nicht`), { name: "ReferenceError" });
      }
      const argumente = (auftrag.argumente || []).map(argument);
      const ziel = modul[auftrag.funktion];
      wert = typeof ziel === "function" ? await ziel(...argumente) : ziel;
    }
    for (const [wahl, art] of auftrag.ereignisse || []) {
      const e = dokument.querySelector(wahl);
      if (!e) throw Object.assign(new Error(`kein Element zu ${wahl}`), { name: "ReferenceError" });
      e.dispatchEvent(new Ereignis(art));
    }
    const antwort = { wert: JSON.parse(alsJson(wert)), konsole };
    if (dokument) Object.assign(antwort, { dom: baum(dokument.body), aufrufe });
    process.stdout.write(`${JSON.stringify(antwort)}\n`);
  } catch (e) {
    const name = (e && e.name) || "Error";
    const nachricht = e && e.message !== undefined ? e.message : String(e);
    process.stdout.write(`${JSON.stringify({ fehler: { name, nachricht }, konsole })}\n`);
  }
}

await lauf();
