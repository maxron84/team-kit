# Einen Fehler beheben
Ziel: src/rangliste.php
Befehl: php -l src/rangliste.php && php tests/rangliste_test.php

## Auftrag

In `src/rangliste.php` (unten) steckt ein Fehler, den `tests/rangliste_test.php` (unten) zeigt: Nach einem Gleichstand bekommt der nächste Name den falschen Platz. Behebe den Fehler in `src/rangliste.php`. Die Schnittstelle bleibt: `rangliste(array $punkte): array` nimmt `[Name => Punkte]` und liefert je Name `['platz' => …, 'name' => …, 'punkte' => …]`, nach Punkten absteigend, bei gleichen Punkten nach Name aufsteigend. Gleiche Punkte teilen sich den Platz, und der nächste Platz zählt die Namen davor mit: 1, 1, 3, nicht 1, 1, 2.

## Datei src/rangliste.php

```php
<?php
declare(strict_types=1);

// Die Rangliste: nach Punkten absteigend, bei Gleichstand nach Name; Gleichstand teilt den Platz.
function rangliste(array $punkte): array
{
    $eintraege = [];
    foreach ($punkte as $name => $wert) {
        $eintraege[] = ['name' => (string) $name, 'punkte' => $wert];
    }
    usort($eintraege, fn($a, $b) => [$b['punkte'], $a['name']] <=> [$a['punkte'], $b['name']]);
    $liste = [];
    $platz = 0;
    $vorher = null;
    foreach ($eintraege as $eintrag) {
        if ($eintrag['punkte'] !== $vorher) {
            $platz++;
            $vorher = $eintrag['punkte'];
        }
        $liste[] = ['platz' => $platz, 'name' => $eintrag['name'], 'punkte' => $eintrag['punkte']];
    }
    return $liste;
}
```

## Datei tests/rangliste_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/rangliste.php';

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

$liste = rangliste(['Cy' => 7, 'Ada' => 9, 'Bo' => 9, 'Di' => 3]);
pruefe(array_column($liste, 'name') === ['Ada', 'Bo', 'Cy', 'Di'], 'Folge: ' . json_encode($liste));
pruefe(array_column($liste, 'platz') === [1, 1, 3, 4], 'Plätze: ' . json_encode(array_column($liste, 'platz')));
pruefe($liste[2] === ['platz' => 3, 'name' => 'Cy', 'punkte' => 7], 'Eintrag Cy');
pruefe(rangliste([]) === [], 'leer');
pruefe(array_column(rangliste(['A' => 5, 'B' => 5, 'C' => 5]), 'platz') === [1, 1, 1], 'alle gleich');

exit($fehler === 0 ? 0 : 1);
```
