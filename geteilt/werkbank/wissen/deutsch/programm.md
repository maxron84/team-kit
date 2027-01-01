# Texte im Programm

## Regel

- Was im Auftrag wörtlich steht, bleibt Zeichen für Zeichen. Diese Karte gilt für alles, was du selbst dazu schreibst.
- Die Anrede ist die aus dem Auftrag und den Texten, die schon da sind: du oder Sie, nie beides. Steht dort keine, geht
  es ohne: „Der Titel fehlt.“ statt „Du hast keinen Titel eingegeben.“
- Ein Knopf sagt, was er tut: „Speichern“, „Eintrag löschen“, „Neue Liste anlegen“. Ohne Punkt, ein bis drei Wörter.
- Ein Feld heißt wie die Sache: „Titel“, „Fällig am“, „Betrag in Euro“. Wie die Eingabe aussieht, steht darunter: „zum
  Beispiel 31.12.2026“.
- Eine Fehlermeldung sagt, was nicht stimmt, und wenn das nicht reicht, wie es richtig geht: „Der Titel fehlt.“, „Das
  Datum gibt es nicht. Richtig ist zum Beispiel 31.12.2026.“ Sie ist ein ganzer Satz mit Punkt, ohne Ausrufezeichen und
  ohne Vorwurf.
- Was nur der Code kennt, steht nie darin: `null`, `undefined`, `NaN`, JSON, der Name einer Funktion, eine Meldung auf
  Englisch.
- Hat etwas geklappt, reichen ein, zwei Wörter: „Gespeichert.“, „3 Einträge gelöscht.“
- Ist eine Liste leer, steht das da: „Noch keine Einträge.“
- Einzahl und Mehrzahl stimmen: „1 Eintrag“, „2 Einträge“, „0 Einträge“. Der Code wählt das Wort nach der Zahl.
- Eine Rückfrage nennt, was geschieht, und ob es sich rückgängig machen lässt. Ihre Knöpfe heißen wie die Tat,
  „Löschen“ und „Abbrechen“, nicht „Ja“ und „Nein“.
- Wartet der Mensch, steht da, worauf: „Lädt …“, mit Leerzeichen und dem einen Zeichen „…“.
- Zahlen stehen deutsch da: „1.234,50 €“, „27 %“, „31.12.2026“, „14:30 Uhr“.
- Dieselbe Sache heißt überall gleich: im Knopf, in der Überschrift, in der Meldung.
- Zusammengesetzte Wörter stehen in einem Wort: „Suchfeld“, „Geburtsdatum“, „Startseite“.

## Beispiel

```text
Überschrift:    Ausleihliste
Feld:           Titel
Hinweis dazu:   höchstens 60 Zeichen
Knopf:          Eintrag hinzufügen
Fehler:         Der Titel fehlt.
Fehler:         Der Betrag ist keine Zahl. Richtig ist zum Beispiel 12,50.
Fehler:         Die Liste ließ sich nicht speichern, der Datenträger ist voll.
Erfolg:         Gespeichert.
Leere Liste:    Noch keine Einträge.
Anzahl:         1 Eintrag / 2 Einträge
Rückfrage:      „Bohrmaschine“ löschen? Das lässt sich nicht rückgängig machen.
Knöpfe dazu:    Löschen / Abbrechen
Warten:         Lädt …
```

## Nicht so

- „Ungültige Eingabe!“, „Fehler: Wert nicht valide“, „Ein Fehler ist aufgetreten.“: Niemand weiß, was er tun soll.
- „Erfolgreich gespeichert!“, „Super, der Eintrag wurde erfolgreich angelegt!“: „Gespeichert.“ sagt dasselbe.
- „OK“, „Submit“, „Absenden“ für einen Knopf, der einen Eintrag hinzufügt.
- „1 Einträge gefunden“, „Eintrag(e)“: Der Code kennt die Zahl.
- „Bitte geben Sie Ihren Titel ein“ in einem Programm, das sonst du sagt oder niemanden anredet.
- „Such Feld“, „Löschen Button“, „Lädt...“.
