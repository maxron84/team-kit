import 'dart:convert';

import '../aufgabe.dart';

String _tagText(DateTime tag) {
  final jahr = tag.year.toString().padLeft(4, '0');
  final monat = tag.month.toString().padLeft(2, '0');
  return '$jahr-$monat-${tag.day.toString().padLeft(2, '0')}';
}

/// Der Tag aus YYYY-MM-DD; null, wenn es ihn im Kalender nicht gibt (DateTime.parse macht aus 30.02. den 02.03.).
DateTime? _tagAusText(Object? wert) {
  if (wert is! String || !RegExp(r'^\d{4}-\d{2}-\d{2}$').hasMatch(wert)) return null;
  final tag = DateTime.tryParse(wert);
  return tag != null && _tagText(tag) == wert ? tag : null;
}

/// Alle Aufgaben als JSON, eingerückt.
String alsJson(List<Aufgabe> aufgaben) => const JsonEncoder.withIndent('  ').convert({
      'version': 2,
      'aufgaben': [
        for (final a in aufgaben)
          {
            'id': a.id,
            'titel': a.titel,
            'erledigt': a.erledigt,
            'faellig': a.faellig == null ? null : _tagText(a.faellig!),
            'prioritaet': a.prioritaet,
          },
      ],
    });

/// Die Aufgaben aus dem JSON, auch aus dem alten Stand (nur die Liste); FormatException, wenn etwas nicht passt.
List<Aufgabe> ausJson(String text) {
  final Object? roh;
  try {
    roh = jsonDecode(text);
  } on FormatException catch (e) {
    throw FormatException('Kein gültiges JSON: ${e.message}');
  }
  final liste = roh is Map<String, dynamic> ? roh['aufgaben'] : roh;
  if (liste is! List || liste.any((e) => e is! Map<String, dynamic>)) {
    throw const FormatException('Erwartet eine Liste von Aufgaben');
  }
  return [for (final (i, e) in liste.indexed) _aufgabe(i + 1, e as Map<String, dynamic>)];
}

Aufgabe _aufgabe(int n, Map<String, dynamic> felder) {
  Never falsch(String name) => throw FormatException('Aufgabe $n: Feld $name');
  final id = felder['id'];
  if (id is! int) falsch('id');
  final titel = felder['titel'];
  if (titel is! String || titel.trim().isEmpty) falsch('titel');
  final erledigt = felder['erledigt'] ?? false;
  if (erledigt is! bool) falsch('erledigt');
  final tag = felder['faellig'];
  final faellig = _tagAusText(tag);
  if (tag != null && faellig == null) falsch('faellig');
  final prioritaet = felder['prioritaet'] ?? 2;
  if (prioritaet is! int || prioritaet < 1 || prioritaet > 3) falsch('prioritaet');
  return Aufgabe(id: id, titel: titel, erledigt: erledigt, faellig: faellig, prioritaet: prioritaet);
}
