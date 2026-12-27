# Eine Liste filtern und sortieren
Ziel: lib/logik/liste.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/logik/liste.dart` an, Dart 3.14 ohne Pakete, mit `import '../aufgabe.dart';` (die Datei gibt es, unten).

- Das Enum `Filter` hat die Werte `alle`, `offen`, `erledigt` und `heute`.
- `List<Aufgabe> sichtbar(List<Aufgabe> aufgaben, {required DateTime heute, Filter filter = Filter.alle, String suche = ''})` liefert eine neue Liste; `aufgaben` bleibt, wie sie war. Bei jedem Termin und bei `heute` zählt nur der Tag, nie die Uhrzeit.
  - `Filter.offen` nimmt nur nicht erledigte, `Filter.erledigt` nur erledigte, `Filter.heute` nur nicht erledigte, die heute oder früher fällig sind.
  - `suche` nimmt nur Aufgaben, deren Titel sie enthält, ohne Rücksicht auf Groß- und Kleinschreibung und auf Leerzeichen am Rand der Suche; eine leere Suche nimmt alle.
  - Die Folge: offene vor erledigten; darin nach dem Tag des Termins, der früheste zuerst, ohne Termin ganz hinten; am selben Tag die höhere `prioritaet` zuerst; dann nach Titel ohne Rücksicht auf Groß- und Kleinschreibung.
- `String kopfzeile(List<Aufgabe> aufgaben)`: `Noch keine Aufgaben` bei einer leeren Liste, sonst etwa `2 offen, 1 erledigt`.

## Datei lib/aufgabe.dart

```dart
/// Eine Aufgabe; sie ändert sich nie.
class Aufgabe {
  const Aufgabe({required this.id, required this.titel, this.erledigt = false, this.faellig, this.prioritaet = 2});

  final int id;
  final String titel;
  final bool erledigt;
  final DateTime? faellig;

  /// 1 niedrig, 2 normal, 3 hoch.
  final int prioritaet;

  @override
  String toString() => '$id';
}
```

## Prüfung pruefe.dart

```dart
import 'dart:io';

import 'lib/aufgabe.dart';
import 'lib/logik/liste.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void main() {
  final heute = DateTime(2026, 12, 27, 9);
  final aufgaben = [
    const Aufgabe(id: 1, titel: 'Zahnarzt anrufen'),
    Aufgabe(id: 2, titel: 'Milch kaufen', faellig: DateTime(2026, 12, 27, 18)),
    Aufgabe(id: 3, titel: 'Brot kaufen', faellig: DateTime(2026, 12, 27, 20), prioritaet: 3),
    Aufgabe(id: 4, titel: 'Miete', faellig: DateTime(2026, 12, 20), erledigt: true),
    Aufgabe(id: 5, titel: 'Bücher zurück', faellig: DateTime(2026, 12, 26, 23)),
    Aufgabe(id: 6, titel: 'Urlaub planen', faellig: DateTime(2027, 1, 3)),
    const Aufgabe(id: 7, titel: 'ablage', prioritaet: 2),
    const Aufgabe(id: 8, titel: 'Keller', erledigt: true),
    const Aufgabe(id: 9, titel: 'Bericht', prioritaet: 1),
    Aufgabe(id: 10, titel: 'anna gratulieren', faellig: DateTime(2026, 12, 27, 7)),
  ];
  List<int> ids(List<Aufgabe> liste) => [for (final a in liste) a.id];

  pruefe(ids(sichtbar(aufgaben, heute: heute)), [5, 3, 10, 2, 6, 7, 1, 9, 4, 8], 'alle, sortiert');
  pruefe(ids(aufgaben), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 'die Liste, die kam, bleibt');
  pruefe(ids(sichtbar(aufgaben, heute: heute, filter: Filter.offen)), [5, 3, 10, 2, 6, 7, 1, 9], 'offen');
  pruefe(ids(sichtbar(aufgaben, heute: heute, filter: Filter.erledigt)), [4, 8], 'erledigt');
  pruefe(ids(sichtbar(aufgaben, heute: heute, filter: Filter.heute)), [5, 3, 10, 2], 'heute oder früher fällig');
  pruefe(ids(sichtbar(aufgaben, heute: heute, suche: ' KAUFEN ')), [3, 2], 'suche');
  pruefe(ids(sichtbar(aufgaben, heute: heute, suche: '   ')).length, 10, 'eine leere Suche nimmt alle');
  pruefe(ids(sichtbar(aufgaben, heute: heute, suche: 'gibt es nicht')), <int>[], 'nichts gefunden');
  sichtbar(const [], heute: heute).add(aufgaben.first); // eine neue Liste, die sich ändern lässt
  pruefe([for (final f in Filter.values) f.name], ['alle', 'offen', 'erledigt', 'heute'], 'Filter');

  pruefe(kopfzeile(const []), 'Noch keine Aufgaben', 'kopfzeile leer');
  pruefe(kopfzeile(aufgaben), '8 offen, 2 erledigt', 'kopfzeile');
  pruefe(kopfzeile([aufgaben.first]), '1 offen, 0 erledigt', 'kopfzeile mit einer');
  exitCode = fehler == 0 ? 0 : 1;
}
```
