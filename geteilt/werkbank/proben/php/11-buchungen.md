# Buchungen in MariaDB schreiben und lesen
Ziel: src/daten/buchungen.php
Befehl: php -l src/daten/buchungen.php && php tests/buchungen_test.php
Datenbank: mariadb

## Auftrag

Lege `src/daten/buchungen.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Datenbank ist MariaDB über PDO; die Tabelle `buchung` legt `schema_anlegen` aus `src/daten/schema.php` (unten) an, die Datei lädt sie nicht selbst. Jede Funktion nimmt die Verbindung `PDO $db` als erstes Argument (mit `PDO::ERRMODE_EXCEPTION` und `PDO::FETCH_ASSOC`); Werte gehen nur über `?`-Platzhalter mit `prepare` und `execute` in das SQL. Beträge sind Cent als `int`.

- `buchung_anlegen(PDO $db, string $datum, int $betrag_cent, string $text): int` legt eine Buchung an und liefert ihre `id` als `int`. `$datum` ist ein Tag im Kalender in der Form `YYYY-MM-DD` (etwa `2026-12-25`); sonst wirft sie eine `InvalidArgumentException` mit der Meldung `Kein Datum: {datum}` (auch für `2026-02-30`). Ein Text, der leer ist oder nur Leerzeichen trägt, wirft eine `InvalidArgumentException` mit der Meldung `Kein Text`; sonst speichert sie ihn ohne Leerzeichen am Rand.
- `buchungen(PDO $db): array` liefert alle Buchungen als Liste, je `['id' => int, 'datum' => string, 'betrag_cent' => int, 'text' => string]`, die neueste zuerst (nach `datum`, bei gleichem Tag die größere `id` zuerst).

## Datei src/daten/schema.php

```php
<?php
declare(strict_types=1);

// Legt die Tabellen an, wenn es sie noch nicht gibt.
function schema_anlegen(PDO $db): void
{
    $db->exec('CREATE TABLE IF NOT EXISTS buchung (
        id INT AUTO_INCREMENT PRIMARY KEY,
        datum DATE NOT NULL,
        betrag_cent INT NOT NULL,
        text VARCHAR(200) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci');
}
```

## Prüfung tests/buchungen_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/daten/schema.php';
require __DIR__ . '/../src/daten/buchungen.php';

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
        pruefe($text === '' || $e->getMessage() === $text, "$was: Meldung „" . $e->getMessage() . "“");
        return;
    }
    pruefe(false, "$was: keine Ausnahme, erwartet $klasse");
}

$db = new PDO(getenv('DB_DSN'), getenv('DB_BENUTZER') ?: 'root', getenv('DB_PASSWORT') ?: '', [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
]);
schema_anlegen($db);

$a = buchung_anlegen($db, '2026-12-24', -1234, '  Brötchen ');
$b = buchung_anlegen($db, '2026-12-25', 250000, 'Gehalt');
$c = buchung_anlegen($db, '2026-12-25', -499, "Kino 'Am Ring'; DROP TABLE buchung");
pruefe(is_int($a) && $a > 0 && $b > $a && $c > $b, "ids: $a, $b, $c");
pruefe(buchungen($db) === [
    ['id' => $c, 'datum' => '2026-12-25', 'betrag_cent' => -499, 'text' => "Kino 'Am Ring'; DROP TABLE buchung"],
    ['id' => $b, 'datum' => '2026-12-25', 'betrag_cent' => 250000, 'text' => 'Gehalt'],
    ['id' => $a, 'datum' => '2026-12-24', 'betrag_cent' => -1234, 'text' => 'Brötchen'],
], 'Liste: ' . json_encode(buchungen($db), JSON_UNESCAPED_UNICODE));
foreach (['25.12.2026', '2026-02-30', '2026-12-5', '', 'heute'] as $datum) {
    wirft(fn () => buchung_anlegen($db, $datum, 1, 'x'), InvalidArgumentException::class, "Datum '$datum'",
        "Kein Datum: $datum");
}
wirft(fn () => buchung_anlegen($db, '2026-12-25', 1, '   '), InvalidArgumentException::class, 'leerer Text', 'Kein Text');
pruefe(count(buchungen($db)) === 3, 'eine falsche Buchung speichert nichts');

exit($fehler === 0 ? 0 : 1);
```
