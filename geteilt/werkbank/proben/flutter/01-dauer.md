# Eine Dauer als Text und zurück
Ziel: lib/logik/dauer.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/logik/dauer.dart` an, Dart 3.14 ohne Pakete, nur mit der Standardbibliothek. Die Datei trägt drei Funktionen oberster Ebene, alle rechnen in ganzen Minuten:

- `String dauerText(int minuten)` schreibt eine Dauer: `0` ergibt `0 min`, `59` ergibt `59 min`, `60` ergibt `1 h`, `95` ergibt `1 h 35 min`, `1500` ergibt `25 h`. Eine negative Zahl wirft einen `ArgumentError`.
- `int dauerAusText(String text)` liest eine Dauer in jeder dieser Schreibweisen: `95`, `95 min`, `1 h`, `1 h 35 min`, `1h35min`, `1:35`. Leerzeichen am Rand und Groß- oder Kleinschreibung zählen nicht. Neben Stunden gehen die Minuten nur von 0 bis 59. Alles andere (etwa ein leerer Text, `abc`, `-5`, `1:75`, `1 h 75 min`, `1,5 h`) wirft eine `FormatException` mit der Meldung `Keine Dauer: {text}`, der Text darin genau so, wie er kam.
- `String anteilText(int teil, int ganzes)` schreibt einen Anteil in Prozent mit genau einer Stelle hinter dem Komma und einem Leerzeichen vor `%`: `anteilText(1, 3)` ergibt `33,3 %`, `anteilText(3, 3)` ergibt `100,0 %`. Ist `ganzes` 0, ist es `0,0 %`.

## Prüfung pruefe.dart

```dart
import 'dart:io';

import 'lib/logik/dauer.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void wirft<T extends Object>(Object? Function() f, String was, [String? meldung]) {
  try {
    pruefe(f(), 'eine Ausnahme $T', was);
  } catch (e) {
    if (e is! T) {
      pruefe('${e.runtimeType}', '$T', was);
    } else if (meldung != null) {
      pruefe(e is FormatException ? e.message : '$e', meldung, '$was: Meldung');
    }
  }
}

void main() {
  const texte = {0: '0 min', 1: '1 min', 59: '59 min', 60: '1 h', 95: '1 h 35 min', 1500: '25 h', 1501: '25 h 1 min'};
  texte.forEach((minuten, text) => pruefe(dauerText(minuten), text, 'dauerText($minuten)'));
  wirft<ArgumentError>(() => dauerText(-1), 'dauerText(-1)');

  const lesbar = {
    '95': 95, '95 min': 95, '0': 0, '1 h': 60, '1 h 35 min': 95, '1h35min': 95, '1:35': 95, '1:05': 65, '0:00': 0,
    ' 2 H ': 120, '10 MIN': 10, '25 h': 1500, '1 h 0 min': 60, '120 min': 120,
  };
  lesbar.forEach((text, minuten) => pruefe(dauerAusText(text), minuten, 'dauerAusText("$text")'));
  const falsch = ['', '  ', 'abc', '-5', '1:75', '1 h 75 min', '1,5 h', '1.5', 'h', '35 min 1 h', '1:35:10', '1 h 35'];
  for (final text in falsch) {
    wirft<FormatException>(() => dauerAusText(text), 'dauerAusText("$text")', 'Keine Dauer: $text');
  }

  pruefe(anteilText(1, 3), '33,3 %', 'anteilText(1, 3)');
  pruefe(anteilText(2, 3), '66,7 %', 'anteilText(2, 3)');
  pruefe(anteilText(3, 3), '100,0 %', 'anteilText(3, 3)');
  pruefe(anteilText(0, 5), '0,0 %', 'anteilText(0, 5)');
  pruefe(anteilText(0, 0), '0,0 %', 'anteilText(0, 0)');
  exitCode = fehler == 0 ? 0 : 1;
}
```
