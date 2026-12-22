# Einen Fehler beheben
Ziel: src/umdrehen.js
Befehl: node --test tests/umdrehen.test.js

## Auftrag

In `src/umdrehen.js` (unten) steckt ein Fehler, den der Test `tests/umdrehen.test.js` (unten) zeigt: Setzt ein Spieler einen Stein, der gegnerische Steine auf einer Diagonale einschließt, fehlen diese Steine im Ergebnis. Behebe den Fehler in `src/umdrehen.js`. Die Schnittstelle bleibt, wie sie ist: `umzudrehen(gitter, z, s, spieler)` liefert die Koordinaten `[z, s]` der gegnerischen Steine, die ein Stein von `spieler` (`"S"` oder `"W"`) auf dem leeren Feld `[z, s]` umdreht, Richtung für Richtung in der Folge von `RICHTUNGEN` und je Richtung vom gesetzten Stein aus nach außen. Ein leeres Feld ist `"."`.

## Datei src/umdrehen.js

```javascript
export const RICHTUNGEN = [[-1, 0], [-1, 1], [0, 1], [1, 1], [1, 0], [1, -1], [0, -1], [-1, -1]];

function imGitter(gitter, z, s) {
  return z >= 0 && z < gitter.length && s >= 0 && s < gitter[z].length;
}

export function umzudrehen(gitter, z, s, spieler) {
  const gegner = spieler === "S" ? "W" : "S";
  const ergebnis = [];
  for (const [dz, ds] of RICHTUNGEN) {
    if (dz !== 0 && ds !== 0) continue;
    const reihe = [];
    let [y, x] = [z + dz, s + ds];
    while (imGitter(gitter, y, x) && gitter[y][x] === gegner) {
      reihe.push([y, x]);
      y += dz;
      x += ds;
    }
    if (reihe.length > 0 && imGitter(gitter, y, x) && gitter[y][x] === spieler) {
      ergebnis.push(...reihe);
    }
  }
  return ergebnis;
}
```

## Datei tests/umdrehen.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { umzudrehen } from "../src/umdrehen.js";

const g = (...zeilen) => zeilen.map((z) => z.split(""));

test("waagrecht und senkrecht", () => {
  assert.deepEqual(umzudrehen(g("SW.", "...", "..."), 0, 2, "S"), [[0, 1]]);
  assert.deepEqual(umzudrehen(g("S..", "W..", "..."), 2, 0, "S"), [[1, 0]]);
});

test("diagonal", () => {
  assert.deepEqual(umzudrehen(g("S..", ".W.", "..."), 2, 2, "S"), [[1, 1]]);
  assert.deepEqual(umzudrehen(g("..W", ".S.", "..."), 2, 0, "W"), [[1, 1]]);
});

test("mehrere Richtungen in der Folge von RICHTUNGEN", () => {
  const brett = g("S.S", "WW.", "..." );
  assert.deepEqual(umzudrehen(brett, 2, 0, "S"), [[1, 0], [1, 1]]);
});

test("ohne eigenen Stein am Ende nichts", () => {
  assert.deepEqual(umzudrehen(g("WW.", "...", "..."), 0, 2, "S"), []);
});
```
