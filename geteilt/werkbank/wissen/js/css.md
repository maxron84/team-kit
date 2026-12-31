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
- Zuerst das Handy, 360 Pixel breit: Dafür gilt der Stil ohne Bedingung. Was am PC anders ist, steht in
  `@media (min-width: 768px)`.
- Ein Menü, das auf dem Handy ein Knopf öffnet, steht ab 768 Pixeln offen da, und der Knopf ist weg. Der Code setzt
  weiter `hidden`; dort hebt es der Stil auf, wie im Beispiel. Sonst fehlt das Menü am PC (Kit-BL-777).
- Eine Leiste, die oben bleibt, hat `position: sticky; top: 0;` statt `fixed`: So liegt nichts unter ihr. Auf dem Handy
  ist sie höchstens 60 Pixel hoch. Damit ein Sprung (`href="#kontakt"`) nicht unter ihr endet, steht oben
  `html { scroll-padding-top: 80px; }`.
- Was über der Seite schwebt (`fixed`, `sticky`: Leiste, Menü, ein Knopf „Nach oben“), hat einen eigenen Grund,
  `background: var(--grund)`, nie `none`: Sonst scheint beim Rollen der Text darunter durch. Klebt es unten, hält
  `body` dort Platz frei, `padding-bottom` (Kit-BL-785).
- Für das dunkle Design ändern sich nur die Variablen, in `@media (prefers-color-scheme: dark)`: Jede Fläche und jede
  Schrift, auch die der Verweise, nimmt ihre Farbe aus ihnen. Schrift und Grund haben mindestens 4,5 zu 1.
- Ein Test liest den Stil als Text und prüft, was die Aufgabe zusagt, etwa dass es eine Regel für `.zelle.schwarz`
  gibt.

## Beispiel

Ein Brett unter einer Leiste mit Menü; nimm daraus nur, was die Seite hat. Die Leiste dazu: `<header
class="kopf"><b>Reversi</b><button class="auf" type="button">Menü</button><nav class="links" hidden>…</nav></header>`.

```css
:root {
  --grund: #ffffff;
  --schrift: #222222;
  --verweis: #0b5c66;
  --feld: #2e7d32;
  --linie: #1b5e20;
  --schwarz: #111;
  --weiss: #f5f5f5;
}

@media (prefers-color-scheme: dark) {
  :root {
    --grund: #1b1b1d;
    --schrift: #eeeeee;
    --verweis: #f0b35a;
  }
}

[hidden] {
  display: none !important;
}

html {
  scroll-padding-top: 80px;
}

body {
  margin: 0;
  background: var(--grund);
  color: var(--schrift);
}

a {
  color: var(--verweis);
}

.kopf {
  position: sticky;
  top: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  padding: 8px 16px;
  background: var(--grund);
}

.auf {
  min-height: 44px;
}

.links {
  display: flex;
  flex-direction: column;
  width: 100%;
}

@media (min-width: 768px) {
  .auf {
    display: none;
  }

  .links,
  .links[hidden] {
    display: flex !important;
    flex-direction: row;
    gap: 16px;
    width: auto;
  }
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
- `!important` ohne `[hidden]`, oder dieselbe Farbe an zehn Stellen.
- Eine feste Breite für das ganze Brett (`width: 640px`) oder für einen Text: Auf dem Handy ragt es hinaus. Eine Breite
  ist eine Höchstbreite (`max-width: 40rem`), eine Reihe bricht um (`flex-wrap: wrap`).
