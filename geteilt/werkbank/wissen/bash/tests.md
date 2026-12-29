# Tests mit pytest

## Regel

- Die Tests liegen unter `tests/` und sind pytest. Den ganzen Ablauf als Prozess prüft nur der Test der Stufe, die
  den Startblock anlegt oder ändert; den Platzhalter eines neuen Skripts, den eine spätere Stufe verdrahtet, prüft
  erst deren Test:
  `subprocess.run(["bash", str(SKRIPT), *angaben], capture_output=True, text=True, env=env, timeout=30)`.
- Jede andere Stufe prüft ihre Funktionen: Der Test lädt das Skript und ruft sie wie `_funktion` unten, Argumente
  hinter dem Namen; der Startblock im Wächter läuft nicht.
- Den Pfad nimmt der Test aus seiner Lage (`WURZEL`), nie aus dem Arbeitsordner.
- Geprüft wird, was die Schnittstelle zusagt: Exit-Code, ganze Zeilen auf stdout, Meldung auf stderr.
- Jede Quelle ist eine Attrappe unter `tmp_path`: eine Datei statt `/etc/os-release`, ein kleines Skript statt
  `apt` oder `sudo`, gesetzt über die Variable aus der Zuweisung oben im Skript (ihren Namen von dort, nie aus
  diesem Beispiel) oder vorn in `PATH`. Jeder Test setzt jede Quelle, die der geprüfte Teil liest (auch über
  eine gerufene Funktion), auch eine Datei, die das Programm im Projekt anlegt: Sonst liest er, was der
  Mensch dort ließ. Kein Test liest die echte Maschine oder geht ins Netz.
- Eine Attrappe gibt aus, was das echte Programm ausgibt, `pgrep` eine Nummer. Je Aufruf schreibt sie eine Zeile
  in ihre Spur (tr: kein Umbruch); was nicht laufen darf, zeigt die fehlende Spur.
- Die Umgebung: die des Tests, dazu `LC_ALL=C` und die Variablen des Falls.
- Ein Test, ein Fall; der Name sagt ihn.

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


def _funktion(name, *argumente, **umgebung):
    env = dict(os.environ, LC_ALL="C", **umgebung)
    return subprocess.run(["bash", "-c", f'source "$1" && shift && {name} "$@"', "_", str(SKRIPT), *argumente],
                          capture_output=True, text=True, env=env, timeout=30)


def _attrappe(ordner, name, ausgabe="", code=0):
    """Ein Programm: eine Zeile je Aufruf in <name>.spur, ausgabe, Exit code."""
    datei = ordner / name
    datei.write_text(f'#!/usr/bin/env bash\nprintf "%s" "$*" | tr "\\n" " " >> "{datei}.spur"\n'
                     f'echo >> "{datei}.spur"\n'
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
    (tmp_path / "bin").mkdir()
    sudo, gruppen = _attrappe(tmp_path / "bin", "sudo"), _attrappe(tmp_path, "id", "nutzer sudo\n")
    r = _lauf("vorschlag", PATH=f"{sudo.parent}{os.pathsep}{os.environ['PATH']}", WERKZEUG_ID=str(gruppen),
              **_quellen(tmp_path, ""))
    assert "sudo apt-get update" in r.stdout.splitlines()
    assert not Path(f"{sudo}.spur").exists(), "sudo lief."
```

## Nicht so

- `shell=True` oder ein Befehl als Zeichenkette.
- Ein Skript laden, dessen Startblock nicht im Wächter steht: Dann läuft alles mit.
- `assert "13" in r.stdout`: trifft auch `113`; vergleiche ganze Zeilen.
- `time.sleep` statt einer Bedingung, und Tests, die voneinander abhängen.
