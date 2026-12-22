# Ein leeres Gitter
Ziel: src/gitter.js
Befehl: node --test tests/gitter.test.js

## Auftrag

Lege `src/gitter.js` an, ein ES-Modul ohne Abhängigkeiten. Es exportiert die Funktion `leeresGitter(zeilen, spalten, wert)`:

- Sie liefert ein Array aus `zeilen` Arrays mit je `spalten` Einträgen, jeder Eintrag ist `wert`.
- Jede Zeile ist ein eigenes Array: Ändert man ein Feld, ändert sich keine andere Zeile.
- Sind `zeilen` oder `spalten` keine ganze Zahl ab 1 (auch ein Text wie `"2"` nicht), wirft sie einen `RangeError`.

## Prüfung tests/gitter.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { leeresGitter } from "../src/gitter.js";

test("Größe und Wert", () => {
  assert.deepEqual(leeresGitter(2, 3, "."), [[".", ".", "."], [".", ".", "."]]);
  assert.deepEqual(leeresGitter(1, 1, 0), [[0]]);
});

test("jede Zeile ist ein eigenes Array", () => {
  const g = leeresGitter(3, 2, 0);
  g[0][0] = 1;
  assert.equal(g[1][0], 0);
  assert.equal(g[2][0], 0);
});

test("falsche Größen werfen RangeError", () => {
  for (const [z, s] of [[0, 1], [1, 0], [1.5, 2], [-1, 2], ["2", 2], [2, "3"], [NaN, 1]]) {
    assert.throws(() => leeresGitter(z, s, 0), RangeError, `${z} x ${s}`);
  }
});
```
