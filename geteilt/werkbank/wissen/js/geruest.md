# Gerüst: Module und Start

## Regel

- Der Code ist ES-Module unter `src/`, eine Datei je Aufgabe, in Ordnern nach Aufgabe (Kit-BL-587):
  `logik/regeln.js` (Zustand und Regeln, ohne DOM), `oberflaeche/ansicht.js` (zeichnen und Klicks),
  `oberflaeche/spiel.js` (verbindet beides; es lädt ein Modul am DOM und gehört darum zur Oberfläche), was im
  Browser speichert, in `daten/` (Karte `speicher`) und oben `main.js` (der Start) neben der Seite `index.html`. Der
  Stil liegt in `stil/`.
- Ein Modul trägt nur Deklarationen: `import`, `export function`, `export const`. Was ein Test oder ein anderes
  Modul ruft, ist exportiert. Ein Modul lädt ein anderes mit dem Pfad ab sich selbst und der Endung: im selben
  Ordner `import { zeichne } from "./ansicht.js";`, aus `oberflaeche/` in die Logik
  `import { anfang } from "../logik/regeln.js";`, aus `main.js` `import { starte } from "./oberflaeche/spiel.js";`.
- Nur `main.js` tut beim Laden etwas: Es holt die Elemente der Seite und ruft `starte`. Die Seite lädt nur dieses
  Modul: `<script type="module" src="main.js"></script>`. Kein Test ruft `main.js` direkt; die ganze Seite prüft
  ein Test mit `im_seite`, `starte` mit `im_dom`.
- Code am DOM bekommt die Elemente und das Dokument als Argumente (`wurzel`, `dok`), nie aus `document` oben in
  einem Modul: So ruft ein Test ihn mit den Platzhaltern der Brücke.
- `starte` nimmt den Zustand, mit dem es beginnt, als letztes Argument, mit dem Anfang als Vorgabe
  (`zustand = anfang()`); `main.js` ruft es ohne. So beginnt ein Test mitten im Spiel (etwa dort, wo ein Spieler
  passt), statt den Weg dahin Klick für Klick zu spielen (Kit-BL-593). Merkt sich der Browser den Zustand, lädt
  `starte` ihn selbst mit `laden()`, ohne dieses Argument, und der Test gibt den Speicher mit (Karte `speicher`).
- Braucht `starte` mehr als ein, zwei Elemente (ein Formular, Felder, Knöpfe), holt es sie selbst aus dem Dokument:
  `starte(dok, zustand = anfang())` mit `dok.getElementById("raten")`, und `main.js` ruft `starte(document)`.
- Geleert und neu gezeichnet wird nur ein eigenes, leeres Element der Seite, das neben Überschrift, Formular und
  Knöpfen steht (Kit-BL-722).
- `package.json` trägt `"type": "module"` (das Kit legt sie an). Kein npm, keine Pakete, kein Bundler: Was der
  Browser kann, reicht.
- Ausprobieren: `python3 -m http.server -d src 8000` im Ordner des Projekts, dann `http://localhost:8000/` im
  Browser. Eine Seite direkt aus dem Ordner (`file://`) lädt keine Module.

## Beispiel

```javascript
// oberflaeche/spiel.js: verbindet Regeln und Ansicht
import { anfang, setzeStein } from "../logik/regeln.js";
import { verdrahte, zeichne, zeigeStand } from "./ansicht.js";

export function starte(wurzel, anzeige, dok, zustand = anfang()) {
  zeichne(zustand, wurzel, dok);
  zeigeStand(zustand, anzeige);
  verdrahte(wurzel, (z, s) => {
    zustand = setzeStein(zustand, z, s);
    zeichne(zustand, wurzel, dok);
    zeigeStand(zustand, anzeige);
  });
  return zustand;
}
```

```javascript
// main.js: der Start, das einzige Modul, das beim Laden etwas tut
import { starte } from "./oberflaeche/spiel.js";

starte(document.getElementById("brett"), document.getElementById("stand"), document);
```

## Nicht so

- `starte(document.body, …)`, und `zeichne` ruft `wurzel.replaceChildren()`: Die ganze Seite ist weg, auch das
  Formular (Kit-BL-722).
- `document.getElementById(...)` oben in `regeln.js` oder `spiel.js`: Ein Test über `rufe` lädt das Modul ohne DOM
  und scheitert schon beim Laden.
- `import { anfang } from "./regeln";` ohne `.js`: Browser und Node finden die Datei nicht.
- `import { anfang } from "./regeln.js";` in `oberflaeche/spiel.js`: Die Datei liegt in `logik/`, der Pfad geht
  über `../logik/regeln.js`.
- Ein neues Modul direkt in `src/` (außer `main.js`): Der Plan lehnt es ab; es gehört nach `logik/` oder
  `oberflaeche/` (Kit-BL-587).
- `require(...)`, `module.exports`, ein `<script>` ohne `type="module"`, Code im `<script>` der Seite.
- `window.onload = ...` in `main.js`: Ein Modul läuft ohnehin erst, wenn die Seite gelesen ist.
