# Code-Stil

## Regel

- Namen auf Deutsch wie im Auftrag, aber nur mit ASCII: `beiZurueck`, `ueberfaellig`, `_laedtGerade`. Ein Umlaut im
  Namen ist ein Fehler beim Übersetzen; in Texten und Kommentaren ist er richtig.
- Klassen und `enum` heißen `AusleihenListe`; Funktionen, Variablen, Werte eines `enum` und feste Werte heißen
  `titelLaenge`; Dateien `ausleihen_liste.dart`. Was nur in der Datei gilt, beginnt mit `_`.
- Über jeder öffentlichen Klasse und Funktion steht `///` mit einem Satz: was sie ist oder liefert, mit Beispiel, wo es
  hilft. `//` im Code sagt nur, warum etwas so ist.
- Typen an Parametern, Rückgaben und Feldern; in Funktionen `final`, `var` nur, was sich ändert.
- Eine Funktion mit einem Ausdruck schreibt `=>`, sonst `{ return …; }`. Ein `if` über zwei Zeilen hat `{}`. Ein
  Parameter, den niemand braucht, heißt `_`, auch zwei: `(_, _)`.
- `const` steht vor Widgets, in denen alles fest ist: `const Text('Titel')`, `const SizedBox(height: 16)`.
- In einem Widget stehen `child` und `children` zuletzt.
- Texte in `'…'`, Werte darin mit `$name` oder `${liste.length}`.
- Zeilen haben höchstens 120 Zeichen, zwei Leerzeichen Einrückung; `dart format` ordnet den Rest.
- Wird `build` länger als 60 Zeilen, wird ein Teil ein eigenes Widget in einer eigenen Datei.
- `print` und `debugPrint` bleiben nicht im Code: Der Mensch sieht die Konsole nicht.

## Beispiel

`src/logik/sortierung.dart`: Texte in der Ordnung des Alphabets
```dart
const _ohneUmlaut = {'ä': 'a', 'ö': 'o', 'ü': 'u', 'ß': 'ss'};

/// Ein Text, wie das Alphabet ihn ordnet: 'Ödipus' wird 'odipus' und steht so zwischen 'Momo' und 'Zorro'.
String sortierwert(String text) =>
    text.toLowerCase().replaceAllMapped(RegExp('[äöüß]'), (treffer) => _ohneUmlaut[treffer[0]]!);

/// Vergleicht zwei Texte für sort, ohne Unterschied zwischen großen und kleinen Buchstaben.
int nachAlphabet(String a, String b) => sortierwert(a).compareTo(sortierwert(b));
```

## Nicht so

- `bool _lädtGerade`, `void _hinzufügen()`: „The non-ASCII character 'ä' (U+00E4) can't be used in identifiers“.
- `const TITEL_LAENGE = 60;`, `class ausleihenListe`: Dart schreibt `titelLaenge` und `AusleihenListe`.
- `dynamic daten`, `var x`, `List liste` ohne `<…>`: Der Fehler zeigt sich erst, wenn die App läuft.
- `IconButton(icon: …, onPressed: …)` ohne `tooltip`: Niemand erfährt, was der Knopf tut.
- `// Liste sortieren` über `liste.sort()`: erzählt nur den Code nach.
