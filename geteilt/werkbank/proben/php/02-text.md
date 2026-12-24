# Texte: Slug und Kürzen
Ziel: src/text.php
Befehl: php -l src/text.php && php tests/text_test.php

## Auftrag

Lege `src/text.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt zwei Funktionen:

- `slug(string $text): string` macht aus einem Titel einen Teil einer Adresse: erst `ä`, `ö`, `ü`, `Ä`, `Ö`, `Ü` zu `ae`, `oe`, `ue` und `ß` zu `ss`, dann alles klein; jede Folge von Zeichen außer `a` bis `z` und `0` bis `9` wird ein einziges `-`; vorn und hinten steht kein `-`. Bleibt nichts, ist es `""`.
- `kuerze(string $text, int $laenge): string` lässt einen Text mit höchstens `$laenge` Zeichen, wie er ist; einen längeren schneidet sie auf `$laenge - 1` Zeichen und hängt `…` an (ein Zeichen). Zeichen heißt Zeichen in UTF-8, nicht Byte: `"Grö"` hat drei. Ist `$laenge` kleiner als 1, wirft sie eine `InvalidArgumentException`.

## Prüfung tests/text_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/text.php';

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

pruefe(slug('Grüße aus Köln!') === 'gruesse-aus-koeln', 'slug mit Umlauten: ' . slug('Grüße aus Köln!'));
pruefe(slug('  Über  Maß & Ziel  ') === 'ueber-mass-ziel', 'slug mit Leerzeichen und &: ' . slug('  Über  Maß & Ziel  '));
pruefe(slug('Version 2.0') === 'version-2-0', 'slug mit Punkt');
pruefe(slug('---') === '', 'slug ohne Buchstaben');
pruefe(kuerze('Hallo Welt', 20) === 'Hallo Welt', 'kurz genug');
pruefe(kuerze('abc', 3) === 'abc', 'genau so lang');
pruefe(kuerze('Grüße', 5) === 'Grüße', 'fünf Zeichen in sieben Byte bleiben: ' . kuerze('Grüße', 5));
pruefe(kuerze('Hallo Welt', 6) === 'Hallo…', 'gekürzt: ' . kuerze('Hallo Welt', 6));
pruefe(kuerze('Größenwahn', 4) === 'Grö…', 'Zeichen, nicht Byte: ' . kuerze('Größenwahn', 4));
pruefe(kuerze('Äpfel', 1) === '…', 'Länge 1');
wirft(fn() => kuerze('x', 0), InvalidArgumentException::class, 'Länge 0');

exit($fehler === 0 ? 0 : 1);
```
