<?php
declare(strict_types=1);

// Einnahmen, Ausgaben und Saldo je Monat eines Jahres.
function monatssummen(PDO $db, int $jahr): array
{
    $abfrage = $db->prepare("SELECT DATE_FORMAT(datum, '%Y-%m') AS monat,
            SUM(CASE WHEN betrag_cent > 0 THEN betrag_cent ELSE 0 END) AS einnahmen,
            SUM(CASE WHEN betrag_cent < 0 THEN -betrag_cent ELSE 0 END) AS ausgaben,
            SUM(betrag_cent) AS saldo
        FROM buchung
        WHERE datum >= ? AND datum < ?
        GROUP BY monat
        ORDER BY monat");
    $abfrage->execute([sprintf('%04d-01-01', $jahr), sprintf('%04d-01-01', $jahr + 1)]);
    return array_map(static fn (array $z): array => [
        'monat' => (string) $z['monat'],
        'einnahmen_cent' => (int) $z['einnahmen'],
        'ausgaben_cent' => (int) $z['ausgaben'],
        'saldo_cent' => (int) $z['saldo'],
    ], $abfrage->fetchAll());
}
