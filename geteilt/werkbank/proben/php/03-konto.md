# Eine Klasse mit Zustand
Ziel: src/Konto.php
Befehl: php -l src/Konto.php && php tests/konto_test.php

## Auftrag

Lege `src/Konto.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt die Klasse `final class Konto`; Beträge sind Cent als int:

- `__construct(string $inhaber, int $stand = 0)`: Ein Inhaber, der leer ist oder nur Leerzeichen trägt, oder ein negativer Stand wirft eine `InvalidArgumentException`.
- `einzahlen(int $cent): void` erhöht den Stand; `$cent` kleiner oder gleich 0 wirft eine `InvalidArgumentException`.
- `abheben(int $cent): void` senkt den Stand; `$cent` kleiner oder gleich 0 wirft eine `InvalidArgumentException`. Ist `$cent` größer als der Stand, wirft sie eine `DomainException` mit der Meldung `Nicht genug Guthaben: {stand} Cent, verlangt {cent} Cent` und der Stand bleibt.
- `stand(): int` und `inhaber(): string` liefern Stand und Inhaber.
- `verlauf(): array` liefert je gelungener Buchung einen Text in ihrer Folge: `+500` für eine Einzahlung von 500, `-200` für eine Abhebung von 200. Eine Buchung, die wirft, steht nicht darin.

## Prüfung tests/konto_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/Konto.php';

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

$k = new Konto('Ada');
pruefe($k->inhaber() === 'Ada' && $k->stand() === 0, 'neues Konto');
$k->einzahlen(500);
$k->abheben(200);
pruefe($k->stand() === 300, 'Stand nach +500 und -200');
wirft(fn() => $k->abheben(301), DomainException::class, 'zu viel', 'Nicht genug Guthaben: 300 Cent, verlangt 301 Cent');
pruefe($k->stand() === 300, 'Stand bleibt nach einer abgelehnten Abhebung');
wirft(fn() => $k->einzahlen(0), InvalidArgumentException::class, 'einzahlen 0');
wirft(fn() => $k->abheben(-5), InvalidArgumentException::class, 'abheben -5');
pruefe($k->verlauf() === ['+500', '-200'], 'verlauf: ' . json_encode($k->verlauf()));
pruefe((new Konto('Bo', 50))->stand() === 50, 'Startstand');
wirft(fn() => new Konto('   '), InvalidArgumentException::class, 'leerer Inhaber');
wirft(fn() => new Konto('Cy', -1), InvalidArgumentException::class, 'negativer Stand');
pruefe((new ReflectionClass('Konto'))->isFinal(), 'die Klasse ist final');

exit($fehler === 0 ? 0 : 1);
```
