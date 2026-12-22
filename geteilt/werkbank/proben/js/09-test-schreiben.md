# Einen Test schreiben
Ziel: tests/punkte.test.js
Befehl: node pruefe-test.mjs

## Auftrag

Schreibe `tests/punkte.test.js`, einen Test mit `node:test` und `node:assert/strict`, für `punkte(gitter)` aus `src/punkte.js` (unten). Er prüft, was die Funktion zusagt:

- Sie zählt die Felder `"S"` und `"W"` in allen Zeilen und liefert `{ schwarz, weiss }`.
- Jeder andere Wert zählt nicht.
- Ein leeres Gitter `[]` ergibt `{ schwarz: 0, weiss: 0 }`.

Der Test importiert die Funktion mit `import { punkte } from "../src/punkte.js";`. Er muss gegen den Code unten grün sein und rot, sobald die Funktion eine dieser Zusagen nicht hält.

## Datei src/punkte.js

```javascript
export function punkte(gitter) {
  let schwarz = 0;
  let weiss = 0;
  for (const zeile of gitter) {
    for (const wert of zeile) {
      if (wert === "S") schwarz += 1;
      else if (wert === "W") weiss += 1;
    }
  }
  return { schwarz, weiss };
}
```

## Prüfung pruefe-test.mjs

```javascript
// Der Test muss gegen den richtigen Code grün sein und gegen jede falsche Fassung rot.
import { spawnSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";

const PFAD = "src/punkte.js";
const richtig = readFileSync(PFAD, "utf8");
const falsch = {
  "zählt jeden anderen Wert als weiß": richtig.replace('else if (wert === "W") weiss += 1;', "else weiss += 1;"),
  "vertauscht schwarz und weiß": richtig.replace("return { schwarz, weiss };", "return { schwarz: weiss, weiss: schwarz };"),
  "lässt die letzte Zeile aus": richtig.replace("for (const zeile of gitter) {", "for (const zeile of gitter.slice(0, -1)) {"),
  "liefert bei leerem Gitter undefined": richtig.replace("let schwarz = 0;", "if (gitter.length === 0) return undefined;\n  let schwarz = 0;"),
};
const lauf = () => spawnSync(process.execPath, ["--test", "tests/punkte.test.js"], { encoding: "utf8" });

let fehler = 0;
const erst = lauf();
if (erst.status !== 0) {
  console.log("Der Test ist gegen den richtigen Code rot:\n" + (erst.stdout + erst.stderr).slice(-1200));
  fehler += 1;
}
for (const [name, text] of Object.entries(falsch)) {
  if (text === richtig) throw new Error(`Fassung nicht gebaut: ${name}`);
  writeFileSync(PFAD, text);
  try {
    if (lauf().status === 0) {
      console.log(`Der Test bleibt grün gegen eine falsche Fassung: ${name}`);
      fehler += 1;
    }
  } finally {
    writeFileSync(PFAD, richtig);
  }
}
process.exit(fehler ? 1 : 0);
```
