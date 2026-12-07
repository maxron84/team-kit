"""Last für Prozessor, Arbeitsspeicher und Platte (K27, BL-35), nur mit der Standardbibliothek: je Kern ein Prozess,
der rechnet oder Speicher füllt und prüft; jeder meldet je Abschnitt, wie viel er geschafft hat, und jeden Fehler."""
import hashlib
import multiprocessing
import os
import queue
import sys
import tempfile
import time

ABSCHNITT_S = 5
RUNDEN = 20000
SAAT = b"werkbank-stresstest"
BLOCK = 1 << 24
ANTEIL = 0.5
PLATTE_BYTES = 1 << 30


def kette(runden=RUNDEN, saat=SAAT):
    """sha256 runden-mal hintereinander, ab saat; auf jedem Kern muss dasselbe herauskommen."""
    wert = saat
    for _ in range(runden):
        wert = hashlib.sha256(wert).digest()
    return wert


def _rechnen(sekunden, soll, schlange):
    """Rechnet Ketten, bis sekunden ab dem Start dieses Prozesses um sind; meldet je ABSCHNITT_S Sekunden (art, von,
    bis, menge, fehler) mit menge in Ketten; ein Fehler ist eine Kette, die nicht soll ergibt."""
    ende = time.time() + sekunden
    von, menge, fehler = time.time(), 0, 0
    while time.time() < ende:
        if kette() != soll:
            fehler += 1
        menge += 1
        jetzt = time.time()
        if jetzt - von >= ABSCHNITT_S:
            schlange.put(("rechnen", von, jetzt, menge, fehler))
            von, menge, fehler = jetzt, 0, 0
    if menge:
        schlange.put(("rechnen", von, time.time(), menge, fehler))


def _speicher(sekunden, groesse, schlange):
    """Füllt groesse Bytes in Blöcken zu BLOCK je Runde mit einem neuen Muster und vergleicht jeden Block, bis sekunden
    ab dem Start dieses Prozesses um sind; meldet je Runde (art, von, bis, menge, fehler) mit menge in Byte
    (geschrieben und gelesen) und fehler in Blöcken, die nicht dem Muster gleichen."""
    ende = time.time() + sekunden
    stuecke = [bytearray(BLOCK) for _ in range(max(1, groesse // BLOCK))]
    runde = 0
    while time.time() < ende:
        runde += 1
        muster = bytes([runde % 251 + 1]) * BLOCK
        von = time.time()
        for s in stuecke:
            s[:] = muster
        fehler = sum(1 for s in stuecke if s != muster)
        schlange.put(("speicher", von, time.time(), 2 * BLOCK * len(stuecke), fehler))


def frei_bytes():
    """Freier Arbeitsspeicher in Byte: unter Windows über GlobalMemoryStatusEx, sonst MemAvailable aus /proc/meminfo;
    None, wenn nichts lesbar ist."""
    if sys.platform == "win32":
        import ctypes

        class _Stand(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]

        stand = _Stand()
        stand.dwLength = ctypes.sizeof(_Stand)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stand)):
            return None
        return stand.ullAvailPhys
    try:
        with open("/proc/meminfo", encoding="ascii") as f:
            for zeile in f:
                if zeile.startswith("MemAvailable:"):
                    return int(zeile.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return None


def last(sekunden, rechner=0, fueller=0, je_fueller=None):
    """Startet rechner Prozesse mit _rechnen und fueller Prozesse mit _speicher, je für sekunden ab ihrem Start; ohne
    je_fueller füllen die fueller zusammen ANTEIL des freien Arbeitsspeichers (frei_bytes, ohne Wert 1 GiB). Liefert
    die Meldungen aller Prozesse als Liste von dict (art, von, bis, menge, fehler); ein Prozess, der mit einem Code
    ungleich 0 endet, meldet art absturz mit fehler 1."""
    ctx = multiprocessing.get_context("spawn")
    schlange = ctx.Queue()
    if je_fueller is None:
        je_fueller = int((frei_bytes() or (1 << 30)) * ANTEIL / fueller) if fueller else 0
    soll = kette()
    prozesse = [ctx.Process(target=_rechnen, args=(sekunden, soll, schlange), daemon=True) for _ in range(rechner)]
    prozesse += [ctx.Process(target=_speicher, args=(sekunden, je_fueller, schlange), daemon=True)
                 for _ in range(fueller)]
    for p in prozesse:
        p.start()
    meldungen = []
    try:
        while any(p.is_alive() for p in prozesse) or not schlange.empty():
            try:
                art, von, bis, menge, fehler = schlange.get(timeout=1)
            except queue.Empty:
                continue
            meldungen.append({"art": art, "von": von, "bis": bis, "menge": menge, "fehler": fehler})
    finally:
        for p in prozesse:
            if p.is_alive():
                p.terminate()
            p.join(timeout=10)
    jetzt = time.time()
    for p in prozesse:
        if p.exitcode:
            meldungen.append({"art": "absturz", "von": jetzt, "bis": jetzt, "menge": 0, "fehler": 1})
    return meldungen


def platte(sekunden, ordner=None, groesse=PLATTE_BYTES):
    """Schreibt groesse Bytes in Blöcken zu BLOCK in eine neue Datei im Temp-Ordner (oder in ordner), wartet mit
    os.fsync, bis alles auf der Platte ist, und liest die Datei, bis sekunden um sind, mindestens einmal; jeder
    gelesene Block muss dem geschriebenen gleichen. Die Datei ist danach weg, auch nach einem Fehler. Liefert
    (schreiben, lesen, fehler): Byte je Sekunde, Lesen meist aus dem Zwischenspeicher, und eine Liste von Text."""
    ende = time.monotonic() + sekunden
    try:
        griff, name = tempfile.mkstemp(prefix="werkbank-platte-", dir=ordner)
    except OSError as grund:
        return 0.0, 0.0, [f"Platte: {grund}"]
    schreiben, lesen, fehler = 0.0, 0.0, []
    try:
        os.close(griff)
        zufall = os.urandom(BLOCK)
        anzahl = max(1, groesse // BLOCK)
        start = time.monotonic()
        with open(name, "wb", buffering=0) as f:
            for k in range(anzahl):
                f.write(k.to_bytes(8, "little") + zufall[8:])
            os.fsync(f.fileno())
        schreiben = anzahl * BLOCK / max(time.monotonic() - start, 1e-6)
        gelesen, start = 0, time.monotonic()
        while not fehler:
            with open(name, "rb", buffering=0) as f:
                for k in range(anzahl):
                    if f.read(BLOCK) != k.to_bytes(8, "little") + zufall[8:]:
                        fehler.append(f"Block {k} gelesen anders als geschrieben")
                    gelesen += BLOCK
            if time.monotonic() >= ende:
                break
        lesen = gelesen / max(time.monotonic() - start, 1e-6)
    except OSError as grund:
        fehler.append(f"Platte: {grund}")
    finally:
        try:
            os.unlink(name)
        except OSError as grund:
            fehler.append(f"Datei nicht gelöscht: {name}: {grund}")
    return schreiben, lesen, fehler
