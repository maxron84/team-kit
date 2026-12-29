# Eine Seite

## Regel

- Eine Seite ist eine Datei direkt in `src/` (`index.php`) und ein Ganzes: oben PHP mit `<?php`, `declare` und
  `require_once`; dann holt sie die Daten: einmal `$db = verbindung();` (im `try` wie im Beispiel, damit sie ohne
  Datenbank sagt, was los ist), dazu die Funktionen aus `daten/` und `logik/`. Danach `?>` und das HTML.
- Im HTML steht nur noch Ausgabe: jeder Wert mit `<?= htmlspecialchars($wert) ?>`, auch Ergebnisse von Funktionen
  (ohne weitere Angaben: `ENT_QUOTES` und UTF-8 sind in PHP 8.4 Vorgabe).
  Schleifen und Bedingungen in der anderen Schreibweise: `<?php foreach ($liste as $b): ?>` …
  `<?php endforeach; ?>`, `<?php if (…): ?>` … `<?php else: ?>` … `<?php endif; ?>`. Kein SQL, keine Rechnung.
- Der Kopf: `<!doctype html>`, `<html lang="de">`, `<meta charset="utf-8">`, viewport, `<title>` und der Stil mit
  `<link rel="stylesheet" href="/stil/style.css">`. Pfade gelten ab der Wurzel des Servers: `/stil/style.css`,
  `<a href="/neu.php">`.
- Der Stil steht nur in `src/stil/style.css`, an Klassen wie `betrag` oder `fehler`; kein `style=` im HTML.
- Eine leere Liste sagt es in einem Satz, statt eine leere Tabelle zu zeigen.
- Zu jeder Seite führt von `index.php` aus ein Verweis, auch wenn die Liste leer ist, und von ihr einer zurück.

## Beispiel

`src/index.php`: die Liste mit Summe
```php
<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/buchungen.php';
require_once __DIR__ . '/logik/datum.php';
require_once __DIR__ . '/logik/geld.php';

try {
    $db = verbindung();
} catch (PDOException) {
    http_response_code(503);
    exit('Die Datenbank ist nicht erreichbar.');
}
$liste = buchungen($db);
$summe = summe_cent($db);
?>
<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Haushaltsbuch</title>
  <link rel="stylesheet" href="/stil/style.css">
</head>
<body>
  <main>
    <h1>Haushaltsbuch</h1>
    <p><a href="/neu.php">Neue Buchung</a></p>
    <?php if ($liste === []): ?>
      <p>Noch keine Buchungen.</p>
    <?php else: ?>
      <table>
        <tr><th>Datum</th><th>Text</th><th class="betrag">Betrag</th></tr>
        <?php foreach ($liste as $b): ?>
          <tr>
            <td><?= htmlspecialchars(datum_text($b['datum'])) ?></td>
            <td><?= htmlspecialchars($b['text']) ?></td>
            <td class="betrag"><?= htmlspecialchars(betrag_text($b['betrag_cent'])) ?></td>
          </tr>
        <?php endforeach; ?>
        <tr class="summe">
          <td colspan="2">Summe</td>
          <td class="betrag"><?= htmlspecialchars(betrag_text($summe)) ?></td>
        </tr>
      </table>
    <?php endif; ?>
  </main>
</body>
</html>
```

`src/stil/style.css`: der Stil aller Seiten
```css
body { font-family: system-ui, sans-serif; max-width: 40rem; margin: 0 auto; padding: 1rem; }
table { border-collapse: collapse; width: 100%; }
td, th { border-bottom: 1px solid #ccc; padding: 0.3rem; text-align: left; }
label { display: block; margin: 0.5rem 0; }
.betrag { text-align: right; }
.summe { font-weight: bold; }
.fehler { color: #b00020; }
```

## Nicht so

- `<?= $b['text'] ?>` ohne `htmlspecialchars`: Ein Text mit `<script>` läuft im Browser jedes Menschen, der die
  Liste ansieht.
- `echo '<td>' . $b['text'] . '</td>';` oben im PHP: HTML in Texten ist schwer zu lesen, und das Escapen fällt weg.
- `$db->query('SELECT …')` oder `new PDO(…)` in der Seite: Das gehört nach `daten/`; die Seite ruft `buchungen($db)`.
- `<?php foreach ($liste as $b) { ?>` … `<?php } ?>`: Die Klammern gehen im HTML unter; `foreach (…):` und
  `endforeach;` sagen, was endet.
