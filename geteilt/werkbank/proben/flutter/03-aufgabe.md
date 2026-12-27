# Eine unveränderliche Klasse mit copyWith und Gleichheit
Ziel: lib/aufgabe.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/aufgabe.dart` an, Dart 3.14 ohne Pakete. Die Datei trägt die Klasse `Aufgabe`, die sich nach dem Anlegen nicht mehr ändert:

- Felder: `int id`, `String titel`, `bool erledigt`, `DateTime? faellig`.
- `const Aufgabe({required this.id, required this.titel, this.erledigt = false, this.faellig})`.
- Ein Konstruktor `Aufgabe.neu(int id, String titel)` legt eine offene Aufgabe ohne Termin an: der Titel ohne Leerzeichen am Rand; ist er danach leer, wirft er einen `ArgumentError` mit der Meldung `Der Titel fehlt` (`message`).
- `Aufgabe copyWith({String? titel, bool? erledigt, DateTime? faellig, bool ohneFaellig = false})` liefert eine neue Aufgabe mit den genannten Änderungen, alles andere bleibt. `ohneFaellig: true` nimmt den Termin weg.
- Zwei Aufgaben sind gleich (`==`), wenn alle vier Felder gleich sind; `hashCode` passt dazu.
- `toString()` ergibt `Aufgabe {id}: {titel}`, bei einer erledigten dahinter ` (erledigt)`.

## Prüfung pruefe.dart

```dart
import 'dart:io';

import 'lib/aufgabe.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void main() {
  const milch = Aufgabe(id: 1, titel: 'Milch'); // const geht nur, wenn jedes Feld final ist
  pruefe('${milch.id} ${milch.titel} ${milch.erledigt} ${milch.faellig}', '1 Milch false null', 'Vorgaben');
  pruefe(milch, 'Aufgabe 1: Milch', 'toString offen');
  pruefe(milch.copyWith(erledigt: true), 'Aufgabe 1: Milch (erledigt)', 'toString erledigt');

  final neu = Aufgabe.neu(7, '  Müll raus ');
  pruefe('${neu.id}|${neu.titel}|${neu.erledigt}|${neu.faellig}', '7|Müll raus|false|null', 'Aufgabe.neu');
  try {
    Aufgabe.neu(8, '   ');
    pruefe('keine Ausnahme', 'ArgumentError', 'Aufgabe.neu ohne Titel');
  } on ArgumentError catch (e) {
    pruefe(e.message, 'Der Titel fehlt', 'Aufgabe.neu ohne Titel: message');
  }

  final tag = DateTime(2026, 12, 27);
  final mitTermin = milch.copyWith(faellig: tag);
  pruefe(mitTermin.faellig, tag, 'copyWith setzt den Termin');
  pruefe(mitTermin.copyWith(titel: 'Käse').faellig, tag, 'copyWith lässt den Termin stehen');
  pruefe(mitTermin.copyWith(titel: 'Käse').titel, 'Käse', 'copyWith setzt den Titel');
  pruefe(mitTermin.copyWith(ohneFaellig: true).faellig, null, 'copyWith nimmt den Termin weg');
  pruefe(milch.copyWith(erledigt: true).copyWith(titel: 'Käse').erledigt, true, 'copyWith lässt erledigt stehen');
  pruefe(milch.faellig, null, 'die alte Aufgabe bleibt, wie sie war');

  final gleich = Aufgabe(id: 1, titel: ['Mil', 'ch'].join(), faellig: DateTime(2026, 12, 27));
  pruefe(gleich == mitTermin, true, 'gleich bei gleichen Feldern');
  pruefe(gleich.hashCode == mitTermin.hashCode, true, 'hashCode passt zu ==');
  pruefe({gleich, mitTermin}.length, 1, 'im Set einmal');
  for (final andere in [
    mitTermin.copyWith(titel: 'Käse'),
    mitTermin.copyWith(erledigt: true),
    mitTermin.copyWith(ohneFaellig: true),
    Aufgabe(id: 2, titel: 'Milch', faellig: tag),
  ]) {
    pruefe(andere == mitTermin, false, 'nicht gleich: $andere ${andere.faellig}');
  }
  exitCode = fehler == 0 ? 0 : 1;
}
```
