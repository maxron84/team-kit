# Die Seite

## Regel

- `src/index.html` ist die eine Seite: `<!doctype html>`, `<html lang="de">`, `<meta charset="utf-8">`, ein
  `<meta name="viewport" …>`, ein `<title>` und der Stil mit `<link rel="stylesheet" href="stil/style.css">`.
- Im `<body>` steht nur das Gerüst: eine Überschrift, die Elemente mit den ids, die der Code sucht (`brett`,
  `stand`), Knöpfe als `<button type="button">`. Den Inhalt, etwa die Zellen, baut der Code in einem eigenen, leeren
  Element (`<div id="brett"></div>`), und was er baut, steht nicht noch einmal in der Seite.
- Ein Feld steht mit seinem `<label for="…">` und seinem Knopf in einem `<form id="…">`, und dieser Knopf ist
  `<button type="submit">`: Sonst tut die Eingabetaste nichts. Der Code hört auf `submit` (Karte `dom`).
- Am Ende des `<body>` lädt die Seite ihr Modul: `<script type="module" src="main.js"></script>`. Kein anderes
  Skript, kein Code in der Seite, kein `onclick=`.
- Pfade gelten ab der Seite (`stil/style.css`, `main.js`), nie absolut (`/src/…`) und nie mit `file://`.
- Jede id gibt es einmal; Seite, Code und Tests nennen dieselben ids.
- Ausprobiert wird über einen kleinen Server, nicht per Doppelklick: `python3 -m http.server -d src 8000` im Ordner
  des Projekts, dann `http://localhost:8000/` im Browser; Strg+C beendet den Server.
- Ein Test lädt die Seite mit `im_seite` (body, Module, Klicks) oder liest sie als Text und prüft, was die Aufgabe
  zusagt: ids, Titel, das Modul.

## Beispiel

```html
<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Brettspiel</title>
  <link rel="stylesheet" href="stil/style.css">
</head>
<body>
  <main>
    <h1>Brettspiel</h1>
    <p id="stand" aria-live="polite"></p>
    <div id="brett" class="brett"></div>
  </main>
  <script type="module" src="main.js"></script>
</body>
</html>
```

## Nicht so

- `<script src="main.js"></script>` ohne `type="module"`: `import` scheitert im Browser.
- `<div onclick="setze(3, 4)">`: Die Funktion liegt in einem Modul und ist dort nicht sichtbar.
- Die Zellen von Hand in die Seite schreiben: 64 Zeilen, die der Code ohnehin neu baut.
- Die Seite mit Doppelklick öffnen: Der Browser lädt die Module von `file://` nicht, und die Seite bleibt leer.
