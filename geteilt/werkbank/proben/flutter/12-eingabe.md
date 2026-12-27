# Ein Textfeld mit Knopf
Ziel: lib/neue_aufgabe.dart
Befehl: flutter --no-version-check pub get --offline > /dev/null && flutter --no-version-check test --no-pub test/neue_aufgabe_test.dart

## Auftrag

Lege `lib/neue_aufgabe.dart` an, Flutter 3.50 mit dem Paket `material_ui`: Die Widgets von Material kommen aus `import 'package:material_ui/material_ui.dart';`.

`NeueAufgabe` ist ein `StatefulWidget` mit `const NeueAufgabe({super.key, required this.beimAnlegen})` und `final void Function(String titel) beimAnlegen;`: ein `TextField` mit der Beschriftung (`labelText`) `Neue Aufgabe` und rechts daneben ein `FilledButton` mit dem Text `Hinzufügen`.

- Der Knopf und die Eingabetaste im Feld tun dasselbe: Sie rufen `beimAnlegen` mit dem Text ohne Leerzeichen am Rand auf und leeren danach das Feld.
- Ist der Text leer oder nur Leerzeichen, rufen sie nichts auf; unter dem Feld steht dann als Fehler (`errorText`) `Bitte gib einen Titel ein.`
- Der Fehler verschwindet, sobald jemand etwas in das Feld tippt.
- Nach dem Anlegen bleibt der Cursor im Feld, damit man gleich weitertippen kann.
- Der `TextEditingController` und der `FocusNode` werden mit dem Widget weggeräumt.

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

## Prüfung test/neue_aufgabe_test.dart

```dart
import 'package:aufgaben/neue_aufgabe.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  Future<List<String>> zeige(WidgetTester tester) async {
    final angelegt = <String>[];
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: NeueAufgabe(beimAnlegen: angelegt.add))));
    return angelegt;
  }

  String feld(WidgetTester tester) => tester.widget<EditableText>(find.byType(EditableText)).controller.text;
  bool imFeld(WidgetTester tester) => tester.widget<EditableText>(find.byType(EditableText)).focusNode.hasFocus;
  const fehler = 'Bitte gib einen Titel ein.';

  testWidgets('der Knopf legt an und leert das Feld', (tester) async {
    final angelegt = await zeige(tester);
    expect(find.text('Neue Aufgabe'), findsOneWidget);
    await tester.enterText(find.byType(TextField), '  Müll raus ');
    await tester.tap(find.widgetWithText(FilledButton, 'Hinzufügen'));
    await tester.pumpAndSettle();
    expect(angelegt, ['Müll raus']);
    expect(feld(tester), '', reason: 'das Feld ist danach leer');
    expect(imFeld(tester), isTrue, reason: 'der Cursor bleibt im Feld');
    expect(find.text(fehler), findsNothing);
  });

  testWidgets('die Eingabetaste tut dasselbe', (tester) async {
    final angelegt = await zeige(tester);
    for (final titel in ['Milch', 'Käse']) {
      await tester.enterText(find.byType(TextField), titel);
      await tester.testTextInput.receiveAction(TextInputAction.done);
      await tester.pumpAndSettle();
      expect(feld(tester), '');
      expect(imFeld(tester), isTrue, reason: 'der Cursor bleibt im Feld');
    }
    expect(angelegt, ['Milch', 'Käse']);
  });

  testWidgets('leer geht nicht', (tester) async {
    final angelegt = await zeige(tester);
    await tester.tap(find.text('Hinzufügen'));
    await tester.pumpAndSettle();
    expect(find.text(fehler), findsOneWidget);
    await tester.enterText(find.byType(TextField), '   ');
    await tester.tap(find.text('Hinzufügen'));
    await tester.pumpAndSettle();
    expect(find.text(fehler), findsOneWidget);
    expect(angelegt, isEmpty);
    await tester.enterText(find.byType(TextField), 'M');
    await tester.pumpAndSettle();
    expect(find.text(fehler), findsNothing, reason: 'der Fehler geht beim Tippen weg');
  });

  testWidgets('Controller und FocusNode werden weggeräumt', (tester) async {
    await zeige(tester);
    final text = tester.widget<EditableText>(find.byType(EditableText));
    await tester.pumpWidget(const SizedBox());
    expect(() => text.controller.addListener(() {}), throwsFlutterError, reason: 'der Controller lebt noch');
    expect(() => text.focusNode.addListener(() {}), throwsFlutterError, reason: 'der FocusNode lebt noch');
  });
}
```
