"""Skizze H, Welle S92 (Kit-BL-396): die Brücke von pytest zu Flutter.

DER ANLASS
    Der Owner am 2026-12-27, zum nächsten Feldprojekt: „… Training des Teamkits nimmst du selbständig vor, soweit ich
    weiß kommen Dart und Flutter dran.“ Die Tests eines Projekts bleiben pytest, wie in JavaScript (node) und PHP: Eine
    Rolle schreibt nur eine Sprache für Tests, und jede Prüfung der Werkbank gilt weiter. Dafür bedient die Brücke die
    echte App, wie der Mensch sie sieht, in einem laufenden flutter test, ohne Handy und ohne Fenster.

WAS HIER GEPRUEFT WIRD
    (1) rufe: reines Dart, Werte hin und zurück, Fehler des Codes gegen Fehler des Aufrufs. objekt: eine Klasse, die
        sich selbst ändert, behält im Test ihren Zustand; so schnitt der Berater in der Probe die Liste zu.
    (2) app: tippen, drücken, Dialog, Speichern über den Neustart, ein leeres Gerät je Test.
    (3) zeige: ein Widget allein, seine Rückrufe, Rollen zu dem, was nicht zu sehen ist; schnelles Doppeltippen, und
        ein Knopf, dessen Dialog schon zu ist (Kit-BL-668).
    (4) Was Material mitbringt: Auswahl, Schalter, Menü, Kalender, Wischen, Zeit, eine zweite Seite.
    (5) Was schiefgeht: eine Ausnahme beim Drücken, später und beim Bauen, ein Überlauf.
    (6) Code, der sich nicht übersetzen lässt, trifft nur, wer ihn lädt, und die Meldung nennt Datei und Zeile.
    (7) Eine Schleife ohne Ende und ein Absturz enden mit einem Satz statt mit einem hängenden Lauf.
    (8) Endet der Lauf von pytest, bleibt kein Prozess liegen.
Ohne Flutter und ohne seine Pakete (flutter pub get einmal im Netz) setzt die Datei aus.
"""
import datetime
import importlib.util
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

QUELLE = Path(__file__).resolve().parents[1] / "flutter"
W = "src/logik/werkzeug.dart"
A = "src/oberflaeche/alles.dart"
E = "src/logik/einkauf.dart"
L = "src/oberflaeche/einkauf_liste.dart"
B = "src/oberflaeche/boese.dart"
R = "src/logik/regal.dart"

DATEIEN = {
    "pubspec.yaml": """name: probe
publish_to: 'none'
version: 1.0.0+1
environment:
  sdk: ^3.14.0
dependencies:
  flutter:
    sdk: flutter
  material_ui: ^1.1.0
  shared_preferences: ^2.5.6
dev_dependencies:
  flutter_test:
    sdk: flutter
flutter:
  uses-material-design: true
""",
    "src/main.dart": """import 'package:material_ui/material_ui.dart';

import 'oberflaeche/einkauf_seite.dart';

void main() {
  runApp(const MaterialApp(title: 'Einkauf', home: EinkaufSeite()));
}
""",
    E: """/// Etwas, das auf dem Einkaufszettel steht.
class Posten {
  final String name;
  final int menge;
  final bool gekauft;

  const Posten({required this.name, this.menge = 1, this.gekauft = false});

  factory Posten.fromJson(Map<String, dynamic> json) => Posten(
    name: json['name'] as String,
    menge: json['menge'] as int? ?? 1,
    gekauft: json['gekauft'] as bool? ?? false,
  );

  Map<String, dynamic> toJson() => {'name': name, 'menge': menge, 'gekauft': gekauft};
}

/// Der Zettel mit dem neuen Posten am Ende; wirft ArgumentError ohne Namen.
List<Posten> dazu(List<Posten> zettel, String name) {
  if (name.trim().isEmpty) {
    throw ArgumentError('Der Name fehlt.');
  }
  return [...zettel, Posten(name: name.trim())];
}

int offen(List<Posten> zettel) => zettel.where((p) => !p.gekauft).length;
""",
    "src/daten/speicher.dart": """import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../logik/einkauf.dart';

Future<void> speichern(List<Posten> zettel) => SharedPreferencesAsync().setString('zettel', jsonEncode(zettel));

Future<List<Posten>> laden() async {
  final text = await SharedPreferencesAsync().getString('zettel');
  if (text == null) {
    return [];
  }
  return [for (final e in jsonDecode(text) as List) Posten.fromJson(e as Map<String, dynamic>)];
}

Future<int> wieViele(int mal, [int plus = 0]) async => (await laden()).length * mal + plus;
""",
    L: """import 'package:material_ui/material_ui.dart';

import '../logik/einkauf.dart';

class EinkaufListe extends StatelessWidget {
  final List<Posten> zettel;
  final void Function(int index) beiHaken;
  final void Function(int index) beiLoeschen;

  const EinkaufListe({super.key, required this.zettel, required this.beiHaken, required this.beiLoeschen});

  @override
  Widget build(BuildContext context) => ListView.builder(
    itemCount: zettel.length,
    itemBuilder: (context, i) => ListTile(
      leading: Checkbox(value: zettel[i].gekauft, onChanged: (_) => beiHaken(i)),
      title: Text(
        zettel[i].name,
        style: zettel[i].gekauft ? const TextStyle(decoration: TextDecoration.lineThrough) : null,
      ),
      trailing: IconButton(icon: const Icon(Icons.delete), tooltip: 'Löschen', onPressed: () => beiLoeschen(i)),
    ),
  );
}
""",
    "src/oberflaeche/einkauf_seite.dart": """import 'package:material_ui/material_ui.dart';

import '../daten/speicher.dart';
import '../logik/einkauf.dart';
import 'einkauf_liste.dart';

class EinkaufSeite extends StatefulWidget {
  const EinkaufSeite({super.key});

  @override
  State<EinkaufSeite> createState() => _EinkaufSeiteState();
}

class _EinkaufSeiteState extends State<EinkaufSeite> {
  final _feld = TextEditingController();
  List<Posten>? _zettel;
  String? _fehler;

  @override
  void initState() {
    super.initState();
    laden().then((geladen) {
      if (mounted) setState(() => _zettel = geladen);
    });
  }

  @override
  void dispose() {
    _feld.dispose();
    super.dispose();
  }

  Future<void> _setzen(List<Posten> neu) async {
    setState(() {
      _zettel = neu;
      _fehler = null;
    });
    await speichern(neu);
  }

  void _dazu() {
    try {
      final neu = dazu(_zettel!, _feld.text);
      _feld.clear();
      _setzen(neu);
    } on ArgumentError catch (e) {
      setState(() => _fehler = '${e.message}');
    }
  }

  Future<void> _loeschen(int i) async {
    final ja = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text('${_zettel![i].name} löschen?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Abbrechen')),
          TextButton(onPressed: () => Navigator.pop(context, true), child: const Text('Ja, löschen')),
        ],
      ),
    );
    if (ja == true) await _setzen([..._zettel!]..removeAt(i));
  }

  @override
  Widget build(BuildContext context) {
    final zettel = _zettel;
    return Scaffold(
      appBar: AppBar(title: const Text('Einkauf')),
      body: zettel == null
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                TextField(
                  controller: _feld,
                  decoration: InputDecoration(labelText: 'Neuer Posten', errorText: _fehler),
                  onSubmitted: (_) => _dazu(),
                ),
                FilledButton(onPressed: _dazu, child: const Text('Dazu')),
                Text('${offen(zettel)} offen'),
                Expanded(
                  child: EinkaufListe(
                    zettel: zettel,
                    beiHaken: (i) => _setzen([
                      for (final (k, p) in zettel.indexed)
                        k == i ? Posten(name: p.name, menge: p.menge, gekauft: !p.gekauft) : p,
                    ]),
                    beiLoeschen: _loeschen,
                  ),
                ),
              ],
            ),
    );
  }
}
""",
    W: """import 'dart:async';

enum Stufe { niedrig, mittel, hoch }

class Punkt {
  final int x;
  final int y;
  final String name;
  final Stufe stufe;
  const Punkt(this.x, this.y, {this.name = 'P', this.stufe = Stufe.mittel});
  int get summe => x + y;
  int mal(int f) => summe * f;
  static Punkt ursprung() => const Punkt(0, 0);
}

int teile(int a, int b) => a ~/ b;
int schleife() {
  var i = 0;
  while (true) {
    i++;
  }
}

Future<int> spaeter(int wert) async {
  await Future<void>.delayed(const Duration(milliseconds: 20));
  return wert * 2;
}

int letzterTag(DateTime tag) => DateTime(tag.year, tag.month + 1, 0).day;
int tief(int n) => tief(n + 1) + 1;
({int offen, int fertig}) zahlen() => (offen: 1, fertig: 2);
void sagt() => print('hallo');
double nichts() => double.nan;
String textVon(Map<String, int> m) => m.entries.map((e) => '${e.key}=${e.value}').join(',');
Set<int> menge(Set<int> s) => {...s, 9};
const grenze = 42;
int get doppelt => grenze * 2;
""",
    A: """import 'dart:async';

import 'package:flutter/gestures.dart';
import 'package:material_ui/material_ui.dart';

import '../logik/werkzeug.dart';

class Alles extends StatefulWidget {
  final String titel;
  final void Function(Stufe stufe)? beiStufe;
  final Punkt? punkt;
  const Alles({super.key, required this.titel, this.beiStufe, this.punkt});
  @override
  State<Alles> createState() => _AllesState();
}

class _AllesState extends State<Alles> {
  Stufe _stufe = Stufe.mittel;
  bool _an = false;
  String _wahl = 'rot';
  String _farbe = 'keine';
  DateTime? _tag;
  int _tick = 0;
  Timer? _uhr;
  final Set<String> _chips = {};

  @override
  void dispose() {
    _uhr?.cancel();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ListView(
    children: [
      Text(widget.titel, style: const TextStyle(fontWeight: FontWeight.bold, color: Colors.red, fontSize: 30)),
      Text('Stufe: ${_stufe.name}'),
      if (widget.punkt != null) Text('Punkt: ${widget.punkt!.x}/${widget.punkt!.y} ${widget.punkt!.name}'),
      SegmentedButton<Stufe>(
        segments: [for (final s in Stufe.values) ButtonSegment(value: s, label: Text(s.name))],
        selected: {_stufe},
        onSelectionChanged: (s) {
          setState(() => _stufe = s.first);
          widget.beiStufe?.call(s.first);
        },
      ),
      SwitchListTile(title: const Text('Dunkel'), value: _an, onChanged: (v) => setState(() => _an = v)),
      RadioGroup<String>(
        groupValue: _wahl,
        onChanged: (v) => setState(() => _wahl = v!),
        child: const Column(
          children: [
            RadioListTile(value: 'rot', title: Text('Rot')),
            RadioListTile(value: 'blau', title: Text('Blau')),
          ],
        ),
      ),
      Text('Wahl: $_wahl'),
      Wrap(
        children: [
          for (final n in ['Obst', 'Brot'])
            FilterChip(
              label: Text(n),
              selected: _chips.contains(n),
              onSelected: (v) => setState(() => v ? _chips.add(n) : _chips.remove(n)),
            ),
        ],
      ),
      DropdownButton<String>(
        value: _farbe == 'keine' ? null : _farbe,
        hint: const Text('Farbe wählen'),
        items: const [
          DropdownMenuItem(value: 'gelb', child: Text('Gelb')),
          DropdownMenuItem(value: 'grün', child: Text('Grün')),
        ],
        onChanged: (v) => setState(() => _farbe = v!),
      ),
      Text('Farbe: $_farbe'),
      TextButton(
        onPressed: () async {
          final tag = await showDatePicker(
            context: context,
            firstDate: DateTime(2026),
            lastDate: DateTime(2027),
            initialDate: DateTime(2026, 6, 10),
          );
          if (tag != null && context.mounted) setState(() => _tag = tag);
        },
        child: Text(_tag == null ? 'Tag wählen' : 'Tag: ${_tag!.day}.${_tag!.month}.'),
      ),
      PopupMenuButton<String>(
        tooltip: 'Mehr',
        onSelected: (v) => ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Gewählt: $v'))),
        itemBuilder: (context) => const [
          PopupMenuItem(value: 'eins', child: Text('Eins')),
          PopupMenuItem(value: 'zwei', child: Text('Zwei')),
        ],
      ),
      Text('Sekunden: $_tick'),
      FilledButton(
        onPressed: () => _uhr = Timer.periodic(const Duration(seconds: 1), (_) => setState(() => _tick++)),
        child: const Text('Uhr an'),
      ),
      const FilledButton(onPressed: null, child: Text('Gesperrt')),
      if (_wahl != 'gewischt')
        Dismissible(
          key: const ValueKey('weg'),
          onDismissed: (_) => setState(() => _wahl = 'gewischt'),
          child: const ListTile(title: Text('Wisch mich')),
        ),
      GestureDetector(
        onLongPress: () => setState(() => _wahl = 'gehalten'),
        child: const Padding(padding: EdgeInsets.all(20), child: Text('Halt mich')),
      ),
      OutlinedButton(
        onPressed: () => Navigator.of(context).push(MaterialPageRoute<void>(builder: (_) => const Zweite())),
        child: const Text('Weiter'),
      ),
      ElevatedButton(onPressed: () => throw StateError('kaputt'), child: const Text('Wirft')),
      ElevatedButton(
        onPressed: () async {
          await Future<void>.delayed(const Duration(milliseconds: 10));
          throw StateError('später kaputt');
        },
        child: const Text('Wirft später'),
      ),
      ElevatedButton(onPressed: () => teile(1, 0), child: const Text('Teilt')),
      const Icon(Icons.star, semanticLabel: 'Favorit'),
    ],
  );
}

class Zweite extends StatelessWidget {
  const Zweite({super.key});
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Zweite Seite')),
    body: const Center(child: Text('Hier ist nichts.')),
  );
}

class ZuBreit extends StatelessWidget {
  final int breite;
  const ZuBreit(this.breite, {super.key});
  @override
  Widget build(BuildContext context) =>
      Row(children: [SizedBox(width: breite.toDouble(), height: 20), const Text('rechts')]);
}

class WirftBeimBauen extends StatelessWidget {
  const WirftBeimBauen({super.key});
  @override
  Widget build(BuildContext context) => Text('${teile(1, 0)}');
}

/// Hier bricht nicht der Code der App ab, sondern ListTile, in einer Datei des Pakets.
class ZeileZuVoll extends StatelessWidget {
  const ZeileZuVoll({super.key});
  @override
  Widget build(BuildContext context) => const ListTile(title: Text('b'), trailing: SizedBox(width: 5000));
}

class Groesse extends StatelessWidget {
  final void Function(String wert) beiWahl;
  const Groesse({super.key, required this.beiWahl});
  @override
  Widget build(BuildContext context) => DropdownMenu<String>(
    label: const Text('Größe'),
    onSelected: (wert) => beiWahl(wert!),
    dropdownMenuEntries: const [
      DropdownMenuEntry(value: 's', label: 'Klein'),
      DropdownMenuEntry(value: 'l', label: 'Groß'),
    ],
  );
}

class Werktage extends StatelessWidget {
  final void Function(DateTime tag) beiTag;
  const Werktage({super.key, required this.beiTag});
  @override
  Widget build(BuildContext context) => CalendarDatePicker(
    initialDate: DateTime(2026, 6, 10),
    firstDate: DateTime(2026),
    lastDate: DateTime(2027),
    selectableDayPredicate: (tag) => tag.weekday < 6,
    onDateChanged: beiTag,
  );
}

class Reihe extends StatelessWidget {
  final List<String> worte;
  final void Function(int alt, int neu) beiTausch;
  const Reihe({super.key, required this.worte, required this.beiTausch});
  @override
  Widget build(BuildContext context) => ReorderableListView(
    onReorderItem: beiTausch,
    children: [for (final w in worte) ListTile(key: ValueKey(w), title: Text(w))],
  );
}

class Verweis extends StatelessWidget {
  final void Function() beiMehr;
  const Verweis({super.key, required this.beiMehr});
  @override
  Widget build(BuildContext context) => Column(
    children: [
      Text.rich(TextSpan(text: 'Mehr dazu', recognizer: TapGestureRecognizer()..onTap = beiMehr)),
      const Text('Nur Text'),
    ],
  );
}

/// Schließt sich mit „Anlegen“ selbst, wie ein Dialog.
class Namensfrage extends StatelessWidget {
  final void Function(String name) beiAnlegen;
  const Namensfrage({super.key, required this.beiAnlegen});
  @override
  Widget build(BuildContext context) => AlertDialog(
    title: const Text('Neue Liste'),
    actions: [
      FilledButton(
        onPressed: () {
          beiAnlegen('Arbeit');
          Navigator.pop(context);
        },
        child: const Text('Anlegen'),
      ),
    ],
  );
}

/// Meldet erst, wenn gespeichert ist. Bis dahin nimmt „Sichern“ mit sperre „fragt“ nichts an, mit „grau“ ist es grau.
class Sichern extends StatefulWidget {
  final String sperre;
  final void Function() beiSichern;
  const Sichern({super.key, required this.sperre, required this.beiSichern});
  @override
  State<Sichern> createState() => _SichernState();
}

class _SichernState extends State<Sichern> {
  bool _laeuft = false;
  Future<void> _sichern() async {
    if (widget.sperre == 'fragt' && _laeuft) return;
    setState(() => _laeuft = true);
    await Future<void>.delayed(const Duration(milliseconds: 400));
    setState(() => _laeuft = false);
    widget.beiSichern();
  }

  @override
  Widget build(BuildContext context) => TextButton(
    onPressed: widget.sperre == 'grau' && _laeuft ? null : _sichern,
    child: const Text('Sichern'),
  );
}

/// Nimmt mit „Weg“ einen Posten von der Liste, mit alle=true gleich jeden.
class Stapel extends StatefulWidget {
  final bool alle;
  const Stapel({super.key, required this.alle});
  @override
  State<Stapel> createState() => _StapelState();
}

class _StapelState extends State<Stapel> {
  var _posten = ['eins', 'zwei'];
  @override
  Widget build(BuildContext context) => Column(
    children: [
      for (final p in _posten)
        TextButton(
          onPressed: () => setState(() => _posten = widget.alle ? [] : [..._posten]..remove(p)),
          child: const Text('Weg'),
        ),
      Text('noch ${_posten.length}'),
    ],
  );
}

class LaedtEwig extends StatelessWidget {
  const LaedtEwig({super.key});
  @override
  Widget build(BuildContext context) => const Center(child: CircularProgressIndicator());
}

class Formular extends StatefulWidget {
  final void Function(String name, int alter) beiFertig;
  const Formular({super.key, required this.beiFertig});
  @override
  State<Formular> createState() => _FormularState();
}

class _FormularState extends State<Formular> {
  final _form = GlobalKey<FormState>();
  final _name = TextEditingController();
  final _alter = TextEditingController();
  @override
  Widget build(BuildContext context) => Form(
    key: _form,
    child: Column(
      children: [
        TextFormField(
          controller: _name,
          decoration: const InputDecoration(labelText: 'Name'),
          validator: (v) => v!.isEmpty ? 'Der Name fehlt.' : null,
        ),
        TextFormField(
          controller: _alter,
          decoration: const InputDecoration(hintText: 'Alter in Jahren'),
          validator: (v) => int.tryParse(v!) == null ? 'Keine Zahl.' : null,
        ),
        TextField(key: const ValueKey('notiz'), enabled: false, controller: TextEditingController(text: 'fest')),
        const Spacer(),
        FilledButton(
          onPressed: () {
            if (_form.currentState!.validate()) widget.beiFertig(_name.text, int.parse(_alter.text));
          },
          child: const Text('Fertig'),
        ),
      ],
    ),
  );
}
""",
    B: """import 'dart:io';

import 'package:material_ui/material_ui.dart';

import '../logik/werkzeug.dart';

class Boese extends StatelessWidget {
  const Boese({super.key});
  @override
  Widget build(BuildContext context) => Column(
    children: [
      TextButton(onPressed: () => schleife(), child: const Text('Hängt')),
      TextButton(onPressed: () => exit(3), child: const Text('Ende')),
      TextButton(onPressed: () => print('hallo'), child: const Text('Druckt')),
    ],
  );
}
""",
    "src/oberflaeche/kaputt.dart": """import 'package:material_ui/material_ui.dart';

class Kaputt extends StatelessWidget {
  final String text;
  const Kaputt({super.key, required this.text});
  @override
  Widget build(BuildContext context) => Text(text.gibtsNicht);
}
""",
    "src/logik/falsch.dart": "int summe(int a, int b) => a + c;\n",
    "src/logik/regal.dart": """import 'einkauf.dart';

/// Ändert sich selbst und zeigt seine Liste nur.
class Regal extends Moebel {
  final List<Posten> _posten = [];
  String titel = 'neu';
  final int fest = 3;
  Posten? oben;
  Regal([super.breite = 80]);
  Regal.mit(String name) : super(80) {
    lege(name);
  }

  List<Posten> get posten => List.unmodifiable(_posten);
  void lege(String name, {int menge = 1}) {
    if (name.trim().isEmpty) throw ArgumentError('Der Name fehlt.');
    _posten.add(Posten(name: name.trim(), menge: menge));
  }

  Future<void> legeSpaeter(String name) async => lege(name);
  Future<int> anzahl() async => _posten.length;
  bool gleichVoll(Regal anderes) => anderes.titel == titel;
  Posten erster() => _posten.first;
}

class Moebel {
  final int breite;
  Moebel(this.breite);
  int doppelt() => 2 * breite;
}

Regal volles(List<String> namen) {
  final regal = Regal(40);
  namen.forEach(regal.lege);
  return regal;
}
""",
}


@pytest.fixture(scope="module")
def fb(tmp_path_factory):
    """Die Brücke in einem Projekt mit den Dateien oben. Die Werkstatt liegt fest unter dem Ordner für Temporäres: Das
    Übersetzen von Flutter selbst dauert, der zweite Lauf der Suite nimmt es mit. Diese Datei selbst liegt als Test im
    Projekt: So kennt die Brücke alle Aufrufe und startet die App einmal für alle."""
    projekt = tmp_path_factory.mktemp("flutter")
    for name, inhalt in DATEIEN.items():
        (projekt / name).parent.mkdir(parents=True, exist_ok=True)
        (projekt / name).write_text(inhalt, encoding="utf-8")
    (projekt / "tests").mkdir()
    for datei in QUELLE.iterdir():
        if datei.is_file():
            shutil.copy(datei, projekt / "tests" / datei.name)
    shutil.copy(__file__, projekt / "tests" / "test_probe.py")
    alt = os.environ.get("FLUTTERBRUECKE_ORDNER")
    os.environ["FLUTTERBRUECKE_ORDNER"] = alt or str(Path(tempfile.gettempdir()) / "flutterbruecke-kit")
    angabe = importlib.util.spec_from_file_location("flutterbruecke_probe", projekt / "tests" / "flutterbruecke.py")
    modul = importlib.util.module_from_spec(angabe)
    sys.modules[angabe.name] = modul
    angabe.loader.exec_module(modul)
    try:
        modul._bruecke().werkstatt.bereit()
    except RuntimeError as e:
        pytest.skip(str(e)[:200])
    yield modul
    modul._bruecke().ende()
    del sys.modules[angabe.name]
    if alt is None:
        del os.environ["FLUTTERBRUECKE_ORDNER"]


# --- (1) rufe ---------------------------------------------------------------------------------------------------------

def test_reines_dart(fb):
    assert fb.rufe(E, "dazu", [], " Milch ") == [{"name": "Milch", "menge": 1, "gekauft": False}]
    assert fb.rufe(E, "offen", [{"name": "a"}, {"name": "b", "gekauft": True}]) == 1, "aus einem dict wird ein Objekt"
    assert fb.rufe(W, "teile", 7, 2) == 3 and fb.rufe(W, "spaeter", 4) == 8, "ein Future wird abgewartet"
    assert fb.rufe(W, "sagt") is None and fb.rufe(W, "zahlen") is not None


def test_werte_hin_und_zurueck(fb):
    assert fb.rufe(W, "letzterTag", datetime.date(2028, 2, 5)) == 29
    assert fb.rufe(W, "Punkt", 1, 2) == {"x": 1, "y": 2, "name": "P", "stufe": "mittel"}
    assert fb.rufe(W, "Punkt", 1, 2, name="A", stufe="hoch") == {"x": 1, "y": 2, "name": "A", "stufe": "hoch"}
    assert fb.rufe(W, "Punkt.mal", {"x": 1, "y": 2}, 3) == 9 and fb.rufe(W, "Punkt.summe", {"x": 1, "y": 2}) == 3
    assert fb.rufe(W, "Punkt.ursprung") == {"x": 0, "y": 0, "name": "P", "stufe": "mittel"}
    assert fb.rufe(W, "grenze") == 42 and fb.rufe(W, "doppelt") == 84 and math.isnan(fb.rufe(W, "nichts"))
    assert fb.rufe(W, "textVon", {"a": 1, "b": 2}) == "a=1,b=2" and fb.rufe(W, "menge", [1, 2]) == [1, 2, 9]


def test_fehler_des_codes_und_fehler_des_aufrufs(fb):
    with pytest.raises(fb.DartFehler, match="ArgumentError") as e:
        fb.rufe(E, "dazu", [], " ")
    assert e.value.klasse == "ArgumentError" and "Der Name fehlt." in e.value.meldung, repr(e.value)
    assert e.value.ort.startswith("src/logik/einkauf.dart:"), e.value.ort
    with pytest.raises(fb.DartFehler, match="StackOverflow"):
        fb.rufe(W, "tief", 1)
    for falsch in (lambda: fb.rufe(E, "gibtsnicht"), lambda: fb.rufe(E, "offen", 3),
                   lambda: fb.rufe("src/logik/fehlt.dart", "f"), lambda: fb.rufe("tests/test_probe.py", "f"),
                   lambda: fb.rufe(E, "offen", object())):
        with pytest.raises(fb.BrueckenFehler):
            falsch()


def test_die_argumente_als_eine_liste(fb):
    """So schreibt es das Modell oft: rufe(…, "dazu", [zettel, "Milch"]). In einer Generalprobe kostete das fünf
    Minuten: Der Test war rot, und der Planer suchte den Fehler im Code."""
    milch = {"name": "Milch", "menge": 1, "gekauft": False}
    assert fb.rufe(E, "dazu", [[], "Milch"]) == [milch] and fb.rufe(E, "offen", [[milch, milch]]) == 2
    assert fb.rufe(E, "offen", [milch]) == 1, "passt der Aufruf, wie er dasteht, gilt er so"
    with pytest.raises(fb.DartFehler, match="Der Name fehlt."):
        fb.rufe(E, "dazu", [[], ""])
    with pytest.raises(fb.BrueckenFehler, match="dazu nimmt 2 Argumente, der Test gibt 1"):
        fb.rufe(E, "dazu", [[]])
    with pytest.raises(fb.BrueckenFehler, match="passt nicht auf List<Posten>"):
        fb.rufe("src/daten/speicher.dart", "speichern", [3])
    fb.rufe("src/daten/speicher.dart", "speichern", [[milch]])
    assert fb.rufe("src/daten/speicher.dart", "laden", []) == [milch], "auch auf dem Gerät und ohne Argumente"


def test_ein_objekt_behaelt_seinen_zustand(fb):
    milch = {"name": "Milch", "menge": 1, "gekauft": False}
    regal = fb.objekt(R, "Regal")
    assert regal.lege(" Milch ") is None and regal.legeSpaeter("Brot") is None
    regal.lege("Eier", menge=10)
    assert [p["name"] for p in regal.posten] == ["Milch", "Brot", "Eier"] and regal.posten[2]["menge"] == 10
    assert regal.anzahl() == 3 and regal.erster() == milch and regal.doppelt() == 160, "ein Future, eine Oberklasse"
    with pytest.raises(fb.DartFehler, match="Der Name fehlt."):
        regal.lege(" ")
    assert regal.anzahl() == 3, "nach dem Fehler ist es noch da"
    regal.titel, regal.oben = "Küche", milch
    assert regal.titel == "Küche" and regal == {"titel": "Küche", "fest": 3, "oben": milch, "breite": 80}
    assert regal != {"titel": "neu", "fest": 3, "oben": milch, "breite": 80} and "Küche" in repr(regal)
    assert getattr(regal, "__attrs_attrs__", None) is None, "danach sieht pytest, wenn es einen Vergleich erklärt"


def test_objekte_auf_vielen_wegen(fb):
    """Ein benannter Konstruktor, eine Funktion, zwei Objekte zugleich und eins als Argument eines Aufrufs."""
    mit, volles = fb.objekt(R, "Regal.mit", "Milch"), fb.objekt(R, "volles", [["Milch", "Brot"]])
    assert mit.anzahl() == 1 and volles.anzahl() == 2 and volles.breite == 40, "jedes hat seinen Zustand"
    assert fb.objekt(R, "Regal", [120]).breite == 120, "die Argumente als eine Liste, wie bei rufe"
    assert fb.rufe(E, "offen", volles.posten) == 2 and mit.anzahl() == 1, "eine andere Datei lässt es am Leben"
    punkt = fb.objekt(W, "Punkt", 1, 2)
    assert punkt.mal(3) == 9 and fb.rufe(W, "Punkt.summe", punkt) == 3, "ein Objekt geht als seine Felder hin"
    assert punkt == fb.objekt(W, "Punkt", 1, 2) and punkt != fb.objekt(W, "Punkt", 1, 3)


@pytest.mark.parametrize("tu, meldung", [
    (lambda r, fb: r.gibtsnicht, "kein öffentliches gibtsnicht; es hat doppelt(…), lege(…), legeSpaeter(…), "
                                 "anzahl(…), gleichVoll(…), erster(…), breite, titel, fest, oben, posten"),
    (lambda r, fb: r.gibtsnicht(1), "Regal hat kein öffentliches gibtsnicht"),
    (lambda r, fb: r._posten, "Regal hat kein öffentliches _posten"),
    (lambda r, fb: r.lege(), "lege nimmt 1 Argumente, der Test gibt 0; mit Namen gehen menge"),
    (lambda r, fb: r.lege(3), "Regal.lege: "),
    (lambda r, fb: setattr(r, "fest", 4), "fest lässt sich nicht setzen"),
    (lambda r, fb: setattr(r, "titel", 4), "Regal.titel: "),
    (lambda r, fb: fb.objekt(E, "dazu", [], "Milch"), "dazu liefert kein Objekt einer Klasse des Codes; nimm rufe"),
    (lambda r, fb: fb.objekt(W, "grenze"), "grenze liefert kein Objekt"),
    (lambda r, fb: fb.objekt(W, "Stufe.hoch"), "Stufe.hoch liefert kein Objekt"),
    (lambda r, fb: fb.objekt(L, "EinkaufListe"), "bringt Flutter mit; ein Objekt daraus hält die Brücke nicht fest"),
    (lambda r, fb: fb.rufe(R, "Regal.lege", {}, "Milch"), "Regal.lege gibt nichts zurück, und was es am Objekt"),
    (lambda r, fb: fb.rufe(R, "Regal.legeSpaeter", {}, "Milch"), 'Halte das Objekt fest: o = objekt(<datei>, "Regal"'),
])
def test_was_an_einem_objekt_am_aufruf_liegt(fb, tu, meldung):
    with pytest.raises(fb.BrueckenFehler) as e:
        tu(fb.objekt(R, "Regal"), fb)
    assert meldung in str(e.value), str(e.value)


def test_eine_methode_ohne_ergebnis_darf_werfen(fb):
    """Den Fehler sieht der Test auch ohne festes Objekt, und was etwas liefert, geht weiter mit rufe."""
    for methode in ("Regal.lege", "Regal.legeSpaeter"):
        with pytest.raises(fb.DartFehler, match="Der Name fehlt."):
            fb.rufe(R, methode, {}, " ")
    assert fb.rufe(R, "Regal.anzahl", {}) == 0 and fb.rufe(R, "Regal.doppelt", {"breite": 30}) == 60


def test_ein_objekt_gilt_nur_in_seinem_test(fb, monkeypatch):
    regal = fb.objekt(R, "Regal")
    monkeypatch.setenv("PYTEST_CURRENT_TEST", "tests/test_x.py::test_danach (call)")
    assert fb.objekt(R, "Regal").posten == []
    with pytest.raises(fb.BrueckenFehler, match="Regal.lege: das Objekt gibt es nicht mehr"):
        regal.lege("Milch")
    assert repr(regal) == "Regal"


# --- (2) app ----------------------------------------------------------------------------------------------------------

def test_die_app_speichert_ueber_den_neustart(fb):
    with fb.app() as a:
        assert a.texte() == ["Einkauf", "Neuer Posten", "Dazu", "0 offen"]
        a.tippe("Neuer Posten", "Milch")
        assert a.feld("Neuer Posten") == "Milch"
        a.druecke("Dazu")
        assert a.zeigt("Milch") and a.zeigt("1 offen") and a.feld("Neuer Posten") == ""
        assert not a.haken("Milch") and not a.stil("Milch")["durchgestrichen"]
        a.tippe("Neuer Posten", "Brot")
        a.bestaetige()
        a.neustart()
        assert a.zeigt("Milch") and a.zeigt("Brot")
        assert a.gespeichert() == {"zettel": '[{"name":"Milch","menge":1,"gekauft":false},'
                                             '{"name":"Brot","menge":1,"gekauft":false}]'}


def test_jeder_test_beginnt_mit_einem_leeren_geraet(fb):
    with fb.app() as a:
        assert a.zeigt("0 offen")
        a.druecke("Dazu")
        assert a.zeigt("Der Name fehlt.")


def test_der_speicher_gilt_von_rufe_zu_app_und_ein_dialog_fragt(fb):
    fb.rufe("src/daten/speicher.dart", "speichern", [{"name": "Brot", "gekauft": True}, {"name": "Milch"}])
    with fb.app() as a:
        assert a.haken("Brot") and a.stil("Brot")["durchgestrichen"] and not a.haken("Milch")
        a.druecke("Löschen", bei="Milch")
        assert a.zeigt("Milch löschen?") and not a.zeigt("Neuer Posten"), "hinter dem Dialog ist nichts zu sehen"
        a.druecke("Abbrechen")
        assert a.zeigt("Milch")
        a.druecke("Löschen", nr=0)
        a.druecke("Ja, löschen")
        assert not a.zeigt("Brot") and a.zeigt("Milch")
    assert fb.rufe("src/daten/speicher.dart", "laden") == [{"name": "Milch", "menge": 1, "gekauft": False}]


def test_was_vorher_auf_dem_geraet_liegt(fb):
    with fb.app(gespeichert={"zettel": '[{"name":"Milch"}]'}) as a:
        assert a.texte() == ["Einkauf", "Neuer Posten", "Dazu", "1 offen", "Milch"]
    with fb.app(gespeichert={"zettel": [{"name": "Milch"}, {"name": "Öl"}], "alt": None}) as a:
        assert a.zeigt("2 offen") and a.zeigt("Öl"), "eine Liste mit dicts wird zu JSON, wie die App sie speichert"
        assert a.gespeichert() == {"zettel": '[{"name": "Milch"}, {"name": "Öl"}]'}


SPEICHER = "src/daten/speicher.dart"


def test_unlesbare_und_alte_daten_ohne_den_schluessel_zu_kennen(fb):
    """In einer Generalprobe dachte das Modell viereinhalb Minuten darüber nach, wie der Test von speicher.dart
    unlesbare Daten hinlegt, und gab auf: rufe hatte dafür keinen Weg."""
    assert fb.gespeichert() == {}, "vor dem ersten Aufruf ist das Gerät leer"
    fb.rufe(SPEICHER, "speichern", [{"name": "Milch"}])
    assert fb.gespeichert() == {"zettel": '[{"name":"Milch","menge":1,"gekauft":false}]'}
    fb.ablegen({k: "kaputt" for k in fb.gespeichert()})
    assert fb.gespeichert() == {"zettel": "kaputt"}
    with pytest.raises(fb.DartFehler, match="FormatException"):
        fb.rufe(SPEICHER, "laden")
    fb.ablegen({"zettel": '[{"name":"Brot"}]', "farbe": 3, "an": True, "worte": ["a", "b"], "mass": 1.5})
    assert fb.rufe(SPEICHER, "laden") == [{"name": "Brot", "menge": 1, "gekauft": False}]
    assert fb.gespeichert() == {"zettel": '[{"name":"Brot"}]', "farbe": 3, "an": True, "worte": ["a", "b"],
                                "mass": 1.5}
    with fb.app() as a:
        assert a.zeigt("Brot"), "und was hingelegt ist, sieht die App"
        fb.ablegen({"zettel": '[{"name":"Seife"}]'})
        a.neustart()
        assert a.zeigt("Seife") and not a.zeigt("Brot"), "auch während sie läuft"
        with pytest.raises(fb.BrueckenFehler, match="in einem dict"):
            fb.ablegen("kaputt")
    fb.ablegen({})
    assert fb.gespeichert() == {} and fb.rufe(SPEICHER, "laden") == []


def test_ablegen_geht_auch_als_erstes_und_gilt_nur_fuer_diesen_test(fb, monkeypatch):
    fb.ablegen({"zettel": '[{"name":"Milch","menge":2}]'})
    assert fb.gespeichert() == {"zettel": '[{"name":"Milch","menge":2}]'}
    monkeypatch.setenv("PYTEST_CURRENT_TEST", "test_x.py::test_ein_anderer (call)")
    assert fb.gespeichert() == {} and fb.rufe(SPEICHER, "laden") == [], "ein anderer Test beginnt leer"
    fb.ablegen({"zettel": '[{"name":"Milch","menge":2}]'})
    monkeypatch.setenv("PYTEST_CURRENT_TEST", "test_x.py::test_ein_dritter (call)")
    fb.ablegen({"zettel": '[{"name":"Öl"}]'})
    assert fb.rufe(SPEICHER, "laden") == [{"name": "Öl", "menge": 1, "gekauft": False}]


def test_ein_aufruf_den_die_bruecke_vorher_nicht_sah(fb):
    """Steht der Name nicht als Text im Aufruf, muss die Brücke mitten im Test neu starten; das Gespeicherte bleibt."""
    name = "wieViele"
    fb.rufe(SPEICHER, "speichern", [{"name": "Milch"}])
    vorher = fb._bruecke().treiber
    assert fb.rufe(SPEICHER, name, 3) == 3
    neu = fb._bruecke().treiber
    assert neu is not vorher and fb.rufe(SPEICHER, name, 2) == 2 and fb._bruecke().treiber is neu, "nun kennt sie ihn"
    with fb.app() as a:
        with pytest.raises(fb.BrueckenFehler, match="ruft der Test erst, wenn die App schon läuft"):
            fb.rufe(SPEICHER, name, 3, 4)
        assert a.zeigt("Milch"), "die App läuft weiter"


# --- (3) zeige --------------------------------------------------------------------------------------------------------

def test_ein_widget_meldet_seine_rueckrufe(fb):
    zettel = [{"name": "Brot"}, {"name": "Milch", "gekauft": True}]
    with fb.zeige(L, "EinkaufListe", zettel=zettel, beiHaken=fb.merker("haken"),
                  beiLoeschen=fb.merker("löschen")) as a:
        a.druecke("Löschen", bei="Milch")
        assert a.aufrufe["löschen"] == [[1]] and a.aufrufe["haken"] == []
        a.schalte("Milch")
        a.schalte("Brot")
        assert a.aufrufe["haken"] == [[1], [0]], "das Kästchen in der Zeile, wie ein Finger"


def test_abhaken_in_einer_zeile_deren_text_nicht_reagiert(fb):
    """In einer Generalprobe tippte der Test des Modells auf den Namen statt auf das Kästchen. Ohne Meldung stand da nur
    [] == [[1]], und der Planer suchte 90 Sekunden im Code. Einen Weg zum Kästchen gab es nicht."""
    with fb.app(gespeichert={"zettel": [{"name": "Milch"}, {"name": "Öl"}, {"name": "Öl"}]}) as a:
        with pytest.raises(AssertionError, match=r'auf „Milch“ reagiert nichts, .*Zeile drückt a.schalte\("Milch"\)$'):
            a.druecke("Milch")
        assert not a.haken("Milch")
        a.schalte("Milch")
        assert a.haken("Milch") and a.stil("Milch")["durchgestrichen"]
        a.schalte("Milch")
        assert not a.haken("Milch")
        with pytest.raises(fb.BrueckenFehler, match="„Öl“ gibt es 2-mal"):
            a.schalte("Öl")
        a.schalte("Öl", nr=1)
        assert a.haken("Öl", nr=1) and not a.haken("Öl", nr=0)
        with pytest.raises(fb.BrueckenFehler, match="bei „Einkauf“ gibt es 3 Haken; nimm einen Text aus der Zeile"):
            a.schalte("Einkauf")
    with fb.app(gespeichert={"zettel": [{"name": "Milch"}]}) as a:
        with pytest.raises(AssertionError, match="auf „Einkauf“ reagiert nichts, wenn man darauf drückt$"):
            a.druecke("Einkauf")  # der eine Haken der Seite steht weit darunter


def test_ein_link_im_text_und_eine_seite_ohne_haken(fb):
    with fb.zeige(A, "Verweis", beiMehr=fb.merker("mehr")) as a:
        a.druecke("Mehr dazu")
        assert a.aufrufe["mehr"] == [[]]
        with pytest.raises(AssertionError, match="auf „Nur Text“ reagiert nichts, wenn man darauf drückt$"):
            a.druecke("Nur Text")
        with pytest.raises(AssertionError, match="kein Haken, Schalter oder Knopf zur Wahl bei „Nur Text“; zu sehen: "):
            a.haken("Nur Text")


def test_was_nicht_zu_sehen_ist(fb):
    viele = [{"name": f"Posten {i}"} for i in range(60)]
    with fb.zeige(L, "EinkaufListe", zettel=viele, beiHaken=fb.merker("haken"), beiLoeschen=fb.merker("l")) as a:
        assert not a.zeigt("Posten 50")
        a.druecke("Löschen", bei="Posten 50")
        assert a.aufrufe["l"] == [[50]], "druecke rollt von selbst"
        with pytest.raises(AssertionError, match="„Weg“ ist nicht zu sehen; zu sehen: „Posten "):
            a.druecke("Weg")


def test_ein_formular(fb):
    with fb.zeige(A, "Formular", beiFertig=fb.merker("fertig")) as a:
        assert a.fehler("Name") is None
        a.druecke("Fertig")
        assert a.zeigt("Der Name fehlt.") and a.zeigt("Keine Zahl.")
        assert a.fehler("Name") == "Der Name fehlt." and a.fehler("Alter in Jahren") == "Keine Zahl."
        a.tippe("Name", "Ada")
        a.tippe("Alter in Jahren", "36")
        assert a.feld("#notiz") == "fest" and not a.aktiv("#notiz")
        a.druecke("Fertig")
        assert a.aufrufe["fertig"] == [["Ada", 36]]


def test_schnell_doppelt_tippen(fb):
    """Kit-BL-668: Ein Dialog, der sich gerade schließt, nimmt keinen Druck mehr an; ein Knopf, dessen Arbeit noch
    läuft, schon. Nur mal=2 zeigt den Unterschied."""
    with fb.zeige(A, "Namensfrage", beiAnlegen=fb.merker("anlegen")) as a:
        a.druecke("Anlegen", mal=2)
        assert a.aufrufe["anlegen"] == [["Arbeit"]] and not a.zeigt("Neue Liste")
    for sperre, oft in (("keine", 2), ("fragt", 1), ("grau", 1)):
        with fb.zeige(A, "Sichern", sperre=sperre, beiSichern=fb.merker("sichern")) as a:
            a.druecke("Sichern", mal=2)
            assert a.aufrufe["sichern"] == [[]] * oft, sperre
            a.druecke("Sichern")
            assert a.aufrufe["sichern"] == [[]] * (oft + 1), "einzeln gedrückt ist die Arbeit davor schon fertig"
            for falsch in (0, 6, True, "2"):
                with pytest.raises(fb.BrueckenFehler, match="mal ist eine Zahl von 1 bis 5"):
                    a.druecke("Sichern", mal=falsch)


def test_noch_einmal_druecken_obwohl_der_dialog_zu_ist(fb):
    """Kit-BL-668: So war ein Test rot, weil die App das Richtige tat. Das liegt am Test, nicht am Code."""
    zu = (r"„{0}“ stand in einem Dialog oder auf einer Seite, und die hat der Druck davor geschlossen; .* "
          r"a\.druecke\(\"{0}\", mal=2\)$")
    with fb.zeige(A, "Namensfrage", beiAnlegen=fb.merker("anlegen")) as a:
        a.druecke("Anlegen")
        assert not a.zeigt("Anlegen") and a.texte() == [], "nachsehen ändert nichts daran"
        with pytest.raises(fb.BrueckenFehler, match=zu.format("Anlegen")):
            a.druecke("Anlegen")
        with pytest.raises(AssertionError, match="„Anlegen“ ist nicht zu sehen; zu sehen ist kein Text"):
            a.druecke("Anlegen")  # davor steht jetzt der gescheiterte Druck, nicht der, der den Dialog schloss
    with fb.app(gespeichert={"zettel": [{"name": "Milch"}, {"name": "Öl"}]}) as a:
        a.druecke("Löschen", bei="Milch")
        a.druecke("Ja, löschen")
        with pytest.raises(fb.BrueckenFehler, match=zu.format("Ja, löschen")):
            a.druecke("Ja, löschen")
        a.druecke("Löschen", bei="Öl")
        a.druecke("Ja, löschen")
        a.warte(1)
        with pytest.raises(AssertionError, match="„Ja, löschen“ ist nicht zu sehen"):
            a.druecke("Ja, löschen")  # dazwischen geschah etwas anderes: So meint es niemand als Doppeltippen
    with fb.zeige(A, "Namensfrage", beiAnlegen=fb.merker("anlegen")) as a:
        a.druecke("Anlegen")
        with pytest.raises(AssertionError, match="„Rückgängig“ ist nicht zu sehen; zu sehen ist kein Text"):
            a.druecke("Rückgängig")  # ein anderer Knopf, der fehlt: Das kann der Fehler sein


def test_noch_einmal_druecken_auf_derselben_seite(fb):
    """Kit-BL-668: Zweimal „Weg“ bei zwei Posten ist ein guter Test; nimmt der erste Druck beide, liegt es am Code."""
    with fb.zeige(A, "Stapel", alle=False) as a:
        a.druecke("Weg", nr=0)
        a.druecke("Weg", nr=0)
        assert a.zeigt("noch 0")
    with fb.zeige(A, "Stapel", alle=True) as a:
        a.druecke("Weg", nr=0)
        with pytest.raises(AssertionError, match="„Weg“ ist nicht zu sehen; zu sehen: „noch 0“"):
            a.druecke("Weg", nr=0)


# --- (4) Material -----------------------------------------------------------------------------------------------------

def test_auswahl_und_schalter(fb):
    with fb.zeige(A, "Alles", titel="Bunt", beiStufe=fb.merker("stufe"), punkt={"x": 1, "y": 2}) as a:
        assert a.zeigt("Punkt: 1/2 P") and a.stil("Bunt")["fett"] and a.stil("Bunt")["farbe"] == "#F44336"
        a.druecke("hoch")
        assert a.aufrufe["stufe"] == [["hoch"]] and a.haken("hoch") and not a.haken("mittel")
        for name in ("Dunkel", "Blau", "Obst"):
            assert not a.haken(name), name
            a.druecke(name)
            assert a.haken(name), name
        assert a.zeigt("Wahl: blau") and not a.haken("Brot")
        for name in ("Dunkel", "Rot", "Brot", "niedrig"):
            vorher = a.haken(name)
            a.schalte(name)
            assert a.haken(name) is not vorher, name
        assert a.aufrufe["stufe"][-1] == ["niedrig"] and not a.haken("Blau") and not a.haken("Dunkel")
        with pytest.raises(AssertionError, match="auf „Bunt“ reagiert nichts"):
            a.druecke("Bunt")
        a.druecke("Farbe wählen")
        a.druecke("Grün")
        assert a.zeigt("Farbe: grün")


def test_kalender_menue_und_meldung(fb):
    with fb.zeige(A, "Alles", titel="Bunt") as a:
        a.druecke("Tag wählen")
        a.druecke("15")
        a.druecke("OK")
        assert a.zeigt("Tag: 15.6.")
        a.druecke("Mehr")
        a.druecke("Zwei")
        assert a.zeigt("Gewählt: zwei")
        a.warte(6)
        assert not a.zeigt("Gewählt: zwei")


def test_ein_tag_in_einem_anderen_monat(fb):
    """Welle S92a: In der Generalprobe tippte ein Test auf „7“, ohne OK und ohne den Monat zu kennen."""
    tag = datetime.date
    with fb.zeige(A, "Alles", titel="Bunt") as a:
        with pytest.raises(AssertionError, match="kein Kalender ist offen; drück zuerst .*„Tag wählen“"):
            a.waehle_tag(tag(2026, 12, 24))
        a.druecke("Tag wählen")
        for falsch in (tag(2025, 12, 31), tag(2027, 1, 2)):
            with pytest.raises(AssertionError, match=f"01.2026 bis zum 01.01.2027, der {falsch:%d.%m.%Y} fehlt darin"):
                a.waehle_tag(falsch)
        a.waehle_tag(tag(2027, 1, 1))
        assert a.zeigt("Tag: 1.1.") and not a.zeigt("Datum auswählen"), "Der letzte Tag gilt noch, und OK ist gedrückt."
        a.druecke("Tag: 1.1.")
        a.waehle_tag(tag(2026, 2, 28))
        assert a.zeigt("Tag: 28.2.")
        with pytest.raises(fb.BrueckenFehler, match=r"waehle_tag braucht einen Tag, etwa date\(2027, 1, 7\)"):
            a.waehle_tag("07.01.2027")
    with fb.zeige(A, "Werktage", beiTag=fb.merker("tag")) as a:
        with pytest.raises(AssertionError, match=r"der 26\.12\.2026 ist im Kalender gesperrt"):
            a.waehle_tag(tag(2026, 12, 26))
        a.waehle_tag(datetime.datetime(2026, 12, 24, 23, 59))
        assert a.aufrufe["tag"] == [["2026-12-24T00:00:00.000"]], "Ein Kalender kennt keine Uhrzeit, und OK fehlt."


def test_ein_menue_zeigt_seine_eintraege_erst_offen(fb):
    """DropdownMenu legt sie schon geschlossen an, nur um ihre Breite zu messen."""
    with fb.zeige(A, "Groesse", beiWahl=fb.merker("wahl")) as a:
        assert a.texte() == ["Größe"]
        with pytest.raises(AssertionError, match="„Groß“ ist nicht zu sehen; zu sehen: „Größe“"):
            a.druecke("Groß")
        a.druecke("Größe")
        assert a.zeigt("Klein")
        a.druecke("Groß")
        assert a.aufrufe["wahl"] == [["l"]] and a.feld("Größe") == "Groß"


def test_flutter_spricht_deutsch(fb):
    """Wie in der App, die im Gerüst des Kits steht: Was Flutter selbst beschriftet, liest auch der Mensch so."""
    with fb.zeige(A, "Alles", titel="Bunt") as a:
        a.druecke("Tag wählen")
        assert a.zeigt("Datum auswählen")
        a.druecke("Abbrechen")
        assert a.zeigt("Tag wählen")


def test_eine_zeile_an_einen_anderen_platz_ziehen(fb):
    with fb.zeige(A, "Reihe", worte=["eins", "zwei", "drei"], beiTausch=fb.merker("tausch")) as a:
        a.ziehe("eins", auf="drei")
        a.ziehe("drei", auf="zwei")
        assert a.aufrufe["tausch"] == [[0, 2], [2, 1]]
    for viele in (40, 18):  # die erste Zeile gibt es nach dem Rollen nicht mehr, oder sie steht knapp über dem Rand
        with fb.zeige(A, "Reihe", worte=[f"Wort {i}" for i in range(viele)], beiTausch=fb.merker("tausch")) as a:
            with pytest.raises(fb.BrueckenFehler, match="nicht zugleich zu sehen"):
                a.ziehe("Wort 0", auf=f"Wort {viele - 1}")


def test_zeit_gesten_und_eine_zweite_seite(fb):
    with fb.zeige(A, "Alles", titel="Bunt") as a:
        a.druecke("Uhr an")
        a.warte(3)
        a.rolle("Uhr an")
        assert {"Sekunden: 3", "Sekunden: 4"} & set(a.texte()), a.texte()
        assert not a.aktiv("Gesperrt") and a.aktiv("Uhr an")
        a.druecke("Gesperrt")  # erlaubt: So prüft ein Test, dass dann nichts geschieht
        a.wische("links", "Wisch mich")
        assert not a.zeigt("Wisch mich")
        a.halte("Halt mich")
        a.rolle("Wahl: gehalten")
        a.druecke("Weiter")
        assert a.texte() == ["Zweite Seite", "Hier ist nichts."]
        a.zurueck()
        assert not a.zeigt("Zweite Seite")


# --- (5) was schiefgeht -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("knopf, meldung", [("Wirft", "kaputt"), ("Wirft später", "später kaputt"),
                                            ("Teilt", "IntegerDivisionByZero|division by zero")])
def test_eine_ausnahme_beim_druecken(fb, knopf, meldung):
    with fb.zeige(A, "Alles", titel="Bunt") as a:
        with pytest.raises(fb.DartFehler, match=meldung) as e:
            a.druecke(knopf)
        assert e.value.ort.startswith("src/"), e.value.ort
        a.rolle("Bunt")  # die App lebt weiter


def test_ein_ueberlauf_und_ein_fehler_beim_bauen(fb):
    with fb.zeige(A, "ZuBreit", 100) as a:
        assert a.zeigt("rechts")
    with pytest.raises(fb.DartFehler, match="Ueberlauf"):
        with fb.zeige(A, "ZuBreit", 500):
            pass
    with pytest.raises(fb.DartFehler, match="division by zero|DivisionByZero"):
        with fb.zeige(A, "WirftBeimBauen"):
            pass
    with pytest.raises(fb.DartFehler, match="Trailing widget consumes the entire tile width") as e:
        with fb.zeige(A, "ZeileZuVoll"):
            pass
    zeile = 1 + next(i for i, z in enumerate(DATEIEN[A].split("\n")) if "SizedBox(width: 5000)" in z)
    assert e.value.ort == f"{A}:{zeile}", "der Baustein der App, nicht der im Paket"
    with fb.zeige(A, "LaedtEwig") as a:
        assert a.texte() == [], "ein Kreis, der sich ewig dreht, hält den Test nicht auf"


# --- (6) Code, der sich nicht übersetzen lässt ------------------------------------------------------------------------

def test_kaputter_code_trifft_nur_wer_ihn_laedt(fb):
    laeuft = None
    for _ in range(2):
        with pytest.raises(RuntimeError, match=r"die Brücke zu Flutter scheiterte: src/oberflaeche/kaputt\.dart:7:\d+: "
                                               r"The getter 'gibtsNicht'"):
            with fb.zeige("src/oberflaeche/kaputt.dart", "Kaputt", text="a"):
                pass
        if laeuft:
            assert fb._bruecke().treiber is laeuft and laeuft.laeuft(), "die App bleibt für die anderen Tests"
        with fb.zeige(A, "ZuBreit", 100) as a:
            assert a.zeigt("rechts")
        laeuft = fb._bruecke().treiber
    with pytest.raises(RuntimeError, match=r"die Brücke zu Flutter scheiterte: src/logik/falsch\.dart:1:\d+: "):
        fb.rufe("src/logik/falsch.dart", "summe", 1, 2)
    with fb.zeige(A, "ZuBreit", 100) as a:
        assert a.zeigt("rechts")


def test_ein_falscher_name_im_aufruf(fb):
    with pytest.raises(RuntimeError, match="ZuBreit passt nicht zum Aufruf im Test"):
        with fb.zeige(A, "ZuBreit", weite=3):
            pass
    with pytest.raises(fb.BrueckenFehler, match="Neu gibt es in src/oberflaeche/alles.dart nicht"):
        with fb.zeige(A, "Neu"):
            pass


# --- (7) Fristen ------------------------------------------------------------------------------------------------------

def test_eine_schleife_endet_mit_einem_satz(fb, monkeypatch):
    monkeypatch.setattr(fb, "FRIST_S", 1.5)
    start = time.monotonic()
    with pytest.raises(RuntimeError, match="Der Code lief länger als 1.5 s"):
        fb.rufe(W, "schleife")
    assert time.monotonic() - start < 20
    assert fb.rufe(W, "teile", 4, 2) == 2


def test_die_app_haengt_oder_bricht_ab(fb, monkeypatch):
    with fb.zeige(B, "Boese") as a:
        with pytest.raises(RuntimeError, match="Die App brach ab"):
            a.druecke("Ende")
    with fb.zeige(B, "Boese") as a:
        a.druecke("Druckt")
        monkeypatch.setattr(fb, "FRIST_S", 1.5)
        with pytest.raises(RuntimeError, match="Der Code lief länger als 1.5 s"):
            a.druecke("Hängt")


# --- (8) nichts bleibt liegen -----------------------------------------------------------------------------------------

def test_am_ende_bleibt_nur_was_der_naechste_lauf_braucht(fb):
    """Was Flutter für einen Lauf schreibt, sind 150 MB."""
    with fb.zeige(A, "ZuBreit", 100):
        temp = fb._bruecke().treiber.temp
        assert temp.is_dir()
    fb._bruecke().ende()
    assert not temp.exists() and (temp.parent / ".dart_tool").is_dir()


@pytest.mark.skipif(os.name == "nt" or shutil.which("sh") is None, reason="die Wache ist ein Skript für sh")
def test_mit_dem_lauf_endet_was_er_startete(fb, tmp_path):
    marke = tmp_path / "lebt"
    lauf = subprocess.Popen(["sh", "-c", fb.WACHE, "flutterbruecke", "sh", "-c", f"echo $$ > {marke}; sleep 300"],
                            stdin=subprocess.PIPE, start_new_session=True)
    ende = time.monotonic() + 10
    while not (marke.is_file() and marke.read_text().strip()) and time.monotonic() < ende:
        time.sleep(0.02)
    kind = int(marke.read_text())
    os.kill(kind, 0)
    lauf.stdin.close()  # so endet auch ein Lauf, den jemand mit kill -9 beendet
    lauf.wait(timeout=10)
    ende = time.monotonic() + 10
    while time.monotonic() < ende:
        try:
            os.kill(kind, 0)
        except ProcessLookupError:
            return
        time.sleep(0.02)
    raise AssertionError("der Kindprozess lebt noch")
