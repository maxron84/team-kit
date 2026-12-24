<?php
declare(strict_types=1);

const FARBEN = ['gruen', 'blau', 'grau'];

// Die Einstellungen aus einem JSON-Objekt, geprüft; die Meldung nennt das Feld.
function lies_einstellungen(string $json): array
{
    try {
        $daten = json_decode($json, true, 16, JSON_THROW_ON_ERROR);
    } catch (JsonException $e) {
        throw new InvalidArgumentException('Kein gültiges JSON: ' . $e->getMessage());
    }
    if (!is_array($daten) || array_is_list($daten) && $daten !== []) {
        throw new InvalidArgumentException('Erwartet ein Objekt.');
    }
    $name = $daten['name'] ?? null;
    if (!is_string($name) || trim($name) === '') {
        throw new InvalidArgumentException('Feld name: ein Text, nicht leer.');
    }
    $groesse = $daten['groesse'] ?? null;
    if (!is_int($groesse) || $groesse < 4 || $groesse > 16 || $groesse % 2 !== 0) {
        throw new InvalidArgumentException('Feld groesse: eine gerade ganze Zahl von 4 bis 16.');
    }
    $farbe = $daten['farbe'] ?? 'gruen';
    if (!in_array($farbe, FARBEN, true)) {
        throw new InvalidArgumentException('Feld farbe: gruen, blau oder grau.');
    }
    return ['name' => trim($name), 'groesse' => $groesse, 'farbe' => $farbe];
}

// Die Einstellungen als eingerücktes JSON, Umlaute als Zeichen.
function als_json(array $einstellungen): string
{
    $felder = [
        'name' => $einstellungen['name'],
        'groesse' => $einstellungen['groesse'],
        'farbe' => $einstellungen['farbe'],
    ];
    return json_encode($felder, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
}
