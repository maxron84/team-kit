import 'package:material_ui/material_ui.dart';

import 'aufgabe.dart';

String _datum(DateTime tag) =>
    '${tag.day.toString().padLeft(2, '0')}.${tag.month.toString().padLeft(2, '0')}.${tag.year}';

/// Die Aufgaben als Liste mit Haken; ein Tipp meldet die Aufgabe, ändern tut sie der Aufrufer.
class AufgabenListe extends StatelessWidget {
  const AufgabenListe({super.key, required this.aufgaben, required this.beimAbhaken});

  final List<Aufgabe> aufgaben;
  final void Function(Aufgabe aufgabe) beimAbhaken;

  @override
  Widget build(BuildContext context) {
    if (aufgaben.isEmpty) {
      return const Center(child: Text('Noch keine Aufgaben.'));
    }
    return ListView.builder(
      itemCount: aufgaben.length,
      itemBuilder: (context, i) {
        final aufgabe = aufgaben[i];
        final faellig = aufgabe.faellig;
        return CheckboxListTile(
          value: aufgabe.erledigt,
          title: Text(aufgabe.titel,
              style: aufgabe.erledigt ? const TextStyle(decoration: TextDecoration.lineThrough) : null),
          subtitle: faellig == null ? null : Text('fällig am ${_datum(faellig)}'),
          onChanged: (_) => beimAbhaken(aufgabe),
        );
      },
    );
  }
}
