<?php
// Die Brücke von pytest zu PHP, die Seite in PHP (vom T.E.A.M.-Kit, Kit-BL-582). Nicht von Hand ändern: Ein Update
// des Kits legt sie neu ab. tests/phpbruecke.py ruft sie mit einem Auftrag als JSON auf stdin; sie lädt die Datei,
// ruft die Funktion und schreibt das Ergebnis als JSON auf stdout. Jede Warnung und jeder Hinweis von PHP gilt als
// Fehler (ErrorException), wie eine Ausnahme.
declare(strict_types=1);

error_reporting(E_ALL);
ini_set('display_errors', 'stderr');
set_error_handler(static function (int $nummer, string $text, string $datei, int $zeile): bool {
    throw new ErrorException($text, 0, $nummer, $datei, $zeile);
});

const FORM = JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRESERVE_ZERO_FRACTION | JSON_THROW_ON_ERROR;

// Die Verbindung zur Datenbank des Tests (DB_DSN, DB_BENUTZER, DB_PASSWORT aus der Umgebung). Ohne db= setzt
// phpbruecke.py DB_DSN auf keine Datenbank (OHNE_DB, Kit-BL-611); das zählt hier wie kein DB_DSN.
function bruecke_verbindung(): PDO
{
    $dsn = getenv('DB_DSN');
    if ($dsn === false || $dsn === '' || str_contains($dsn, 'phpbruecke-ohne-db')) {
        throw new RuntimeException('Die Brücke hat keine Datenbank: with datenbank() as db, dann rufe(..., db=db)');
    }
    return new PDO($dsn, getenv('DB_BENUTZER') ?: 'root', getenv('DB_PASSWORT') ?: '', [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
}

// Ein Argument aus JSON: {"$db": true} wird die Verbindung, {"$zahl": "NaN"} eine Zahl, die JSON nicht kennt
function bruecke_aus_json(mixed $wert): mixed
{
    if (!is_array($wert)) {
        return $wert;
    }
    if (count($wert) === 1 && array_key_exists('$db', $wert)) {
        return bruecke_verbindung();
    }
    if (count($wert) === 1 && array_key_exists('$zahl', $wert)) {
        return ['NaN' => NAN, 'INF' => INF, '-INF' => -INF][$wert['$zahl']];
    }
    return array_map('bruecke_aus_json', $wert);
}

// Ein Ergebnis nach JSON: NaN und INF in eigener Form, ein Objekt mit seinen öffentlichen Feldern
function bruecke_nach_json(mixed $wert): mixed
{
    if (is_float($wert) && (is_nan($wert) || is_infinite($wert))) {
        return ['$zahl' => is_nan($wert) ? 'NaN' : ($wert > 0 ? 'INF' : '-INF')];
    }
    if ($wert instanceof UnitEnum) {
        return $wert instanceof BackedEnum ? $wert->value : $wert->name;
    }
    if ($wert instanceof DateTimeInterface) {
        return $wert->format(DATE_ATOM);
    }
    if ($wert instanceof JsonSerializable) {
        return bruecke_nach_json($wert->jsonSerialize());
    }
    if (is_object($wert)) {
        return array_map('bruecke_nach_json', get_object_vars($wert));
    }
    if (is_array($wert)) {
        return array_map('bruecke_nach_json', $wert);
    }
    if (is_resource($wert)) {
        return '<resource>';
    }
    return $wert;
}

$auftrag = json_decode((string) stream_get_contents(STDIN), true, 512, JSON_THROW_ON_ERROR);
$ausgabe = '';
try {
    if (isset($auftrag['abfrage'])) {
        $abfrage = bruecke_verbindung()->prepare($auftrag['abfrage']);
        $abfrage->execute(bruecke_aus_json($auftrag['werte'] ?? []));
        $wert = $abfrage->columnCount() > 0 ? $abfrage->fetchAll(PDO::FETCH_ASSOC) : [];
    } else {
        $argumente = bruecke_aus_json($auftrag['argumente'] ?? []);
        ob_start();
        try {
            require_once $auftrag['datei'];
            if (!function_exists($auftrag['funktion'])) {
                throw new BadFunctionCallException('Die Funktion ' . $auftrag['funktion'] . ' gibt es in '
                    . $auftrag['anzeige'] . ' nicht');
            }
            $wert = ($auftrag['funktion'])(...$argumente);
        } finally {
            $ausgabe = (string) ob_get_clean();
        }
    }
    echo json_encode(['ok' => true, 'wert' => bruecke_nach_json($wert), 'ausgabe' => $ausgabe], FORM), "\n";
} catch (Throwable $fehler) {
    echo json_encode(['ok' => false, 'klasse' => get_class($fehler), 'meldung' => $fehler->getMessage(),
        'datei' => $fehler->getFile(), 'zeile' => $fehler->getLine(), 'ausgabe' => $ausgabe], FORM), "\n";
}
