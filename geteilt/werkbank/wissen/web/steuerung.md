# Steuern mit Tasten, Finger und Gamepad

## Regel

- Für einen Zug genügt `click`: Maus, Finger und Eingabetaste lösen es aus.
- Hält der Mensch eine Taste, merkt sich ein `Set`, welche unten sind: `keydown` legt `ereignis.code` hinein, `keyup`
  nimmt es heraus. Die Schleife fragt das `Set`. `code` ist die Taste selbst (`"KeyW"`), egal wie die Tastatur
  eingestellt ist.
- Pfeile und Leertaste rollen sonst die Seite: Für die Tasten des Spiels ruft der Zuhörer `preventDefault()`, für alle
  anderen nicht.
- Verliert das Fenster den Fokus, kommt kein `keyup`: Bei `blur` ist das `Set` leer.
- Ziehen mit Maus oder Finger sind Pointer Events: `pointerdown`, `pointermove`, `pointerup`. `setPointerCapture` hält
  den Finger fest, auch wenn er das Element verlässt, und `touch-action: none` im Stil hindert die Seite am Rollen.
- Ein Spiel geht auch ohne Tastatur: auf dem Handy mit Knöpfen, mindestens 44 mal 44 Pixel, oder durch Ziehen.
- Ein Gamepad meldet sich mit `gamepadconnected`. Danach fragt die Schleife in jedem Bild neu,
  `navigator.getGamepads()[0]`; Achsen unter 0,2 zählen als Ruhe.
- Aus Tasten, Finger und Gamepad wird dieselbe Eingabe, etwa `{ x: -1, schuss: true }`. Die Logik kennt nur sie.
- Ein Test drückt mit `("body", "keydown", "ArrowLeft")`; die Eingabe aus dem `Set` prüft er mit `rufe`.
- MDN: `KeyboardEvent.code`, Pointer events, Gamepad API; in allen Browsern seit 2020.

## Beispiel

```javascript
// logik/eingabe.js: von den Tasten zur Eingabe, ohne DOM
export const TASTEN = ["ArrowLeft", "ArrowRight", "KeyA", "KeyD", "Space"];

export function eingabeAus(unten) {
  const links = unten.includes("ArrowLeft") || unten.includes("KeyA");
  const rechts = unten.includes("ArrowRight") || unten.includes("KeyD");
  return { x: Number(rechts) - Number(links), schuss: unten.includes("Space") };
}
```

```javascript
// oberflaeche/tasten.js: welche Tasten gerade unten sind, und Ziehen
import { TASTEN } from "../logik/eingabe.js";

export function hoereAufTasten(dok, fenster) {
  const unten = new Set();
  dok.addEventListener("keydown", (ereignis) => {
    if (!TASTEN.includes(ereignis.code)) return;
    ereignis.preventDefault();
    unten.add(ereignis.code);
  });
  dok.addEventListener("keyup", (ereignis) => unten.delete(ereignis.code));
  fenster.addEventListener("blur", () => unten.clear());
  return () => [...unten];
}

export function hoereAufZiehen(griff, beiZug) {
  let start = null;
  griff.addEventListener("pointerdown", (ereignis) => {
    griff.setPointerCapture(ereignis.pointerId);
    start = { x: ereignis.clientX, y: ereignis.clientY };
  });
  griff.addEventListener("pointermove", (ereignis) => {
    if (start) beiZug(ereignis.clientX - start.x, ereignis.clientY - start.y);
  });
  for (const ende of ["pointerup", "pointercancel"]) griff.addEventListener(ende, () => { start = null; });
}
```

```css
.griff {
  touch-action: none;
  min-width: 44px;
  min-height: 44px;
  cursor: grab;
}
```

## Nicht so

- Die Figur gleich im `keydown` bewegen: Zuerst stockt sie, dann läuft sie im Takt der Tastenwiederholung.
- `ereignis.keyCode === 37`: veraltet; `ereignis.code === "ArrowLeft"`.
- `mousedown` und dazu `touchstart`: Auf dem Handy kommt beides, und alles geschieht doppelt.
- `preventDefault()` bei jeder Taste: Tab und die Tasten des Browsers gehen nicht mehr.
