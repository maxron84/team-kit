# Quoting

## Regel

- Jede Erweiterung steht in doppelten Anführungszeichen: `"$name"`, `"${liste[@]}"`, `"$(befehl)"`, `"$@"`. Ohne
  sie zerfällt ein Wert an Leerzeichen, und ein `*` darin wird zu Dateinamen.
- Fester Text steht in einfachen Anführungszeichen: `'Aufruf: werkzeug.sh status'`; darin wirkt kein `$`.
- Werte gibst du mit `printf` aus, das Format in einfachen Anführungszeichen: `printf '%s\n' "$wert"`. `echo` nimmt
  ein `-n` oder `-e` am Anfang des Werts als Schalter.
- Eine Liste von Argumenten ist ein Array: `argumente=(--quiet "$datei")`, dann `befehl "${argumente[@]}"`. Einen
  Befehl sammelst du nie in einer Zeichenkette.
- Unter `set -u` liest du, was fehlen darf, mit Vorgabe: `"${1:-}"`, `"${WERKZEUG_DATEN:-$HOME/.werkzeug}"`.
- Vergleiche mit `[[ ]]`. Rechts von `==` ist ein Wert ohne Anführungszeichen ein Muster: `[[ "$a" == "$b" ]]`
  vergleicht wörtlich, `[[ "$datei" == *.sh ]]` mit Muster.
- Vor einem Wert, der mit `-` beginnen kann, steht `--`: `cp -- "$datei" "$ziel/"`, `grep -F -- "$text" "$datei"`.

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

# Kopiert jede genannte Datei in den Zielordner, auch mit Leerzeichen im Namen.
sichern() {
    local ziel="$1" datei
    shift
    for datei in "$@"; do
        cp -- "$datei" "$ziel/"
        printf 'gesichert: %s\n' "$datei"
    done
}

# Ob ein Name auf .sh endet: rechts das Muster ohne Anführungszeichen.
ist_skript() {
    [[ "$1" == *.sh ]]
}

# Ruft grep mit einer Liste von Argumenten aus einem Array.
suchen() {
    local muster="$1" datei="$2"
    local -a argumente=(--fixed-strings --line-number -- "$muster" "$datei")
    grep "${argumente[@]}"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    dateien=("mein bericht.txt" "notiz.md")
    sichern "${TMPDIR:-/tmp}" "${dateien[@]}"
    if ist_skript "start.sh"; then
        suchen "set -e" "start.sh"
    fi
fi
```

## Nicht so

- `for datei in $(ls)` oder `for zeile in $(cat liste.txt)`: zerfällt an Leerzeichen; nimm einen Glob
  (`for datei in "$ordner"/*.txt`) oder `while IFS= read -r zeile`.
- `$@` oder `$*` ohne Anführungszeichen: Ein Argument mit Leerzeichen wird zu zweien.
- `eval "$befehl"` und Befehle in Zeichenketten: Jedes Zeichen im Wert wird zu Code.
- Eine ungequotete Variable als Befehl (`$CMD --version`): Steht darin mehr als das Programm, zerfällt es an
  Leerzeichen, und eine Umleitung wird zum Argument.
- Backticks für Ausgaben: nimm `$(befehl)`.
- `[ $a = $b ]`: Ist `$a` leer, ist der Test kaputt; nimm `[[ "$a" == "$b" ]]`.
