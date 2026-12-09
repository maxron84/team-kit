# Stil

## Regel

- Namen auf Deutsch wie im Projekt, klein mit `_`: Funktionen und lokale Variablen (`updates_zaehlen`, `zeile`).
  Groß: Konstanten und Umgebungsvariablen (`OS_RELEASE`, `WERKZEUG_APT`). Ein Name sagt, was drin ist.
- Jede Variable einer Funktion ist `local`. Kommt ihr Wert aus einem Befehl, steht `local` allein: `local liste`,
  dann `liste="$(befehl)"`.
- Eine Funktion tut eine Sache, mit höchstens rund 30 Zeilen; sonst teilst du sie.
- Über jeder Funktion eine Kommentarzeile: was sie tut, was sie ausgibt oder zurückgibt. Sonst Kommentare nur, wo
  der Code nicht für sich spricht; kein auskommentierter Code.
- Einrückung vier Leerzeichen, keine Tabs; Zeilen höchstens 120 Zeichen, ein langer Befehl mit `\` am Zeilenende.
- `[[ ]]` für Tests, `(( ))` und `$(( ))` zum Rechnen, `$(…)` für Ausgaben, `printf` zum Schreiben.
- Eine Funktion setzt keine globale Variable: Sie schreibt ihr Ergebnis auf stdout, der Aufrufer holt es mit `$(…)`.
- Ziel ist Bash ab 4.4: `mapfile`, `${name,,}` und leere Arrays unter `set -u` gehen.

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

BREITE=20

# Eine Zeile aus Label und Wert, das Label auf BREITE Zeichen aufgefüllt.
zeile_mit_label() {
    local label="$1" wert="$2"
    printf '%-*s %s\n' "$BREITE" "$label:" "$wert"
}

# Die Zahl der Namen, die mit dem Präfix beginnen.
mit_praefix() {
    local praefix="$1" name zahl=0
    shift
    for name in "$@"; do
        if [[ "$name" == "$praefix"* ]]; then
            zahl=$((zahl + 1))
        fi
    done
    printf '%s\n' "$zahl"
}

# Die Namen in Kleinbuchstaben, je Zeile einer.
klein() {
    local name
    for name in "$@"; do
        printf '%s\n' "${name,,}"
    done
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    anzahl="$(mit_praefix lib libc6 libssl3 bash)"
    zeile_mit_label "Bibliotheken" "$anzahl"
    klein "Bash" "APT"
fi
```

## Nicht so

- `function name {` oder `name ()`: eine Form, `name() {`.
- `local liste="$(befehl)"`: `local` schluckt den Fehler des Befehls.
- Eine globale Variable, die eine Funktion setzt und eine andere liest.
- `expr`, `let`, `$[ ]` und Backticks.
- Englische und deutsche Namen gemischt, Abkürzungen wie `tmp2` oder `x`.
- Tabs, Zeilen über 120 Zeichen.
