# plan: Wortlaut-Abgleich scheitert zweimal an derselben Zeile, der Auftrag verlangt deren Wegfall

<!-- Redigiert vom Maintainer am 2026-12-18 (Kit-BL-516): Drei Stellen nannten Teile des Projekts und
     sein Verhalten; dort steht jetzt <…> oder ein allgemeiner Satz. Was der Melder am Kit sah, steht
     wie gemeldet. -->

<!--
  Meldung an das T.E.A.M.-Kit. Ausfüllen, dann:

      ./kit-melden.sh pruefen  2026-12-18-plan-wortlaut-abgleich-scheitert-zweimal-an-der-zeile-kein-m.md
      ./kit-melden.sh ablegen  2026-12-18-plan-wortlaut-abgleich-scheitert-zweimal-an-der-zeile-kein-m.md   # liegt das Kit daneben
      ./kit-melden.sh senden   2026-12-18-plan-wortlaut-abgleich-scheitert-zweimal-an-der-zeile-kein-m.md   # sonst: Pull Request

  REDAKTIONSREGEL: Diese Datei landet in einem ÖFFENTLICHEN Repo. Sie soll
  einen Fehler am KIT beschreiben, nicht dein Projekt. Keine absoluten Pfade,
  keine Benutzer- oder Rechnernamen, kein Produktivcode. Wenn du dein Projekt
  erwähnen musst, beschreibe seine LAGE (Plattform, Bahn, Greenfield oder
  Bestand, ungefähre Größe) — das Kit führt seine Feldbelege aus genau diesem
  Grund unter Kürzeln (Feld A ...) statt unter Namen. pruefen sucht die
  häufigsten Ausrutscher, aber es liest nicht mit.
-->

- **Art**: Fehler am Kit
- **Kit-Version**: 2.13.1
- **Bahn**: bash
- **Plattform**: linux
- **Feldkürzel**: nicht gesetzt (TEAM_FELD_KUERZEL leer), der Maintainer vergibt es
- **Lage des Projekts**: Bestand, Linux, bash-Bahn

## Was passiert ist

Zwei aufeinanderfolgende Läufe von plan gegen denselben Auftrag endeten beide mit demselben Halt (werkbank: plan fehler, Exit 6; über architekt.sh plan als Exit 1):

    Wortlaut nach 2 Runden nicht in den Vorlagen: Stufe 1: „<Meldung des Programms auf stderr>“

Der Auftrag verlangt ausdrücklich, dass der Startblock eine Meldung aus einer Vorstufe nicht mehr ausgibt; die Schnittstelle des Auftrags sagt das wörtlich (Die Meldung ... erscheint nicht mehr). In beiden Runden formulierte das Modell in der Stufe 1, dass die Meldung nach der Stufe 2 nicht mehr erscheint und in Stufe 1 unverändert bleibt — der Plan-Text trug also genau den Satz, der das Verbot des Auftrags erklärt. Der Abgleich verlangte dennoch die Wortlaut-Zeile selbst in der Vorlage, und das Modell stellte sie nach je zwei Runden nicht in die geforderte Form. Inhaltlich war der Entwurf in beiden Runden identisch und korrekt (beide Stufen so, wie der Auftrag sie verlangt); nur der Wortlaut-Abgleich ließ den Plan nicht durch.

## Wo es steckt

team/werkbank/planer.py, die Funktion wortlaut_runden (Wortlaut-Abgleich, K32): Die Stufen, die eine Meldung einer Vorstufe ersetzen (Auftrag verlangt deren Wegfall), müssen offenbar die alte Wortlaut-Zeile trotzdem in die Vorlage übernehmen, sonst scheitert die Runde. Wie das Modell den Wegfall formulieren soll, bleibt unklar, solange der Abgleich den alten Wortlaut verlangt.

## Warum das jede Installation trifft

Der Fehler sitzt in team/werkbank/planer.py (Werkbank): Jeder Auftrag, der eine Ausgabe-Zeile einer Vorstufe mit Absicht wegnehmen lässt, läuft in die gleiche Prüfung, und der Plan kann sie nicht bestehen. Das Projekt behebt den Fehler nicht lokal; er kommt mit jedem Update zurück.

## Was ich schon versucht habe

- plan zweimal gegen denselben Auftrag gefahren (End-Protokolle vom 18.12., beide plan fehler Exit 6): beide mit demselben Halt, dieselbe fehlende Zeile.
- Die Notizen beider Runden gelesen: Der Plan-Text nennt den Wegfall der Meldung in Stufe 1 explizit; der Code-Auszug der Stufe 1 ändert die Startblock-Zeile nicht, wie es der Auftrag verlangt. Ein dritter Versuch wurde auf Entscheid des Menschen nicht gefahren.
- Kein lokaler Fix, keine Änderung am Kit.
