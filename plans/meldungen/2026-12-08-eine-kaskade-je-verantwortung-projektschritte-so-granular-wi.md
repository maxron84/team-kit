# Eine Kaskade je Verantwortung: Projektschritte so granular wie moeglich planen

<!--
  Meldung an das T.E.A.M.-Kit. Ausfüllen, dann:

      ./kit-melden.sh pruefen  2026-12-08-eine-kaskade-je-verantwortung-projektschritte-so-granular-wi.md
      ./kit-melden.sh ablegen  2026-12-08-eine-kaskade-je-verantwortung-projektschritte-so-granular-wi.md   # liegt das Kit daneben
      ./kit-melden.sh senden   2026-12-08-eine-kaskade-je-verantwortung-projektschritte-so-granular-wi.md   # sonst: Pull Request

  REDAKTIONSREGEL: Diese Datei landet in einem ÖFFENTLICHEN Repo. Sie soll
  einen Fehler am KIT beschreiben, nicht dein Projekt. Keine absoluten Pfade,
  keine Benutzer- oder Rechnernamen, kein Produktivcode. Wenn du dein Projekt
  erwähnen musst, beschreibe seine LAGE (Plattform, Bahn, Greenfield oder
  Bestand, ungefähre Größe) — das Kit führt seine Feldbelege aus genau diesem
  Grund unter Kürzeln (`Feld A` …) statt unter Namen. `pruefen` sucht die
  häufigsten Ausrutscher, aber es liest nicht mit.
-->

- **Art**: Idee / Verbesserung
- **Kit-Version**: 2.13.1
- **Bahn**: bash
- **Plattform**: linux
- **Feldkuerzel**: nicht eingetragen — TEAM_FELD_KUERZEL in team.config.* ist leer, der Maintainer vergibt es.
- **Lage des Projekts**: Greenfield, Linux, bash-Bahn, Produkt reines Bash unter src/, Tests mit pytest.

## Was passiert ist

Der Stakeholder wollte drei Funktionen (Systemstand, Beratung, Setup) in einer Kaskade. Beim Schreiben des Auftrags zeigte sich, dass die drei Verantwortlichkeiten unterschiedliche Schnittstellen, unterschiedliche Abhängigkeiten und unterschiedliche Teststrategien brauchen — der Auftrag wuchs, bevor ein Wort Produktivcode geschrieben war. Der Stakeholder korrigierte darauf: Die erste Kaskade trägt nur den Systemstand, Beratung und Setup werden je eigene Kaskaden. Sein Wortspruch: „Das lokale Teamkit muss lernen, Projektschritte möglichst granular zu gestalten. SRP Prinzip.“

## Wo es steckt

Keine Datei, sondern die Planungspraxis: Die Rolle des Architekten (Briefing im Kit) und die Kaskaden-Planungsregeln in `CLAUDE.md.vorlage` kennen eine Cap auf die Stufenzahl, aber keine Regel, wie viele Verantwortlichkeiten eine Kaskade trägt. Ein Auftrag, der drei Funktionen verspricht, kommt durch jede heutige Prüfung — zu groß bemerkt das erst der Mensch.

## Warum das jede Installation trifft

Jedes Projekt, das über das Kit plant, trifft auf denselben Fall: Der Stakeholder benennt ein Ziel mit mehreren Funktionen, der Architekt plant es als eine Kaskade, und der Auftrag trägt drei Schnittstellen in einem. Je größer die Kaskade, desto teurer wird jeder Abbruch und desto ungenauer jede Abnahme. Der Fall ist unabhängig vom Stack und von der Plattform.

## Was ich schon versucht habe

Im Projekt lokal korrigiert: Der Auftrag der Kaskade 1 trägt nur den Systemstand; die Entscheide für Beratung und Setup stehen im selben Auftrag als Richtung für die Folgekaskaden. Dieser lokale Fix hat eine Verfallszeit — er endet beim nächsten `--update` und übersteht nur, wenn die Regel im Kit selbst festgehalten wird.
