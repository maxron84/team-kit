# Weitergeben: kopieren und einfügen

## Regel

- In eine Nachricht oder auf ein anderes Gerät kommt etwas als Text: Ein Knopf kopiert ihn in die Zwischenablage, und
  der Mensch fügt ihn ein, wo er ihn braucht. Das geht auf dem Handy und im Browser ohne ein weiteres Paket. Eine Datei
  öffnen oder ablegen kann die App nicht.
- Kopieren: `await Clipboard.setData(ClipboardData(text: …));` aus `package:flutter/services.dart`, danach eine Meldung.
- Zurück kommt der Text über ein Feld mit mehreren Zeilen (`maxLines: 5`), in das der Mensch ihn einfügt, nie über
  `Clipboard.getData`: Das lässt ein Browser nur mit Erlaubnis zu.
- Der Text ist der aus dem Speicher (`toJson`, `jsonEncode`). Schreiben und Lesen stehen in `logik/`; ist er keine
  Liste, kommt `FormatException` mit einem Satz für den Menschen, und der steht am Feld.
- Ersetzt die eingefügte Liste die alte, bietet die Meldung danach Rückgängig an (Karte `dialoge`).
- Ein Test liest mit `a.kopiert()`, was die App zuletzt kopierte.

## Beispiel

`src/logik/weitergeben.dart`: die Liste als Text und zurück
```dart
import 'dart:convert';

import 'ausleihen.dart';

/// Die Ausleihen als Text zum Kopieren.
String alsText(List<Ausleihe> liste) => jsonEncode([for (final a in liste) a.toJson()]);

/// Die Ausleihen aus einem kopierten Text; wirft FormatException, wenn er keine enthält.
List<Ausleihe> ausText(String text) {
  try {
    return [for (final json in jsonDecode(text) as List) Ausleihe.fromJson(json as Map<String, dynamic>)];
  } on Object {
    throw const FormatException('Das ist keine kopierte Liste.');
  }
}
```

`src/oberflaeche/weitergeben.dart`: zwei Knöpfe für `actions:` in der `AppBar`
```dart
import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

import '../logik/ausleihen.dart';
import '../logik/weitergeben.dart';
import 'fragen.dart';

/// Kopiert die Ausleihen und nimmt kopierte an; [beiEinfuegen] bekommt sie.
class Weitergeben extends StatelessWidget {
  final List<Ausleihe> ausleihen;
  final void Function(List<Ausleihe> neu) beiEinfuegen;

  const Weitergeben({super.key, required this.ausleihen, required this.beiEinfuegen});

  Future<void> _kopieren(BuildContext context) async {
    await Clipboard.setData(ClipboardData(text: alsText(ausleihen)));
    if (context.mounted) melde(context, 'Kopiert. Füg die Liste jetzt auf dem anderen Gerät ein.');
  }

  Future<void> _einfuegen(BuildContext context) async {
    final neu = await showDialog<List<Ausleihe>>(context: context, builder: (_) => const Einfuegen());
    if (neu != null) beiEinfuegen(neu);
  }

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      IconButton(icon: const Icon(Icons.copy), tooltip: 'Liste kopieren', onPressed: () => _kopieren(context)),
      IconButton(icon: const Icon(Icons.paste), tooltip: 'Liste einfügen', onPressed: () => _einfuegen(context)),
    ],
  );
}

/// Der Dialog mit dem Feld für den kopierten Text; er schließt sich mit den Ausleihen darin.
class Einfuegen extends StatefulWidget {
  const Einfuegen({super.key});

  @override
  State<Einfuegen> createState() => _EinfuegenState();
}

class _EinfuegenState extends State<Einfuegen> {
  final _text = TextEditingController();
  String? _fehler;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  void _uebernehmen() {
    try {
      Navigator.pop(context, ausText(_text.text));
    } on FormatException catch (e) {
      setState(() => _fehler = e.message);
    }
  }

  @override
  Widget build(BuildContext context) => AlertDialog(
    scrollable: true,
    title: const Text('Liste einfügen'),
    content: TextField(
      controller: _text,
      maxLines: 5,
      decoration: InputDecoration(labelText: 'Kopierter Text', errorText: _fehler),
    ),
    actions: [
      TextButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
      FilledButton(onPressed: _uebernehmen, child: const Text('Übernehmen')),
    ],
  );
}
```

## Nicht so

- Ein Paket wie `file_picker` oder `share_plus`: „Not found: 'package:file_picker/file_picker.dart'“; es gibt nur, was
  in `pubspec.yaml` steht.
- `File('liste.json')` aus `dart:io`: Im Browser gibt es keine Dateien, und die App stürzt dort ab.
