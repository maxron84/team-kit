# Ein JSON-Dienst als Funktion
Ziel: src/api.php
Befehl: php -l src/api.php && php tests/api_test.php

## Auftrag

Lege `src/api.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Sie lädt `src/daten.php` (unten) mit `require_once __DIR__ . '/daten.php';` und trägt `antwort(string $methode, array $query): array`. Die Seite `public/api.php` ruft sie später mit `$_SERVER['REQUEST_METHOD']` und `$_GET` und schickt `body` als JSON mit dem Status `status`; die Funktion selbst schickt nichts und gibt nichts aus. Sie liefert `['status' => <int>, 'body' => <array>]`:

- Methode nicht `GET`: Status 405, `['fehler' => 'nur GET']`.
- Ohne `id` in `$query`: Status 200, die ganze Liste aus `alle_spiele()`.
- Mit `id`: Besteht sie nur aus Ziffern, das Spiel mit dieser `id` (Status 200) oder Status 404 mit `['fehler' => 'nicht gefunden']`; sonst Status 400 mit `['fehler' => 'id ist keine Zahl']`.

## Datei src/daten.php

```php
<?php
declare(strict_types=1);

// Die Spiele des Dienstes.
function alle_spiele(): array
{
    return [
        ['id' => 1, 'name' => 'Dame', 'spieler' => 2],
        ['id' => 2, 'name' => 'Mühle', 'spieler' => 2],
        ['id' => 7, 'name' => 'Halma', 'spieler' => 6],
    ];
}
```

## Prüfung tests/api_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/api.php';

$fehler = 0;

function pruefe(bool $ok, string $was): void
{
    global $fehler;
    if (!$ok) {
        fwrite(STDERR, "FEHLER: $was\n");
        $fehler++;
    }
}

function wirft(callable $f, string $klasse, string $was, string $text = ''): void
{
    try {
        $f();
    } catch (Throwable $e) {
        pruefe($e instanceof $klasse, "$was: " . get_class($e) . " statt $klasse");
        pruefe($text === '' || str_contains($e->getMessage(), $text), "$was: Meldung „" . $e->getMessage() . "“");
        return;
    }
    pruefe(false, "$was: keine Ausnahme, erwartet $klasse");
}

ob_start();
$liste = antwort('GET', []);
$ausgabe = ob_get_clean();
pruefe($ausgabe === '', 'antwort gibt nichts aus');
pruefe($liste === ['status' => 200, 'body' => alle_spiele()], 'Liste: ' . json_encode($liste, JSON_UNESCAPED_UNICODE));
pruefe(antwort('GET', ['id' => '7']) === ['status' => 200, 'body' => ['id' => 7, 'name' => 'Halma', 'spieler' => 6]], 'id 7');
pruefe(antwort('GET', ['id' => '3']) === ['status' => 404, 'body' => ['fehler' => 'nicht gefunden']], 'id 3');
foreach (['x', '-1', '1.0', ' 2', '', ['1']] as $id) {
    pruefe(antwort('GET', ['id' => $id]) === ['status' => 400, 'body' => ['fehler' => 'id ist keine Zahl']],
        'id ' . json_encode($id) . ': ' . json_encode(antwort('GET', ['id' => $id])));
}
pruefe(antwort('POST', ['id' => '1']) === ['status' => 405, 'body' => ['fehler' => 'nur GET']], 'POST');
pruefe(antwort('get', []) === ['status' => 405, 'body' => ['fehler' => 'nur GET']], 'get klein ist nicht GET');

exit($fehler === 0 ? 0 : 1);
```
