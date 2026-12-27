# Eine ganze App mit einer Seite
Ziel: lib/main.dart
Befehl: flutter --no-version-check pub get --offline > /dev/null && flutter --no-version-check test --no-pub test/main_test.dart

## Auftrag

Lege `lib/main.dart` an, Flutter 3.50 mit dem Paket `material_ui`: Die Widgets von Material kommen aus `import 'package:material_ui/material_ui.dart';`. `main()` startet `const AufgabenApp()`, eine `MaterialApp` mit dem Titel `Aufgaben`. Ihre eine Seite ist ein `Scaffold`, in der `AppBar` steht `Aufgaben`. Die Aufgaben leben nur im Speicher; am Anfang gibt es keine.

- Oben auf der Seite stehen ein `TextField` mit der Beschriftung `Neue Aufgabe` und ein Knopf mit dem Text `Hinzufügen`. Er hängt den Text ohne Leerzeichen am Rand als neue, offene Aufgabe hinten an und leert das Feld. Ist der Text leer, ändert er nichts.
- Darunter steht, wie viele es gibt: `Noch keine Aufgaben` oder etwa `2 offen, 1 erledigt`.
- Darunter stehen die Aufgaben, je eine Zeile mit einer `Checkbox`, dem Titel und einem `IconButton` mit dem `tooltip` `Löschen`. Die `Checkbox` schaltet zwischen offen und erledigt um. Auch viele Aufgaben passen auf die Seite, sie scrollt dann.
- `Löschen` fragt zuerst in einem `AlertDialog`: Titel `Aufgabe löschen?`, darunter der Titel der Aufgabe, dazu die Knöpfe `Abbrechen` und `Löschen`. Nur `Löschen` im Dialog löscht, und genau diese Aufgabe, auch wenn zwei denselben Titel haben.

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

## Prüfung test/main_test.dart

```dart
import 'package:aufgaben/main.dart' as app;
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  Future<void> anlegen(WidgetTester tester, List<String> titel) async {
    for (final t in titel) {
      await tester.enterText(find.byType(TextField), t);
      await tester.tap(find.text('Hinzufügen'));
      await tester.pumpAndSettle();
    }
  }

  List<bool?> haken(WidgetTester tester) =>
      [for (final c in tester.widgetList<Checkbox>(find.byType(Checkbox))) c.value];

  testWidgets('leer am Anfang', (tester) async {
    app.main();
    await tester.pumpAndSettle();
    expect(find.widgetWithText(AppBar, 'Aufgaben'), findsOneWidget);
    expect(find.text('Noch keine Aufgaben'), findsOneWidget);
    expect(find.byType(Checkbox), findsNothing);
  });

  testWidgets('anlegen und abhaken', (tester) async {
    await tester.pumpWidget(const app.AufgabenApp());
    await anlegen(tester, ['Milch', '  Müll raus ', '   ']);
    expect(find.text('Müll raus'), findsOneWidget);
    expect(tester.widget<EditableText>(find.byType(EditableText)).controller.text.trim(), '');
    expect(haken(tester), [false, false], reason: 'ein leerer Titel legt nichts an');
    expect(find.text('2 offen, 0 erledigt'), findsOneWidget);
    await tester.tap(find.byType(Checkbox).first);
    await tester.pumpAndSettle();
    expect(haken(tester), [true, false]);
    expect(find.text('1 offen, 1 erledigt'), findsOneWidget);
    await tester.tap(find.byType(Checkbox).first);
    await tester.pumpAndSettle();
    expect(find.text('2 offen, 0 erledigt'), findsOneWidget);
  });

  testWidgets('löschen fragt nach', (tester) async {
    await tester.pumpWidget(const app.AufgabenApp());
    await anlegen(tester, ['Milch', 'Milch', 'Käse']);
    await tester.tap(find.byType(Checkbox).at(1));
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Löschen').at(1));
    await tester.pumpAndSettle();
    expect(find.text('Aufgabe löschen?'), findsOneWidget);
    expect(find.descendant(of: find.byType(AlertDialog), matching: find.text('Milch')), findsOneWidget);
    await tester.tap(find.text('Abbrechen'));
    await tester.pumpAndSettle();
    expect(find.byType(AlertDialog), findsNothing);
    expect(haken(tester), [false, true, false], reason: 'Abbrechen löscht nichts');
    await tester.tap(find.byTooltip('Löschen').at(1));
    await tester.pumpAndSettle();
    await tester.tap(find.descendant(of: find.byType(AlertDialog), matching: find.text('Löschen')));
    await tester.pumpAndSettle();
    expect(haken(tester), [false, false], reason: 'die zweite Milch, die erledigte, ist weg');
    expect(find.text('Milch'), findsOneWidget);
    expect(find.text('2 offen, 0 erledigt'), findsOneWidget);
  });

  testWidgets('viele Aufgaben scrollen', (tester) async {
    await tester.pumpWidget(const app.AufgabenApp());
    await anlegen(tester, [for (var i = 1; i <= 25; i++) 'Aufgabe $i']);
    expect(tester.takeException(), isNull, reason: 'kein Überlauf');
    final seite = find.byWidgetPredicate((w) => w is Scrollable && w.axisDirection == AxisDirection.down);
    await tester.scrollUntilVisible(find.text('Aufgabe 25'), 300, scrollable: seite.first);
    expect(find.text('Aufgabe 25'), findsOneWidget);
  });
}
```
