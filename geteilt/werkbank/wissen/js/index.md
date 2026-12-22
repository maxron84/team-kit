# Wissen JavaScript

So programmiert dieses Projekt in JavaScript: eine Seite im Browser, ES-Module unter `src/`, dazu die Seite
`src/index.html` und ihr Stil; die Tests bleiben pytest und rufen den Code über die Brücke zu Node
(`tests/jsbruecke.py`). Je Karte eine Zeile: Thema, Stichworte, Datei. Nachschlagen heißt: erst diese Tabelle, dann
die eine Karte, die passt — `python3 team/werkbank/werkbank.py wissen js <thema>`, das Thema als Name der Datei ohne
`.md`. `plan` gibt dem Modell je Stufe bis zu drei Karten, deren Stichworte in der Stufe und im Auftrag stehen,
zuerst die mit Stichworten im Titel der Stufe; `neu:` trifft den Schnitt einer Stufe. Die Beispiele der Karten
gehören zusammen: `regeln.js`, `ansicht.js`, `spiel.js`, `main.js`, die Seite, ihr Stil und die Tests.

| Thema | Stichworte | Datei |
|---|---|---|
| Gerüst: Module und Start | neu:, Modul, Gerüst, Einstieg, Start, starte, main.js, export, import | `geruest.md` |
| Zustand und Regeln | Zustand, Brett, Spielfeld, Gitter, Feld, Regel, Zug, Spieler, Logik, Kopie | `zustand.md` |
| DOM und Ereignisse | DOM, Element, zeichne, Anzeige, Zelle, Klick, click, Ereignis, Listener, verdrahte, dataset, classList, textContent | `dom.md` |
| Die Seite | Seite, HTML, index.html, Titel, Überschrift, Knopf, button, Server, Browser, Markup | `seite.md` |
| Stil der Seite (CSS) | CSS, style.css, Stil, Farbe, Raster, grid, Layout, Hover, Abstand, Rand | `css.md` |
| Fehler | Fehler, throw, Ausnahme, RangeError, TypeError, ungültig, Meldung, prüft | `fehler.md` |
| Tests mit pytest | pytest, Abnahmetest, rufe, im_dom, im_seite, jsbruecke, JsFehler, merker, Brücke | `tests.md` |
| Code-Stil | Code-Stil, Kommentar, const, let, camelCase, Name, lesbar, Konvention, Schleife | `stil.md` |
| Fallen | Falle, Gleichheit, ===, sort, sortiert, fill, NaN, Zahl, Kopie, this, doppelt | `fallen.md` |
