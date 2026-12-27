"""Skizze H, Welle S92 (Kit-BL-396): die Mindestqualität für Dart (dartguete), wie phpguete für PHP.

DER ANLASS
    Der Owner am 2026-12-23 zur Reihenfolge der Sprachen, wörtlich: „PHP vor Dart Flutter, also im nächsten Projekt.“
    Für jede Sprache hält der Bau eine Untergrenze (Welle S9c, Kit-BL-397). In Dart sieht ein Test vieles nicht: Ein
    Controller, den niemand freigibt, ein setState auf einer Seite, die schon weg ist, oder ein catch, das einen Fehler
    verschluckt, fällt erst dem Menschen am Handy auf. Dazu kennt der Prüfer von Dart die Typen und meldet in einer
    halben Sekunde einen Parameter, den es nicht gibt.

WAS HIER GEPRUEFT WIRD
    (1) Jede eigene Regel (DART01 bis DART10) mit Code, der sie auslöst, und mit ähnlichem, der richtig ist.
    (2) Die Lösungen der Probe haben keinen Befund.
    (3) dart analyze in der Werkstatt der Brücke: Fehler, Warnungen und Hinweise mit dem Ort in src/; reine Stilfragen
        und was erst die nächste Stufe benutzt, fehlen.
    (4) Der Stand einer Datei von vorher (DARTGUETE_WURZEL): geprüft mit den Nachbarn aus dem Projekt; die Werkstatt
        steht danach wie vorher. guete.neue meldet nur, was neu ist.
    (5) Ohne Brücke, pubspec.yaml oder Flutter gelten die eigenen Regeln allein, und stderr nennt den Grund.
"""
import functools
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

import dartguete
import dartteile
import guete
import wege

WERKBANK = Path(dartguete.__file__).resolve().parent
LOESUNGEN = sorted((WERKBANK / "proben" / "flutter" / "loesungen").glob("*.dart"))
MATERIAL = "import 'package:material_ui/material_ui.dart';\n"
# Ein fester Ordner: So ist die Werkstatt beim zweiten Lauf schon warm
WERKSTATT = str(Path(tempfile.gettempdir()) / "flutterbruecke-kit")


def regeln(code, **angaben):
    return [regel for _, _, regel, _ in dartguete.befunde(code, **angaben)]


# --- (1) Die eigenen Regeln -------------------------------------------------------------------------------------------

def _state(rumpf):
    return f"class _SeiteState extends State<Seite> {{\n{rumpf}\n}}\n"


FAELLE = [
    ("DART01", "import 'package:flutter/material.dart';\n", MATERIAL),
    ("DART01", "import 'package:flutter/material.dart' hide Text;\n", "// import 'package:flutter/material.dart';\n"),
    ("DART02", "void f() {\n  print('a');\n}\n", "void f() {\n  zeige('print(1)'); // print(2)\n}\n"),
    ("DART02", "void f() => debugPrint('a');\n", "void f() => blatt.print('a');\n"),
    ("DART03", "void f() {\n  try {\n    g();\n  } catch (e) {}\n}\n",
     "void f() {\n  try {\n    g();\n  } catch (e) {\n    zeige(e);\n  }\n}\n"),
    ("DART03", "void f() => speichern().ignore();\n", "void f() => unawaited(speichern());\n"),
    ("DART04", "final a = IconButton(icon: const Icon(Icons.add), onPressed: () => zeige(const Text('Neu')));\n",
     "final a = IconButton(icon: const Icon(Icons.add), tooltip: 'Neu', onPressed: neu);\n"),
    ("DART04", "final a = IconButton.filled(icon: const Icon(Icons.add), onPressed: neu);\n",
     "final a = IconButton(icon: const Icon(Icons.add, semanticLabel: 'Neu'), onPressed: neu);\n"),
    ("DART04", "final a = FloatingActionButton(onPressed: neu, child: const Icon(Icons.add));\n",
     "final a = FloatingActionButton(onPressed: neu, child: const Text('Neu'));\n"),
    ("DART04", "final a = Padding(padding: p, child: IconButton(icon: i, onPressed: neu));\n",
     "final a = Tooltip(message: 'Neu', child: Center(child: IconButton(icon: i, onPressed: neu)));\n"),
    ("DART04", "final a = IconButton(icon: i, onPressed: neu, style: IconButton.styleFrom(padding: p));\n",
     "final a = FloatingActionButton.extended(onPressed: neu, label: const Text('Neu'));\n"),
    ("DART05", "int zaehler = 0;\n", "const zaehler = 0;\nfinal start = DateTime(2026);\nint naechster() => 1;\n"),
    ("DART05", "late SharedPreferences speicher;\n", "late final SharedPreferences speicher;\n"),
    ("DART05", "int a = 1, b = 2;\n", "const a = 1, b = 2;\n"),
    ("DART05", "List<int> a = [];\n", "const a = <int>[];\n\nvoid f(List<int> a) => a.add(1);\n"),
    ("DART05", "class A {\n  static int zahl = 0;\n}\n",
     "class A {\n  static const zahl = 0;\n  static final start = DateTime(2026);\n  static int f(int a) => a;\n"
     "  static int get x => 1;\n  int y = 0;\n}\n"),
    ("DART05", "final liste = <int>[];\n\nvoid f() => liste.add(1);\n",
     "final liste = <int>[];\n\nint f() => liste.first;\n"),
    ("DART05", "class A {\n  static final merker = {};\n  void f(int a) => merker[a] = 1;\n}\n",
     "class A {\n  final merker = {};\n  void f(int a) => merker[a] = 1;\n}\n"),
    ("DART05", "final farbe = ValueNotifier<int>(0);\n", "class A {\n  final farbe = ValueNotifier<int>(0);\n}\n"),
    ("DART06", "void _hinzufügen() {}\n", "void _hinzufuegen() => zeige('Hinzufügen'); // hinzufügen\n"),
    ("DART08", _state("  final _feld = TextEditingController();"),
     _state("  final _feld = TextEditingController();\n\n  @override\n  void dispose() {\n    _feld.dispose();\n"
            "    super.dispose();\n  }")),
    ("DART08", _state("  Timer? _uhr;\n\n  void _an() {\n    _uhr = Timer.periodic(takt, _tick);\n  }"),
     _state("  Timer? _uhr;\n\n  void _an() {\n    _uhr = Timer.periodic(takt, _tick);\n  }\n\n  void _aus() {\n"
            "    _uhr?.cancel();\n  }")),
    ("DART08", _state("  late final StreamSubscription<int> _abo;\n\n  @override\n  void initState() {\n"
                      "    super.initState();\n    _abo = strom.listen(_neu);\n  }"),
     _state("  late final StreamSubscription<int> _abo = widget.abo;")),
    ("DART08", _state("  late final AnimationController _lauf = AnimationController(vsync: this);"),
     _state("  final _a = ScrollController();\n  final _b = FocusNode();\n\n  @override\n  void dispose() {\n"
            "    final alle = [_a, _b];\n    for (final x in alle) {\n      x.dispose();\n    }\n"
            "    super.dispose();\n  }")),
    ("DART08", "class Feld extends StatelessWidget {\n  final _feld = TextEditingController();\n}\n",
     "class Feld extends StatelessWidget {\n  final TextEditingController feld;\n"
     "  const Feld({required this.feld});\n}\n"),
    ("DART08", _state("  void _an() {\n    Timer.periodic(takt, (_) => setState(() {}));\n  }"),
     _state("  void _an() {\n    Timer.periodic(takt, (t) {\n      if (!mounted) t.cancel();\n    });\n  }")),
    ("DART09", "import 'package:flutter/cupertino.dart';\n", "import 'package:flutter/services.dart';\n"),
    ("DART09", "import 'package:cupertino_ui/cupertino_ui.dart';\n", "import 'cupertino.dart';\n"),
]


@pytest.mark.parametrize("regel, falsch, richtig", FAELLE, ids=[f"{r}-{i}" for i, (r, _, _) in enumerate(FAELLE)])
def test_jede_regel_an_falschem_und_an_richtigem_code(regel, falsch, richtig):
    assert regeln(falsch) == regeln(falsch.replace("\n", "\r\n")) == [regel]
    assert regeln(richtig) == regeln(richtig.replace("\n", "\r\n")) == []


def test_das_eigene_paket_laedt_der_relative_pfad():
    code = "import 'package:meine_app/logik/aufgaben.dart';\n"
    for datei, pfad in (("src/oberflaeche/seite.dart", "../logik/aufgaben.dart"), ("", "logik/aufgaben.dart"),
                        ("src/main.dart", "logik/aufgaben.dart"), ("src/logik/filter.dart", "aufgaben.dart")):
        assert dartguete.befunde(code, paket="meine_app", datei=datei) == [
            (1, 1, "DART07", f"die eigenen Dateien lädt der relative Pfad: import '{pfad}';")]
    assert regeln(code) == [] and regeln(code, paket="andere") == []
    assert regeln("import '../logik/aufgaben.dart';\n", paket="meine_app") == []


def _laden(rumpf, kopf="Future<void> _laden() async"):
    return f"class _S extends State<A> {{\n  {kopf} {{\n    {rumpf}\n  }}\n}}\n"


S = "setState(() => _l = l);"


@pytest.mark.parametrize("rumpf, zahl", [
    (f"final l = await laden(); {S}", 1), (f"final l = await laden(); if (!mounted) return; {S}", 0),
    (f"final l = await laden(); if (!mounted) {{ return; }} {S}", 0), (f"final l = await laden(); if (mounted) {S}", 0),
    (f"final l = await laden(); if (!context.mounted) return; {S}", 0), (f"{S} await speichern();", 0),
    (f"await a(); if (!mounted) return; {S} await b(); {S}", 1),
    # ein Fehler kommt mitten aus dem await: Die Frage davor gilt nicht mehr
    (f"try {{ await a(); if (!mounted) return; {S} }} catch (e) {{ {S} }}", 1),
    (f"try {{ return await a(); }} catch (e) {{ {S} }}", 1), (f"try {{ a(); }} catch (e) {{ {S} }}", 0),
    (f"try {{ await a(); }} finally {{ {S} }}", 1), (f"try {{ await a(); }} finally {{ if (mounted) {S} }}", 0),
    # nur, was davor wirklich lief
    (f"if (x) {{ await a(); }} {S}", 1), (f"if (x) {{ await a(); return; }} {S}", 0),
    (f"if (x) {{ await a(); }} else {{ {S} }}", 0), (f"if (x) await a(); else {S}", 0), (f"if (await a()) {S}", 1),
    (f"switch (x) {{ case 1: await a(); case 2: {S} }}", 0),
    (f"switch (x) {{ case 1: await a(); default: b(); }} {S}", 1),
    # die zweite Runde einer Schleife beginnt nach dem await der ersten
    (f"for (final x in y) {{ {S} await a(x); }}", 1), (f"while (mounted) {{ {S} await a(); }}", 0),
    (f"await for (final x in y) {{ {S} }}", 1), (f"for (final x in y) {{ {S} }}", 0),
    (f"do {{ await a(); }} while (x); {S}", 1),
    # unter einem Dialog und unter einer neuen Seite bleibt die Seite da
    (f"final l = await showDialog<int>(context: context, builder: b); {S}", 0),
    (f"await Navigator.of(context).push<void>(r); {S}", 0), (f"await showDialog<int>(context: c); await a(); {S}", 1),
    # eine Funktion darin läuft später und für sich
    (f"await a(); strom.listen((l) => {S[:-1]});", 0), (f"Future<void> g() async {{ await a(); }} {S}", 0),
    (f"void g() {{ b(); }} if (x) {{ await a(); return; }} {S}", 0),
    (f"Future<void> g() async {{ await a(); {S} }} g();", 1), (f"// await a();\n    {S}", 0)])
def test_setstate_nach_await_fragt_erst_nach_mounted(rumpf, zahl):
    assert regeln(_laden(rumpf)) == ["DART10"] * zahl


BUILD = "Widget build(BuildContext context)"


@pytest.mark.parametrize("kopf, rumpf, zahl", [
    ("void initState()", f"laden().then((l) => {S[:-1]});", 1),
    ("void initState()", f"laden().then((l) {{ {S} }});", 1),
    ("void initState()", f"laden().then((l) {{ if (mounted) {S} }});", 0),
    ("void _bald()", f"Future<void>.delayed(takt, () {{ {S} }});", 1),
    (BUILD, f"return TextButton(onPressed: () async {{ await a(); {S} }}, child: x);", 1),
    (BUILD, f"return TextButton(onPressed: () {{ a(); {S} }}, child: x);", 0)])
def test_setstate_in_einer_funktion_die_spaeter_laeuft(kopf, rumpf, zahl):
    assert regeln(_laden(rumpf, kopf)) == ["DART10"] * zahl
    if kopf == BUILD:  # ebenso in einem build mit =>
        ausdruck = rumpf.removeprefix("return ")
        assert regeln(f"class _S extends State<A> {{\n  {kopf} => {ausdruck}\n}}\n") == ["DART10"] * zahl


def test_die_meldung_nennt_ort_und_ausweg():
    code = "class _S extends State<A> {\n  Timer? _uhr;\n  void f() => _uhr = Timer(takt, g);\n  void _lösche() {}\n}\n"
    assert dartguete.befunde(code) == [
        (2, 10, "DART08", "_uhr (Timer) wird nie freigegeben, auch wenn die Seite weg ist: in dispose() "
                          "_uhr?.cancel();"),
        (4, 8, "DART06", "_lösche: Namen in Dart nur aus a bis z, A bis Z, 0 bis 9 und _, hier _loesche")]
    (befund,) = dartguete.befunde("class A extends StatelessWidget {\n  final _a = FocusNode();\n}\n")
    assert befund[3].endswith("ein Widget hat kein dispose(), das Feld gehört in seinen State")
    assert dartguete.befunde("void f() {\n  try {\n    g();\n  } on io.IOException {\n    return;\n  }\n}\n") == [
        (4, 5, "DART03", "catch (IOException) macht still weiter: lass den Fehler durch oder sag dem Menschen, was "
                         "nicht geht")]
    assert dartguete.befunde("void f( {\n  print('a');\n") == [], "den Syntaxfehler meldet dart format"


# --- (2) Der Code des Kits --------------------------------------------------------------------------------------------

@pytest.mark.parametrize("pfad", LOESUNGEN, ids=lambda p: p.stem)
def test_die_loesungen_der_probe_haben_keinen_befund(pfad):
    assert dartguete.befunde(pfad.read_text(encoding="utf-8"), paket="probe") == []


# --- (3) dart analyze in der Werkstatt der Brücke ---------------------------------------------------------------------

PUBSPEC = """name: meine_app
description: Eine App.
publish_to: none
version: 1.0.0+1

environment:
  sdk: ^3.10.0

dependencies:
  flutter:
    sdk: flutter
  material_ui: ^1.1.0
  shared_preferences: ^2.5.0

dev_dependencies:
  flutter_test:
    sdk: flutter

flutter:
  uses-material-design: true
"""
LOGIK = """/// Die Einträge mit einem neuen am Ende.
List<String> dazu(List<String> liste, String text) => [...liste, text];
"""
SPEICHER = """import 'package:shared_preferences/shared_preferences.dart';

Future<List<String>> laden() async => await SharedPreferencesAsync().getStringList('liste') ?? [];

Future<void> speichern(List<String> liste) => SharedPreferencesAsync().setStringList('liste', liste);
"""
SEITE = MATERIAL + """
import '../daten/speicher.dart';
import '../logik/liste.dart';

class Seite extends StatefulWidget {
  const Seite({super.key});

  @override
  State<Seite> createState() => _SeiteState();
}

class _SeiteState extends State<Seite> {
  List<String> _liste = [];

  Future<void> _neu() async {
    final alle = dazu(_liste, 'neu');
    await speichern(alle);
    if (!mounted) return;
    setState(() => _liste = alle);
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: Text('${_liste.length} Einträge')),
    floatingActionButton: FloatingActionButton(onPressed: _neu, tooltip: 'Neu', child: const Icon(Icons.add)),
  );
}
"""


@functools.lru_cache(maxsize=1)
def _warum_nicht():
    """Warum dart analyze hier nicht laufen kann; leer, wenn es geht. Ein frisch installiertes Flutter hat material_ui
    noch nicht im Speicher von pub."""
    if dartteile.flutter_ordner() is None:
        return "flutter fehlt"
    with tempfile.TemporaryDirectory() as ordner:
        wurzel, vorher = _anlegen(Path(ordner)), os.environ.get("FLUTTERBRUECKE_ORDNER")
        os.environ["FLUTTERBRUECKE_ORDNER"] = WERKSTATT
        try:
            dartguete._bruecke(wurzel)._Werkstatt().bereit()
        except RuntimeError as e:
            return f"im Speicher von pub fehlen Pakete, einmal flutter pub get mit Netz: {e}"
        finally:
            del os.environ["FLUTTERBRUECKE_ORDNER"]
            if vorher is not None:
                os.environ["FLUTTERBRUECKE_ORDNER"] = vorher
    return ""


def _schreibe(pfad, text):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    pfad.write_text(text, encoding="utf-8")


def _anlegen(wurzel):
    """Ein Projekt, wie install --lokal es anlegt, mit einer kleinen App ohne Befund."""
    for name, text in (("pubspec.yaml", PUBSPEC), ("src/logik/liste.dart", LOGIK),
                       ("src/daten/speicher.dart", SPEICHER), ("src/oberflaeche/seite.dart", SEITE)):
        _schreibe(wurzel / name, text)
    (wurzel / "tests").mkdir()
    for name in dartteile.BRUECKE:
        shutil.copyfile(WERKBANK / "flutter" / name, wurzel / "tests" / name)
    return wurzel


@pytest.fixture
def projekt(tmp_path, monkeypatch):
    if _warum_nicht():
        pytest.skip(_warum_nicht())
    monkeypatch.setenv("FLUTTERBRUECKE_ORDNER", WERKSTATT)
    monkeypatch.delenv("DARTGUETE_WURZEL", raising=False)
    wurzel = _anlegen(tmp_path / "projekt")
    monkeypatch.chdir(wurzel)
    return wurzel


def _lauf(capsys, *dateien):
    """(Code, Zeilen auf stdout, stderr) von dartguete."""
    code = dartguete.main(list(dateien))
    aus = capsys.readouterr()
    return code, aus.out.splitlines(), aus.err


def _funde(zeilen):
    return [(b.zeile, b.code) for b in guete.befunde("\n".join(zeilen))]


def test_eine_app_ohne_befund(projekt, capsys):
    dateien = ("src/logik/liste.dart", "src/daten/speicher.dart", "src/oberflaeche/seite.dart")
    assert _lauf(capsys, *dateien) == (0, [], "")


def test_ein_parameter_den_es_nicht_gibt(projekt, capsys):
    """Der häufigste Fehler des Modells in der Probe: ein Parameter aus dem Kopf. Der Fehler steht vor den anderen."""
    _schreibe(projekt / "src/oberflaeche/feld.dart", MATERIAL.replace("import", "import 'dart:math';\n\nimport", 1)
              + "\nWidget feld() => const TextField(labelText: 'Name');\n")
    code, zeilen, _ = _lauf(capsys, "src/oberflaeche/feld.dart")
    assert code == 1 and _funde(zeilen) == [(5, "undefined_named_parameter"), (1, "unused_import")]
    assert zeilen[0].startswith("src/oberflaeche/feld.dart:5:34: undefined_named_parameter The named parameter "
                                "'labelText' isn't defined. Try correcting the name")


FUNDE = """import 'package:material_ui/material_ui.dart';

import '../daten/speicher.dart';

class Karte extends StatefulWidget {
  String titel; // must_be_immutable
  Karte({super.key, required this.titel});

  @override
  State<Karte> createState() => _KarteState();
}

class _KarteState extends State<Karte> {
  Future<void> _tu() async {
    final egal = 1; // unused_local_variable
    speichern([]); // unawaited_futures
    await laden();
    Navigator.of(context).pop(); // use_build_context_synchronously
    if (widget.titel == 3) return; // unrelated_type_equality_checks
    [1, 2].contains('a'); // collection_methods_unrelated_type
    return;
    _KarteState(); // dead_code
  }

  @override
  void didUpdate() {} // override_on_non_overriding_member

  @override
  Widget build(BuildContext context) => TextButton(onPressed: _tu, child: Text(widget.titel));
}
"""


G = "Future<int> g() async => 1;\n"
STATE = (MATERIAL + "class A extends StatefulWidget {\n  final int x;\n  const A(this.x, {super.key});\n  @override\n"
         "  State<A> createState() => AState();\n}\n\nclass AState extends State<A> {\n  int x = 0;\n  @override\n"
         "  void initState() {\n    super.initState();\n    x = 1;\n  }\n\n  @override\n"
         "  Widget build(BuildContext context) => Text('$x');\n}\n")
# Je Regel ein Code, der nur sie auslöst
EINZELN = {
    "hash_and_equals": "class A {\n  @override\n  bool operator ==(Object other) => other is A;\n}\n",
    "control_flow_in_finally": "int f() {\n  try {\n    return 1;\n  } finally {\n    return 2;\n  }\n}\n",
    "throw_in_finally": "void f() {\n  try {\n    f();\n  } finally {\n    throw 'x';\n  }\n}\n",
    "valid_regexps": "final a = RegExp('(');\n",
    "recursive_getters": "class A {\n  int get x => x;\n}\n",
    "duplicate_import": "import 'dart:math';\nimport 'dart:math';\n\nfinal a = pi;\n",
    "dead_code_catch_following_catch": "int f() {\n  try {\n    return f();\n  } catch (e) {\n    return 1;\n"
                                       "  } on StateError {\n    return 2;\n  }\n}\n",
    "dead_code_on_catch_subtype": "int f() {\n  try {\n    return f();\n  } on Exception {\n    return 1;\n"
                                  "  } on FormatException {\n    return 2;\n  }\n}\n",
    "equal_elements_in_set": "final a = {1, 2, 1};\n",
    "equal_keys_in_map": "final a = {'a': 1, 'a': 2};\n",
    "unawaited_return_in_try_block": "Future<int> f() async {\n  try {\n    return g();\n  } catch (e) {\n"
                                     "    return 1;\n  }\n}\n\n" + G,
    "argument_type_not_assignable_to_error_handler": "Future<int> f() => g().catchError((int e) => 1);\n" + G,
    "invalid_return_type_for_catch_error": "Future<int> f() => g().catchError((e) => 'x');\n" + G,
    "invalid_return_type_for_then": "Future<int> f() => g().then((x) => 1, onError: (e) => 'x');\n" + G,
    "body_might_complete_normally_catch_error": "Future<int> f() => g().catchError((e) {\n  g();\n});\n" + G,
    "null_check_always_fails": "Object f() => null!;\n",
    "null_argument_to_non_null_type": "Future<int> f() => Future.value();\n",
    "constant_pattern_never_matches_value_type": "bool f(int x) {\n  if (x case 'a') return true;\n"
                                                 "  return false;\n}\n",
    "pattern_never_matches_value_type": "bool f(int x) {\n  if (x case String s) return s.isEmpty;\n"
                                        "  return false;\n}\n",
    "unnecessary_nan_comparison": "bool f(double x) => x == double.nan;\n",
    "invalid_use_of_protected_member": STATE + "\nvoid f(AState a) => a.setState(() {});\n",
    "invalid_use_of_visible_for_testing_member": SPEICHER + "\nvoid f() => SharedPreferences"
                                                            ".setMockInitialValues({});\n",
    "must_call_super": STATE.replace("    super.initState();\n", ""),
    "no_logic_in_create_state": STATE.replace("AState();", "AState(x);").replace("  int x = 0;", "  AState(this.x);\n"
                                                                                               "  int x;"),
}


def test_jede_warnung_und_jeder_hinweis_der_liste(projekt, capsys):
    """Ein Lauf über alle: Jeder Eintrag in MELDEN hat hier einen Code, der ihn auslöst."""
    dateien = {f"src/oberflaeche/w{n}.dart": regel for n, regel in enumerate(EINZELN)}
    for datei, regel in dateien.items():
        _schreibe(projekt / datei, EINZELN[regel])
    _schreibe(projekt / "src/oberflaeche/karte.dart", FUNDE)
    (_ordner(projekt) / "analysis_options.yaml").write_text("linter:\n  rules:\n    - avoid_print\n")  # zählt nicht
    code, zeilen, fehler = _lauf(capsys, *dateien, "src/oberflaeche/karte.dart")
    raus = {}
    for zeile, b in zip(zeilen, guete.befunde("\n".join(zeilen)), strict=True):
        raus.setdefault(zeile.split(":")[0], []).append((b.zeile, b.code))
    funde = raus.pop("src/oberflaeche/karte.dart")
    assert (code, fehler) == (1, "") and {d: [r for _, r in f] for d, f in raus.items()} == {
        d: [r] for d, r in dateien.items()}
    soll = [(nr, zeile.split("// ")[1]) for nr, zeile in enumerate(FUNDE.splitlines(), 1) if "// " in zeile]
    assert funde == [(5, "must_be_immutable"), *soll[1:]], "Dart nennt die Klasse, nicht das Feld"
    # die beiden letzten: im Test davor und im Test danach
    assert dartguete.MELDEN == {*EINZELN, *(r for _, r in funde), "unused_import", "unreachable_switch_case"}
    immutable = next(z for z in zeilen if "must_be_immutable" in z)
    assert immutable.endswith("Im Widget ist jedes Feld final; was sich ändert, steht in seinem State")


VORSICHT = """import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';

enum Filter { alle, offen }

class Liste {
  String _filter = ''; // liest erst die nächste Stufe
  void waehle(String f) => _filter = f;
}

Widget _zeile(String text) => new Container(color: Colors.red.withOpacity(0.5), child: Text(text ?? ''));

String wort(Filter f) => switch (f) { Filter.alle => 'Alle', Filter.offen => 'Offen', _ => 'Alle' };

int zahl(Filter f) {
  switch (f) {
    case Filter.alle:
      return 1;
    case Filter.offen:
      return 2;
    case _:
      return 3;
  }
}

String? pruefe(String? wert) {
  if (wert == null) return 'Bitte ausfüllen';
}

Future<int> zaehle(List<int> liste) async {
  var n = 0;
  HapticFeedback.lightImpact();
  for (final x in liste) {
    n++;
  }
  if (n > 3) {
    return n;
  } else {
    return 3;
  }
  return 0;
}
"""


def test_stil_vorsicht_und_was_erst_die_naechste_stufe_benutzt_fehlen(projekt, capsys):
    """Jeder Befund kostet im Plan eine Antwort des Modells: Was nur überflüssig ist, zählt darum nicht. Dieselben
    Regeln an Code, der nicht tut, was dasteht, bleiben ein Befund."""
    dateien, soll = [], []
    for alt, neu, *funde in (
            ("", ""), ("  return 0;\n", "  n = 7;\n  return n;\n", (41, "dead_code")),
            ("else {\n    return 3;\n", "else {\n    return 3;\n    return 4;\n", (40, "dead_code")),
            ("_ => 'Alle'", "Filter.alle => 'A'", (13, "unreachable_switch_case")),
            ("  var n = 0;\n", "  var n = 0;\n  final x = 1;\n", (32, "unused_local_variable")),
            ("Impact();\n", "Impact();\n  zaehle([]);\n", (33, "unawaited_futures"))):
        dateien.append(f"src/logik/neu{len(dateien)}.dart")
        soll += [(dateien[-1], *f) for f in funde]
        assert not alt or VORSICHT.count(alt) == 1, alt
        _schreibe(projekt / dateien[-1], VORSICHT.replace(alt, neu) if alt else VORSICHT)
    _, zeilen, _ = _lauf(capsys, *dateien)
    assert [(z.split(":")[0], b.zeile, b.code) for z, b in zip(zeilen, guete.befunde("\n".join(zeilen)))] == soll


MOUNTED = MATERIAL + """
import '../daten/speicher.dart';

class Knopf extends StatefulWidget {
  const Knopf({super.key});

  @override
  State<Knopf> createState() => _KnopfState();
}

class _KnopfState extends State<Knopf> {
  Future<void> _tu() async {
    await laden();
    if (!context.mounted) return;
    Navigator.pop(context); // falsch: Ist die Seite weg, wirft schon context
  }

  @override
  Widget build(BuildContext context) => Column(children: [
    TextButton(onPressed: _tu, child: const Text('🙂')),
    TextButton(
      onPressed: () async {
        await laden();
        if (!mounted) return;
        Navigator.pop(context); // richtig: der context des State
      },
      child: const Text('B'),
    ),
    Builder(
      builder: (context) => TextButton(
        onPressed: () async {
          await laden();
          if (!mounted) return;
          Navigator.pop(context); // falsch: der context des Builder
        },
        child: const Text('C'),
      ),
    ),
  ]);
}
"""


def test_mounted_gilt_im_build_des_state(projekt, capsys):
    """Dart meldet auch if (!mounted) return; vor dem context von build. Beide sind derselbe, also ist es richtig."""
    _schreibe(projekt / "src/oberflaeche/knopf.dart", MOUNTED)
    _, zeilen, _ = _lauf(capsys, "src/oberflaeche/knopf.dart")
    falsch = [nr for nr, z in enumerate(MOUNTED.splitlines(), 1) if "// falsch" in z]
    assert _funde(zeilen) == [(nr, "use_build_context_synchronously") for nr in falsch] and len(falsch) == 2


def test_das_alte_material_ist_ein_befund_und_nicht_hundert(projekt, capsys):
    """Mit beiden Paketen ist jeder Name doppelt; zwei eigene Dateien mit demselben Namen bleiben ein Befund."""
    _schreibe(projekt / "src/oberflaeche/alt.dart", "import 'package:flutter/material.dart';\n" + SEITE)
    _, zeilen, _ = _lauf(capsys, "src/oberflaeche/alt.dart")
    assert [r for _, r in _funde(zeilen)].count("DART01") == 1 and not any("ambiguous_import" in z for z in zeilen)
    _schreibe(projekt / "src/logik/zwei.dart", LOGIK)
    _schreibe(projekt / "src/logik/drei.dart", "import 'liste.dart';\nimport 'zwei.dart';\n\nfinal a = dazu([], '');\n")
    assert _funde(_lauf(capsys, "src/logik/drei.dart")[1]) == [(4, "ambiguous_import")]


def test_der_eigene_name_kommt_aus_pubspec_yaml(projekt, capsys):
    _schreibe(projekt / "src/main.dart", SEITE.replace("'../logik/", "'package:meine_app/logik/").replace("'../", "'"))
    code, zeilen, _ = _lauf(capsys, "src/main.dart")
    assert code == 1 and "src/main.dart:4:1: DART07 die eigenen Dateien lädt der relative Pfad: import " \
                         "'logik/liste.dart';" in zeilen


def test_die_werkstatt_kennt_jeden_hinweis_der_liste(projekt):
    """Nimmt Dart einen Hinweis aus seiner Liste, soll es dieser Test sagen und nicht erst ein Projekt."""
    ordner = _ordner(projekt)
    dartguete._tausche(ordner / "analysis_options.yaml", dartguete.OPTIONEN.encode())
    lauf = subprocess.run([dartteile.dart(), "--suppress-analytics", "analyze", "--format=json",
                           "analysis_options.yaml"], cwd=ordner, capture_output=True, text=True, encoding="utf-8")
    assert json.loads(lauf.stdout.splitlines()[-1])["diagnostics"] == []


# --- (4) Der Stand von vorher -----------------------------------------------------------------------------------------

def _ordner(projekt):
    """Der Ordner der Werkstatt mit dem Stand des Projekts darin."""
    werkstatt = dartguete._bruecke(projekt)._Werkstatt()
    ordner = Path(werkstatt.bereit())
    werkstatt.abgleichen()
    return ordner


def test_der_stand_von_vorher_mit_den_nachbarn_aus_dem_projekt(projekt, tmp_path, monkeypatch, capsys):
    """guete.neue legt nur die eine Datei in einen leeren Ordner: Ihre Nachbarn kommen aus dem Projekt."""
    vorher = tmp_path / "vorher"
    _schreibe(vorher / "src/oberflaeche/seite.dart", SEITE.replace("dazu(_liste, 'neu')", "dazu(_liste, 7)"))
    _schreibe(vorher / "src/oberflaeche/weg.dart", "import '../logik/liste.dart';\n\nfinal a = dazu([], 'x').laenge;\n")
    ziel = _ordner(projekt) / "lib/oberflaeche/seite.dart"
    stand = (ziel.read_bytes(), ziel.stat().st_mtime_ns)
    assert stand[0] == SEITE.encode()
    monkeypatch.chdir(vorher)
    monkeypatch.setenv("DARTGUETE_WURZEL", str(projekt))
    code, zeilen, fehler = _lauf(capsys, "src/oberflaeche/seite.dart", "src/oberflaeche/weg.dart")
    assert (code, fehler) == (1, "")
    assert _funde(zeilen) == [(17, "argument_type_not_assignable"), (3, "undefined_getter")]
    assert (ziel.read_bytes(), ziel.stat().st_mtime_ns) == stand, "die Werkstatt steht wieder auf dem alten Stand"
    assert not ziel.with_name("weg.dart").exists()
    # Das Projekt selbst bleibt unberührt
    assert (projekt / "src/oberflaeche/seite.dart").read_text(encoding="utf-8") == SEITE


def test_der_bau_meldet_nur_was_neu_ist(projekt):
    """Über guete.neue, wie bau und plan: als eigener Prozess, einmal neu und einmal alt. Den alten Befund an _nie sieht
    der Prüfer von Dart auch im Stand von vorher nur mit den Nachbarn der Datei."""
    alt = SEITE.replace("  List<String> _liste = [];\n", "  List<String> _liste = [];\n  final _feld = FocusNode();"
                                                         " final _nie = dazu(const [], 7);\n")
    neu = alt.replace("    await speichern(alle);\n", "    speichern(alle);\n")
    _schreibe(projekt / "src/oberflaeche/seite.dart", neu)
    sprache, rel = wege.sprache("flutter"), "src/oberflaeche/seite.dart"
    befunde, hinweis = guete.neue(sprache, projekt, rel, alt.encode())
    assert ([(b.zeile, b.code) for b in befunde], hinweis) == ([(19, "unawaited_futures")], "")
    befunde, _ = guete.neue(sprache, projekt, rel, None)
    assert sorted(b.code for b in befunde) == ["DART08", "argument_type_not_assignable", "unawaited_futures"]


def test_eine_pruefung_abschalten_ist_selbst_ein_befund(tmp_path):
    vorher = "// ignore_for_file: unused_import\nvoid f() {}\n"
    neu = "// ignore: avoid_print\nvoid g() => h(); // ignore : dead_code\n// ignoriert wird hier nichts\n"
    _schreibe(tmp_path / "src/a.dart", vorher + neu)
    befunde = guete.abgeschaltet(tmp_path, "src/a.dart", vorher.encode())
    assert [(b.zeile, b.code) for b in befunde] == [(3, "noqa"), (4, "noqa")]


# --- (5) Ohne den Prüfer von Dart -------------------------------------------------------------------------------------

@pytest.mark.parametrize("weg, grund", [
    ("tests/flutterbruecke.py", "tests/flutterbruecke.py fehlt"), ("pubspec.yaml", "pubspec.yaml fehlt im Projekt")])
def test_ohne_bruecke_oder_pubspec_gelten_die_eigenen_regeln(tmp_path, monkeypatch, capsys, weg, grund):
    if dartteile.flutter_ordner() is None:
        pytest.skip("flutter fehlt")
    wurzel = _anlegen(tmp_path / "projekt")
    (wurzel / weg).unlink()
    _schreibe(wurzel / "src/logik/liste.dart", "void f() => print(gibt_es_nicht);\n")
    monkeypatch.chdir(wurzel)
    code, zeilen, fehler = _lauf(capsys, "src/logik/liste.dart")
    assert code == 1 and _funde(zeilen) == [(1, "DART02")]
    assert fehler.startswith("dartguete: ohne den Prüfer von Dart, ") and grund in fehler


def test_ohne_flutter_gelten_die_eigenen_regeln(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(dartteile, "flutter_ordner", lambda: None)
    monkeypatch.setenv("PATH", str(tmp_path))
    monkeypatch.chdir(_anlegen(tmp_path / "projekt"))
    assert _lauf(capsys, "src/oberflaeche/seite.dart") == (
        0, [], "dartguete: ohne den Prüfer von Dart, flutter fehlt\n")


def test_eine_datei_ausserhalb_von_src_braucht_die_werkstatt_nicht(tmp_path, monkeypatch, capsys):
    if dartteile.flutter_ordner() is None:
        pytest.skip("flutter fehlt")
    monkeypatch.setenv("FLUTTERBRUECKE_ORDNER", str(tmp_path / "werkstatt"))
    wurzel = _anlegen(tmp_path / "projekt")
    _schreibe(wurzel / "werkzeug.dart", "void main() => print(1);\n")
    monkeypatch.chdir(wurzel)
    code, zeilen, fehler = _lauf(capsys, "werkzeug.dart")
    assert (code, _funde(zeilen), fehler) == (1, [(1, "DART02")], "") and not (tmp_path / "werkstatt").exists()


@pytest.mark.parametrize("fehler, satz", [
    (RuntimeError("die Brücke scheiterte: lib/a.dart:3:4: Error: x"), "lib/a.dart 3 4: Error: x"),
    (AttributeError("bereit"), "bereit"), (subprocess.TimeoutExpired("flutter", 3), "timed out")])
def test_scheitert_die_werkstatt_steht_es_auf_stderr(tmp_path, monkeypatch, capsys, fehler, satz):
    """guete.befunde liest stdout und stderr zusammen: Der Grund darf nie wie ein Befund aussehen."""
    class Werkstatt:
        def bereit(self):
            raise fehler
    monkeypatch.setattr(dartteile, "dart", lambda: "dart")
    monkeypatch.setattr(dartguete, "_bruecke", lambda _: type("Modul", (), {"_Werkstatt": Werkstatt, "QUELLE": "src"}))
    monkeypatch.chdir(_anlegen(tmp_path / "projekt"))
    code, zeilen, grund = _lauf(capsys, "src/logik/liste.dart")
    assert (code, zeilen) == (0, []) and satz in grund and guete.befunde(grund) == []


def test_aufruf_ohne_datei_und_mit_einer_die_fehlt(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert _lauf(capsys) == (2, [], "Aufruf: dartguete.py <datei.dart> …\n")
    code, zeilen, fehler = _lauf(capsys, "src/weg.dart")
    assert (code, zeilen) == (2, []) and fehler.startswith("dartguete: src/weg.dart: ")


def test_als_werkzeug_in_einem_eigenen_prozess(tmp_path):
    _schreibe(tmp_path / "a.dart", "void f() {\n  print('ä');\n}\n")
    lauf = subprocess.run([sys.executable, "-B", str(WERKBANK / "dartguete.py"), "a.dart"], cwd=tmp_path,
                          capture_output=True, text=True, encoding="utf-8")
    assert lauf.returncode == 1
    assert lauf.stdout.startswith("a.dart:2:3: DART02 print und debugPrint bleiben nicht im Code")
