/// Eine Dauer in Minuten als Text: 95 wird „1 h 35 min“.
String dauerText(int minuten) {
  if (minuten < 0) {
    throw ArgumentError.value(minuten, 'minuten', 'darf nicht negativ sein');
  }
  final stunden = minuten ~/ 60;
  final rest = minuten % 60;
  if (stunden == 0) return '$rest min';
  return rest == 0 ? '$stunden h' : '$stunden h $rest min';
}

final _minuten = RegExp(r'^(\d+)\s*(?:min)?$');
final _stunden = RegExp(r'^(\d+)\s*h(?:\s*(\d+)\s*min)?$');
final _uhr = RegExp(r'^(\d+):(\d{2})$');

/// Die Minuten aus „95“, „95 min“, „1 h“, „1 h 35 min“ oder „1:35“; sonst FormatException.
int dauerAusText(String text) {
  final roh = text.trim().toLowerCase();
  final nurMinuten = _minuten.firstMatch(roh);
  if (nurMinuten != null) return int.parse(nurMinuten[1]!);
  final beides = _stunden.firstMatch(roh) ?? _uhr.firstMatch(roh);
  if (beides != null) {
    final rest = int.parse(beides[2] ?? '0');
    if (rest < 60) return int.parse(beides[1]!) * 60 + rest;
  }
  throw FormatException('Keine Dauer: $text');
}

/// Ein Anteil in Prozent mit einer Stelle: 1 von 3 wird „33,3 %“.
String anteilText(int teil, int ganzes) {
  final prozent = ganzes == 0 ? 0.0 : teil * 100 / ganzes;
  return '${prozent.toStringAsFixed(1).replaceAll('.', ',')} %';
}
