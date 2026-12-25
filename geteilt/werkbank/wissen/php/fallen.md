# Fallen

## Regel

- `==` wandelt um: `"1" == "01"`, `"0" == false` und `null == false` sind wahr. Immer `===` und `!==`, und
  `in_array($wert, $liste, true)`.
- Was aus `$_POST` und `$_GET` kommt, ist Text (oder ein Array). `(int) "12abc"` ist still 12, `(int) "zwölf"` 0:
  erst mit einem Muster prüfen, dann umwandeln (`betrag_aus_text`). `empty("0")` und `!"0"` sind wahr: Ein leeres
  Feld prüft `=== ''`.
- `isset($a['x'])` ist falsch, wenn der Wert `null` ist; ob es den Schlüssel gibt, sagt `array_key_exists('x', $a)`.
- `/` liefert float. Cent teilen mit `intdiv($cent, 100)` und `$cent % 100`; beide behalten das Vorzeichen
  (`-7 % 2` ist `-1`), darum vorher `abs()` wie in `betrag_text`.
- Geld nie als float: `(int) (19.99 * 100)` ist 1998. Beträge bleiben Cent als int, vom Text bis zur Datenbank.
- PHP rechnet in seiner Zeitzone, auf dem Rechner UTC: `date('Y-m-d')` ist bis 1 Uhr nachts (im Sommer 2 Uhr) noch
  gestern. Heute liefert `heute()` mit `Europe/Berlin`. `createFromFormat` macht aus `'2026-02-30'` still den
  2. März; `datum_gueltig` formatiert zurück und vergleicht.
- Umlaute: `strlen("Brötchen")` ist 9, und `substr` schneidet mitten in ein Zeichen. Zeichen zählen und schneiden
  `mb_strlen` und `mb_substr`.
- `strpos` liefert `0` für einen Treffer ganz vorne, und `0` gilt als falsch: `str_contains`, `str_starts_with`.
- Nach `header('Location: …')` kommt `exit;`, sonst läuft die Seite weiter. Vor `header()` darf nichts ausgegeben
  sein, auch kein Leerzeichen vor `<?php`.
- Ein Wert im SQL-Text (`"… WHERE text = '$text'"`) bricht an einem `'` und lässt eine Eingabe SQL einschleusen:
  Werte nur über `?` mit `prepare` und `execute` (Karte `datenbank`, dort auch `SUM()` als Text).

## Beispiel

`src/logik/datum.php`: Tage als 'JJJJ-MM-TT'
```php
<?php
declare(strict_types=1);

const ZEITZONE = 'Europe/Berlin';

// Der Tag von heute in Deutschland als 'JJJJ-MM-TT', auch kurz nach Mitternacht.
function heute(): string
{
    return (new DateTimeImmutable('now', new DateTimeZone(ZEITZONE)))->format('Y-m-d');
}

// Ob ein Text ein Tag im Kalender ist, als 'JJJJ-MM-TT': '2026-02-30' ist keiner.
function datum_gueltig(string $datum): bool
{
    $tag = DateTimeImmutable::createFromFormat('!Y-m-d', $datum);
    return $tag !== false && $tag->format('Y-m-d') === $datum;
}

// Ein Datum für Menschen: '2026-12-24' wird '24.12.2026'; InvalidArgumentException ohne Datum.
function datum_text(string $datum): string
{
    if (!datum_gueltig($datum)) {
        throw new InvalidArgumentException("Kein Datum: $datum");
    }
    return implode('.', array_reverse(explode('-', $datum)));
}
```

## Nicht so

- `if (empty($text))` für ein Feld: Der Text `"0"` gilt dann als leer und wird abgelehnt.
- `$cent = (int) ($euro * 100);` mit `$euro = 19.99`: 1998 Cent statt 1999.
- `date('Y-m-d')` als Vorgabe im Formular: Kurz nach Mitternacht steht dort gestern.
- `substr($text, 0, 20)`: Ein halbes „ö“ zeigt der Browser als �.
- `if (strpos($text, 'Miete'))`: Ein Text, der mit „Miete“ beginnt, trifft nicht.
- `header('Location: /index.php', true, 303);` ohne `exit;`: Was danach kommt, läuft trotzdem, auch ein zweites
  Speichern.
