# Eine Seite mit Zustand

## Regel

- Die Seite ist ein `StatefulWidget` und hält, was sich ändert, in privaten Feldern der `State`-Klasse. Die Bausteine
  darin bekommen Werte und Rückrufe und halten nichts.
- Geändert wird nur in `setState(() => _ausleihen = neu);`, sonst bleibt das alte Bild stehen. Darin steht nie `await`:
  erst warten, dann `setState`.
- Laden: `initState` ruft `_laden()` ohne `await` und ist selbst nie `async`. Bis geladen ist, ist das Feld `null`: Die
  Seite zeigt nur `CircularProgressIndicator`, kein Eingabefeld, und ein Knopf ist gesperrt (`onPressed: null`).
- Nach jedem `await` kann die Seite geschlossen sein: zuerst `if (!mounted) return;`, dann `setState` oder `context`.
- `dispose` räumt weg, was die Klasse anlegte (`TextEditingController`, `FocusNode`, `Timer`), zuletzt kommt
  `super.dispose()`.
- `build` zeichnet nur und läuft oft: kein Laden, kein Speichern, kein `setState`. Was sich errechnen lässt (eine
  Summe, die gefilterte Liste), rechnet `build` mit einer Funktion aus `logik/`; ein eigenes Feld dafür wird falsch.
- Jede Änderung geht durch eine Methode (`_setzen`): neue Liste zeigen, dann speichern.
- Mehr als zwei Fälle (lädt, leer, Liste): eine Methode `Widget _inhalt()` mit `if (…) return …;`, nie `? :` in `? :`.
- Werte des Widgets heißen in der `State`-Klasse `widget.name`. Der Tag von heute ist ein Parameter, der fehlen darf:
  Nur der Test gibt ihn mit.

## Beispiel

`src/oberflaeche/ausleihen_seite.dart`: laden, zeigen, ändern, speichern
```dart
import 'package:material_ui/material_ui.dart';

import '../daten/speicher.dart';
import '../logik/ausleihen.dart';
import 'ausleihen_liste.dart';
import 'fragen.dart';
import 'neue_ausleihe_seite.dart';

/// Die Seite mit allen Ausleihen; sie hält die Liste und speichert jede Änderung.
class AusleihenSeite extends StatefulWidget {
  final DateTime? heute;

  const AusleihenSeite({super.key, this.heute});

  @override
  State<AusleihenSeite> createState() => _AusleihenSeiteState();
}

class _AusleihenSeiteState extends State<AusleihenSeite> {
  List<Ausleihe>? _ausleihen; // null, bis geladen ist

  @override
  void initState() {
    super.initState();
    _laden();
  }

  Future<void> _laden() async {
    var geladen = <Ausleihe>[];
    String? fehler;
    try {
      geladen = await laden();
    } on FormatException catch (e) {
      fehler = e.message;
    }
    if (!mounted) return;
    setState(() => _ausleihen = geladen);
    if (fehler != null) melde(context, fehler);
  }

  Future<void> _setzen(List<Ausleihe> neu) async {
    setState(() => _ausleihen = neu);
    await speichern(neu);
  }

  Future<void> _neu() async {
    final neu = await Navigator.push(
      context,
      MaterialPageRoute<Ausleihe>(builder: (context) => NeueAusleiheSeite(heute: widget.heute)),
    );
    if (neu == null || !mounted) return;
    await _setzen(mitAusleihe(_ausleihen!, neu));
  }

  Future<void> _verlaengern(int i) async {
    final vorher = _ausleihen!;
    await _setzen(verlaengere(vorher, i));
    if (!mounted) return;
    melde(context, 'Vier Wochen länger: ${vorher[i].titel}', zurueck: () => _setzen(vorher));
  }

  Future<void> _zurueck(int i) async {
    final ja = await frage(context, 'Zurückgegeben?', _ausleihen![i].titel, ja: 'Ja');
    if (!ja || !mounted) return;
    await _setzen(ohneAusleihe(_ausleihen!, i));
  }

  @override
  Widget build(BuildContext context) {
    final ausleihen = _ausleihen;
    return Scaffold(
      appBar: AppBar(title: const Text('Ausgeliehen')),
      floatingActionButton: FloatingActionButton(
        onPressed: ausleihen == null ? null : _neu,
        tooltip: 'Neue Ausleihe',
        child: const Icon(Icons.add),
      ),
      body: SafeArea(
        child: ausleihen == null
            ? const Center(child: CircularProgressIndicator())
            : AusleihenListe(
                ausleihen: ausleihen,
                heute: widget.heute ?? DateTime.now(),
                beiVerlaengern: _verlaengern,
                beiZurueck: _zurueck,
              ),
      ),
    );
  }
}
```

## Nicht so

- `if (_fehler != null) return Text(_fehler!);` als ganze Seite: Danach trägt niemand mehr etwas ein. Melde es und zeig
  die leere Liste.
- `_ausleihen!.add(neu);` ohne `setState`: Das Bild bleibt alt.
- `setState` nach `await` ohne `mounted`: „setState() called after dispose()“.
- `FutureBuilder(future: laden(), …)` in `build`: lädt bei jedem Zeichnen neu.
