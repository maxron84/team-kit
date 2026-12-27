import 'package:material_ui/material_ui.dart';

void main() => runApp(const AufgabenApp());

class _Aufgabe {
  _Aufgabe(this.titel);

  final String titel;
  bool erledigt = false;
}

class AufgabenApp extends StatelessWidget {
  const AufgabenApp({super.key});

  @override
  Widget build(BuildContext context) => const MaterialApp(title: 'Aufgaben', home: AufgabenSeite());
}

class AufgabenSeite extends StatefulWidget {
  const AufgabenSeite({super.key});

  @override
  State<AufgabenSeite> createState() => _AufgabenSeiteState();
}

class _AufgabenSeiteState extends State<AufgabenSeite> {
  final _titel = TextEditingController();
  final _aufgaben = <_Aufgabe>[];

  @override
  void dispose() {
    _titel.dispose();
    super.dispose();
  }

  void _anlegen() {
    final titel = _titel.text.trim();
    if (titel.isEmpty) return;
    setState(() => _aufgaben.add(_Aufgabe(titel)));
    _titel.clear();
  }

  Future<void> _loeschen(_Aufgabe aufgabe) async {
    final ja = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Aufgabe löschen?'),
        content: Text(aufgabe.titel),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Abbrechen')),
          TextButton(onPressed: () => Navigator.pop(context, true), child: const Text('Löschen')),
        ],
      ),
    );
    if (ja == true && mounted) setState(() => _aufgaben.remove(aufgabe));
  }

  String get _kopfzeile {
    if (_aufgaben.isEmpty) return 'Noch keine Aufgaben';
    final erledigt = _aufgaben.where((a) => a.erledigt).length;
    return '${_aufgaben.length - erledigt} offen, $erledigt erledigt';
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Aufgaben')),
        body: Column(
          children: [
            Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _titel,
                    decoration: const InputDecoration(labelText: 'Neue Aufgabe'),
                    onSubmitted: (_) => _anlegen(),
                  ),
                ),
                FilledButton(onPressed: _anlegen, child: const Text('Hinzufügen')),
              ],
            ),
            Text(_kopfzeile),
            Expanded(
              child: ListView.builder(
                itemCount: _aufgaben.length,
                itemBuilder: (context, i) {
                  final aufgabe = _aufgaben[i];
                  return ListTile(
                    leading: Checkbox(
                      value: aufgabe.erledigt,
                      onChanged: (an) => setState(() => aufgabe.erledigt = an ?? false),
                    ),
                    title: Text(aufgabe.titel),
                    trailing: IconButton(
                      tooltip: 'Löschen',
                      icon: const Icon(Icons.delete),
                      onPressed: () => _loeschen(aufgabe),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      );
}
