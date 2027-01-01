# Dateien öffnen, speichern, kopieren

## Regel

- Speichern: Der Text wird ein `Blob`, `URL.createObjectURL` macht daraus eine Adresse, und ein Verweis mit `download`
  lädt sie herunter. Danach gibt `URL.revokeObjectURL` den Speicher frei. Der Name trägt den Tag:
  `liste-2026-12-31.csv`.
- Öffnen: `<input type="file" accept=".csv">` mit seinem `<label>`, dann `await feld.files[0].text()`. Danach
  `feld.value = ""`, sonst lässt sich dieselbe Datei kein zweites Mal wählen.
- Was in der Datei steht, liest eine reine Funktion in `logik/`. Sie wirft einen `Error` mit der Zeile, die nicht passt;
  nur sie prüft ein Test, mit `rufe`.
- Überschreibt das Öffnen, was schon da ist, fragt das Programm vorher.
- Hineinziehen ist immer nur ein zweiter Weg neben dem Feld: `dragover` und `drop`, beide mit `preventDefault()`, die
  Datei steht in `ereignis.dataTransfer.files[0]`.
- Kopieren: `await navigator.clipboard.writeText(text)`, nur nach einem Klick. Danach steht neben dem Knopf „Kopiert“.
- Eine CSV für Excel auf Deutsch trennt mit Semikolon, schreibt Zahlen mit Komma und beginnt mit `"\uFEFF"`, sonst
  werden Umlaute falsch.
- MDN: `Blob`, `<a download>`, `File`, Clipboard API; in allen Browsern seit Juni 2024.

## Beispiel

```html
<button type="button" id="speichern">Liste speichern</button>
<label for="datei">Liste öffnen</label>
<input type="file" id="datei" accept=".csv">
```

```javascript
// logik/csv.js: Text und Liste, ohne DOM
export function alsCsv(eintraege) {
  const zeilen = eintraege.map((e) => `${e.titel};${String(e.betrag).replace(".", ",")}`);
  return `\uFEFF${["Titel;Betrag", ...zeilen].join("\r\n")}\r\n`;
}

export function ausCsv(text) {
  const [, ...zeilen] = text.replace("\uFEFF", "").trim().split(/\r?\n/);
  return zeilen.map((zeile, i) => {
    const [titel, betrag] = zeile.split(";");
    const zahl = Number(betrag?.replace(",", "."));
    if (!titel || !betrag || Number.isNaN(zahl)) throw new Error(`Zeile ${i + 2} ist nicht lesbar: ${zeile}`);
    return { titel, betrag: zahl };
  });
}
```

```javascript
// oberflaeche/datei.js: herunterladen und öffnen
export function lade(name, text, dok) {
  const adresse = URL.createObjectURL(new Blob([text], { type: "text/csv" }));
  const verweis = dok.createElement("a");
  verweis.href = adresse;
  verweis.download = name;
  verweis.click();
  setTimeout(() => URL.revokeObjectURL(adresse), 1000);
}

export function hoereAufDatei(feld, beiText) {
  feld.addEventListener("change", async () => {
    const [datei] = feld.files;
    if (!datei) return;
    beiText(await datei.text());
    feld.value = "";
  });
}
```

## Nicht so

- `zeile.split(",")` bei Zahlen mit Komma: Aus 12,50 werden zwei Felder.
- `dragover` ohne `preventDefault()`: Der Browser öffnet die Datei statt der Seite.
- Beim Öffnen alles ersetzen, bevor die Datei geprüft ist: Ist sie falsch, ist die alte Liste weg.
