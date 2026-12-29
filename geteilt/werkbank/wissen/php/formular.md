# Formular und POST

## Regel

- Ein Formular schickt POST an seine eigene Seite: `<form method="post" action="/neu.php">`. Jedes Feld hat ein
  `name` und steht in einem `<label>`; der Knopf ist `<button type="submit">`.
- Die Seite behandelt das Formular oben, vor dem HTML: `if ($_SERVER['REQUEST_METHOD'] === 'POST')`. Sie liest jedes
  Feld mit `eingabe_text($_POST, 'betrag')` (fehlt es, ist es `''`) und prüft alle zusammen mit einer Funktion aus
  `logik/`, die je Feld eine Meldung liefert (`buchung_fehler`, Karte `fehler`), auch die Länge mit `mb_strlen` gegen
  das, was die Spalte fasst.
- Ohne so eine Funktion: `$text = is_string($_POST['text'] ?? null) ? trim($_POST['text']) : '';`, in der Adresse
  ebenso aus `$_GET`. Nur `$_POST['text'] ?? ''` stürzt ab, wenn jemand `text[]=x` schickt: Das ist eine Liste.
- Stimmt alles: die Verbindung holen (Karte `seite`), speichern, dann weiterleiten (Post/Redirect/Get) mit
  `header('Location: /index.php', true, 303);` und gleich danach `exit;`. Soll dort eine Meldung stehen
  (`/index.php?meldung=` mit `rawurlencode('Gelöscht.')`), liest und zeigt `/index.php` sie aus `$_GET`.
- Stimmt etwas nicht: nichts speichern, `http_response_code(422);` und dieselbe Seite noch einmal, die Meldungen
  über dem Formular, die eingegebenen Werte in den Feldern: `value="<?= htmlspecialchars($eingabe['betrag']) ?>"`.
- Beim ersten Aufruf (GET) zeigt die Seite das Formular mit Vorgaben, etwa dem Datum von heute (`heute()`, Karte
  `fallen`).
- Ein Test schickt das Formular mit `seite("/neu.php", post={…}, db=db)` in `with datenbank() as db:` (Karte `tests`).

## Beispiel

`src/neu.php`: eine neue Buchung
```php
<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/buchungen.php';
require_once __DIR__ . '/logik/datum.php';
require_once __DIR__ . '/logik/eingabe.php';
require_once __DIR__ . '/logik/geld.php';

$eingabe = ['datum' => heute(), 'betrag' => '', 'text' => ''];
$fehler = [];
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $eingabe = [
        'datum' => eingabe_text($_POST, 'datum'),
        'betrag' => eingabe_text($_POST, 'betrag'),
        'text' => eingabe_text($_POST, 'text'),
    ];
    $fehler = buchung_fehler($eingabe);
    if ($fehler === []) {
        try {
            $db = verbindung();
        } catch (PDOException) {
            http_response_code(503);
            exit('Die Datenbank ist nicht erreichbar.');
        }
        buchung_anlegen($db, $eingabe['datum'], betrag_aus_text($eingabe['betrag']), $eingabe['text']);
        header('Location: /index.php', true, 303);
        exit;
    }
    http_response_code(422);
}
?>
<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Neue Buchung</title>
  <link rel="stylesheet" href="/stil/style.css">
</head>
<body>
  <main>
    <h1>Neue Buchung</h1>
    <?php if ($fehler !== []): ?>
      <ul class="fehler">
        <?php foreach ($fehler as $meldung): ?>
          <li><?= htmlspecialchars($meldung) ?></li>
        <?php endforeach; ?>
      </ul>
    <?php endif; ?>
    <form method="post" action="/neu.php">
      <label>Datum <input type="date" name="datum" value="<?= htmlspecialchars($eingabe['datum']) ?>"></label>
      <label>Betrag <input name="betrag" value="<?= htmlspecialchars($eingabe['betrag']) ?>"></label>
      <label>Text <input name="text" value="<?= htmlspecialchars($eingabe['text']) ?>"></label>
      <button type="submit">Speichern</button>
    </form>
    <p><a href="/index.php">Zur Liste</a></p>
  </main>
</body>
</html>
```

## Nicht so

- `buchung_anlegen($db, $_POST['datum'], …)` ohne Prüfung: Fehlt ein Feld, warnt PHP („Undefined array key“), und
  ein falscher Wert landet in der Datenbank oder endet als PDOException.
- `header('Location: /index.php');` ohne `303` und ohne `exit`: PHP schickt 302, und der Rest der Seite läuft weiter.
- Nach dem Speichern gleich die Liste zeigen statt weiterzuleiten: Lädt der Mensch die Seite neu, schickt der Browser
  das Formular noch einmal, und die Buchung steht doppelt da.
- `<form method="get">` oder ein Verweis für etwas, das speichert oder löscht (`/index.php?weg=3`): Jedes Neuladen und
  jeder geteilte Link tut es wieder. Der Knopf „Löschen“ ist ein eigenes `<form method="post">`.
- Bei einem Fehler ein leeres Formular: Der Mensch tippt alles noch einmal.
