# Anordnung auf jedem Bildschirm

## Regel

- Karten nebeneinander: `grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr))`. So stehen so viele in
  einer Reihe, wie Platz haben, auf dem Handy eine, und eine Karte allein füllt die ganze Breite, ohne `@media`.
- Eine Reihe aus Knöpfen oder Verweisen: `display: flex; flex-wrap: wrap; gap: 0.5rem 1rem`. Abstände zwischen
  Nachbarn macht `gap`, nicht `margin`.
- Der Inhalt ist höchstens so breit, wie man gut liest: `width: min(100% - 2rem, 65rem); margin-inline: auto`.
- Größen wachsen mit: `font-size: clamp(1.75rem, 1.2rem + 3vw, 3rem)`, also mindestens, dazwischen, höchstens. In der
  Mitte steht ein `rem` dabei, sonst lässt sich die Schrift nicht vergrößern.
- Überschriften brechen gleichmäßig um mit `text-wrap: balance`. Ein langes Wort trennt `hyphens: auto` mit Strich; die
  Sprache nimmt der Browser aus `<html lang="de">`. `overflow-wrap: anywhere` steht nur daneben, für eine Adresse, die
  sich nicht trennen lässt.
- Bilder: `max-width: 100%; height: auto`. Eine feste Form gibt `aspect-ratio: 16 / 9; object-fit: cover`.
- Ragt ein Kind aus einem Raster oder einer Reihe, bekommt es `min-width: 0`.
- Richtet sich ein Teil nach seinem eigenen Platz statt nach dem Bildschirm, hat sein Elternteil
  `container-type: inline-size`, und die Regel steht in `@container (min-width: 30rem)`.
- Eine Höhe wie der Bildschirm ist `min-height: 100dvh`; `100vh` ragt auf dem Handy unter die Leiste des Browsers.
- MDN: CSS grid layout, `clamp()`, Container queries; in allen Browsern seit 2023 oder länger, `text-wrap: balance` seit
  2024.

## Beispiel

```css
.seite {
  width: min(100% - 2rem, 65rem);
  margin-inline: auto;
}

h1 {
  font-size: clamp(1.75rem, 1.2rem + 3vw, 3rem);
  text-wrap: balance;
  hyphens: auto;
  overflow-wrap: anywhere;
}

.karten {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));
  gap: 1rem;
}

.karte {
  container-type: inline-size;
  min-width: 0;
  padding: 1rem;
}

.karte img {
  width: 100%;
  aspect-ratio: 16 / 9;
  object-fit: cover;
}

@container (min-width: 30rem) {
  .karte-inhalt {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: 1rem;
  }
}

.knoepfe {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1rem;
}
```

## Nicht so

- `grid-template-columns: 1fr 1fr` für Karten, deren Zahl sich ändert: Eine allein füllt nur die halbe Breite.
- `minmax(18rem, 1fr)` ohne `min(100%, …)`: Auf 320 Pixeln ragt die Karte hinaus.
- `overflow-wrap: anywhere` ohne `hyphens: auto`: In einer schmalen Karte steht dann „Inspektio“ und darunter „n“.
- Zwei Karten nebeneinander auf dem Handy, in deren Titel ein langes Wort steht: eine je Reihe.
- Drei `@media`-Stufen für etwas, das `auto-fit` oder `clamp()` von selbst macht.
- `width: 400px`, `float`, `position: absolute` für die Anordnung der Seite.
- `overflow-x: hidden` am `body`, damit man nicht sieht, was hinausragt.
