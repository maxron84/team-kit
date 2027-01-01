# Aufklappen, Dialog und Menü

## Regel

- Nimm, was der Browser mitbringt: Er öffnet und schließt, hört auf Esc und setzt den Fokus.
- Etwas klappt an seiner Stelle auf, etwa die Antwort auf eine Frage: `<details>` mit `<summary>`, ohne Code. Haben
  mehrere denselben `name`, ist immer nur eines offen.
- Etwas hält die Seite an, bis der Mensch antwortet, etwa eine Rückfrage: `<dialog>`, geöffnet mit
  `dialog.showModal()`. Ein `<form method="dialog">` darin schließt ihn mit jedem seiner Knöpfe, und
  `dialog.returnValue` ist dann der `value` des Knopfs. Esc schließt ihn auch und lässt `returnValue`, wie es war:
  Setz es vor jedem Öffnen auf `""`.
- Die Antwort liest der Code im Ereignis `close`, einmal angemeldet, nicht bei jedem Öffnen.
- Ein Fenster mit mehr Text ist derselbe `<dialog>`, mit einem Knopf „Schließen“. Soll auch ein Klick daneben schließen,
  zählt der Ort des Klicks: Ziel ist der Dialog auch, wenn jemand seinen Innenrand trifft. `closedby="any"` nimmst du
  dafür noch nicht, Safari kann es erst seit Kurzem.
- Etwas schwebt über der Seite, und sie geht weiter, etwa eine Auswahl: das Attribut `popover` am Element und
  `popovertarget="<id>"` am Knopf, ohne Code. Ein Klick daneben schließt es.
- Das Menü in der Leiste, am Handy hinter einem Knopf und am PC offen, ist nichts davon: ein `<nav>` mit `hidden`, und
  ab 768 Pixeln hebt der Stil das auf (Karte `css`). Ein Klick auf den Knopf schaltet `hidden` um; Esc, ein Klick
  daneben und einer auf einen Verweis setzen es.
- Ein Test klickt wie der Mensch: erst den Knopf, der öffnet, dann den im Dialog.
- MDN: `<dialog>` (in allen Browsern seit 2022), `<details name>` (seit 2024), Popover API (seit Januar 2025).

## Beispiel

```html
<details name="fragen">
  <summary>Was kostet ein Kurs?</summary>
  <p>Ein Abend kostet 25&nbsp;€.</p>
</details>
<details name="fragen">
  <summary>Was bringe ich mit?</summary>
  <p>Eine Schürze.</p>
</details>

<button type="button" popovertarget="sortieren">Sortieren</button>
<div id="sortieren" popover>
  <button type="button" value="name">Nach Name</button>
  <button type="button" value="datum">Nach Datum</button>
</div>

<button type="button" id="leeren">Liste leeren</button>
<dialog id="rueckfrage" aria-labelledby="rueckfrage-titel">
  <form method="dialog">
    <h2 id="rueckfrage-titel">Liste leeren?</h2>
    <p>Das lässt sich nicht rückgängig machen.</p>
    <button value="ja">Leeren</button>
    <button value="nein" autofocus>Abbrechen</button>
  </form>
</dialog>
```

```javascript
// oberflaeche/rueckfrage.js: fragt nach, bevor etwas weg ist
export function frageVorher(knopf, dialog, beiJa) {
  knopf.addEventListener("click", () => {
    dialog.returnValue = "";
    dialog.showModal();
  });
  dialog.addEventListener("close", () => {
    if (dialog.returnValue === "ja") beiJa();
  });
}
```

```javascript
// oberflaeche/fenster.js: ein Klick daneben schließt den Dialog, einer auf seinen Innenrand nicht
export function schliesseDaneben(dialog) {
  dialog.addEventListener("click", (e) => {
    const { left, right, top, bottom } = dialog.getBoundingClientRect();
    const innen = e.clientX > left && e.clientX < right && e.clientY > top && e.clientY < bottom;
    if (e.target === dialog && !innen) dialog.close();
  });
}
```

## Nicht so

- Das Menü der Leiste als `<dialog>` oder mit `popover`: Am PC ist es dann zu oder liegt über der Seite, bis der Stil
  alles wieder aufhebt.
- Ein `<div class="modal">` mit grauer Fläche, eigenem Schließen und `z-index: 9999`: Esc, Fokus und Vorleseprogramm
  fehlen. Die graue Fläche gibt es schon, sie heißt `dialog::backdrop`.
- `dialog.open = true` statt `showModal()`: Die Seite dahinter bleibt bedienbar.
- `dialog { display: flex; }`: Dann ist er immer zu sehen. Richtig ist `dialog[open] { display: flex; }`.
- Ein Knopf im Dialog ohne `value`: Die Antwort bleibt leer.
- Nur `if (e.target === dialog) dialog.close()`: Auch ein Klick auf den Innenrand macht das Fenster zu.
