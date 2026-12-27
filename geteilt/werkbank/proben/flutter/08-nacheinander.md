# Nie zweimal zugleich schreiben
Ziel: lib/daten/schreiber.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/daten/schreiber.dart` an, Dart 3.14 ohne Pakete. Die Klasse `Schreiber` sorgt dafür, dass schnelles Tippen nie zwei Schreibvorgänge zugleich auslöst:

- `Schreiber(this.schreibe)` mit `final Future<void> Function(String stand) schreibe;`.
- `Future<void> speichere(String stand)`:
  - Läuft nichts, ruft sie `schreibe(stand)` sofort auf.
  - Läuft schon ein Schreiben, wartet sie. Kommen in der Zeit weitere Aufrufe, zählt nur der letzte Stand: Nach dem laufenden Schreiben wird genau er geschrieben, die davor fallen weg.
  - Der Future eines Aufrufs endet, sobald sein Stand oder ein neuerer geschrieben ist.
  - Wirft `schreibe` einen Fehler, endet mit ihm jeder Future, der auf dieses Schreiben wartete; der nächste wartende Stand wird trotzdem geschrieben, und ein späterer Aufruf geht wieder.
- `bool get beschaeftigt`: ob gerade geschrieben wird oder ein Stand wartet.

## Prüfung pruefe.dart

```dart
import 'dart:async';
import 'dart:io';

import 'lib/daten/schreiber.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

Future<void> kurz() => Future.delayed(const Duration(milliseconds: 5));

Future<void> main() async {
  final begonnen = <String>[];
  final offen = <Completer<void>>[];
  final schreiber = Schreiber((stand) {
    begonnen.add(stand);
    offen.add(Completer<void>());
    return offen.last.future;
  });
  final fertig = <String>[];
  void ruf(String stand) {
    schreiber.speichere(stand).then((_) => fertig.add(stand), onError: (Object e) => fertig.add('$stand: $e'));
  }

  pruefe(schreiber.beschaeftigt, false, 'am Anfang nicht beschäftigt');
  ruf('A');
  pruefe(begonnen, ['A'], 'der erste Aufruf schreibt sofort');
  pruefe(schreiber.beschaeftigt, true, 'beschäftigt');
  ruf('B');
  ruf('C');
  ruf('D');
  await kurz();
  pruefe(begonnen, ['A'], 'nie zwei zugleich');
  pruefe(fertig, <String>[], 'noch nichts fertig');
  offen[0].complete();
  await kurz();
  pruefe(fertig, ['A'], 'A ist geschrieben, B bis D warten');
  pruefe(begonnen, ['A', 'D'], 'nur der letzte Stand wird geschrieben');
  offen[1].complete();
  await kurz();
  pruefe(fertig.toSet(), {'A', 'B', 'C', 'D'}, 'alle fertig');
  pruefe(schreiber.beschaeftigt, false, 'danach nicht mehr beschäftigt');

  // Ein Fehler trifft nur die, die auf dieses Schreiben warteten.
  fertig.clear();
  begonnen.clear();
  offen.clear();
  ruf('E');
  ruf('F');
  ruf('G');
  offen[0].completeError('kaputt');
  await kurz();
  pruefe(fertig, ['E: kaputt'], 'der Fehler geht an E');
  pruefe(begonnen, ['E', 'G'], 'der wartende Stand wird trotzdem geschrieben');
  offen[1].completeError('auch kaputt');
  await kurz();
  pruefe(fertig.toSet(), {'E: kaputt', 'F: auch kaputt', 'G: auch kaputt'}, 'F und G warteten auf G');
  pruefe(schreiber.beschaeftigt, false, 'nach dem Fehler frei');
  ruf('H');
  offen[2].complete();
  await kurz();
  pruefe(fertig.last, 'H', 'danach geht es wieder');

  // Wer auf ein Schreiben wartet, wartet nicht auch noch auf das nächste.
  fertig.clear();
  begonnen.clear();
  offen.clear();
  ruf('I');
  ruf('J');
  offen[0].complete();
  await kurz();
  ruf('K');
  offen[1].complete();
  await kurz();
  pruefe(fertig, ['I', 'J'], 'J ist geschrieben, K läuft noch');
  ruf('L');
  offen[2].completeError('kaputt');
  await kurz();
  pruefe(fertig, ['I', 'J', 'K: kaputt'], 'der Fehler geht an K, L läuft noch');
  offen[3].complete();
  await kurz();
  pruefe(fertig, ['I', 'J', 'K: kaputt', 'L'], 'L ist geschrieben');
  pruefe(begonnen, ['I', 'J', 'K', 'L'], 'jeder Stand einmal');

  // Wirft schreibe sofort statt im Future, geht auch das an den Aufrufer.
  final sofort = Schreiber((stand) => throw 'sofort');
  Object? gesehen;
  await sofort.speichere('X').catchError((Object e) => gesehen = e);
  pruefe(gesehen, 'sofort', 'ein Fehler ohne Future');
  pruefe(sofort.beschaeftigt, false, 'danach frei');
  exitCode = fehler == 0 ? 0 : 1;
}
```
