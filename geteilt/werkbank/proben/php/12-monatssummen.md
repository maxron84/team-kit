# Summen je Monat mit SQL
Ziel: src/daten/summen.php
Befehl: php -l src/daten/summen.php && php tests/summen_test.php
Datenbank: mariadb

## Auftrag

Lege `src/daten/summen.php` an, PHP 8.4 ohne Composer und ohne Pakete, mit `declare(strict_types=1);` oben, ohne Namensraum. Die Datenbank ist MariaDB über PDO; die Tabelle `buchung` (`id`, `datum` DATE, `betrag_cent` INT, `text`) gibt es schon (`src/daten/schema.php`, unten). Werte gehen nur über `?`-Platzhalter mit `prepare` und `execute` in das SQL.

- `monatssummen(PDO $db, int $jahr): array` liefert je Monat des Jahres `$jahr`, in dem es Buchungen gibt, aufsteigend nach Monat: `['monat' => 'YYYY-MM', 'einnahmen_cent' => int, 'ausgaben_cent' => int, 'saldo_cent' => int]`. Einnahmen sind die Summe der positiven Beträge, Ausgaben die Summe der negativen als positive Zahl, der Saldo die Summe aller Beträge. Jeder Wert ist ein `int` (MariaDB liefert eine Summe als Text: wandle sie um). Ein Jahr ohne Buchungen gibt eine leere Liste. Rechne in SQL (`GROUP BY`), nicht über alle Zeilen in PHP.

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

## Prüfung tests/summen_test.php

```php
<?php
declare(strict_types=1);

ini_set('display_errors', 'stderr');
error_reporting(E_ALL);
require __DIR__ . '/../src/daten/schema.php';
require __DIR__ . '/../src/daten/summen.php';

$fehler = 0;

function pruefe(bool $ok, string $was): void
{
    global $fehler;
    if (!$ok) {
        fwrite(STDERR, "FEHLER: $was\n");
        $fehler++;
    }
}

$db = new PDO(getenv('DB_DSN'), getenv('DB_BENUTZER') ?: 'root', getenv('DB_PASSWORT') ?: '', [
    PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
    PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
]);
schema_anlegen($db);
$neu = $db->prepare('INSERT INTO buchung (datum, betrag_cent, text) VALUES (?, ?, ?)');
foreach ([['2026-11-30', -2000, 'Strom'], ['2026-12-01', 250000, 'Gehalt'], ['2026-12-24', -1234, 'Brötchen'],
          ['2026-12-31', -99, 'Kaugummi'], ['2027-01-01', 5000, 'Geschenk'], ['2025-12-31', -1, 'alt']] as $b) {
    $neu->execute($b);
}
$summen = monatssummen($db, 2026);
pruefe($summen === [
    ['monat' => '2026-11', 'einnahmen_cent' => 0, 'ausgaben_cent' => 2000, 'saldo_cent' => -2000],
    ['monat' => '2026-12', 'einnahmen_cent' => 250000, 'ausgaben_cent' => 1333, 'saldo_cent' => 248667],
], 'Summen 2026: ' . json_encode($summen));
pruefe(monatssummen($db, 2024) === [], 'ein Jahr ohne Buchungen');
pruefe(monatssummen($db, 2027) === [['monat' => '2027-01', 'einnahmen_cent' => 5000, 'ausgaben_cent' => 0,
    'saldo_cent' => 5000]], 'Summen 2027: ' . json_encode(monatssummen($db, 2027)));

exit($fehler === 0 ? 0 : 1);
```
