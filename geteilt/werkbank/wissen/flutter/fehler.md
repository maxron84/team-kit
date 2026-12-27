# Fehler und Meldungen

## Regel

- Die Regeln stehen in `logik/`: Eine Funktion prüft zuerst alles und wirft, bevor sich etwas ändert. Die Seite prüft
  nicht noch einmal, sie fängt.
- Was geworfen wird: `ArgumentError('…')` für einen Wert, der nicht sein darf (leer, zu lang);
  `RangeError.range(index, 0, liste.length - 1)` für eine Stelle, die es nicht gibt; `FormatException('…')` für einen
  Text, der sich nicht lesen lässt; `StateError('…')`, wenn der Aufruf gerade nicht passt. Nennt der Auftrag eine
  Ausnahme, dann genau die.
- Trifft es eine Eingabe, ist die Meldung ein ganzer Satz für den Menschen, was er tun kann: „Bitte einen Titel
  eingeben.“
- Gefangen wird in der Seite, und nur die Art, die man erwartet: `on ArgumentError catch (e)`. `'${e.message}'` ist der
  Satz allein, `'$e'` hätte „Invalid argument(s):“ davor. Er steht am Feld (`errorText`, Karte `eingaben`), sonst in
  einer `SnackBar` (Karte `dialoge`); was der Mensch schrieb, bleibt stehen.
- `try` fängt einen Fehler aus einer `async`-Funktion nur, wenn davor `await` steht.
- Text zu Zahl: `int.tryParse(text)` liefert `null`, wenn es keine ist; `int.parse` wirft.

## Beispiel

`src/logik/eingabe.dart`: was ein Mensch eintippt, geprüft
```dart
import 'ausleihen.dart';
import 'datum.dart';

const titelLaenge = 60;

/// Eine neue Ausleihe aus dem Text im Feld. ArgumentError mit einem Satz für den Menschen, wenn er nicht passt.
Ausleihe neueAusleihe(String text, DateTime bis, {Art art = Art.buch}) {
  final titel = text.trim();
  if (titel.isEmpty) throw ArgumentError('Bitte einen Titel eingeben.');
  if (titel.length > titelLaenge) throw ArgumentError('Höchstens $titelLaenge Zeichen.');
  return Ausleihe(titel: titel, bis: tagVon(bis), art: art);
}

/// Wie viele Tage im Text stehen: ' 14 ' sind 14. FormatException, wenn er keine ganze Zahl über null ist.
int tageAus(String text) {
  final tage = int.tryParse(text.trim());
  if (tage == null || tage < 1) throw FormatException('Keine Zahl von Tagen: $text');
  return tage;
}
```

So zeigt die Seite den Satz am Feld, in ihrer `State`-Klasse:
```dart
void _speichern() {
  try {
    final neu = neueAusleihe(_titel.text, _bis, art: _art);
    Navigator.pop(context, neu);
  } on ArgumentError catch (e) {
    setState(() => _fehler = '${e.message}');
  }
}
```

## Nicht so

- `try { speichern(liste); } on Exception { … }` ohne `await`: fängt nichts, der Fehler geht an der Seite vorbei.
- `catch (_) {}` oder nur `print(e)`: Der Mensch hält für gespeichert, was verloren ist.
- `throw 'Kein Titel';`, `throw Exception('…')`: Niemand kann es gezielt fangen.
- `throw ArgumentError.message('…')`: So einen Konstruktor gibt es nicht; `ArgumentError('…')`.
- `assert(titel.isNotEmpty);` als Prüfung: In der fertigen App läuft kein `assert`.
