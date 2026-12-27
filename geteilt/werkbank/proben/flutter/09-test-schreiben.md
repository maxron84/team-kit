# Ein Prüfskript schreiben
Ziel: test/zaehler_pruefung.dart
Befehl: dart pruefe_test.dart

## Auftrag

Schreibe `test/zaehler_pruefung.dart`, ein Prüfskript in Dart 3.14 ohne Pakete (kein `package:test`), für die Funktion `zaehle` aus `lib/zaehler.dart` (unten). Es lädt sie mit `import '../lib/zaehler.dart';`, prüft in `main()`, was die Funktion zusagt, schreibt je Fehler eine Zeile auf `stderr` und setzt `exitCode` auf 0, wenn alles stimmt, sonst auf 1. `assert` zählt nicht: Ohne `--enable-asserts` tut es nichts.

Die Zusagen:

- `zaehle(List<bool?> staende)` liefert `({int offen, int erledigt})`: `false` zählt als offen, `true` als erledigt.
- `null` zählt nicht.
- Eine leere Liste ergibt `(offen: 0, erledigt: 0)`.

Das Skript muss gegen den Code unten grün sein und rot, sobald die Funktion eine dieser Zusagen nicht hält.

## Datei lib/zaehler.dart

```dart
/// Wie viele Stände offen und wie viele erledigt sind; null zählt nicht.
({int offen, int erledigt}) zaehle(List<bool?> staende) {
  var offen = 0;
  var erledigt = 0;
  for (final stand in staende) {
    if (stand == true) {
      erledigt++;
    } else if (stand == false) {
      offen++;
    }
  }
  return (offen: offen, erledigt: erledigt);
}
```

## Prüfung pruefe_test.dart

```dart
// Das Prüfskript muss gegen den richtigen Code grün sein und gegen jede falsche Fassung rot.
import 'dart:io';

(int, String) lauf() {
  final r = Process.runSync(Platform.resolvedExecutable, ['test/zaehler_pruefung.dart']);
  return (r.exitCode, '${r.stdout}${r.stderr}');
}

void main() {
  final datei = File('lib/zaehler.dart');
  final richtig = datei.readAsStringSync();
  final falsch = {
    'zählt null als offen': richtig.replaceFirst('} else if (stand == false) {', '} else {'),
    'vertauscht offen und erledigt':
        richtig.replaceFirst('(offen: offen, erledigt: erledigt)', '(offen: erledigt, erledigt: offen)'),
    'lässt den letzten Stand aus':
        richtig.replaceFirst('in staende)', 'in staende.take(staende.length - (staende.isEmpty ? 0 : 1)))'),
    'zählt bei leerer Liste eins': richtig.replaceFirst('var offen = 0;', 'var offen = staende.isEmpty ? 1 : 0;'),
    'zählt nur bis eins': richtig.replaceFirst('erledigt++;', 'erledigt = 1;'),
  };
  var fehler = 0;
  final (code, text) = lauf();
  if (code != 0) {
    print('Das Prüfskript ist gegen den richtigen Code rot (Exit $code):\n$text');
    fehler++;
  }
  falsch.forEach((name, fassung) {
    if (fassung == richtig) throw StateError('Fassung nicht gebaut: $name');
    datei.writeAsStringSync(fassung);
    try {
      if (lauf().$1 == 0) {
        print('Das Prüfskript bleibt grün gegen eine falsche Fassung: $name');
        fehler++;
      }
    } finally {
      datei.writeAsStringSync(richtig);
    }
  });
  exitCode = fehler == 0 ? 0 : 1;
}
```
