# Code-Stil

## Regel

- `const` für alles, was nicht neu zugewiesen wird, sonst `let`; nie `var`.
- Vergleiche mit `===` und `!==`.
- Namen auf Deutsch wie im Auftrag, in camelCase (`setzeStein`, `amZug`); feste Werte groß (`GROESSE`); Dateien
  klein (`regeln.js`).
- Zwei Leerzeichen Einrückung, ein `;` am Ende jeder Anweisung, Texte in doppelten Anführungszeichen, Text mit
  Werten als Vorlage: `` `Feld ${z}` ``.
- Eine Funktion tut eine Sache und ist kurz. Über ihr steht, wenn nötig, ein Satz Kommentar, was sie liefert.
- Exportiertes mit `function`; kurze Rückrufe als Pfeilfunktion, `(zeile) => [...zeile]`.
- Über Listen mit `for (const x of liste)`, `map`, `filter`, `some`, `every`, `flatMap`; über Zahlen mit
  `for (let i = 0; i < n; i += 1)`.

## Beispiel

```javascript
import { GROESSE, RICHTUNGEN, imBrett } from "./regeln.js";

// Die Felder, die ein Stein der Farbe auf (z, s) in einer Richtung einschließt; leer, wenn keine.
export function eingeschlossen(brett, farbe, z, s, [dz, ds]) {
  const felder = [];
  let [zz, ss] = [z + dz, s + ds];
  while (imBrett(zz, ss) && brett[zz][ss] !== "" && brett[zz][ss] !== farbe) {
    felder.push([zz, ss]);
    [zz, ss] = [zz + dz, ss + ds];
  }
  const geschlossen = imBrett(zz, ss) && brett[zz][ss] === farbe;
  return geschlossen ? felder : [];
}

export function alleEingeschlossenen(brett, farbe, z, s) {
  return RICHTUNGEN.flatMap((richtung) => eingeschlossen(brett, farbe, z, s, richtung));
}

export function leereFelder(brett) {
  const felder = [];
  for (let z = 0; z < GROESSE; z += 1) {
    for (let s = 0; s < GROESSE; s += 1) {
      if (brett[z][s] === "") felder.push([z, s]);
    }
  }
  return felder;
}
```

## Nicht so

- `var`, `==`, Namen wie `x1`, `tmp` oder `data`.
- Eine Funktion über 40 Zeilen, die zeichnet, rechnet und zählt.
- Ein Kommentar, der nur den Code nacherzählt (`// z um eins erhöhen`).
