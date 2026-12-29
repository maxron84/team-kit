# DOM und Ereignisse

## Regel

- Zeichnen heißt: den Inhalt der Wurzel ersetzen, `wurzel.replaceChildren()`, dann neue Elemente mit
  `dok.createElement` und Text mit `textContent`. Nie `innerHTML` mit Daten.
- Jede Zelle trägt ihre Lage in `dataset` (`zelle.dataset.z = String(z)`) und ihren Zustand als Klasse
  (`zelle.classList.add("schwarz")`); wie das aussieht, sagt das CSS.
- Klicks: ein Zuhörer an der Wurzel, nicht einer je Zelle. Er sucht die Zelle mit
  `ereignis.target.closest(".zelle")` und liest `Number(zelle.dataset.z)`. Angemeldet wird einmal, in `verdrahte`,
  nie beim Zeichnen.
- Eine Funktion am DOM bekommt, was sie braucht, als Argument: Zustand, Wurzel, Dokument und für das, was ein Klick
  auslöst, eine Funktion (`beiKlick`). So prüft ein Test sie mit `im_dom`, `element(...)`, `DOKUMENT` und
  `merker(...)`.
- Eingaben stehen in einem `form` mit einem Knopf; so geht auch Enter. Der Zuhörer zu `submit` ruft zuerst
  `ereignis.preventDefault()`, sonst lädt der Browser die Seite neu. Gelesen wird `feld.value`, immer ein Text, bei
  einem Kreuz `feld.checked`. Soll das Programm falsche Eingaben selbst melden, trägt das `form` `novalidate`.
- Was der Mensch lesen soll (wer am Zug ist, der Stand), steht als Text in einem eigenen Element mit id.
- Was man anklickt, ist ein `button` oder trägt `aria-label`.

## Beispiel

```javascript
// oberflaeche/ansicht.js: zeichnen und Klicks
export function zeichne(zustand, wurzel, dok) {
  wurzel.replaceChildren();
  zustand.brett.forEach((zeile, z) => {
    zeile.forEach((feld, s) => {
      const zelle = dok.createElement("button");
      zelle.className = "zelle";
      if (feld) zelle.classList.add(feld);
      zelle.dataset.z = String(z);
      zelle.dataset.s = String(s);
      zelle.setAttribute("aria-label", `Feld ${z + 1}, ${s + 1}`);
      wurzel.append(zelle);
    });
  });
}

export function verdrahte(wurzel, beiKlick) {
  wurzel.addEventListener("click", (ereignis) => {
    const zelle = ereignis.target.closest(".zelle");
    if (zelle) beiKlick(Number(zelle.dataset.z), Number(zelle.dataset.s));
  });
}

export function zeigeStand(zustand, anzeige) {
  anzeige.textContent = `Am Zug: ${zustand.amZug}`;
}

export function hoereZu(form, feld, beiEingabe) {
  form.addEventListener("submit", (ereignis) => {
    ereignis.preventDefault();
    beiEingabe(feld.value.trim());
    feld.value = "";
    feld.focus();
  });
}
```

## Nicht so

- `wurzel.innerHTML = "<div>" + name + "</div>"`: Text aus Daten wird zu HTML.
- `addEventListener` in `zeichne`: Nach jedem Zug hängt ein Zuhörer mehr, und ein Klick zählt doppelt.
- `zelle.style.background = "black"`: Farben gehören ins CSS, an eine Klasse.
- `zelle.dataset.z + 1` ohne `Number(...)`: Es ist ein Text, `"3" + 1` ergibt `"31"`.
- `wurzel.createElement("li")` oder `wurzel.ownerDocument`: `wurzel` ist einmal ein Element, einmal das Dokument
  selbst, und einem von beiden fehlt es. Ohne Argument `dok` geht immer `document.createElement("li")`.
