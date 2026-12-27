# Dialoge, Meldungen und Seitenwechsel

## Regel

- Vor allem, was sich nicht zurückholen lässt, fragt die App nach: `showDialog<bool>` mit `AlertDialog`, zwei Knöpfe,
  die mit `Navigator.pop(context, false)` und `Navigator.pop(context, true)` schließen. Zurück oder ein Tipp daneben
  liefert `null`: Das heißt nein.
- Der `context` für `Navigator.pop` ist der aus dem `builder` des Dialogs.
- Nach `await showDialog(…)` und `await Navigator.push(…)` steht zuerst `if (!mounted) return;`, dann `context` oder
  `setState`; außerhalb einer `State`-Klasse `if (!context.mounted) return;`.
- Eine kurze Meldung ist eine `SnackBar`: `ScaffoldMessenger.of(context).showSnackBar(…)`; sie geht nach vier Sekunden.
  Mehrere zeigt Flutter nacheinander, darum vorher `clearSnackBars()`.
- Was sich zurückholen lässt, fragt nicht, sondern bietet in der Meldung Rückgängig an: `SnackBarAction` setzt die Liste
  von vorher wieder ein. Mit `action` bleibt die Meldung sonst stehen, bis jemand sie schließt: `persist: false`.
- Eine neue Seite öffnet `Navigator.push(context, MaterialPageRoute<Ausleihe>(builder: (context) => const …Seite()))`;
  `Navigator.pop(context, wert)` schließt sie, `push` liefert `wert`, bei Zurück `null`. Den Pfeil zurück setzt `AppBar`
  selbst.
- Wischen zum Löschen: `Dismissible` mit `key: ValueKey(…)` (ein Wert, den nur diese Zeile hat); `confirmDismiss` fragt,
  `onDismissed` nimmt die Zeile sofort aus der Liste.

## Beispiel

`src/oberflaeche/fragen.dart`: nachfragen und melden
```dart
import 'package:material_ui/material_ui.dart';

/// Fragt nach und liefert true nur, wenn der Mensch auf den Knopf [ja] drückt, nicht bei Abbrechen oder Zurück.
Future<bool> frage(BuildContext context, String titel, String text, {required String ja}) async {
  final antwort = await showDialog<bool>(
    context: context,
    builder: (context) => AlertDialog(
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

- `showDialog` oder `showSnackBar` direkt in `initState`: „was called before … initState() completed“, und nie in
  `build`; erst nach dem ersten `await` oder aus einem Knopf.
- `if (await showDialog<bool>(…))`: lässt sich nicht übersetzen, das Ergebnis kann `null` sein; dahinter `?? false`.
- `Scaffold.of(context).showSnackBar(…)` und `WillPopScope`: alt; heute `ScaffoldMessenger` und `PopScope`.
