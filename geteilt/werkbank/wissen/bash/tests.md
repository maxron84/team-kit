# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und sind pytest. Den ganzen Ablauf prüft ein Test als Prozess:
  `subprocess.run(["bash", str(SKRIPT), *angaben], capture_output=True, text=True, env=env, timeout=30)`.
- Eine Funktion für sich prüft er, indem er das Skript lädt und sie ruft:
  `["bash", "-c", 'source "$1" && updates_zaehlen', "_", str(SKRIPT)]`. Der Startblock im Wächter läuft dabei
  nicht; so bricht eine spätere Stufe, die ihn erweitert, diesen Test nicht.
- Den Pfad nimmt der Test aus seiner eigenen Lage, nie aus dem Arbeitsordner:
  `WURZEL = Path(__file__).resolve().parents[1]`.
- Geprüft wird, was die Schnittstelle zusagt: der Exit-Code, die Zeilen auf stdout (ganze Zeilen, wörtlich), die
  Meldung auf stderr.
- Jede Quelle ist eine Attrappe unter `tmp_path`: eine Datei statt `/etc/os-release`, ein kleines Skript statt
  `apt` oder `sudo`, gesetzt über die Variable aus der Zuweisung oben im Skript (ihren Namen von dort, nie aus
  diesem Beispiel) oder vorn in `PATH`. Ein Test des
  Ablaufs setzt sie für jede Quelle des Skripts, auch für die, die er nicht prüft. Kein Test liest die echte
  Maschine, ruft das echte `apt` oder `sudo` oder geht ins Netz.
- Eine Attrappe schreibt ihren Aufruf in eine Spur; was nicht laufen darf, prüft der Test an der fehlenden Spur.
- Die Umgebung des Prozesses: die des Tests, dazu `LC_ALL=C` und die Variablen des Falls.
- Ein Test, ein Fall; der Name sagt ihn: `test_status_ohne_version_endet_mit_exit_1`.

## Beispiel

```python
import os
import subprocess
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
SKRIPT = WURZEL / "src" / "werkzeug.sh"


def _lauf(*angaben, **umgebung):
    env = dict(os.environ, LC_ALL="C", **umgebung)
    return subprocess.run(["bash", str(SKRIPT), *angaben], capture_output=True, text=True, env=env, timeout=30)


def _funktion(name, **umgebung):
    env = dict(os.environ, LC_ALL="C", **umgebung)
    return subprocess.run(["bash", "-c", f'source "$1" && {name}', "_", str(SKRIPT)], capture_output=True,
                          text=True, env=env, timeout=30)


def _attrappe(ordner, name, ausgabe="", code=0):
    """Ein Programm: schreibt seinen Aufruf nach <name>.spur, dann ausgabe (leer oder mit Zeilenende), Exit code."""
    datei = ordner / name
    datei.write_text(f'#!/usr/bin/env bash\nprintf "%s\\n" "$*" >> "{datei}.spur"\n'
                     f"cat <<'EOF'\n{ausgabe}EOF\nexit {code}\n", encoding="utf-8")
    datei.chmod(0o755)
    return datei


def _quellen(tmp_path, os_release, apt_ausgabe=""):
    (tmp_path / "os-release").write_text(os_release, encoding="utf-8")
    apt = _attrappe(tmp_path, "apt", apt_ausgabe)
    return {"WERKZEUG_OS_RELEASE": str(tmp_path / "os-release"), "WERKZEUG_APT": str(apt)}


def test_status_nennt_version_und_updates(tmp_path):
    quellen = _quellen(tmp_path, 'VERSION_ID="13"\n', "Listing...\nbash/stable 5.2 amd64 [upgradable from: 5.1]\n")
    r = _lauf("status", **quellen)
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["Debian-Version: 13", "Wartende Updates: 1"]


def test_updates_zaehlen_zaehlt_die_zeilen_mit_schraegstrich(tmp_path):
    apt = _attrappe(tmp_path, "apt", "Listing...\na/stabil 1 amd64\nb/stabil 2 amd64\n")
    r = _funktion("updates_zaehlen", WERKZEUG_APT=str(apt))
    assert (r.returncode, r.stdout) == (0, "2\n"), r.stderr


def test_status_ohne_version_endet_mit_exit_1(tmp_path):
    r = _lauf("status", **_quellen(tmp_path, "NAME=Debian\n"))
    assert r.returncode == 1 and r.stdout == ""
    assert r.stderr.startswith("werkzeug: ")


def test_sudo_steht_nur_zum_kopieren_da(tmp_path):
    ordner = tmp_path / "bin"
    ordner.mkdir()
    sudo = _attrappe(ordner, "sudo")
    r = _lauf("vorschlag", PATH=f"{ordner}{os.pathsep}{os.environ['PATH']}", **_quellen(tmp_path, ""))
    assert "sudo apt-get update" in r.stdout.splitlines()
    assert not Path(f"{sudo}.spur").exists(), "sudo lief."
```

## Nicht so

- `shell=True` oder ein Befehl als Zeichenkette.
- `subprocess.run(["bash", "src/werkzeug.sh"])`: läuft nur aus der Wurzel des Projekts.
- Ein Skript laden, dessen Startblock nicht im Wächter steht: Dann läuft der ganze Ablauf mit.
- `assert "13" in r.stdout`: trifft auch `113`; vergleiche ganze Zeilen.
- Ein Test ohne Attrappe für `apt`, `sudo`, `/etc/os-release` oder das Netz.
- `time.sleep` statt einer Bedingung, und Tests, die voneinander abhängen.
