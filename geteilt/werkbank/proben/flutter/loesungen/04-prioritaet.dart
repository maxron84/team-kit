/// Wie dringend eine Aufgabe ist.
enum Prioritaet {
  niedrig('Niedrig', 1),
  normal('Normal', 2),
  hoch('Hoch', 3);

  const Prioritaet(this.text, this.stufe);

  final String text;
  final int stufe;

  /// Der Wert zu seinem Text; FormatException, wenn es keinen gibt.
  static Prioritaet ausText(String text) {
    final gesucht = text.trim().toLowerCase();
    for (final p in values) {
      if (p.text.toLowerCase() == gesucht) return p;
    }
    throw FormatException('Keine Priorität: $text');
  }

  Prioritaet get naechste => values[(index + 1) % values.length];
}

/// Der Tag ohne Uhrzeit, in UTC: Dort hat jeder Tag 24 Stunden.
DateTime _tag(DateTime zeit) => DateTime.utc(zeit.year, zeit.month, zeit.day);

/// Wann etwas fällig ist, in Tagen gezählt: „heute“, „in 5 Tagen“, „seit 2 Tagen fällig“.
String terminText(DateTime? faellig, DateTime heute) {
  if (faellig == null) return 'ohne Termin';
  return switch (_tag(faellig).difference(_tag(heute)).inDays) {
    0 => 'heute',
    1 => 'morgen',
    -1 => 'gestern fällig',
    final tage when tage > 0 => 'in $tage Tagen',
    final tage => 'seit ${-tage} Tagen fällig',
  };
}
