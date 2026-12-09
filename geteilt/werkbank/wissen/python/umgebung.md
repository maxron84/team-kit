# Programme und Umgebung

## Regel

- Ein Programm rufst du mit `subprocess.run([programm, arg, ...], check=False, capture_output=True, text=True,
  timeout=...)`: die Argumente als Liste, nie `shell=True`. Den Exit-Code prüfst du selbst (`lauf.returncode`), mit
  Meldung.
- Jede Quelle, die ein Test ersetzen muss (eine Datei, ein Programm), ist eine Konstante oben im Modul:
  `OS_RELEASE`, `APT`. Die Funktion liest sie beim Aufruf, nicht als Vorgabewert eines Parameters; der Test setzt
  sie mit `monkeypatch.setattr(modul, "APT", str(attrappe))`.
- Nennt die Schnittstelle eine Umgebungsvariable, liest die Funktion sie beim Aufruf, mit Vorgabe:
  `os.environ.get("WERKZEUG_DATEN") or str(Path.home() / ".werkzeug")`.
- Eine Ausgabe, die du zerlegst, holst du mit `LC_ALL=C` in der Umgebung des Programms:
  `env=dict(os.environ, LC_ALL="C")`.
- Ob ein Programm da ist: `shutil.which(apt)`; fehlt es, eine Ausnahme mit dem Namen.
- Was root braucht, ruft das Programm nicht mit `sudo`. Es gibt den Befehl als Zeile zum Kopieren aus,
  `shlex.join(["sudo", "apt-get", "update"])`, außer die Schnittstelle sagt es anders.

## Beispiel

```python
"""pakete: fragt dpkg, welche Pakete fehlen."""
import os
import shlex
import shutil
import subprocess

DPKG = "dpkg"


class PaketeFalsch(Exception):
    """dpkg fehlt oder antwortet nicht."""


def fehlende(namen):
    """Die Namen aus namen, die dpkg nicht als installiert kennt, in ihrer Folge."""
    dpkg = DPKG
    if shutil.which(dpkg) is None:
        raise PaketeFalsch(f"{dpkg} fehlt")
    fehlt = []
    for name in namen:
        try:
            lauf = subprocess.run([dpkg, "-s", name], check=False, capture_output=True, text=True, timeout=30,
                                  env=dict(os.environ, LC_ALL="C"))
        except subprocess.TimeoutExpired:
            raise PaketeFalsch(f"{dpkg} -s {name} antwortet nicht") from None
        if lauf.returncode != 0 or "Status: install ok installed" not in lauf.stdout:
            fehlt.append(name)
    return fehlt


def befehl_zum_kopieren(namen):
    """Die Zeile, die die Pakete installiert, fertig zum Kopieren."""
    return shlex.join(["sudo", "apt-get", "install", *namen])
```

## Nicht so

- `subprocess.run(f"dpkg -s {name}", shell=True)`: Ein Wert mit Leerzeichen oder `;` wird zu einem anderen
  Befehl.
- `def fehlende(namen, dpkg=DPKG)`: Den Vorgabewert bindet Python beim Laden; ein `monkeypatch` auf `DPKG` wirkt
  dann nicht mehr.
- `os.system` und `os.popen`: kein Exit-Code mit Ausgabe, kein Timeout.
- `check=True` ohne `except subprocess.CalledProcessError`: Der Traceback ersetzt die Meldung.
- Ein Aufruf ohne `timeout`: Hängt das Programm, hängt der Test.
