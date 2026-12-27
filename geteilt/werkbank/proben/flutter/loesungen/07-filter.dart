import '../aufgabe.dart';

/// Welche Aufgaben die Liste zeigt.
enum Filter { alle, offen, erledigt, heute }

DateTime _tag(DateTime zeit) => DateTime(zeit.year, zeit.month, zeit.day);

int _nachTermin(DateTime? a, DateTime? b) => switch ((a, b)) {
      (null, null) => 0,
      (null, _) => 1,
      (_, null) => -1,
      (final DateTime x, final DateTime y) => _tag(x).compareTo(_tag(y)),
    };

int _vergleich(Aufgabe a, Aufgabe b) {
  if (a.erledigt != b.erledigt) return a.erledigt ? 1 : -1;
  final termin = _nachTermin(a.faellig, b.faellig);
  if (termin != 0) return termin;
  final prioritaet = b.prioritaet.compareTo(a.prioritaet);
  if (prioritaet != 0) return prioritaet;
  return a.titel.toLowerCase().compareTo(b.titel.toLowerCase());
}

/// Die Aufgaben, die filter und suche lassen, in der Folge für den Bildschirm; eine neue Liste.
List<Aufgabe> sichtbar(List<Aufgabe> aufgaben,
    {required DateTime heute, Filter filter = Filter.alle, String suche = ''}) {
  final gesucht = suche.trim().toLowerCase();
  bool passt(Aufgabe a) => switch (filter) {
        Filter.alle => true,
        Filter.offen => !a.erledigt,
        Filter.erledigt => a.erledigt,
        Filter.heute => !a.erledigt && a.faellig != null && !_tag(a.faellig!).isAfter(_tag(heute)),
      };
  return [
    for (final a in aufgaben)
      if (passt(a) && a.titel.toLowerCase().contains(gesucht)) a,
  ]..sort(_vergleich);
}

/// Wie viele offen und erledigt sind.
String kopfzeile(List<Aufgabe> aufgaben) {
  if (aufgaben.isEmpty) return 'Noch keine Aufgaben';
  final erledigt = aufgaben.where((a) => a.erledigt).length;
  return '${aufgaben.length - erledigt} offen, $erledigt erledigt';
}
