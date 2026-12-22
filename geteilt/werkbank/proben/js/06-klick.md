# Ein Klick auf eine Zelle
Ziel: src/klick.js
Befehl: node --test tests/klick.test.js

## Auftrag

Lege `src/klick.js` an, ein ES-Modul ohne Abhängigkeiten. Es exportiert `verdrahte(wurzel, beiKlick)`:

- Sie meldet genau einen Zuhörer an: `wurzel.addEventListener("click", zuhoerer)`.
- Bei einem Klick sucht der Zuhörer die Zelle mit `ereignis.target.closest(".zelle")`. Gibt es eine, ruft er `beiKlick(z, s)` mit `Number(zelle.dataset.z)` und `Number(zelle.dataset.s)` auf; sonst nichts.
- Sie liefert eine Funktion ohne Argumente, die den Zuhörer wieder abmeldet: `wurzel.removeEventListener("click", zuhoerer)` mit demselben Zuhörer.

## Prüfung tests/klick.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { verdrahte } from "../src/klick.js";

function wurzel() {
  const zuhoerer = [];
  return {
    zuhoerer,
    addEventListener(art, f) { zuhoerer.push([art, f]); },
    removeEventListener(art, f) {
      const i = zuhoerer.findIndex(([a, g]) => a === art && g === f);
      if (i >= 0) zuhoerer.splice(i, 1);
    },
  };
}
const zelle = (z, s) => ({ dataset: { z: String(z), s: String(s) } });
const ziel = (gefunden) => ({ closest: (wahl) => (wahl === ".zelle" ? gefunden : null) });

test("ein Klick auf eine Zelle", () => {
  const w = wurzel();
  const klicks = [];
  verdrahte(w, (z, s) => klicks.push([z, s]));
  assert.equal(w.zuhoerer.length, 1);
  assert.equal(w.zuhoerer[0][0], "click");
  w.zuhoerer[0][1]({ target: ziel(zelle(3, 4)) });
  assert.deepEqual(klicks, [[3, 4]]);
  assert.equal(typeof klicks[0][0], "number");
});

test("ein Klick daneben tut nichts", () => {
  const w = wurzel();
  const klicks = [];
  verdrahte(w, (z, s) => klicks.push([z, s]));
  w.zuhoerer[0][1]({ target: ziel(null) });
  assert.deepEqual(klicks, []);
});

test("abmelden", () => {
  const w = wurzel();
  const ab = verdrahte(w, () => {});
  ab();
  assert.equal(w.zuhoerer.length, 0);
});
```
