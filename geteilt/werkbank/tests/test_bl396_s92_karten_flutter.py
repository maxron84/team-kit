"""Skizze H, Welle S92 (Kit-BL-396): die Karten für Flutter, und dass stimmt, was darin steht.

DER ANLASS
    Das nächste Feldprojekt ist eine App in Flutter. In der Probe (proben/flutter) schrieb das lokale Modell dieselben
    Fehler wieder und wieder: const vor AppBar, labelText an TextField statt in seiner decoration, das alte Material
    neben dem neuen. Die Karten (wissen/flutter) nennen sie, mit der Meldung, die Dart dazu gibt. Flutter ändert sich
    mit jeder Ausgabe: Eine Karte, die nicht mehr stimmt, wäre schlimmer als keine. Darum läuft hier jedes Beispiel, und
    was „Nicht so“ zitiert, muss wirklich so kommen.

WAS HIER GEPRUEFT WIRD
    (1) Der Index nennt jede Karte und umgekehrt, keine ist länger als die Grenze, kein Beispiel lädt das alte Material.
    (2) Die Beispiele ergeben zusammen eine App. Sie besteht, was plan von einer Vorlage verlangt, und die
        Mindestqualität samt dart analyze; ein Stück ohne Pfad steht wörtlich in einer ihrer Dateien.
    (3) Die App lässt sich bedienen, auch mit unlesbaren Daten, langen Titeln, quer und bis zur letzten Zeile.
    (4) Jeder Test aus dem Beispiel der Karte tests ist grün.
    (5) Was die Karten als falsch zitieren, scheitert mit genau dieser Meldung; was sie über Dart sagen, stimmt, und die
        neuen Namen, die sie statt der alten nennen, gibt es.
    (6) Welche Karten eine Stufe bekommt, sagt der Ordner ihrer Datei.
Ohne Flutter und ohne seine Pakete (flutter pub get einmal im Netz) laufen nur (1), (6) und das Wörtliche aus (2).
"""
import ast
import dataclasses
import datetime
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

import bauauftrag
import dartguete
import dartteile
import planer
import wege
import wissen

WERKBANK = Path(__file__).resolve().parents[1]
ORDNER = wissen.ORDNER / "flutter"
DART = pytest.mark.skipif(dartteile.dart() is None, reason="Flutter fehlt")
SEITE = "src/oberflaeche/ausleihen_seite.dart"
NEU = "src/oberflaeche/neue_ausleihe_seite.dart"
LOGIK = "src/logik/ausleihen.dart"
WEITER = "src/oberflaeche/weitergeben.dart"
LISTEN = "src/oberflaeche/listen_seite.dart"
TAG = "src/logik/datum.dart"
FAKTEN = "src/logik/fakten.dart"
FALSCH = "src/oberflaeche/bild_bleibt_alt.dart"
HEUTE = "src/oberflaeche/heute.dart"
TESTS = "tests/test_ausleihen.py"
EMIL = {"titel": "Emil", "bis": "2026-12-24"}


def _zaeune():
    """Je Codezaun der Karten (Karte, Sprache, der Pfad aus der Zeile davor oder None, Code)."""
    for k in wissen.index("flutter"):
        zeilen = wissen.lesen("flutter", k).split("\n")
        for i, z in enumerate(zeilen):
            if re.fullmatch(r"```\w+", z):
                m = re.match(r"`((?:src|tests)/[^`]+)`", zeilen[i - 1])
                yield k.datei, z[3:], m and m.group(1), "\n".join(zeilen[i + 1:zeilen.index("```", i + 1)]) + "\n"


ZAEUNE = list(_zaeune())
APP = {pfad: code for _, _, pfad, code in ZAEUNE if pfad}


# --- (5) falscher Code: Karte, was darin steht, was Dart sagt, der Code -----------------------------------------------

UI = "import 'package:material_ui/material_ui.dart';\n"
MATERIAL = "import 'package:flutter/material.dart'"


def _widget(baum, davor="", importe=UI):
    return (f"{importe}\nclass Falsch extends StatelessWidget {{\n  Falsch({{super.key}});\n\n{davor}  @override\n"
            f"  Widget build(BuildContext context) => {baum};\n}}\n")


def _seite(davor, baum, mit=""):
    return (f"{UI}\nclass Falsch extends StatefulWidget {{\n  const Falsch({{super.key}});\n\n  @override\n"
            f"  State<Falsch> createState() => _FalschState();\n}}\n\n"
            f"class _FalschState extends State<Falsch>{mit} {{\n{davor}\n"
            f"  @override\n  Widget build(BuildContext context) => {baum};\n}}\n")


UEBERSETZT_NICHT = {
    "beschriftung": ("eingaben", "No named parameter with the name 'labelText'", None,
                     _widget("TextField(labelText: 'Titel', errorText: null)")),
    "umlaut": ("stil", "The non-ASCII character 'ä' (U+00E4) can't be used in identifiers", None,
               _widget("Text('$_lädtGerade')", "  bool get _lädtGerade => true;\n\n")),
    "beide": ("fallen", "'TextField' is imported from both", None,
              _widget("const TextField()", importe=f"{MATERIAL};\n{UI}")),
    "versteckt": ("fallen", "hide TextField;", r"'InputDecoration' is imported from both",
                  _widget("const TextField(decoration: InputDecoration())",
                          importe=f"{MATERIAL} hide TextField;\n{UI}")),
    "feste_leiste": ("fallen", "nie `const AppBar(…)`", r"Cannot invoke a non-'const' constructor",
                     _widget("Scaffold(appBar: const AppBar(title: Text('a')))")),
    "feste_liste": ("fallen", "Eine Liste mit\n  einem Knopf ist nie `const`", r"Not a constant expression",
                    _widget("Column(children: const [FilledButton(onPressed: _tue, child: Text('a'))])",
                            "  void _tue() {}\n\n")),
    "dialog": ("dialoge", "`if (await showDialog<bool>(…))`", r"'bool\?'.* 'bool'",
               _widget("const Text('a')", "  Future<void> f(BuildContext context) async {\n    if (await "
                       "showDialog<bool>(context: context, builder: (_) => const Text('b'))) {}\n  }\n\n")),
    "feld": ("fallen", "`if (_bis != null) Text(datumText(_bis))`", r"'DateTime\?'.* 'DateTime'",
             _widget("Column(children: [if (_bis != null) Text(datumText(_bis))])", "  DateTime? _bis;\n\n",
                     f"{UI}\nimport '../logik/datum.dart';\n")),
    "paket": ("weitergeben", "Not found: 'package:file_picker/file_picker.dart'", None,
              _widget("const Text('a')", importe=f"import 'package:file_picker/file_picker.dart';\n{UI}")),
    "argument": ("fehler", "`throw ArgumentError.message('…')`", r"'ArgumentError\.message'",
                 _widget("throw ArgumentError.message('a')")),
    **{f"alt_{i}": ("fallen", name, "'" + name.split("(")[-1].rstrip(":") + "'", _widget(baum)) for i, (name, baum)
       in enumerate((("RaisedButton", "RaisedButton(onPressed: null)"), ("FlatButton", "FlatButton(onPressed: null)"),
                     ("styleFrom(primary:", "TextButton(style: TextButton.styleFrom(primary: Colors.red))"),
                     ("headline6", "Text('a', style: Theme.of(context).textTheme.headline6)"),
                     ("bodyText1", "Text('a', style: Theme.of(context).textTheme.bodyText1)"),
                     ("accentColor", "Theme(data: ThemeData(accentColor: Colors.red), child: const Text('a'))"),
                     ("CardTheme", "Theme(data: ThemeData(cardTheme: CardTheme()), child: const Text('a'))")))},
}
SCHEITERT = {
    "spalte": ("oberflaeche", "Vertical viewport was given unbounded height", None,
               _widget("Column(children: [ListView()])")),
    "reihe": ("oberflaeche", "cannot have an unbounded width", None, _widget("Row(children: [TextField()])")),
    "zeile": ("oberflaeche", "consumes the entire tile width", None,
              _widget("ListTile(title: Text('a'), trailing: Row(children: [Text('b')]))")),
    "altes_feld": ("fallen", "No Material widget found", None, _widget("TextField()", importe=f"{MATERIAL};\n")),
    "start": ("dialoge", "was called before … initState() completed", r"was called before .*initState\(\) completed",
              _seite("  @override\n  void initState() {\n    super.initState();\n    showDialog<void>(context: "
                     "context, builder: (_) => const Text('b'));\n  }\n", "const Text('a')")),
    "reiter": ("reiter", "multiple tickers were\n  created", "multiple tickers were created",
               _seite("  @override\n  void initState() {\n    super.initState();\n    TabController(length: 1, vsync: "
                      "this);\n    TabController(length: 2, vsync: this);\n  }\n", "const Text('a')",
                      " with SingleTickerProviderStateMixin")),
}
DAZU = {
    **{f"src/falsch/{name}.dart": code for name, (*_, code) in {**UEBERSETZT_NICHT, **SCHEITERT}.items()},
    "src/falsch/zu_spaet.dart": _widget(
        "TextButton(\n    onPressed: () => Navigator.push(context, MaterialPageRoute<void>(builder: (_) => const "
        "ZuSpaet())),\n    child: const Text('Hin'),\n  )") + """
class ZuSpaet extends StatefulWidget {
  const ZuSpaet({super.key});

  @override
  State<ZuSpaet> createState() => _ZuSpaetState();
}

class _ZuSpaetState extends State<ZuSpaet> {
  Future<void> _tue() async {
    await Future<void>.delayed(const Duration(seconds: 2));
    setState(() {});
  }

  @override
  Widget build(BuildContext context) => Scaffold(body: TextButton(onPressed: _tue, child: const Text('Später')));
}
""",
    # Die Seite zum Beispiel der Karte reiter; dazu: Listen, die außer Emil und Mia schon da sind
    LISTEN: f"""import 'dart:math';

{UI}
import '../logik/sortierung.dart';
import 'fragen.dart';

class ListenSeite extends StatefulWidget {{
  final List<String> dazu;

  const ListenSeite({{super.key, this.dazu = const []}});

  @override
  State<ListenSeite> createState() => _ListenSeiteState();
}}

class _ListenSeiteState extends State<ListenSeite> {{
STUECK
  int _bereich = 0;

  @override
  void initState() {{
    super.initState();
    _namen = [..._namen, ...widget.dazu]..sort(nachAlphabet);
  }}

  void _weg() {{
    final neu = [..._namen]..removeAt(_offen);
    setState(() {{
      _namen = neu;
      _offen = min(_offen, neu.length - 1);
    }});
  }}

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: _leiste(),
    body: _bereich == 1
        ? Text('${{_namen.length}} Listen')
        : TextButton(onPressed: _namen.length > 1 ? _weg : null, child: Text('Liste von ${{_namen[_offen]}} löschen')),
    bottomNavigationBar: NavigationBar(
      selectedIndex: _bereich,
      onDestinationSelected: (i) => setState(() => _bereich = i),
      destinations: const [
        NavigationDestination(icon: Icon(Icons.list), label: 'Listen'),
        NavigationDestination(icon: Icon(Icons.numbers), label: 'Zahlen'),
      ],
    ),
  );
}}
""".replace("STUECK\n", next("".join(f"  {z}\n" if z else "\n" for z in code.split("\n"))
                               for karte, _, pfad, code in ZAEUNE if karte == "reiter.md" and not pfad)),
    FALSCH: f"""{UI}
class BildBleibtAlt extends StatefulWidget {{
  const BildBleibtAlt({{super.key}});

  @override
  State<BildBleibtAlt> createState() => _BildBleibtAltState();
}}

class _BildBleibtAltState extends State<BildBleibtAlt> {{
  int _zahl = 0;
  int _geladen = 0;

  Future<int> _laden() async => ++_geladen;

  @override
  Widget build(BuildContext context) {{
    final titel = TextEditingController();
    return Column(
      children: [
        TextField(controller: titel, decoration: const InputDecoration(labelText: 'Titel')),
        FutureBuilder<int>(future: _laden(), builder: (_, stand) => Text('geladen: ${{stand.data}}')),
        TextButton(onPressed: () => _zahl++, child: Text('Zahl $_zahl')),
        TextButton(onPressed: () => setState(() {{}}), child: const Text('Zeichnen')),
      ],
    );
  }}
}}
""",
    # Die Namen von heute aus der Karte fallen und eine feste Liste, in der jeder Knopf tot ist
    HEUTE: f"""{UI}
class Heute extends StatelessWidget {{
  const Heute({{super.key}});

  @override
  Widget build(BuildContext context) => Theme(
    data: ThemeData(
      colorScheme: ColorScheme.fromSeed(seedColor: Colors.teal),
      cardTheme: const CardThemeData(),
    ),
    child: PopScope(
      child: Column(
        children: [
          Text('groß', style: Theme.of(context).textTheme.titleLarge),
          Text('klein', style: Theme.of(context).textTheme.bodyLarge),
          ElevatedButton(
            style: ElevatedButton.styleFrom(backgroundColor: Colors.teal.withValues(alpha: 0.5)),
            onPressed: () {{}},
            child: const Text('Knopf'),
          ),
          TextButton(
            style: ButtonStyle(foregroundColor: WidgetStateProperty.all(Colors.black)),
            onPressed: () {{}},
            child: const Text('flach'),
          ),
          Switch(value: true, activeThumbColor: Colors.teal, onChanged: (_) {{}}),
          RadioGroup<int>(groupValue: 1, onChanged: (_) {{}}, child: const Radio(value: 1)),
          const Row(children: [FilledButton(onPressed: null, child: Text('tot'))]),
          Expanded(
            child: ReorderableListView(
              onReorderItem: (alt, neu) {{}},
              children: const [Text('Zeile', key: ValueKey('zeile'))],
            ),
          ),
        ],
      ),
    ),
  );
}}
""",
    FAKTEN: """import 'dart:convert';

import 'datum.dart';

/// Was die Karten fallen, logik und fehler über Dart sagen, nachgerechnet.
Future<Map<String, Object?>> stimmt() async {
  final liste = [1];
  final dieselbe = liste;
  final neue = [...liste];
  liste.clear();
  final dreimal = List.filled(3, <int>[])..first.add(1);
  final mitternacht = DateTime(2026, 12, 24);
  return {
    'dieselbe und eine neue Liste': [dieselbe.length, neue.length],
    'dreimal dieselbe': dreimal,
    'geteilt': [7 / 2, 7 ~/ 2, (0 / 0).isNaN],
    'sortiert': ['Äpfel', 'apfel', 'Zebra']..sort(),
    'Gleiche bleiben stehen': [for (final n in [20, 60]) _ruhig([for (var i = 0; i < n; i++) (i, i % 3)])],
    'erster': <int>[].firstOrNull,
    'gleicher Inhalt': _Wert(liste.length) == _Wert(liste.length),
    'derselbe Tag': [DateTime.utc(2026, 12, 24) == mitternacht, tageVonBis(DateTime.utc(2026, 12, 24), mitternacht)],
    'kein Tag im Kalender': '${DateTime.parse('2026-02-30')}',
    'Zeitumstellung': [
      DateTime(2026, 3, 20).add(const Duration(days: 28)).hour,
      DateTime(2026, 4).difference(DateTime(2026, 3)).inDays,
      tageVonBis(DateTime(2026, 3), DateTime(2026, 4)),
    ],
    'morgen um 0 Uhr': DateTime(2026, 12, 28).difference(DateTime(2026, 12, 27, 12)).inDays,
    'letzter Tag': [DateTime(2026, 2 + 1, 1).day - 1, letzterTag(2026, 2)],
    'Meldung': '${ArgumentError('Bitte einen Titel eingeben.')}',
    'gefangen mit await': await _faengt(warten: true),
    'gefangen ohne await': await _faengt(warten: false),
  };
}

/// Ob sort allein die Reihenfolge der Gleichen hält: Je Paar die Stelle und das, wonach es sortiert.
bool _ruhig(List<(int, int)> liste) {
  liste.sort((a, b) => a.$2.compareTo(b.$2));
  return liste.indexed.skip(1).every((e) => liste[e.$1 - 1].$2 != e.$2.$2 || liste[e.$1 - 1].$1 < e.$2.$1);
}

class _Wert {
  final int wert;
  const _Wert(this.wert);
}

Future<bool> _faengt({required bool warten}) async {
  final scheitert = Future<void>.error(const FormatException('weg'));
  try {
    if (warten) {
      await scheitert;
    } else {
      scheitert.ignore();
    }
    return false;
  } on FormatException {
    return true;
  }
}

/// Was nach den Karten wirft; [fall] nennt es.
Object? wirft(String fall) => switch (fall) {
  'deutsches Datum' => DateTime.parse('24.12.2026'),
  'feste Liste' => (const <int>[] as List)..add(1),
  'erster' => <int>[].first,
  'Text' => int.parse('zwei'),
  'neues Feld' => (jsonDecode('{}') as Map<String, dynamic>)['verlaengert'] as int,
  'Liste' => jsonDecode('[{}]') as List<Map<String, dynamic>>,
  'Kommazahl' => jsonDecode('3') as double,
  _ => null,
};
""",
}


# --- (1) und (2) ohne Flutter -----------------------------------------------------------------------------------------

def test_index_und_karten():
    karten = [k.datei for k in wissen.index("flutter")]
    assert len(karten) == 13 and sorted([*karten, wissen.INDEX]) == sorted(p.name for p in ORDNER.iterdir())
    for name in (*karten, wissen.INDEX):
        text = (ORDNER / name).read_text(encoding="utf-8")
        assert bauauftrag.schaetze(text) <= wissen.GRENZE_KARTE_TOKEN, f"{name}: {bauauftrag.schaetze(text)} Token"
        assert "flutter run" not in text, f"{name}: Der Mensch startet die App mit werkbank.py app (flutterapp.py)."
    for karte, sprache, _, code in ZAEUNE:
        rest = code.replace("import 'package:flutter/services.dart';", "")  # die Zwischenablage (Welle S93)
        assert "package:flutter/" not in rest, f"{karte}: Widgets kommen nur aus material_ui"
        assert sprache == ("python" if karte == "tests.md" else "dart"), karte


def test_die_beispiele_sind_eine_app_und_jedes_stueck_steht_darin():
    assert sorted(APP) == sorted((
        "src/main.dart", SEITE, NEU, "src/oberflaeche/ausleihen_liste.dart", "src/oberflaeche/fragen.dart", LOGIK, TAG,
        "src/logik/eingabe.dart", "src/logik/sortierung.dart", "src/logik/weitergeben.dart", "src/daten/speicher.dart",
        WEITER, TESTS))
    assert all(f"`{Path(p).name}`" in (index := (ORDNER / wissen.INDEX).read_text(encoding="utf-8"))
               or f"`{p[4:]}`" in index for p in APP if p != TESTS), "Der Index nennt jede Datei der App."
    stuecke = [(karte, code) for karte, _, pfad, code in ZAEUNE if not pfad]
    assert [k for k, _ in stuecke] == ["reiter.md", "dialoge.md", "fehler.md"]
    for karte, code in stuecke:
        for teil in code.rstrip("\n").split("\n\n"):
            methode = "\n".join("  " + z for z in teil.split("\n")) + "\n"
            assert any(methode in datei for datei in (*APP.values(), DAZU[LISTEN])), (
                f"{karte}: steht in keiner Datei der App:\n{teil}")
    assert "debugShowCheckedModeBanner: false," in APP["src/main.dart"], "sonst steht DEBUG rot in der Ecke"


@pytest.mark.parametrize("datei, titel, karten", [
    ("src/main.dart", "Der Start", ["geruest"]),
    ("src/logik/ausleihen.dart", "Ausleihen und ihre Regeln", ["logik", "fehler"]),
    ("src/logik/frist.dart", "Wann eine Ausleihe überfällig ist", ["logik", "fallen"]),
    ("src/daten/speicher.dart", "Speichern und laden", ["speicher"]),
    ("src/oberflaeche/ausleihen_liste.dart", "Die Liste", ["oberflaeche"]),
    ("src/oberflaeche/ausleihen_seite.dart", "Eine Seite fragt vor dem Löschen", ["zustand", "dialoge"]),
    ("src/oberflaeche/hauptseite.dart", "Die Liste kopieren und einfügen", ["zustand", "weitergeben"]),
    ("src/oberflaeche/hauptseite.dart", "Hauptseite mit Tab-Leiste und Dialog", ["zustand", "reiter", "dialoge"]),
    ("src/oberflaeche/kopf.dart", "Je Liste ein Reiter", ["oberflaeche", "reiter"]),
    ("src/logik/uebertragen.dart", "Die Liste als Text exportieren und importieren", ["logik", "weitergeben"]),
    ("app/oberflaeche/neu.dart", "Ein Formular mit Kalender", ["oberflaeche", "eingaben"])])
def test_der_ordner_der_datei_waehlt_die_karten(datei, titel, karten):
    s = {"nr": 1, "titel": titel, "datei": datei, "neu": True, "funktionen": [], "inhalt": "eine App"}
    a = {"text": "Die App speichert alles, prüft jede Eingabe und startet in main.dart.",
         "sprache": wege.SPRACHEN["flutter"]}
    gewaehlt = [k.datei[:-3] for k, _ in planer._wissen(a, s)]
    assert gewaehlt[:len(karten)] == karten and "tests" not in gewaehlt, gewaehlt
    assert "geruest" not in gewaehlt or datei == "src/main.dart", gewaehlt


@DART
def test_plan_und_bau_naehmen_die_beispiele():
    for pfad, code in APP.items():
        if pfad != TESTS:
            sprache = dataclasses.replace(wege.SPRACHEN["flutter"], datei=pfad)
            planer.vorlage_lesen(f"**Umsetzung:** legt die Datei an.\n\n```dart\n{code}```", True, sprache)
            assert dartguete.befunde(code, "probe", pfad) == [], pfad


# --- Die App in der Brücke --------------------------------------------------------------------------------------------

@pytest.fixture(scope="module")
def fb(tmp_path_factory):
    """Die Brücke im Projekt aus den Karten, dazu der falsche Code; wie in test_bl396_s92_flutterbruecke mit derselben
    pubspec.yaml und Werkstatt, damit der zweite Lauf warm ist. test_alle.py nennt der Brücke jeden Aufruf: So übersetzt
    sie alles auf einmal."""
    projekt = tmp_path_factory.mktemp("karten")
    dateien = {**APP, **DAZU, "pubspec.yaml": (
        "name: probe\npublish_to: 'none'\nversion: 1.0.0+1\nenvironment:\n  sdk: ^3.14.0\ndependencies:\n  flutter:\n"
        "    sdk: flutter\n  material_ui: ^1.1.0\n  shared_preferences: ^2.5.6\ndev_dependencies:\n  flutter_test:\n"
        "    sdk: flutter\nflutter:\n  uses-material-design: true\n"),
        "tests/test_alle.py": Path(__file__).read_text(encoding="utf-8") + "".join(
            f'\nzeige("{p}", "Falsch")\n' for p in DAZU if p.startswith("src/falsch/"))}
    for name, inhalt in dateien.items():
        (projekt / name).parent.mkdir(parents=True, exist_ok=True)
        (projekt / name).write_text(inhalt, encoding="utf-8")
    for datei in (WERKBANK / "flutter").glob("flutterbruecke*"):
        shutil.copy(datei, projekt / "tests" / datei.name)
    with pytest.MonkeyPatch.context() as mp:
        if "FLUTTERBRUECKE_ORDNER" not in os.environ:
            mp.setenv("FLUTTERBRUECKE_ORDNER", str(Path(tempfile.gettempdir()) / "flutterbruecke-kit"))
        mp.setenv("TZ", "Europe/Berlin")
        angabe = importlib.util.spec_from_file_location("flutterbruecke", projekt / "tests" / "flutterbruecke.py")
        modul = importlib.util.module_from_spec(angabe)
        mp.setitem(sys.modules, "flutterbruecke", modul)  # unter diesem Namen lädt ihn das Beispiel der Karte tests
        angabe.loader.exec_module(modul)
        try:
            modul._bruecke().werkstatt.bereit()
        except RuntimeError as e:
            pytest.skip(str(e)[:200])
        modul.projekt = projekt
        yield modul
        modul._bruecke().ende()


def test_dart_analyze_findet_nichts(fb):
    b = fb._bruecke()
    b.werkstatt.abgleichen()
    lauf = subprocess.run([dartteile.dart(), "--suppress-analytics", "analyze", "--fatal-infos", "lib/main.dart",
                           "lib/daten", *(f"lib/{p[4:]}" for p in APP if p.startswith(("src/logik", "src/ober")))],
                          cwd=b.werkstatt.ordner, capture_output=True, text=True, encoding="utf-8", timeout=120,
                          check=False)
    assert lauf.returncode == 0, lauf.stdout + lauf.stderr


# --- (3) die App bedienen ---------------------------------------------------------------------------------------------

def test_ausleihen_verlaengern_und_zurueckgeben(fb):
    with fb.app() as a:
        assert a.texte() == ["Ausgeliehen", "Nichts ausgeliehen."]
        a.druecke("Neue Ausleihe")
        a.druecke("Speichern")
        assert a.zeigt("Bitte einen Titel eingeben.")
        a.tippe("Titel", " Momo ")
        assert not a.zeigt("Bitte einen Titel eingeben.")
        a.bestaetige()
        vorher = a.texte()
        assert vorher[:2] == ["Ausgeliehen", "Momo"] and re.fullmatch(r"Buch bis \d\d\.\d\d\.\d{4}", vorher[2]), vorher
        a.druecke("Verlängern")
        assert a.zeigt("Vier Wochen länger: Momo") and not a.zeigt(vorher[2])
        a.druecke("Rückgängig")
        a.neustart()
        assert a.texte() == vorher
        a.druecke("Zurückgeben")
        assert a.zeigt("Zurückgegeben?")
        a.zurueck()
        assert a.zeigt("Momo"), "Zurück heißt nein"
        a.druecke("Zurückgeben")
        a.druecke("Ja")
        assert a.zeigt("Nichts ausgeliehen.") and a.gespeichert() == {"ausleihen": "[]"}


def test_ein_tag_aus_dem_kalender(fb):
    with fb.zeige(NEU, "NeueAusleiheSeite", heute=datetime.date(2026, 12, 27)) as a:
        a.druecke("Rückgabe: 24.01.2027")
        a.druecke("30")
        a.druecke("OK")
        assert a.zeigt("Rückgabe: 30.01.2027")


def test_die_liste_kopieren_und_auf_dem_anderen_geraet_einfuegen(fb):
    """Welle S93 (Kit-BL-659): der Weg auf ein anderes Gerät, der ohne ein weiteres Paket auskommt."""
    with fb.zeige(WEITER, "Weitergeben", ausleihen=[EMIL], beiEinfuegen=fb.merker("neu")) as a:
        assert a.kopiert() is None
        a.druecke("Liste kopieren")
        text = a.kopiert()
        assert a.zeigt("Kopiert. Füg die Liste jetzt auf dem anderen Gerät ein.")
    assert [e["titel"] for e in json.loads(text)] == ["Emil"]
    with fb.zeige(WEITER, "Weitergeben", ausleihen=[], beiEinfuegen=fb.merker("neu")) as a:
        assert a.kopiert() is None, "ein anderes Gerät"
        a.druecke("Liste einfügen")
        a.tippe("Kopierter Text", "Hallo")
        a.druecke("Übernehmen")
        assert a.fehler("Kopierter Text") == "Das ist keine kopierte Liste." and a.aufrufe["neu"] == []
        a.druecke("Abbrechen")
        a.druecke("Liste einfügen")
        a.tippe("Kopierter Text", text)
        a.druecke("Übernehmen")
        assert [[e["titel"] for e in liste] for liste, in a.aufrufe["neu"]] == [["Emil"]]
        assert not a.zeigt("Übernehmen"), "der Dialog ist zu"


def test_reiter_wechseln_anlegen_und_loeschen(fb):
    """Welle S93: In der dritten Kaskade der Generalprobe stürzte die App mit mehreren Listen beim Anlegen der zweiten
    ab; die Seite hielt einen eigenen TabController."""
    def offen(a):
        markiert = [n for n in a.texte() if n in ("Emil", "Lea", "Mia") and a.stil(n) != a.stil("Ausgeliehen")]
        farben = {n: a.stil(n)["farbe"] for n in markiert}
        return [n for n in farben if list(farben.values()).count(farben[n]) == 1]
    with fb.zeige(LISTEN, "ListenSeite") as a:
        assert a.texte()[:3] == ["Ausgeliehen", "Emil", "Mia"] and a.zeigt("Liste von Emil löschen")
        a.druecke("Neue Liste")
        a.tippe("Name der Liste", " Lea ")
        a.druecke("Anlegen")
        assert a.texte()[1:4] == ["Emil", "Lea", "Mia"] and a.zeigt("Liste von Lea löschen") and offen(a) == ["Lea"]
        a.druecke("Mia")
        assert a.zeigt("Liste von Mia löschen") and offen(a) == ["Mia"]
        a.druecke("Liste von Mia löschen")
        assert a.zeigt("Liste von Lea löschen"), "war es die letzte, ist die davor offen"
        a.druecke("Emil")
        a.druecke("Liste von Emil löschen")
        assert not a.aktiv("Liste von Lea löschen") and a.texte()[1] == "Lea"
        a.druecke("Zahlen")
        assert a.zeigt("1 Listen")
        a.druecke("Listen")
        assert a.zeigt("Liste von Lea löschen")


@pytest.mark.parametrize("weg", ["Abbrechen", "leer", "Zurück"])
def test_ohne_namen_kommt_keine_liste_dazu(fb, weg):
    """Welle S93 (Kit-BL-666): Der Dialog mit dem Feld ist ein AlertDialog und lässt sich also wieder schließen."""
    with fb.zeige(LISTEN, "ListenSeite") as a:
        a.druecke("Neue Liste")
        assert a.zeigt("Name der Liste") and a.zeigt("Abbrechen") and a.aktiv("Anlegen")
        if weg == "leer":
            a.tippe("Name der Liste", "   ")
            a.druecke("Anlegen")
        else:
            a.tippe("Name der Liste", "Lea")
            a.druecke(weg) if weg != "Zurück" else [a.zurueck(), a.zurueck()]  # erst die Tastatur, dann der Dialog
        assert a.texte()[:3] == ["Ausgeliehen", "Emil", "Mia"] and not a.zeigt("Name der Liste")
        a.druecke("Neue Liste")
        a.tippe("Name der Liste", "Lea")
        a.bestaetige("Name der Liste")  # Fertig auf der Tastatur
        assert a.texte()[1:4] == ["Emil", "Lea", "Mia"] and not a.zeigt("Name der Liste")


def test_viele_reiter_rollen_zur_seite(fb):
    with fb.zeige(LISTEN, "ListenSeite", dazu=[f"Kind mit einem langen Namen {i}" for i in range(9)]) as a:
        a.druecke("Neue Liste")
        a.tippe("Name der Liste", "Kind mit einem langen Namen 9")
        a.druecke("Anlegen")
        assert a.zeigt("Liste von Kind mit einem langen Namen 9 löschen")
        a.druecke("Emil")
        assert a.zeigt("Liste von Emil löschen")
        a.druecke("Kind mit einem langen Namen 7")
        assert a.zeigt("Liste von Kind mit einem langen Namen 7 löschen")


def test_flutter_spricht_deutsch(fb):
    """Karte geruest: Mit den Delegates in main.dart sind auch die Texte von Flutter deutsch; Karte tests: mit zeige
    ebenso."""
    for schirm in (lambda: fb.app(), lambda: fb.zeige(SEITE, "AusleihenSeite")):
        with schirm() as a:
            a.druecke("Neue Ausleihe")
            knopf = next(t for t in a.texte() if t.startswith("Rückgabe: "))
            a.druecke(knopf)
            assert a.zeigt("Datum auswählen"), a
            assert not any(re.search("lösch|entfern|leer", t, re.I) for t in a.texte()), (
                "Karte eingaben: Wegnehmen kann der Kalender einen Tag nicht.")
            a.druecke("Abbrechen")
            assert a.zeigt(knopf)


@pytest.mark.parametrize("text", ["kaputt", '{"a": 1}', '[{"titel": 3, "bis": "2026-12-24"}]', '[{"titel": "a"}]'])
def test_unlesbares_bleibt_liegen(fb, text):
    with fb.app(gespeichert={"ausleihen": text}) as a:
        assert a.texte() == ["Ausgeliehen", "Nichts ausgeliehen.", "Die gespeicherten Ausleihen sind nicht lesbar."]
        a.warte(6)
        assert not a.zeigt("Die gespeicherten Ausleihen sind nicht lesbar."), "Die Meldung geht nach vier Sekunden."
        assert a.gespeichert()["ausleihen.defekt"] == text


@pytest.mark.parametrize("groesse", [(412, 915), (915, 412)], ids=["hoch", "quer"])
def test_lange_titel_und_die_letzte_zeile(fb, groesse):
    viele = [dict(EMIL, titel=f"{i:02} " + "lang " * 40) for i in range(12)]
    with fb.app(gespeichert={"ausleihen": json.dumps(viele)}, groesse=groesse) as a:
        for _ in range(12):
            a.wische("hoch")
        a.druecke("Zurückgeben", bei=viele[-1]["titel"])
        assert a.zeigt("Zurückgegeben?"), "Der Knopf der letzten Zeile liegt unter dem, der darüber schwebt."


def test_tage_texte_und_zahlen(fb):
    tag = datetime.date
    assert fb.rufe(TAG, "inTagen", tag(2026, 3, 20), 28) == "2026-04-17T00:00:00.000Z"
    assert fb.rufe(TAG, "tageVonBis", tag(2026, 4, 1), tag(2026, 3, 1)) == -31
    assert fb.rufe(TAG, "letzterTag", 2028, 2) == 29 and fb.rufe(TAG, "letzterTag", 2026, 12) == 31
    assert fb.rufe(TAG, "datumText", tag(2027, 1, 7)) == "07.01.2027"
    liste = []
    for titel in ("Zorro", "momo", "Ödipus"):
        liste = fb.rufe(LOGIK, "mitAusleihe", liste, dict(EMIL, titel=titel))
    assert [a["titel"] for a in liste] == ["momo", "Ödipus", "Zorro"], "Am selben Tag gilt das Alphabet."
    lang = [dict(EMIL, titel=f"{i:02}", bis=f"2026-12-{24 - i % 3}") for i in range(60)]
    assert [a["titel"] for a in fb.rufe(LOGIK, "nachRueckgabe", lang)] == [
        f"{i:02}" for rest in (2, 1, 0) for i in range(rest, 60, 3)], "Am selben Tag bleibt die Reihenfolge."
    assert fb.rufe("src/logik/eingabe.dart", "tageAus", " 14 ") == 14
    for falsch in ("", "0", "zwei", "1.5"):
        with pytest.raises(fb.DartFehler, match="FormatException: Keine Zahl von Tagen"):
            fb.rufe("src/logik/eingabe.dart", "tageAus", falsch)


# --- (4) das Beispiel der Karte tests ---------------------------------------------------------------------------------

@pytest.mark.parametrize("name", [k.name for k in ast.parse(APP[TESTS]).body if isinstance(k, ast.FunctionDef)])
def test_das_beispiel_der_karte_tests(fb, name):
    raum = {"__name__": "test_ausleihen"}
    exec(compile(APP[TESTS], str(fb.projekt / TESTS), "exec"), raum)
    raum[name]()


# --- (5) was schiefgeht und was stimmt --------------------------------------------------------------------------------

def _karte(name):
    return (ORDNER / f"{name}.md").read_text(encoding="utf-8")


def test_was_sich_nicht_uebersetzen_laesst(fb):
    for name, (karte, zitat, sagt, _) in UEBERSETZT_NICHT.items():
        assert zitat in _karte(karte), f"{karte}: {zitat}"
        with pytest.raises(RuntimeError, match=rf"src/falsch/{name}\.dart:\d+:\d+: .*{sagt or re.escape(zitat)}"):
            with fb.zeige(f"src/falsch/{name}.dart", "Falsch"):
                pass


@pytest.mark.parametrize("name", SCHEITERT)
def test_was_beim_zeichnen_scheitert(fb, name):
    karte, zitat, sagt, _ = SCHEITERT[name]
    assert zitat in _karte(karte), f"{karte}: {zitat}"
    with pytest.raises(fb.DartFehler, match=sagt or re.escape(zitat)):
        with fb.zeige(f"src/falsch/{name}.dart", "Falsch"):
            pass


def test_setstate_auf_einer_seite_die_weg_ist(fb):
    assert "setState() called after dispose()" in _karte("zustand")
    with fb.zeige("src/falsch/zu_spaet.dart", "Falsch") as a:
        a.druecke("Hin")
        a.druecke("Später")
        a.zurueck()
        with pytest.raises(fb.DartFehler, match=r"setState\(\) called after dispose\(\)"):
            a.warte(3)


def test_was_build_nicht_tun_darf(fb):
    """Karte zustand: ohne setState bleibt das Bild alt, und jedes Zeichnen lädt neu. Karte eingaben: Der controller
    kommt aus der State-Klasse; aus build leert ihn jedes Zeichnen."""
    with fb.zeige(FALSCH, "BildBleibtAlt") as a:
        a.tippe("Titel", "Momo")
        a.druecke("Zahl 0")
        assert a.zeigt("Zahl 0") and a.zeigt("geladen: 1") and a.feld("Titel") == "Momo"
        a.druecke("Zeichnen")
        assert a.zeigt("Zahl 1") and a.zeigt("geladen: 2") and a.feld("Titel") == ""


def test_die_namen_von_heute(fb):
    with fb.zeige(HEUTE, "Heute") as a:
        assert a.aktiv("Knopf") and a.aktiv("flach") and not a.aktiv("tot") and a.zeigt("Zeile")


@pytest.mark.skipif(sys.platform == "win32", reason="Dart liest TZ unter Windows nicht")
def test_was_die_karten_ueber_dart_sagen(fb):
    assert fb.rufe(FAKTEN, "stimmt") == {
        "dieselbe und eine neue Liste": [0, 1], "dreimal dieselbe": [[1], [1], [1]], "geteilt": [3.5, 3, True],
        "sortiert": ["Zebra", "apfel", "Äpfel"], "Gleiche bleiben stehen": [True, False], "erster": None,
        "gleicher Inhalt": False, "derselbe Tag": [False, 0],
        "kein Tag im Kalender": "2026-03-02 00:00:00.000", "Zeitumstellung": [1, 30, 31], "morgen um 0 Uhr": 0,
        "letzter Tag": [0, 28], "Meldung": "Invalid argument(s): Bitte einen Titel eingeben.",
        "gefangen mit await": True, "gefangen ohne await": False}
    for fall, klasse in (("deutsches Datum", "FormatException"), ("feste Liste", "UnsupportedError"),
                         ("erster", "StateError"), ("Text", "FormatException"), ("Liste", "TypeError"),
                         ("Kommazahl", "TypeError"),
                         ("neues Feld", "TypeError: type 'Null' is not a subtype of type 'int'")):
        with pytest.raises(fb.DartFehler) as e:
            fb.rufe(FAKTEN, "wirft", fall)
        assert str(e.value).startswith(klasse), f"{fall}: {e.value}"
