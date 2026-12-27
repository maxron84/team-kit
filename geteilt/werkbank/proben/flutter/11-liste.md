# Eine Liste als Widget
Ziel: lib/aufgaben_liste.dart
Befehl: flutter --no-version-check pub get --offline > /dev/null && flutter --no-version-check test --no-pub test/aufgaben_liste_test.dart

## Auftrag

Lege `lib/aufgaben_liste.dart` an, Flutter 3.50 mit dem Paket `material_ui`: Die Widgets von Material kommen aus `import 'package:material_ui/material_ui.dart';`, dazu `import 'aufgabe.dart';` (die Datei gibt es, unten).

`AufgabenListe` ist ein `StatelessWidget` mit `const AufgabenListe({super.key, required this.aufgaben, required this.beimAbhaken})`, `final List<Aufgabe> aufgaben;` und `final void Function(Aufgabe aufgabe) beimAbhaken;`. Sie steht als `body` in einem `Scaffold`.

- Ohne Aufgaben zeigt sie in der Mitte den Text `Noch keine Aufgaben.`
- Sonst zeigt sie je Aufgabe eine Zeile `CheckboxListTile` in einer Liste, die scrollt, auch bei hundert Aufgaben: als Titel den Titel, der Haken ist `erledigt`. Bei einer erledigten ist der Titel durchgestrichen (`TextDecoration.lineThrough`), bei einer offenen nicht.
- Hat eine Aufgabe einen Termin, steht unter dem Titel `fällig am {TT.MM.JJJJ}`, etwa `fällig am 05.01.2027`; ohne Termin steht dort nichts.
- Ein Tipp auf die Zeile oder den Haken ruft `beimAbhaken` mit dieser Aufgabe auf; die Liste ändert selbst nichts.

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

## Datei lib/aufgabe.dart

```dart
/// Eine Aufgabe; sie ändert sich nie.
class Aufgabe {
  const Aufgabe({required this.id, required this.titel, this.erledigt = false, this.faellig});

  final int id;
  final String titel;
  final bool erledigt;
  final DateTime? faellig;
}
```

## Prüfung test/aufgaben_liste_test.dart

```dart
import 'package:aufgaben/aufgabe.dart';
import 'package:aufgaben/aufgaben_liste.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  Future<List<int>> zeige(WidgetTester tester, List<Aufgabe> aufgaben) async {
    final getippt = <int>[];
    await tester.pumpWidget(MaterialApp(
        home: Scaffold(body: AufgabenListe(aufgaben: aufgaben, beimAbhaken: (a) => getippt.add(a.id)))));
    return getippt;
  }

  TextDecoration? strich(WidgetTester tester, String titel) =>
      tester.renderObject<RenderParagraph>(find.text(titel)).text.style?.decoration;

  testWidgets('ohne Aufgaben', (tester) async {
    await zeige(tester, const []);
    expect(find.text('Noch keine Aufgaben.'), findsOneWidget);
    expect(find.byType(CheckboxListTile), findsNothing);
  });

  testWidgets('offen und erledigt', (tester) async {
    await zeige(tester, const [Aufgabe(id: 1, titel: 'Milch'), Aufgabe(id: 2, titel: 'Müll', erledigt: true)]);
    expect(find.text('Noch keine Aufgaben.'), findsNothing);
    final zeilen = tester.widgetList<CheckboxListTile>(find.byType(CheckboxListTile)).toList();
    expect([for (final z in zeilen) z.value], [false, true], reason: 'der Haken ist erledigt');
    expect(strich(tester, 'Müll'), TextDecoration.lineThrough, reason: 'erledigt ist durchgestrichen');
    expect(strich(tester, 'Milch'), isNot(TextDecoration.lineThrough), reason: 'offen ist nicht durchgestrichen');
  });

  testWidgets('der Termin', (tester) async {
    final milch = Aufgabe(id: 1, titel: 'Milch', faellig: DateTime(2027, 1, 5));
    await zeige(tester, [milch, const Aufgabe(id: 2, titel: 'Müll')]);
    expect(find.text('fällig am 05.01.2027'), findsOneWidget);
    expect(find.textContaining('fällig'), findsOneWidget, reason: 'ohne Termin steht nichts da');
  });

  testWidgets('ein Tipp meldet die Aufgabe', (tester) async {
    final getippt = await zeige(tester, const [Aufgabe(id: 7, titel: 'Milch'), Aufgabe(id: 8, titel: 'Müll')]);
    await tester.tap(find.text('Müll'));
    await tester.tap(find.byType(Checkbox).first);
    await tester.pump();
    expect(getippt, [8, 7]);
    expect(tester.widgetList<Checkbox>(find.byType(Checkbox)).map((c) => c.value), [false, false],
        reason: 'die Liste ändert selbst nichts');
  });

  testWidgets('hundert Aufgaben scrollen', (tester) async {
    await zeige(tester, [for (var i = 1; i <= 100; i++) Aufgabe(id: i, titel: 'Aufgabe $i')]);
    expect(tester.takeException(), isNull);
    await tester.scrollUntilVisible(find.text('Aufgabe 100'), 400);
    expect(find.text('Aufgabe 100'), findsOneWidget);
  });
}
```
