# Speichern und Laden in einer Datei
Ziel: lib/daten/speicher.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/daten/speicher.dart` an, Dart 3.14 ohne Pakete, nur mit der Standardbibliothek (`dart:io`, `dart:convert`).

- `class SpeicherFehler implements Exception` mit `SpeicherFehler(this.meldung)`, `final String meldung;` und `toString()`, das nur die Meldung liefert.
- `class Speicher` mit `Speicher(this.datei)` und `final File datei;`:
  - `Future<List<Map<String, dynamic>>> laden()` liefert die Einträge aus der Datei, eine Liste von Objekten in JSON. Gibt es die Datei noch nicht, ist die Liste leer. Steht darin kein gültiges JSON oder etwas anderes als eine Liste von Objekten, wirft sie `SpeicherFehler('Die Datei {Pfad} lässt sich nicht lesen.')`; die Datei bleibt dabei, wie sie ist.
  - `Future<void> speichern(List<Map<String, dynamic>> eintraege)` schreibt die Liste als JSON in UTF-8. Fehlt der Ordner, legt sie ihn an. Damit ein Abbruch mitten im Schreiben nie den alten Stand zerstört, schreibt sie zuerst alles in die Datei `{Pfad}.neu` daneben und benennt diese dann in die Zieldatei um; danach gibt es `{Pfad}.neu` nicht mehr. Geht etwas schief, wirft sie `SpeicherFehler('Die Datei {Pfad} lässt sich nicht schreiben.')`, und der alte Stand bleibt.

`{Pfad}` ist `datei.path`.

## Prüfung pruefe.dart

```dart
import 'dart:convert';
import 'dart:io';

import 'lib/daten/speicher.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

Future<void> wirft(Future<Object?> Function() f, String meldung, String was) async {
  try {
    await f();
    pruefe('keine Ausnahme', 'SpeicherFehler: $meldung', was);
  } on SpeicherFehler catch (e) {
    pruefe(e.meldung, meldung, '$was: meldung');
    pruefe(e, meldung, '$was: toString');
  } catch (e) {
    pruefe('${e.runtimeType}: $e', 'SpeicherFehler: $meldung', was);
  }
}

Future<void> main() async {
  final ordner = await Directory.systemTemp.createTemp('probe-speicher-');
  try {
    final datei = File('${ordner.path}/daten/aufgaben.json');
    final speicher = Speicher(datei);
    pruefe(await speicher.laden(), <Object>[], 'ohne Datei leer');
    pruefe(datei.existsSync(), false, 'laden legt nichts an');

    final stand = [
      {'id': 1, 'titel': 'Müll 😀', 'erledigt': false},
      {'id': 2, 'titel': 'Milch', 'erledigt': true},
    ];
    await speicher.speichern(stand);
    pruefe(await Speicher(File(datei.path)).laden(), stand, 'gespeichert und geladen');
    pruefe(jsonDecode(utf8.decode(datei.readAsBytesSync())), stand, 'JSON in UTF-8 in der Datei');
    pruefe(File('${datei.path}.neu').existsSync(), false, 'die Datei .neu ist danach weg');
    await speicher.speichern([]);
    pruefe(await speicher.laden(), <Object>[], 'eine leere Liste geht auch');
    await speicher.speichern(stand);

    // Das Schreiben geht schief: Wo .neu stehen soll, liegt ein Ordner. Der alte Stand muss bleiben.
    await Directory('${datei.path}.neu/voll').create(recursive: true);
    await wirft(() => speicher.speichern([]), 'Die Datei ${datei.path} lässt sich nicht schreiben.',
        'speichern geht schief');
    pruefe(await speicher.laden(), stand, 'der alte Stand bleibt');

    for (final kaputt in ['', '{"id": 1', '{"id": 1}', '[1, 2]', '[{"id": 1}, null]']) {
      datei.writeAsStringSync(kaputt);
      await wirft(speicher.laden, 'Die Datei ${datei.path} lässt sich nicht lesen.', 'laden bei „$kaputt“');
      pruefe(datei.readAsStringSync(), kaputt, 'die kaputte Datei bleibt');
    }
  } finally {
    await ordner.delete(recursive: true);
  }
  exitCode = fehler == 0 ? 0 : 1;
}
```
