# Gerüst eines Skripts

## Regel

- Ein Skript unter `src/` hat auf oberster Ebene genau diese Folge:
  1. Kopf: `#!/usr/bin/env bash`, eine Zeile `# <name> — <was es tut>.` (die Übersicht von `plan` zeigt sie),
     `set -euo pipefail`.
  2. Konstanten und Vorgaben als Zuweisungen in Spalte 0, vor der ersten Funktion:
     `OS_RELEASE="${WERKZEUG_OS_RELEASE:-/etc/os-release}"`.
  3. Die Funktionen: `name() {` in Spalte 0, der Rumpf vier Leerzeichen eingerückt, `}` allein in Spalte 0. Eine
     Kommentarzeile direkt darüber, ohne Leerzeile, sagt, was sie tut, und gehört zu ihr.
  4. Der Startblock nach der letzten Funktion, im Wächter `if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then … fi`:
     Er läuft, wenn das Skript ausgeführt wird, nicht wenn ein Test es mit `source` lädt. Darin das `case` über
     die erste Angabe, das nur Funktionen ruft. Im Schnitt heißt er `start`.
- Zwischen den Funktionen steht kein Befehl: Eine Stufe ersetzt nur ganze Teile — Funktion, Zuweisung, `start`.
- Eine Funktion gibt ihr Ergebnis auf stdout aus oder meldet mit `return 1`. `exit` steht nur im Startblock und in
  den Funktionen, die dafür da sind (`fehler`, `aufruf_falsch`).
- Ein anderes Skript des Projekts rufst du als Prozess: `bash "$ORDNER/updates.sh"`. `source` nimmt nur ein
  Test, um eine Funktion für sich zu prüfen.
- Bei `aendern` steht jeder Teil, den du änderst, ganz da: die Funktion mit ihrem Kommentar, das ganze `case`.

## Beispiel

```bash
#!/usr/bin/env bash
# werkzeug — zeigt den Stand der Maschine.
set -euo pipefail

ORDNER="$(dirname "${BASH_SOURCE[0]}")"
OS_RELEASE="${WERKZEUG_OS_RELEASE:-/etc/os-release}"

# Die Hilfe auf stdout.
hilfe() {
    cat <<'EOF'
Aufruf: werkzeug.sh [status | updates | --hilfe]
EOF
}

# Eine Meldung auf stderr, dann Ende mit Exit 1.
fehler() {
    printf 'werkzeug: %s\n' "$1" >&2
    exit 1
}

# Aufruf falsch: Meldung und Hilfe auf stderr, Ende mit Exit 2.
aufruf_falsch() {
    printf 'werkzeug: %s\n' "$1" >&2
    hilfe >&2
    exit 2
}

# Die Version aus der os-release-Datei; Rückgabe 1, wenn die Datei fehlt oder keine nennt.
version() {
    local zeile
    [[ -r "$OS_RELEASE" ]] || return 1
    zeile="$(grep -m1 '^VERSION_ID=' "$OS_RELEASE")" || return 1
    zeile="${zeile#VERSION_ID=}"
    printf 'Version: %s\n' "${zeile//\"/}"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    case "${1:-}" in
        status) version || fehler "keine Version in $OS_RELEASE" ;;
        updates) bash "$ORDNER/updates.sh" ;;
        "" | --hilfe | -h) hilfe ;;
        *) aufruf_falsch "unbekannte Angabe: $1" ;;
    esac
fi
```

## Nicht so

- Befehle oberster Ebene zwischen zwei Funktionen oder Zuweisungen nach der ersten Funktion: Die Werkbank kann sie
  keiner Stufe zuordnen.
- `function name {` und `name ()` neben `name() {`: im ganzen Projekt eine Form, `name() {`.
- Ein `}`, das eingerückt ist oder hinter Code steht.
- `source "$ORDNER/gemeinsam.sh"`: Jedes Skript steht für sich; Gemeinsames ist ein eigenes Skript, als Prozess
  gerufen.
- Ein Startblock, der selbst liest, rechnet oder schreibt: Er verteilt nur.
- Ein Startblock ohne Wächter: Lädt ein Test das Skript, um eine Funktion zu prüfen, läuft der ganze Ablauf mit,
  und jede Stufe, die den Startblock erweitert, bricht die Tests der früheren.
