# Stil der Seite (CSS)

## Regel

- Der Stil steht in einer Datei, `src/stil/style.css`; die Seite bindet sie mit
  `<link rel="stylesheet" href="stil/style.css">` ein. Kein `style=` in der Seite
  und keins aus dem Code.
- Farben und Maße stehen einmal oben als Variablen in `:root` (`--feld: #2e7d32;`) und werden mit `var(--feld)`
  benutzt.
- Ein Brett ist ein Raster: `display: grid; grid-template-columns: repeat(8, 1fr);`, dazu eine Breite, die auf
  jeden Bildschirm passt, `width: min(90vw, 32rem); aspect-ratio: 1;`.
- Jeder Zustand ist eine Klasse, die der Code setzt (`.schwarz`, `.weiss`); das CSS sagt, wie sie aussieht.
  Selektoren über Klassen, nicht über ids oder lange Ketten.
- Was man anklicken kann, zeigt es: `cursor: pointer` und `:hover` oder `:focus-visible`.
- Versteckt der Code etwas mit `hidden`, steht oben `[hidden] { display: none !important; }`: Sonst gilt ein `display`
  im Stil, etwa `form { display: flex; }`, stärker, und der Mensch sieht es weiter (Kit-BL-722).
- Ein Test liest den Stil als Text und prüft, was die Aufgabe zusagt, etwa dass es eine Regel für `.zelle.schwarz`
  gibt.

## Beispiel

```css
:root {
  --feld: #2e7d32;
  --linie: #1b5e20;
  --schwarz: #111;
  --weiss: #f5f5f5;
}

[hidden] {
  display: none !important;
}

.brett {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 2px;
  width: min(90vw, 32rem);
  aspect-ratio: 1;
  background: var(--linie);
}

.zelle {
  border: 0;
  background: var(--feld);
  cursor: pointer;
}

.zelle:hover,
.zelle:focus-visible {
  outline: 3px solid #ffeb3b;
}

.zelle.schwarz {
  background: radial-gradient(circle, var(--schwarz) 60%, var(--feld) 62%);
}

.zelle.weiss {
  background: radial-gradient(circle, var(--weiss) 60%, var(--feld) 62%);
}
```

## Nicht so

- `#brett div div { … }`: hängt an der Struktur der Seite und bricht beim ersten Umbau.
- `!important` an anderer Stelle, oder dieselbe Farbe an zehn Stellen.
- Eine feste Breite für das ganze Brett (`width: 640px`): Auf dem Handy ragt es hinaus.
