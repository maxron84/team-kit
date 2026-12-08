# Die CLI loescht Sitzungsprotokolle nach 30 Tagen - ein spaeter Closeout misst die Aushaertung nicht mehr nach, und kein Werkzeug sagt es

<!--
  Meldung an das T.E.A.M.-Kit. Ausfüllen, dann:

      .\kit-melden.cmd pruefen  2026-12-08-die-cli-loescht-sitzungsprotokolle-nach-30-tagen-ein-spaeter.md
      .\kit-melden.cmd ablegen  2026-12-08-die-cli-loescht-sitzungsprotokolle-nach-30-tagen-ein-spaeter.md   # liegt das Kit daneben
      .\kit-melden.cmd senden   2026-12-08-die-cli-loescht-sitzungsprotokolle-nach-30-tagen-ein-spaeter.md   # sonst: Pull Request

  REDAKTIONSREGEL: Diese Datei landet in einem ÖFFENTLICHEN Repo. Sie soll
  einen Fehler am KIT beschreiben, nicht dein Projekt. Keine absoluten Pfade,
  keine Benutzer- oder Rechnernamen, kein Produktivcode. Wenn du dein Projekt
  erwähnen musst, beschreibe seine LAGE (Plattform, Bahn, Greenfield oder
  Bestand, ungefähre Größe) — das Kit führt seine Feldbelege aus genau diesem
  Grund unter `Feld A`…`Feld D` statt unter Namen. `pruefen` sucht die
  häufigsten Ausrutscher, aber es liest nicht mit.
-->

- **Art**: Fehler am Kit
- **Kit-Version**: 2.13.1
- **Bahn**: pwsh
- **Plattform**: win32
- **Feldkürzel**: Feld B
- **Lage des Projekts**: Bestand, Windows, pwsh-Bahn, Architekt im Abo, rund vierzig Kaskaden.
  Gefunden im Closeout einer Kaskade, der 43 Tage nach ihrer Aushärtung kam.

## Was passiert ist

Die Aushärtung einer Kaskade buchte sich an ihrem Ende selbst, wie das Briefing es verlangt
(`--architekt-abschluss … --transkript … --bis …`). Ledger-Commit und Schlussnachricht lagen
hinter `--bis`; die Ledger-Notiz wies diesen Nachlauf ausdrücklich dem Closeout zu, der ihn
„mit `sitzungen-pruefen` finden und mit `--von` nachbuchen" sollte.

Der Closeout kam 43 Tage später. `sitzungen-pruefen` nannte die Aushärtung **gar nicht** — weder
als gebucht noch als nach der Buchung weitergelaufen — und schloss mit *„Keine Luecke"*, sobald
die übrigen Sitzungen gebucht waren. Der Grund: Die Transkript-Ablage der Agenten-CLI reichte nur
noch 25 Tage zurück. Alles Ältere war weg — die Aushärtung, die Vorbereitungssitzung davor und
sämtliche Rollen-Transkripte des Laufs. In der Ablage von `protokolle.py` lagen Kopien nur bis zum
**vorigen** Closeout, weil `ablegen` laut Briefing erst „zum Schluss" des Closeouts läuft.

Die Kopfzeile von `sitzungen-pruefen` behauptet dabei ein Fenster, das es nicht gibt:

    Sitzungen zu ., ab 2026-08-21 00:00: 10 — 2 Rollen-Lauf/Laeufe ausgenommen (Kit-BL-279).

Das älteste vorhandene Transkript stammte vom 2026-11-13.

Eine außerplanmäßige Sitzung aus dem Fenster dazwischen überlebte nur zufällig: Ihre Datei war
beim Fortsetzen einer späteren Sitzung erneut berührt worden, ihr Änderungsdatum lag damit
innerhalb der Frist. Sie war ungebucht und hätte sonst niemand mehr gefunden.

Der Mechanismus ist die Aufräumfrist der CLI selbst (in Claude Code die Einstellung
`cleanupPeriodDays`, Vorgabe 30 Tage). Belegt ist hier der Befund, nicht die Einstellung: Jedes
Transkript mit einem Änderungsdatum vor der 30-Tage-Grenze fehlte, jedes jüngere war da, und die
Kopien der älteren lagen unverändert in `.team-protokolle/`.

## Wo es steckt

- `geteilt/tools/kosten.py`, `sitzungen-pruefen`: prüft nur Transkripte, die **noch da** sind.
  Eine Ledgerzeile, deren Quelle (`"transkript": …` im achten Feld) auf eine Datei zeigt, die es
  nicht mehr gibt, bleibt stumm — auch wenn ihre Notiz einen Nachlauf ankündigt. Der genannte
  Fensterbeginn ist der erste Ledgertag, nicht das älteste vorhandene Transkript.
- `geteilt/tools/protokolle.py`, `ablegen`: rettet die Transkripte, läuft laut
  `geteilt/prompts/rolle-architekt.md` aber nur am Ende des Closeouts. Zwischen zwei Closeouts
  liegen jede Aushärtung, jede außerplanmäßige Sitzung und der Lauf selbst.
- `geteilt/prompts/rolle-architekt.md`: *„Nachlauf … im Closeout … mit `--von` nachbuchen"* setzt
  voraus, dass das Transkript den Closeout erlebt. Das steht nirgends.

## Warum das jede Installation trifft

Die Frist ist eine Voreinstellung der Agenten-CLI, nicht dieses Projekts. Jeder Closeout, der mehr
als 30 Tage nach der Aushärtung kommt — eine liegen gebliebene Handabnahme, Urlaub, ein Lauf, der
auf eine Entscheidung wartet —, verliert den Nachlauf der Aushärtung und jede ungebuchte Sitzung
davor, still. Das Ledger bleibt in sich stimmig, `--ledger-pruefen` schweigt (für interaktive
Sitzungen gibt es keinen Rohlog), und `sitzungen-pruefen` meldet *„Keine Luecke"*. Dieselbe
Bauform wie `Kit-BL-193`/`Kit-BL-279`, nur dass hier das Werkzeug die Lücke gar nicht mehr sehen
kann.

## Was ich schon versucht habe

Nichts mehr zu retten: Der Nachlauf der Aushärtung (wenige Antworten) ist nicht mehr messbar und
im Abschluss-Protokoll als Lücke benannt. Die Rollenkosten des Laufs sind unberührt, sie kommen
aus den JSON-Logs.

Vorschlag für das Kit:

1. **`sitzungen-pruefen` hält die Quellen des Ledgers gegen die Ablage:** Eine Quelle mit
   Transkript, dessen Datei fehlt, wird gemeldet (*„nicht mehr vorhanden — ein angekündigter
   Nachlauf ist nicht messbar"*). Liegt das älteste vorhandene Transkript **nach** der letzten
   Architektenbuchung, sagt die Kopfzeile das, statt einen Fensterbeginn zu nennen, den es nicht
   gibt.
2. **`protokolle.py ablegen` am Ende jeder Aushärtung**, nicht nur im Closeout — im Briefing als
   Teil der Selbstbuchung, damit der Beleg da ist, bevor der Lauf beginnt.
3. **Installer und `TEAM.md` nennen die Frist** und empfehlen, sie über die längste erwartete
   Spanne zwischen Aushärtung und Closeout zu setzen.

Testfall: ein Ledger mit einer Architektenzeile, deren Quelle ein nicht vorhandenes Transkript
nennt → `sitzungen-pruefen` meldet sie und endet nicht mit *„Keine Luecke"*.
