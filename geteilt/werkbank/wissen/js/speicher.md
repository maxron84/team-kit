# Speichern im Browser

## Regel

- Gespeichert wird in `localStorage`, nur in `src/daten/`: je Sache eine Datei mit `laden()` und `speichern(…)`. Kein
  anderes Modul nennt `localStorage`.
- Es antwortet sofort: kein `async`, kein `await`, kein `Promise`.
- Es hält nur Text: hin mit `JSON.stringify`, zurück mit `JSON.parse`. `getItem` liefert `null`, wenn noch nie
  gespeichert wurde: Das ist die leere Liste, kein Fehler.
- Der Schlüssel beginnt mit dem Namen des Projekts, etwa `steine.partien`: Alle Seiten unter `localhost:8000` teilen
  sich einen Speicher, auch die eines anderen Projekts. Er heißt für immer so, wie er zuerst hieß.
- Gespeichert wird gleich, nicht beim Schließen, und jede Sache einmal, dort, wo sie entsteht: bei dem Zug, der das
  Spiel beendet. Ein Klick danach legt dieselbe Partie nicht noch einmal ab.
- Unlesbares nie überschreiben: unter einem zweiten Schlüssel aufheben, dann einen `Error` werfen. Wer `laden` ruft,
  zeigt ihn dem Menschen und beginnt leer; `meldung` ist ein Element der Seite:
  `let partien = []; try { partien = laden(); } catch (fehler) { meldung.textContent = fehler.message; }`
- Ein neues Feld fehlt in allem, was schon gespeichert ist: Lies es mit Vorgabe, `partie.dauer ?? 0`.
- JSON kennt kein Datum: hin mit `toISOString()`, zurück mit `new Date(text)`.
- Ein Test gibt den Speicher mit und liest ihn danach: `lauf = im_dom("src/daten/partien.js", "laden",
  speicher={"steine.partien": "[]"})`, dann `lauf.wert` und `lauf.speicher`.

## Beispiel

`src/daten/partien.js`: die gespielten Partien im Browser
```javascript
const SCHLUESSEL = "steine.partien";

// Die gespeicherten Partien; leer, wenn es noch keine gibt. Lassen sie sich nicht lesen, bleiben sie unter
// steine.partien.defekt liegen, und es kommt ein Error mit einem Satz für den Menschen.
export function laden() {
  const text = localStorage.getItem(SCHLUESSEL);
  if (text === null) return [];
  let partien = null;
  try {
    partien = JSON.parse(text);
  } catch (fehler) {
    if (!(fehler instanceof SyntaxError)) throw fehler;
  }
  if (!Array.isArray(partien)) {
    localStorage.setItem(`${SCHLUESSEL}.defekt`, text);
    throw new Error("Die gespeicherten Partien sind nicht lesbar.");
  }
  return partien;
}

export function speichern(partien) {
  localStorage.setItem(SCHLUESSEL, JSON.stringify(partien));
}
```

## Nicht so

- `catch { return []; }`: Die nächste Änderung überschreibt alles, was der Mensch hatte.
- `JSON.parse(localStorage.getItem("liste") || "[]")`: Unlesbares bricht die Seite beim Laden ab, und `liste` heißt
  der Schlüssel im nächsten Projekt auch.
- `localStorage.setItem("liste", liste)`: Gespeichert wird `[object Object]`.
- `spiel = zieh(spiel, zug); if (spiel.vorbei) speichern([...partien, spiel]);` bei jedem Klick: Jeder Klick nach dem
  Ende legt dieselbe Partie noch einmal ab. Nur der Zug, der sie beendet, zählt: `if (spiel.vorbei && !vorher.vorbei)`.
