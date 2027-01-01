# Aufbau, Tastatur und Vorlesen

## Regel

- Nimm das Element, das sagt, was es ist: `<header>`, `<nav>`, `<main>` (einmal), `<section>` mit ihrer Überschrift,
  `<footer>`. Ein `<div>` ist nur für das Aussehen da.
- Eine `<h1>` je Seite, darunter `<h2>`, darunter `<h3>`, ohne Sprung. Wie groß sie sind, sagt der Stil.
- `<a href>` führt irgendwohin, `<button type="button">` tut etwas. Beide gehen mit der Tastatur von selbst, ein
  `<div>` mit `click` nicht.
- Was nur ein Symbol zeigt, hat `aria-label`. Ein Knopf, der etwas auf- und zuklappt, hat `aria-expanded`, einer, der
  an- und ausschaltet, `aria-pressed`; der Code hält beide aktuell.
- Ändert sich etwas, ohne dass der Mensch dort ist, etwa „Gespeichert“, steht es in einem Element mit `role="status"`.
  Es ist von Anfang an in der Seite, der Code ändert nur seinen Text.
- Verschwindet das Element mit dem Fokus, etwa eine gelöschte Zeile, setzt der Code ihn auf das nächste, sonst beginnt
  die Tastatur wieder ganz oben.
- Die Reihenfolge in der Seite ist die Reihenfolge mit Tab. `tabindex` größer als 0 gibt es nicht.
- Der erste Verweis der Seite ist „Zum Inhalt springen“, sichtbar, sobald er den Fokus hat.
- Was man antippt, ist mindestens 44 Pixel hoch.
- Ein Test liest die Attribute, `lauf.finde("#mehr")["attribute"]["aria-expanded"]`.
- MDN: HTML elements reference, ARIA, `:focus-visible`; in allen Browsern seit Jahren.

## Beispiel

```html
<a class="sprung" href="#inhalt">Zum Inhalt springen</a>
<header>
  <nav aria-label="Bereiche"><a href="#kurse">Kurse</a></nav>
</header>
<main id="inhalt" tabindex="-1">
  <h1>Töpferei</h1>
  <section id="kurse" aria-labelledby="kurse-titel">
    <h2 id="kurse-titel">Kurse</h2>
    <button type="button" id="mehr" aria-expanded="false" aria-controls="termine">Termine zeigen</button>
    <ul id="termine" hidden></ul>
  </section>
  <p id="stand" role="status"></p>
</main>
```

```css
.sprung {
  position: absolute;
  left: -100vw;
}

.sprung:focus {
  left: 1rem;
  top: 1rem;
  z-index: 1;
  padding: 0.75rem;
  background: var(--grund);
}
```

```javascript
// oberflaeche/bedienung.js: aufklappen und Fokus nach dem Löschen
export function klappeAuf(knopf, teil) {
  knopf.addEventListener("click", () => {
    teil.hidden = !teil.hidden;
    knopf.setAttribute("aria-expanded", String(!teil.hidden));
  });
}

export function loescheZeile(zeile, ueberschrift) {
  const naechste = zeile.nextElementSibling ?? zeile.previousElementSibling;
  zeile.remove();
  (naechste?.querySelector("button") ?? ueberschrift).focus();
}
```

## Nicht so

- `<div class="knopf" onclick="…">`: Ohne Maus kommt niemand hin.
- `<h3>`, weil sie gerade die richtige Größe hat: Wer sich vorlesen lässt, verliert den Aufbau.
- `role="button"` an einem `<div>` und dann Eingabetaste und Leertaste von Hand: `<button>` kann es schon.
- `aria-label` an einem Knopf mit Text: Der Text wird dann nicht mehr vorgelesen.
