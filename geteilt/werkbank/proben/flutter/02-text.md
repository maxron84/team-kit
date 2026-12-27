# Texte mit Umlauten kürzen und sortieren
Ziel: lib/logik/text.dart
Befehl: dart pruefe.dart

## Auftrag

Lege `lib/logik/text.dart` an, Dart 3.14 ohne Pakete, nur mit der Standardbibliothek. Die Datei trägt drei Funktionen oberster Ebene:

- `String kuerze(String text, int laenge)`: Hat `text` höchstens `laenge` Zeichen, kommt er unverändert zurück. Sonst kommen die ersten `laenge - 1` Zeichen, davon Leerzeichen am Ende weg, und dahinter `…`. Ein Zeichen ist ein Unicode-Zeichen: `ü` und `😀` zählen je als eins und werden nie zerteilt. Ist `laenge` kleiner als 1, wirft sie einen `ArgumentError`.
- `List<String> sortiert(List<String> texte)` liefert eine neue Liste, sortiert ohne Rücksicht auf Groß- und Kleinschreibung, `ä` wie `a`, `ö` wie `o`, `ü` wie `u` und `ß` wie `ss`. Sind zwei Texte danach gleich, bleiben sie in der Folge, in der sie kamen, auch in einer langen Liste. Die Liste `texte` bleibt, wie sie war.
- `String mitGrossemAnfang(String text)`: der erste Buchstabe groß, der Rest unverändert (`äpfel kaufen` ergibt `Äpfel kaufen`); ein leerer Text bleibt leer.

## Prüfung pruefe.dart

```dart
import 'dart:io';

import 'lib/logik/text.dart';

int fehler = 0;

void pruefe(Object? ist, Object? soll, String was) {
  if ('$ist' != '$soll') {
    stderr.writeln('FEHLER: $was: „$ist“, erwartet „$soll“');
    fehler++;
  }
}

void main() {
  pruefe(kuerze('Müll', 4), 'Müll', 'kuerze: genau lang genug');
  pruefe(kuerze('Müll rausbringen', 5), 'Müll…', 'kuerze: Leerzeichen vor dem Schnitt weg');
  pruefe(kuerze('Müll rausbringen', 7), 'Müll r…', 'kuerze: gekürzt');
  pruefe(kuerze('😀😀😀', 3), '😀😀😀', 'kuerze: ein Emoji zählt als ein Zeichen');
  pruefe(kuerze('😀😀😀😀', 3), '😀😀…', 'kuerze: ein Emoji bleibt ganz');
  pruefe(kuerze('', 1), '', 'kuerze: leer');
  pruefe(kuerze('ab', 1), '…', 'kuerze: Länge 1');
  try {
    pruefe(kuerze('ab', 0), 'ein ArgumentError', 'kuerze: Länge 0');
  } on ArgumentError {
    // so ist es verlangt
  }

  final texte = ['Zebra', 'Äpfel', 'apfel', 'Öl', 'oben', 'Straße', 'Strasse', 'über', 'Uhr'];
  pruefe(sortiert(texte), ['Äpfel', 'apfel', 'oben', 'Öl', 'Straße', 'Strasse', 'über', 'Uhr', 'Zebra'], 'sortiert');
  pruefe(texte.first, 'Zebra', 'sortiert: die Liste, die kam, bleibt');
  pruefe(sortiert(const []), <String>[], 'sortiert: leer');
  // Sechzig Texte, die alle gleich zählen: Ihre Folge bleibt.
  const gleiche = ['Bär', 'BAR', 'bar', 'bär', 'Bar', 'BÄR'];
  final lang = [for (var i = 0; i < 60; i++) gleiche[(i * 7) % 6]];
  pruefe(sortiert(lang), lang, 'sortiert: Gleiche bleiben in ihrer Folge');

  pruefe(mitGrossemAnfang('äpfel kaufen'), 'Äpfel kaufen', 'mitGrossemAnfang');
  pruefe(mitGrossemAnfang('Milch HOLEN'), 'Milch HOLEN', 'mitGrossemAnfang: Rest unverändert');
  pruefe(mitGrossemAnfang(''), '', 'mitGrossemAnfang: leer');
  exitCode = fehler == 0 ? 0 : 1;
}
```
