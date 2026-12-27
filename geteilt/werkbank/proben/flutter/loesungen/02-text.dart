/// Der Text mit höchstens laenge Zeichen; gekürzt endet er mit „…“.
String kuerze(String text, int laenge) {
  if (laenge < 1) {
    throw ArgumentError.value(laenge, 'laenge', 'muss mindestens 1 sein');
  }
  final zeichen = text.runes.toList();
  if (zeichen.length <= laenge) return text;
  return '${String.fromCharCodes(zeichen.take(laenge - 1)).trimRight()}…';
}

String _schluessel(String text) => text
    .toLowerCase()
    .replaceAll('ä', 'a')
    .replaceAll('ö', 'o')
    .replaceAll('ü', 'u')
    .replaceAll('ß', 'ss');

/// Eine neue Liste, deutsch sortiert; gleiche Texte bleiben in ihrer Folge (List.sort sichert das nicht zu).
List<String> sortiert(List<String> texte) {
  final mitPlatz = [for (final (platz, text) in texte.indexed) (_schluessel(text), platz, text)];
  mitPlatz.sort((a, b) {
    final folge = a.$1.compareTo(b.$1);
    return folge != 0 ? folge : a.$2.compareTo(b.$2);
  });
  return [for (final (_, _, text) in mitPlatz) text];
}

/// Der erste Buchstabe groß, der Rest unverändert.
String mitGrossemAnfang(String text) => text.isEmpty ? text : text[0].toUpperCase() + text.substring(1);
