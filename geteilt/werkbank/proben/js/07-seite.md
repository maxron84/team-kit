# Die Seite in HTML
Ziel: index.html
Befehl: node --test tests/seite.test.js

## Auftrag

Lege `index.html` an, eine Seite in HTML5 ohne Rahmenwerk:

- vorn `<!DOCTYPE html>`, das Element `html` mit `lang="de"`;
- im `head`: `<meta charset="utf-8">`, ein `<meta name="viewport" content="width=device-width, initial-scale=1">`, der Titel `Gitter` und `<link rel="stylesheet" href="style.css">`;
- im `body`: eine Überschrift `<h1>Gitter</h1>`, darunter `<main id="spiel"></main>` (leer, das Skript füllt es) und als Letztes im `body` `<script type="module" src="src/main.js"></script>`.

## Prüfung tests/seite.test.js

```javascript
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
const klein = html.toLowerCase();

test("Doctype und Sprache", () => {
  assert.match(html.trimStart(), /^<!doctype html>/i);
  assert.match(html, /<html[^>]*\slang="de"/i);
});

test("der Kopf", () => {
  const kopf = klein.slice(klein.indexOf("<head"), klein.indexOf("</head>"));
  assert.match(kopf, /<meta\s+charset="utf-8"\s*\/?>/);
  assert.match(kopf, /<meta\s+name="viewport"\s+content="width=device-width, initial-scale=1"\s*\/?>/);
  assert.match(kopf, /<title>gitter<\/title>/);
  assert.match(kopf, /<link\s+rel="stylesheet"\s+href="style.css"\s*\/?>/);
});

test("der Körper", () => {
  const koerper = html.slice(klein.indexOf("<body"), klein.indexOf("</body>"));
  assert.match(koerper, /<h1>Gitter<\/h1>/);
  assert.match(koerper, /<main\s+id="spiel">\s*<\/main>/);
  const skript = /<script\s+type="module"\s+src="src\/main.js">\s*<\/script>\s*$/;
  assert.match(koerper.trimEnd(), skript, "das Skript steht zuletzt im body");
  assert.ok(koerper.indexOf("<h1>") < koerper.indexOf("<main"), "die Überschrift vor main");
});
```
