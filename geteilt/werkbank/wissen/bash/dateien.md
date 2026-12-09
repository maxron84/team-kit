# Dateien und Text

## Regel

- Zeile für Zeile liest du mit `while IFS= read -r zeile || [[ -n "$zeile" ]]; do …; done < "$datei"`. Ohne `-r`
  verschwinden Backslashes, ohne `IFS=` die Leerzeichen am Rand, ohne den Zusatz die letzte Zeile ohne Zeilenende.
- Eine Datei mit Zeilen `SCHLUESSEL=Wert` (etwa `/etc/os-release`) liest du Zeile für Zeile und nimmst die
  Anführungszeichen ab; nie mit `source`, das führt die Datei aus.
- Ausgaben: je Fakt eine Zeile, vorn ein festes Label im Wortlaut der Schnittstelle:
  `printf '%s: %s\n' "Debian-Version" "$version"`. Auf stdout steht nur das; Hinweise gehen auf stderr.
- Suchen mit `grep -F` (fester Text) oder `grep -E` (Muster). `grep -q` liest aus einer Datei oder mit
  `<<<"$text"`, nicht aus einer Pipe (Karte `fallen`).
- Schreiben: erst in eine Datei daneben (`mktemp "$ziel.XXXXXX"`), dann `mv` — so steht nie eine halbe Datei da.
  Den Ordner legst du mit `mkdir -p -- "$ordner"` an.
- Spalten und Zählen mit `awk`; Text kürzen und ersetzen mit `${zeile#*=}`, `${text//alt/neu}` oder `sed`.

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

OS_RELEASE="${WERKZEUG_OS_RELEASE:-/etc/os-release}"
DATEN="${WERKZEUG_DATEN:-$HOME/.werkzeug}"

# Der Wert zu einem Schlüssel aus einer Datei mit Zeilen SCHLUESSEL=Wert; Rückgabe 1, wenn er fehlt.
wert_aus() {
    local datei="$1" schluessel="$2" zeile
    while IFS= read -r zeile || [[ -n "$zeile" ]]; do
        if [[ "$zeile" == "$schluessel="* ]]; then
            zeile="${zeile#*=}"
            zeile="${zeile#[\"\']}"
            printf '%s\n' "${zeile%[\"\']}"
            return 0
        fi
    done < "$datei"
    return 1
}

# Schreibt den Text ganz oder gar nicht in die Datei.
schreiben() {
    local ziel="$1" text="$2" tmp
    mkdir -p -- "$(dirname -- "$ziel")"
    tmp="$(mktemp "$ziel.XXXXXX")"
    printf '%s\n' "$text" > "$tmp"
    mv -- "$tmp" "$ziel"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    if ! version="$(wert_aus "$OS_RELEASE" VERSION_ID)"; then
        printf 'werkzeug: keine VERSION_ID in %s\n' "$OS_RELEASE" >&2
        exit 1
    fi
    printf '%s: %s\n' "Debian-Version" "$version"
    schreiben "$DATEN/stand.txt" "Debian-Version: $version"
fi
```

## Nicht so

- `cat datei | grep …` oder `cat datei | while read …`: Gib die Datei dem Befehl direkt.
- `source /etc/os-release`: Die Datei wird zu Code, und ihre Namen überschreiben deine.
- `ls` zerlegen: nimm einen Glob oder `find … -print0` mit `while IFS= read -r -d ''`.
- Ausgaben mit wechselnden Labels, Spalten aus Leerzeichen oder Farben: Ein Test vergleicht ganze Zeilen.
- Direkt in die Zieldatei schreiben: Bricht das Skript ab, bleibt eine halbe Datei.
