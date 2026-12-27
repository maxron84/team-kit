/// Wie oft eine Aufgabe wiederkommt.
enum Takt { taeglich, woechentlich, monatlich }

/// Der nächste Termin nach termin, zur selben Uhrzeit; gibt es den Tag im nächsten Monat nicht, sein letzter.
DateTime naechsterTermin(DateTime termin, Takt takt) => switch (takt) {
      Takt.taeglich => _spaeter(termin, 1),
      Takt.woechentlich => _spaeter(termin, 7),
      Takt.monatlich => _naechsterMonat(termin),
    };

// Über den Kalender statt mit Duration: Ein Tag hat bei der Zeitumstellung 23 oder 25 Stunden.
DateTime _spaeter(DateTime t, int tage) => DateTime(t.year, t.month, t.day + tage, t.hour, t.minute);

DateTime _naechsterMonat(DateTime t) {
  final letzter = DateTime(t.year, t.month + 2, 0).day;
  return DateTime(t.year, t.month + 1, t.day > letzter ? letzter : t.day, t.hour, t.minute);
}
