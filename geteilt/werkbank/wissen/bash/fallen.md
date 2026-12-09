# Fallen

## Regel

- `set -e` greift nicht in Bedingungen: nicht im Test von `if` und `while`, nicht links von `&&` und `||`, nicht
  nach `!` — und auch nicht in einer Funktion, die dort gerufen wird. Was dort scheitern kann, prüfst du selbst
  (`|| return 1`).
- `local wert="$(befehl)"` hat den Exit-Code von `local`, also 0. Erst `local wert`, dann `wert="$(befehl)"`.
- `((zahl++))` ergibt 1, wenn `zahl` vorher 0 war, und beendet das Skript unter `set -e`. Schreib
  `zahl=$((zahl + 1))`.
- `grep -q` und `head` beenden eine Pipe früh; der Befehl davor bekommt SIGPIPE, und mit `pipefail` scheitert die
  Pipe mit Exit 141 — manchmal. Prüf mit `grep -q -- "$muster" <<<"$text"`, zähl mit `awk`.
- `grep -c` und `grep` ohne Treffer enden mit Exit 1, unter `set -e` das Ende des Skripts.
- `befehl | while read …` läuft in einem Unterprozess: Was die Schleife setzt, ist danach weg. Schreib
  `while …; done < <(befehl)` oder `done <<<"$text"`.
- `exit` in einer Funktion, die du mit `$(…)` rufst, beendet nur den Unterprozess.
- `cd` kann scheitern; besser nicht wechseln und mit ganzen Pfaden arbeiten, sonst `cd -- "$ordner" || return 1`.
- Ein Glob ohne Treffer bleibt als Text stehen: `for datei in "$ordner"/*.txt` läuft dann einmal mit `*.txt`.
  Prüf `[[ -e "$datei" ]] || continue` in der Schleife.

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

# Zählt die Zeilen mit dem Muster; ohne Treffer 0, ohne Abbruch.
zaehlen() {
    local muster="$1" text="$2" zeile zahl=0
    while IFS= read -r zeile; do
        if [[ "$zeile" == *"$muster"* ]]; then
            zahl=$((zahl + 1))
        fi
    done <<<"$text"
    printf '%s\n' "$zahl"
}

# Ob der Text das Muster enthält: ohne Pipe, also ohne SIGPIPE.
enthaelt() {
    grep -qF -- "$1" <<<"$2"
}

# Die erste Zeile der Ausgabe eines Befehls; der Befehl läuft ganz zu Ende.
erste_zeile() {
    local ausgabe
    ausgabe="$("$@")" || return 1
    printf '%s\n' "${ausgabe%%$'\n'*}"
}

# Jede .txt im Ordner; ohne Treffer keine Runde.
liste_txt() {
    local ordner="$1" datei
    for datei in "$ordner"/*.txt; do
        [[ -e "$datei" ]] || continue
        printf '%s\n' "$datei"
    done
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    text="$(printf '%s\n' "Listing..." "a/stabil" "b/stabil")"
    zaehlen "/" "$text"
    if enthaelt "b/stabil" "$text"; then
        erste_zeile printf '%s\n' "erste" "zweite"
    fi
    liste_txt "${TMPDIR:-/tmp}"
fi
```

## Nicht so

- `apt list --upgradable | head -1` oder `… | grep -q …` unter `pipefail`.
- `cat datei | while read zeile; do zahl=$((zahl + 1)); done`: Danach ist `zahl` wie vorher.
- Ein Befehl in `if !` oder vor `||` in der Annahme, `set -e` fange seine inneren Fehler.
- `x="$(befehl)"` und erst Zeilen später `$?` prüfen: Prüf den Befehl, wo er steht.
