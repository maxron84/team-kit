# Mehrere Ansichten in einer Seite

## Regel

- Hat das Programm mehrere Ansichten, etwa Liste und Eintrag, steht die gezeigte in der Adresse: `#/liste`,
  `#/eintrag/7`. So gehen Zurück, Neuladen und ein Lesezeichen, ohne Paket.
- Gewechselt wird mit einem Verweis, `<a href="#/liste">`. Der Code hört auf `hashchange` und zeichnet, was in der
  Adresse steht; beim Start ruft er dieselbe Funktion einmal selbst.
- Eine reine Funktion macht aus der Adresse die Ansicht. Was sie nicht kennt, führt zur ersten.
- Suche und Sortierung stehen hinter dem Fragezeichen und werden mit `URLSearchParams` gelesen. Geschrieben werden sie
  mit `history.replaceState`, sonst legt jeder Buchstabe einen Schritt für Zurück an.
- Nach dem Wechsel heißt `dok.title` wie die Ansicht, und der Fokus steht auf ihrer Überschrift (`tabindex="-1"`).
- Der Verweis auf die gezeigte Ansicht trägt `aria-current="page"`, und der Stil färbt ihn danach.
- Springt ein Menü zu Abschnitten (`href="#kontakt"`), ist das keine Ansicht: Dafür braucht es keinen Code.
- Ein Test klickt den Verweis in `im_seite` und liest die Überschrift.
- MDN: `hashchange`, `URLSearchParams`, `History.replaceState()`; in allen Browsern seit Jahren.

## Beispiel

```html
<nav id="menue">
  <a href="#/liste">Liste</a>
  <a href="#/hilfe">Hilfe</a>
</nav>
<main>
  <h1 id="titel" tabindex="-1"></h1>
  <div id="inhalt"></div>
</main>
```

```javascript
// logik/adresse.js: von der Adresse zur Ansicht, ohne DOM
const ANSICHTEN = ["liste", "eintrag", "hilfe"];

export function ansichtAus(hash) {
  const [name, id = null] = hash.replace(/^#\//, "").split("/");
  return ANSICHTEN.includes(name) ? { name, id } : { name: "liste", id: null };
}
```

```javascript
// oberflaeche/wege.js: zeichnet, was in der Adresse steht; zeichner ist je Ansicht { titel, zeichne }
import { ansichtAus } from "../logik/adresse.js";

export function starteWege(dok, fenster, zeichner) {
  function zeige() {
    const { name, id } = ansichtAus(fenster.location.hash);
    const titel = dok.getElementById("titel");
    titel.textContent = zeichner[name].titel;
    dok.title = zeichner[name].titel;
    zeichner[name].zeichne(dok.getElementById("inhalt"), id);
    for (const verweis of dok.querySelectorAll("#menue a")) {
      if (verweis.getAttribute("href") === `#/${name}`) verweis.setAttribute("aria-current", "page");
      else verweis.removeAttribute("aria-current");
    }
    return titel;
  }
  fenster.addEventListener("hashchange", () => zeige().focus());
  zeige();
}
```

## Nicht so

- Ansichten nur mit `hidden` umschalten und die Adresse lassen, wie sie ist: Zurück verlässt das Programm.
- `location.href = "liste.html"` für eine Ansicht: Die Seite lädt neu, und der Zustand ist weg.
- `eval` oder `zeichner[hash]` mit dem rohen Text der Adresse: Sie kommt vom Menschen, auch falsch.
