# Die Werte zählen
Ziel: src/zaehle.js
Befehl: node --test tests/zaehle.test.js

## Auftrag

Lege `src/zaehle.js` an, ein ES-Modul ohne Abhängigkeiten. Ein Gitter ist ein Array von Zeilen, jede Zeile ein Array von Werten. Das Modul exportiert `zaehle(gitter, ...werte)`:

- Sie liefert ein Objekt, das für jeden Wert aus `werte` angibt, wie oft er im Gitter steht, auch wenn er gar nicht vorkommt (dann 0).
- Werte, die nicht in `werte` stehen, zählen nicht und erscheinen nicht im Objekt.
- Verglichen wird mit `===`.

Beispiel: `zaehle([["S", "W"], ["S", "."]], "S", "W")` liefert `{ S: 2, W: 1 }`.

## Prüfung tests/zaehle.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { zaehle } from "../src/zaehle.js";

test("das Beispiel", () => {
  assert.deepEqual(zaehle([["S", "W"], ["S", "."]], "S", "W"), { S: 2, W: 1 });
});

test("ein Wert, der nicht vorkommt, zählt 0", () => {
  assert.deepEqual(zaehle([[".", "."]], "S", "W"), { S: 0, W: 0 });
  assert.deepEqual(zaehle([], "S"), { S: 0 });
});

test("nur die genannten Werte, verglichen mit ===", () => {
  assert.deepEqual(zaehle([[1, "1", 1]], 1), { 1: 2 });
  assert.deepEqual(zaehle([["S"]]), {});
});
```
