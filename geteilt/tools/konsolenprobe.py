#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug; wirkt nur unter Windows)
"""konsolenprobe.py — faehrt den Smoke-Test einmal in einer EIGENEN Konsole
mit eingeschaltetem Strg+C, wie im Terminal des Menschen (Kit-BL-353).

DIE LAGE
    Unter Windows erbt jeder Befehl aus dem Bash-Werkzeug einer
    Agentensitzung eine Konsole mit abgeschaltetem Strg+C: Die Marke kommt mit
    Git Bash (gemessen an einer laufenden Sitzung — claude.exe hat Strg+C
    eingeschaltet, ab dem ersten bash.exe von Git ist es aus, und alles
    darunter erbt es). Das Terminal des Menschen hat es eingeschaltet. Im Feld
    war die Suite in jedem Rollenlauf gruen und brach im Terminal des Menschen
    bei 60 % ab: Eine Lebenspruefung rief os.kill(pid, 0), und unter Windows
    ist 0 das Strg+C-Ereignis.

WAS ES TUT
    Unter Windows startet es einen Helfer in einer NEUEN, verborgenen Konsole
    (CREATE_NEW_CONSOLE, Fenster versteckt). Der Helfer schaltet Strg+C fuer
    seine Kinder wieder ein (SetConsoleCtrlHandler(NULL, FALSE) — die Marke
    erbt jedes Kind), ignoriert es selbst und faehrt den Befehl so, wie der
    Mensch ihn in sein Terminal tippt: in pwsh (`-Command`), mit
    `--schale cmd` ueber cmd.exe. Sein Exit-Code ist der des Befehls (0 oder
    nicht 0). Die Ausgabe geht in eine Datei.
    Auf jeder anderen Plattform: nichts, Exit 0 — die Lage gibt es dort nicht.

    Nur in einer EIGENEN Konsole: Ein Strg+C-Ereignis erreicht jeden Prozess
    seiner Konsole — in der Konsole der laufenden Sitzung traefe es auch sie.

Aufruf:
  konsolenprobe.py pruefen --befehl CMD [--frist SEK] [--ausgabe DATEI]
                           [--schale pwsh|cmd] [--pwsh PFAD]
      --befehl   der Smoke-Test, wie er in der Konfiguration steht
      --frist    Sekunden bis zum Abbruch (Default 600)
      --ausgabe  Datei fuer die Ausgabe des Befehls (Default: verworfen)
      --schale   worin der Befehl laeuft (Default pwsh, das Terminal der
                 pwsh-Bahn); --pwsh nennt den Interpreter (Default: pwsh)
  konsolenprobe.py --hilfe            diesen Kopf zeigen (auch --help, -h)
Exit: 0 = gruen (oder nicht Windows) · 3 = ROT in der eigenen Konsole ·
      2 = Bedienfehler · 1 = nicht geprueft (Frist gerissen, Start gescheitert)
"""
import os
import subprocess
import sys
import time

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

HILFE_SCHALTER = ("--hilfe", "--help", "-h")

# Der Helfer laeuft in der neuen Konsole. Reihenfolge zaehlt: erst die
# geerbte Marke "Strg+C ignorieren" loeschen (sie geht an jedes Kind weiter),
# dann das Ereignis fuer den Helfer selbst auf Python-Ebene ignorieren — das
# erbt kein Kind. So ueberlebt er, um den Exit-Code des Befehls zu melden.
HELFER = r"""
import ctypes, signal, subprocess, sys
ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)
signal.signal(signal.SIGINT, signal.SIG_IGN)
schale, programm, befehl = sys.argv[1:4]
if schale == "pwsh":
    kind = subprocess.Popen([programm, "-NoProfile", "-NonInteractive",
                             "-Command", befehl])
else:
    kind = subprocess.Popen(befehl, shell=True)
while True:
    try:
        sys.exit(kind.wait())
    except KeyboardInterrupt:
        continue
"""


def _fehler(satz):
    print(f"FEHLER: {satz}", file=sys.stderr)
    return 2


def fahren(befehl, frist, ausgabe, schale="pwsh", programm="pwsh"):
    """Unter Windows: (Exit-Code des Befehls oder None bei gerissener Frist,
    Sekunden). Wirft OSError, wenn der Helfer nicht startet."""
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow = 0  # SW_HIDE: die Konsole existiert, ist aber unsichtbar
    ziel = open(ausgabe, "wb") if ausgabe else subprocess.DEVNULL
    t0 = time.monotonic()
    try:
        proc = subprocess.Popen(
            [sys.executable, "-c", HELFER, schale, programm, befehl],
            creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=si,
            stdin=subprocess.DEVNULL, stdout=ziel, stderr=subprocess.STDOUT)
        try:
            rc = proc.wait(timeout=frist)
        except subprocess.TimeoutExpired:
            # Den ganzen Baum beenden: Der Befehl laeuft unter cmd.exe.
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           capture_output=True)
            proc.wait()
            rc = None
    finally:
        if ausgabe:
            ziel.close()
    return rc, int(round(time.monotonic() - t0))


def main(argv):
    if any(a in HILFE_SCHALTER for a in argv):
        print(__doc__.strip())
        return 0
    if not argv:
        return _fehler("Aufruf: konsolenprobe.py pruefen --befehl CMD "
                       "[--frist SEK] [--ausgabe DATEI]")
    if argv[0] != "pruefen":
        return _fehler(f"unbekanntes Verb '{argv[0]}' — bekannt ist nur "
                       f"'pruefen' (--hilfe zeigt den Kopf).")
    werte = {"--befehl": None, "--frist": "600", "--ausgabe": None,
             "--schale": "pwsh", "--pwsh": "pwsh"}
    rest = argv[1:]
    i = 0
    while i < len(rest):
        a = rest[i]
        if a not in werte:
            return _fehler(f"unbekannte Angabe '{a}' (--hilfe zeigt den Kopf).")
        if i + 1 >= len(rest) or not rest[i + 1].strip():
            return _fehler(f"{a} braucht einen Wert.")
        werte[a] = rest[i + 1]
        i += 2
    if not werte["--befehl"]:
        return _fehler("pruefen braucht --befehl, den Smoke-Test.")
    try:
        frist = int(werte["--frist"])
    except ValueError:
        return _fehler(f"--frist braucht Sekunden, nicht '{werte['--frist']}'.")
    if werte["--schale"] not in ("pwsh", "cmd"):
        return _fehler(f"--schale kennt pwsh und cmd, nicht '{werte['--schale']}'.")
    if os.name != "nt":
        return 0
    try:
        rc, dauer = fahren(werte["--befehl"], frist, werte["--ausgabe"],
                           werte["--schale"], werte["--pwsh"])
    except OSError as fehler:
        print(f"Die eigene Konsole liess sich nicht starten ({fehler}) — NICHT "
              f"geprueft (Kit-BL-353).", file=sys.stderr)
        return 1
    if rc is None:
        print(f"Der Smoke-Test lief in der eigenen Konsole nach {frist} s noch "
              f"— abgebrochen, NICHT geprueft (Kit-BL-353).", file=sys.stderr)
        return 1
    if rc == 0:
        print(f"gruen nach {dauer} s, in einer eigenen Konsole mit "
              f"eingeschaltetem Strg+C (Kit-BL-353).")
        return 0
    print(f"ROT nach {dauer} s (Exit {rc}) in einer eigenen Konsole mit "
          f"eingeschaltetem Strg+C — in den Rollen lief derselbe Befehl in einer "
          f"Konsole, die Strg+C ignoriert. Sucht der Code einen Prozess mit "
          f"os.kill(pid, 0)? Unter Windows ist 0 das Strg+C-Ereignis "
          f"(Kit-BL-353).")
    return 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
