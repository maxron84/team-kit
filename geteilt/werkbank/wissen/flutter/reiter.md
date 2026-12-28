# Reiter: mehrere Listen oder Ansichten

## Regel

- Mehrere Listen: In `logik/` steht eine Klasse mit Name und Einträgen; die Seite hält eine `List` davon und
  `int _offen`, die Stelle der offenen. Eine Änderung trifft nur diese: `[..._listen]..[_offen] = neu`. Einen Namen, den
  es schon gibt, lehnt `logik/` ab (Karte `fehler`).
- Eine Liste ist immer da: Bringt das Laden keine, beim allerersten Start oder weil die Daten unlesbar sind, setzt die
  Seite selbst eine leere ein. Sonst fehlt das Eingabefeld, und `_listen[_offen]` stürzt ab.
- Die Reiter zeichnet die Seite selbst, mit `_reiter()` aus dem Beispiel; darunter steht nur die offene Liste. Eine
  eigene Datei, einen `TabController`, ein `with …TickerProviderStateMixin` oder ein `TabBarView` braucht das nicht.
- „Neue Liste“ ist ein Knopf in `actions` der `AppBar`, nie ein Reiter „+“: Flutter wechselt zuerst dorthin, und nach
  Abbrechen bliebe er markiert. Danach ist die neue Liste offen, auch wenn sie nach dem Alphabet in der Mitte steht.
- Fällt eine Liste weg, bleibt `_offen` in den Grenzen: `min(_offen, neu.length - 1)` aus `dart:math`. Die letzte lässt
  sich nicht löschen.
- Soll die App dort weitermachen, wo man war, speichert sie den Namen der offenen Liste unter einem eigenen Schlüssel.
- Zwei bis fünf feste Bereiche stehen unten, im `Scaffold`: `bottomNavigationBar: NavigationBar(selectedIndex:
  _bereich, onDestinationSelected: (i) => setState(() => _bereich = i), destinations: const [NavigationDestination(icon:
  Icon(Icons.list), label: 'Listen'), …])`.
- Ein Test drückt einen Reiter wie einen Knopf: `a.druecke("Mia")`, auch wenn die Überschrift genauso heißt. Die Folge
  der Reiter prüft er gleich hinter ihr, nicht mit `index`: `assert a.texte()[1:3] == ["Emil", "Mia"]`.

## Beispiel

In der `State`-Klasse der Seite, hier mit einer Liste je Kind:
```dart
List<String> _namen = ['Emil', 'Mia'];
int _offen = 0;

void _dazu(String name) {
  final neu = [..._namen, name]..sort(nachAlphabet);
  setState(() {
    _namen = neu;
    _offen = neu.indexOf(name);
  });
}

Future<void> _fragen() async {
  final name = await frageText(context, 'Neue Liste', 'Name der Liste', ja: 'Anlegen'); // Karte dialoge
  if (name != null && mounted) _dazu(name);
}

AppBar _leiste() => AppBar(
  title: const Text('Ausgeliehen'),
  actions: [IconButton(icon: const Icon(Icons.playlist_add), tooltip: 'Neue Liste', onPressed: _fragen)],
  bottom: _reiter(),
);

PreferredSizeWidget _reiter() => PreferredSize(
  preferredSize: const Size.fromHeight(kTextTabBarHeight),
  child: DefaultTabController(
    key: ValueKey('$_offen $_namen'), // ein Reiter mehr oder ein anderer offen: neu beginnen
    length: _namen.length,
    initialIndex: _offen,
    child: TabBar(
      isScrollable: true,
      tabAlignment: TabAlignment.start,
      onTap: (stelle) => setState(() => _offen = stelle),
      tabs: [for (final name in _namen) Tab(text: name)],
    ),
  ),
);
```

## Nicht so

- `with SingleTickerProviderStateMixin` und bei jeder neuen Liste ein neuer `TabController`: „multiple tickers were
  created“. Die App stürzt beim Anlegen der zweiten Liste ab.
- `listen.indexWhere((l) => l.name == name)`, um die offene zu finden: Bei zwei gleichen Namen landet der Eintrag in der
  falschen.
