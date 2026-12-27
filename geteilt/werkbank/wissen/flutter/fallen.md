# Fallen

## Regel

- `material_ui` und das alte `package:flutter/material.dart` haben gleichnamige, aber verschiedene Klassen. Beide in
  einer Datei: „'TextField' is imported from both …“; in zwei Dateien: „No Material widget found“. Jede Datei lädt nur
  `material_ui`, auch kein `hide`.
- `const` geht nur, wenn alles darin fest ist: `AppBar(title: const Text('…'))`, nie `const AppBar(…)`. Eine Liste mit
  einem Knopf ist nie `const`: Darin geht nur `onPressed: null`, und der Knopf ist tot.
- Ein Tag ohne Uhrzeit ist `DateTime.utc(jahr, monat, tag)`, hier `tagVon(…)`. In der Zeit des Handys hat ein Tag im
  Jahr 23 und einer 25 Stunden: `add(Duration(days: 28))` landet dann auf 1 Uhr, `difference(…).inDays` zählt einen zu
  wenig. `DateTime.now()` und der Tag aus `showDatePicker` gehen darum zuerst durch `tagVon`.
- `DateTime.utc(2026, 12, 24) == DateTime(2026, 12, 24)` ist falsch; verglichen wird mit `tageVonBis(a, b) == 0`.
- `DateTime.parse('2026-02-30')` ist still der 2. März, `'24.12.2026'` eine FormatException.
- `final kopie = liste;` ist dieselbe Liste, `[...liste]` eine neue; `List.filled(3, [])` setzt dreimal dieselbe ein.
- `7 / 2` ist `3.5`, `7 ~/ 2` ist `3`; `0 / 0` ist `NaN`, kein Fehler: Vor einem Anteil die leere Liste abfangen.
- `compareTo` ordnet nach Zeichen: `'Zebra'` vor `'apfel'`, `'Äpfel'` ganz hinten; `nachAlphabet` (Karte `stil`).
- `liste.first` ohne Eintrag ist ein StateError, `liste.firstOrNull` liefert null.
- `wert!` bricht bei null ab: erst `final bis = _bis;`, dann `if (bis != null)`; danach kennt Dart den Typ.
- Flutter von früher, links alt, rechts heute: `RaisedButton`, `FlatButton`: `ElevatedButton`, `TextButton`.
  `styleFrom(primary: …)`: `backgroundColor`. `headline6`, `bodyText1`: `titleLarge`, `bodyLarge`. `accentColor` im
  Thema: `colorScheme: ColorScheme.fromSeed(seedColor: …)`; `CardTheme(…)` dort: `CardThemeData(…)`.
  `withOpacity(0.5)`: `withValues(alpha: 0.5)`. `MaterialStateProperty`: `WidgetStateProperty`.
  `Switch(activeColor: …)`: `activeThumbColor`. `Radio(groupValue: …)`: ein `RadioGroup` darum. `WillPopScope`:
  `PopScope`. `ReorderableListView(onReorder: …)` mit `if (neu > alt) neu--`: `onReorderItem`, die Stelle stimmt schon.

## Beispiel

`src/logik/datum.dart`: Tage im Kalender
```dart
/// Der Tag einer Zeit ohne Uhrzeit; in UTC, weil dort jeder Tag 24 Stunden hat.
DateTime tagVon(DateTime zeit) => DateTime.utc(zeit.year, zeit.month, zeit.day);

/// Der Tag, der [n] Tage nach einer Zeit kommt.
DateTime inTagen(DateTime zeit, int n) => tagVon(zeit).add(Duration(days: n));

/// Wie viele Tage es von [a] bis [b] sind; negativ, wenn [b] vor [a] liegt.
int tageVonBis(DateTime a, DateTime b) => tagVon(b).difference(tagVon(a)).inDays;

/// Der letzte Tag eines Monats: (2028, 2) ist 29.
int letzterTag(int jahr, int monat) => DateTime.utc(jahr, monat + 1, 0).day;

/// Ein Tag für Menschen: der 7. Januar 2027 wird '07.01.2027'.
String datumText(DateTime tag) {
  String zwei(int zahl) => '$zahl'.padLeft(2, '0');
  return '${zwei(tag.day)}.${zwei(tag.month)}.${tag.year}';
}
```

## Nicht so

- `import 'package:flutter/material.dart' hide TextField;` neben `material_ui`: `InputDecoration` stößt als Nächstes an.
- `bis.difference(DateTime.now()).inDays`: Morgen um 0 Uhr sind es von heute Mittag aus 0 Tage.
- `DateTime(jahr, monat + 1, 1).day - 1` für den letzten Tag: immer 0.
- `final warte = _wartende; _wartende.clear();`: `warte` ist danach auch leer.
- `if (_bis != null) Text(datumText(_bis))` mit einem Feld `DateTime? _bis`: lässt sich nicht übersetzen; das Feld
  könnte sich dazwischen ändern.
