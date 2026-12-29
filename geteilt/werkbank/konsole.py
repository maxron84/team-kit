"""Die Konsole unter Windows (Skizze H, Welle S114, Kit-BL-387): was tmux dem Berater unter Linux gibt.

Unter Linux läuft der Berater in tmux, und der Hook für Cline tippt dort seinen Befehl, wenn er ausgegangen ist
(berater_terminal, cline_hook). Unter Windows gibt es kein tmux. Hinter jedem Terminal, dem in VS Code, dem Windows
Terminal und dem alten Fenster, steht aber eine Konsole, und ein Programm desselben Nutzers kann Tasten in ihre Eingabe
legen: Sie stehen im Terminal, als hätte der Mensch sie getippt. So startet auch hier nichts im Hintergrund, und kein
Fenster geht auf (Entscheid des Owners in Kit-BL-451).

- eigene_shell: die Shell, in deren Terminal dieser Prozess läuft, und wann sie begann. Beides merkt sich der Berater
  beim Start (berater_terminal.merken); die Zeit, weil Windows die Nummer eines beendeten Prozesses wieder vergibt.
- frei: ob diese Shell noch da ist und gerade nichts in ihr läuft.
- tippen: Text und Enter in ihre Konsole, aus einem eigenen Prozess. Wer sich an eine fremde Konsole hängt, verliert
  nämlich seine eigene.
"""
import os
import subprocess
import sys
from pathlib import Path

import kitpfade

SHELLS = frozenset({"pwsh.exe", "powershell.exe", "cmd.exe", "bash.exe"})
FENSTER = frozenset({"conhost.exe", "openconsole.exe"})  # gehören zur Konsole selbst, nicht zu dem, was in ihr läuft
LAEUFT = 259  # STILL_ACTIVE


def _kern():
    """kernel32 mit den Aufrufen, die hier gebraucht werden, und den Strukturen dazu."""
    import ctypes
    from ctypes import wintypes as w
    kern = ctypes.WinDLL("kernel32", use_last_error=True)
    kern.OpenProcess.argtypes, kern.OpenProcess.restype = (w.DWORD, w.BOOL, w.DWORD), w.HANDLE
    kern.GetExitCodeProcess.argtypes = (w.HANDLE, ctypes.POINTER(w.DWORD))
    kern.GetProcessTimes.argtypes = (w.HANDLE, *[ctypes.POINTER(ctypes.c_ulonglong)] * 4)
    kern.CreateToolhelp32Snapshot.argtypes, kern.CreateToolhelp32Snapshot.restype = (w.DWORD, w.DWORD), w.HANDLE
    kern.Process32FirstW.argtypes = kern.Process32NextW.argtypes = (w.HANDLE, ctypes.c_void_p)
    kern.GetConsoleProcessList.argtypes = (ctypes.POINTER(w.DWORD), w.DWORD)
    kern.AttachConsole.argtypes = (w.DWORD,)
    kern.CreateFileW.argtypes = (w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_void_p, w.DWORD, w.DWORD, w.HANDLE)
    kern.CreateFileW.restype = w.HANDLE
    kern.WriteConsoleInputW.argtypes = (w.HANDLE, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD))
    kern.CloseHandle.argtypes = (w.HANDLE,)
    return ctypes, w, kern


def prozesse():
    """Alle Prozesse als {Nummer: (Nummer des Elternprozesses, Name der Datei in Kleinbuchstaben)}."""
    ctypes, w, kern = _kern()

    class Eintrag(ctypes.Structure):  # PROCESSENTRY32W
        _fields_ = [("groesse", w.DWORD), ("_nutzung", w.DWORD), ("nummer", w.DWORD), ("_heap", ctypes.c_size_t),
                    ("_modul", w.DWORD), ("_faeden", w.DWORD), ("eltern", w.DWORD), ("_vorrang", w.LONG),
                    ("_schalter", w.DWORD), ("name", w.WCHAR * 260)]

    bild = kern.CreateToolhelp32Snapshot(2, 0)  # TH32CS_SNAPPROCESS
    alle, eintrag = {}, Eintrag()
    eintrag.groesse = ctypes.sizeof(Eintrag)
    weiter = kern.Process32FirstW(bild, ctypes.byref(eintrag))
    while weiter:
        alle[eintrag.nummer] = (eintrag.eltern, eintrag.name.lower())
        weiter = kern.Process32NextW(bild, ctypes.byref(eintrag))
    kern.CloseHandle(bild)
    return alle


def beginn(nummer):
    """Wann der Prozess begann (in Einheiten von 100 ns seit 1601); None, wenn er nicht läuft."""
    ctypes, w, kern = _kern()
    griff = kern.OpenProcess(0x1000, False, nummer)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not griff:
        return None
    try:
        code, zeiten = w.DWORD(), [ctypes.c_ulonglong() for _ in range(4)]
        if not kern.GetExitCodeProcess(griff, ctypes.byref(code)) or code.value != LAEUFT:
            return None
        return zeiten[0].value if kern.GetProcessTimes(griff, *map(ctypes.byref, zeiten)) else None
    finally:
        kern.CloseHandle(griff)


def _an_dieser_konsole():
    """Die Nummern aller Prozesse, die an derselben Konsole hängen wie dieser; ohne Konsole leer."""
    ctypes, w, kern = _kern()
    platz = 64
    while True:
        liste = (w.DWORD * platz)()
        anzahl = kern.GetConsoleProcessList(liste, platz)
        if anzahl <= platz:
            return set(liste[:anzahl])
        platz = anzahl


def eigene_shell():
    """(Nummer, Beginn) der Shell, in deren Terminal dieser Prozess läuft: der nächste Vorfahr, der eine Shell ist und
    an derselben Konsole hängt. None, wenn es keine gibt."""
    alle, konsole = prozesse(), _an_dieser_konsole()
    nummer, juenger = os.getpid(), beginn(os.getpid())
    while nummer in alle:
        nummer = alle[nummer][0]
        seit = beginn(nummer)
        if seit is None or seit > juenger:  # der Elternprozess ist weg, seine Nummer trägt höchstens ein anderer
            return None
        if nummer in konsole and nummer in alle and alle[nummer][1] in SHELLS:
            return nummer, seit
        juenger = seit
    return None


def kinder(nummer):
    """Was in der Shell gerade läuft: ihre Kinder ohne das Fenster der Konsole; None, wenn sie selbst nicht läuft."""
    seit = beginn(nummer)
    if seit is None:
        return None
    return [n for n, (eltern, name) in prozesse().items()
            if eltern == nummer and name not in FENSTER and (beginn(n) or 0) >= seit]


def frei(nummer, seit):
    """Ist es noch dieselbe Shell, und läuft nichts in ihr?"""
    return beginn(nummer) == seit and kinder(nummer) == []


def tippen(nummer, text):
    """Tippt text und Enter in die Konsole der Shell nummer, wie der Mensch von Hand; True, wenn es ankam."""
    try:
        r = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), str(nummer), text],
                           stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
                           creationflags=subprocess.DETACHED_PROCESS)
    except (OSError, subprocess.SubprocessError):
        return False
    return r.returncode == 0


def _hinein(nummer, text):
    """Hängt diesen Prozess an die Konsole von nummer und legt jede Taste von text und Enter in ihre Eingabe."""
    ctypes, w, kern = _kern()
    tasten = ctypes.WinDLL("user32")
    tasten.VkKeyScanW.argtypes, tasten.VkKeyScanW.restype = (w.WCHAR,), ctypes.c_short

    class Satz(ctypes.Structure):  # INPUT_RECORD mit einem KEY_EVENT_RECORD
        _fields_ = [("art", w.WORD), ("gedrueckt", w.BOOL), ("mal", w.WORD), ("taste", w.WORD), ("ort", w.WORD),
                    ("zeichen", w.WCHAR), ("dazu", w.DWORD)]

    if not kern.AttachConsole(nummer):
        return 1
    eingabe = kern.CreateFileW("CONIN$", 0xC0000000, 3, None, 3, 0, None)  # lesen und schreiben, geteilt, vorhanden
    if eingabe in (None, w.HANDLE(-1).value):
        return 1
    saetze = []
    for zeichen in text + "\r":
        lage = 0x0D if zeichen == "\r" else tasten.VkKeyScanW(zeichen)  # die Taste, im höheren Byte Umschalt und AltGr
        taste, mit = (lage & 0xFF, lage >> 8) if lage != -1 else (0, 0)
        dazu = (0x10 if mit & 1 else 0) | (0x08 if mit & 2 else 0) | (0x01 if mit & 4 else 0)
        ort = tasten.MapVirtualKeyW(taste, 0)
        saetze += [Satz(1, gedrueckt, 1, taste, ort, zeichen, dazu) for gedrueckt in (True, False)]
    geschrieben = w.DWORD()
    ok = kern.WriteConsoleInputW(eingabe, (Satz * len(saetze))(*saetze), len(saetze), ctypes.byref(geschrieben))
    kern.CloseHandle(eingabe)
    return 0 if ok and geschrieben.value == len(saetze) else 1


if __name__ == "__main__":
    kitpfade.ausgabe_utf8()
    sys.exit(_hinein(int(sys.argv[1]), sys.argv[2]))
