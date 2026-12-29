# Fallen

## Regel

- `==` wandelt um (`"1" == 1` und `"" == 0` sind wahr): immer `===`.
- `liste.sort()` ohne Vergleich sortiert als Text (`[10, 9, 1]` wird `[1, 10, 9]`) und ändert die Liste selbst:
  `[...liste].sort((a, b) => a - b)`.
- `Array(n).fill([])` setzt überall dieselbe Liste; Zeilen mit `Array.from({ length: n }, () => …)`.
- `{ ...zustand }` kopiert nur die oberste Ebene; das Brett darin bleibt dasselbe.
- `dataset`, `value` und `textContent` sind Texte: `Number(…)` vor dem Rechnen.
- `NaN === NaN` ist falsch: prüfe mit `Number.isInteger` oder `Number.isNaN`.
- `new Date(2026, 1, 31)` ist still der 3. März: Den Tag gibt es nur, wenn danach Tag und Monat noch dieselben sind.
  `new Date("2026-12-24")` ist Mitternacht in UTC, `new Date(2026, 11, 24)` die Mitternacht hier.
- `0.1 + 0.2 !== 0.3`: Punkte und Zähler sind ganze Zahlen.
- `for (const i in liste)` liefert Texte (`"0"`, `"1"`); über Listen `for…of` oder `forEach`.
- `this` in einem Rückruf ist nicht das Objekt: reine Funktionen ohne `this`.
- Ein Zuhörer, der bei jedem Zeichnen angemeldet wird, läuft mehrfach; einmal, in `verdrahte`.
- `typeof null === "object"`: prüfe `wert === null` zuerst.
- Ein `import` ohne `.js` oder mit anderer Groß- und Kleinschreibung als die Datei: Der Browser findet sie nicht.

## Beispiel

```javascript
export function bestePunkte(punkte) {
  return [...punkte].sort((a, b) => b - a);
}

export function kopie(zustand) {
  return { ...zustand, brett: zustand.brett.map((zeile) => [...zeile]) };
}

export function ganzeZahl(text) {
  const zahl = Number(text);
  if (!Number.isInteger(zahl)) throw new TypeError(`keine ganze Zahl: ${text}`);
  return zahl;
}

export function tagAus(text) {
  const [tag, monat, jahr] = text.split(".").map(Number);
  const datum = new Date(jahr, monat - 1, tag);
  if (datum.getDate() !== tag || datum.getMonth() !== monat - 1) throw new RangeError(`kein Datum: ${text}`);
  return datum;
}
```

## Nicht so

- `punkte.sort()` und dann `punkte[0]` als bester Wert.
- `const neu = { ...zustand }; neu.brett[0][0] = "schwarz";`: Das alte Brett ändert sich mit.
- `if (zelle.dataset.z == 3)`: geht zufällig, bis jemand `===` schreibt.
