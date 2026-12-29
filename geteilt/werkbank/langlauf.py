"""Welle S93 (Kit-BL-664): Ein Befehl des Beraters, der länger braucht, als Cline ihn laufen lässt.

DER ANLASS (2026-12-28, nachts)
    Meldet der Mensch einen Absturz seiner App, schickt das Briefing den Berater seit dieser Welle zur App-Probe: Das
    Kit bedient die App und nennt jeden Absturz mit dem Weg dorthin. In den Apps der Probe brauchte sie 12 bis 47
    Sekunden, höchstens darf sie 90. Cline beendet aber jeden Befehl des Beraters nach 30 Sekunden („Command timed
    out“). Gerade in einer größeren App hätte er also nie ein Ergebnis gesehen und den Fehler wieder geraten.

WAS DAS MODUL TUT
    Der Befehl startet den Lauf für sich und wartet höchstens WARTE_S. Ist der Lauf dann fertig, kommt sein Ergebnis wie
    sonst auch, mit seinem Exit-Code. Sonst sagt er, dass derselbe Befehl gleich noch einmal zu fahren ist (Exit 7), und
    der hängt sich an denselben Lauf. Gestartet wird neu, wenn sich der Code inzwischen geändert hat. Fährt der Mensch
    den Befehl in seinem Terminal, läuft er dort in einem Stück wie bisher.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import kitpfade

WARTE_S = 20  # Cline beendet einen Befehl nach 30 s; bis hier vergeht schon der Start
ALT_S = 600  # so lange gilt ein Lauf, der nichts mehr von sich hören lässt, höchstens als lebendig
NOCH = ("Läuft noch, seit {s} s. Fahr denselben Befehl gleich noch einmal: Er wartet auf denselben Lauf und zeigt sein "
        "Ergebnis, sobald es da ist (Kit-BL-664).")


def _ordner(wurzel):
    return Path(wurzel) / (os.environ.get("WERKBANK_NOTIZEN") or "notizen") / "laeufe"


def stand(wurzel):
    """Der Stand des Codes, für den ein Lauf gilt: jede Datei des Produktivordners und die laufende Kaskade."""
    wurzel, summe = Path(wurzel), hashlib.sha256()
    src = wurzel / kitpfade.produktivcode()
    for pfad in [*sorted(p for p in src.rglob("*") if p.is_file()), wurzel / ".ralph-plan"]:
        try:
            inhalt = pfad.read_bytes()
        except OSError:
            continue
        summe.update(f"{pfad.relative_to(wurzel).as_posix()}\0{len(inhalt)}\0".encode() + inhalt)
    return summe.hexdigest()


def _lies(pfad):
    try:
        wert = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return wert if isinstance(wert, dict) else {}


def _schreib(pfad, wert):
    neben = pfad.with_name(pfad.name + ".neu")
    neben.write_text(json.dumps(wert), encoding="utf-8")
    os.replace(neben, pfad)


def _laeuft_windows(pid):
    """Ob der Prozess läuft, über sein Handle wie smoke_warten.py in team/tools (Kit-BL-736): os.kill(pid, 0) fragt
    unter Windows nicht, es schickt Strg+C."""
    import ctypes
    from ctypes import wintypes
    kern = ctypes.WinDLL("kernel32", use_last_error=True)
    kern.OpenProcess.argtypes, kern.OpenProcess.restype = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD), wintypes.HANDLE
    kern.GetExitCodeProcess.argtypes = (wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD))
    kern.CloseHandle.argtypes = (wintypes.HANDLE,)
    griff = kern.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not griff:
        return False
    try:
        code = wintypes.DWORD()
        return bool(kern.GetExitCodeProcess(griff, ctypes.byref(code))) and code.value == 259  # STILL_ACTIVE
    finally:
        kern.CloseHandle(griff)


def _lebt(lauf):
    """True, solange der Lauf noch ein Ergebnis bringen kann."""
    if not lauf or time.time() - lauf.get("beginn", 0) > ALT_S:
        return False
    try:
        if os.name == "nt":
            return _laeuft_windows(int(lauf["pid"]))
        os.kill(lauf["pid"], 0)
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        return False
    return True


def _starten(wurzel, name, befehl, code_stand):
    """Startet den Befehl für sich, über dieses Modul: Es schreibt am Ende Ausgabe und Exit-Code auf, je Lauf in eine
    eigene Datei; so kommt ein überholter Lauf, der später fertig wird, dem neuen nicht in die Quere."""
    ordner = _ordner(wurzel)
    ordner.mkdir(parents=True, exist_ok=True)
    for alt in ordner.glob(f"{name}-*.fertig"):
        alt.unlink(missing_ok=True)
    nummer = f"{time.time_ns()}"
    weg = {"start_new_session": True} if os.name != "nt" else {
        "creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP}
    p = subprocess.Popen([sys.executable, "-B", str(Path(__file__).resolve()), str(ordner / f"{name}-{nummer}.fertig"),
                          *befehl], cwd=wurzel, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL, **weg)
    lauf = {"nummer": nummer, "pid": p.pid, "beginn": time.time(), "stand": code_stand}
    _schreib(ordner / f"{name}.json", lauf)
    return lauf, p


def fahre(wurzel, name, befehl, warte_s=None):
    """(Exit-Code, stdout, stderr) des Laufs, oder (7, Satz, ""), solange er noch läuft. Ein Lauf desselben Namens, der
    schon läuft oder fertig auf seinen Leser wartet, gilt weiter, wenn der Code noch derselbe ist."""
    ordner, bis = _ordner(wurzel), time.monotonic() + (WARTE_S if warte_s is None else warte_s)
    merk, jetzt, kind = ordner / f"{name}.json", stand(wurzel), None

    def fertig(lauf):
        return ordner / f"{name}-{lauf.get('nummer')}.fertig"

    lauf = _lies(merk)
    if lauf.get("stand") != jetzt or not (_lebt(lauf) or _lies(fertig(lauf))):
        lauf, kind = _starten(wurzel, name, befehl, jetzt)
    while True:
        lebt = _lebt(lauf) if kind is None else kind.poll() is None
        e = _lies(fertig(lauf))  # erst nach lebt: Zwischen beiden kann er fertig werden
        if e or not lebt:
            merk.unlink(missing_ok=True)
            fertig(lauf).unlink(missing_ok=True)
            ohne = f"werkbank: {name}: der Lauf endete ohne Ergebnis"
            return (e["code"], e["aus"], e["fehler"]) if e else (1, "", ohne)
        if time.monotonic() >= bis:
            return 7, NOCH.format(s=max(1, round(time.time() - lauf["beginn"]))), ""
        time.sleep(0.2)


def im_terminal():
    return sys.stdout.isatty()


def verb(wurzel, name, tun, ganz=False):
    """Ein Verb der Werkbank, das länger brauchen kann: im Terminal des Menschen und mit ganz (so fährt es der Lauf
    selbst) in einem Stück, tun(); sonst über fahre. Liefert den Exit-Code."""
    if ganz or im_terminal():
        return tun()
    werkbank = Path(__file__).resolve().with_name("werkbank.py")
    code, aus, fehler = fahre(wurzel, name, [sys.executable, "-B", str(werkbank), name, "--ganz"])
    print(aus, end="" if aus.endswith("\n") else "\n" if aus else "")
    if fehler:
        print(fehler, end="" if fehler.endswith("\n") else "\n", file=sys.stderr)
    return code


def _lauf(ziel, *befehl):
    r = subprocess.run(befehl, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", check=False)
    _schreib(Path(ziel), {"code": r.returncode, "aus": r.stdout, "fehler": r.stderr})


if __name__ == "__main__":
    _lauf(*sys.argv[1:])
