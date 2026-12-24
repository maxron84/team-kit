# Rechnen mit einer Liste
Ziel: src/rechnen.php
Befehl: php -l src/rechnen.php && php tests/rechnen_test.php

## Auftrag

Lege `src/rechnen.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt zwei Funktionen:

- `mittelwert(array $zahlen): float` liefert den Mittelwert der Einträge als float.
- `spanne(array $zahlen): array` liefert `['min' => <kleinster Wert>, 'max' => <größter Wert>]`, jeden Wert in seiner Art: Ein int bleibt int, ein float bleibt float.

Jeder Eintrag ist int oder float. Ein leeres Array oder ein anderer Eintrag (auch ein Text wie `"3"`, `true` oder `null`) wirft in beiden Funktionen eine `InvalidArgumentException`.

## Prüfung tests/rechnen_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/rechnen.php';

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

pruefe(mittelwert([1, 2, 3]) === 2.0, 'mittelwert([1, 2, 3]) ist 2.0');
pruefe(mittelwert([1.5, 2.5]) === 2.0, 'mittelwert([1.5, 2.5]) ist 2.0');
pruefe(mittelwert([7]) === 7.0, 'mittelwert([7]) ist 7.0 (float)');
pruefe(spanne([3, 1, 2]) === ['min' => 1, 'max' => 3], 'spanne([3, 1, 2])');
pruefe(spanne([2.5, -1]) === ['min' => -1, 'max' => 2.5], 'spanne([2.5, -1]) behält die Art');
foreach ([[], [1, '3'], [true], [null], [1, [2]]] as $i => $falsch) {
    wirft(fn() => mittelwert($falsch), InvalidArgumentException::class, "mittelwert, Fall $i");
    wirft(fn() => spanne($falsch), InvalidArgumentException::class, "spanne, Fall $i");
}

exit($fehler === 0 ? 0 : 1);
```
