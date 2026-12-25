<?php
declare(strict_types=1);

// Der Stand eines Kontos in Cent.
function stand(PDO $db, int $id): int
{
    $abfrage = $db->prepare('SELECT stand_cent FROM konto WHERE id = ?');
    $abfrage->execute([$id]);
    $wert = $abfrage->fetchColumn();
    if ($wert === false) {
        throw new DomainException("Kein Konto: $id");
    }
    return (int) $wert;
}

// Bucht einen Betrag von einem Konto auf ein anderes, beides oder nichts.
function umbuchen(PDO $db, int $von, int $nach, int $cent): void
{
    if ($cent <= 0) {
        throw new InvalidArgumentException("Betrag muss positiv sein: $cent");
    }
    if ($von === $nach) {
        throw new InvalidArgumentException("Gleiches Konto: $von");
    }
    $db->beginTransaction();
    try {
        $stand = stand($db, $von);
        stand($db, $nach);
        if ($stand < $cent) {
            throw new DomainException("Zu wenig auf Konto $von: $stand Cent, verlangt $cent Cent");
        }
        $abfrage = $db->prepare('UPDATE konto SET stand_cent = stand_cent + ? WHERE id = ?');
        $abfrage->execute([-$cent, $von]);
        $abfrage->execute([$cent, $nach]);
        $db->commit();
    } catch (Throwable $fehler) {
        $db->rollBack();
        throw $fehler;
    }
}
