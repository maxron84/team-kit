# Fehler und Exit-Codes

## Regel

- `set -euo pipefail` steht im Kopf jedes Skripts. Es fängt, was du übersehen hast; einen Fehler, mit dem du
  rechnest, prüfst du selbst: `if ! befehl; then …; fi` oder `befehl || return 1`. Nie `set +e` in einer Funktion: Es
  gilt für das ganze Skript, auch nach ihrem Ende. `plan` und `bau` lehnen es ab.
- Eine Meldung geht auf stderr, beginnt mit dem Namen des Werkzeugs und sagt, was fehlt oder schiefging:
  `printf 'werkzeug: %s\n' "keine Version in $OS_RELEASE" >&2`. Ein Fehler ist nie still.
- Exit-Codes: 0 gelungen, 1 ein Fehler bei der Arbeit, 2 ein falscher Aufruf. Andere nur, wenn die Schnittstelle sie
  nennt; Codes und Meldungen aus der Schnittstelle Zeichen für Zeichen.
- Eine Funktion meldet mit `return 1`; was daraus wird — Meldung, Exit-Code —, entscheidet der Startblock oder eine
  Funktion wie `fehler`. In `$(…)` beendet `exit` nur den Unterprozess.
- Holst du die Ausgabe eines Befehls, der scheitern darf: `wert="$(befehl)" || return 1`, oder im Startblock
  `if ! wert="$(befehl)"; then fehler "…"; fi`. Nie `local wert="$(befehl)"`: `local` schluckt den Fehler.
- Was das Skript anlegt, räumt `trap` weg: im Startblock `arbeit="$(mktemp -d)"`, dann
  `trap 'rm -rf -- "$arbeit"' EXIT`.

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

OS_RELEASE="${WERKZEUG_OS_RELEASE:-/etc/os-release}"

# Eine Meldung auf stderr, dann Ende mit dem Code (Vorgabe 1).
fehler() {
    printf 'werkzeug: %s\n' "$1" >&2
    exit "${2:-1}"
}

# Die Debian-Version; Rückgabe 1, wenn die Datei fehlt oder keine nennt.
debian_version() {
    local zeile
    [[ -r "$OS_RELEASE" ]] || return 1
    zeile="$(grep -m1 '^VERSION_ID=' "$OS_RELEASE")" || return 1
    zeile="${zeile#VERSION_ID=}"
    printf '%s\n' "${zeile//\"/}"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    arbeit="$(mktemp -d)"
    trap 'rm -rf -- "$arbeit"' EXIT
    if ! version="$(debian_version)"; then
        fehler "keine Debian-Version in $OS_RELEASE"
    fi
    printf 'Debian-Version: %s\n' "$version" | tee "$arbeit/stand.txt"
fi
```

## Nicht so

- `befehl || true`, um einen Fehler zu übergehen, oder `2>/dev/null` ohne Prüfung des Exit-Codes: Der Mensch sieht
  nie, was fehlt.
- Eine Meldung auf stdout: Sie mischt sich in die Ausgabe, die ein Test oder ein anderes Skript liest.
- Exit 1 für einen falschen Aufruf oder Exit 0 nach einem Fehler.
- `exit` in einer Funktion, deren Ausgabe ein Aufrufer mit `$(…)` holt: Es endet nur der Unterprozess.
- `if [ $? -ne 0 ]` Zeilen nach dem Befehl: Prüf den Befehl dort, wo er steht.
- `trap` in einer Funktion mit einer `local`-Variable: Beim Ende des Skripts gibt es sie nicht mehr.
