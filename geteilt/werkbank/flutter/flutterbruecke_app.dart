// Teil der Brücke von pytest zu Flutter (vom T.E.A.M.-Kit, Kit-BL-396, Welle S92). Nicht von Hand ändern: Ein Update
// des Kits legt sie neu ab. Sie bedient die App wie ein Mensch (tippen, drücken, lesen, neu starten), ohne Handy und
// ohne Fenster: ein laufender flutter test, der über eine Leitung Befehle von flutterbruecke.py annimmt, je Zeile ein
// JSON, je Antwort eine Zeile. Je with app() ist es ein eigener Test mit leerem Gerät.
//
// Klassen aus Material sucht sie nach ihrem Namen, nie nach ihrem Typ: material_ui und das alte
// package:flutter/material.dart haben gleichnamige, aber verschiedene Klassen.
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/foundation.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';

/// Der Aufruf des Tests passt nicht (ein Wert, den die Brücke nicht wandeln kann): Das liegt am Test, nicht am Code.
class Aufruf implements Exception {
  final String meldung;
  Aufruf(this.meldung);
  @override
  String toString() => meldung;
}

/// Was der Test auf dem Bildschirm sucht, ist nicht zu sehen: Das zählt wie eine Prüfung, die nicht stimmt.
class NichtZuSehen implements Exception {
  final String meldung;
  NichtZuSehen(this.meldung);
  @override
  String toString() => meldung;
}

/// Was die erzeugte Datei (test/treiber_test.dart) mitgibt: der Start der App, je Aufruf des Tests ein Stück Code, das
/// ein Widget baut oder eine Funktion ruft, die Klassen des Projekts und der Speicher des Geräts.
class Teile {
  final Map<String, dynamic Function(Werte w)> stuecke;
  final void Function() typen;
  final Widget Function(Widget kind) huelle;
  final void Function(Map<String, Object> werte)? speicherSetzen;
  final void Function()? speicherNeuLesen;
  final Future<Map<String, Object?>> Function()? speicherLesen;

  /// Ab jetzt antwortet der Speicher nicht, bis ladenWeiter kommt; das sagt, wie oft ihn die App bis dahin fragte, oder
  /// null, wenn er ohnehin antwortet.
  final void Function()? ladenHalten;
  final int? Function()? ladenWeiter;

  /// Ob das Gerät zum Speichern länger braucht als ein Finger zum zweiten Tippen, und ob es gerade noch speichert
  /// (Kit-BL-678).
  final void Function(bool ja)? langsam;
  final bool Function()? speichert;
  const Teile({
    required this.stuecke,
    required this.typen,
    required this.huelle,
    this.speicherSetzen,
    this.speicherNeuLesen,
    this.speicherLesen,
    this.ladenHalten,
    this.ladenWeiter,
    this.langsam,
    this.speichert,
  });
}

// --- Aus JSON wird, was der Parameter verlangt -----------------------------------------------------------------------

final Map<Type, Object? Function(Object? v)> _wandler = {};
final Map<String, List<Object?>> _aufrufe = {};

Type _art<T>() => T;

/// Meldet eine Klasse an, die aus JSON entsteht, dazu Listen, Mengen und Maps davon.
void typ<X>(X Function(Object? v) w) {
  _wandler[X] = w;
  _wandler[_art<X?>()] = (v) => v == null ? null : w(v);
  List<X> liste(Object? v) => <X>[for (final e in v! as List) w(e)];
  _wandler[_art<List<X>>()] = liste;
  _wandler[_art<List<X>?>()] = (v) => v == null ? null : liste(v);
  _wandler[_art<Iterable<X>>()] = liste;
  _wandler[_art<Set<X>>()] = (v) => liste(v).toSet();
  _wandler[_art<List<List<X>>>()] = (v) => <List<X>>[for (final e in v! as List) liste(e)];
  _wandler[_art<Map<String, X>>()] = (v) => <String, X>{for (final e in (v! as Map).entries) '${e.key}': w(e.value)};
  _wandler[_art<Map<int, X>>()] = (v) => <int, X>{
    for (final e in (v! as Map).entries) int.parse('${e.key}'): w(e.value),
  };
  _wandler[_art<Map<String, List<X>>>()] = (v) => <String, List<X>>{
    for (final e in (v! as Map).entries) '${e.key}': liste(e.value),
  };
}

void _grundtypen() {
  typ<int>((v) => v! as int);
  typ<double>((v) => (v! as num).toDouble());
  typ<num>((v) => v! as num);
  typ<String>((v) => v! as String);
  typ<bool>((v) => v! as bool);
  typ<DateTime>((v) => DateTime.parse(v! as String));
  typ<Duration>((v) => Duration(microseconds: ((v! as num) * 1000000).round()));
  typ<Key>((v) => ValueKey<String>(v! as String));
  typ<Color>((v) => Color(0xFF000000 | int.parse((v! as String).replaceFirst('#', ''), radix: 16)));
  _wandler[_art<Map<String, dynamic>>()] = (v) => (v! as Map).cast<String, dynamic>();
  // Was eine Seite einem Widget für sein Feld mitgibt: Ein Text wird der Controller, in dem er steht (Kit-BL-677)
  typ<TextEditingController>((v) => TextEditingController(text: v as String?));
  typ<FocusNode>((v) => FocusNode());
  typ<ScrollController>((v) => ScrollController());
}

class _Fehlt {
  const _Fehlt();
}

T _merker<T>(Map<dynamic, dynamic> m) {
  final name = m[r'$merker'] as String;
  final ergebnis = m['ergebnis'];
  void merken(List<Object?> werte) => (_aufrufe[name] ??= []).add([
    for (final w in werte)
      if (w is! _Fehlt) heraus(w),
  ]);
  const f = _Fehlt();
  Future<Null> nichts([Object? a = f, Object? b = f, Object? c = f, Object? d = f]) async {
    merken([a, b, c, d]);
  }

  bool wahr([Object? a = f, Object? b = f, Object? c = f, Object? d = f]) {
    merken([a, b, c, d]);
    return ergebnis as bool;
  }

  String text([Object? a = f, Object? b = f, Object? c = f, Object? d = f]) {
    merken([a, b, c, d]);
    return ergebnis as String;
  }

  Future<bool> spaeterWahr([Object? a = f, Object? b = f, Object? c = f, Object? d = f]) async => wahr(a, b, c, d);
  Future<String> spaeterText([Object? a = f, Object? b = f, Object? c = f, Object? d = f]) async => text(a, b, c, d);
  final passend = switch (ergebnis) {
    bool() => [wahr, spaeterWahr],
    String() => [text, spaeterText],
    _ => [nichts],
  };
  for (final Object? kandidat in passend) {
    if (kandidat is T) return kandidat;
  }
  throw Aufruf('merker("$name"): für $T kann die Brücke keinen Merker bauen');
}

T _hinein<T>(Object? wert, String wo) {
  if (wert is Map && wert.containsKey(r'$merker')) return _merker<T>(wert);
  if (wert is Map && wert.length == 1 && wert.containsKey(r'$zahl')) {
    wert = {'NaN': double.nan, 'INF': double.infinity, '-INF': double.negativeInfinity}[wert[r'$zahl']];
  }
  final wandler = _wandler[T];
  if (wandler != null) {
    try {
      return wandler(wert) as T;
    } on TypeError {
      throw Aufruf('$wo: ${jsonEncode(wert)} passt nicht auf $T');
    } on ArgumentError {
      throw Aufruf('$wo: ${jsonEncode(wert)} gibt es in $T nicht');
    }
  }
  if (wert is T) return wert;
  throw Aufruf('$wo: ${jsonEncode(wert)} passt nicht auf $T; eine Klasse des Projekts braucht dafür '
      'fromJson(Map<String, dynamic>)');
}

/// Die Argumente eines Aufrufs: w(0) das erste, w('name') ein benanntes, je in der Art, die der Parameter verlangt.
class Werte {
  final List<Object?> args;
  final Map<String, Object?> benannt;
  const Werte(this.args, this.benannt);
  bool hat(String name) => benannt.containsKey(name);
  T call<T>(Object wo) => _hinein<T>(wo is int ? args[wo] : benannt[wo], wo is int ? 'Argument ${wo + 1}' : '$wo');
}

String _farbe(Color f) => '#${(f.toARGB32() & 0xFFFFFF).toRadixString(16).padLeft(6, '0').toUpperCase()}';

/// Zurück nach JSON: eine Klasse über toJson, sonst ihr Text.
Object? heraus(Object? wert) {
  switch (wert) {
    case null || String() || bool() || int():
      return wert;
    case double():
      if (wert.isNaN) return {r'$zahl': 'NaN'};
      if (wert.isInfinite) return {r'$zahl': wert > 0 ? 'INF' : '-INF'};
      return wert;
    case DateTime():
      return wert.toIso8601String();
    case Duration():
      return wert.inMicroseconds / 1000000;
    case Enum():
      return wert.name;
    case Color():
      return _farbe(wert);
    case Iterable():
      return [for (final w in wert) heraus(w)];
    case Map():
      return {for (final e in wert.entries) '${heraus(e.key)}': heraus(e.value)};
    case Function():
      return '<funktion>';
  }
  try {
    return heraus((wert as dynamic).toJson() as Object?);
  } on NoSuchMethodError {
    return '$wert';
  }
}

// --- Die Leitung zu flutterbruecke.py --------------------------------------------------------------------------------

class _Leitung {
  Socket? _draht;
  late StreamIterator<String> _zeilen;

  Future<Map<String, dynamic>?> naechster() async {
    if (_draht == null) {
      final tor = int.parse(Platform.environment['FLUTTERBRUECKE_LEITUNG']!);
      _draht = await Socket.connect(InternetAddress.loopbackIPv4, tor);
      _zeilen = StreamIterator(utf8.decoder.bind(_draht!).transform(const LineSplitter()));
    }
    return await _zeilen.moveNext() ? jsonDecode(_zeilen.current) as Map<String, dynamic> : null;
  }

  Future<void> sage(Map<String, Object?> antwort) async {
    _draht!.writeln(jsonEncode(antwort));
    await _draht!.flush();
  }
}

/// Die Schriften des Geräts: Die Schrift der Tests von Flutter ist rund doppelt so breit und meldete Überläufe, die es
/// auf keinem Handy gibt.
Future<void> _schriften() async {
  final ordner = '${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts';
  Future<ByteData> lies(String name) async =>
      ByteData.sublistView(await File('$ordner/$name').readAsBytes());
  final roboto = FontLoader('Roboto');
  for (final art in ['Regular', 'Medium', 'Bold', 'Light', 'Italic']) {
    if (File('$ordner/Roboto-$art.ttf').existsSync()) roboto.addFont(lies('Roboto-$art.ttf'));
  }
  await roboto.load();
  if (File('$ordner/MaterialIcons-Regular.otf').existsSync()) {
    await (FontLoader('MaterialIcons')..addFont(lies('MaterialIcons-Regular.otf'))).load();
  }
}

// --- Eine Sitzung: ein leeres Gerät mit der App oder einem Widget ----------------------------------------------------

const _dichte = 2.0;
const _tastatur = 300.0;

class _Sitzung {
  final WidgetTester tester;
  final Teile teile;
  final List<Map<String, Object?>> fehler = [];
  void Function()? _beginn;
  String? kopiert; // was in der Zwischenablage liegt
  bool unrein = false; // eine App ließ sich nicht beenden, Reste davon hängen noch im Prozess

  _Sitzung(this.tester, this.teile) {
    tester.binding.defaultBinaryMessenger.setMockMethodCallHandler(SystemChannels.platform, (ruf) async {
      switch (ruf.method) {
        case 'Clipboard.setData':
          kopiert = (ruf.arguments as Map)['text'] as String?;
        case 'Clipboard.getData':
          return kopiert == null ? null : {'text': kopiert};
        case 'Clipboard.hasStrings':
          return {'value': kopiert?.isNotEmpty ?? false};
      }
      return null;
    });
  }

  void groesse(num breite, num hoehe) {
    tester.view.devicePixelRatio = _dichte;
    tester.view.physicalSize = Size(breite * _dichte, hoehe * _dichte);
    tester.view.padding = const FakeViewPadding(top: 24 * _dichte, bottom: 16 * _dichte);
    tester.view.viewPadding = const FakeViewPadding(top: 24 * _dichte, bottom: 16 * _dichte);
  }

  bool get _mitTastatur => tester.view.viewInsets.bottom > 0;

  /// Auf dem Handy nimmt die Tastatur den unteren Teil des Bildschirms: Was dann nicht mehr passt, läuft über.
  void _tastaturAuf(bool auf) =>
      tester.view.viewInsets = FakeViewPadding(bottom: auf ? _tastatur * _dichte : 0);

  /// Nimmt der App jemand die Tastatur weg (ein Dialog, eine neue Seite), ist sie auch auf dem Handy zu. Was nur in dem
  /// Augenblick davor nicht passte, sieht kein Mensch.
  Future<void> tastaturNachsehen() async {
    if (!_mitTastatur || tester.testTextInput.isVisible) return;
    _tastaturAuf(false);
    await ruhe(still: 1);
    final voll = _alle().any((e) => e.renderObject?.toStringShort().endsWith('OVERFLOWING') ?? false);
    if (!voll) fehler.removeWhere((f) => f['art'] == 'Ueberlauf');
  }

  /// Warten wie ein Mensch: echte Zeit für Dateien, Bildzeit für Bewegungen, bis zweimal nacheinander nichts mehr
  /// läuft und das Gerät nichts mehr speichert. false, wenn es nach 60 Runden noch läuft (etwa eine Ladeanzeige).
  Future<bool> ruhe({int still = 2}) async {
    var ruhig = 0;
    for (var i = 0; i < 60; i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 2)));
      await tester.pump(const Duration(milliseconds: 100));
      ruhig = tester.binding.hasScheduledFrame || (teile.speichert?.call() ?? false) ? 0 : ruhig + 1;
      if (ruhig >= still) return true;
    }
    return false;
  }

  void _melde(Object e, StackTrace? s, {String wo = ''}) {
    fehler.add({'art': '${e.runtimeType}', 'text': _text(e), 'ort': _ort('$s') ?? wo, 'dateien': _dateien('$s')});
  }

  void _meldeFlutter(FlutterErrorDetails d) {
    // Den Ort nennt Flutter im Bericht: der Baustein, der den Fehler auslöste (…/lib/<datei>.dart:<zeile>:<spalte>),
    // dank addPubRootDirectories einer aus dem Projekt; auch die Pakete haben ein lib/.
    final ort = RegExp(r'/lib/([\w/.-]+\.dart):(\d+)')
        .allMatches(d.toString())
        .where((m) => File('lib/${m.group(1)}').existsSync())
        .firstOrNull;
    final text = _text(d.exception);
    fehler.add({
      'art': text.contains('overflowed by') ? 'Ueberlauf' : '${d.exception.runtimeType}',
      'text': text,
      'ort': _ort('${d.stack}') ?? (ort == null ? '' : 'src/${ort.group(1)}:${ort.group(2)}'),
      'dateien': {..._dateien('${d.stack}'), if (ort != null) 'src/${ort.group(1)}'}.toList(),
    });
  }

  /// Die Dateien des Projekts, durch die der Aufruf ging, die innerste zuerst.
  List<String> _dateien(String stapel) => {
    for (final m in RegExp('package:$paket/([^:)]+):').allMatches(stapel)) 'src/${m.group(1)}',
  }.toList();

  String? _ort(String stapel) {
    final m = RegExp('package:$paket/([^:)]+):(\\d+)').firstMatch(stapel);
    return m == null ? null : 'src/${m.group(1)}:${m.group(2)}';
  }

  String _text(Object e) {
    if (e is FlutterError) return e.message.split('\n').first;
    final text = '$e';
    for (final kopf in ['Exception: ', '${e.runtimeType}: ']) {
      if (text.startsWith(kopf)) return text.substring(kopf.length);
    }
    return text == '${e.runtimeType}' ? '' : text;
  }

  // --- Was zu sehen ist ----------------------------------------------------------------------------------------------

  Iterable<Element> _alle() => collectAllElementsFrom(tester.binding.rootElement!, skipOffstage: true);

  String _name(Element e) => e.widget.runtimeType.toString().split('<').first;

  Rect? _rechteck(Element e) {
    final r = e.renderObject;
    if (r is! RenderBox || !r.hasSize || !r.attached) return null;
    return MatrixUtils.transformRect(r.getTransformTo(null), Offset.zero & r.size);
  }

  Size get _flaeche => tester.view.physicalSize / tester.view.devicePixelRatio;

  static const _malt = {
    'RenderDecoratedBox', '_RenderColoredBox', 'RenderPhysicalModel', 'RenderPhysicalShape', 'RenderParagraph',
    'RenderImage',
  };

  /// Ob es das Kind gibt, ohne dass sein Rahmen es malt: DropdownMenu legt seine Einträge und seine Beschriftung ein
  /// zweites Mal an, nur um ihre Breite zu messen, und malt allein das Feld, sein erstes Kind.
  static bool _nurGemessen(RenderObject rahmen, RenderObject kind) =>
      rahmen is ContainerRenderObjectMixin &&
      '${rahmen.runtimeType}' == '_RenderDropdownMenuBody' &&
      !identical(rahmen.firstChild, kind);

  /// Ob ein Mensch den Baustein sieht: Seine Mitte liegt auf dem Bildschirm und in jedem Rahmen, der abschneidet (etwa
  /// einer Liste), er ist nicht durchsichtig, keine andere Seite und kein Dialog liegt darüber, und nichts verdeckt
  /// ihn.
  bool _sichtbar(Element e) {
    final r = _rechteck(e);
    if (r == null || r.isEmpty || !(Offset.zero & _flaeche).contains(r.center)) return false;
    if (_mitTastatur && r.center.dy > _flaeche.height - _tastatur) return false;
    final seite = _ueber(e, (a) => _name(a) == '_ModalScopeStatus');
    if (seite != null && (seite.widget as dynamic).isCurrent == false) return false;
    final ich = e.renderObject!;
    final darueber = <Object>{ich};
    var kind = ich;
    for (var o = ich.parent; o != null; o = o.parent) {
      darueber.add(o);
      if (_nurGemessen(o, kind)) return false;
      if (o is RenderOpacity && o.opacity == 0 || o is RenderAnimatedOpacity && o.opacity.value == 0) return false;
      final rahmen = o.describeApproximatePaintClip(kind);
      if (rahmen != null && !MatrixUtils.transformRect(o.getTransformTo(null), rahmen).contains(r.center)) return false;
      kind = o;
    }
    // Von vorn nach hinten: Kommt er selbst oder ein Rahmen, der ihn enthält, vor allem, was malt, verdeckt ihn nichts
    for (final x in tester.hitTestOnBinding(r.center).path) {
      final ziel = x.target;
      if (darueber.contains(ziel)) return true;
      if (ziel is! RenderObject || !_malt.contains('${ziel.runtimeType}')) continue;
      var innen = false;
      for (var o = ziel.parent; o != null && !innen; o = o.parent) {
        innen = identical(o, ich);
      }
      if (!innen) return false;
    }
    return true;
  }

  static bool _gemessen(RenderObject ich) {
    for (RenderObject kind = ich, o = ich; ; kind = o) {
      final rahmen = o.parent;
      if (rahmen == null) return false;
      o = rahmen;
      if (_nurGemessen(o, kind)) return true;
    }
  }

  static bool _nurSymbol(String t) => t.runes.every((r) => r >= 0xE000 && r <= 0xF8FF || r >= 0xF0000);

  Element? _ueber(Element e, bool Function(Element a) passt) {
    Element? raus;
    e.visitAncestorElements((a) {
      if (passt(a)) raus = a;
      return raus == null;
    });
    return raus;
  }

  /// Die Beschriftung eines Felds (Label, sonst Hinweis) und was sonst an ihm steht.
  Map<String, Object?> _feld(Element e) {
    final feld = _ueber(e, (a) => const {'TextField', 'CupertinoTextField'}.contains(_name(a)));
    final dynamic w = feld?.widget;
    dynamic deko;
    try {
      deko = w?.decoration;
    } on NoSuchMethodError {
      deko = null;
    }
    String? teil(String? Function() lies) {
      try {
        return lies();
      } catch (_) {
        return null;
      }
    }

    String? ausWidget(Object? x) => x is Text ? x.data ?? x.textSpan?.toPlainText() : null;
    final label = teil(() => deko?.labelText as String?) ?? teil(() => ausWidget(deko?.label));
    final hinweis = teil(() => deko?.hintText as String?) ?? teil(() => w?.placeholder as String?);
    final key = w?.key;
    return {
      'label': label,
      'hinweis': hinweis,
      'key': key is ValueKey ? '${key.value}' : null,
      'inhalt': (e.widget as EditableText).controller.text,
      'aktiv': teil(() => '${w?.enabled ?? true}') != 'false',
      'fehler': teil(() => deko?.errorText as String?),
    };
  }

  List<Element> _felder() => [for (final e in _alle()) if (e.widget is EditableText) e];

  /// Ob das Feld so heißt: seine Beschriftung, sein Hinweis oder #key.
  bool _heisst(Element e, String name) {
    final f = _feld(e);
    return name.startsWith('#') ? f['key'] == name.substring(1) : f['label'] == name || f['hinweis'] == name;
  }

  /// Jeder sichtbare Text in der Reihenfolge des Lesens, je Eintrag Text, Ort und Baustein; Symbole zählen nicht.
  /// alle: auch, was gerade nicht zu sehen ist, etwa in einer Zeile unter dem Rand.
  List<({String text, Rect ort, Element e})> _texte({bool alle = false}) {
    final raus = <({String text, Rect ort, Element e})>[];
    for (final e in _alle()) {
      if (e.widget is EditableText) {
        final inhalt = (e.widget as EditableText).controller.text;
        final ort = _rechteck(e);
        if (inhalt.isNotEmpty && ort != null && (alle || _sichtbar(e))) raus.add((text: inhalt, ort: ort, e: e));
        continue;
      }
      if (e.widget is! RichText) continue;
      final text = (e.widget as RichText).text.toPlainText(includeSemanticsLabels: false);
      if (text.trim().isEmpty || _nurSymbol(text)) continue;
      final ort = _rechteck(e);
      if (ort == null) continue;
      if (alle ? !_gemessen(e.renderObject!) : _sichtbar(e)) raus.add((text: text, ort: ort, e: e));
    }
    raus.sort((a, b) {
      final dy = a.ort.center.dy - b.ort.center.dy;
      return dy.abs() > 6 ? dy.sign.toInt() : (a.ort.left - b.ort.left).sign.toInt();
    });
    return raus;
  }

  List<String> texte() => [for (final t in _texte()) t.text];

  Set<String> _texteUnter(Element e) => {
    for (final x in [e, ...collectAllElementsFrom(e, skipOffstage: true)])
      if (x.widget is RichText) (x.widget as RichText).text.toPlainText(includeSemanticsLabels: false),
  };

  /// Welche Bausteine in derselben Zeile stehen wie der sichtbare Text bei: die im kleinsten gemeinsamen Rahmen.
  List<Element> _inDerZeile(List<Element> alle, String bei) =>
      _imRahmenVon(alle, [for (final t in _texte()) if (t.text == bei) t.e]);

  List<Element> _imRahmenVon(List<Element> alle, List<Element> texte) {
    int? kleinster;
    var raus = <Element>[];
    for (final t in texte) {
      final kette = <Element, int>{t: 0};
      t.visitAncestorElements((a) {
        kette[a] = kette.length;
        return true;
      });
      for (final e in alle) {
        var n = kette[e];
        if (n == null) {
          e.visitAncestorElements((a) {
            n = kette[a];
            return n == null;
          });
        }
        if (n == null || kleinster != null && n! > kleinster) continue;
        if (n != kleinster) raus = [];
        kleinster = n;
        raus.add(e);
      }
    }
    return raus;
  }

  /// Alles, was zu diesem Namen passt: #key, ein Text, ein Tooltip, eine Beschriftung für den Screenreader, ein Feld.
  List<Element> _passend(String was) {
    if (was.startsWith('#')) {
      return [for (final e in _alle()) if (e.widget.key == ValueKey<String>(was.substring(1))) e];
    }
    String? von(Object? Function() lies) {
      try {
        return lies() as String?;
      } catch (_) {
        return null;
      }
    }

    final namen = {
      for (final t in _texte(alle: true))
        if (t.text == was) t.e,
      for (final e in _alle())
        if ((_name(e) == 'Tooltip' && von(() => (e.widget as dynamic).message) == was) ||
            (e.widget is Icon && (e.widget as Icon).semanticLabel == was) ||
            (e.widget is Semantics && (e.widget as Semantics).properties.label == was))
          e,
    };
    // Trägt ein Knopf den Namen zweimal (Tooltip und Text), zählt der innere
    for (final e in [...namen]) {
      e.visitAncestorElements((a) {
        namen.remove(a);
        return true;
      });
    }
    if (namen.isNotEmpty) return [...namen];
    return [
      for (final e in _felder())
        if (_heisst(e, was)) e,
    ];
  }

  String _zuSehen() {
    final da = <String>{...texte()};
    for (final e in _alle()) {
      if (_name(e) == 'Tooltip' && _sichtbar(e)) {
        final m = (e.widget as dynamic).message;
        if (m is String) da.add(m);
      }
      if (e.widget is EditableText) {
        final f = _feld(e);
        final name = f['label'] ?? f['hinweis'];
        if (name != null) da.add('$name');
      }
    }
    final liste = da.take(40).map((t) => '„$t“').join(', ');
    return liste.isEmpty ? 'zu sehen ist kein Text' : 'zu sehen: $liste';
  }

  /// Der eine Baustein, den der Test meint. Ist er nicht zu sehen, schließt die Tastatur; dann rollt die Liste wie
  /// unter dem Finger eines Menschen. druecken: Steht derselbe Name auch in einer Überschrift, ist der gemeint, der auf
  /// das Drücken antwortet, etwa der Reiter.
  Future<Element> _ziel(String was, String? bei, int? nr, {bool druecken = false}) async {
    List<Element> da() => [
      for (final e in bei == null ? _passend(was) : _inDerZeile(_passend(was), bei))
        if (_sichtbar(e)) e,
    ];
    var liste = da();
    if (liste.isEmpty && _mitTastatur) {
      _tastaturAuf(false);
      await ruhe(still: 1);
      liste = da();
    }
    if (liste.isEmpty) {
      await _rollen(() => da().isNotEmpty);
      liste = da();
    }
    if (liste.isEmpty) {
      final wo = bei == null ? '' : ' bei „$bei“';
      throw NichtZuSehen('„$was“$wo ist nicht zu sehen; ${_zuSehen()}');
    }
    if (nr != null) {
      liste.sort((a, b) => (_rechteck(a)!.center.dy - _rechteck(b)!.center.dy).sign.toInt());
      if (nr >= liste.length) {
        throw NichtZuSehen('„$was“ gibt es nur ${liste.length}-mal, nr=$nr also nicht (die erste ist nr=0)');
      }
      return liste[nr];
    }
    if (druecken && liste.length > 1) liste = _dieAntworten(liste);
    if (liste.length > 1) {
      final wo = bei == null ? '' : ' bei „$bei“';
      throw Aufruf('„$was“ gibt es$wo ${liste.length}-mal; sag mit bei="<Text in derselben Zeile>" oder nr=0, welche');
    }
    return liste.single;
  }

  /// Der eine Baustein, der auf das Drücken antwortet, sonst alle.
  List<Element> _dieAntworten(List<Element> liste) {
    final raus = [for (final e in liste) if (_reagiert(_rechteck(e)!.center)) e];
    return raus.length == 1 ? raus : liste;
  }

  Future<void> _rollen(bool Function() fertig) async {
    final rollbar = [
      for (final e in _alle())
        if (e is StatefulElement && e.state is ScrollableState && _ueber(e, (a) => a.widget is EditableText) == null)
          e.state as ScrollableState,
    ];
    for (final s in rollbar) {
      final p = s.position;
      if (!p.hasContentDimensions || p.maxScrollExtent <= p.minScrollExtent) continue;
      final anfang = p.pixels;
      for (final richtung in [1, -1]) {
        for (var i = 0; i < 200; i++) {
          final ziel = (p.pixels + richtung * p.viewportDimension * 0.7).clamp(p.minScrollExtent, p.maxScrollExtent);
          if (ziel == p.pixels) break;
          p.jumpTo(ziel);
          await tester.pump(const Duration(milliseconds: 20));
          if (fertig()) return;
        }
      }
      p.jumpTo(anfang.clamp(p.minScrollExtent, p.maxScrollExtent));
      await tester.pump(const Duration(milliseconds: 20));
    }
  }

  Finder _genau(Element e) => find.byElementPredicate((x) => identical(x, e), description: 'dieser Baustein');

  Future<Element> _feldZiel(String? name) async {
    List<Element> da() => [
      for (final e in _felder())
        if (name == null || _heisst(e, name)) e,
    ];
    var liste = [for (final e in da()) if (_sichtbar(e)) e];
    if (liste.isEmpty) {
      _tastaturAuf(false);
      await ruhe(still: 1);
      await _rollen(() => da().any(_sichtbar));
      liste = [for (final e in da()) if (_sichtbar(e)) e];
    }
    final wer = name == null ? 'ein Feld' : 'das Feld „$name“';
    if (liste.isEmpty) throw NichtZuSehen('$wer ist nicht zu sehen; ${_zuSehen()}');
    if (liste.length > 1) throw Aufruf('$wer gibt es ${liste.length}-mal; nenn es mit seiner Beschriftung oder #key');
    return liste.single;
  }

  static const _schalter = {
    'Checkbox', 'Switch', 'Radio', 'CupertinoSwitch', 'CupertinoCheckbox', 'FilterChip', 'ChoiceChip', 'InputChip',
    'RawChip', 'SegmentedButton',
  };

  bool? _an(Element e, String was) {
    final dynamic w = e.widget;
    switch (_name(e)) {
      case 'FilterChip' || 'ChoiceChip' || 'InputChip' || 'RawChip':
        return w.selected as bool;
      case 'Radio':
        final gruppe = _ueber(e, (a) => _name(a) == 'RadioGroup');
        final dynamic g = gruppe?.widget;
        return w.value == (g == null ? w.groupValue : g.groupValue);
      case 'SegmentedButton':
        for (final dynamic s in w.segments as List) {
          final label = s.label;
          if (label is Text && label.data == was) return (w.selected as Set).contains(s.value);
        }
        return null;
    }
    return w.value as bool?;
  }

  /// Die Haken, Schalter und Knöpfe zur Wahl in der Zeile dieses Bausteins; ist er selbst einer, nur er.
  List<Element> _hakenBei(Element e) =>
      _imRahmenVon([for (final x in _alle()) if (_schalter.contains(_name(x))) x], [e]);

  Element _derHaken(Element e, String was) {
    final liste = _hakenBei(e);
    if (liste.isEmpty) throw NichtZuSehen('kein Haken, Schalter oder Knopf zur Wahl bei „$was“; ${_zuSehen()}');
    if (liste.length > 1) throw Aufruf('bei „$was“ gibt es ${liste.length} Haken; nimm einen Text aus der Zeile');
    return liste.single;
  }

  /// Ob an dieser Stelle etwas auf das Drücken antwortet: ein Knopf, eine Fläche zum Tippen, ein Link im Text.
  bool _reagiert(Offset ort) {
    final pfad = {for (final x in tester.hitTestOnBinding(ort).path) x.target};
    if (pfad.any((z) => z is TextSpan && z.recognizer != null)) return true;
    for (final e in _alle()) {
      final w = e.widget;
      if (w is! RawGestureDetector || !pfad.contains(e.renderObject)) continue;
      if (w.gestures.keys.any((k) => '$k'.contains('Tap') || '$k'.contains('Press'))) return true;
    }
    return false;
  }

  /// Drückt wie ein Finger. Reagiert dort nichts, sagt es das; auf einen gesperrten Knopf darf man drücken.
  /// Mit mal=2 zweimal so schnell hintereinander, wie ein Mensch doppelt tippt: Dazwischen zeichnet die App weiter, und
  /// das Gerät antwortet ihr; der zweite Druck geht auf dieselbe Stelle, gleich was dort inzwischen ist (Kit-BL-668).
  Future<void> _drueckeAuf(Element e, String was, [int mal = 1]) async {
    final ort = _rechteck(e)!.center;
    if (!_reagiert(ort) && aktiv(e)) {
      final r = _rechteck(e)!.inflate(24);
      final daneben = [
        for (final x in _schalter.contains(_name(e)) ? const <Element>[] : _hakenBei(e))
          if (_rechteck(x) case final q? when q.top < r.bottom && q.bottom > r.top) x,
      ];
      throw NichtZuSehen('auf „$was“ reagiert nichts, wenn man darauf drückt'
          '${daneben.length == 1 ? '; den Haken oder Schalter in dieser Zeile drückt a.schalte("$was")' : ''}');
    }
    await tester.tapAt(ort);
    for (var i = 1; i < mal; i++) {
      for (var bild = 0; bild < 6; bild++) {
        await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 1)));
        await tester.pump(const Duration(milliseconds: 20));
      }
      await tester.tapAt(ort);
    }
  }

  static const _knoepfe = {
    'ElevatedButton', 'FilledButton', 'TextButton', 'OutlinedButton', 'IconButton', 'FloatingActionButton', //
    'CupertinoButton', 'MaterialButton',
  };

  bool aktiv(Element e) {
    var wert = true;
    e.visitAncestorElements((a) {
      final dynamic w = a.widget;
      try {
        switch (_name(a)) {
          case final n when _knoepfe.contains(n):
            wert = w.onPressed != null;
            return false;
          case 'ListTile' || 'TextField' || 'CheckboxListTile' || 'SwitchListTile':
            wert = (w.enabled as bool?) ?? true;
            return false;
          case 'InkWell' || 'GestureDetector':
            if (w.onTap != null) return false;
        }
      } on NoSuchMethodError {
        return true;
      }
      return true;
    });
    return wert;
  }

  Map<String, Object?> stil(Element e) {
    TextStyle? s;
    void lies(Element x) {
      if (s == null && x.widget is RichText) {
        (x.widget as RichText).text.visitChildren((span) {
          if (span is TextSpan && (span.text ?? '').isNotEmpty) s ??= span.style;
          return s == null;
        });
        s ??= (x.widget as RichText).text.style;
      }
    }

    lies(e);
    for (final x in collectAllElementsFrom(e, skipOffstage: true)) {
      lies(x);
    }
    final farbe = s?.color;
    return {
      'durchgestrichen': s?.decoration?.contains(TextDecoration.lineThrough) ?? false,
      'unterstrichen': s?.decoration?.contains(TextDecoration.underline) ?? false,
      'fett': (s?.fontWeight?.value ?? 400) >= 600,
      'kursiv': s?.fontStyle == FontStyle.italic,
      'groesse': s?.fontSize,
      'farbe': farbe == null ? null : _farbe(farbe),
    };
  }

  static const _felderGanz = {'TextField', 'CupertinoTextField'};

  /// Welle S98 (Kit-BL-690): wo er steht und wie groß er ist, in Punkten; bei einem Knopf die ganze Fläche, auf die man
  /// tippt, bei einem Feld das ganze Feld, sonst der Text selbst.
  Map<String, Object?> lage(Element e) {
    final r = _rechteck(_ganz(e))!;
    double punkte(double x) => (x * 10).round() / 10;
    return {
      'links': punkte(r.left),
      'oben': punkte(r.top),
      'rechts': punkte(r.right),
      'unten': punkte(r.bottom),
      'breite': punkte(r.width),
      'hoehe': punkte(r.height),
    };
  }

  /// Der Knopf oder das Feld, zu dem ein Text, ein Tooltip oder ein Symbol gehört; auch eine eigene Fläche zum Tippen,
  /// auf der nur er steht, aber nicht die ganze Zeile einer Liste.
  Element _ganz(Element e) {
    bool knopf(Element a) =>
        _knoepfe.contains(_name(a)) || _schalter.contains(_name(a)) || _felderGanz.contains(_name(a));
    if (knopf(e)) return e;
    final da = _ueber(e, knopf);
    if (da != null) return da;
    if (_ueber(e, (a) => _name(a) == 'ListTile') != null) return e;
    final flaeche = _ueber(e, (a) {
      final w = a.widget;
      return w is GestureDetector && w.onTap != null || _name(a) == 'InkWell' && (w as dynamic).onTap != null;
    });
    if (flaeche == null) return e;
    final darauf = _texte(alle: true).where((t) => _ueber(t.e, (a) => identical(a, flaeche)) != null);
    return darauf.length <= 1 ? flaeche : e;
  }

  /// Der wievielte sichtbare Baustein dieses Namens er ist (nr, wie _ziel zählt); null, wenn es nur ihn gibt oder nur
  /// er auf das Drücken antwortet. bekannt: die Bausteine der Namen, die schon gesucht sind.
  int? _nrVon(Element e, String name, Map<String, List<Element>> bekannt, {bool druecken = false}) {
    final gleiche = bekannt[name] ??= [for (final x in _passend(name)) if (_sichtbar(x)) x]
      ..sort((a, b) => (_rechteck(a)!.center.dy - _rechteck(b)!.center.dy).sign.toInt());
    if (gleiche.length < 2 || druecken && _dieAntworten(gleiche).length == 1) return null;
    bool enthaelt(Element innen, Element aussen) => _ueber(innen, (a) => identical(a, aussen)) != null;
    final nr = gleiche.indexWhere((x) => identical(x, e) || enthaelt(x, e) || enthaelt(e, x));
    return nr < 0 ? null : nr;
  }

  /// Alles, was man bedienen kann, je Eintrag art, name und nr: feld, knopf (auch eine Fläche zum Tippen oder ein
  /// Menü), haken (auch ein Schalter), wischbar und ziehbar (eine Zeile) und kalender. Eine Meldung am unteren Rand
  /// zählt nur mit ihrem Knopf. Ein gesperrter Knopf nimmt keinen Druck an und hat darum auch keine Fläche dafür; er
  /// steht trotzdem da, mit aktiv false (Kit-BL-676).
  List<Map<String, Object?>> bedienbar() {
    final raus = <Map<String, Object?>>[];
    final gesehen = <Offset>{};
    final bekannt = <String, List<Element>>{};
    final texte = _texte();
    String? ersterText(Element e) => [
      for (final t in texte)
        if (identical(t.e, e) || _ueber(t.e, (a) => identical(a, e)) != null) t.text,
    ].firstOrNull;
    void dazu(String art, Element e, String? name, {bool an = true}) {
      final nr = name == null ? null : _nrVon(e, name, bekannt, druecken: art == 'knopf' && an);
      // Dieselbe Stelle noch einmal ist ein Rahmen um den Baustein; er selbst kommt nach ihm
      if (name != null) raus.removeWhere((x) => x['art'] == art && x['name'] == name && x['nr'] == nr);
      raus.add({'art': art, 'name': name, 'nr': nr, 'aktiv': an});
    }

    const haken = {'Checkbox', 'Switch', 'CupertinoSwitch', 'CupertinoCheckbox'};
    const zeilen = {'Dismissible': 'wischbar', 'ReorderableDragStartListener': 'ziehbar',
                    'ReorderableDelayedDragStartListener': 'ziehbar'};
    const feld = {'TextField', 'EditableText', 'IconButton', 'TextButton', 'FilledButton'};
    const wichtig = {'SnackBar', 'SnackBarAction', 'CalendarDatePicker', 'DropdownMenu', ...feld};
    for (final e in _alle()) {
      final name = _name(e);
      final gesperrt = _knoepfe.contains(name) && (e.widget as dynamic).onPressed == null;
      final flaeche = gesperrt || e.renderObject is RenderSemanticsGestureHandler || e.widget is RawGestureDetector;
      if (!flaeche && !haken.contains(name) && !zeilen.containsKey(name) && e.widget is! EditableText &&
          name != 'CalendarDatePicker') {
        continue;
      }
      final rahmen = <String>[]; // von innen nach außen
      e.visitAncestorElements((a) {
        if (wichtig.contains(_name(a))) rahmen.add(_name(a));
        return true;
      });
      if (rahmen.contains('SnackBar') && !rahmen.contains('SnackBarAction')) continue;
      if (rahmen.contains('CalendarDatePicker')) continue;
      if (name == 'CalendarDatePicker') {
        if (_sichtbar(e)) raus.add({'art': 'kalender'});
        continue;
      }
      if (e.widget is EditableText) {
        if (!_sichtbar(e)) continue;
        final f = _feld(e);
        final wer = f['label'] ?? f['hinweis'] ?? (f['inhalt'] == '' ? null : f['inhalt']);
        rahmen.contains('DropdownMenu') ? dazu('knopf', e, wer as String?) : raus.add({'art': 'feld', ...f});
        continue;
      }
      if (zeilen[name] case final art?) {
        final zeile = ersterText(e);
        if (zeile != null) dazu(art, e, zeile);
        continue;
      }
      if (haken.contains(name)) {
        if (!_sichtbar(e)) continue;
        final zeile = _imRahmenVon([for (final t in texte) t.e], [e]);
        final text = [for (final t in texte) if (zeile.any((z) => identical(z, t.e))) t].firstOrNull;
        gesehen.add(_rechteck(e)!.center);
        dazu('haken', text?.e ?? e, text?.text, an: (e.widget as dynamic).onChanged != null);
        raus.last['gesetzt'] = (e.widget as dynamic).value;
        continue;
      }
      // Im Feld selbst nimmt nur ein Knopf darin (suffixIcon) einen Druck an
      if (!gesperrt && const {'TextField', 'EditableText'}.contains(rahmen.where(feld.contains).firstOrNull)) continue;
      final dynamic g = e.widget;
      if (g is RawGestureDetector && !g.gestures.keys.any((k) => '$k'.contains('Tap') || '$k'.contains('Press'))) {
        continue;
      }
      final r = _rechteck(e);
      if (r == null || r.shortestSide < 8 || r.width * r.height > _flaeche.width * _flaeche.height * 0.6) continue;
      if (!_sichtbar(e) || !gesehen.add(r.center)) continue;
      final tip = gesperrt
          ? collectAllElementsFrom(e, skipOffstage: true).where((x) => _name(x) == 'Tooltip').firstOrNull
          : _ueber(e, (a) => _name(a) == 'Tooltip');
      final innen = [for (final t in _texteUnter(e)) if (!_nurSymbol(t) && t.trim().isNotEmpty) t];
      final dynamic hinweis = tip?.widget;
      final wer = innen.isNotEmpty ? innen.first : (hinweis == null ? null : hinweis.message as String?);
      dazu('knopf', e, wer, an: !gesperrt && aktiv(e));
      raus.last.addAll({'x': r.center.dx, 'y': r.center.dy});
    }
    return raus;
  }

  /// Hält eine Zeile fest, bis sie sich löst, und zieht sie auf den Platz der anderen.
  Future<void> _ziehe(Element e, Element auf, String was) async {
    if (!e.mounted || !_sichtbar(e)) {
      throw Aufruf('„$was“ und das Ziel sind nicht zugleich zu sehen; ein kleinerer Fall reicht');
    }
    final von = _rechteck(e)!.center, nach = _rechteck(auf)!.center;
    final finger = await tester.startGesture(von);
    await tester.pump(const Duration(milliseconds: 700));
    for (var i = 1; i <= 10; i++) {
      await finger.moveTo(Offset.lerp(von, nach, i / 10)!);
      await tester.pump(const Duration(milliseconds: 30));
    }
    await tester.pump(const Duration(milliseconds: 300));
    await finger.up();
  }

  // --- Was der Mensch tut --------------------------------------------------------------------------------------------

  /// Wählt im offenen Kalender einen Tag, gleich welcher Monat gerade zu sehen ist, und bestätigt im Dialog mit OK, dem
  /// letzten seiner Knöpfe (Welle S92a). Was ein Mensch dort nicht wählen kann, nennt es.
  Future<void> _waehleTag(DateTime tag) async {
    final kalender = [
      for (final e in _alle())
        if (_name(e) == 'CalendarDatePicker' && _sichtbar(e)) e,
    ].firstOrNull;
    if (kalender == null) {
      throw NichtZuSehen('kein Kalender ist offen; drück zuerst auf den Knopf, der ihn öffnet; ${_zuSehen()}');
    }
    final dynamic k = kalender.widget;
    final von = k.firstDate as DateTime, bis = k.lastDate as DateTime;
    String text(DateTime t) => [t.day, t.month, t.year].map((z) => '$z'.padLeft(2, '0')).join('.');
    if (tag.isBefore(von) || tag.isAfter(bis)) {
      throw NichtZuSehen('der Kalender geht vom ${text(von)} bis zum ${text(bis)}, der ${text(tag)} fehlt darin');
    }
    final dynamic erlaubt = k.selectableDayPredicate;
    if (erlaubt != null && erlaubt(tag) == false) throw NichtZuSehen('der ${text(tag)} ist im Kalender gesperrt');
    k.onDateChanged(tag);
    await ruhe(still: 1);
    final dialog = _ueber(kalender, (a) => _name(a) == 'DatePickerDialog');
    if (dialog == null) return;
    final knoepfe = [
      for (final e in _alle())
        if (_name(e) == 'TextButton' && identical(_ueber(e, (a) => _name(a) == 'DatePickerDialog'), dialog)) e,
    ];
    await _drueckeAuf(knoepfe.last, 'OK');
  }

  /// Was der letzte Aufruf drückte und auf welcher Seite oder in welchem Dialog, solange seither nichts anderes geschah
  /// (Kit-BL-668): Zweimal druecke("Anlegen") sollte ein schnelles Doppeltippen zeigen. Der Dialog war nach dem ersten
  /// Druck zu, wie gewollt, und der Test blieb rot, was Frank auch änderte.
  (String, Object?)? _gedrueckt;
  static const _liest = {
    'zeigt', 'texte', 'haken', 'aktiv', 'stil', 'lage', 'feld', 'gespeichert', 'kopiert', 'bild', 'bedienbar', //
  };

  Object? _seite(Element e) => (_ueber(e, (a) => _name(a) == '_ModalScopeStatus')?.widget as dynamic)?.route as Object?;

  bool _zu(Object? seite) => seite is Route && !seite.isActive;

  Future<Object?> tu(Map<String, dynamic> b) async {
    final was = b['was'] as String? ?? '';
    final bei = b['bei'] as String?;
    final nr = b['nr'] as int?;
    final davor = _gedrueckt;
    if (!_liest.contains(b['tu'])) _gedrueckt = null;
    switch (b['tu']) {
      case 'start' || 'zeige':
        final stueck = teile.stuecke[b['stueck']]!;
        final w = Werte((b['args'] as List?) ?? const [], (b['benannt'] as Map<String, dynamic>?) ?? const {});
        if (b['tu'] == 'start') {
          _beginn = () => stueck(w);
        } else {
          final Object? kind = stueck(w);
          if (kind is! Widget) throw Aufruf('${b['name']} ist kein Widget');
          _beginn = () => runApp(teile.huelle(stueck(w) as Widget));
        }
        await _neu(laedt: b['laedt'] == true);
      case 'neustart':
        teile.speicherNeuLesen?.call();
        await _neu(laedt: b['laedt'] == true);
      case 'zeichne_neu':
        // Jeder Baustein der Seiten zeichnet sich noch einmal, sein Zustand bleibt: wie nach einem Drehen des Handys
        // (Kit-BL-676). Was über dem Navigator steht, die App selbst, zeichnet auch dann nicht neu; was in ihrem build
        // entsteht, bleibt darum. Zeit vergeht dabei keine: Sonst zählte eine Meldung, die gerade von selbst geht.
        void neu(Element e, bool seite) {
          if (seite) e.markNeedsBuild();
          e.visitChildren((k) => neu(k, seite || e.widget is Navigator));
        }
        neu(tester.binding.rootElement!, false);
        await tester.pump();
        return bedienbar();
      case 'geladen':
        final gefragt = teile.ladenWeiter?.call();
        if (gefragt == null) throw Aufruf('geladen() gehört zu app(laedt=True); hier hat die App schon geladen');
        if (gefragt == 0) throw Aufruf('laedt=True bewirkt hier nichts: Die App las seit dem Start nichts vom Gerät');
      case 'rufe':
        final w = Werte((b['args'] as List?) ?? const [], (b['benannt'] as Map<String, dynamic>?) ?? const {});
        final fertig = Completer<Object?>();
        Aufruf? falsch;
        Future<void> lauf() async => fertig.complete(await (teile.stuecke[b['stueck']]!(w) as FutureOr<Object?>));
        unawaited(lauf().catchError((Object e, StackTrace s) {
          e is Aufruf ? falsch = e : _melde(e, s);
          if (!fertig.isCompleted) fertig.complete(null);
        }));
        for (var i = 0; i < 600 && !fertig.isCompleted; i++) {
          await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 1)));
          await tester.pump(const Duration(milliseconds: 50));
        }
        if (!fertig.isCompleted) throw NichtZuSehen('${b['name']} wurde nicht fertig (30 s Bildzeit)');
        if (falsch case final f?) throw f; // ein Argument der falschen Art: Das liegt am Test
        return heraus(await fertig.future);
      case 'tippe':
        final feld = await _feldZiel(b['feld'] as String?);
        if (_feld(feld)['aktiv'] == false) throw NichtZuSehen('das Feld „${b['feld']}“ ist gesperrt');
        await tester.enterText(_genau(feld), b['text'] as String);
        _tastaturAuf(true);
      case 'bestaetige':
        if (b['feld'] != null) await tester.showKeyboard(_genau(await _feldZiel(b['feld'] as String?)));
        await tester.testTextInput.receiveAction(TextInputAction.done);
        _tastaturAuf(false);
      case 'druecke':
        final Element ziel;
        try {
          ziel = await _ziel(was, bei, nr, druecken: true);
        } on NichtZuSehen {
          if (davor != null && davor.$1 == was && _zu(davor.$2)) {
            throw Aufruf('„$was“ stand in einem Dialog oder auf einer Seite, und die hat der Druck davor geschlossen; '
                'ein zweiter Druck prüft so nichts. Zweimal schnell hintereinander, wie ein Mensch doppelt tippt: '
                'a.druecke("$was", mal=2)');
          }
          rethrow;
        }
        final seite = _seite(ziel);
        await _drueckeAuf(ziel, was, b['mal'] as int? ?? 1);
        _gedrueckt = (was, seite);
      case 'schalte':
        final text = await _ziel(was, bei, nr);
        final haken = _derHaken(text, was);
        await tester.tapAt(_rechteck(_name(haken) == 'SegmentedButton' ? text : haken)!.center);
      case 'waehle_tag':
        await _waehleTag(DateTime.parse(b['tag'] as String));
      case 'druecke_ort':
        await tester.tapAt(Offset((b['x'] as num).toDouble(), (b['y'] as num).toDouble()));
      case 'halte':
        await tester.longPressAt(_rechteck(await _ziel(was, bei, nr, druecken: true))!.center);
      case 'wische':
        final weit = {
          'links': const Offset(-400, 0),
          'rechts': const Offset(400, 0),
          'hoch': const Offset(0, -500),
          'runter': const Offset(0, 500),
        }[b['richtung']];
        if (weit == null) throw Aufruf('wische: links, rechts, hoch oder runter');
        final von = was.isEmpty ? _flaeche.center(Offset.zero) : _rechteck(await _ziel(was, bei, nr))!.center;
        await tester.timedDragFrom(von, weit, const Duration(milliseconds: 250));
      case 'ziehe':
        await _ziehe(await _ziel(was, bei, nr), await _ziel(b['auf'] as String? ?? '', null, null), was);
      case 'rolle':
        await _ziel(was, bei, nr);
      case 'zurueck':
        if (_mitTastatur) {
          _tastaturAuf(false);
        } else {
          await tester.binding.handlePopRoute();
        }
      case 'warte':
        final ms = ((b['sekunden'] as num) * 1000).round();
        for (var t = 0; t < ms; t += 100) {
          await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 1)));
          await tester.pump(Duration(milliseconds: ms - t < 100 ? ms - t : 100));
        }
      case 'haken':
        return {'an': _an(_derHaken(await _ziel(was, bei, nr), was), was)};
      case 'aktiv':
        final feld = [for (final e in _felder()) if (_heisst(e, was)) e];
        return feld.isNotEmpty ? _feld(feld.first)['aktiv'] : aktiv(await _ziel(was, bei, nr));
      case 'stil':
        return stil(await _ziel(was, bei, nr));
      case 'lage':
        final e = await _ziel(was, bei, nr);
        return lage(b['haken'] == true ? _derHaken(e, was) : e);
      case 'feld':
        return _feld(await _feldZiel(b['feld'] as String?));
      case 'zeigt':
        return _passend(was).any(_sichtbar);
      case 'bedienbar':
        return bedienbar();
      case 'ablegen':
        ablegen(b['speicher'] as Map<String, dynamic>);
      case 'gespeichert':
        return heraus(await teile.speicherLesen?.call() ?? const <String, Object?>{});
      case 'kopiert':
        return kopiert;
      case 'groesse':
        groesse(b['breite'] as num, b['hoehe'] as num);
      case 'bild':
        final ansicht = tester.binding.renderViews.first;
        // ignore: invalid_use_of_protected_member
        final lage = ansicht.debugLayer! as OffsetLayer;
        await tester.runAsync(() async {
          final bild = await lage.toImage(Offset.zero & tester.view.physicalSize);
          final daten = await bild.toByteData(format: ui.ImageByteFormat.png);
          await File(b['pfad'] as String).writeAsBytes(daten!.buffer.asUint8List());
        });
      case 'ab':
        teile.ladenWeiter?.call();
        teile.speicherNeuLesen?.call();
        await _abbauen();
        return unrein;
      case 'texte' || 'ruhe':
        break;
      default:
        throw Aufruf('unbekannt: ${b['tu']}');
    }
    return null;
  }

  /// Auf dem Gerät liegt danach genau das, als hätte die App es gespeichert.
  void ablegen(Map<String, dynamic> werte) => teile.speicherSetzen?.call({
        for (final e in werte.entries)
          e.key: e.value is List ? <String>[for (final x in e.value as List) '$x'] : e.value as Object,
      });

  /// Nimmt die App vom Bildschirm. Bricht dabei ein dispose() ab, bleiben Teile von ihr übrig, und jeder spätere Test
  /// in diesem Prozess scheiterte daran.
  Future<void> _abbauen() async {
    final vorher = fehler.length;
    await tester.pumpWidget(const SizedBox());
    unrein = unrein || fehler.length > vorher;
  }

  Future<void> _neu({required bool laedt}) async {
    teile.ladenWeiter?.call();
    await _abbauen();
    _tastaturAuf(false);
    await ruhe(still: 1);
    if (laedt) teile.ladenHalten?.call();
    _beginn!();
  }
}

/// Danach wartet niemand, bis die App zur Ruhe kommt.
const _sofort = {
  'texte', 'haken', 'aktiv', 'stil', 'lage', 'feld', 'zeigt', 'bild', 'bedienbar', 'kopiert', 'zeichne_neu', //
};

/// Der Name des Pakets, aus dem die App kommt (aus flutterbruecke.py): für den Ort eines Fehlers.
final paket = Platform.environment['FLUTTERBRUECKE_PAKET'] ?? '';

Future<Map<String, Object?>> _fuehre(_Sitzung s, Map<String, dynamic> b) async {
  s.fehler.clear();
  final fertig = Completer<Map<String, Object?>>();
  // Eine Ausnahme in einem Rückruf, auf den niemand wartet, sieht nur die Zone; sie verlässt sie nicht, darum kommt die
  // Antwort über den Completer von außen
  runZonedGuarded(() async {
    final raus = <String, Object?>{};
    try {
      raus['wert'] = await s.tu(b);
    } on Aufruf catch (e) {
      raus['aufruf'] = e.meldung;
    } on NichtZuSehen catch (e) {
      raus['fehlt'] = e.meldung;
    } catch (e, stapel) {
      s._melde(e, stapel);
    }
    if (!_sofort.contains(b['tu'])) {
      try {
        raus['laeuft'] = !await s.ruhe();
        await s.tastaturNachsehen();
      } catch (e, stapel) {
        s._melde(e, stapel);
      }
    }
    if (!fertig.isCompleted) fertig.complete(raus);
  }, (e, stapel) => s._melde(e, stapel));
  final antwort = await fertig.future;
  try {
    antwort['texte'] = s.texte();
  } catch (e) {
    antwort['texte'] = <String>[];
  }
  antwort['aufrufe'] = {..._aufrufe};
  if (s.fehler.isNotEmpty) antwort['fehler'] = [...s.fehler];
  return antwort;
}

Future<void> _sitzung(WidgetTester tester, Teile teile, _Leitung leitung) async {
  final s = _Sitzung(tester, teile);
  final vorher = FlutterError.onError;
  addTearDown(tester.view.reset);
  while (true) {
    final b = await tester.runAsync(leitung.naechster);
    if (b == null) exit(0);
    if (b['tu'] == 'ende') break;
    if (b['tu'] == 'geraet') {
      teile.ladenWeiter?.call();
      _aufrufe.clear();
      s.kopiert = null;
      s.groesse(b['breite'] as num, b['hoehe'] as num);
      final speicher = b['speicher'] as Map<String, dynamic>?;
      if (speicher != null) s.ablegen(speicher);
      teile.langsam?.call(b['langsam'] == true);
      await tester.runAsync(() => leitung.sage({'wert': null, 'texte': <String>[]}));
      continue;
    }
    FlutterError.onError = s._meldeFlutter;
    Map<String, Object?> antwort;
    try {
      antwort = await _fuehre(s, b);
    } finally {
      FlutterError.onError = vorher;
    }
    await tester.runAsync(() => leitung.sage(antwort));
  }
  FlutterError.onError = (_) {};
  await tester.pumpWidget(const SizedBox());
  await tester.pump(const Duration(seconds: 1));
  FlutterError.onError = vorher;
  tester.takeException();
  await tester.runAsync(() => leitung.sage({'wert': null}));
}

void treiber(Teile teile) {
  final leitung = _Leitung();
  _grundtypen();
  teile.typen();
  setUpAll(_schriften);
  // Material kommt aus einem Paket: Ohne das gilt es als Code der App, und ein Fehler nennt eine Zeile darin
  WidgetInspectorService.instance.addPubRootDirectories(['${Directory('lib').absolute.uri}']);
  for (var i = 0; i < 20000; i++) {
    testWidgets('$i', (tester) => _sitzung(tester, teile, leitung), timeout: Timeout.none, semanticsEnabled: false);
  }
}
