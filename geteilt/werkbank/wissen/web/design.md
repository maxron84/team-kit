# Hell, dunkel und Farben

## Regel

- `color-scheme: light dark` in `:root`: Dann folgen auch Felder, Knöpfe und Rollbalken des Browsers dem Gerät.
- Folgt die Seite nur dem Gerät, genügt ein Block mit den Variablen, `@media (prefers-color-scheme: dark)`.
- Schaltet ein Knopf um, ersetzt `light-dark()` diesen Block: Jede Farbe steht einmal in `:root`, hell und dunkel in
  derselben Zeile, `--grund: light-dark(#ffffff, #1b1b1d);`. Beides zugleich widerspricht sich.
- Ein Umschalter ändert nur `color-scheme` am `<html>`, alle Farben folgen: im Stil
  `:root[data-design="dunkel"] { color-scheme: dark; }`, im Code `dok.documentElement.dataset.design = "dunkel"`. Ohne
  `data-design` gilt, was am Gerät eingestellt ist.
- Ein Klick zeigt das Gegenteil von dem, was gerade zu sehen ist. Vor der ersten Wahl sagt das nur das Gerät, mit
  `matchMedia("(prefers-color-scheme: dark)").matches`; sonst tut am dunklen Gerät der erste Klick nichts.
- Zwischentöne rechnet der Browser: `color-mix(in oklab, var(--akzent) 15%, var(--grund))`.
- Schrift und Grund haben mindestens 4,5 zu 1, große Schrift, Ränder und Symbole 3 zu 1, in beiden Designs.
- Eine Farbe allein sagt nie etwas: Zu Rot gehört ein Wort oder ein Zeichen.
- Wer hinüberwandert, sieht, wo er ist: `:focus-visible { outline: 3px solid var(--akzent); outline-offset: 2px; }`.
- MDN: `light-dark()`, `color-scheme`, `color-mix()`; in allen Browsern seit Mai 2024.

## Beispiel

```css
:root {
  color-scheme: light dark;
  --grund: light-dark(#ffffff, #1b1b1d);
  --flaeche: light-dark(#f3f4f6, #28282b);
  --schrift: light-dark(#222222, #eeeeee);
  --akzent: light-dark(#0b5c66, #f0b35a);
  --fehler: light-dark(#b3261e, #ff8a80);
  --rand: color-mix(in oklab, var(--schrift) 25%, var(--grund));
}

:root[data-design="hell"] {
  color-scheme: light;
}

:root[data-design="dunkel"] {
  color-scheme: dark;
}

body {
  background: var(--grund);
  color: var(--schrift);
}

.karte {
  background: var(--flaeche);
  border: 1px solid var(--rand);
}

a {
  color: var(--akzent);
}

:focus-visible {
  outline: 3px solid var(--akzent);
  outline-offset: 2px;
}
```

```javascript
// oberflaeche/design.js: schaltet um und merkt die Wahl; wurzel ist das <html>
const SCHLUESSEL = "design";

export function zeigeDesign(wurzel, speicher) {
  const wahl = speicher.getItem(SCHLUESSEL);
  if (wahl) wurzel.dataset.design = wahl;
}

export function schalteUm(wurzel, speicher) {
  const geraet = matchMedia("(prefers-color-scheme: dark)").matches ? "dunkel" : "hell";
  const neu = (wurzel.dataset.design ?? geraet) === "dunkel" ? "hell" : "dunkel";
  wurzel.dataset.design = neu;
  speicher.setItem(SCHLUESSEL, neu);
}
```

## Nicht so

- Jede Regel zweimal, einmal hell und einmal unter `.dark`: Beim nächsten Umbau fehlt eine.
- `#000` auf `#fff` im dunklen Design vertauschen: Reines Weiß auf Schwarz flimmert, nimm `#eeeeee` auf `#1b1b1d`.
- Farben im Code setzen (`element.style.color`): Sie folgen keinem Umschalter.
- `outline: none` ohne Ersatz: Mit der Tastatur weiß niemand mehr, wo er ist.
