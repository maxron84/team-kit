# Ein Enum mit match
Ziel: src/farbe.php
Befehl: php -l src/farbe.php && php tests/farbe_test.php

## Auftrag

Lege `src/farbe.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt `enum Farbe: string` mit den Fällen `Schwarz = 'S'` und `Weiss = 'W'`, in dieser Folge, und drei Methoden:

- `gegner(): self` liefert die andere Farbe.
- `anzeige(): string` liefert `Schwarz` oder `Weiß`, mit `match`.
- `static ausZeichen(string $zeichen): self` liefert die Farbe zum Zeichen `S` oder `W`; jedes andere Zeichen wirft eine `InvalidArgumentException` mit der Meldung `Unbekannte Farbe: {zeichen}`.

## Prüfung tests/farbe_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/farbe.php';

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

pruefe(Farbe::from('S') === Farbe::Schwarz && Farbe::Weiss->value === 'W', 'Werte S und W');
pruefe(Farbe::cases() === [Farbe::Schwarz, Farbe::Weiss], 'zwei Fälle in ihrer Folge');
pruefe(Farbe::Schwarz->gegner() === Farbe::Weiss && Farbe::Weiss->gegner() === Farbe::Schwarz, 'gegner');
pruefe(Farbe::Schwarz->anzeige() === 'Schwarz' && Farbe::Weiss->anzeige() === 'Weiß', 'anzeige');
pruefe(Farbe::ausZeichen('W') === Farbe::Weiss, 'ausZeichen W');
wirft(fn() => Farbe::ausZeichen('X'), InvalidArgumentException::class, 'ausZeichen X', 'Unbekannte Farbe: X');
wirft(fn() => Farbe::ausZeichen('s'), InvalidArgumentException::class, 'ausZeichen s', 'Unbekannte Farbe: s');

exit($fehler === 0 ? 0 : 1);
```
