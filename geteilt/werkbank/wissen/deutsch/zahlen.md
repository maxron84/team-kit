# Zahlen, Datum und Geld

## Regel

- Das Komma trennt die Nachkommastellen, der Punkt je drei Stellen davor: „1.234,50“, nie „1,234.50“.
- Ein Betrag hat zwei Stellen nach dem Komma, das Zeichen steht dahinter: „12,50 €“, „1.200,00 €“, nie „€12.50“.
- Zwischen Zahl und Einheit steht ein Leerzeichen: „27 %“, „5 km“, „16 GB“, „20 °C“.
- Ein Datum heißt „31.12.2026“ oder „31. Dezember 2026“, mit Tag „Donnerstag, 31. Dezember 2026“. Ein Jahr steht allein
  oder mit „im Jahr“: „seit 2019“, „im Jahr 2026“, nie „in 2026“.
- Die Uhrzeit hat 24 Stunden: „14:30 Uhr“, „8:05 Uhr“, nie „2:30 PM“.
- Ein Bereich heißt „10 bis 20“, „von 9 bis 17 Uhr“, „Montag bis Freitag“.
- Die Woche beginnt am Montag: Mo, Di, Mi, Do, Fr, Sa, So.
- Im laufenden Satz stehen die Zahlen bis zwölf als Wort („drei Einträge“), außer vor einer Einheit und in einer Anzeige
  des Programms („3 Einträge“).
- Eine Eingabe nimmt Komma und Punkt: „12,50“, „12.50“ und „1.234,50“ sind alle richtig. Gespeichert und gerechnet wird
  mit dem Punkt oder in Cent, das Datum als `2026-12-31`; erst die Anzeige schreibt es deutsch.
- Sortiert wird wie im Wörterbuch: ä wie a, ö wie o, ü wie u, ß wie ss.

## Beispiel

Ein Betrag in Cent und ein Datum, so wie sie der Mensch liest, in JavaScript:

```javascript
export function euro(cent) {
  const stellen = { minimumFractionDigits: 2, maximumFractionDigits: 2 };
  return `${(cent / 100).toLocaleString("de-DE", stellen)} €`; // 123450 wird 1.234,50 €
}

export function datum(iso) {
  const [jahr, monat, tag] = iso.split("-");
  return `${tag}.${monat}.${jahr}`; // 2026-12-31 wird 31.12.2026
}

export function nachAlphabet(a, b) {
  return a.localeCompare(b, "de"); // Ähre steht vor Apfel
}
```

In Python:

```python
def euro(cent: int) -> str:
    """Ein Betrag in Cent, wie ihn der Mensch liest: 123450 wird 1.234,50 €."""
    text = f"{cent / 100:,.2f}"
    return text.translate(str.maketrans(",.", ".,")) + " €"
```

In PHP:

```php
function euro(int $cent): string
{
    return number_format($cent / 100, 2, ',', '.') . ' €';
}
```

## Nicht so

- `toFixed(2)` oder `f"{betrag:.2f}"` in der Anzeige: Da steht „12.50“.
- `style: "currency"` in JavaScript: Es setzt vor das € ein geschütztes Leerzeichen, und ein Test, der „12,50 €“ sucht,
  findet nichts.
- `new Date("31.12.2026")`: Der Browser liest das falsch oder gar nicht.
- „12,5 €“, „12€“, „27%“, „12/31/2026“, „1. Januar, 2027“.
