# Dialoge, Meldungen und Seitenwechsel

## Regel

- Ein Dialog ist immer ein `AlertDialog`, auch in einem eigenen Widget: Er bringt Untergrund, Titel und den Platz für
  die Knöpfe mit. Nach einem Namen fragt `frageText`, ohne eigenes Widget.
- Vor allem, was sich nicht zurückholen lässt, fragt die App nach. Zurück oder ein Tipp daneben liefert `null`: Das
  heißt nein. Der `context` für `Navigator.pop` ist der aus dem `builder` des Dialogs.
- Nach `await showDialog(…)` und `await Navigator.push(…)` steht zuerst `if (!mounted) return;`, dann `context` oder
  `setState`; außerhalb einer `State`-Klasse `if (!context.mounted) return;`.
- Eine kurze Meldung ist eine `SnackBar` wie in `melde`; sie geht nach vier Sekunden.
- Was sich zurückholen lässt, fragt nicht, sondern bietet in der Meldung Rückgängig an: `SnackBarAction` setzt die Liste
  von vorher wieder ein. Ohne `persist: false` bliebe die Meldung dann stehen.
- Eine neue Seite öffnet `Navigator.push(context, MaterialPageRoute<Ausleihe>(builder: (context) => const …Seite()))`;
  `Navigator.pop(context, wert)` schließt sie, `push` liefert `wert`, bei Zurück `null`. Den Pfeil zurück setzt `AppBar`
  selbst.
- Wischen zum Löschen: `Dismissible` mit `key: ValueKey(…)` (ein Wert, den nur diese Zeile hat); `confirmDismiss` fragt,
  `onDismissed` nimmt die Zeile sofort aus der Liste.

## Beispiel

`src/oberflaeche/fragen.dart`: nachfragen, nach einem Text fragen und melden
```dart
import 'package:material_ui/material_ui.dart';

/// Fragt nach und liefert true nur, wenn der Mensch auf den Knopf [ja] drückt, nicht bei Abbrechen oder Zurück.
Future<bool> frage(BuildContext context, String titel, String text, {required String ja}) async {
  final antwort = await showDialog<bool>(
    context: context,
    builder: (context) => AlertDialog(
      scrollable: true, // ein langer Text rollt
      title: Text(titel),
      content: Text(text),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Abbrechen')),
        FilledButton(onPressed: () => Navigator.pop(context, true), child: Text(ja)),
      ],
    ),
  );
  return antwort ?? false;
}

/// Fragt nach einem Text, etwa einem Namen; null bei Abbrechen, Zurück oder leerem Feld.
Future<String?> frageText(BuildContext context, String titel, String feld, {required String ja}) async {
  var text = '';
  final antwort = await showDialog<String>(
    context: context,
    builder: (context) => AlertDialog(
      scrollable: true,
      title: Text(titel),
      content: TextField(
        autofocus: true,
        decoration: InputDecoration(labelText: feld),
        onChanged: (neu) => text = neu.trim(),
        onSubmitted: (_) => Navigator.pop(context, text),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('Abbrechen')),
        FilledButton(onPressed: () => Navigator.pop(context, text), child: Text(ja)),
      ],
    ),
  );
  return antwort == null || antwort.isEmpty ? null : antwort;
}

/// Zeigt unten für vier Sekunden einen Satz, auf Wunsch mit einem Knopf, der [zurueck] ruft.
void melde(BuildContext context, String text, {VoidCallback? zurueck}) => ScaffoldMessenger.of(context)
  ..clearSnackBars()
  ..showSnackBar(
    SnackBar(
      content: Text(text),
      persist: false,
      action: zurueck == null ? null : SnackBarAction(label: 'Rückgängig', onPressed: zurueck),
    ),
  );
```

So wird gefragt und gemeldet, in einer `State`-Klasse:
```dart
Future<void> _zurueck(int i) async {
  final ja = await frage(context, 'Zurückgegeben?', _ausleihen![i].titel, ja: 'Ja');
  if (!ja || !mounted) return;
  await _setzen(ohneAusleihe(_ausleihen!, i));
}

Future<void> _verlaengern(int i) async {
  final vorher = _ausleihen!;
  await _setzen(verlaengere(vorher, i));
  if (!mounted) return;
  melde(context, 'Vier Wochen länger: ${vorher[i].titel}', zurueck: () => _setzen(vorher));
}
```

## Nicht so

- Im `builder` nur ein `Padding` oder eine `Column` mit einem Feld: „No Material widget found“, die App stürzt beim
  Öffnen ab. Ein `Material` darum deckt alles zu, und niemand kann abbrechen.
- `showDialog` oder `showSnackBar` direkt in `initState`: „was called before … initState() completed“, und nie in
  `build`; erst nach dem ersten `await` oder aus einem Knopf.
- `if (await showDialog<bool>(…))`: lässt sich nicht übersetzen, das Ergebnis kann `null` sein; dahinter `?? false`.
