# Formulare prüfen

## Regel

- Was gilt, steht am Feld, und der Browser prüft es: `required`, `maxlength`, `min`, `max`, `step`, `pattern` und die
  Art, `type="email"`, `"number"`, `"date"`. Leerzeichen allein sind für `required` schon etwas; mit
  `pattern=".*\S.*"` dazu nicht.
- Nennt der Auftrag den Satz für die Meldung, steht er auf der Seite, gleich unter dem Feld, in einem Element mit
  `role="alert"`, und das Formular trägt `novalidate`. Der Code fragt den Browser, ob das Feld stimmt,
  `feld.validity.valid`, und rechnet nicht selbst nach.
- Nennt er keinen, bleibt `novalidate` weg: Der Browser hält das Formular auf und sagt am Feld, was fehlt.
- Was nur der Code weiß, sagt er dem Feld: `feld.setCustomValidity("Den Titel gibt es schon.")`. Bei der nächsten
  Eingabe nimmt er es mit `setCustomValidity("")` zurück, sonst bleibt das Feld falsch.
- Die Werte liest `Object.fromEntries(new FormData(form))`, je Feld unter seinem `name` und immer als Text; ein Datum
  ist `"2026-12-31"`.
- Ein Betrag wie „1.234,50“ ist `type="text"` mit `inputmode="decimal"`, und der Code rechnet ihn um: `type="number"`
  nimmt ihn nicht an.
- Jedes Feld hat sein `<label for="…">`; ein `placeholder` ersetzt es nicht.
- Ist etwas falsch, geht der Fokus ins erste falsche Feld. Nach dem Speichern leert `form.reset()` das Formular.
- Ein Test schreibt in die Felder, klickt den Knopf und liest den Satz auf der Seite.
- MDN: Client-side form validation, `ValidityState`, `FormData`; in allen Browsern seit 2018, `:user-invalid` seit 2023.

## Beispiel

```html
<form id="neu" novalidate>
  <label for="titel">Titel</label>
  <input id="titel" name="titel" required pattern=".*\S.*" maxlength="60" autocomplete="off">
  <p class="fehler" id="titel-fehler" role="alert"></p>
  <label for="anzahl">Anzahl</label>
  <input id="anzahl" name="anzahl" type="number" min="1" max="99" value="1" required>
  <p class="fehler" id="anzahl-fehler" role="alert"></p>
  <label for="faellig">Fällig am</label>
  <input id="faellig" name="faellig" type="date">
  <button type="submit">Eintrag hinzufügen</button>
</form>
```

```javascript
// oberflaeche/formular.js: liest das Formular und zeigt unter dem Feld, was fehlt
const MELDUNGEN = {
  titel: "Der Titel fehlt.",
  anzahl: "Die Anzahl ist eine Zahl von 1 bis 99.",
};

export function hoereAufFormular(form, beiEintrag) {
  const felder = Object.keys(MELDUNGEN).map((name) => form.elements[name]);
  const zeige = (feld) => {
    form.querySelector(`#${feld.name}-fehler`).textContent = feld.validity.valid ? "" : MELDUNGEN[feld.name];
  };
  form.addEventListener("submit", (ereignis) => {
    ereignis.preventDefault();
    felder.forEach(zeige);
    const falsch = felder.find((feld) => !feld.validity.valid);
    if (falsch) {
      falsch.focus();
      return;
    }
    const werte = Object.fromEntries(new FormData(form));
    beiEintrag({ titel: werte.titel.trim(), anzahl: Number(werte.anzahl), faellig: werte.faellig || null });
    form.reset();
    form.elements.titel.focus();
  });
}
```

```css
.fehler {
  color: var(--fehler);
}

input:user-invalid {
  border-color: var(--fehler);
}
```

## Nicht so

- Auf `click` am Knopf hören statt auf `submit` am Formular: Die Eingabetaste tut dann nichts.
- Ein eigener Satz im Code, und das Formular ohne `novalidate`: Der Browser hält es auf, und `submit` kommt nie.
- `:invalid` färben: Das ist schon beim Öffnen rot. `:user-invalid` wartet, bis der Mensch dort war.
- `type="number"` für Postleitzahl oder Telefon: Die führende Null fällt weg. Nimm `inputmode="numeric"`.
