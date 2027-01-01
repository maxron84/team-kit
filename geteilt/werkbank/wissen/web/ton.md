# Ton

## Regel

- Der Browser lässt Ton erst nach einem Klick oder Tastendruck zu. Der erste Ton gehört darum zu einer Handlung des
  Menschen, nie zum Laden der Seite.
- Kurze Töne macht die Web Audio API selbst, ohne Datei: ein `OscillatorNode` für die Höhe, ein `GainNode` für die
  Lautstärke. Ohne den Abfall am Ende knackt es.
- Es gibt einen einzigen `AudioContext` für das ganze Programm. Er entsteht beim ersten Ton; steht er danach auf
  `"suspended"`, weckt ihn `resume()`.
- Musik und Geräusche aus einer Datei spielt `new Audio("ton/treffer.mp3")`. `play()` kann scheitern, darum
  `.catch(() => {})`: Ein fehlender Ton hält das Programm nie an.
- Welcher Ton zu was gehört, ist eine Tabelle, `TOENE.treffer`. Die Logik sagt nur, was geschah, und spielt nichts.
- Ein Knopf schaltet den Ton aus, `aria-pressed` zeigt es, und das Programm merkt es sich (Karte `speicher` bei `js`).
- Ton allein sagt nie etwas: Was er meldet, ist auch zu sehen.
- Ein Test hört nichts. Er prüft mit einem `merker`, welcher Ton verlangt wurde, und dass der Knopf ihn ausschaltet.
- MDN: Web Audio API, `OscillatorNode`, `HTMLMediaElement.play()`; in allen Browsern seit April 2021.

## Beispiel

```html
<button type="button" id="ton" aria-pressed="true">Ton</button>
```

```javascript
// oberflaeche/ton.js: kurze Töne ohne Datei
const TOENE = {
  treffer: { von: 660, bis: 880, dauer: 0.12 },
  vorbei: { von: 300, bis: 90, dauer: 0.5 },
};
let kontext = null;

export function spiele(name) {
  const { von, bis, dauer } = TOENE[name];
  kontext ??= new AudioContext();
  if (kontext.state === "suspended") kontext.resume();
  const jetzt = kontext.currentTime;
  const ton = kontext.createOscillator();
  const laut = kontext.createGain();
  ton.frequency.setValueAtTime(von, jetzt);
  ton.frequency.exponentialRampToValueAtTime(bis, jetzt + dauer);
  laut.gain.setValueAtTime(0.2, jetzt);
  laut.gain.exponentialRampToValueAtTime(0.001, jetzt + dauer);
  ton.connect(laut).connect(kontext.destination);
  ton.start(jetzt);
  ton.stop(jetzt + dauer);
}

// Liefert die Funktion, mit der das Programm Töne verlangt; der Knopf schaltet sie stumm
export function macheTon(knopf, spieleTon = spiele, an = true) {
  const zeige = () => knopf.setAttribute("aria-pressed", String(an));
  knopf.addEventListener("click", () => {
    an = !an;
    zeige();
  });
  zeige();
  return (name) => { if (an) spieleTon(name); };
}
```

## Nicht so

- `<audio autoplay>` oder ein Ton beim Laden: Der Browser sperrt ihn, und `play()` wirft.
- Je Ton ein neuer `AudioContext`: Nach wenigen Tönen ist Schluss.
- `exponentialRampToValueAtTime(0, …)`: Null geht nicht, es wirft. Nimm `0.001`.
- Lautstärke 1 für einen kurzen Ton: Das erschreckt. 0,1 bis 0,3 reicht.
