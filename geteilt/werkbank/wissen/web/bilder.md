# Bilder und Zeichnungen

## Regel

- Ein Bild hat `width` und `height` mit seinen echten Maßen: So hält der Browser den Platz frei, und beim Laden springt
  nichts. Der Stil macht es kleiner: `img { max-width: 100%; height: auto; }`.
- `alt` sagt, was zu sehen ist, ohne „Bild von“. Ein Bild nur zum Schmuck hat `alt=""`.
- Was erst beim Rollen kommt, trägt `loading="lazy"`; das große Bild ganz oben nicht.
- Ein Foto ist WebP oder JPEG, höchstens doppelt so breit, wie es angezeigt wird. Gibt es zwei Größen, wählt der Browser
  selbst: `srcset="bilder/hof-800.webp 800w, bilder/hof-1600.webp 1600w" sizes="(min-width: 768px) 50vw, 100vw"`.
- Symbole und einfache Zeichnungen sind SVG in der Seite: `viewBox`, `fill="currentColor"`, `aria-hidden="true"`. Dann
  haben sie die Farbe der Schrift, auch im dunklen Design, und die Größe gibt der Stil.
- Kommt ein Symbol mehrmals vor, steht es einmal als `<symbol id="…">` oben, und `<use href="#…">` holt es.
- Ein Knopf nur mit Symbol hat `aria-label`.
- Alles liegt im Projekt, `src/bilder/`; keine fremde Adresse. Fehlt ein Foto, erfindest du keins, sondern fragst.
- Zeichnet der Code ein SVG, baut er es mit `dok.createElementNS("http://www.w3.org/2000/svg", "circle")`.
- MDN: `<img>`, `srcset`, `loading`, SVG `<symbol>` und `<use>`; in allen Browsern seit Dezember 2023.

## Beispiel

```html
<svg hidden>
  <symbol id="haken" viewBox="0 0 24 24">
    <path d="M4 12l6 6L20 6" fill="none" stroke="currentColor" stroke-width="3"></path>
  </symbol>
</svg>
<p><svg class="symbol" aria-hidden="true"><use href="#haken"></use></svg> Erledigt</p>
<button type="button" aria-label="Abhaken">
  <svg class="symbol" aria-hidden="true"><use href="#haken"></use></svg>
</button>
<img src="bilder/hof.webp" width="1600" height="900" alt="Der Hof mit zwei Werkbänken" loading="lazy">
```

```css
img {
  max-width: 100%;
  height: auto;
}

.symbol {
  width: 1.25em;
  height: 1.25em;
  vertical-align: -0.25em;
}
```

```javascript
// oberflaeche/balken.js: Werte als Balken, gezeichnet als SVG
const SVG = "http://www.w3.org/2000/svg";

export function zeichneBalken(werte, flaeche, dok) {
  const hoechster = Math.max(1, ...werte);
  flaeche.setAttribute("viewBox", `0 0 ${werte.length * 12} 100`);
  flaeche.replaceChildren(...werte.map((wert, i) => {
    const balken = dok.createElementNS(SVG, "rect");
    const hoehe = (wert / hoechster) * 100;
    const masse = { x: i * 12, y: 100 - hoehe, width: 10, height: hoehe, fill: "currentColor" };
    for (const [name, zahl] of Object.entries(masse)) balken.setAttribute(name, String(zahl));
    return balken;
  }));
}
```

## Nicht so

- Ein `<img>` ohne `width` und `height`: Beim Laden rutscht der Text unter dem Finger weg.
- Ein Emoji als Symbol: Es sieht auf jedem Gerät anders aus und nimmt keine Farbe an.
- `dok.createElement("rect")`: Ohne `createElementNS` bleibt die Zeichnung leer.
- `fill="#000"` im Symbol: Im dunklen Design ist es weg.
