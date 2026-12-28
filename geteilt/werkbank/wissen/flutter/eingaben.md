# Eingaben: Felder, Auswahl, Datum

## Regel

- Ein Feld ist ein `TextField` mit einem `controller` aus der `State`-Klasse. Beschriftung, Hinweis und Fehler stehen in
  seiner `decoration`: `InputDecoration(labelText: 'Titel', hintText: '…', errorText: _fehler)`; `null` heißt
  kein Fehler.
- Der Knopf und die Taste Fertig (`onSubmitted`) rufen dieselbe Methode. Sie ruft die Funktion aus `logik/` und zeigt
  deren `ArgumentError` am Feld (Karte `fehler`); der Text bleibt stehen. `onChanged` nimmt den Fehler wieder weg.
- Tippen zeichnet nichts neu. Was vom Text abhängt, etwa ob ein Knopf gesperrt ist, steht in
  `ListenableBuilder(listenable: _titel, builder: (_, _) => …)`.
- Bleibt die Seite offen, leert `_titel.clear()` das Feld; mit `focusNode: _fokus` und `_fokus.requestFocus()` bleibt
  der Cursor nach der Taste Fertig darin.
- Eine Zahl: `keyboardType: TextInputType.number` zeigt nur andere Tasten; geprüft wird mit `int.tryParse`.
- Zwei bis fünf Möglichkeiten: `SegmentedButton`; ja oder nein: `SwitchListTile` oder `Checkbox`; mehr:
  `DropdownButton` mit `value`, `items` und `onChanged`.
- Ein Tag kommt aus `showDatePicker`; `null` heißt abgebrochen. `initialDate` liegt zwischen `firstDate` und
  `lastDate`, sonst bricht er ab: Für einen Tag, der schon vorbei sein kann, beginnt `firstDate` früher. Wegnehmen
  kann der Kalender einen Tag nicht: Dafür steht daneben ein `IconButton` (`Icons.clear`) mit `tooltip`.
- Eine Seite mit Feldern rollt (`SingleChildScrollView`), sonst läuft sie mit der Tastatur über. Abstand zwischen
  Feld und Knopf: `spacing: 16` in der `Column`.

## Beispiel

`src/oberflaeche/neue_ausleihe_seite.dart`: ein Formular mit Text, Auswahl und Datum
```dart
import 'package:material_ui/material_ui.dart';

import '../logik/ausleihen.dart';
import '../logik/datum.dart';
import '../logik/eingabe.dart';

/// Die Seite für eine neue Ausleihe; sie schließt sich mit ihr als Ergebnis, bei Zurück mit null.
class NeueAusleiheSeite extends StatefulWidget {
  final DateTime? heute;

  const NeueAusleiheSeite({super.key, this.heute});

  @override
  State<NeueAusleiheSeite> createState() => _NeueAusleiheSeiteState();
}

class _NeueAusleiheSeiteState extends State<NeueAusleiheSeite> {
  final _titel = TextEditingController();
  late final _heute = tagVon(widget.heute ?? DateTime.now());
  late DateTime _bis = inTagen(_heute, 28);
  Art _art = Art.buch;
  String? _fehler;

  @override
  void dispose() {
    _titel.dispose();
    super.dispose();
  }

  Future<void> _waehleTag() async {
    final tag = await showDatePicker(
      context: context,
      initialDate: _bis,
      firstDate: _heute,
      lastDate: inTagen(_heute, 365),
    );
    if (tag == null || !mounted) return;
    setState(() => _bis = tagVon(tag));
  }

  void _speichern() {
    try {
      final neu = neueAusleihe(_titel.text, _bis, art: _art);
      Navigator.pop(context, neu);
    } on ArgumentError catch (e) {
      setState(() => _fehler = '${e.message}');
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Neue Ausleihe')),
    body: SafeArea(
      child: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          spacing: 16,
          children: [
            TextField(
              controller: _titel,
              autofocus: true,
              textCapitalization: TextCapitalization.sentences,
              decoration: InputDecoration(labelText: 'Titel', errorText: _fehler),
              onChanged: (_) => setState(() => _fehler = null),
              onSubmitted: (_) => _speichern(),
            ),
            SegmentedButton<Art>(
              segments: [for (final art in Art.values) ButtonSegment(value: art, label: Text(art.text))],
              selected: {_art},
              onSelectionChanged: (wahl) => setState(() => _art = wahl.first),
            ),
            OutlinedButton(onPressed: _waehleTag, child: Text('Rückgabe: ${datumText(_bis)}')),
            FilledButton(onPressed: _speichern, child: const Text('Speichern')),
          ],
        ),
      ),
    ),
  );
}
```

## Nicht so

- `TextField(labelText: 'Titel', errorText: _fehler)`: „No named parameter with the name 'labelText'“; beides gehört
  in `decoration: InputDecoration(…)`.
- `onPressed: _speichern()`: ruft beim Zeichnen auf; ohne Klammern übergibst du die Methode.
