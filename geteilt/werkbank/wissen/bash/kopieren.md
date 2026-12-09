# Befehle zum Kopieren

## Regel

- Sagt die Schnittstelle „zum Kopieren“, führt das Skript den Befehl nicht aus — vor allem nichts mit `sudo` oder
  was das System ändert. Es gibt ihn als Zeile auf stdout aus; der Mensch kopiert sie und führt sie selbst aus.
- Eine Zeile ist ein ganzer Befehl, fertig zum Einfügen: kein Label, kein `$ ` und kein anderer Text davor, keiner
  dahinter — auch wenn die anderen Zeilen des Skripts ein Label tragen (`version: 13`). Was er tut, steht in einer
  Kommentarzeile `# …` darüber; die Shell übergeht sie beim Einfügen.
- Jedes Argument quotest du mit `printf '%q'`: So bleibt die Zeile richtig, auch mit Leerzeichen oder `;` im Wert.
- Mehrere Schritte: je Schritt eine Zeile, in der Folge, in der sie laufen sollen; hängt einer am Erfolg des
  vorigen, beide in einer Zeile mit `&&`.
- Ein Schalter, der Rückfragen abstellt (`apt-get install -y`), nur, wenn die Schnittstelle ihn nennt.
- Der Test prüft die Zeile wörtlich und dass nichts lief: Die Attrappe von `sudo` schreibt eine Spur, die fehlen
  muss (Karte `tests`).

## Beispiel

```bash
#!/usr/bin/env bash
set -euo pipefail

# Ein Befehl als Zeile zum Kopieren, jedes Argument mit printf %q gequotet.
zum_kopieren() {
    local zeile
    printf -v zeile '%q ' "$@"
    printf '%s\n' "${zeile% }"
}

# Die Zeilen, die ein Paket aktualisieren, mit dem Kommentar darüber.
vorschlag_update() {
    local paket="$1"
    printf '# Paketlisten holen und %s aktualisieren (braucht root):\n' "$paket"
    zum_kopieren sudo apt-get update
    zum_kopieren sudo apt-get install --only-upgrade "$paket"
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    vorschlag_update "bash"
fi
```

Ausgabe:

```bash
# Paketlisten holen und bash aktualisieren (braucht root):
sudo apt-get update
sudo apt-get install --only-upgrade bash
```

## Nicht so

- `sudo apt-get …` im Skript ausführen, wo die Schnittstelle „zum Kopieren“ sagt.
- `echo "sudo apt-get install $paket"`: Ein Wert mit Leerzeichen oder `;` macht daraus einen anderen Befehl.
- Ein `$ ` vor dem Befehl oder eine Erklärung hinter ihm in derselben Zeile: Beides landet beim Einfügen in der
  Shell.
- `sudo: sudo apt-get upgrade`: Das Label landet beim Einfügen in der Shell, und sie sucht ein Programm `sudo:`.
- Die Zeile auf stderr: Sie ist das Ergebnis und gehört auf stdout.
