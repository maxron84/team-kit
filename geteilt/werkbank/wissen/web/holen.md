# Daten holen mit fetch

## Regel

- Geholt werden Dateien neben der Seite, mit dem Pfad ab der Seite: `daten/orte.json`. Eine fremde Adresse nur, wenn die
  Aufgabe sie nennt.
- `fetch` wirft nur, wenn keine Verbindung da ist. Fehlt die Datei, kommt eine Antwort mit `ok === false`: immer prüfen.
- Jede Anfrage hat eine Frist, `signal: AbortSignal.timeout(5000)`; danach wirft sie.
- Holen und Zeichnen sind zwei Dateien: In `daten/` liefert eine Funktion die Daten oder wirft einen `Error` mit einem
  Satz für den Menschen. Die Oberfläche zeigt ihn.
- Der Mensch sieht immer, wie es steht: „Orte werden geladen …“, dann die Liste oder der Satz mit einem Knopf „Noch
  einmal versuchen“.
- Was ankommt, prüfst du, bevor es jemand benutzt: `Array.isArray(daten)`.
- Ändert sich die Frage, während die Antwort noch unterwegs ist, etwa bei einer Suche, zählt nur die letzte: `abort()`
  auf dem `AbortController` der vorigen.
- Ein Test legt nichts an: Die Brücke liest die Datei neben der Seite, und eine, die es nicht gibt, antwortet mit 404.
- MDN: Fetch API, `Response.ok`, `AbortSignal.timeout()`; in allen Browsern seit April 2024.

## Beispiel

```javascript
// daten/orte.js: holt die Orte
export async function holeOrte(adresse = "daten/orte.json") {
  let antwort;
  try {
    antwort = await fetch(adresse, { signal: AbortSignal.timeout(5000) });
  } catch {
    throw new Error("Die Orte ließen sich nicht laden, es gibt keine Verbindung.");
  }
  if (!antwort.ok) throw new Error(`Die Orte ließen sich nicht laden (${antwort.status}).`);
  const orte = await antwort.json();
  if (!Array.isArray(orte)) throw new Error("Die Datei mit den Orten ist beschädigt.");
  return orte;
}
```

```javascript
// oberflaeche/orte.js: zeigt, wie es steht, und danach die Liste oder den Fehler
export async function zeigeOrte(hole, liste, stand, nochmal, dok) {
  nochmal.hidden = true;
  stand.textContent = "Orte werden geladen …";
  try {
    const orte = await hole();
    liste.replaceChildren(...orte.map((ort) => {
      const zeile = dok.createElement("li");
      zeile.textContent = ort.name;
      return zeile;
    }));
    stand.textContent = orte.length ? "" : "Noch keine Orte.";
  } catch (fehler) {
    stand.textContent = fehler.message;
    nochmal.hidden = false;
  }
}
```

## Nicht so

- `const orte = await (await fetch(adresse)).json()`: Bei 404 steht im Fehler etwas über JSON.
- `catch (fehler) { console.log(fehler); }`: Der Mensch sieht eine leere Seite.
- `XMLHttpRequest` oder ein Paket dafür.
- Ein Schlüssel oder Passwort im Code: Jeder, der die Seite öffnet, kann ihn lesen.
