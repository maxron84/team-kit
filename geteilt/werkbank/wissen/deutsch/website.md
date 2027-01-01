# Texte auf einer Website

## Regel

- Was im Auftrag wörtlich steht, bleibt Zeichen für Zeichen. Namen, Adressen, Kunden, Zitate, Preise und Zahlen kommen
  nur vom Menschen. Fehlt etwas, bleibt es weg; im Gespräch fragst du danach. Nie erfinden, nie „Lorem ipsum“.
- Die Anrede gilt für alle Seiten: du oder Sie, wie im Auftrag, „Sie, Ihr, Ihnen“ groß. Steht dort keine, geht es ohne:
  „Termine nach Absprache“.
- Der erste Absatz sagt in zwei Sätzen, wer hier was für wen tut, ohne Werbung und ohne Begrüßung.
- Eine Überschrift nennt, was darunter steht, in der Schreibweise eines Satzes und ohne Punkt: „Leistungen und Preise“.
- Ein Menüpunkt ist ein Wort und heißt wie die Überschrift, zu der er führt: „Start“, „Leistungen“, „Projekte“,
  „Kontakt“, „Impressum“, „Datenschutz“.
- Ein Verweis nennt sein Ziel: „Alle Preise“, „E-Mail schreiben“.
- Ein Absatz hat höchstens vier kurze Sätze; gibt es wenig zu sagen, reicht einer. Was man aufzählen kann, ist eine
  Liste, jeder Punkt gleich gebaut.
- `<html lang="de">` auf jeder Seite: Danach trennt der Browser die Wörter, und ein Vorleseprogramm spricht sie deutsch.
  Im Stil `hyphens: auto;` für Überschriften und Absätze, sonst ragt „Steuerungstechnik“ auf dem Handy hinaus.
- `<title>` der Startseite sagt, wer hier was ist: „Fahrradwerkstatt in Musterstadt“. Auf jeder anderen Seite steht
  vorn, welche es ist: „Preise – Fahrradwerkstatt“. `alt` sagt, was zu sehen ist, ohne „Bild von“. Auch `aria-label`
  ist Deutsch.
- Eine Anschrift steht in `<address>`, jede Zeile mit `<br>`. Zwischen Zahl und Einheit und in „z. B.“ steht `&nbsp;`,
  außer der Auftrag nennt den Text wörtlich.

## Beispiel

```html
<!doctype html>
<html lang="de">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fahrradwerkstatt in Musterstadt</title>
  <link rel="stylesheet" href="stil/style.css">
</head>
<body>
  <nav aria-label="Hauptmenü">
    <a href="#leistungen">Leistungen</a>
    <a href="#kontakt">Kontakt</a>
  </nav>
  <main>
    <h1>Fahrräder reparieren und warten</h1>
    <p>Die Werkstatt repariert Fahrräder jeder Marke, auch mit Motor. Kleine Schäden sind am selben Tag behoben.</p>
    <h2 id="leistungen">Leistungen</h2>
    <ul>
      <li>Bremsen einstellen</li>
      <li>Reifen wechseln</li>
    </ul>
    <p><a href="preise.html">Alle Preise</a></p>
    <h2 id="kontakt">Kontakt</h2>
    <address>Fahrradwerkstatt<br>Musterweg 1<br>12345 Musterstadt</address>
  </main>
</body>
</html>
```

## Nicht so

- „Willkommen auf unserer Website!“, „Ihr zuverlässiger Partner für innovative Lösungen“: Der Platz gehört der Sache.
- „Klicken Sie hier“, „Erfahren Sie mehr“, „Weiterlesen“: Wohin führt das?
- „Home“, „About“, „Services“, „Get in touch“ auf einer deutschen Seite.
- „Unsere Leistungen Im Überblick“: Nur das erste Wort und Substantive sind groß.
- „Über 500 zufriedene Kunden“, wenn es niemand gesagt hat.
