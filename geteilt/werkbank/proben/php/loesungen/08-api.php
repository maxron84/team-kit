<?php
declare(strict_types=1);

require_once __DIR__ . '/daten.php';

// Die Antwort des Dienstes als Status und Inhalt; die Funktion gibt nichts aus.
function antwort(string $methode, array $query): array
{
    if ($methode !== 'GET') {
        return ['status' => 405, 'body' => ['fehler' => 'nur GET']];
    }
    if (!array_key_exists('id', $query)) {
        return ['status' => 200, 'body' => alle_spiele()];
    }
    $id = $query['id'];
    if (!is_string($id) || !ctype_digit($id)) {
        return ['status' => 400, 'body' => ['fehler' => 'id ist keine Zahl']];
    }
    foreach (alle_spiele() as $spiel) {
        if ($spiel['id'] === (int) $id) {
            return ['status' => 200, 'body' => $spiel];
        }
    }
    return ['status' => 404, 'body' => ['fehler' => 'nicht gefunden']];
}
