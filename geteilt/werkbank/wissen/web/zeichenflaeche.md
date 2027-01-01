# Zeichnen auf einer Fläche (canvas)

## Regel

- `<canvas>` passt, wenn sich viel zugleich bewegt oder der Mensch selbst zeichnet. Ein Brett, eine Liste, ein Knopf
  sind Elemente der Seite: Die kann man anklicken, mit Tasten bedienen und vorlesen lassen.
- Scharf wird es erst so: Die Fläche bekommt `breite * devicePixelRatio` Pixel, der Stil zeigt sie in `breite`, und
  `stift.setTransform(faktor, 0, 0, faktor, 0, 0)` rechnet um. Danach zeichnest du in den Maßen des Stils.
- Jedes Bild beginnt mit `clearRect` und zeichnet alles neu, von hinten nach vorn.
- Wo etwas liegt und ob sich zwei Dinge berühren, rechnet die Logik. Gezeichnet wird, was im Zustand steht, und sonst
  nichts.
- Was gedreht oder verschoben gezeichnet wird, steht zwischen `stift.save()` und `stift.restore()`.
- Farben kommen aus dem Stil: `getComputedStyle(flaeche).getPropertyValue("--spieler")`. So folgen sie dem dunklen
  Design.
- Ein Klick nennt Maße des Fensters. Auf die Fläche kommt man mit `ereignis.offsetX` und `ereignis.offsetY`.
- Die Fläche hat `role="img"` und ein `aria-label`; Punkte und Meldungen stehen als Text daneben.
- Ein Test sieht auf die Fläche nicht: Er prüft die Logik mit `rufe` und den Text daneben.
- MDN: Canvas API, `CanvasRenderingContext2D`, `devicePixelRatio`; in allen Browsern seit Jahren.

## Beispiel

```html
<canvas id="feld" class="feld" role="img" aria-label="Spielfeld"></canvas>
<p id="punkte" aria-live="polite">Punkte: 0</p>
```

```css
.feld {
  --spieler: #0b5c66;
  --ziel: #b3261e;
  width: min(100%, 320px);
  aspect-ratio: 4 / 3;
  border: 1px solid;
}
```

```javascript
// logik/treffer.js: ob sich zwei Kreise berühren
export function beruehrt(a, b) {
  return Math.hypot(a.x - b.x, a.y - b.y) <= a.r + b.r;
}
```

```javascript
// oberflaeche/feld.js: zeichnet den Zustand; er rechnet in 320 mal 240
const BREITE = 320;
const HOEHE = 240;

export function macheStift(flaeche) {
  const faktor = devicePixelRatio;
  flaeche.width = BREITE * faktor;
  flaeche.height = HOEHE * faktor;
  const stift = flaeche.getContext("2d");
  stift.setTransform(faktor, 0, 0, faktor, 0, 0);
  return stift;
}

export function zeichne(zustand, stift, farben) {
  stift.clearRect(0, 0, BREITE, HOEHE);
  for (const kreis of [...zustand.ziele, zustand.spieler]) {
    stift.beginPath();
    stift.arc(kreis.x, kreis.y, kreis.r, 0, 2 * Math.PI);
    stift.fillStyle = farben[kreis.art];
    stift.fill();
  }
}

export function farbenAus(flaeche) {
  const stil = getComputedStyle(flaeche);
  return { spieler: stil.getPropertyValue("--spieler"), ziel: stil.getPropertyValue("--ziel") };
}
```

## Nicht so

- Nur `width: 320px` im Stil: Die Fläche hat dann 300 mal 150 Pixel, und alles ist verwaschen und verzerrt.
- Die Lage aus den Pixeln der Fläche lesen (`getImageData`), um Treffer zu finden.
- Text für den Menschen auf die Fläche schreiben: Niemand kann ihn vorlesen lassen oder vergrößern.
- `stift.rotate(…)` ohne `save()` und `restore()`: Alles danach ist auch gedreht.
