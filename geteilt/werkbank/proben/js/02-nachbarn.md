# Die Nachbarn eines Felds
Ziel: src/nachbarn.js
Befehl: node --test tests/nachbarn.test.js

## Auftrag

Lege `src/nachbarn.js` an, ein ES-Modul ohne Abhängigkeiten. Ein Gitter ist ein Array von Zeilen, jede Zeile ein Array; `gitter[z][s]` ist das Feld in Zeile `z` und Spalte `s`, beide ab 0, Zeile 0 oben. Das Modul exportiert:

- `RICHTUNGEN`: die acht Richtungen als Paare `[dz, ds]` in dieser Folge: oben `[-1, 0]`, oben rechts `[-1, 1]`, rechts `[0, 1]`, unten rechts `[1, 1]`, unten `[1, 0]`, unten links `[1, -1]`, links `[0, -1]`, oben links `[-1, -1]`.
- `imGitter(gitter, z, s)`: `true`, wenn `[z, s]` ein Feld des Gitters ist, sonst `false`.
- `nachbarn(gitter, z, s)`: die Koordinaten `[z, s]` der Nachbarfelder, die im Gitter liegen, in der Folge von `RICHTUNGEN`. Liegt `[z, s]` selbst nicht im Gitter, wirft sie einen `RangeError`.

## Prüfung tests/nachbarn.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { RICHTUNGEN, imGitter, nachbarn } from "../src/nachbarn.js";

const g = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];

test("die Richtungen in ihrer Folge", () => {
  assert.deepEqual(RICHTUNGEN, [[-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]]);
});

test("im Gitter", () => {
  assert.equal(imGitter(g, 0, 0), true);
  assert.equal(imGitter(g, 2, 2), true);
  assert.equal(imGitter(g, -1, 0), false);
  assert.equal(imGitter(g, 0, 3), false);
  assert.equal(imGitter([[1, 2]], 1, 0), false);
});

test("Mitte und Ecke", () => {
  assert.deepEqual(nachbarn(g, 1, 1), [[0, 1], [0, 2], [1, 2], [2, 2], [2, 1], [2, 0], [1, 0], [0, 0]]);
  assert.deepEqual(nachbarn(g, 0, 0), [[0, 1], [1, 1], [1, 0]]);
  assert.deepEqual(nachbarn(g, 2, 1), [[1, 1], [1, 2], [2, 2], [2, 0], [1, 0]]);
});

test("außerhalb wirft RangeError", () => {
  assert.throws(() => nachbarn(g, 3, 0), RangeError);
  assert.throws(() => nachbarn(g, 0, -1), RangeError);
});
```
