# Datenbank mit PDO und MariaDB

## Regel

- Die Datenbank ist MariaDB, angesprochen über PDO (Treiber pdo_mysql); nie mysqli, nie `mysql_*`. `verbindung()`
  (Karte `geruest`) öffnet sie mit dem DSN aus `einstellungen.ini` (mit `charset=utf8mb4`), `ERRMODE_EXCEPTION` und
  `FETCH_ASSOC`. Eine Seite ruft sie einmal und gibt `$db` jeder Funktion aus `src/daten/` als erstes Argument; dort
  liegt je Sache eine Datei.
- `schema_anlegen(PDO $db)` in `schema.php` legt jede Tabelle mit `CREATE TABLE IF NOT EXISTS` an:
  `id INT AUTO_INCREMENT PRIMARY KEY`, `NOT NULL`, `ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci`.
- Werte nur über `?` mit `prepare` und `execute([…])`, nie in den SQL-Text eingesetzt; `query()` nur für SQL ohne
  Werte. Namen von Tabellen und Spalten stehen fest im Code.
- Geld als `INT` in Cent (`betrag_cent`), nie FLOAT oder DECIMAL; ein Datum als `DATE`, im Code der Text
  `'JJJJ-MM-TT'`. MariaDB prüft streng: `'2026-02-30'` oder ein zu langer Text endet als PDOException.
- Was zurückkommt: INT als int, DATE als Text; `SUM()` als Text und ohne Zeile als NULL, darum
  `COALESCE(SUM(…), 0)` und `(int)`; `fetch()` ohne Zeile `false`, für `?array` also `fetch() ?: null`;
  `lastInsertId()` als Text, darum `(int)`.
- Zählt die Folge, steht `ORDER BY` im SQL, bei gleichem Datum mit `id` dazu; ohne ist die Folge zufällig.
- Mehrere Änderungen, die zusammengehören, in einer Transaktion: `beginTransaction()`, `commit()`, im `catch`
  `rollBack()` und die Ausnahme weiterwerfen.

## Beispiel

`src/daten/schema.php`: die Tabellen
```php
<?php
declare(strict_types=1);

// Legt die Tabellen an, die fehlen.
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

`src/daten/buchungen.php`: die Buchungen
```php
<?php
declare(strict_types=1);

// Legt eine Buchung an und gibt ihre Nummer zurück; datum als 'JJJJ-MM-TT'.
function buchung_anlegen(PDO $db, string $datum, int $betrag_cent, string $text): int
{
    $abfrage = $db->prepare('INSERT INTO buchung (datum, betrag_cent, text) VALUES (?, ?, ?)');
    $abfrage->execute([$datum, $betrag_cent, $text]);
    return (int) $db->lastInsertId();
}

// Legt mehrere Buchungen an (etwa einen Kassenzettel), alle oder keine; ihre Nummern.
function buchungen_anlegen(PDO $db, array $buchungen): array
{
    $db->beginTransaction();
    try {
        $nummern = [];
        foreach ($buchungen as $b) {
            $nummern[] = buchung_anlegen($db, $b['datum'], $b['betrag_cent'], $b['text']);
        }
        $db->commit();
        return $nummern;
    } catch (Throwable $fehler) {
        $db->rollBack();
        throw $fehler;
    }
}

// Alle Buchungen, die neueste zuerst; je Zeile id, datum, betrag_cent, text.
function buchungen(PDO $db): array
{
    return $db->query('SELECT id, datum, betrag_cent, text FROM buchung ORDER BY datum DESC, id DESC')->fetchAll();
}

// Die Summe aller Buchungen in Cent; 0 ohne Buchung.
function summe_cent(PDO $db): int
{
    return (int) $db->query('SELECT COALESCE(SUM(betrag_cent), 0) FROM buchung')->fetchColumn();
}
```

## Nicht so

- `"SELECT … WHERE id = $id"` oder `"VALUES ('$text')"`: Ein Text mit `'` bricht die Abfrage, und eine Eingabe kann
  SQL einschleusen.
- `betrag FLOAT` und `12.34` im Code: Cent gehen beim Rechnen verloren (Karte `fallen`).
- `return $abfrage->fetchColumn();` aus `SUM()` in einer Funktion mit `: int`: Es ist ein Text oder `null`, und
  `strict_types` macht daraus einen TypeError.
- `SELECT *`: Eine neue Spalte ändert, was zurückkommt; die Abfrage nennt ihre Spalten.
- `beginTransaction()` ohne `rollBack()` im `catch`: Die halbe Änderung bleibt in der offenen Transaktion, und das
  nächste `commit()` schreibt sie mit.
