// Teil der Brücke von pytest zu Flutter (vom T.E.A.M.-Kit, Kit-BL-396, Welle S92). Nicht von Hand ändern: Ein Update
// des Kits legt sie neu ab. Sie ruft Funktionen einer Datei in reinem Dart auf (ohne Flutter), mit dart:mirrors: Aus
// JSON wird, was der Parameter verlangt, und zurück. flutterbruecke.py startet sie, je Test einmal.
//
// Aufruf: dart --packages=<package_config.json> flutterbruecke_rufe.dart <package:…>; je Zeile ein JSON
// {"ruf": Name, "args": […], "benannt": {…}}, je Antwort eine Zeile. Der Name ist eine Funktion oberster Ebene, eine
// Konstante oder Klasse.methode; bei einer Methode des Objekts ist das erste Argument das Objekt. Mit "neu" statt "ruf"
// bleibt das Ergebnis hier liegen (objekt): Die Antwort nennt seine Nummer, seine Felder und seine Methoden. Danach
// geht {"an": Nummer, …} an dieses Objekt: "ruf" eine Methode oder ein Feld, "setze" ein Feld auf "args"[0], "alles"
// alle Felder.
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:mirrors';

String n(Symbol s) => MirrorSystem.getName(s);

/// Der Aufruf passt nicht zur Funktion (Name, Zahl oder Art der Argumente): Das liegt am Test, nicht am Code.
class Aufruf implements Exception {
  final String meldung;
  Aufruf(this.meldung);
}

MethodMirror? _konstruktor(ClassMirror typ, String name) {
  for (final d in typ.declarations.values) {
    if (d is MethodMirror && d.isConstructor && n(d.constructorName) == name) return d;
  }
  return null;
}

/// Aus JSON wird, was der Parameter verlangt: `List<String>` statt `List<dynamic>`, 3 → 3.0, Text → DateTime oder
/// Enum, Map → Klasse (über fromJson, sonst über die Namen der Parameter des Konstruktors).
Object? hinein(Object? wert, TypeMirror typ, String wo) {
  if (wert is Map && wert.length == 1 && wert.containsKey(r'$zahl')) {
    wert = {'NaN': double.nan, 'INF': double.infinity, '-INF': double.negativeInfinity}[wert[r'$zahl']];
  }
  if (wert == null || typ is! ClassMirror) return wert;
  if (typ.reflectedType == double && wert is int) return wert.toDouble();
  if (typ.reflectedType == DateTime && wert is String) return DateTime.parse(wert);
  if (typ.reflectedType == Duration && wert is num) return Duration(microseconds: (wert * 1000000).round());
  if (typ.isEnum && wert is String) {
    final werte = typ.getField(#values).reflectee as List;
    for (final e in werte) {
      if ((e as Enum).name == wert) return e;
    }
    throw Aufruf('$wo: ${n(typ.simpleName)} kennt $wert nicht, nur ${werte.map((e) => (e as Enum).name).join(', ')}');
  }
  final art = n(typ.simpleName);
  if (wert is List && const {'List', 'Iterable', 'Set'}.contains(art)) {
    final innen = [for (final (i, w) in wert.indexed) hinein(w, typ.typeArguments.first, '$wo[$i]')];
    final ziel = art == 'Iterable'
        ? reflectType(List, [typ.typeArguments.first.reflectedType]) as ClassMirror
        : typ;
    return ziel.newInstance(#from, [innen]).reflectee;
  }
  if (wert is Map && art == 'Map') {
    final [k, v] = typ.typeArguments;
    final innen = {
      for (final e in wert.entries)
        hinein(k.reflectedType == int ? int.parse(e.key as String) : e.key, k, wo): hinein(e.value, v, '$wo[${e.key}]'),
    };
    return typ.newInstance(#from, [innen]).reflectee;
  }
  if (wert is Map) {
    final json = _konstruktor(typ, 'fromJson');
    if (json != null) {
      return typ.newInstance(#fromJson, [hinein(wert, json.parameters.first.type, wo)]).reflectee;
    }
    final fabrik = typ.declarations[#fromJson];
    if (fabrik is MethodMirror && fabrik.isStatic) {
      return typ.invoke(#fromJson, [hinein(wert, fabrik.parameters.first.type, wo)]).reflectee;
    }
    final bau = _konstruktor(typ, '');
    if (bau == null) throw Aufruf('$wo: $art lässt sich aus einem dict nicht bauen (kein fromJson, kein Konstruktor)');
    final werte = wert.cast<String, Object?>();
    final namen = {for (final p in bau.parameters) n(p.simpleName)};
    for (final k in werte.keys) {
      if (!namen.contains(k)) throw Aufruf('$wo: der Konstruktor von $art hat kein $k');
    }
    final stellen = <Object?>[];
    for (final p in bau.parameters.where((p) => !p.isNamed)) {
      final name = n(p.simpleName);
      if (!werte.containsKey(name)) {
        if (p.isOptional) break;
        throw Aufruf('$wo: für $art fehlt $name');
      }
      stellen.add(hinein(werte[name], p.type, '$wo.$name'));
    }
    return typ.newInstance(const Symbol(''), stellen, {
      for (final p in bau.parameters.where((p) => p.isNamed && werte.containsKey(n(p.simpleName))))
        p.simpleName: hinein(werte[n(p.simpleName)], p.type, '$wo.${n(p.simpleName)}'),
    }).reflectee;
  }
  return wert;
}

/// Zurück nach JSON: eine Klasse über toJson, sonst als Map ihrer öffentlichen Felder; ein Record als sein Text.
Object? heraus(Object? wert, [int tiefe = 0]) {
  if (tiefe > 40) return '…';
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
    case Iterable():
      return [for (final w in wert) heraus(w, tiefe + 1)];
    case Map():
      return {for (final e in wert.entries) '${heraus(e.key, tiefe + 1)}': heraus(e.value, tiefe + 1)};
    case Record():
      return '$wert';
    case Function():
      return '<funktion>';
  }
  final spiegel = reflect(wert);
  if (spiegel.type.instanceMembers.containsKey(#toJson)) {
    return heraus(spiegel.invoke(#toJson, const []).reflectee, tiefe + 1);
  }
  return {
    for (ClassMirror? k = spiegel.type; k != null && k.reflectedType != Object; k = k.superclass)
      for (final v in k.declarations.values.whereType<VariableMirror>())
        if (!v.isPrivate && !v.isStatic) n(v.simpleName): heraus(spiegel.getField(v.simpleName).reflectee, tiefe + 1),
  };
}

List<Object?> _stellen(List<Object?> args, MethodMirror m, String name) {
  final stellen = m.parameters.where((p) => !p.isNamed).toList();
  final noetig = stellen.where((p) => !p.isOptional).length;
  if (args.length < noetig || args.length > stellen.length) {
    final mitNamen = [for (final p in m.parameters.where((p) => p.isNamed)) n(p.simpleName)];
    throw Aufruf('$name nimmt ${noetig == stellen.length ? noetig : '$noetig bis ${stellen.length}'} Argumente, der '
        'Test gibt ${args.length}${mitNamen.isEmpty ? '' : '; mit Namen gehen ${mitNamen.join(', ')}'}');
  }
  return [for (final (i, a) in args.indexed) hinein(a, stellen[i].type, n(stellen[i].simpleName))];
}

Map<Symbol, Object?> _benannt(Map<String, Object?> werte, MethodMirror m, String name) {
  final da = {for (final p in m.parameters.where((p) => p.isNamed)) n(p.simpleName): p};
  for (final k in werte.keys) {
    if (!da.containsKey(k)) throw Aufruf('$name hat keinen benannten Parameter $k');
  }
  return {for (final e in werte.entries) da[e.key]!.simpleName: hinein(e.value, da[e.key]!.type, e.key)};
}

Object? _rufen(LibraryMirror datei, String name, List<Object?> args, Map<String, Object?> benannt) {
  final teile = name.split('.');
  DeclarationMirror? d = datei.declarations[Symbol(teile.first)];
  if (d == null || d.isPrivate || teile.length > 2) {
    final namen = [for (final x in datei.declarations.values) if (!x.isPrivate) n(x.simpleName)]..sort();
    throw Aufruf('$name gibt es in der Datei nicht; sie hat ${namen.join(', ')}');
  }
  if (d is VariableMirror && teile.length == 1) return datei.getField(d.simpleName).reflectee;
  if (d is MethodMirror && teile.length == 1) {
    if (d.isGetter) return datei.getField(d.simpleName).reflectee;
    return datei.invoke(d.simpleName, _stellen(args, d, name), _benannt(benannt, d, name)).reflectee;
  }
  if (d is! ClassMirror) throw Aufruf('$name lässt sich nicht aufrufen');
  if (teile.length == 1) {
    final bau = _konstruktor(d, '');
    if (bau == null) throw Aufruf('$name hat keinen Konstruktor ohne Namen');
    return d.newInstance(const Symbol(''), _stellen(args, bau, name), _benannt(benannt, bau, name)).reflectee;
  }
  final bau = _konstruktor(d, teile[1]);
  if (bau != null) {
    return d.newInstance(Symbol(teile[1]), _stellen(args, bau, name), _benannt(benannt, bau, name)).reflectee;
  }
  final m = d.declarations[Symbol(teile[1])] ?? d.instanceMembers[Symbol(teile[1])];
  if (m is VariableMirror && m.isStatic) return d.getField(m.simpleName).reflectee;
  if (m is MethodMirror && m.isStatic) {
    if (m.isGetter) return d.getField(m.simpleName).reflectee;
    return d.invoke(m.simpleName, _stellen(args, m, name), _benannt(benannt, m, name)).reflectee;
  }
  if (m == null || args.isEmpty) throw Aufruf('$name gibt es nicht, oder das Objekt fehlt als erstes Argument');
  final objekt = reflect(hinein(args.first, d, teile.first));
  if (m is VariableMirror || (m is MethodMirror && m.isGetter)) return objekt.getField(Symbol(teile[1])).reflectee;
  final methode = m as MethodMirror;
  final wert = objekt
      .invoke(methode.simpleName, _stellen(args.sublist(1), methode, name), _benannt(benannt, methode, name))
      .reflectee;
  // Ohne Ergebnis sähe der Test nie, was die Methode am Objekt ändert
  Never stumm(_) => throw Aufruf('$name gibt nichts zurück, und was es am Objekt ändert, sieht der Test so nicht. '
      'Halte das Objekt fest: o = objekt(<datei>, "${teile.first}", …), dann o.${teile[1]}(…) und o.<feld>');
  if (_leer(methode.returnType)) return wert is Future ? wert.then(stumm) : stumm(wert);
  return wert;
}

/// void, oder ein Future davon.
bool _leer(TypeMirror typ) =>
    n(typ.simpleName) == 'void' ||
    n(typ.simpleName) == 'Future' && typ.typeArguments.isNotEmpty && n(typ.typeArguments.first.simpleName) == 'void';

/// Was die Aufrufe von objekt festhalten, in ihrer Folge.
final _objekte = <InstanceMirror>[];

/// Nummer, Klasse, öffentliche Felder (auch mit get) und Methoden eines Objekts, das ab jetzt hier liegt.
Map<String, Object?> _behalte(Object? wert, String name) {
  final spiegel = reflect(wert), datei = spiegel.type.owner;
  if (wert == null || wert is Enum || wert is Function || datei is! LibraryMirror || datei.uri.scheme == 'dart') {
    throw Aufruf('$name liefert kein Objekt einer Klasse des Codes; nimm rufe');
  }
  final eigen = <String>[], methoden = <String>[];
  for (final m in spiegel.type.instanceMembers.values) {
    final woher = m.owner;
    if (m.isPrivate || m.isSetter || m.isOperator || woher is ClassMirror && woher.reflectedType == Object) continue;
    (m.isGetter ? eigen : methoden).add(n(m.simpleName));
  }
  _objekte.add(spiegel);
  return {'nr': _objekte.length - 1, 'klasse': n(spiegel.type.simpleName), 'felder': eigen, 'methoden': methoden};
}

/// Eine Methode oder ein Feld eines Objekts, das hier liegt.
Object? _anObjekt(InstanceMirror objekt, Map<String, dynamic> b) {
  if (b['alles'] == true) return objekt.reflectee;
  final args = (b['args'] as List).cast<Object?>();
  if (b['setze'] case final String feld) {
    final m = objekt.type.instanceMembers[Symbol('$feld=')];
    if (m == null) throw Aufruf('$feld lässt sich nicht setzen');
    objekt.setField(Symbol(feld), hinein(args.single, m.parameters.first.type, feld));
    return null;
  }
  final name = b['ruf'] as String;
  final m = objekt.type.instanceMembers[Symbol(name)]!;
  if (m.isGetter) return objekt.getField(m.simpleName).reflectee;
  return objekt
      .invoke(m.simpleName, _stellen(args, m, name), _benannt(b['benannt'] as Map<String, dynamic>, m, name))
      .reflectee;
}

/// Die erste Stelle des Codes im Projekt aus dem Stapel: Datei relativ zu lib/ und Zeile.
String _ort(StackTrace s, String paket) {
  final m = RegExp('package:$paket/([^:)]+):(\\d+)').firstMatch('$s');
  return m == null ? '' : 'src/${m.group(1)}:${m.group(2)}';
}

Future<void> main(List<String> args) async {
  final paket = args.first.substring('package:'.length).split('/').first;
  final LibraryMirror datei;
  try {
    datei = await currentMirrorSystem().isolate.loadUri(Uri.parse(args.first));
  } catch (e) {
    stdout.writeln(jsonEncode({'laedt': false, 'text': '$e'}));
    exit(3);
  }
  stdout.writeln(jsonEncode({'laedt': true}));
  await for (final zeile in stdin.transform(utf8.decoder).transform(const LineSplitter())) {
    final b = jsonDecode(zeile) as Map<String, dynamic>;
    final gesagt = <String>[];
    final fertig = Completer<Map<String, Object?>>();
    void melde(Object e, StackTrace s) {
      if (fertig.isCompleted) return;
      if (e is Aufruf) {
        fertig.complete({'aufruf': e.meldung});
      } else {
        final text = e is TypeError || e is Error && '$e'.contains('Instance of') ? '$e' : _text(e);
        fertig.complete({'fehler': '${e.runtimeType}'.replaceFirst('_TypeError', 'TypeError'), 'text': text,
          'ort': _ort(s, paket)});
      }
    }

    // Ein Fehler, auf den niemand wartet (ein Future ohne await), kommt über die Zone; er zählt wie einer der Funktion
    runZonedGuarded(() async {
      try {
        final neu = b['neu'] as String?;
        final wert = await ((b['an'] is int
            ? _anObjekt(_objekte[b['an'] as int], b)
            : _rufen(datei, neu ?? b['ruf'] as String, (b['args'] as List).cast<Object?>(),
                (b['benannt'] as Map<String, dynamic>))) as FutureOr<Object?>);
        await Future<void>.delayed(Duration.zero);
        if (!fertig.isCompleted) fertig.complete({'wert': neu == null ? heraus(wert) : _behalte(wert, neu)});
      } catch (e, s) {
        melde(e, s);
      }
    }, melde, zoneSpecification: ZoneSpecification(print: (_, _, _, text) => gesagt.add(text)));
    final antwort = await fertig.future;
    try {
      stdout.writeln(jsonEncode({...antwort, if (gesagt.isNotEmpty) 'gesagt': gesagt}));
    } catch (e) {
      stdout.writeln(jsonEncode({'aufruf': 'das Ergebnis geht nicht über die Brücke: $e'}));
    }
  }
}

/// Der Text einer Ausnahme ohne den Namen ihrer Klasse davor, den die Brücke schon nennt.
String _text(Object e) {
  final text = '$e';
  for (final kopf in ['Exception: ', '${e.runtimeType}: ']) {
    if (text.startsWith(kopf)) return text.substring(kopf.length);
  }
  return text == '${e.runtimeType}' ? '' : text;
}
