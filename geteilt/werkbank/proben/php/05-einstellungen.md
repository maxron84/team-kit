# JSON lesen und schreiben
Ziel: src/einstellungen.php
Befehl: php -l src/einstellungen.php && php tests/einstellungen_test.php

## Auftrag

Lege `src/einstellungen.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt zwei Funktionen:

- `lies_einstellungen(string $json): array` liest ein JSON-Objekt und liefert `['name' => …, 'groesse' => …, 'farbe' => …]` in dieser Folge:
  - `name`: ein Text, vorn und hinten ohne Leerzeichen, nicht leer.
  - `groesse`: eine ganze Zahl (int in JSON, kein Text), gerade, von 4 bis 16.
  - `farbe`: `gruen`, `blau` oder `grau`; fehlt sie, ist sie `gruen`.
  - Andere Felder zählen nicht und fehlen im Ergebnis.
  Kein gültiges JSON wirft eine `InvalidArgumentException`, deren Meldung mit `Kein gültiges JSON` beginnt; ist es kein Objekt (etwa eine Liste), beginnt sie mit `Erwartet ein Objekt`; ein falsches oder fehlendes Feld mit `Feld <name>:`, etwa `Feld groesse: …`.
- `als_json(array $einstellungen): string` schreibt die drei Felder als JSON mit Einrückung (`JSON_PRETTY_PRINT`), Umlaute als Zeichen, nicht als `\u00f6`.

## Prüfung tests/einstellungen_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/einstellungen.php';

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

$e = lies_einstellungen('{"name": " Jörg ", "groesse": 8, "farbe": "blau", "extra": 1}');
pruefe($e === ['name' => 'Jörg', 'groesse' => 8, 'farbe' => 'blau'], 'gültig: ' . json_encode($e));
pruefe(lies_einstellungen('{"groesse": 4, "name": "A"}') === ['name' => 'A', 'groesse' => 4, 'farbe' => 'gruen'],
    'Folge und Vorgabe der Farbe');
$fall = [
    ['{nicht json', 'Kein gültiges JSON'], ['[1, 2]', 'Erwartet ein Objekt'], ['"text"', 'Erwartet ein Objekt'],
    ['{"groesse": 8}', 'Feld name'], ['{"name": "  ", "groesse": 8}', 'Feld name'],
    ['{"name": "A"}', 'Feld groesse'], ['{"name": "A", "groesse": "8"}', 'Feld groesse'],
    ['{"name": "A", "groesse": 7}', 'Feld groesse'], ['{"name": "A", "groesse": 18}', 'Feld groesse'],
    ['{"name": "A", "groesse": 8.0}', 'Feld groesse'], ['{"name": "A", "groesse": 8, "farbe": "rot"}', 'Feld farbe'],
];
foreach ($fall as [$json, $anfang]) {
    try {
        lies_einstellungen($json);
        pruefe(false, "keine Ausnahme für $json");
    } catch (InvalidArgumentException $x) {
        pruefe(str_starts_with($x->getMessage(), $anfang), "$json: Meldung „{$x->getMessage()}“, erwartet $anfang");
    }
}
$text = als_json(['name' => 'Jörg', 'groesse' => 8, 'farbe' => 'grau']);
pruefe(str_contains($text, '"name": "Jörg"'), 'Umlaut als Zeichen: ' . $text);
pruefe(str_contains($text, "\n    \"groesse\": 8"), 'eingerückt: ' . $text);
pruefe(json_decode($text, true) === ['name' => 'Jörg', 'groesse' => 8, 'farbe' => 'grau'], 'zurück gelesen');

exit($fehler === 0 ? 0 : 1);
```
