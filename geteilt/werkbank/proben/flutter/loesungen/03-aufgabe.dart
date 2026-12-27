/// Eine Aufgabe; sie ändert sich nie, copyWith liefert eine neue.
class Aufgabe {
  const Aufgabe({required this.id, required this.titel, this.erledigt = false, this.faellig});

  /// Eine offene Aufgabe ohne Termin; ArgumentError, wenn der Titel leer ist.
  factory Aufgabe.neu(int id, String titel) {
    final sauber = titel.trim();
    if (sauber.isEmpty) throw ArgumentError('Der Titel fehlt');
    return Aufgabe(id: id, titel: sauber);
  }

  final int id;
  final String titel;
  final bool erledigt;
  final DateTime? faellig;

  /// Eine neue Aufgabe mit den Änderungen; ohneFaellig nimmt den Termin weg.
  Aufgabe copyWith({String? titel, bool? erledigt, DateTime? faellig, bool ohneFaellig = false}) => Aufgabe(
        id: id,
        titel: titel ?? this.titel,
        erledigt: erledigt ?? this.erledigt,
        faellig: ohneFaellig ? null : faellig ?? this.faellig,
      );

  @override
  bool operator ==(Object other) =>
      other is Aufgabe &&
      other.id == id &&
      other.titel == titel &&
      other.erledigt == erledigt &&
      other.faellig == faellig;

  @override
  int get hashCode => Object.hash(id, titel, erledigt, faellig);

  @override
  String toString() => 'Aufgabe $id: $titel${erledigt ? ' (erledigt)' : ''}';
}
