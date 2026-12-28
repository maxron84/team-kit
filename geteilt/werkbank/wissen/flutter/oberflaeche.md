# Oberfläche: Bausteine und Anordnung

## Regel

- Was nur zeigt, ist ein `StatelessWidget`: Werte und Rückrufe kommen über den Konstruktor
  (`final void Function(int index) beiZurueck;`); es lädt, rechnet und speichert nichts.
- `Column` ordnet untereinander, `Row` nebeneinander; Abstand gibt `spacing: 8` oder `const SizedBox(height: 16)`.
- Volle Breite in einer `Column`: `crossAxisAlignment: CrossAxisAlignment.stretch`. Mindestens 48 Punkte hoch, damit ein
  Finger trifft: `style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(48))`. Ein Test misst beides mit
  `a.lage("Hinzufügen")`.
- Was in `Row` oder `Column` den Rest bekommt, steht in `Expanded`: eine `ListView` in einer `Column`, ein `TextField`
  oder ein langer `Text` in einer `Row`.
- Nichts darf überlaufen. Ein Handy hat rund 412 × 915 Punkte, die Tastatur nimmt davon 300: Eine Seite mit Feldern
  steht in `SingleChildScrollView` und rollt. In den Tests ist ein Überlauf ein Fehler (`Ueberlauf`).
- Eine Liste baut `ListView.builder`, eine Zeile `ListTile` mit `leading`, `title`, `subtitle`, `trailing` und
  `onTap`. Zwei Knöpfe in `trailing` stehen in einer `Row` mit `mainAxisSize: MainAxisSize.min`. Ist die Liste leer,
  steht dort ein Satz, aber nicht der, den die Seite schon zeigt: Sonst steht er zweimal da.
- Ein `FloatingActionButton` schwebt über der Liste: `padding: const EdgeInsets.only(bottom: 88)` hält die letzte Zeile
  frei.
- Ein Haken ist `Checkbox(value: …, onChanged: …)` in `leading`; `onTap` der `ListTile` tut dasselbe, denn ein Mensch
  tippt auf den Text, nicht auf das kleine Kästchen. `CheckboxListTile` hat `title`, `subtitle`, `secondary` und
  `onChanged`, aber kein `onTap`, `leading` oder `trailing`.
- Umsortieren mit dem Finger: `ReorderableListView.builder` mit `onReorderItem: (alt, neu) {…}`, jede Zeile mit eigenem
  `key`. `onReorder` ist veraltet: Dort zählt `neu` die gezogene Zeile noch mit.
- Jeder `IconButton` hat einen `tooltip`: Vorlesehilfen sprechen ihn, die Tests finden den Knopf damit.
- Farben und Schriften kommen aus dem Thema: `Theme.of(context).colorScheme.error`,
  `Theme.of(context).textTheme.titleLarge`. Durchgestrichen: `TextStyle(decoration: TextDecoration.lineThrough)`.

## Beispiel

`src/oberflaeche/ausleihen_liste.dart`: die Liste, ohne eigenen Zustand
```dart
import 'package:material_ui/material_ui.dart';

import '../logik/ausleihen.dart';
import '../logik/datum.dart';

/// Die Liste der Ausleihen, je Zeile Titel, Tag der Rückgabe und zwei Knöpfe; ein überschrittener Tag ist rot.
class AusleihenListe extends StatelessWidget {
  final List<Ausleihe> ausleihen;
  final DateTime heute;
  final void Function(int index) beiVerlaengern;
  final void Function(int index) beiZurueck;

  const AusleihenListe({
    super.key,
    required this.ausleihen,
    required this.heute,
    required this.beiVerlaengern,
    required this.beiZurueck,
  });

  @override
  Widget build(BuildContext context) {
    if (ausleihen.isEmpty) return const Center(child: Text('Nichts ausgeliehen.'));
    return ListView.builder(
      padding: const EdgeInsets.only(bottom: 88), // Platz unter dem Knopf, der über der Liste schwebt
      itemCount: ausleihen.length,
      itemBuilder: _zeile,
    );
  }

  Widget _zeile(BuildContext context, int i) {
    final ausleihe = ausleihen[i];
    final zuSpaet = tageVonBis(ausleihe.bis, heute) > 0;
    return ListTile(
      title: Text(ausleihe.titel),
      subtitle: Text(
        '${ausleihe.art.text} bis ${datumText(ausleihe.bis)}',
        style: TextStyle(color: zuSpaet ? Theme.of(context).colorScheme.error : null),
      ),
      trailing: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          IconButton(icon: const Icon(Icons.more_time), tooltip: 'Verlängern', onPressed: () => beiVerlaengern(i)),
          IconButton(icon: const Icon(Icons.check), tooltip: 'Zurückgeben', onPressed: () => beiZurueck(i)),
        ],
      ),
    );
  }
}
```

## Nicht so

- `Column(children: [ListView(…)])` ohne `Expanded`: „Vertical viewport was given unbounded height“.
- `Row(children: [TextField(…), …])` ohne `Expanded`: „cannot have an unbounded width“.
- `Row` mit zwei Knöpfen in `trailing` ohne `MainAxisSize.min`: „consumes the entire tile width“.
- `const AppBar(…)`, `const [… FilledButton(onPressed: _speichern, …)]`: `const` geht nur, wenn alles darin fest ist.
