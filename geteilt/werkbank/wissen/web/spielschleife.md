# Spielschleife

## Regel

- Bewegt sich etwas dauernd, ruft `requestAnimationFrame` vor jedem Bild deine Funktion. Je nach Bildschirm ist das 60-
  oder 144-mal in der Sekunde: Gerechnet wird in Sekunden, nie in Bildern.
- Die Logik läuft in festen Schritten von 1/60 Sekunde. Die vergangene Zeit wird gesammelt und in Schritte geteilt; was
  übrig bleibt, kommt ins nächste Bild. So läuft das Spiel auf jedem Gerät gleich.
- Mehr als 0,1 Sekunden auf einmal zählen nicht: Nach einer Pause im anderen Tab rechnete es sonst alles nach.
- Ein Schritt ist eine reine Funktion in `logik/`: `schritt(zustand, eingabe, dt)` liefert den neuen Zustand. Zeichnen
  liest ihn nur. Zufall bekommt sie als Argument.
- Ist die Seite nicht zu sehen, steht das Spiel: `visibilitychange` und `dok.hidden`.
- Die Schleife läuft einmal. Wer sie startet, bekommt eine Funktion zurück, die sie anhält.
- Ein Test prüft `schritt` mit `rufe`, ohne Uhr, und das Ganze mit `warte(1000)`.
- MDN: `requestAnimationFrame()`, Page Visibility API; in allen Browsern seit Jahren.

## Beispiel

```javascript
// logik/ball.js: ein Schritt des Spiels, ohne DOM
export const BREITE = 320;
const TEMPO = 120;

export function anfang() {
  return { x: 20, richtung: 1, punkte: 0 };
}

export function schritt(zustand, eingabe, dt) {
  const richtung = eingabe.umkehren ? -zustand.richtung : zustand.richtung;
  const x = zustand.x + richtung * TEMPO * dt;
  if (x >= 0 && x <= BREITE) return { ...zustand, x, richtung };
  return { x: Math.min(Math.max(x, 0), BREITE), richtung: -richtung, punkte: zustand.punkte + 1 };
}
```

```javascript
// oberflaeche/schleife.js: ruft rechne in festen Schritten und danach zeichne
const SCHRITT = 1 / 60;
const HOECHSTENS = 0.1;

export function starteSchleife(rechne, zeichne) {
  let zuletzt = null;
  let rest = 0;
  let nummer = 0;
  function bild(jetzt) {
    rest += Math.min((jetzt - (zuletzt ?? jetzt)) / 1000, HOECHSTENS);
    zuletzt = jetzt;
    for (; rest >= SCHRITT; rest -= SCHRITT) rechne(SCHRITT);
    zeichne();
    nummer = requestAnimationFrame(bild);
  }
  nummer = requestAnimationFrame(bild);
  return () => cancelAnimationFrame(nummer);
}
```

```javascript
// oberflaeche/spiel.js: verbindet beides und pausiert, wenn die Seite nicht zu sehen ist
import { anfang, schritt } from "../logik/ball.js";
import { starteSchleife } from "./schleife.js";

export function starte(ball, stand, dok, zustand = anfang()) {
  const rechne = (dt) => { zustand = schritt(zustand, { umkehren: false }, dt); };
  const zeichne = () => {
    ball.style.setProperty("--x", `${zustand.x}px`);
    stand.textContent = `Punkte: ${zustand.punkte}`;
  };
  let halte = starteSchleife(rechne, zeichne);
  dok.addEventListener("visibilitychange", () => {
    halte();
    if (!dok.hidden) halte = starteSchleife(rechne, zeichne);
  });
}
```

## Nicht so

- `setInterval(schritt, 16)`: Es läuft neben dem Bildschirm her und stockt.
- `x += 2` in jedem Bild: Auf einem schnellen Bildschirm ist das Spiel doppelt so schnell.
- Der Zustand im DOM, `ball.offsetLeft + 2`: Kein Test kann ihn rechnen.
- `starteSchleife` bei jedem neuen Spiel, ohne die alte anzuhalten: Es wird jedes Mal schneller.
