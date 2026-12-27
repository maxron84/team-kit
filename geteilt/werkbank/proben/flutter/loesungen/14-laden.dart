import 'package:material_ui/material_ui.dart';

import 'speicher.dart';

/// Die Notizen aus dem Speicher, mit Anzeige beim Laden und einem Satz, wenn etwas schiefgeht.
class NotizenSeite extends StatefulWidget {
  const NotizenSeite({super.key, required this.speicher});

  final Speicher speicher;

  @override
  State<NotizenSeite> createState() => _NotizenSeiteState();
}

class _NotizenSeiteState extends State<NotizenSeite> {
  final _text = TextEditingController();
  List<String>? _notizen;
  bool _fehler = false;

  @override
  void initState() {
    super.initState();
    _laden();
  }

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _laden() async {
    List<String>? notizen;
    try {
      notizen = [...await widget.speicher.laden()];
    } catch (_) {
      notizen = null;
    }
    if (!mounted) return;
    setState(() {
      _notizen = notizen;
      _fehler = notizen == null;
    });
  }

  void _nochmal() {
    setState(() => _fehler = false);
    _laden();
  }

  Future<void> _anlegen(List<String> notizen) async {
    final text = _text.text.trim();
    if (text.isEmpty) return;
    setState(() => notizen.add(text));
    _text.clear();
    try {
      await widget.speicher.speichern([...notizen]);
    } catch (_) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Nicht gespeichert.')));
    }
  }

  Widget _inhalt() {
    if (_fehler) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Text('Die Notizen ließen sich nicht laden.'),
            TextButton(onPressed: _nochmal, child: const Text('Erneut versuchen')),
          ],
        ),
      );
    }
    final notizen = _notizen;
    if (notizen == null) return const Center(child: CircularProgressIndicator());
    return Column(
      children: [
        TextField(controller: _text, decoration: const InputDecoration(labelText: 'Neue Notiz')),
        FilledButton(onPressed: () => _anlegen(notizen), child: const Text('Hinzufügen')),
        Expanded(
          child: ListView.builder(
              itemCount: notizen.length, itemBuilder: (context, i) => ListTile(title: Text(notizen[i]))),
        ),
      ],
    );
  }

  @override
  Widget build(BuildContext context) =>
      Scaffold(appBar: AppBar(title: const Text('Notizen')), body: _inhalt());
}
