# Gerüst: Ordner, Dateien und Start

## Regel

- Flutter 3.50 mit Dart 3.14. An Paketen gibt es `material_ui` (alles für die Oberfläche) und `shared_preferences`
  (Speicher auf dem Gerät); mehr braucht es nicht. `pubspec.yaml`, `analysis_options.yaml`, `android/` und `web/` hat
  das Kit angelegt: Du änderst sie nicht und rufst nie `flutter pub add`.
- Widgets kommen in jeder Datei aus `import 'package:material_ui/material_ui.dart';`, nie aus
  `package:flutter/material.dart` (Karte `fallen`).
- Die Ordner: `src/main.dart` startet die App. `src/logik/` ist reines Dart ohne Widgets: Klassen, rechnen, prüfen,
  Texte bauen. `src/daten/` liest und schreibt den Speicher. `src/oberflaeche/` hat die Widgets, je Seite eine Datei
  (`ausleihen_seite.dart`) und je größerem Baustein eine (`ausleihen_liste.dart`). Flutter erwartet den Code in
  `lib/`; das ist hier ein Verweis auf `src/`. Geschrieben wird nur in `src/`.
- Wer wen lädt: `oberflaeche/` lädt `daten/` und `logik/`, `daten/` nur `logik/`, `logik/` keins von beiden.
- Eigene Dateien lädt ein relativer Import: aus `oberflaeche/` `import '../logik/ausleihen.dart';`, im selben Ordner
  `import 'fragen.dart';`. Zuerst `dart:`, dann `package:`, dann die eigenen, dazwischen eine Leerzeile.
- `main()` ruft nur `runApp(const App())`; geladen wird in der ersten Seite (Karte `zustand`).
- `App` trägt Titel, Farben und Sprache. Mit `locale`, `supportedLocales` und `GlobalMaterialLocalizations.delegates`
  (aus `material_ui`) sind auch die Texte von Flutter selbst deutsch, etwa im Kalender; ohne sie sind sie englisch.
  `debugShowCheckedModeBanner: false` nimmt das rote Band „DEBUG“ aus der Ecke: Ein Mensch hält es für einen Fehler.
- Jede Seite ist ein `Scaffold` mit `appBar: AppBar(title: const Text('…'))` (vor `AppBar` steht nie `const`) und
  `body: SafeArea(child: …)`, sonst liegt die Leiste des Handys über dem unteren Rand.
- Ausprobiert wird die App mit `python3 team/werkbank/werkbank.py app`: Sie startet auf dem Handy (am Kabel oder
  virtuell), sonst im Browser, immer unter derselben Adresse, damit Gespeichertes bleibt. `r` lädt geänderten Code, `R`
  startet von vorn, Strg+C beendet sie.

## Beispiel

`src/main.dart`: der Start der App
```dart
import 'package:material_ui/material_ui.dart';

import 'oberflaeche/ausleihen_seite.dart';

void main() => runApp(const App());

/// Die App: Titel, Farben, Sprache und die erste Seite.
class App extends StatelessWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
    title: 'Ausleihen',
    debugShowCheckedModeBanner: false,
    theme: ThemeData(colorScheme: ColorScheme.fromSeed(seedColor: Colors.teal)),
    locale: const Locale('de'),
    supportedLocales: const [Locale('de')],
    localizationsDelegates: GlobalMaterialLocalizations.delegates,
    home: const AusleihenSeite(),
  );
}
```

## Nicht so

- Alles in `main.dart`: Die Logik lässt sich dann nur über die App prüfen, und jede Änderung trifft die ganze Datei.
- `void main() async { final liste = await laden(); runApp(App(liste)); }`: Bis geladen ist, bleibt der Bildschirm
  leer, und scheitert das Laden, startet die App gar nicht.
- `var ausleihen = <Ausleihe>[];` außerhalb einer Klasse: Der Zustand gehört in die Seite; so bleibt er von einem Test
  zum nächsten stehen.
- `import 'package:intl/intl.dart';`: Das Paket steht nicht in `pubspec.yaml`; ein Datum baut `datumText` (Karte
  `fallen`).
