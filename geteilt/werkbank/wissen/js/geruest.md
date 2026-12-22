# Gerüst: Module und Start

## Regel

- Der Code ist ES-Module unter `src/`, eine Datei je Aufgabe: `regeln.js` (Zustand und Regeln, ohne DOM),
  `ansicht.js` (zeichnen und Klicks), `spiel.js` (verbindet beides), `main.js` (der Start). Die Seite
  `index.html` und ihr Stil liegen daneben.
- Ein Modul trägt nur Deklarationen: `import`, `export function`, `export const`. Was ein Test oder ein anderes
  Modul ruft, ist exportiert. Ein Modul lädt ein anderes mit Pfad und Endung: `import { anfang } from "./regeln.js";`.
- Nur `main.js` tut beim Laden etwas: Es holt die Elemente der Seite und ruft `starte`. Die Seite lädt nur dieses
  Modul: `<script type="module" src="main.js"></script>`. Kein Test ruft `main.js` direkt; die ganze Seite prüft
  ein Test mit `im_seite`, `starte` mit `im_dom`.
- Code am DOM bekommt die Elemente und das Dokument als Argumente (`wurzel`, `dok`), nie aus `document` oben in
  einem Modul: So ruft ein Test ihn mit den Platzhaltern der Brücke.
- `package.json` trägt `"type": "module"` (das Kit legt sie an). Kein npm, keine Pakete, kein Bundler: Was der
  Browser kann, reicht.
- Ausprobieren: `python3 -m http.server -d src 8000` im Ordner des Projekts, dann `http://localhost:8000/` im
  Browser. Eine Seite direkt aus dem Ordner (`file://`) lädt keine Module.

## Beispiel

```javascript
// spiel.js: verbindet Regeln und Ansicht
import { anfang, setzeStein } from "./regeln.js";
import { verdrahte, zeichne, zeigeStand } from "./ansicht.js";

export function starte(wurzel, anzeige, dok) {
  let zustand = anfang();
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
import { starte } from "./spiel.js";

starte(document.getElementById("brett"), document.getElementById("stand"), document);
```

## Nicht so

- `document.getElementById(...)` oben in `regeln.js` oder `spiel.js`: Ein Test über `rufe` lädt das Modul ohne DOM
  und scheitert schon beim Laden.
- `import { anfang } from "./regeln";` ohne `.js`: Browser und Node finden die Datei nicht.
- `require(...)`, `module.exports`, ein `<script>` ohne `type="module"`, Code im `<script>` der Seite.
- `window.onload = ...` in `main.js`: Ein Modul läuft ohnehin erst, wenn die Seite gelesen ist.
