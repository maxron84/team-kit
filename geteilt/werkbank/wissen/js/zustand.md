# Zustand und Regeln

## Regel

- Der Zustand ist ein schlichter Wert aus Listen, Objekten, Zahlen und Texten, etwa
  `{ brett: [["", "weiss"], …], amZug: "schwarz" }`: So kommt er über die Brücke als Python-Wert zurück, und ein
  Test schreibt ihn hin. Keine Klasse, keine `Map`, kein `Set` im Zustand.
- Die Regeln sind reine Funktionen in `regeln.js`: Sie lesen den Zustand und liefern einen neuen; sie ändern ihr
  Argument nicht und kennen kein DOM, keine Uhr und keinen Zufall. Gleiche Eingabe, gleiches Ergebnis. Braucht eine
  Regel Zufall, bekommt sie ihn als Argument.
- Ein neues Brett: `brett.map((zeile) => [...zeile])`; einen ganzen Zustand: `structuredClone(zustand)`.
- Feste Werte stehen einmal oben als `export const` mit großem Namen: Größe, Farben, Richtungen.
- Lagen heißen überall gleich: `z` (Zeile) und `s` (Spalte), beide ab 0.
- Was die Schnittstelle als Fehler nennt, wirft die Funktion (Karte `fehler`); was sie nicht nennt, liefert einen
  Wert (`true`, `false`, eine leere Liste).

## Beispiel

```javascript
// logik/regeln.js: Zustand und Regeln, ohne DOM
export const GROESSE = 8;
export const RICHTUNGEN = [[-1, -1], [-1, 0], [-1, 1], [0, -1], [0, 1], [1, -1], [1, 0], [1, 1]];

export function leeresBrett(groesse = GROESSE) {
  return Array.from({ length: groesse }, () => Array(groesse).fill(""));
}

export function anfang() {
  return { brett: leeresBrett(), amZug: "schwarz" };
}

export function imBrett(z, s, groesse = GROESSE) {
  return z >= 0 && z < groesse && s >= 0 && s < groesse;
}

export function gegner(farbe) {
  return farbe === "schwarz" ? "weiss" : "schwarz";
}

export function setzeStein(zustand, z, s) {
  if (!imBrett(z, s, zustand.brett.length) || zustand.brett[z][s] !== "") {
    throw new RangeError(`Feld ${z},${s} ist nicht frei`);
  }
  const brett = zustand.brett.map((zeile) => [...zeile]);
  brett[z][s] = zustand.amZug;
  return { ...zustand, brett, amZug: gegner(zustand.amZug) };
}
```

## Nicht so

- `Array(8).fill([])` oder `Array(8).fill(Array(8).fill(""))`: Alle Zeilen sind dieselbe Liste.
- `zustand.brett[z][s] = farbe` am Argument: Der Aufrufer sieht die Änderung mit, und ein Test vergleicht falsch.
- Ein Zustand, der Elemente des DOM trägt, oder `Math.random()` mitten in einer Regel.
