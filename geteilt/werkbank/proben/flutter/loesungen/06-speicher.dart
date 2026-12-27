import 'dart:convert';
import 'dart:io';

/// Die Datei ließ sich nicht lesen oder schreiben; die Meldung ist für den Menschen.
class SpeicherFehler implements Exception {
  SpeicherFehler(this.meldung);

  final String meldung;

  @override
  String toString() => meldung;
}

/// Eine Liste von Objekten als JSON in einer Datei.
class Speicher {
  Speicher(this.datei);

  final File datei;

  /// Die Einträge; ohne Datei keine. SpeicherFehler, wenn die Datei nicht lesbar ist.
  Future<List<Map<String, dynamic>>> laden() async {
    try {
      if (!await datei.exists()) return [];
      final roh = jsonDecode(await datei.readAsString());
      if (roh is List && roh.every((e) => e is Map<String, dynamic>)) return roh.cast<Map<String, dynamic>>().toList();
    } on FormatException {
      // kein JSON oder kein UTF-8: unten
    } on FileSystemException {
      // nicht lesbar: unten
    }
    throw SpeicherFehler('Die Datei ${datei.path} lässt sich nicht lesen.');
  }

  /// Schreibt erst daneben und benennt dann um: Der alte Stand bleibt, bis der neue ganz da ist.
  Future<void> speichern(List<Map<String, dynamic>> eintraege) async {
    try {
      await datei.parent.create(recursive: true);
      final neu = File('${datei.path}.neu');
      await neu.writeAsString(jsonEncode(eintraege), flush: true);
      await neu.rename(datei.path);
    } on FileSystemException {
      throw SpeicherFehler('Die Datei ${datei.path} lässt sich nicht schreiben.');
    }
  }
}
