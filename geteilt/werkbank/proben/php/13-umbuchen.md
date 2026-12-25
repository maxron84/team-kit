# Eine Umbuchung in einer Transaktion
Ziel: src/daten/konten.php
Befehl: php -l src/daten/konten.php && php tests/konten_test.php
Datenbank: mariadb

## Auftrag

Lege `src/daten/konten.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Datenbank ist MariaDB über PDO (InnoDB, mit Transaktionen); die Tabelle `konto` (`id`, `name`, `stand_cent` INT) legt `schema_anlegen` aus `src/daten/schema.php` (unten) an. Werte gehen nur über `?`-Platzhalter mit `prepare` und `execute` in das SQL.

- `umbuchen(PDO $db, int $von, int $nach, int $cent): void` bucht `$cent` vom Konto `$von` auf das Konto `$nach`, beides in einer Transaktion: Entweder ändern sich beide Stände oder keiner.
  - `$cent` kleiner oder gleich 0 wirft eine `InvalidArgumentException` mit der Meldung `Betrag muss positiv sein: {cent}`; `$von` gleich `$nach` eine `InvalidArgumentException` mit `Gleiches Konto: {von}`.
  - Gibt es eines der Konten nicht, wirft sie eine `DomainException` mit `Kein Konto: {id}` (zuerst `$von` prüfen).
  - Ist der Stand von `$von` kleiner als `$cent`, wirft sie eine `DomainException` mit `Zu wenig auf Konto {von}: {stand} Cent, verlangt {cent} Cent`.
  - Wirft etwas innerhalb der Transaktion, macht sie einen Rollback (`rollBack`) und wirft weiter; danach ist keine Transaktion mehr offen.
- `stand(PDO $db, int $id): int` liefert den Stand eines Kontos; gibt es das Konto nicht, wirft sie eine `DomainException` mit `Kein Konto: {id}`.

## Datei src/daten/schema.php

```php
<?php
declare(strict_types=1);

// Legt die Tabellen an, wenn es sie noch nicht gibt.
function schema_anlegen(PDO $db): void
{
    $db->exec('CREATE TABLE IF NOT EXISTS konto (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        stand_cent INT NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci');
}
```

## Prüfung tests/konten_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/daten/schema.php';
require __DIR__ . '/../src/daten/konten.php';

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
$db->exec("INSERT INTO konto (id, name, stand_cent) VALUES (1, 'Giro', 10000), (2, 'Sparen', 500)");

umbuchen($db, 1, 2, 2500);
pruefe(stand($db, 1) === 7500 && stand($db, 2) === 3000, 'nach der Umbuchung: ' . stand($db, 1) . ', ' . stand($db, 2));
wirft(fn () => umbuchen($db, 2, 1, 3001), DomainException::class, 'zu wenig',
    'Zu wenig auf Konto 2: 3000 Cent, verlangt 3001 Cent');
wirft(fn () => umbuchen($db, 1, 9, 100), DomainException::class, 'kein Ziel', 'Kein Konto: 9');
wirft(fn () => umbuchen($db, 8, 9, 100), DomainException::class, 'keine Quelle', 'Kein Konto: 8');
wirft(fn () => umbuchen($db, 1, 2, 0), InvalidArgumentException::class, 'null', 'Betrag muss positiv sein: 0');
wirft(fn () => umbuchen($db, 1, 1, 5), InvalidArgumentException::class, 'gleich', 'Gleiches Konto: 1');
wirft(fn () => stand($db, 7), DomainException::class, 'Stand ohne Konto', 'Kein Konto: 7');
pruefe(stand($db, 1) === 7500 && stand($db, 2) === 3000, 'nach den Fehlern unverändert');
pruefe(!$db->inTransaction(), 'keine Transaktion bleibt offen');

exit($fehler === 0 ? 0 : 1);
```
