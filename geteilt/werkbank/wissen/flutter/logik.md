# Logik: Klassen und Listen in reinem Dart

## Regel

- Eine Datei in `src/logik/` lädt nur `dart:` und andere aus `logik/`, nie Flutter. Was rechnet, prüft oder einen Text
  baut, steht hier als Funktion, nicht im Widget; ein Test ruft es ohne App auf.
- Eine Sache ist eine Klasse, die sich nie ändert: alle Felder `final`, ein `const`-Konstruktor mit benannten
  Parametern, `required` für Pflichtfelder, sonst eine Vorgabe. Ändern heißt: `copyWith` liefert eine neue.
- Was fehlen darf, hat ein `?` am Typ: `final DateTime? bis;`. `copyWith(bis: null)` leert es nicht; dafür gibt es
  eine eigene Methode `ohneBis()`.
- Eine feste Auswahl ist ein `enum`; ihr Text für Menschen steht am Wert.
- Was gespeichert wird, hat `toJson` und `fromJson` (Karte `speicher`). Ein Tag ohne Uhrzeit geht immer durch `tagVon`
  (Karte `fallen`).
- Eine Funktion bekommt eine Liste und liefert eine neue: `[...liste, neu]`, `[for (final a in liste) if (…) a]`,
  `[...liste]..removeAt(index)`, mit der Stelle `for (final (i, a) in liste.indexed)`.
- `sort` ordnet die Liste selbst, darum `[...liste]..sort(…)`. In einer langen Liste tauschen Gleiche dabei die Plätze,
  in einer kurzen merkt es kein Test: Vergleiche ein zweites Merkmal (`_reihenfolge`) oder, soll die bisherige
  Reihenfolge bleiben, die Stelle (`nachRueckgabe`).
- Den Tag von heute bekommt eine Funktion als Argument (`DateTime heute`), damit ein Test ihn wählen kann.

## Beispiel

`src/logik/ausleihen.dart`: was ausgeliehen ist
```dart
import 'datum.dart';
import 'sortierung.dart';

/// Was man in der Bücherei ausleiht; text ist der Name für Menschen.
enum Art {
  buch('Buch'),
  film('Film'),
  spiel('Spiel');

  const Art(this.text);
  final String text;
}

/// Eine Ausleihe; sie ändert sich nie, copyWith liefert eine neue.
class Ausleihe {
  final String titel;
  final DateTime bis;
  final Art art;
  final int verlaengert;

  const Ausleihe({required this.titel, required this.bis, this.art = Art.buch, this.verlaengert = 0});

  /// Aus den gespeicherten Daten; art und verlaengert fehlen in alten.
  factory Ausleihe.fromJson(Map<String, dynamic> json) => Ausleihe(
    titel: json['titel'] as String,
    bis: tagVon(DateTime.parse(json['bis'] as String)),
    art: Art.values.asNameMap()[json['art']] ?? Art.buch,
    verlaengert: json['verlaengert'] as int? ?? 0,
  );

  Map<String, dynamic> toJson() => {
    'titel': titel,
    'bis': bis.toIso8601String(),
    'art': art.name,
    'verlaengert': verlaengert,
  };

  /// Dieselbe Ausleihe mit neuen Werten; was fehlt, bleibt.
  Ausleihe copyWith({String? titel, DateTime? bis, Art? art, int? verlaengert}) => Ausleihe(
    titel: titel ?? this.titel,
    bis: bis ?? this.bis,
    art: art ?? this.art,
    verlaengert: verlaengert ?? this.verlaengert,
  );
}

int _reihenfolge(Ausleihe a, Ausleihe b) {
  final tage = a.bis.compareTo(b.bis);
  return tage != 0 ? tage : nachAlphabet(a.titel, b.titel);
}

/// Die Liste mit einer neuen Ausleihe, die früheste Rückgabe zuerst, am selben Tag nach dem Alphabet.
List<Ausleihe> mitAusleihe(List<Ausleihe> liste, Ausleihe neu) => [...liste, neu]..sort(_reihenfolge);

/// Die früheste Rückgabe zuerst; am selben Tag bleibt die bisherige Reihenfolge.
List<Ausleihe> nachRueckgabe(List<Ausleihe> liste) {
  final stellen = [...liste.indexed]..sort((a, b) {
    final tage = a.$2.bis.compareTo(b.$2.bis);
    return tage != 0 ? tage : a.$1.compareTo(b.$1);
  });
  return [for (final (_, ausleihe) in stellen) ausleihe];
}

/// Die Liste ohne die Ausleihe an der Stelle [index].
List<Ausleihe> ohneAusleihe(List<Ausleihe> liste, int index) => [...liste]..removeAt(index);

/// Die Liste, in der die Ausleihe an der Stelle [index] vier Wochen länger läuft.
List<Ausleihe> verlaengere(List<Ausleihe> liste, int index) => [
  for (final (i, a) in liste.indexed)
    i == index ? a.copyWith(bis: inTagen(a.bis, 28), verlaengert: a.verlaengert + 1) : a,
];
```

## Nicht so

- `String titel;` ohne `final`, dann `ausleihe.titel = 'Momo';`: Jede Liste, in der sie steht, ändert sich mit, und
  kein Widget zeichnet neu.
- `liste.add(neu); return liste;`: ändert die Liste des Aufrufers; eine `const []` wirft UnsupportedError.
- `liste.contains(ausleihe)`, `a == b`: Zwei mit gleichem Inhalt sind nicht gleich; vergleiche Felder oder nimm die
  Stelle.
- `art.index` speichern: Ein neuer Wert davor verschiebt alle; gespeichert wird `art.name`.
