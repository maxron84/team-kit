# Umgebung und Attrappen

## Regel

- Jede Quelle, die ein Test ersetzen muss, ist eine Zuweisung oben im Skript, mit Umgebungsvariable und Vorgabe:
  eine Datei `OS_RELEASE="${WERKZEUG_OS_RELEASE:-/etc/os-release}"`, ein Programm `APT="${WERKZEUG_APT:-apt}"`.
  Der Name beginnt mit dem des Werkzeugs, groß geschrieben; nennt die Schnittstelle ihn, dann so.
- Ein Programm rufst du über seine Variable: `"$APT" list --upgradable`. Der Test setzt die Variable auf eine
  Attrappe unter `tmp_path` oder stellt einen Ordner mit Attrappen vorn in `PATH`.
- Ob ein Programm da ist, prüfst du vor dem ersten Aufruf: `command -v "$APT" >/dev/null || fehler "apt fehlt"`.
- Eine Ausgabe, die du zerlegst, holst du mit `LC_ALL=C`: Dann ist sie auf jeder Maschine englisch und gleich.
- Was root braucht, ruft das Skript nicht mit `sudo`; es gibt den Befehl zum Kopieren aus (Karte `kopieren`) —
  außer die Schnittstelle sagt es anders.
- Geschrieben wird nur, wohin die Schnittstelle es erlaubt, und auch diesen Ort gibt eine Variable vor:
  `DATEN="${WERKZEUG_DATEN:-$HOME/.werkzeug}"`. Ins Netz nur, wenn die Schnittstelle es nennt.

## Beispiel

```bash
#!/usr/bin/env bash
# werkzeug — zählt die wartenden Updates.
set -euo pipefail

APT="${WERKZEUG_APT:-apt}"

# Eine Meldung auf stderr, dann Ende mit Exit 1.
fehler() {
    printf 'werkzeug: %s\n' "$1" >&2
    exit 1
}

# Die Zahl der Pakete, die apt als aktualisierbar nennt (die Zeilen mit /); die bekannte Warnung von apt auf
# stderr fällt weg, der Exit-Code zählt.
updates_zaehlen() {
    local liste
    liste="$(LC_ALL=C "$APT" list --upgradable 2>/dev/null)" || return 1
    awk '/\// { n++ } END { print n + 0 }' <<<"$liste"
}

command -v "$APT" >/dev/null || fehler "apt fehlt: $APT"
if ! zahl="$(updates_zaehlen)"; then
    fehler "apt list --upgradable scheiterte"
fi
printf 'Wartende Updates: %s\n' "$zahl"
```

## Nicht so

- Ein fester Pfad wie `/etc/os-release` oder ein Programm wie `apt` mitten in einer Funktion: Kein Test kann es
  ersetzen, und der Test läse die echte Maschine.
- `sudo` im Skript, nur um einen Fakt zu lesen.
- `which apt` statt `command -v "$APT"`.
- Die Ausgabe eines Programms ohne `LC_ALL=C` zerlegen: Auf einer deutschen Maschine steht dort anderer Text.
- Eine Variable der Umgebung erst tief in einer Funktion lesen: Alle stehen oben, mit Vorgabe.
