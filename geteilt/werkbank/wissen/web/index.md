# Was der Browser schon kann (Auszug aus MDN)

Der Browser ist hier Framework und Engine: kein Paket, kein Bundler, keine fremde Adresse. Diese Karten zeigen, was er
selbst mitbringt, in eigenen Worten nach MDN (developer.mozilla.org), der Referenz für das Web; jede nennt die Seiten
dort und seit wann alle Browser es können. Die Karten zu `js` und `php` sagen, wie das Projekt programmiert; sie gehen
vor. Nachschlagen heißt: erst diese Tabelle, dann die eine Karte, die passt —
`python3 team/werkbank/werkbank.py wissen web <thema>`, das Thema als Name der Datei ohne `.md`. `plan` gibt einer Stufe
höchstens eine davon mit. Was die Seite schon anders löst und was geht, bleibt, wie es ist.

Steht etwas nicht hier, liest du es auf MDN selbst nach: `python3 team/werkbank/werkbank.py suche MDN <Wörter>`, dann
`python3 team/werkbank/werkbank.py doku <Adresse> <Wort>`. Oben auf jeder Seite steht, wo es geht: „Weitgehend
verfügbar“ nimmst du, „Neu verfügbar“ erst, wenn der Monat dort ein Jahr her ist, „Eingeschränkt verfügbar“ nicht.

| Thema | Stichworte | Datei |
|---|---|---|
| Aufklappen, Dialog und Menü | Dialog, Rückfrage, aufklappen, zuklappen, ausklappen, Klappe, Menü, Popover, FAQ, Fenster über der Seite, Fenster öffnen, Fenster schließen, Popup, Pop-up, Akkordeon, Dropdown, Hamburger, showModal | `aufklappen.md` |
| Formulare prüfen | Formular, Kontaktformular, Anmeldeformular, Eingabefeld, Textfeld, Auswahlfeld, Auswahlliste, Pflichtfeld, Pflichtangabe, Eingabe prüfen, Eingaben prüfen, FormData, Datumsfeld, Absenden, input | `formular.md` |
| Anordnung auf jedem Bildschirm | Karten, Kacheln, Spalten, zweispaltig, dreispaltig, nebeneinander, Anordnung, Raster, Layout, Mobile First, Mobile-First, Handy und PC | `raster.md` |
| Hell, dunkel und Farben | Design, dunkel, dunkler Modus, Dark Mode, Dark-Mode, Darkmode, Nachtmodus, Farbschema, Farbwelt, Farben, Kontrast, color-scheme | `design.md` |
| Bewegung und Übergänge | Bewegung, Übergang, Übergänge, Animation, animiert, einblenden, ausblenden, blendet, sanft, Hover, transition | `bewegung.md` |
| Mehrere Ansichten in einer Seite | Ansichten, Ansicht wechseln, Unterseite, Navigation, Adresszeile, hashchange, Suche, Filter, Reiter, Zurück-Taste, Lesezeichen | `ansichten.md` |
| Wiederkehrende Bausteine | Vorlage, template, Baustein, Kartenliste, wiederkehrend | `bausteine.md` |
| Daten holen mit fetch | fetch, JSON-Datei, nachladen, aus dem Netz, API, Ladeanzeige | `holen.md` |
| Dateien öffnen, speichern, kopieren | herunterladen, hochladen, Download, Upload, CSV, Zwischenablage, Link kopieren, Text kopieren, als Datei, aus einer Datei, Datei einlesen, Datei öffnen, Sicherungsdatei | `dateien.md` |
| Bilder und Zeichnungen | Bilder, Foto, SVG, Symbol, Icon, Logo, Diagramm, Balkendiagramm, Kreisdiagramm, Tortendiagramm, Galerie, Zeichnung | `bilder.md` |
| Spielschleife | Spielschleife, requestAnimationFrame, Echtzeit, Geschwindigkeit, Schwerkraft, Ball, Hindernis, Bildrate | `spielschleife.md` |
| Zeichnen auf einer Fläche (canvas) | canvas, Zeichenfläche, malen, Pinsel, Kollision | `zeichenflaeche.md` |
| Steuern mit Tasten, Finger und Gamepad | Pfeiltasten, Tasten, Steuerung, Ziehen und Ablegen, wischen, Gamepad, Leertaste | `steuerung.md` |
| Ton | Ton, Töne, Sound, Musik, Geräusch, Klang, stumm, Lautstärke | `ton.md` |
| Aufbau, Tastatur und Vorlesen | barrierefrei, Tastatur, Fokus, vorlesen, Gliederung, Überschriften, Abschnitt, Fußzeile | `bedienbar.md` |
