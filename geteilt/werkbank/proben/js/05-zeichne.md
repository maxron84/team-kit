# Das Gitter ins DOM zeichnen
Ziel: src/zeichne.js
Befehl: node --test tests/zeichne.test.js

## Auftrag

Lege `src/zeichne.js` an, ein ES-Modul ohne Abhängigkeiten. Es exportiert `zeichne(gitter, wurzel, dok)`. Ein Gitter ist ein Array von Zeilen, jede Zeile ein Array von Werten. `wurzel` ist ein Element im DOM, `dok` das Dokument (im Browser `document`). Die Funktion:

- leert `wurzel` mit `wurzel.replaceChildren()`;
- hängt je Zeile ein `div` mit der Klasse `zeile` an `wurzel`, in der Folge der Zeilen;
- hängt in jedes `div.zeile` je Feld ein `div` mit der Klasse `zelle`, in der Folge der Spalten; es trägt `dataset.z` und `dataset.s` (Zeile und Spalte als Text, ab `"0"`) und als `textContent` den Wert als Text (`String(wert)`);
- nutzt vom DOM nur `dok.createElement`, `element.className`, `element.dataset`, `element.textContent`, `element.appendChild` und `wurzel.replaceChildren`.

## Prüfung tests/zeichne.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { zeichne } from "../src/zeichne.js";

class Element {
  constructor(tag) {
    this.tagName = tag.toUpperCase();
    this.children = [];
    this.className = "";
    this.dataset = {};
    this.textContent = "";
  }
  appendChild(kind) {
    this.children.push(kind);
    return kind;
  }
  replaceChildren(...kinder) {
    this.children = [...kinder];
  }
}
const dok = { createElement: (tag) => new Element(tag) };

test("Zeilen und Zellen", () => {
  const wurzel = new Element("main");
  zeichne([["S", "."], [".", "W"]], wurzel, dok);
  assert.equal(wurzel.children.length, 2);
  for (const zeile of wurzel.children) {
    assert.equal(zeile.tagName, "DIV");
    assert.equal(zeile.className, "zeile");
    assert.equal(zeile.children.length, 2);
  }
  const zelle = wurzel.children[1].children[0];
  assert.equal(zelle.tagName, "DIV");
  assert.equal(zelle.className, "zelle");
  assert.deepEqual({ ...zelle.dataset }, { z: "1", s: "0" });
  assert.equal(zelle.textContent, ".");
  assert.equal(wurzel.children[0].children[0].textContent, "S");
});

test("leert die Wurzel vorher", () => {
  const wurzel = new Element("main");
  wurzel.appendChild(new Element("p"));
  zeichne([[1]], wurzel, dok);
  assert.equal(wurzel.children.length, 1);
  assert.equal(wurzel.children[0].className, "zeile");
  assert.equal(wurzel.children[0].children[0].textContent, "1");
});
```
