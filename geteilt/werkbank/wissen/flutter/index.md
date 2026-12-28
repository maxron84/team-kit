# Wissen Flutter

So programmiert dieses Projekt in Flutter: eine App für das Handy in Dart, die Widgets aus dem Paket `material_ui`,
gespeichert wird auf dem Gerät. Der Code liegt in `src/` in Ordnern nach Aufgabe (`logik/` ohne Flutter, `daten/` mit
dem Speicher, `oberflaeche/` mit den Widgets), der Start ist `main.dart`; die Tests bleiben pytest und bedienen die App
über die Brücke zu Flutter (`tests/flutterbruecke.py`), ohne Handy. Je Karte eine Zeile: Thema, Stichworte, Datei.
Nachschlagen heißt: erst diese Tabelle, dann die eine Karte, die passt —
`python3 team/werkbank/werkbank.py wissen flutter <thema>`, das Thema als Name der Datei ohne `.md`. `plan` gibt dem
Modell je Stufe bis zu drei Karten, deren Stichworte in der Stufe und im Auftrag stehen, zuerst die mit Stichworten im
Titel der Stufe; `neu:` trifft den Schnitt einer Stufe. Die Beispiele der Karten gehören zusammen zu einer App für
Ausleihen aus der Bücherei: `main.dart`, `logik/ausleihen.dart`, `logik/datum.dart`, `logik/eingabe.dart`,
`logik/sortierung.dart`, `logik/weitergeben.dart`, `daten/speicher.dart`, die Seiten `oberflaeche/ausleihen_seite.dart`
und `oberflaeche/neue_ausleihe_seite.dart`, ihre Bausteine `oberflaeche/ausleihen_liste.dart`,
`oberflaeche/fragen.dart` und `oberflaeche/weitergeben.dart` und die Tests.

| Thema | Stichworte | Datei |
|---|---|---|
| Gerüst: Ordner, Dateien und Start | main.dart, Gerüst, Ordner, runApp, MaterialApp, Start, Farbschema, Sprache, Paket, pubspec.yaml, material_ui | `geruest.md` |
| Eine Seite mit Zustand | Seite, Zustand, StatefulWidget, setState, initState, dispose, Filter | `zustand.md` |
| Reiter: mehrere Listen oder Ansichten | Reiter, Tabs, Tab-Leiste, TabBar, TabController, mehrere Listen, neue Liste, benannte, umschalten, Bereich, NavigationBar | `reiter.md` |
| Eingaben: Felder, Auswahl, Datum | Feld, Eingabefeld, Textfeld, TextField, Eingabe, eingeben, Formular, Beschriftung, Auswahl, wählen, wählt, Kalender, showDatePicker, Tastatur, Schalter, tippt | `eingaben.md` |
| Dialoge, Meldungen und Seitenwechsel | Dialog, showDialog, AlertDialog, Rückfrage, fragt, nachfragen, umbenennen, Bestätigung, bestätigen, löschen, SnackBar, Meldung, Navigator, öffnet, Rückgängig, wischen, Dismissible | `dialoge.md` |
| Oberfläche: Bausteine und Anordnung | src/oberflaeche, Oberfläche, Widget, Baustein, StatelessWidget, ListView, ListTile, Checkbox, Symbol, Farbe, färbt, durchgestrichen, Balken, Anordnung, Überlauf | `oberflaeche.md` |
| Speichern auf dem Gerät | src/daten, Speicher, gespeichert, SharedPreferences, shared_preferences, JSON, toJson, fromJson, jsonDecode | `speicher.md` |
| Weitergeben: kopieren und einfügen | Zwischenablage, Clipboard, kopieren, kopiert, einfügen, eingefügt, weitergeben, übertragen, teilen, exportieren, importieren, Export, Import | `weitergeben.md` |
| Logik: Klassen und Listen in reinem Dart | src/logik, Logik, Regel, Klasse, class, enum, copyWith, Modell, sortieren, sortiert, filtern, gefiltert, zählt, Anzahl, Summe | `logik.md` |
| Fehler und Meldungen | Fehler, Regel, Ausnahme, wirft, throw, catch, ArgumentError, FormatException, RangeError, StateError, ungültig, prüft, prüfen, Prüfung | `fehler.md` |
| Fallen | Falle, Datum, Tag, Tage, fällig, überfällig, Frist, Termin, DateTime, Sommerzeit, const, null, Kopie, Prozent, Anteil | `fallen.md` |
| Code-Stil | Code-Stil, Kommentar, Bezeichner, Umlaut, Konvention, lesbar, Alphabet, alphabetisch, Sortierung | `stil.md` |
| Tests mit pytest | pytest, Abnahmetest, rufe, zeige, merker, flutterbruecke, DartFehler, Brücke | `tests.md` |
