#!/usr/bin/env python3
# Bahn: beide | Gegenstueck: keines (geteiltes Werkzeug, von beiden Bahnen aus aufrufbar)
"""smoke_warten.py — der Zwei-Schritt-Weg fuer eine Suite, die laenger laeuft
als die Hoechstfrist des Agenten-Werkzeugs (Kit-BL-273, Kit-BL-281).

DIE LAGE
    Die Vordergrund-Regel (Kit-BL-201) sagt: den Smoke-Test im VORDERGRUND
    fahren und das Zeitlimit des Werkzeugs auf TEAM_SMOKE_TEST_TIMEOUT stellen.
    Die Frist des Werkzeugs ist aber eine OBERGRENZE (im Feld 600 000 ms), und
    darueber schiebt das Werkzeug den Befehl SELBST in den Hintergrund — genau
    der vierte Ausgang, vor dem die Regel warnt. Gemessen: 417 bis 947 s auf
    praktisch demselben Stand, vier von sieben Laeufen ueber der Grenze.

    Der Ausweg, den ein Feld seit einem halben Jahr ohne vierten Ausgang
    faehrt, hat zwei Schritte — und der zweite ist der, an dem es im Feld
    trotzdem schiefging: Frank schob die WARTESCHLEIFE ebenfalls in den
    Hintergrund und wartete auf deren Benachrichtigung (2,01 USD fuer nichts).
    Nur der Testlauf gehoert in den Hintergrund; der Warteruf laeuft im
    Vordergrund, und sein Exit-Code wird gelesen.

AUFRUF
    smoke_warten.py start [--befehl CMD]
        Startet den Smoke-Test (Default: TEAM_SMOKE_TEST) abgekoppelt im
        Hintergrund. Ausgabe nach .team-logs/smoke-<id>.log, Exit-Code nach
        .team-logs/smoke-<id>.rc, sobald er fertig ist. Druckt die <id> als
        ERSTE Zeile auf stdout — sie gehoert an `warten`. Laeuft schon eine
        Suite dieses Projekts, startet es keine zweite daneben: Exit 2 mit
        Kennung und Startzeit der laufenden (Kit-BL-359).
    smoke_warten.py warten [--max SEK] [<id>]
        Wartet im VORDERGRUND bis zu SEK Sekunden (Default 540 — unter der
        ueblichen Werkzeugfrist von 600 s) auf das Ende des genannten Laufs.
        Fertig: druckt das Ende der Ausgabe und endet mit dem Exit-Code des
        Smoke-Tests. Laeuft noch: endet mit 75 — dann `warten` erneut im
        Vordergrund aufrufen. Ohne <id> nimmt es den juengsten Lauf im
        eigenen Namensformat (Kit-BL-346), in einer Sitzung der Agenten-CLI
        (CLAUDE_CODE_SESSION_ID) nur einen dieser Sitzung (Kit-BL-359).
    smoke_warten.py dauer
        Druckt, wie viele Sekunden der juengste abgeschlossene Lauf dauerte;
        gibt es keinen, nichts (Kit-BL-360). Exit 0.
    smoke_warten.py umgebung [--befehl CMD]
        Prueft, ob der Smoke-Test in dieser Umgebung ueberhaupt laufen KANN
        (Kit-BL-320): Traegt er pytest-xdist-Optionen (-n, --dist …), muss
        pytest-xdist im Interpreter des Befehls liegen — sonst bricht pytest
        am Kommandozeilenparser ab, und das sieht aus wie ein roter Baum.
        Die Optionen zaehlen auch, wenn pytest sie aus den addopts seiner
        Konfigurationsdatei oder aus PYTEST_ADDOPTS nimmt (Kit-BL-363).
    smoke_warten.py ordner --befehl CMD [--projekt PFAD] [--test-ordner NAME]
        Fuer den Installer: Nennt der Aufruf von pytest einen Ordner, und gibt
        es ihn (Kit-BL-424)? Exit 0 = ja oder nicht zu beurteilen, 3 = nein,
        mit dem Befund und einem Vorschlag.
        Exit 3 = Befund (Text auf stdout), 0 = kein Befund ODER nicht
        feststellbar. Im Zweifel wird nichts behauptet; kann dieses Python
        eine Konfigurationsdatei nicht lesen, steht bei Exit 0 ein Hinweis
        auf stdout, der mit "Hinweis:" beginnt.

Exit 75 heisst immer "laeuft noch", nie "rot". 2 = Bedienfehler.
"""
import configparser
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import tomllib as _toml
except ImportError:  # Python vor 3.11 — pytest bringt dort tomli mit
    try:
        import tomli as _toml
    except ImportError:
        _toml = None

for _strom in (sys.stdout, sys.stderr):
    try:
        _strom.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

ORDNER = Path(".team-logs")
LAEUFT_NOCH = 75

# Kit-BL-346: Das eigene Namensformat. Die Kennung ist die Startzeit, und in
# diesem Format ist die Namensordnung die Zeitordnung. Ein fremdes
# `smoke-*.log` (im Feld `smoke-stufe158-…`) sortiert hinter jede eigene
# Kennung und hielt `warten` ohne Kennung fuer immer bei 75. Die
# Aenderungszeit taugt als Ordnung nicht: Ein fremdes Log kann juenger sein.
KENNUNG_FORMAT = "%Y%m%d-%H%M%S-%f"
EIGENES_LOG = re.compile(r"^smoke-(\d{8}-\d{6}-\d{6})\.log$")

# Kit-BL-359: Die Agenten-CLI setzt jeder Sitzung ihre Kennung in diese
# Variable — auch der headless Sitzung einer Rolle, fuer deren Werkzeug.
SITZUNG = "CLAUDE_CODE_SESSION_ID"


def _fuer_die_shell(befehl, betriebssystem=None):
    """Kit-BL-345: Der Befehl, wie `_lauf` ihn der Shell gibt.

    Unter Windows heisst `shell=True` `cmd.exe /c` — und cmd.exe liest einen
    Schraegstrich im UNGEQUOTETEN Programmnamen als Schalter:
    `.venv/Scripts/python.exe -m pytest` endet mit "'.venv' is not recognized
    …", Exit 1, ohne dass ein Test lief. Git Bash und PowerShell fahren
    dieselbe Zeile, deshalb fiel es nirgends sonst auf.

    Eng geschnitten: nur unter Windows, nur das erste Wort, nur ungequotet und
    mit Schraegstrich — es wird mit Rueckstrichen geschrieben. Alles andere
    bleibt Zeichen fuer Zeichen, wie es war. Gearbeitet wird am Rohtext, nicht
    an `_teile`: Das entfernt Anfuehrungszeichen, und ein gequoteter Pfad muss
    unberuehrt bleiben. `shell=True` bleibt — TEAM_SMOKE_TEST darf
    Shell-Syntax tragen.

    Das Betriebssystem ist ein Parameter, damit der Kern ueberall pruefbar
    ist."""
    if (betriebssystem or os.name) != "nt":
        return befehl
    treffer = re.match(r"(\s*)(\S+)(.*)\Z", befehl, re.S)
    if not treffer:
        return befehl
    vorne, wort, rest = treffer.groups()
    if "/" not in wort or '"' in wort or "'" in wort:
        return befehl
    return vorne + wort.replace("/", "\\") + rest


def _lauf(log, rc_datei, befehl):
    """Der abgekoppelte Teil: Befehl fahren, Exit-Code ablegen."""
    with open(log, "w", encoding="utf-8", errors="replace") as aus:
        try:
            ergebnis = subprocess.run(_fuer_die_shell(befehl), shell=True,
                                      stdout=aus, stderr=subprocess.STDOUT)
            code = ergebnis.returncode
        except OSError as exc:
            aus.write(f"\n[smoke_warten] Start gescheitert: {exc}\n")
            code = 127
    tmp = Path(str(rc_datei) + ".tmp")
    tmp.write_text(f"{code}\n", encoding="utf-8")
    os.replace(tmp, rc_datei)
    return 0


# --- Kit-BL-359: wer einen Lauf gestartet hat, und ob er noch laeuft ---------
#
# Neben `smoke-<id>.log` legt `start` eine Begleitdatei `smoke-<id>.lauf` ab:
# die Sitzung der Agenten-CLI, aus der gestartet wurde, und die PID des
# abgekoppelten Kindes. Die Endung ist mit Absicht nicht `.json` — die
# Kostenwerkzeuge lesen jedes `.team-logs/*.json` als Rollenlog.

def _sitzung():
    return os.environ.get(SITZUNG, "").strip()


def _begleitdatei(kennung):
    return ORDNER / f"smoke-{kennung}.lauf"


def _begleitung_schreiben(kennung, pid):
    ziel = _begleitdatei(kennung)
    tmp = Path(str(ziel) + ".tmp")
    tmp.write_text(f"sitzung={_sitzung()}\npid={pid if pid else ''}\n",
                   encoding="utf-8")
    os.replace(tmp, ziel)


def _begleitung(kennung):
    werte = {}
    try:
        text = _begleitdatei(kennung).read_text(encoding="utf-8")
    except OSError:
        return werte
    for zeile in text.splitlines():
        name, gleich, wert = zeile.partition("=")
        if gleich:
            werte[name.strip()] = wert.strip()
    return werte


def _lebt_windows(pid):
    """Ueber das Prozesshandle. Nicht `os.kill(pid, 0)`: Unter Windows ist
    Signal 0 CTRL_C_EVENT — der Aufruf schickte ein Strg+C, statt zu pruefen."""
    import ctypes
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL,
                                     wintypes.DWORD)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.GetExitCodeProcess.argtypes = (wintypes.HANDLE,
                                            ctypes.POINTER(wintypes.DWORD))
    kernel32.GetExitCodeProcess.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel32.CloseHandle.restype = wintypes.BOOL
    abfrage = 0x1000        # PROCESS_QUERY_LIMITED_INFORMATION
    noch_aktiv = 259        # STILL_ACTIVE
    griff = kernel32.OpenProcess(abfrage, False, pid)
    if not griff:
        # ERROR_ACCESS_DENIED: Es gibt ihn, nur nicht fuer uns — kein Kind
        # dieses Werkzeugs (das liefe unter demselben Konto).
        return False
    try:
        code = wintypes.DWORD()
        if not kernel32.GetExitCodeProcess(griff, ctypes.byref(code)):
            return False
        return code.value == noch_aktiv
    finally:
        kernel32.CloseHandle(griff)


def _lebt(pid, kennung=None, betriebssystem=None):
    """Laeuft das Kind mit dieser PID noch? Im Zweifel nein: Ein Lauf, den
    niemand mehr faehrt, darf `start` nicht fuer immer sperren."""
    if not pid:
        return False
    if (betriebssystem or os.name) == "nt":
        try:
            return _lebt_windows(pid)
        except (OSError, AttributeError, ValueError):
            return False
    try:
        os.kill(pid, 0)
    except OSError:
        # ProcessLookupError: tot. PermissionError: die PID gehoert jetzt
        # einem fremden Konto — unser Kind ist es nicht.
        return False
    # Eine PID wird neu vergeben. Wo es /proc gibt, sagt die Kommandozeile,
    # ob es noch unser Kind ist.
    try:
        befehl = Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return True
    if not befehl:
        # Leer ist sie bei einem beendeten, noch nicht abgeholten Kind — und
        # einen Augenblick lang mitten im Start (gemessen: direkt nach Popen).
        # Der Zustand in /proc/<pid>/stat trennt beides.
        try:
            stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8",
                                                       errors="replace")
            zustand = stat.rsplit(")", 1)[1].split()[0]
        except (OSError, IndexError):
            return False
        return zustand not in ("Z", "X", "x")
    return b"_lauf" in befehl and (kennung is None
                                   or kennung.encode() in befehl)


def _eigene_laeufe():
    """Kennungen der Laeufe im eigenen Namensformat, aelteste zuerst."""
    kennungen = []
    for pfad in ORDNER.glob("smoke-*.log"):
        treffer = EIGENES_LOG.match(pfad.name)
        if treffer:
            kennungen.append(treffer.group(1))
    return sorted(kennungen)


def _laufender():
    """Die Kennung eines Laufs, der gerade laeuft: Log ohne .rc, und sein
    Kind lebt. Ein Log ohne .rc, dessen Kind tot ist, ist abgebrochen."""
    for kennung in reversed(_eigene_laeufe()):
        if (ORDNER / f"smoke-{kennung}.rc").exists():
            continue
        pid = _begleitung(kennung).get("pid", "")
        if pid.isdigit() and _lebt(int(pid), kennung):
            return kennung
    return None


def _startzeit(kennung):
    try:
        return datetime.strptime(kennung, KENNUNG_FORMAT).strftime(
            "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return "unbekannt"


def start(befehl):
    if not befehl:
        print("Fehler: kein Smoke-Test bekannt (TEAM_SMOKE_TEST ist leer, "
              "--befehl fehlt).", file=sys.stderr)
        return 2
    ORDNER.mkdir(exist_ok=True)
    laufend = _laufender()
    if laufend:
        # Kit-BL-359: Im Feld schob das Werkzeug einen Vordergrundlauf nach
        # zehn Minuten in den Hintergrund, und eine Minute spaeter stand mit
        # `start` eine zweite Suite daneben — zweimal. Zwei Suiten
        # nebeneinander verfaelschen Ergebnis und Zeiten (Kit-BL-207).
        print(f"Fehler: Es laeuft schon eine Suite dieses Projekts — Kennung "
              f"{laufend}, gestartet {_startzeit(laufend)}. Kein zweiter Lauf "
              f"daneben (Kit-BL-359, Kit-BL-207). Warte mit `smoke_warten.py "
              f"warten {laufend}`, bis sie endet, und starte dann neu — ihr "
              f"Ergebnis gilt dem Stand, auf dem sie gestartet wurde.",
              file=sys.stderr)
        return 2
    kennung = datetime.now().strftime(KENNUNG_FORMAT)
    log = ORDNER / f"smoke-{kennung}.log"
    rc_datei = ORDNER / f"smoke-{kennung}.rc"
    # Kit-BL-322: Die Logdatei ist das Zeichen "dieser Lauf existiert", und
    # sie entsteht HIER, bevor das Kind startet. Vorher legte erst das
    # abgekoppelte Kind sie an — ein sofortiges `warten` fand dann keinen
    # Lauf und riet "zuerst start". Unter Windows ist das python.exe eines
    # venv ein Starter, der den Basis-Interpreter als weiteren Prozess
    # startet; dort ging der Wettlauf zuverlaessig verloren. Ein zweites
    # `start` auf diesen Rat haette zwei Suiten nebeneinander gestellt (Kit-BL-207).
    log.write_text("", encoding="utf-8")
    argv = [sys.executable, os.path.abspath(__file__), "_lauf", str(log),
            str(rc_datei), befehl]
    optionen = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL, close_fds=True)
    if os.name == "nt":
        optionen["creationflags"] = (subprocess.CREATE_NEW_PROCESS_GROUP
                                     | subprocess.DETACHED_PROCESS)
    else:
        optionen["start_new_session"] = True
    kind = subprocess.Popen(argv, **optionen)
    _begleitung_schreiben(kennung, getattr(kind, "pid", None))
    print(kennung)
    print(f"[smoke_warten] Smoke-Test laeuft im Hintergrund: {befehl}",
          file=sys.stderr)
    print(f"[smoke_warten] Jetzt IM VORDERGRUND: smoke_warten.py warten "
          f"{kennung} (so oft, bis es nicht mehr mit {LAEUFT_NOCH} endet).",
          file=sys.stderr)
    return 0


def _juengster():
    """Der Lauf fuer `warten` ohne Kennung: der juengste im eigenen Format
    (Kit-BL-346) — in einer Sitzung der Agenten-CLI der juengste DIESER
    Sitzung (Kit-BL-359). Im Feld rief Frank `warten`, ohne vorher `start`
    gerufen zu haben, bekam das Gruen aus Ralphs letzter Stufe — vor seiner
    Aenderung — und committete darauf."""
    kennungen = _eigene_laeufe()
    sitzung = _sitzung()
    if sitzung:
        kennungen = [k for k in kennungen
                     if _begleitung(k).get("sitzung") == sitzung]
    return kennungen[-1] if kennungen else None


def warten(kennung, maximal):
    if not kennung:
        kennung = _juengster()
    if not kennung:
        if _sitzung():
            print("Fehler: kein Lauf dieser Sitzung — zuerst "
                  "`smoke_warten.py start` (Kit-BL-359).", file=sys.stderr)
        else:
            print("Fehler: kein Smoke-Lauf gefunden — zuerst "
                  "`smoke_warten.py start`.", file=sys.stderr)
        return 2
    log = ORDNER / f"smoke-{kennung}.log"
    rc_datei = ORDNER / f"smoke-{kennung}.rc"
    if not log.exists():
        print(f"Fehler: kein Lauf mit der Kennung {kennung}.", file=sys.stderr)
        return 2
    frist = time.monotonic() + maximal
    while not rc_datei.exists():
        if time.monotonic() >= frist:
            print(f"[smoke_warten] Laeuft noch ({kennung}) — `warten` erneut "
                  f"IM VORDERGRUND aufrufen (Exit {LAEUFT_NOCH} heisst nicht "
                  f"rot).", file=sys.stderr)
            return LAEUFT_NOCH
        time.sleep(1)
    code = int(rc_datei.read_text(encoding="utf-8").strip() or "1")
    zeilen = log.read_text(encoding="utf-8", errors="replace").splitlines()
    for z in zeilen[-40:]:
        print(z)
    print(f"[smoke_warten] Fertig: Exit {code} ({'gruen' if code == 0 else 'ROT'}).",
          file=sys.stderr)
    return code


def dauer():
    """Kit-BL-360: Wie lange lief die Suite zuletzt? Die Sekunden des
    juengsten ABGESCHLOSSENEN eigenen Laufs — kein Lauf: nichts.

    Der Start steckt in der Kennung, das Ende in der Aenderungszeit der .rc.
    Die Aenderungszeit des Logs ist nicht der Start: `_lauf` schreibt hinein,
    bis der Lauf endet. Laeufe im Vordergrund hinterlassen keine Dauer; dann
    sagt der Prompt "unbekannt", und es wird nichts geschaetzt."""
    for kennung in reversed(_eigene_laeufe()):
        try:
            ende = (ORDNER / f"smoke-{kennung}.rc").stat().st_mtime
            beginn = datetime.strptime(kennung, KENNUNG_FORMAT).timestamp()
        except (OSError, ValueError):
            continue
        if ende >= beginn:
            print(int(round(ende - beginn)))
        return 0
    return 0


# --- Kit-BL-320: Kann der Befehl hier ueberhaupt laufen? ---------------------
#
# Traegt der Smoke-Test xdist-Optionen und fehlt pytest-xdist im Interpreter,
# bricht pytest schon am Parser ab (`unrecognized arguments: -n`). Die
# Selbstpruefung des vierten Ausgangs meldete daraufhin "ROT, auch der zweite
# Lauf war rot — kein Flackern" und schickte den Menschen in den
# Produktivcode. Im Feld hat ein Projekt die Pruefung dreimal lokal
# nachgetragen, und jedes Update hat sie wieder entfernt — sie gehoert an den
# zentralen Aufrufer.
#
# Geprueft wird IM INTERPRETER des Befehls, nicht ueber `pytest --version`:
# `pytest -n 0 --version` endet auch OHNE xdist mit 0 (gemessen) — die
# Versionsabfrage kommt vor dem Parser, der am Feldfall scheitert.
XDIST_OPTION = re.compile(r"^(?:-n\S*|--numprocesses(?:=.*)?|--dist(?:=.*)?"
                          r"|--maxprocesses(?:=.*)?)$")
XDIST_FEHLT = 3
_PROBE = ("import importlib.util, sys; "
          "sys.exit(0 if importlib.util.find_spec('xdist') else 3)")


def _teile(befehl):
    """Woerter des Befehls, ohne Anfuehrungszeichen. Unter Windows nicht im
    POSIX-Modus — sonst fraessen die Rueckstriche eines Pfades sich selbst."""
    try:
        teile = shlex.split(befehl, posix=(os.name != "nt"))
    except ValueError:
        teile = befehl.split()
    return [t[1:-1] if len(t) > 1 and t[0] == t[-1] and t[0] in "\"'" else t
            for t in teile]


def _ist_pytest(wort):
    name = os.path.basename(wort.replace("\\", "/")).lower()
    for endung in (".exe", ".cmd", ".bat"):
        if name.endswith(endung):
            name = name[:-len(endung)]
    return name in ("pytest", "py.test")


def _interpreter(teile):
    """Der Python, in dem pytest laeuft — oder None, wenn das aus dem Befehl
    nicht sicher hervorgeht. Dann wird nichts behauptet."""
    for i, wort in enumerate(teile):
        if wort == "-m" and i + 1 < len(teile) and teile[i + 1] in ("pytest",
                                                                    "py.test"):
            return teile[:i] or None
        if not _ist_pytest(wort):
            continue
        if i > 0:
            # `uv run pytest`, `poetry run pytest`: derselbe Starter, mit python
            return teile[:i] + ["python"]
        pfad = shutil.which(wort)
        if not pfad:
            return None
        try:
            with open(pfad, "rb") as fh:
                kopf = fh.readline(300)
        except OSError:
            kopf = b""
        if kopf.startswith(b"#!"):
            zeile = kopf[2:].decode("utf-8", "replace").strip().split()
            if zeile:
                return zeile
        # Windows: pytest.exe ist ein Starter. Der Interpreter liegt in einem
        # venv im selben Ordner (Scripts\), in einer globalen Installation
        # eine Ebene darueber (Python312\Scripts\pytest.exe).
        ordner = os.path.dirname(pfad)
        for basis in (ordner, os.path.dirname(ordner)):
            for kandidat in ("python.exe", "python", "python3"):
                daneben = os.path.join(basis, kandidat)
                if os.path.isfile(daneben):
                    return [daneben]
        return None
    return None


def umgebung(befehl):
    teile = _teile(befehl or "")
    optionen = [t for t in teile if XDIST_OPTION.match(t)]
    herkunft = None
    if not optionen:
        argumente = _pytest_argumente(teile)
        if argumente is None:
            return 0
        try:
            optionen, herkunft = _xdist_von_aussen(argumente, Path.cwd())
        except _NichtLesbar as grund:
            print(f"Hinweis: {grund} — ob pytest dort pytest-xdist-Optionen "
                  f"bekommt, ist ungeprueft (Kit-BL-363).")
            return 0
        if not optionen:
            return 0
    interpreter = _interpreter(teile)
    if not interpreter:
        return 0
    try:
        probe = subprocess.run(interpreter + ["-c", _PROBE],
                               stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return 0
    if probe.returncode != XDIST_FEHLT:
        return 0
    if herkunft:
        print(f"✗ pytest nimmt pytest-xdist-Optionen aus {herkunft} "
              f"({' '.join(optionen)}) — der Befehl selbst traegt keine "
              f"(Kit-BL-363) —, aber pytest-xdist liegt nicht im Interpreter "
              f"'{' '.join(interpreter)}'.")
    else:
        print(f"✗ Der Smoke-Test traegt pytest-xdist-Optionen ({' '.join(optionen)}), "
              f"aber pytest-xdist liegt nicht im Interpreter '{' '.join(interpreter)}'.")
    print("  pytest bricht dann schon am Kommandozeilenparser ab "
          "('unrecognized arguments') — das ist ein Befund an der UMGEBUNG, "
          "nicht am Code (Kit-BL-320).")
    if herkunft:
        print(f"  Abhilfe: pytest-xdist in diesen Interpreter installieren oder "
              f"-n/--dist aus {herkunft} nehmen.")
    else:
        print("  Abhilfe: pytest-xdist in diesen Interpreter installieren oder den "
              "Befehl ohne -n/--dist setzen.")
    return XDIST_FEHLT


# --- Kit-BL-363: xdist ueber die addopts --------------------------------------
#
# Steht `-n` nicht im Befehl, sondern in den addopts der Projektkonfiguration,
# bricht pytest ohne xdist genauso ab — und die Probe oben sah nichts. Im Feld
# lokal gefixt, aber so, dass es MEHRERE Dateien las. pytest liest GENAU EINE:
# die erste passende in dieser Reihenfolge, je Ordner, vom gemeinsamen
# Vorfahren der Pfadargumente (sonst vom Arbeitsverzeichnis) aufwaerts. Wer
# mehr liest, meldet einen Befund, den pytest nicht haette. Nachgebaut nach
# `_pytest/config/findpaths.py` von pytest 8.3.5 und 9.2.0; die beiden
# `.toml`-Dateien und die native Tabelle `[tool.pytest]` kennt erst pytest 9 —
# ein Projekt, das sie anlegt, faehrt es.
KONFIG_DATEIEN = ("pytest.toml", ".pytest.toml", "pytest.ini", ".pytest.ini",
                  "pyproject.toml", "tox.ini", "setup.cfg")

# Optionen von pytest, deren WERT im naechsten Wort steht: Er ist kein
# Pfadargument und verschiebt den Ort der Suche nicht.
_MIT_WERT = {"-c", "--config-file", "--rootdir", "-o", "--override-ini",
             "-k", "-m", "-p", "-W", "--deselect", "--ignore", "--ignore-glob",
             "--basetemp", "--confcutdir", "--junitxml", "--junit-xml",
             "--tb", "-r", "--durations", "--maxfail", "--log-file",
             "--import-mode", "-n", "--numprocesses", "--dist",
             "--maxprocesses"}


class _NichtLesbar(Exception):
    """Eine Konfigurationsdatei, die dieses Python nicht lesen kann."""


def _anzeige(pfad, wurzel):
    try:
        return Path(pfad).relative_to(wurzel).as_posix()
    except ValueError:
        return str(pfad)


def _toml_lesen(pfad):
    if _toml is None:
        raise _NichtLesbar(
            f"{pfad.name} nicht lesbar — dieses Python "
            f"({sys.version.split()[0]}) hat weder tomllib noch tomli")
    try:
        return _toml.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        raise _NichtLesbar(f"{pfad.name} nicht lesbar ({exc})")


def _ini_abschnitt(pfad, abschnitt):
    """Der Abschnitt als dict — oder None, wenn es ihn nicht gibt.
    Schluessel bleiben, wie sie stehen; `%` wird nicht ersetzt."""
    leser = configparser.ConfigParser(interpolation=None, strict=False,
                                      default_section="\0")
    leser.optionxform = str
    try:
        leser.read_string(pfad.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, configparser.Error) as exc:
        raise _NichtLesbar(f"{pfad.name} nicht lesbar ({exc})")
    if not leser.has_section(abschnitt):
        return None
    return dict(leser.items(abschnitt, raw=True))


def _tool_pytest(dokument):
    tool = dokument.get("tool")
    tabelle = tool.get("pytest") if isinstance(tool, dict) else None
    if not isinstance(tabelle, dict):
        return None
    nativ = {k: v for k, v in tabelle.items() if k != "ini_options"}
    if nativ:
        return nativ
    ini = tabelle.get("ini_options")
    return ini if isinstance(ini, dict) else None


def _konfig_aus(pfad):
    """Die pytest-Konfiguration der Datei — oder None, wenn pytest sie an
    dieser Stelle uebergeht und weitersucht."""
    name, endung = pfad.name, pfad.suffix
    if name in ("pytest.toml", ".pytest.toml"):
        tabelle = _toml_lesen(pfad).get("pytest")
        return tabelle if isinstance(tabelle, dict) else {}
    if name in ("pytest.ini", ".pytest.ini"):
        return _ini_abschnitt(pfad, "pytest") or {}
    if name == "pyproject.toml":
        return _tool_pytest(_toml_lesen(pfad))
    if name == "setup.cfg" or endung == ".cfg":
        return _ini_abschnitt(pfad, "tool:pytest")
    if endung == ".ini":
        return _ini_abschnitt(pfad, "pytest")
    if endung == ".toml":
        dokument = _toml_lesen(pfad)
        konfig = _tool_pytest(dokument)
        if konfig is None and isinstance(dokument.get("pytest"), dict):
            konfig = dokument["pytest"]
        return konfig
    return None


def _suchen(anfaenge):
    pyproject = None
    for anfang in anfaenge:
        for basis in (anfang, *anfang.parents):
            for name in KONFIG_DATEIEN:
                pfad = basis / name
                if not pfad.is_file():
                    continue
                if name == "pyproject.toml" and pyproject is None:
                    pyproject = pfad
                konfig = _konfig_aus(pfad)
                if konfig is not None:
                    return pfad, konfig
    # Ein pyproject.toml ohne pytest-Tabelle bestimmt nur den Wurzelordner.
    return (pyproject, {}) if pyproject else (None, {})


def _wert_von(argumente, kurz, lang):
    """Der Wert der LETZTEN Angabe einer Option mit Wert, in allen Formen
    (`-c X`, `-cX`, `--config-file X`, `--config-file=X`) — oder None."""
    wert, i = None, 0
    while i < len(argumente):
        a = argumente[i]
        if a in (kurz, lang):
            if i + 1 < len(argumente):
                wert = argumente[i + 1]
                i += 1
        elif a.startswith(lang + "="):
            wert = a[len(lang) + 1:]
        elif a.startswith(kurz) and not a.startswith("--") and len(a) > len(kurz):
            wert = a[len(kurz):]
        i += 1
    return wert


def _ersetzte_addopts(argumente):
    """Ein `-o addopts=…` hebt die addopts der Datei auf (der letzte gilt)."""
    wert, i = None, 0
    while i < len(argumente):
        a, kandidat = argumente[i], None
        if a in ("-o", "--override-ini"):
            if i + 1 < len(argumente):
                kandidat = argumente[i + 1]
                i += 1
        elif a.startswith("--override-ini="):
            kandidat = a[len("--override-ini="):]
        elif a.startswith("-o") and not a.startswith("--") and len(a) > 2:
            kandidat = a[2:]
        if kandidat is not None:
            name, gleich, rest = kandidat.partition("=")
            if gleich and name.strip() == "addopts":
                wert = rest
        i += 1
    return wert


def _pfad_ordner(argumente, wurzel):
    """Die Ordner der Pfadargumente, die es gibt — wie pytest sie bestimmt
    (`tests/x.py::test_y` zaehlt als `tests/`)."""
    ordner, i = [], 0
    while i < len(argumente):
        a = argumente[i]
        if a.startswith("-"):
            if a in _MIT_WERT:
                i += 1
            i += 1
            continue
        pfad = Path(os.path.abspath(os.path.join(wurzel, a.split("::")[0])))
        if pfad.exists():
            ordner.append(pfad if pfad.is_dir() else pfad.parent)
        i += 1
    return ordner


def _konfigdatei(argumente, wurzel):
    """(Pfad, Konfiguration) der einen Datei, die pytest naehme."""
    datei = _wert_von(argumente, "-c", "--config-file")
    if datei is not None:
        pfad = Path(os.path.abspath(os.path.join(wurzel, datei)))
        if not pfad.is_file():
            return pfad, {}
        return pfad, _konfig_aus(pfad) or {}
    ordner = _pfad_ordner(argumente, wurzel)
    vorfahr = Path(os.path.abspath(wurzel))
    if ordner:
        try:
            vorfahr = Path(os.path.commonpath([str(o) for o in ordner]))
        except ValueError:  # Windows: Pfade auf verschiedenen Laufwerken
            pass
    pfad, konfig = _suchen([vorfahr])
    if pfad is None and ordner != [vorfahr] and not any(
            (o / "setup.py").is_file() for o in (vorfahr, *vorfahr.parents)):
        pfad, konfig = _suchen(ordner)
    return pfad, konfig


def _woerter(wert):
    """addopts als Woerter: ein Text wie pytest ihn zerlegt (shlex), eine
    Liste Eintrag fuer Eintrag."""
    if isinstance(wert, list):
        return [w for eintrag in wert for w in str(eintrag).split()]
    try:
        return shlex.split(str(wert or ""))
    except ValueError:
        return str(wert or "").split()


def _xdist_von_aussen(argumente, wurzel):
    """Die xdist-Optionen, die pytest NICHT aus dem Befehl bekommt, und wo sie
    stehen: in den addopts der einen Konfigurationsdatei (oder eines
    `-o addopts=…`) und in PYTEST_ADDOPTS. pytest stellt PYTEST_ADDOPTS dem
    Befehl voran, bevor es die Datei sucht — ein `-c` oder `-o` dort zaehlt."""
    aus_umgebung = _woerter(os.environ.get("PYTEST_ADDOPTS", ""))
    alle = aus_umgebung + list(argumente)
    ersatz = _ersetzte_addopts(alle)
    if ersatz is not None:
        aus_datei, datei_text = _woerter(ersatz), "einem `-o addopts=…`"
    else:
        pfad, konfig = _konfigdatei(alle, wurzel)
        aus_datei = _woerter(konfig.get("addopts", "")) if konfig else []
        datei_text = (f"den addopts von {_anzeige(pfad, wurzel)}"
                      if pfad else "")
    optionen, quellen = [], []
    for woerter, quelle in ((aus_datei, datei_text),
                            (aus_umgebung, "PYTEST_ADDOPTS")):
        treffer = [w for w in woerter if XDIST_OPTION.match(w)]
        if treffer:
            optionen += treffer
            quellen.append(quelle)
    return optionen, " und ".join(quellen)


def _pytest_argumente(teile):
    """Was hinter pytest steht — oder None, wenn der Befehl pytest nicht
    erkennbar startet (dieselbe Erkennung wie `_interpreter`)."""
    for i, wort in enumerate(teile):
        if wort == "-m" and i + 1 < len(teile) and teile[i + 1] in ("pytest",
                                                                    "py.test"):
            return teile[i + 2:]
        if _ist_pytest(wort):
            return teile[i + 1:]
    return None


def ordner(befehl, wurzel, test_ordner):
    """Kit-BL-424: Nennt der Aufruf von pytest einen Ordner, und gibt es ihn?
    0 = ja, oder kein Aufruf von pytest, oder nicht zu beurteilen; 3 = nein,
    mit dem Befund und einem Vorschlag auf stdout. Ohne Ordner faehrt pytest
    aus der Wurzel auch die Tests des Kits unter team/, bei jedem Lauf."""
    teile = _teile(befehl or "")
    argumente = _pytest_argumente(teile)
    if argumente is None or "cd" in teile:
        return 0
    for i, wort in enumerate(argumente):
        if wort in ("&&", "||", ";", "|"):
            argumente = argumente[:i]
            break
    pfade, i = [], 0
    while i < len(argumente):
        if not argumente[i].startswith("-"):
            pfade.append(argumente[i])
        elif argumente[i] in _MIT_WERT:
            i += 1
        i += 1
    eigener = (test_ordner or "tests").rstrip("/\\")
    fehlt = [p for p in pfade if p.split("::")[0].rstrip("/\\") != eigener
             and not (Path(wurzel) / p.split("::")[0]).exists()]
    if fehlt:
        print(f"Im Pruefbefehl steht '{fehlt[0]}', das gibt es hier nicht: pytest faende keinen Test.")
        print(f"Gemeint ist wohl: {befehl.replace(fehlt[0], eigener)}")
        return 3
    if pfade:
        return 0
    try:
        konfig = _konfigdatei(argumente, Path(wurzel))[1] or {}
    except _NichtLesbar:
        return 0
    if konfig.get("testpaths"):
        return 0
    print("Der Pruefbefehl nennt keinen Ordner: pytest faehrt dann jedes Mal auch die Tests des Kits unter team/ mit.")
    if len(argumente) == len(_pytest_argumente(teile)):
        print(f"Besser: {befehl.rstrip()} {eigener}")
    return 3


HILFE_SCHALTER = ("--hilfe", "--help", "-h")


def main(argv):
    if not argv or argv[0] in HILFE_SCHALTER:
        print(__doc__)
        return 0 if argv else 2
    verb, rest = argv[0], argv[1:]
    if verb == "_lauf" and len(rest) == 3:
        return _lauf(*rest)
    # BL-329: auch hinter dem Verb, als exakter Token — sonst startete
    # `start --hilfe` die Suite im Hintergrund, und `warten --help` las den
    # Schalter als Kennung eines Laufs. Der innere Aufruf `_lauf` steht
    # davor: Er traegt den Befehl der Suite als ein Argument.
    if any(a in HILFE_SCHALTER for a in rest):
        print(__doc__)
        return 0
    if verb == "start":
        befehl = os.environ.get("TEAM_SMOKE_TEST", "")
        if "--befehl" in rest:
            stelle = rest.index("--befehl")
            befehl = rest[stelle + 1] if stelle + 1 < len(rest) else ""
        return start(befehl)
    if verb == "umgebung":
        befehl = os.environ.get("TEAM_SMOKE_TEST", "")
        if "--befehl" in rest:
            stelle = rest.index("--befehl")
            befehl = rest[stelle + 1] if stelle + 1 < len(rest) else ""
        return umgebung(befehl)
    if verb == "warten":
        maximal = 540.0
        if "--max" in rest:
            stelle = rest.index("--max")
            try:
                maximal = float(rest[stelle + 1])
            except (IndexError, ValueError):
                print("Fehler: --max braucht Sekunden", file=sys.stderr)
                return 2
            rest = rest[:stelle] + rest[stelle + 2:]
        return warten(rest[0] if rest else None, maximal)
    if verb == "dauer":
        return dauer()
    if verb == "ordner":
        werte = dict(zip(rest[::2], rest[1::2]))
        return ordner(werte.get("--befehl", ""), werte.get("--projekt", "."), werte.get("--test-ordner", "tests"))
    print(f"Fehler: unbekanntes Verb '{verb}' — start | warten | dauer | umgebung | ordner",
          file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
