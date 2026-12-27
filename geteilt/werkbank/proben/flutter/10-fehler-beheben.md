# Zwei Fehler beheben
Ziel: lib/wiederholung.dart
Befehl: TZ=Europe/Berlin dart pruefe.dart

## Auftrag

In `lib/wiederholung.dart` (unten) stecken zwei Fehler, die `pruefe.dart` (unten) zeigt: Eine monatliche Aufgabe vom 31. Januar landet im März, und nach der Umstellung auf Sommerzeit rutscht eine tägliche Aufgabe von 8 auf 9 Uhr. Behebe beide in `lib/wiederholung.dart`. Die Schnittstelle bleibt: `DateTime naechsterTermin(DateTime termin, Takt takt)` liefert den nächsten Termin, täglich einen Tag, wöchentlich sieben Tage, monatlich einen Monat später, immer zur selben Uhrzeit. Gibt es den Tag im nächsten Monat nicht, gilt dessen letzter Tag.

## Datei lib/wiederholung.dart

```dart
/// Wie oft eine Aufgabe wiederkommt.
enum Takt { taeglich, woechentlich, monatlich }

/// Der nächste Termin nach termin, zur selben Uhrzeit.
DateTime naechsterTermin(DateTime termin, Takt takt) => switch (takt) {
      Takt.taeglich => termin.add(const Duration(days: 1)),
      Takt.woechentlich => termin.add(const Duration(days: 7)),
      Takt.monatlich => DateTime(termin.year, termin.month + 1, termin.day, termin.hour, termin.minute),
    };
```

## Datei pruefe.dart

```dart
import 'dart:io';

import 'lib/wiederholung.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void main() {
  final faelle = [
    (DateTime(2026, 5, 4, 8, 30), Takt.taeglich, DateTime(2026, 5, 5, 8, 30)),
    (DateTime(2026, 12, 31, 8), Takt.taeglich, DateTime(2027, 1, 1, 8)),
    (DateTime(2026, 3, 28, 8), Takt.taeglich, DateTime(2026, 3, 29, 8)),
    (DateTime(2026, 10, 24, 8), Takt.taeglich, DateTime(2026, 10, 25, 8)),
    (DateTime(2026, 3, 25, 8), Takt.woechentlich, DateTime(2026, 4, 1, 8)),
    (DateTime(2026, 4, 15, 18), Takt.monatlich, DateTime(2026, 5, 15, 18)),
    (DateTime(2026, 1, 31, 8), Takt.monatlich, DateTime(2026, 2, 28, 8)),
    (DateTime(2028, 1, 31, 8), Takt.monatlich, DateTime(2028, 2, 29, 8)),
    (DateTime(2026, 5, 31, 8, 15), Takt.monatlich, DateTime(2026, 6, 30, 8, 15)),
    (DateTime(2026, 12, 31, 8), Takt.monatlich, DateTime(2027, 1, 31, 8)),
  ];
  for (final (termin, takt, soll) in faelle) {
    pruefe(naechsterTermin(termin, takt), soll, '${takt.name} nach $termin');
  }
  exitCode = fehler == 0 ? 0 : 1;
}
```
