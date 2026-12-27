# Code-Stil

## Regel

- `declare(strict_types=1);` in jeder Datei: PHP wandelt dann keine Typen still um; `betrag_text("12")` ist ein
  TypeError.
- Typen an jedem Parameter und jeder Rückgabe: `int`, `string`, `bool`, `array`, `?string`, `void`, `PDO`. Was ein
  `array` trägt, sagt der Kommentar über der Funktion (`je Zeile id, datum, betrag_cent, text`).
- Namen auf Deutsch wie im Auftrag, in snake_case: Funktionen `buchung_anlegen`, Variablen `$betrag_cent`; feste
  Werte groß, `const TEXT_LAENGE = 200;`; Dateien klein, `buchungen.php`. Umlaute in Namen umschrieben:
  `datum_gueltig`, `$laenge`.
- Klammern nach PSR-12: Die `{` einer `function` steht in der nächsten Zeile, die von `if`, `foreach` und `try` in
  derselben. Vier Leerzeichen Einrückung, ein Leerzeichen nach `if`, `foreach` und `catch` und um Operatoren.
- Texte in `'…'`; mit einem Wert darin in `"…"` (`"Kein Betrag: $text"`); Teile verbindet `.`. Arrays mit `[]`.
- Vergleiche mit `===` und `!==`.
- Eine Eingabe nimmt jede übliche Schreibweise an, auf jeden Fall die, die das Programm selbst anzeigt.
- Eine Funktion tut eine Sache und ist kurz. Über ihr steht ein Satz Kommentar auf Deutsch, was sie liefert, mit
  einem Beispiel, wenn es hilft. Was sie braucht, bekommt sie als Argument; kein `global`.

## Beispiel

`src/logik/geld.php`: Beträge in Cent als Text und zurück
```php
<?php
declare(strict_types=1);

// Ein Betrag in Cent als Text: -123456 wird "-1.234,56 €".
function betrag_text(int $cent): string
{
    $vorzeichen = $cent < 0 ? '-' : '';
    $cent = abs($cent);
    $euro = number_format(intdiv($cent, 100), 0, ',', '.');
    return $vorzeichen . $euro . ',' . sprintf('%02d', $cent % 100) . ' €';
}

// Ein Betrag aus einer Eingabe in Cent, wie Menschen ihn tippen: "1234,5", "1.234,50", "1234.50" und "1234,50 €"
// sind 123450, "-12,3" ist -1230; InvalidArgumentException, wenn es keiner ist.
function betrag_aus_text(string $text): int
{
    $muster = '/^\s*(-?)(\d{1,3}(?:\.\d{3}){1,2}|\d{1,9})(?:[,.](\d{1,2}))?\s*€?\s*$/u';
    if (!preg_match($muster, $text, $teile)) {
        throw new InvalidArgumentException("Kein Betrag: $text");
    }
    $cent = (int) str_replace('.', '', $teile[2]) * 100 + (int) str_pad($teile[3] ?? '0', 2, '0');
    return $teile[1] === '-' ? -$cent : $cent;
}
```

## Nicht so

- Eine Datei ohne `declare(strict_types=1);`: `betrag_text("12")` geht still durch, und aus `12.5` wird still `12`.
- `function rechne($a, $b)` ohne Typen, Namen wie `$x`, `$tmp` oder `$data`, englisch und deutsch gemischt.
- `array()`, `==`, `global $db;`.
- Eine Funktion über 40 Zeilen, die liest, rechnet und HTML baut.
- Ein Kommentar, der nur den Code nacherzählt (`// durch 100 teilen`).
