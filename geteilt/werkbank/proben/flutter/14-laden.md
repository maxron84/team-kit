# Laden und Speichern mit Anzeige
Ziel: lib/notizen_seite.dart
Befehl: flutter --no-version-check pub get --offline > /dev/null && flutter --no-version-check test --no-pub test/notizen_seite_test.dart

## Auftrag

Lege `lib/notizen_seite.dart` an, Flutter 3.50 mit dem Paket `material_ui`: Die Widgets von Material kommen aus `import 'package:material_ui/material_ui.dart';`, dazu `import 'speicher.dart';` (die Datei gibt es, unten).

`NotizenSeite` ist ein `StatefulWidget` mit `const NotizenSeite({super.key, required this.speicher})` und `final Speicher speicher;`, ein `Scaffold` mit `Notizen` in der `AppBar`. Sie steht als `home` in einer `MaterialApp`.

- Beim ersten Anzeigen lädt sie einmal mit `speicher.laden()`. Bis das fertig ist, zeigt sie nur einen `CircularProgressIndicator`.
- Geht das Laden schief, stehen da `Die Notizen ließen sich nicht laden.` und ein Knopf `Erneut versuchen`; er lädt noch einmal, mit derselben Anzeige.
- Sonst stehen da ein `TextField` mit der Beschriftung `Neue Notiz`, ein Knopf `Hinzufügen` und darunter je Notiz ihr Text, in der Folge des Speichers.
- `Hinzufügen` hängt den Text ohne Leerzeichen am Rand hinten an, leert das Feld, zeigt die Notiz sofort und ruft `speicher.speichern` mit allen Texten auf. Ein leerer Text tut nichts.
- Geht das Speichern schief, zeigt eine `SnackBar` `Nicht gespeichert.`; die Notiz bleibt in der Liste.
- Verlässt jemand die Seite, während noch geladen oder gespeichert wird, passiert danach nichts mehr, auch kein Fehler.

## Datei pubspec.yaml

```yaml
name: aufgaben
publish_to: none
environment:
  sdk: ^3.8.0
dependencies:
  flutter:
    sdk: flutter
  material_ui: ^1.1.0
dev_dependencies:
  flutter_test:
    sdk: flutter
flutter:
  uses-material-design: true
```

## Datei lib/speicher.dart

```dart
/// Wo die Titel liegen; die Seite bekommt ihn hineingereicht, ein Test reicht einen eigenen.
abstract interface class Speicher {
  /// Alle Titel; wirft, wenn sie nicht lesbar sind.
  Future<List<String>> laden();

  /// Schreibt alle Titel; wirft, wenn es nicht geht.
  Future<void> speichern(List<String> titel);
}
```

## Prüfung test/notizen_seite_test.dart

```dart
import 'dart:async';

import 'package:aufgaben/notizen_seite.dart';
import 'package:aufgaben/speicher.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';

class Attrappe implements Speicher {
  final laedt = <Completer<List<String>>>[];
  final schreibt = <Completer<void>>[];
  final gespeichert = <List<String>>[];

  @override
  Future<List<String>> laden() {
    laedt.add(Completer());
    return laedt.last.future;
  }

  @override
  Future<void> speichern(List<String> titel) {
    gespeichert.add([...titel]);
    schreibt.add(Completer());
    return schreibt.last.future;
  }
}

void main() {
  Future<Attrappe> zeige(WidgetTester tester, [List<String>? titel]) async {
    final speicher = Attrappe();
    await tester.pumpWidget(MaterialApp(home: NotizenSeite(speicher: speicher)));
    if (titel != null) {
      speicher.laedt.single.complete(titel);
      await tester.pumpAndSettle();
    }
    return speicher;
  }

  Future<void> anlegen(WidgetTester tester, String text) async {
    await tester.enterText(find.byType(TextField), text);
    await tester.tap(find.text('Hinzufügen'));
    await tester.pump();
  }

  testWidgets('erst die Anzeige, dann die Notizen', (tester) async {
    final speicher = await zeige(tester);
    expect(find.byType(CircularProgressIndicator), findsOneWidget);
    expect(find.byType(TextField), findsNothing, reason: 'beim Laden nur die Anzeige');
    await tester.pump(const Duration(seconds: 1));
    speicher.laedt.single.complete(['Milch', 'Müll']);
    await tester.pumpAndSettle();
    expect(find.byType(CircularProgressIndicator), findsNothing);
    expect(find.widgetWithText(AppBar, 'Notizen'), findsOneWidget);
    expect(tester.getTopLeft(find.text('Milch')).dy, lessThan(tester.getTopLeft(find.text('Müll')).dy));
    expect(speicher.laedt, hasLength(1), reason: 'geladen wird einmal');
  });

  testWidgets('Laden geht schief und geht dann doch', (tester) async {
    final speicher = await zeige(tester);
    speicher.laedt.single.completeError(StateError('weg'));
    await tester.pumpAndSettle();
    expect(find.text('Die Notizen ließen sich nicht laden.'), findsOneWidget);
    expect(find.byType(TextField), findsNothing);
    await tester.tap(find.text('Erneut versuchen'));
    await tester.pump();
    expect(find.byType(CircularProgressIndicator), findsOneWidget);
    expect(find.text('Die Notizen ließen sich nicht laden.'), findsNothing);
    speicher.laedt.last.complete(['Milch']);
    await tester.pumpAndSettle();
    expect(find.text('Milch'), findsOneWidget);
    expect(speicher.laedt, hasLength(2));
  });

  testWidgets('anlegen speichert alle', (tester) async {
    final speicher = await zeige(tester, const ['Milch']); // const: die Liste des Speichers darf niemand ändern
    await anlegen(tester, '  Müll ');
    expect(find.text('Müll'), findsOneWidget, reason: 'sofort da, noch vor dem Speichern');
    expect(speicher.gespeichert, [['Milch', 'Müll']]);
    speicher.schreibt.single.complete();
    await tester.pumpAndSettle();
    await anlegen(tester, '   ');
    expect(speicher.gespeichert, hasLength(1), reason: 'leer speichert nichts');
    expect(find.byType(SnackBar), findsNothing);
  });

  testWidgets('Speichern geht schief', (tester) async {
    final speicher = await zeige(tester, []);
    await anlegen(tester, 'Käse');
    speicher.schreibt.single.completeError(StateError('voll'));
    await tester.pumpAndSettle();
    expect(find.widgetWithText(SnackBar, 'Nicht gespeichert.'), findsOneWidget);
    expect(find.text('Käse'), findsOneWidget, reason: 'die Notiz bleibt');
  });

  testWidgets('die Seite ist schon weg', (tester) async {
    var speicher = await zeige(tester);
    await tester.pumpWidget(const SizedBox());
    speicher.laedt.single.complete(['Milch']);
    await tester.pump();
    expect(tester.takeException(), isNull, reason: 'nach dem Laden');
    speicher = await zeige(tester);
    await tester.pumpWidget(const SizedBox());
    speicher.laedt.single.completeError(StateError('weg'));
    await tester.pump();
    expect(tester.takeException(), isNull, reason: 'nach dem Fehler beim Laden');
    speicher = await zeige(tester, []);
    await anlegen(tester, 'Käse');
    await tester.pumpWidget(const SizedBox());
    speicher.schreibt.single.completeError(StateError('voll'));
    await tester.pump();
    expect(tester.takeException(), isNull, reason: 'nach dem Fehler beim Speichern');
  });
}
```
