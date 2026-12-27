import 'package:material_ui/material_ui.dart';

/// Ein Feld mit Knopf für eine neue Aufgabe; meldet nur einen Titel, der nicht leer ist.
class NeueAufgabe extends StatefulWidget {
  const NeueAufgabe({super.key, required this.beimAnlegen});

  final void Function(String titel) beimAnlegen;

  @override
  State<NeueAufgabe> createState() => _NeueAufgabeState();
}

class _NeueAufgabeState extends State<NeueAufgabe> {
  final _titel = TextEditingController();
  final _fokus = FocusNode();
  String? _fehler;

  @override
  void dispose() {
    _titel.dispose();
    _fokus.dispose();
    super.dispose();
  }

  void _anlegen() {
    final titel = _titel.text.trim();
    setState(() => _fehler = titel.isEmpty ? 'Bitte gib einen Titel ein.' : null);
    if (titel.isNotEmpty) {
      widget.beimAnlegen(titel);
      _titel.clear();
    }
    _fokus.requestFocus();
  }

  @override
  Widget build(BuildContext context) => Row(
        children: [
          Expanded(
            child: TextField(
              controller: _titel,
              focusNode: _fokus,
              decoration: InputDecoration(labelText: 'Neue Aufgabe', errorText: _fehler),
              onChanged: (_) {
                if (_fehler != null) setState(() => _fehler = null);
              },
              onSubmitted: (_) => _anlegen(),
            ),
          ),
          FilledButton(onPressed: _anlegen, child: const Text('Hinzufügen')),
        ],
      );
}
