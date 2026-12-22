# Der Stil in CSS
Ziel: style.css
Befehl: node --test tests/stil.test.js

## Auftrag

Lege `style.css` an, reines CSS ohne Präprozessor, mit genau diesen drei Regeln (Werte genau so):

- `#spiel`: `display: grid`, `grid-template-columns: repeat(8, 3rem)`, `gap: 2px`, `background: #2e7d32`;
- `.zelle`: `width: 3rem`, `height: 3rem`, `display: flex`, `align-items: center`, `justify-content: center`, `background: #43a047`;
- `.zelle:hover`: `cursor: pointer`, `outline: 2px solid #ffeb3b`.

## Prüfung tests/stil.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const css = readFileSync(new URL("../style.css", import.meta.url), "utf8").replace(/\/\*[\s\S]*?\*\//g, "");

function regeln() {
  const ergebnis = {};
  for (const [, wahl, rumpf] of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) {
    const werte = {};
    for (const teil of rumpf.split(";")) {
      const i = teil.indexOf(":");
      if (i < 0) continue;
      werte[teil.slice(0, i).trim()] = teil.slice(i + 1).trim().replace(/\s+/g, " ");
    }
    ergebnis[wahl.trim()] = werte;
  }
  return ergebnis;
}

test("drei Regeln mit ihren Werten", () => {
  assert.deepEqual(regeln(), {
    "#spiel": {
      display: "grid", "grid-template-columns": "repeat(8, 3rem)", gap: "2px", background: "#2e7d32",
    },
    ".zelle": {
      width: "3rem", height: "3rem", display: "flex", "align-items": "center", "justify-content": "center",
      background: "#43a047",
    },
    ".zelle:hover": { cursor: "pointer", outline: "2px solid #ffeb3b" },
  });
});
```
