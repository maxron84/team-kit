# Aufgaben als JSON, auch aus einem alten Stand
Ziel: lib/daten/aufgaben_json.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/daten/aufgaben_json.dart` an, Dart 3.14 ohne Pakete, mit `import '../aufgabe.dart';` (die Datei gibt es, unten). Sie trägt zwei Funktionen oberster Ebene:

- `String alsJson(List<Aufgabe> aufgaben)` schreibt alle Aufgaben als JSON, eingerückt mit zwei Leerzeichen, in dieser Form; `faellig` ist der Tag als `YYYY-MM-DD` oder `null`:

  `{"version": 2, "aufgaben": [{"id": 1, "titel": "Müll", "erledigt": false, "faellig": "2026-12-27", "prioritaet": 3}]}`

- `List<Aufgabe> ausJson(String text)` liest das wieder. Sie liest auch den alten Stand, den eine frühere Fassung der App schrieb: nur die Liste, ohne `version`, und jede Aufgabe ohne `faellig` und `prioritaet`, etwa `[{"id": 1, "titel": "Müll", "erledigt": true}]`. Fehlt `erledigt`, ist es `false`; fehlt `faellig` oder ist es `null`, gibt es keinen Termin; fehlt `prioritaet`, ist sie 2. Unbekannte Felder zählen nicht.
  Jeder Fehler ist eine `FormatException`; ihre Meldung (`message`) beginnt so: bei ungültigem JSON mit `Kein gültiges JSON`; bei gültigem JSON in anderer Form, auch wenn ein Eintrag kein Objekt ist, mit `Erwartet eine Liste von Aufgaben`; bei einem falschen oder fehlenden Feld mit `Aufgabe {n}: Feld {name}`, `n` ihr Platz ab 1, etwa `Aufgabe 2: Feld titel`. Falsch ist: `id` oder `prioritaet` keine ganze Zahl, `prioritaet` nicht von 1 bis 3, `titel` kein Text, leer oder nur Leerzeichen, `erledigt` kein Wahrheitswert, `faellig` kein Tag in der Form `YYYY-MM-DD`, den es im Kalender gibt.

## Datei lib/aufgabe.dart

```dart
/// Eine Aufgabe; sie ändert sich nie.
class Aufgabe {
  const Aufgabe({required this.id, required this.titel, this.erledigt = false, this.faellig, this.prioritaet = 2});

  final int id;
  final String titel;
  final bool erledigt;

  /// Der Tag, an dem sie fällig ist, ohne Uhrzeit; null ohne Termin.
  final DateTime? faellig;

  /// 1 niedrig, 2 normal, 3 hoch.
  final int prioritaet;

  @override
  String toString() => '$id|$titel|$erledigt|$faellig|$prioritaet';
}
```

## Prüfung pruefe.dart

```dart
import 'dart:convert';
import 'dart:io';

import 'lib/aufgabe.dart';
import 'lib/daten/aufgaben_json.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void main() {
  final liste = [
    Aufgabe(id: 1, titel: 'Müll „raus“', faellig: DateTime(2026, 1, 5), prioritaet: 3),
    const Aufgabe(id: 2, titel: 'Milch', erledigt: true),
  ];
  final text = alsJson(liste);
  pruefe(jsonEncode(jsonDecode(text)),
      '{"version":2,"aufgaben":[{"id":1,"titel":"Müll „raus“","erledigt":false,"faellig":"2026-01-05","prioritaet":3},'
      '{"id":2,"titel":"Milch","erledigt":true,"faellig":null,"prioritaet":2}]}', 'alsJson');
  pruefe(text.startsWith('{\n  "version": 2,\n  "aufgaben": [\n    {\n      "id": 1,'), true,
      'alsJson: eingerückt: $text');
  pruefe(ausJson(text), liste, 'hin und zurück');
  pruefe(ausJson(alsJson(const [])), <Aufgabe>[], 'leer hin und zurück');

  const alt = '[{"id": 1, "titel": "Müll", "erledigt": true}, {"id": 5, "titel": "Käse", "farbe": "rot"}]';
  pruefe(ausJson(alt), ['1|Müll|true|null|2', '5|Käse|false|null|2'], 'der alte Stand');

  String mit(String felder) => '{"version": 2, "aufgaben": [{"id": 1, "titel": "A"}, {$felder}]}';
  final kaputt = {
    '{kaputt': 'Kein gültiges JSON', '': 'Kein gültiges JSON',
    '7': 'Erwartet eine Liste von Aufgaben', '{"version": 2}': 'Erwartet eine Liste von Aufgaben',
    '["a"]': 'Erwartet eine Liste von Aufgaben', '{"aufgaben": {}}': 'Erwartet eine Liste von Aufgaben',
    mit('"titel": "B"'): 'Aufgabe 2: Feld id', mit('"id": "2", "titel": "B"'): 'Aufgabe 2: Feld id',
    mit('"id": 2'): 'Aufgabe 2: Feld titel', mit('"id": 2, "titel": "  "'): 'Aufgabe 2: Feld titel',
    mit('"id": 2, "titel": 5'): 'Aufgabe 2: Feld titel',
    mit('"id": 2, "titel": "B", "erledigt": "ja"'): 'Aufgabe 2: Feld erledigt',
    mit('"id": 2, "titel": "B", "faellig": "27.12.2026"'): 'Aufgabe 2: Feld faellig',
    mit('"id": 2, "titel": "B", "faellig": "2026-02-30"'): 'Aufgabe 2: Feld faellig',
    mit('"id": 2, "titel": "B", "faellig": 5'): 'Aufgabe 2: Feld faellig',
    mit('"id": 2, "titel": "B", "prioritaet": 4'): 'Aufgabe 2: Feld prioritaet',
    mit('"id": 2, "titel": "B", "prioritaet": "hoch"'): 'Aufgabe 2: Feld prioritaet',
  };
  kaputt.forEach((roh, anfang) {
    try {
      pruefe(ausJson(roh), 'eine FormatException: $anfang', roh);
    } on FormatException catch (e) {
      if (!e.message.startsWith(anfang)) pruefe(e.message, '$anfang …', roh);
    } catch (e) {
      pruefe('${e.runtimeType}: $e', 'FormatException: $anfang', roh);
    }
  });
  exitCode = fehler == 0 ? 0 : 1;
}
```
