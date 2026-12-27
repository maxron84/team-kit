import 'dart:async';

/// Schreibt einen Stand nach dem anderen, nie zwei zugleich; kommen beim Warten neue, zählt nur der letzte.
class Schreiber {
  Schreiber(this.schreibe);

  final Future<void> Function(String stand) schreibe;

  bool _laeuft = false;
  String? _wartend;
  Completer<void>? _wartende;

  bool get beschaeftigt => _laeuft || _wartende != null;

  /// Endet, sobald stand oder ein neuerer geschrieben ist, oder mit dem Fehler dieses Schreibens.
  Future<void> speichere(String stand) {
    if (_laeuft) {
      _wartend = stand;
      return (_wartende ??= Completer<void>()).future;
    }
    final fertig = Completer<void>();
    unawaited(_schreiben(stand, fertig));
    return fertig.future;
  }

  Future<void> _schreiben(String stand, Completer<void> fertig) async {
    _laeuft = true;
    try {
      await schreibe(stand);
      _laeuft = false;
      fertig.complete();
    } catch (fehler, spur) {
      _laeuft = false;
      fertig.completeError(fehler, spur);
    }
    final naechste = _wartende;
    if (naechste != null) {
      final naechster = _wartend!;
      _wartende = null;
      _wartend = null;
      unawaited(_schreiben(naechster, naechste));
    }
  }
}
