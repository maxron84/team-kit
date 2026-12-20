# plan: Fokus-Block nach 3 Versuchen nicht in Form (Exit 6), zweimal in Folge, Kaskade 2 Feld L

<!--
  Meldung an das T.E.A.M.-Kit. Ausfüllen, dann:

      ./kit-melden.sh pruefen  2026-12-20-plan-fokus-block-nach-3-versuchen-nicht-in-form-exit-6-zweim.md
      ./kit-melden.sh ablegen  2026-12-20-plan-fokus-block-nach-3-versuchen-nicht-in-form-exit-6-zweim.md   # liegt das Kit daneben
      ./kit-melden.sh senden   2026-12-20-plan-fokus-block-nach-3-versuchen-nicht-in-form-exit-6-zweim.md   # sonst: Pull Request

  REDAKTIONSREGEL: Diese Datei landet in einem ÖFFENTLICHEN Repo. Sie soll
  einen Fehler am KIT beschreiben, nicht dein Projekt. Keine absoluten Pfade,
  keine Benutzer- oder Rechnernamen, kein Produktivcode. Wenn du dein Projekt
  erwähnen musst, beschreibe seine LAGE (Plattform, Bahn, Greenfield oder
  Bestand, ungefähre Größe) — das Kit führt seine Feldbelege aus genau diesem
  Grund unter Kürzeln (`Feld A` …) statt unter Namen. `pruefen` sucht die
  häufigsten Ausrutscher, aber es liest nicht mit.
-->

- **Art**: Fehler am Kit
- **Kit-Version**: 2.13.1
- **Bahn**: bash
- **Plattform**: linux
- **Feldkürzel**: Feld L
- **Lage des Projekts**: Greenfield, Linux, bash-Bahn, Python, CLI mit sqlite

## Was passiert ist

`architekt.sh plan <auftrag>` endete zweimal in Folge mit Exit 6: „Fokus nach 3 Versuchen nicht in Form: fokus: naht src.liga.main: start legt die …". Beide Male lief der Plan sonst durch (Lage, Schnittstelle, Stufe), nur der Fokus-Block (```` ```fokus ````) wurde vom Modell nicht in die geforderte Form gebracht. Danach verworfen (Kit-BL-452), Auftrag um die Schnittstelle `if __name__ == "__main__":` mit `sys.exit(main())` erweitert, `plan` erneut gefahren — zweiter Halt mit derselben Meldung.

Der Auftrag enthält eine Zeile „Geänderte Datei: tests/test_k1_stufe3.py", weil der neue Einstieg ein Verhalten ändert, das ein vorhandener Test prüft; der Fokus-Text bezieht sich auf `src.liga.main` und die Naht zum `__main__`-Block.

## Wo es steckt

Der Fokus-Schritt in `plan` (werkbank.py / der Planer): das Modell bringt den ```` ```fokus ````-Block mit den Zeilen `naht:`, `bewusst:`, `marv:` drei Mal in Folge nicht in die Form, die der Parser erwartet; der Schritt gibt nach 3 Versuchen mit Exit 6 auf. Ob das Modell die Zeile „Geänderte Datei" aus dem Auftrag in den Fokus aufnimmt und dabei die Form verliert, konnte ich nicht prüfen; die Meldeschnitte der beiden Hälte zeigen beide denselben Anfang der Naht-Zeile.

## Warum das jede Installation trifft

Der Fokus-Schritt gehört zu `team/` (werkbank.py plan / der Planer); jedes Projekt, das `architekt.sh plan` mit einem Auftrag fährt, der eine Naht zu `__main__` oder zu einer geänderten Testdatei hat, läuft über denselben Parser mit denselben 3 Versuchen und demselben Exit 6. Das Projekt repariert den Fehler nicht; er kehrt mit jedem `--update` zurück.

## Was ich schon versucht habe

- Auftrag so schmal wie möglich geschnitten (eine Kaskade, ein Design-Entscheid, eine Zeile `__main__`-Block).
- Plan verworfen (Kit-BL-452), Auftrag präzisiert, `plan` zweimal gefahren — zweimal derselbe Halt.
- Keine lokale Fix-Möglichkeit: der Fokus-Parser liegt im Kit, `team/` darf das Projekt nicht ändern.

---

**Abgelegt am 2026-12-20 von Claude, mit einer Redaktion:** Der Ordnername des Projekts stand zweimal darin (Titel und Feldkürzel); ersetzt durch das Kürzel `Feld L`. Sonst wörtlich. Eingeordnet als `BL-542` (die Naht wie ein Paket); dazu `BL-541` (der fehlende Startblock, den der Auftrag nachtragen sollte). Beide behoben in Welle S60.
