# Ein Feld setzen, ohne das Gitter zu ändern
Ziel: src/setze.js
Befehl: node --test tests/setze.test.js

## Auftrag

Lege `src/setze.js` an, ein ES-Modul ohne Abhängigkeiten. Ein Gitter ist ein Array von Zeilen, jede Zeile ein Array; `gitter[z][s]` ist das Feld in Zeile `z` und Spalte `s`, beide ab 0. Das Modul exportiert `setze(gitter, z, s, wert)`:

- Sie liefert ein neues Gitter, in dem das Feld `[z, s]` den Wert `wert` hat und jedes andere Feld seinen alten.
- Das übergebene Gitter bleibt unverändert, auch seine Zeilen.
- Liegt `[z, s]` nicht im Gitter, wirft sie einen `RangeError`.

## Prüfung tests/setze.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { setze } from "../src/setze.js";

test("setzt ein Feld", () => {
  assert.deepEqual(setze([[0, 0], [0, 0]], 1, 0, "S"), [[0, 0], ["S", 0]]);
});

test("das alte Gitter bleibt", () => {
  const alt = [[0, 0], [0, 0]];
  const neu = setze(alt, 0, 1, 7);
  assert.deepEqual(alt, [[0, 0], [0, 0]]);
  assert.notEqual(neu, alt);
  assert.notEqual(neu[0], alt[0]);
});

test("außerhalb wirft RangeError", () => {
  assert.throws(() => setze([[0]], 1, 0, 1), RangeError);
  assert.throws(() => setze([[0]], 0, -1, 1), RangeError);
});
```
