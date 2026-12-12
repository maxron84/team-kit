# bau: leerer Bestand bei stack bash gilt als rot (pytest Code 5)

<!--
  Meldung an das T.E.A.M.-Kit. Ausfüllen, dann:

      ./kit-melden.sh pruefen  2026-12-12-bau-leerer-bestand-bei-stack-bash-gilt-als-rot-pytest-code-5.md
      ./kit-melden.sh ablegen  2026-12-12-bau-leerer-bestand-bei-stack-bash-gilt-als-rot-pytest-code-5.md   # liegt das Kit daneben
      ./kit-melden.sh senden   2026-12-12-bau-leerer-bestand-bei-stack-bash-gilt-als-rot-pytest-code-5.md   # sonst: Pull Request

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
- **Feldkürzel**: keins — TEAM_FELD_KUERZEL ist in team.config.* leer, der Maintainer vergibt es
- **Lage des Projekts**: Greenfield, Linux, bash-Bahn, Tests bleiben pytest; frisch installiert, erste Kaskade, `src/` und `tests/` noch leer

## Was passiert ist

Frisches Projekt, `werkbank.toml` mit `stack = "bash"`, `tests/` noch leer (keine Stufe gebaut). `./vollautomatik.sh` startet Ralph für Stufe 1; `werkbank.py bau <plan> 1` läuft die Bestandsprüfung vor dem Modell. Die volle Testsuite endet mit pytest-Exit 5, und das Programm lehnt ab: werkbank: bau: abgelehnt: Bestand rot (Code 5): no tests ran in 0.00s. Ergebnis: abgelehnt, bevor das Modell lief. Die Stufe wird nicht quittiert (Kit-BL-352), der Lauf stoppt. Kein Commit, kein Rückfall, Arbeitsbaum blieb leer.

## Wo es steckt

`team/werkbank/bau.py`, Funktion `_ablauf`: die Ausnahme für einen leeren Bestand gilt nur für python:

    leer = stack == "python" and (
        code == bausteine.PYTEST_KEINE_TESTS
        or (code == bausteine.PYTEST_AUFRUF_FALSCH and not (wurzel / kitpfade.testordner()).exists()))
    if code != 0 and not leer:
        raise Ablehnung(f"Bestand rot (Code {code}): …")

`smoke_test` (`team/werkbank/bausteine.py`) läuft für jeden Stack außer dart und flutter pytest; für `stack = "bash"` ist ein frisches Projekt ohne Tests also immer Bestand rot (Code 5).

## Warum das jede Installation trifft

Der Fehler liegt in `team/` (Werkbank, gehört dem Kit): Jede frische Installation mit bash-Stack — Produkt unter `src/` in `.sh`, Tests bleiben pytest, so der Kommentar in der `werkbank.toml`-Vorlage — wird beim ersten `bau` der ersten Stufe abgelehnt, bevor das Modell lädt. Der eigene Kommentar des Kits in `_ablauf` (Welle S5a) dokumentiert das beabsichtigte Verhalten: Ein frisches Projekt hat noch keinen Test, ein leerer Bestand ist nicht rot, die Abnahmetests der Stufe sind die ersten Tests. Der Kit-Test `team/werkbank/tests/test_kit_s5a_ordner_und_weg.py::test_ein_leerer_bestand_ist_nicht_rot` belegt genau das — er läuft aber nur im python-Stack. Die Prüfung liegt vor dem Modell und ist allen Wegen (lokal, OpenRouter) gemeinsam, also hilft kein Wegewechsel. Der Weiter-Hinweis des Kits (Suite reparieren) hat kein Ziel: Vor der ersten Stufe existiert noch keine Suite.

## Was ich schon versucht habe

Kein lokaler Fix: `team/` darf im Projekt nicht geändert werden. Die Stufe von Hand zu bauen, ein Lauf über OpenRouter oder eine Planänderung stoßen auf dieselbe Prüfung — eine Planänderung ändert nur den HEAD-Baum, nicht das leere `tests/`. Einziger projektlokaler Ausweg: die Merkdatei `notizen/bau/bestand.txt` mit dem aktuellen Stand (Repo-Ordner, HEAD-Baum, sys.executable, sortierte PYTHON*-Variablen) beschreiben — exakt das, was das Programm selbst geschrieben hätte, hätte die Ausnahme für bash gegolten. Das räumt nur den ersten Lauf aus; ab Stufe 2 existiert eine Suite, und das Programm pflegt die Merkdatei selbst.
