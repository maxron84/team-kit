# Bewegung und Übergänge

## Regel

- Bewegung zeigt, was sich geändert hat: kurz, 150 bis 300 Millisekunden, und nur mit `transform` und `opacity`. Bei
  `width`, `height` oder `top` ordnet der Browser die Seite in jedem Bild neu an, und es ruckelt.
- Der Code ändert nur die Klasse oder `hidden`, der Stil macht den Übergang mit `transition`. Der Zustand ist sofort
  der neue; der Code wartet nie auf eine Bewegung, und ein Test sieht ihn gleich.
- Erscheint etwas, sagt `@starting-style`, womit es beginnt. Verschwindet es, ist es sofort weg, und das genügt:
  `display` blendet Firefox nicht über.
- Was von selbst läuft, etwa ein Zeichen fürs Laden, ist `@keyframes` mit `animation`. Ein einmaliger Anstoß aus dem
  Code ist `element.animate(…)`.
- Wechselt die ganze Ansicht, blendet der Browser mit `dok.startViewTransition(zeichneNeu)` über. Kennt er es nicht,
  ruft der Code `zeichneNeu()` selbst.
- Wer am Gerät weniger Bewegung eingestellt hat, bekommt keine: der Block `prefers-reduced-motion` im Beispiel, einmal
  am Ende des Stils.
- MDN: CSS transitions, `@starting-style` (in allen Browsern seit August 2024), View Transition API (seit Oktober 2025),
  `prefers-reduced-motion`.

## Beispiel

```css
.hinweis {
  transition: opacity 200ms ease-out, transform 200ms ease-out;
}

@starting-style {
  .hinweis {
    opacity: 0;
    transform: translateY(0.5rem);
  }
}

.laedt {
  animation: drehen 1s linear infinite;
}

@keyframes drehen {
  to { transform: rotate(1turn); }
}

@media (prefers-reduced-motion: reduce) {
  *, ::before, ::after {
    animation-duration: 1ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 1ms !important;
  }
}
```

```javascript
// oberflaeche/bewegung.js: Ansicht wechseln und ein kurzes Nein
export function wechsle(dok, zeichneNeu) {
  if (dok.startViewTransition) dok.startViewTransition(zeichneNeu);
  else zeichneNeu();
}

export function wackle(element) {
  const bilder = ["translateX(-4px)", "translateX(4px)", "none"].map((transform) => ({ transform }));
  element.animate(bilder, { duration: 120, iterations: 2 });
}
```

## Nicht so

- `setInterval`, das `style.left` weiterschiebt: Es läuft nicht im Takt des Bildschirms.
- `transition: all`: Auch das bewegt sich, was niemand wollte.
- Etwas erst im Ereignis `transitionend` löschen oder speichern: Ohne Bewegung kommt es nie.
- `animation-timeline: scroll()` und `@view-transition`: Firefox ESR kann beides noch nicht.
