# Speichern auf dem Gerät

## Regel

- Gespeichert wird mit `SharedPreferencesAsync` aus dem Paket `shared_preferences`, nur in `src/daten/`: je Sache eine
  Datei mit `speichern(…)` und `laden()`. Kein Widget ruft den Speicher selbst.
- Eine Liste liegt unter einem Schlüssel als ein Text: hin mit `toJson()` je Eintrag und `jsonEncode`, zurück mit
  `jsonDecode(text) as List` und `fromJson` je Eintrag.
- Jeder Aufruf liefert ein `Future`: warte mit `await` oder gib es zurück.
- Gespeichert wird nach jeder Änderung, nicht beim Schließen: Das Handy beendet Apps ohne Vorwarnung.
- `getString` liefert `null`, wenn noch nie gespeichert wurde: Das ist die leere Liste, kein Fehler.
- Ein neues Feld fehlt in allem, was schon auf dem Handy liegt. `fromJson` liest es darum mit Vorgabe:
  `json['verlaengert'] as int? ?? 0`.
- Schlüssel und die Namen eines `enum` heißen für immer so, wie sie zuerst gespeichert wurden.
- JSON kennt kein Datum: hin mit `toIso8601String()`, zurück mit `DateTime.parse`. Darf es fehlen:
  `'gelesen': gelesen?.toIso8601String()` und zurück
  `gelesen: json['gelesen'] == null ? null : DateTime.parse(json['gelesen'] as String)`.
- Eine Kommazahl liest `(json['preis'] as num).toDouble()`: Aus `3` macht `jsonDecode` ein int.
- Unlesbares nie überschreiben: unter einem zweiten Schlüssel aufheben, dann `FormatException` werfen. Die Seite sagt es
  dem Menschen und beginnt leer; eintragen kann er weiter.

## Beispiel

`src/daten/speicher.dart`: die Ausleihen auf dem Gerät
```dart
import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../logik/ausleihen.dart';

const schluessel = 'ausleihen';

/// Speichert alle Ausleihen auf dem Gerät.
Future<void> speichern(List<Ausleihe> liste) =>
    SharedPreferencesAsync().setString(schluessel, jsonEncode([for (final a in liste) a.toJson()]));

/// Die gespeicherten Ausleihen; leer, wenn es noch keine gibt. Lassen sie sich nicht lesen, bleiben sie unter
/// 'ausleihen.defekt' liegen, und es kommt FormatException mit einem Satz für den Menschen.
Future<List<Ausleihe>> laden() async {
  final speicher = SharedPreferencesAsync();
  final text = await speicher.getString(schluessel);
  if (text == null) return [];
  try {
    return [for (final json in jsonDecode(text) as List) Ausleihe.fromJson(json as Map<String, dynamic>)];
  } on Object {
    await speicher.setString('$schluessel.defekt', text);
    throw const FormatException('Die gespeicherten Ausleihen sind nicht lesbar.');
  }
}
```

## Nicht so

- `json['verlaengert'] as int` für ein neues Feld: „type 'Null' is not a subtype of type 'int'“; nach dem Update sind
  die Daten des Menschen für die App unlesbar.
- `jsonDecode(text) as List<Map<String, dynamic>>`: ein TypeError; die Einträge wandelst du einzeln um.
- `await SharedPreferences.getInstance()`: die alte Schnittstelle; was sie ablegt, findet `SharedPreferencesAsync` auf
  Android nicht.
- `catch (_) { return []; }`: Die nächste Änderung überschreibt alles, was der Mensch hatte.
