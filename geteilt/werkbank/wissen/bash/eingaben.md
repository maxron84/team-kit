# Eingaben und Optionen

## Regel

- Der Startblock verteilt die erste Angabe mit `case "${1:-}" in`: je Befehl ein Zweig, der eine Funktion ruft und
  ihr den Rest gibt (`status) shift; status "$@" ;;`). Keine Angabe, `--hilfe` und `-h` zeigen die Hilfe auf
  stdout, Exit 0.
- Eine unbekannte Angabe: Meldung und Hilfe auf stderr, Exit 2 — überall gleich, über eine Funktion
  `aufruf_falsch`.
- Die Optionen eines Befehls liest seine Funktion in einer Schleife: `while (($#)); do`, darin `case "$1" in`, am
  Ende `shift`. Eine Option mit Wert prüft, ob er da ist:
  `[[ $# -ge 2 ]] || aufruf_falsch "--ziel braucht einen Ordner"`.
- Einen Wert prüfst du, bevor du ihn brauchst: `[[ "$paket" =~ ^[a-z0-9][a-z0-9.+-]*$ ]] || aufruf_falsch "…"`.
- Die Hilfe nennt jeden Befehl und jede Option im Wortlaut der Schnittstelle. Ein neuer Befehl kommt in den
  Startblock und in die Hilfe, in derselben Stufe.
- Fragen an den Menschen (`read -r -p`) nur, wenn die Schnittstelle sie nennt, und nur am Terminal (`[[ -t 0 ]]`);
  sonst gilt die Vorgabe oder eine Option.

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

# Die Hilfe auf stdout.
hilfe() {
    cat <<'EOF'
Aufruf: werkzeug.sh status [--kurz] [--ziel <ordner>]
        werkzeug.sh --hilfe
EOF
}

# Aufruf falsch: Meldung und Hilfe auf stderr, Ende mit Exit 2.
aufruf_falsch() {
    printf 'werkzeug: %s\n' "$1" >&2
    hilfe >&2
    exit 2
}

# Der Befehl status mit seinen Optionen.
status() {
    local kurz=0 ziel="."
    while (($#)); do
        case "$1" in
            --kurz) kurz=1 ;;
            --ziel)
                [[ $# -ge 2 ]] || aufruf_falsch "--ziel braucht einen Ordner"
                ziel="$2"
                shift
                ;;
            *) aufruf_falsch "unbekannte Angabe: $1" ;;
        esac
        shift
    done
    if ((kurz)); then
        printf '%s\n' "$ziel"
    else
        printf 'Ziel: %s\n' "$ziel"
    fi
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    case "${1:-}" in
        status) shift; status "$@" ;;
        "" | --hilfe | -h) hilfe ;;
        *) aufruf_falsch "unbekannte Angabe: $1" ;;
    esac
fi
```

## Nicht so

- `getopts` für lange Optionen wie `--kurz`: Es kennt nur einzelne Buchstaben.
- `$1` unter `set -u` ohne Vorgabe: Fehlt die Angabe, endet das Skript mit „unbound variable“.
- `shift 2` ohne Prüfung von `$#`: Fehlt der Wert, scheitert `shift`, und die Meldung sagt nichts.
- Eine Meldung bei falschem Aufruf auf stdout oder mit Exit 1.
- Ein Befehl im Startblock, der in der Hilfe fehlt, oder eine Hilfe, die einen alten Befehl nennt.
