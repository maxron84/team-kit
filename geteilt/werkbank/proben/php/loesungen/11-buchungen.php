<?php
declare(strict_types=1);

// Buchungen anlegen und lesen.
function buchung_anlegen(PDO $db, string $datum, int $betrag_cent, string $text): int
{
    $tag = DateTimeImmutable::createFromFormat('!Y-m-d', $datum);
    if ($tag === false || $tag->format('Y-m-d') !== $datum) {
        throw new InvalidArgumentException("Kein Datum: $datum");
    }
    $text = trim($text);
    if ($text === '') {
        throw new InvalidArgumentException('Kein Text');
    }
    $abfrage = $db->prepare('INSERT INTO buchung (datum, betrag_cent, text) VALUES (?, ?, ?)');
    $abfrage->execute([$datum, $betrag_cent, $text]);
    return (int) $db->lastInsertId();
}

function buchungen(PDO $db): array
{
    $zeilen = $db->query('SELECT id, datum, betrag_cent, text FROM buchung ORDER BY datum DESC, id DESC')->fetchAll();
    return array_map(static fn (array $z): array => [
        'id' => (int) $z['id'],
        'datum' => (string) $z['datum'],
        'betrag_cent' => (int) $z['betrag_cent'],
        'text' => (string) $z['text'],
    ], $zeilen);
}
