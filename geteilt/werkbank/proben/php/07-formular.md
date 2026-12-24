# Ein Formular prüfen
Ziel: src/formular.php
Befehl: php -l src/formular.php && php tests/formular_test.php

## Auftrag

Lege `src/formular.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Erweiterung mbstring fehlt auf der Maschine: keine Funktionen `mb_…`. Die Datei trägt `pruefe_anmeldung(array $daten): array`. `$daten` ist, was ein Formular schickt, wie `$_POST`: Werte sind Texte, ein Feld kann fehlen oder ein Array sein. Sie liefert die Fehler als `[Feld => Meldung]`, in der Folge `name`, `email`, `alter`; ohne Fehler `[]`:

- `name`: fehlt, ist kein Text oder ist nach `trim` leer: `Bitte einen Namen angeben.`; mehr als 40 Zeichen nach `trim` (Zeichen in UTF-8, nicht Byte): `Der Name ist zu lang (höchstens 40 Zeichen).`
- `email`: fehlt, ist kein Text oder keine gültige Adresse nach `filter_var(…, FILTER_VALIDATE_EMAIL)`: `Bitte eine gültige E-Mail-Adresse angeben.`
- `alter`: darf fehlen oder `""` sein. Sonst nur Ziffern (kein Vorzeichen, kein Leerzeichen) mit einem Wert von 0 bis 130, sonst `Das Alter ist eine Zahl von 0 bis 130.`

## Prüfung tests/formular_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/formular.php';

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

$gut = ['name' => ' Ada ', 'email' => 'ada@example.org', 'alter' => '36'];
pruefe(pruefe_anmeldung($gut) === [], 'gültig: ' . json_encode(pruefe_anmeldung($gut), JSON_UNESCAPED_UNICODE));
pruefe(pruefe_anmeldung(['name' => 'Bo', 'email' => 'bo@example.org']) === [], 'ohne Alter');
pruefe(pruefe_anmeldung(['name' => 'Bo', 'email' => 'bo@example.org', 'alter' => '']) === [], 'Alter leer');
$alle = pruefe_anmeldung([]);
pruefe(array_keys($alle) === ['name', 'email'], 'leer: ' . json_encode($alle, JSON_UNESCAPED_UNICODE));
pruefe(($alle['name'] ?? '') === 'Bitte einen Namen angeben.', 'Meldung Name');
pruefe(($alle['email'] ?? '') === 'Bitte eine gültige E-Mail-Adresse angeben.', 'Meldung E-Mail');
$lang = pruefe_anmeldung(['name' => str_repeat('ä', 41), 'email' => 'x@example.org']);
pruefe($lang === ['name' => 'Der Name ist zu lang (höchstens 40 Zeichen).'], 'zu lang: ' . json_encode($lang, JSON_UNESCAPED_UNICODE));
pruefe(pruefe_anmeldung(['name' => str_repeat('ä', 40), 'email' => 'x@example.org']) === [], '40 Umlaute sind genug kurz');
foreach (['-1', '131', '3a', ' 5', '1.5', ['7']] as $alter) {
    $f = pruefe_anmeldung(['name' => 'Cy', 'email' => 'cy@example.org', 'alter' => $alter]);
    pruefe($f === ['alter' => 'Das Alter ist eine Zahl von 0 bis 130.'], 'Alter ' . json_encode($alter) . ': ' . json_encode($f, JSON_UNESCAPED_UNICODE));
}
$f = pruefe_anmeldung(['name' => ['x'], 'email' => 'keine-adresse', 'alter' => '0']);
pruefe(array_keys($f) === ['name', 'email'], 'Array als Name, falsche Adresse, Alter 0: ' . json_encode($f, JSON_UNESCAPED_UNICODE));

exit($fehler === 0 ? 0 : 1);
```
