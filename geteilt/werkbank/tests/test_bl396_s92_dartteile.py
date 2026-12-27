"""Skizze H, Welle S92 (Kit-BL-396): die Teile einer Datei in Dart (dartteile), wie phpteile für PHP.

DER ANLASS
    Der Owner am 2026-12-23 zur Reihenfolge der Sprachen, wörtlich: „PHP vor Dart Flutter, also im nächsten Projekt.“
    PHP trägt das Kit seit Welle S84. In Flutter baut es eine Stufe wie überall: Der Code aus dem Plan ersetzt eine
    Funktion oder eine Klasse in ihrer Datei, und was die Stufe nicht nennt, bleibt, wie es ist. Dafür muss die
    Werkbank eine Datei in Dart in ihre Teile zerlegen können.

WAS HIER GEPRUEFT WIRD
    (1) Die Teile: jede Form einer Deklaration mit ihrem Namen, samt Kommentar und Annotation darüber; Klammern in
        Zeichenketten und Kommentaren zählen nicht; beim Zusammensetzen geht nichts verloren.
    (2) Das Einsetzen: ersetzen, anhängen, ein Wert, ein import, das Widget und sein State; was außerhalb geändert
        wurde.
    (3) importe_richten: Der import von Material aus dem Training des Modells wird der von heute.
    (4) Die Texte im Code und die Maske, in der nur Code steht.
    (5) Ein catch, das einen Fehler verschluckt, und eines, das ihn sagt.
    (6) Der Syntaxfehler in einem Satz, und was einem Projekt in Flutter fehlt.
"""
import os
import subprocess
from pathlib import Path

import pytest

import dartteile

DART = pytest.mark.skipif(dartteile.dart() is None, reason="dart fehlt (es kommt mit dem Flutter SDK)")
FLUTTER = pytest.mark.skipif(dartteile.flutter_ordner() is None, reason="flutter fehlt")
WERKBANK = Path(dartteile.__file__).resolve().parent
LOESUNGEN = sorted((WERKBANK / "proben" / "flutter" / "loesungen").glob("*.dart"))
ALT = "import 'package:flutter/material.dart';\n"
NEU = "import 'package:material_ui/material_ui.dart';\n"

DATEI = """// Aufgaben laden und speichern
import 'dart:convert';

import 'package:shared_preferences/shared_preferences.dart';

import '../logik/aufgaben.dart';

const schluessel = 'aufgaben';

/// Lädt die Liste.
///
/// Leer, wenn noch nichts gespeichert ist.
@visibleForTesting
Future<List<Aufgabe>> laden() async {
  final text = await SharedPreferencesAsync().getString(schluessel);
  return text == null ? [] : [for (final e in jsonDecode(text) as List) Aufgabe.fromJson(e)];
}

/// Die Seite.
class Seite extends StatefulWidget {
  const Seite({super.key});

  @override
  State<Seite> createState() => _SeiteState();
}

class _SeiteState extends State<Seite> {
  @override
  Widget build(BuildContext context) => Text('}');
}

enum Filter { alle, offen }
"""


def _ohne_ende(text):
    return text.replace("\r\n", "\n").rstrip("\n")


# --- (1) Die Teile ----------------------------------------------------------------------------------------------------

def test_die_teile_einer_datei():
    alle = dartteile.teile(DATEI)
    assert [(t.art, t.name) for t in alle if t.art != "leer"] == [
        ("import", None), ("import", None), ("import", None), ("konstante", "schluessel"), ("funktion", "laden"),
        ("klasse", "Seite"), ("klasse", "_SeiteState"), ("klasse", "Filter")]
    laden = next(t for t in alle if t.name == "laden")
    assert laden.zeilen[0] == "/// Lädt die Liste." and laden.zeilen[-1] == "}", "der Kommentar darüber gehört dazu"
    assert dartteile.namen(DATEI) == ["schluessel", "laden", "Seite", "_SeiteState", "Filter"]
    assert dartteile.code_namen(DATEI) == dartteile.namen(DATEI) and dartteile.code_namen("void f( {") == []
    assert "\n".join(z for t in alle for z in t.zeilen) + "\n" == DATEI, "nichts geht verloren"


@pytest.mark.parametrize("code, art, name", [
    ("void f() {}", "funktion", "f"), ("f() => 1;", "funktion", "f"),
    ("int f(int a, {int b = 2}) => a;", "funktion", "f"), ("Map<String, List<int>> f() => {};", "funktion", "f"),
    ("T erstes<T extends Object>(List<T> l) => l[0];", "funktion", "erstes"),
    ("({int offen, String text}) zahlen() => (offen: 1, text: '');", "funktion", "zahlen"),
    ("(int, int) paar() => (1, 2);", "funktion", "paar"),
    ("void Function(int) melder() => (i) {};", "funktion", "melder"),
    ("Future<void> f() async {\n  await g();\n}", "funktion", "f"),
    ("Stream<int> z() async* {\n  yield 1;\n}", "funktion", "z"),
    ("Iterable<int> z() sync* {\n  yield 1;\n}", "funktion", "z"), ("external int f();", "funktion", "f"),
    ("int get doppelt => 2;", "funktion", "doppelt"), ("get x => 1;", "funktion", "x"),
    ("int get x {\n  return 1;\n}", "funktion", "x"), ("set x(int v) {}", "funktion", "x="),
    ("String get(String k) => k;", "funktion", "get"), ("ui.Image? bild() => null;", "funktion", "bild"),
    ("const a = 1;", "konstante", "a"), ("final a = <String, int>{'x': 1};", "konstante", "a"),
    ("var a;", "konstante", "a"), ("late final int a;", "konstante", "a"), ("int? a;", "konstante", "a"),
    ("List<Map<String, int>> a = [];", "konstante", "a"), ("void Function(int, String)? a;", "konstante", "a"),
    ("final a = b < c && d > e;", "konstante", "a"), ("final a = (int x) {\n  return x;\n};", "konstante", "a"),
    ("const a = {\n  'x': [1, 2],\n};", "konstante", "a"), ("(int, int) a = (1, 2);", "konstante", "a"),
    ("class A {}", "klasse", "A"), ("abstract interface class A<T> implements B<T> {}", "klasse", "A"),
    ("sealed class A {}", "klasse", "A"), ("abstract base mixin class A {}", "klasse", "A"),
    ("class A = B with C;", "klasse", "A"), ("mixin M on State<A> {}", "klasse", "M"),
    ("base mixin M {}", "klasse", "M"), ("enum E { a, b }", "klasse", "E"),
    ("enum E<T> with M {\n  a(1);\n\n  const E(this.x);\n  final int x;\n}", "klasse", "E"),
    ("extension X on String {}", "klasse", "X"), ("extension X<T> on List<T> {}", "klasse", "X"),
    ("extension on List<int> {}", "klasse", "extension on List<int>"),
    ("extension type Id(int wert) {}", "klasse", "Id"), ("extension type const Id._(int wert) {}", "klasse", "Id"),
    ("typedef F = void Function(int);", "klasse", "F"), ("typedef Karte<T> = Map<String, T>;", "klasse", "Karte"),
    ("typedef void F(int a);", "klasse", "F"), ("typedef F = void Function(int a, int b);", "klasse", "F"),
    ("final a = {1, 2}\n    .toList();", "konstante", "a"), ("@Art<int>(1)\nclass A {}", "klasse", "A"),
    ("import 'dart:async' show Timer;", "import", None), ("export 'a.dart';", "import", None),
    ("part 'a.g.dart';", "import", None), ("part of 'a.dart';", "import", None), ("library;", "import", None),
    ("library meine.app;", "import", None), ("part of meine.app;", "import", None),
    ("int a = 1, b = 2;", "anweisung", None), ("final a = b < 3, c = d > 4;", "anweisung", None),
])
def test_jede_deklaration_mit_ihrem_namen(code, art, name):
    """Der Name ist der deklarierte, nicht der Typ davor; mit einem Kommentar und Annotationen darüber derselbe."""
    assert [(t.art, t.name) for t in dartteile.teile(code)] == [(art, name)]
    if art != "import":
        oben = "/// Ein Satz mit { darin.\n@Deprecated('nimm (b)')\n@pragma('vm:entry-point')\n"
        teile = dartteile.teile(f"{oben}{code}\n\nvoid danach() {{}}\n")
        assert [(t.art, t.name) for t in teile if t.art != "leer"] == [(art, name), ("funktion", "danach")]
        assert teile[0].zeilen[0] == "/// Ein Satz mit { darin."


@pytest.mark.parametrize("inhalt", [
    "'}'", '"}"', "'it\\'s }'", "'''\n}\n'''", '"""\n} "x" }\n"""', "r'\\'", "r'$x }'", "'$x }'", "'${m['}']} }'",
    "'${a ? '${b(\"}\")}' : \"}\"} }'", "'''${f({'a': '}'})}'''", "1 /* } /* } */ } */", "1 // }",
    "'a' // }\n  '}'", "{'a': '{'}['a']", "'\\$ {'", "'🙂 }'"])
def test_eine_klammer_in_einem_text_oder_kommentar_zaehlt_nicht(inhalt):
    code = f"void f() {{\n  g({inhalt}\n  );\n}}\n\nvoid danach() {{}}\n"
    assert dartteile.namen(code) == ["f", "danach"]
    assert [t.zeilen[-1] for t in dartteile.teile(code) if t.name] == ["}", "void danach() {}"]


def test_ein_kommentar_mit_leerzeile_darunter_gehoert_keinem_teil():
    code = "// Regeln der App\n\n/* zu f */\nvoid f() {} // Schluss\n\n// am Ende\n"
    assert [(t.art, t.name, t.zeilen) for t in dartteile.teile(code)] == [
        ("kommentar", None, ["// Regeln der App"]), ("leer", None, [""]),
        ("funktion", "f", ["/* zu f */", "void f() {} // Schluss"]), ("leer", None, [""]),
        ("kommentar", None, ["// am Ende"])]


@pytest.mark.parametrize("code, satz", [
    ("void f() {\n  g();\n", "Zeile 1: die Klammer { schließt nie"),
    ("const a = 'x;\n", "Zeile 1: eine Zeichenkette mit ' endet nicht in ihrer Zeile"),
    ("const a = 1;\nconst b = '''x;\n", "Zeile 2: eine Zeichenkette mit ''' endet nicht$"),
    ("const a = '${b(';\n", "Zeile 1: "), ("const a = '${b';\n", "Zeile 1: "),
    ("/* offen\nconst a = 1;\n", r"Zeile 1: ein Kommentar /\* endet nicht"),
    ("void f() {}\n}\n", "Zeile 2: } schließt nichts"), ("void f() { g(]; }\n", "Zeile 1: ] schließt nichts"),
    ("const a = 1; const b = 2;\n", "Zeile 1: zwei Deklarationen oberster Ebene in einer Zeile"),
    ("const a = 1;\nint b\n", "Zeile 2: die Deklaration oberster Ebene endet nicht"),
])
def test_was_sich_nicht_zerlegen_laesst(code, satz):
    with pytest.raises(dartteile.TeilFalsch, match=f"^{satz}"):
        dartteile.teile(code)
    assert dartteile.code_namen(code) == []


@pytest.mark.parametrize("pfad", LOESUNGEN, ids=lambda p: p.stem)
def test_jede_loesung_der_probe_laesst_sich_zerlegen_und_wieder_einsetzen(pfad):
    text = pfad.read_text(encoding="utf-8")
    assert "\n".join(z for t in dartteile.teile(text) for z in t.zeilen).rstrip("\n") == _ohne_ende(text)
    assert dartteile.namen(text), pfad.name
    assert dartteile.einsetzen(text, text, False) == _ohne_ende(text) + "\n"
    assert dartteile.importe_richten(text) == text
    assert dartteile.stille_faenge(text) == [], "die Lösung verschluckt keinen Fehler"


# --- (2) Einsetzen ----------------------------------------------------------------------------------------------------

def test_ein_teil_ersetzt_den_gleichnamigen_an_seiner_stelle():
    neu = dartteile.einsetzen(DATEI, "/// Neu.\nFuture<List<Aufgabe>> laden() async => [];\n", False)
    assert "/// Neu.\nFuture<List<Aufgabe>> laden() async => [];\n\n/// Die Seite." in neu
    assert "Leer, wenn noch nichts" not in neu and "@visibleForTesting" not in neu
    assert dartteile.namen(neu) == dartteile.namen(DATEI)
    assert dartteile.einsetzen(DATEI, DATEI, False) == DATEI
    # get und set tragen denselben Namen und sind zwei Teile
    paar = "int get x => 1;\n\nset x(int v) {}\n"
    neu = dartteile.einsetzen(paar, "set x(int v) => y = v;\n", False)
    assert neu == "int get x => 1;\n\nset x(int v) => y = v;\n"


def test_was_neu_ist_kommt_an_seinen_platz():
    neu = dartteile.einsetzen(DATEI, "const zwei = 2;\n\nvoid leeren() {}\n", False)
    assert "const schluessel = 'aufgaben';\n\nconst zwei = 2;\n\n/// Lädt die Liste." in neu
    assert neu.endswith("enum Filter { alle, offen }\n\nvoid leeren() {}\n")
    assert dartteile.einsetzen("", "void f() {}\n", False) == "void f() {}\n"
    assert dartteile.einsetzen("alles alte\n", "\nvoid f() {}\r\n\r\n", True) == "void f() {}\n", "neu: der Code allein"


def test_ein_wert_mit_zwei_namen_ist_kein_teil():
    with pytest.raises(dartteile.TeilFalsch, match="eigene Deklaration mit einem Namen, hier: int a = 1, b = 2;"):
        dartteile.einsetzen(DATEI, "int a = 1, b = 2;\n", False)


@pytest.mark.parametrize("dazu, erwartet", [
    ("import 'dart:async';", "// Aufgaben laden und speichern\nimport 'dart:async';\nimport 'dart:convert';\n\n"),
    ("import 'dart:math';", "import 'dart:convert';\nimport 'dart:math';\n\n"),
    (NEU.strip(), f"\n\n{NEU}import 'package:shared_preferences/shared_preferences.dart';\n\n"),
    ("import '../logik/filter.dart';", "import '../logik/aufgaben.dart';\nimport '../logik/filter.dart';\n\n"),
    ("export 'x.dart';", "import '../logik/aufgaben.dart';\n\nexport 'x.dart';\n\n"),
    ("import 'dart:convert' show jsonDecode;", "speichern\nimport 'dart:convert';\n\nimport 'package:"),
    ("import 'dart:convert' as c;", "import 'dart:convert';\nimport 'dart:convert' as c;\n\n"),
])
def test_ein_import_kommt_zu_den_anderen(dazu, erwartet):
    """Erst dart:, dann package:, dann die eigenen Dateien, je nach dem Alphabet; der Kopfkommentar bleibt oben."""
    neu = dartteile.einsetzen(DATEI, dazu + "\n", False)
    assert erwartet in neu
    assert dartteile._rest(neu, set()) == dartteile._rest(DATEI, set()), "der Rest bleibt"
    assert dartteile.einsetzen(neu, dazu + "\n", False) == neu, "ein zweites Mal ändert nichts"


def test_ein_import_in_einer_datei_ohne_import():
    assert dartteile.einsetzen("// Kopf\n\n/// Tut.\nvoid f() {}\n", "import 'dart:math';\n", False) == (
        "// Kopf\n\nimport 'dart:math';\n\n/// Tut.\nvoid f() {}\n")
    for da in ("import 'b.dart';\n", NEU):
        assert dartteile.einsetzen(f"{da}\nvoid f() {{}}\n", "import 'dart:math';\n", False) == (
            f"import 'dart:math';\n\n{da}\nvoid f() {{}}\n")


@pytest.mark.parametrize("da, dazu, erwartet", [
    ("", " show A", ""), (" show A", "", ""), ("", " hide A", ""), (" hide A", "", ""),
    (" show A", " show B, A", " show A, B"), (" hide A, B", " hide B, C", " hide B"),
    (" hide A, B", " show A", " hide B"), (" show A", " hide A, B", " hide B"), (" hide A", " show A", ""),
    (" as x", " as x show A", " as x"), (" show A\n    show B", " show A show B", " show A\n    show B")])
def test_zwei_importe_derselben_adresse_laden_was_beide_laden(da, dazu, erwartet):
    datei, code = f"import 'x.dart'{da};\n", f"import 'x.dart'{dazu};\n"
    assert dartteile.einsetzen(datei, code, False) == f"import 'x.dart'{erwartet};\n"


def test_der_state_gehoert_zu_seinem_widget():
    neu = dartteile.einsetzen("class A extends StatelessWidget {}\n\nvoid f() {}\n",
                              "class A extends StatefulWidget {}\n\nclass _AState extends State<A> {}\n", False)
    assert dartteile.namen(neu) == ["A", "_AState", "f"], "der neue State steht direkt hinter seinem Widget"
    assert dartteile.staaten(neu) == {"A": "_AState"} and dartteile.staaten("class {") == {}
    # Er heißt jetzt anders: Der alte bliebe sonst ohne Widget liegen
    anders = dartteile.einsetzen(neu, "class _AZustand extends State<A> {}\n", False)
    assert dartteile.namen(anders) == ["A", "_AZustand", "f"]
    # Der Code bringt beide Namen: Keiner geht verloren
    beide = dartteile.einsetzen(neu, "class _AState {}\n\nclass _AZustand extends State<A> {}\n", False)
    assert dartteile.namen(beide) == ["A", "_AZustand", "_AState", "f"]
    # Das Widget braucht keinen State mehr: State<A> ließe sich nicht mehr übersetzen
    ohne = dartteile.einsetzen(neu, "class A extends StatelessWidget {}\n", False)
    assert ohne == "class A extends StatelessWidget {}\n\nvoid f() {}\n"
    # Nur das Widget geändert: Der State bleibt
    assert dartteile.namen(dartteile.einsetzen(neu, "class A extends StatefulWidget {\n}\n", False)) == [
        "A", "_AState", "f"]


def test_was_ausserhalb_der_genannten_teile_geaendert_wurde():
    state = DATEI.replace("Text('}')", "Text('neu')")
    assert not dartteile.ausserhalb(DATEI, state, ["Seite"]), "der State gehört zum Widget"
    assert not dartteile.ausserhalb(DATEI, state, ["_SeiteState"])
    assert dartteile.ausserhalb(DATEI, state, ["laden"])
    widget = DATEI.replace("/// Die Seite.", "/// Eine Seite.")
    assert not dartteile.ausserhalb(DATEI, widget, ["_SeiteState"]) and dartteile.ausserhalb(DATEI, widget, ["Filter"])
    dazu = DATEI.replace("import 'dart:", "import 'dart:async';\nimport 'dart:") + "\n\nvoid neu() {}\n"
    assert not dartteile.ausserhalb(DATEI, dazu, ["neu"]), "import und Leerzeilen zählen nicht"
    assert dartteile.ausserhalb(DATEI, dazu, ["laden"])
    assert not dartteile.ausserhalb(DATEI, state, ["summe"]), "die Zeile funktion meint eine andere Datei"
    assert dartteile.ausserhalb(DATEI, state + "\nint summe() => 1;\n", ["summe"]), "ein neuer Teil dieser Datei"
    assert not dartteile.ausserhalb(DATEI, "class {", ["laden"]), "das zeigt der Test"


# --- (3) Der import von Material --------------------------------------------------------------------------------------

@pytest.mark.parametrize("vorher, nachher", [
    (ALT, NEU), (ALT.replace("'", '"'), NEU), (ALT + NEU, NEU), (NEU + ALT, NEU), (ALT + ALT, NEU),
    # So half sich das Modell in der Probe: beide nebeneinander, und im alten fehlt, was es aus dem neuen will
    (ALT.replace(";", " hide TextField, FilledButton;") + NEU.replace(";", " show TextField, FilledButton;"), NEU),
    (ALT.replace(";", "\n    hide\n        TextField,\n        FilledButton;"), NEU),
    (ALT.replace(";", " show Text;"), NEU),
    (ALT.replace(";", " as m;"), NEU.replace(";", " as m;")),
    (ALT.replace(";", " as m;") + NEU, NEU.replace(";", " as m;") + NEU),
    ("import 'dart:async';\n\n" + ALT + "\n" + NEU, "import 'dart:async';\n\n" + NEU),
    (NEU + "\n" + ALT, NEU), (ALT + "\n" + NEU, NEU),
    ("import 'dart:async'; " + ALT, "import 'dart:async'; " + NEU),
    (ALT + "import 'package:intl/intl.dart';\n" + NEU, "import 'package:intl/intl.dart';\n" + NEU),
    (ALT.replace("\n", " // alt\n") + NEU, " // alt\n" + NEU),
    (ALT.replace(";", "; // Material"), NEU.replace(";", "; // Material")),
    ("// Kopf\n" + ALT + "import '../logik/x.dart';\n", "// Kopf\n" + NEU + "import '../logik/x.dart';\n"),
    (ALT.replace("\n", "\r\n"), NEU),
])
def test_der_alte_import_wird_der_neue(vorher, nachher):
    rest = "\nvoid main() => runApp(const App());\n"
    ergebnis = dartteile.importe_richten(vorher + rest)
    assert ergebnis == nachher + rest
    assert dartteile.importe_richten(ergebnis) == ergebnis, "ein zweites Mal ändert nichts"


@pytest.mark.parametrize("text", [
    NEU + "\nvoid f() {}\n", "import 'package:meine_app/a.dart';\nimport 'package:flutter/services.dart';\n",
    "// " + ALT, "/*\n" + ALT + "*/\nvoid f() {}\n", "const a = '''\n" + ALT + "''';\n",
    "import '../a.dart';\r\nvoid f() {}\r\n", NEU.replace(";", " hide Text;"), ""])
def test_ein_text_ohne_den_alten_import_bleibt(text):
    assert dartteile.importe_richten(text) == text


def test_auch_ein_code_mit_syntaxfehler_bekommt_den_neuen_import():
    assert dartteile.importe_richten(ALT + "void f() { g('x); }\n") == NEU + "void f() { g('x); }\n"


# --- (4) Texte und Maske ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("code, muster", [
    ("Text('${liste.length} Einträge')", ["<> Einträge"]), ("Text('$n  offen')", ["<> offen"]),
    ("Text('Bitte einen '\n    'Text eingeben.')", ["Bitte einen Text eingeben."]),
    ("f('a', 'b')", ["a", "b"]), ("f('$a$b')", ["<><>"]), (r"f('It\'s \u00e4 \u{1F600}')", ["It's ä 😀"]),
    (r"f(r'$x \n')", [r"$x \n"]), ("f('''\nZeile $x\nzwei''')", ["Zeile <> zwei"]), (r"f('5 \$')", ["5 $"]),
    ("f('${a ? 'x' : 'y'} Einträge ' 'und mehr', 'z')", ["<> Einträge und mehr", "x", "y", "z"]),
    ("// 'nein'\nf('ja')", ["ja"]), ("f('offen)", [])])
def test_die_texte_eines_codes(code, muster):
    assert dartteile.muster(code) == muster


def test_die_stuecke_zwischen_den_werten():
    assert dartteile.zeichenketten("f('$x Einträge', 'ja', '', 'von $a bis $b')") == [
        " Einträge", "ja", "", "von ", " bis "]
    assert dartteile.zeichenketten("f('''  \n  a\nb''')") == ["  a\nb"], "der Rest der ersten Zeile zählt nicht"


def test_die_maske_ist_gleich_lang_und_zeigt_nur_code():
    code = "f('x ${g(\"y\")} $name'); // h()\n/* i() */ j();\n"
    maske = dartteile.maske_code(code)
    assert len(maske) == len(code) == len(dartteile.maske(code)) and maske.count("\n") == 2
    assert maske.split() == ["f(", "g(", ")", "name", ");", "j();"]
    assert all(m in (c, " ") for m, c in zip(maske, code))
    assert dartteile.maske_code("f('offen);") is None and dartteile.maske_code("f();\r\n") is None


# --- (5) Ein catch, das einen Fehler verschluckt ----------------------------------------------------------------------

def _laden(catch, on="catch (e)", versuch="liste = await laden();", danach=""):
    return f"Future<void> f() async {{\n  try {{\n    {versuch}\n  }} {on} {{\n    {catch}\n  }}\n{danach}}}\n"


@pytest.mark.parametrize("on, catch, still", [
    ("catch (e)", "", True), ("catch (_)", "// nichts zu tun", True), ("on FormatException", "", True),
    ("catch (e)", "print(e);", True), ("on FormatException catch (e)", "debugPrint('Fehler: $e');", True),
    ("catch (e)", "if (kDebugMode) { print(e); }", True), ("catch (e, s)", "developer.log('x', error: e);", True),
    ("catch (e)", "return [];", True), ("catch (e)", "return const <Aufgabe>[]; // leer", True),
    ("catch (e)", "return <String, int>{};", True), ("catch (e)", "return List.empty();", True),
    ("catch (e)", "return;", True), ("catch (e)", "return null;", True), ("catch (e)", "return false;", True),
    ("on Exception catch (e)", "return [];", True), ("on PlatformException", "return '';", True),
    ("catch (e)", "setState(() => _liste = []);", True), ("catch (e)", "_liste.clear();", True),
    ("catch (e)", "setState(() { _liste = []; _laedt = false; });", True),
    ("catch (e)", "if (mounted) setState(() => _laedt = false); else return;", True),
    ("catch (e)", "rethrow;", False), ("catch (e)", "throw SpeicherFehler('$e');", False),
    ("catch (e)", "print(e); rethrow;", False), ("catch (e)", "return 'Nicht geladen.';", False),
    ("catch (e)", "setState(() { _liste = []; _fehler = 'Nicht geladen.'; });", False),
    ("catch (e)", "setState(() => _kaputt = true);", False), ("catch (e)", "beiFehler(e);", False),
    ("catch (e)", "if (mounted) { ScaffoldMessenger.of(context).showSnackBar(leiste); }", False),
    ("on FormatException", "return [];", False), ("on ArgumentError catch (e)", "return null;", False),
    ("on PathNotFoundException", "return [];", False)])
def test_ein_catch_das_den_fehler_verschluckt(on, catch, still):
    art = on.split()[1] if on.startswith("on ") else "Object"
    assert dartteile.stille_faenge(_laden(catch, on)) == ([(4, [art])] if still else [])


def test_null_ist_beim_lesen_einer_eingabe_eine_antwort():
    """Wer eine Zahl liest, darf mit null sagen, dass es keine ist; wer lädt, verliert so die Daten."""
    assert dartteile.stille_faenge(_laden("return null;", versuch="return double.parse(text);")) == []
    assert dartteile.stille_faenge(_laden("return null;", versuch="return jsonDecode(text);")) == [(4, ["Object"])]


@pytest.mark.parametrize("catch, danach, still", [
    ("notizen = null;", "  setState(() => _fehler = notizen == null);\n", False), ("notizen = null;", "", True),
    ("_ok = false;", "  if (!_ok) zeige();\n", False), ("_ok = false;", "  setState(() {});\n", True),
    ("_laedt = false;", "  if (!_laedt) zeige();\n", True),
    ("// unten", "  throw SpeicherFehler('Nicht lesbar.');\n", False), ("return [];", "  throw A();\n", True),
    ("// unten\n  } finally {\n    zu();", "  throw A();\n", False),
    ("// unten", "  weiter();\n  throw A();\n", True)])
def test_was_danach_kommt_zaehlt_mit(catch, danach, still):
    """Ein Merker, nach dem der Code fragt, sagt den Fehler dort; hinter einem leeren catch, das gleich zu throw führt,
    verschwindet nichts. So lösen es zwei Aufgaben der Probe (06, 14)."""
    assert bool(dartteile.stille_faenge(_laden(catch, danach=danach))) is still


def test_jedes_catch_zaehlt_fuer_sich():
    code = ("void f() {\n  try {\n    try {\n      a();\n    } on FormatException {\n    } catch (e) {\n"
            "      rethrow;\n    }\n  } on io.IOException catch (_) {\n    return [];\n  } finally {\n"
            "    b();\n  }\n}\n")
    assert dartteile.stille_faenge(code) == [(5, ["FormatException"]), (9, ["IOException"])]
    assert dartteile.stille_faenge("// try { a(); } catch (e) {}\nf('try {} catch (e) {}');\n") == []


@pytest.mark.parametrize("ruf, still", [
    ("speichern().catchError((_) {});", True), ("speichern().catchError((e) => <String, int>{});", True),
    ("speichern().catchError((Object e) async { debugPrint('$e'); });", True),
    ("strom.listen((_) {}, onError: (e) {});", True), ("speichern().onError<Exception>((e, s) => null);", True),
    ("speichern().catchError((e) => zeige(e));", False), ("speichern().catchError((e) { _fehler = '$e'; });", False),
    ("lesen().onError<FormatException>((e, s) => []);", False), ("strom.listen((_) {}, onError: zeige);", False)])
def test_ein_fehler_an_einem_future(ruf, still):
    assert dartteile.stille_faenge(f"void f() {{\n  {ruf}\n}}\n") == (
        [(2, ["Exception" if "Exception" in ruf else "Object"])] if still else [])


# --- (6) Syntaxfehler und Vorbereitung --------------------------------------------------------------------------------

@DART
@pytest.mark.parametrize("code, satz", [
    ("void f() {}\n", None), ("", None),
    ("void f() {\n  int x = 1\n}\n", "Zeile 2: Expected to find ';'. (in: int x = 1)"),
    ("void f() {\r\n  g('abc);\r\n}\r\n", "Zeile 2: Unterminated string literal. (in: g('abc);)"),
    ("void _hinzufügen() {}\n", "Zeile 1: das Zeichen ü steht in einem Namen; Namen in Dart nur aus a bis z, A bis Z, "
                                "0 bis 9 und _ (in: void _hinzufügen() {})")])
def test_der_syntaxfehler_in_einem_satz(code, satz):
    assert dartteile.syntaxfehler(code) == satz


def test_haengt_dart_sagt_es_der_satz(monkeypatch):
    def haengt(*_, **__):
        raise subprocess.TimeoutExpired("dart", 60)
    monkeypatch.setattr(dartteile, "dart", lambda: "dart")
    monkeypatch.setattr(dartteile.subprocess, "run", haengt)
    assert dartteile.syntaxfehler("void f() {}\n").startswith("dart format nicht gelaufen: ")


def test_ohne_dart_sagt_es_der_satz(monkeypatch, tmp_path):
    monkeypatch.setattr(dartteile, "flutter_ordner", lambda: None)
    monkeypatch.setenv("PATH", str(tmp_path))
    assert dartteile.dart() is None
    assert dartteile.syntaxfehler("void f() {}\n") == "Dart fehlt: flutter ist nicht im PATH."


def _flutter(ort):
    (ort / "bin" / "cache" / "dart-sdk" / "bin").mkdir(parents=True)
    for name in ("dart", "dart.exe"):
        (ort / "bin" / "cache" / "dart-sdk" / "bin" / name).write_text("", encoding="utf-8")
    return ort


def test_was_dem_projekt_fehlt(tmp_path, monkeypatch):
    monkeypatch.setenv("FLUTTER_ROOT", str(_flutter(tmp_path / "flutter")))
    satz = dartteile.vorbereitung(tmp_path, "pruefungen")
    alles = ", ".join(["pubspec.yaml", *(f"pruefungen/{n}" for n in dartteile.BRUECKE)])
    assert satz.startswith(f"im Projekt in Flutter fehlt {alles}; ") and "install --lokal" in satz
    (tmp_path / "pubspec.yaml").write_text("name: app\n", encoding="utf-8")
    (tmp_path / "tests").mkdir()
    for name in dartteile.BRUECKE[:2]:
        (tmp_path / "tests" / name).write_text("", encoding="utf-8")
    assert dartteile.vorbereitung(tmp_path).startswith("im Projekt in Flutter fehlt tests/flutterbruecke_rufe.dart; ")
    (tmp_path / "tests" / dartteile.BRUECKE[2]).write_text("", encoding="utf-8")
    assert dartteile.vorbereitung(tmp_path) == ""
    monkeypatch.setattr(dartteile, "flutter_ordner", lambda: None)
    assert "fehlt flutter (docs.flutter.dev" in dartteile.vorbereitung(tmp_path)


def test_die_bruecke_liegt_im_kit():
    assert all((WERKBANK / "flutter" / n).is_file() for n in dartteile.BRUECKE)


def test_wo_flutter_liegt(tmp_path, monkeypatch):
    """Wie in der Brücke: FLUTTER_ROOT, dann der Suchpfad (auch über einen Verweis), dann die üblichen Ordner."""
    monkeypatch.setenv("HOME", str(tmp_path / "daheim"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "daheim"))
    monkeypatch.setenv("PATH", str(tmp_path / "leer"))
    monkeypatch.delenv("FLUTTER_ROOT", raising=False)
    assert dartteile.flutter_ordner() is None
    daheim = _flutter(tmp_path / "daheim" / "development" / "flutter")
    assert dartteile.flutter_ordner() == daheim
    monkeypatch.setenv("FLUTTER_ROOT", str(tmp_path / "gibt-es-nicht"))
    assert dartteile.flutter_ordner() == daheim
    if os.name != "nt":  # ein Verweis braucht unter Windows Rechte
        im_pfad = _flutter(tmp_path / "im-pfad")
        (im_pfad / "bin" / "flutter").write_text("#!/bin/sh\n", encoding="utf-8")
        (im_pfad / "bin" / "flutter").chmod(0o755)
        (tmp_path / "leer").mkdir()
        (tmp_path / "leer" / "flutter").symlink_to(im_pfad / "bin" / "flutter")
        assert dartteile.flutter_ordner() == im_pfad
    monkeypatch.setenv("FLUTTER_ROOT", str(_flutter(tmp_path / "gesetzt")))
    assert dartteile.flutter_ordner() == tmp_path / "gesetzt"
    name = "dart.exe" if os.name == "nt" else "dart"
    assert dartteile.dart() == str(tmp_path / "gesetzt" / "bin" / "cache" / "dart-sdk" / "bin" / name)


@FLUTTER
def test_was_dart_und_flutter_mitbringen():
    """Diese Namen hält plan nie für einen vertippten des Projekts (selbstpruefung.namen_richten)."""
    da = dartteile.eingebaute()
    assert {"setState", "showDialog", "initState", "runApp", "where", "jsonDecode", "Text", "ArgumentError", "File",
            "AnimatedScale", "FilledButton", "showModalBottomSheet", "SharedPreferencesAsync", "setStringList",
            "getInstance", "showGeneralDialog"} <= da
    assert not {"_hinzufuegen", "aufgabenLaden", "mitErledigt", "MyApp", "HomePage"} & da
    assert dartteile.eingebaute() is da, "gelesen wird einmal je Lauf"


def test_ohne_flutter_ist_nichts_eingebaut(monkeypatch):
    monkeypatch.setattr(dartteile, "flutter_ordner", lambda: None)
    dartteile.eingebaute.cache_clear()
    try:
        assert dartteile.eingebaute() == frozenset()
    finally:
        dartteile.eingebaute.cache_clear()
