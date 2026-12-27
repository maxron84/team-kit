# Ein Enum und ein Text zum Termin
Ziel: lib/prioritaet.dart
Befehl: TZ=Europe/Berlin dart pruefe.dart

## Auftrag

Lege `lib/prioritaet.dart` an, Dart 3.14 ohne Pakete.

- Das Enum `Prioritaet` hat die Werte `niedrig`, `normal` und `hoch`, in dieser Folge. Jeder Wert trägt `String text` (`Niedrig`, `Normal`, `Hoch`) und `int stufe` (1, 2, 3).
- `static Prioritaet ausText(String text)` am Enum findet einen Wert nach seinem Text, ohne Rücksicht auf Groß- und Kleinschreibung und Leerzeichen am Rand; sonst wirft sie eine `FormatException` mit der Meldung `Keine Priorität: {text}`, der Text darin genau so, wie er kam.
- `Prioritaet get naechste` am Enum: nach `niedrig` kommt `normal`, dann `hoch`, dann wieder `niedrig`.
- Die Funktion oberster Ebene `String terminText(DateTime? faellig, DateTime heute)` sagt, wann etwas fällig ist. Es zählt nur der Tag im Kalender, nie die Uhrzeit, auch wenn dazwischen die Uhr auf Sommerzeit umgestellt wird: ohne Termin `ohne Termin`, am selben Tag `heute`, einen Tag später `morgen`, sonst später `in {n} Tagen`; einen Tag früher `gestern fällig`, sonst früher `seit {n} Tagen fällig`.

## Prüfung pruefe.dart

```dart
import 'dart:io';

import 'lib/prioritaet.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void main() {
  pruefe([for (final p in Prioritaet.values) '${p.name} ${p.text} ${p.stufe}'],
      ['niedrig Niedrig 1', 'normal Normal 2', 'hoch Hoch 3'], 'die Werte');
  pruefe([for (final p in Prioritaet.values) p.naechste.name], ['normal', 'hoch', 'niedrig'], 'naechste');
  pruefe(Prioritaet.ausText(' hOCH '), Prioritaet.hoch, 'ausText');
  pruefe(Prioritaet.ausText('Niedrig'), Prioritaet.niedrig, 'ausText');
  for (final text in ['', 'sehr hoch', ' 3']) {
    try {
      pruefe(Prioritaet.ausText(text), 'eine FormatException', 'ausText("$text")');
    } on FormatException catch (e) {
      pruefe(e.message, 'Keine Priorität: $text', 'ausText("$text"): Meldung');
    }
  }

  final heute = DateTime(2026, 3, 28, 23, 30);
  final faelle = <DateTime?, String>{
    null: 'ohne Termin',
    DateTime(2026, 3, 28): 'heute',
    DateTime(2026, 3, 28, 23, 59): 'heute',
    DateTime(2026, 3, 29): 'morgen',
    DateTime(2026, 3, 30): 'in 2 Tagen', // dazwischen liegt die Nacht mit nur 23 Stunden
    DateTime(2026, 4, 4, 8): 'in 7 Tagen',
    DateTime(2026, 3, 27, 23): 'gestern fällig',
    DateTime(2026, 3, 26): 'seit 2 Tagen fällig',
  };
  faelle.forEach((termin, text) => pruefe(terminText(termin, heute), text, 'terminText($termin)'));
  pruefe(terminText(DateTime(2026, 3, 28), DateTime(2026, 3, 30, 1)), 'seit 2 Tagen fällig',
      'über die Umstellung zurück');
  pruefe(terminText(DateTime(2026, 10, 26), DateTime(2026, 10, 24)), 'in 2 Tagen', 'Umstellung im Herbst');
  exitCode = fehler == 0 ? 0 : 1;
}
```
