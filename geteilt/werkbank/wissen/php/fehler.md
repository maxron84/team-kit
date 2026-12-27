# Fehler und Ausnahmen

## Regel

- Eine Funktion prüft, was von außen kommt, und wirft: `InvalidArgumentException` für eine falsche Eingabe (kein
  Betrag, kein Datum), `DomainException` für eine verletzte Regel (eine Buchung über 0,00 €). Die Meldung ist
  deutsch und nennt den falschen Wert: `throw new InvalidArgumentException("Kein Betrag: $text");`.
- Welche Fälle Fehler sind, sagt die Schnittstelle; was sie nicht nennt, liefert einen Wert (`false`, `[]`, `0`).
- Gefangen wird nur, wo man etwas tun kann, und nur die erwartete Art: Die Prüfung der Eingaben macht aus
  `InvalidArgumentException | DomainException` eine Meldung je Feld, die das Formular zeigt (Karte `formular`);
  eine Transaktion nimmt ihre Änderung zurück und wirft weiter (Karte `datenbank`). Kein leeres `catch`.
- Was eine Seite nicht erwartet (PDOException, TypeError), fängt sie nicht: PHP bricht ab, antwortet mit 500 und
  schreibt den Fehler ins Terminal des Servers. Der Mensch sieht kein SQL und kein Passwort.
- Die eine Ausnahme ist die Verbindung: Läuft MariaDB nicht, stürzt die Seite nicht ab, sondern sagt es. Im `try`
  steht nur `$db = verbindung();`, keine Abfrage, im `catch (PDOException)` nur `http_response_code(503);` und
  `exit('Die Datenbank ist nicht erreichbar.');` (Beispiel in der Karte `seite`).
- Die Prüfung lehnt auch ab, was die Spalte nicht fasst: eine zu große Zahl, einen zu langen Text. Sonst stürzt die
  Seite beim Speichern ab.
- Eine Warnung ist ein Fehler: Die Brücke der Tests meldet jede Warnung und jeden Hinweis von PHP („Undefined array
  key“, „Undefined variable“) als PhpFehler. Der Code fragt vorher, mit `??`, `isset` oder `array_key_exists`.
- Ein Test prüft Art und Meldung: `pytest.raises(PhpFehler, match="InvalidArgumentException: Kein Betrag: zwölf")`.

## Beispiel

`src/logik/eingabe.php`: die Eingaben einer neuen Buchung prüfen
```php
<?php
declare(strict_types=1);

require_once __DIR__ . '/datum.php';
require_once __DIR__ . '/geld.php';

const TEXT_LAENGE = 200;
const BETRAG_GRENZE = 999999999; // Cent; INT fasst bis 2147483647

// Ein Feld des Formulars ohne Leerraum am Rand; '' wenn es fehlt oder kein Text ist.
function eingabe_text(array $post, string $feld): string
{
    $wert = $post[$feld] ?? '';
    return is_string($wert) ? trim($wert) : '';
}

// Der Betrag einer Buchung in Cent; InvalidArgumentException ohne Betrag, DomainException bei 0 oder über der Grenze.
function buchungsbetrag(string $text): int
{
    $cent = betrag_aus_text($text);
    if ($cent === 0 || abs($cent) > BETRAG_GRENZE) {
        throw new DomainException('Eine Buchung über ' . betrag_text($cent) . ' gibt es nicht');
    }
    return $cent;
}

// Die Fehler einer neuen Buchung je Feld (datum, betrag, text); leer, wenn alles stimmt.
function buchung_fehler(array $eingabe): array
{
    $fehler = [];
    if (!datum_gueltig($eingabe['datum'])) {
        $fehler['datum'] = "Kein Datum: {$eingabe['datum']}";
    }
    try {
        buchungsbetrag($eingabe['betrag']);
    } catch (InvalidArgumentException | DomainException $e) {
        $fehler['betrag'] = $e->getMessage();
    }
    $laenge = mb_strlen($eingabe['text']);
    if ($laenge < 1 || $laenge > TEXT_LAENGE) {
        $fehler['text'] = 'Der Text hat 1 bis ' . TEXT_LAENGE . " Zeichen, nicht $laenge";
    }
    return $fehler;
}
```

## Nicht so

- `throw new Exception('Fehler');`: Keine Art und kein Wert; weder Test noch Mensch sehen, was falsch war.
- `catch (Exception $e) {}` oder `catch (Throwable $e) { return []; }`: Der Fehler verschwindet, und die Seite tut
  still nichts.
- `return false;` oder `return -1;` für einen Fall, den die Schnittstelle als Ausnahme nennt.
- `die('Fehler');` oder `exit;` in einer Funktion: Der Test bekommt keine Ausnahme, und die Seite bricht mitten im
  HTML ab.
- `@$_POST['betrag']`: Das `@` verschluckt die Warnung; der Fehler bleibt.
- `echo $e->getMessage();` für eine PDOException: Der Mensch sieht SQL und Namen aus der Datenbank.
