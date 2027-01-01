# Wiederkehrende Bausteine

## Regel

- Was mehrmals gleich aussieht, eine Karte oder eine Zeile, steht einmal in der Seite, in `<template id="…">`. Der
  Browser zeigt es nicht, und das HTML bleibt im HTML.
- Eine Funktion macht daraus ein Element: `vorlage.content.cloneNode(true)` kopiert, `textContent` füllt, zurück kommt
  das fertige Element. Sie bekommt die Daten und das Dokument und hängt selbst nichts in die Seite.
- In einer Vorlage stehen Klassen, keine ids: Die Kopien hätten alle dieselbe.
- Ein Baustein meldet nach außen mit einem eigenen Ereignis, `new CustomEvent("loeschen", { bubbles: true, detail })`.
  Die Liste hört einmal zu, und der Baustein weiß nicht, wer ihn benutzt.
- Viele auf einmal: `liste.replaceChildren(...eintraege.map((e) => karte(e, dok)))`, ein einziger Umbau der Seite.
- Eigene Elemente (`customElements.define`, Shadow DOM) brauchst du dafür nicht: Die Funktion reicht, und ein Test sieht
  hinein.
- Ein Test ruft die Funktion mit `im_dom(…, seite="src/index.html")`, denn die Vorlage steht in der Seite.
- MDN: `<template>`, `Node.cloneNode()`, `CustomEvent`; in allen Browsern seit Jahren.

## Beispiel

```html
<ul id="liste"></ul>
<template id="karte">
  <li class="karte">
    <b class="karte-titel"></b>
    <span class="karte-datum"></span>
    <button type="button" class="karte-weg">Löschen</button>
  </li>
</template>
```

```javascript
// oberflaeche/karte.js: eine Karte aus der Vorlage und die Liste daraus
export function karte(eintrag, dok) {
  const neu = dok.getElementById("karte").content.cloneNode(true).querySelector(".karte");
  neu.querySelector(".karte-titel").textContent = eintrag.titel;
  neu.querySelector(".karte-datum").textContent = eintrag.datum;
  const weg = neu.querySelector(".karte-weg");
  weg.setAttribute("aria-label", `${eintrag.titel} löschen`);
  weg.addEventListener("click", () => {
    neu.dispatchEvent(new CustomEvent("loeschen", { bubbles: true, detail: { id: eintrag.id } }));
  });
  return neu;
}

export function zeigeListe(eintraege, liste, dok) {
  liste.replaceChildren(...eintraege.map((eintrag) => karte(eintrag, dok)));
}

export function hoereAufListe(liste, beiLoeschen) {
  liste.addEventListener("loeschen", (ereignis) => beiLoeschen(ereignis.detail.id));
}
```

## Nicht so

- HTML im Code zusammensetzen, ``liste.innerHTML += `<li>${titel}</li>` ``: Ein `<` im Titel zerlegt die Seite.
- `dok.querySelector("#karte .karte")`: In einer Vorlage findet das nichts, es geht nur über `content`.
- `hoereAufListe` bei jedem Zeichnen: Dann löscht ein Klick zweimal.
- Ein `CustomEvent` ohne `bubbles: true`: Die Liste hört es nicht.
