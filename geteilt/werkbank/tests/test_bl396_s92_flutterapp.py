"""Skizze H, Welle S92 (Kit-BL-396): die App ausprobieren und der Weg zum virtuellen Handy (flutterapp.py).

DER ANLASS
    Der Owner am 2026-12-27: „Dann bereitest du alles vor für das nächste Feldprojekt …, soweit ich weiß kommen Dart und
    Flutter dran“, eine App mit dem Emulator von Android. Er ist Anwender und tippt eine Zeile: werkbank.py app startet
    die App, werkbank.py android bringt ihn Schritt für Schritt zum virtuellen Handy. Und vom Tag davor gilt: „Und root
    Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“

WAS HIER GEPRUEFT WIRD
    (1) app im Browser, in einem echten Terminal mit einer Attrappe für flutter: Es öffnet die feste Adresse der App,
        sagt auf Deutsch, was geschieht, gibt r und R an Flutter weiter und lässt nach Strg+C, einem Abbruch von außen
        und selbst nach kill -9 keinen Prozess zurück; das Terminal ist danach wie vorher.
    (2) Was dazwischenkommt: ein Fehler im Code, eine belegte Adresse, eine App, die schon läuft, kein Bildschirm.
    (3) app auf dem Handy: Es wartet, bis das Handy bedient werden kann; das echte geht vor, --web nimmt den Browser.
    (4) Ohne Terminal startet es nichts, und was fehlt, sagt es in einem Satz.
    (5) android: der ganze Weg von der leeren Maschine bis zum virtuellen Handy. Jeder Aufruf nennt genau einen Schritt,
        die Zeilen darin laufen so, wie sie dastehen, und nichts nimmt eine Lizenz an oder ruft root.
    (6) Mit echtem Flutter: Die App läuft im Browser-Modus, liefert ihre Seite und ist nach Strg+C ganz weg.

    Kein Test fasst Android Studio, das SDK oder Einstellungen des Menschen an: Sein Ordner ist hier ein Ordner zum
    Wegwerfen.
"""
import json
import os
import re
import select
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import threading
import time
import types
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

import datenbank
import flutterapp
import flutterprojekt

pytestmark = pytest.mark.skipif(os.name == "nt", reason="die Attrappen sind Skripte mit #!, das Terminal ist ein pty")
nur_linux = pytest.mark.skipif(sys.platform != "linux", reason="/dev/kvm und das Archiv für Linux gibt es nur dort")

FLUTTER = r'''#!@PYTHON@
import json, os, signal, socketserver, subprocess, sys, threading, time, tty
from http.server import BaseHTTPRequestHandler
from pathlib import Path
ORT = Path(@ORT@)
def lies(name, sonst=""):
    return (ORT / name).read_text() if (ORT / name).is_file() else sonst
def merke(name, text):
    with open(ORT / name, "a") as f:
        f.write(text + "\n")
def sag(*zeilen):
    print(*zeilen, sep="\n", flush=True)
lage = lies("lage").split()
worte = [a for a in sys.argv[1:] if a != "--no-version-check"]
merke("aufrufe", json.dumps(worte))
if worte[0] == "devices":
    sag("Downloading Android Maven dependencies...", lies("geraete", "[]"), "ein Satz danach")
elif worte[0] == "doctor":
    sag(lies("doctor", "[✓] Flutter (Channel stable, 3.50.0)\n[✓] Android toolchain - develop for Android devices"))
elif worte[0] == "emulators" and "startet-nicht" in lage:
    sag("The Android emulator exited with code 1 during startup")
    sys.exit(1)
elif worte[0] == "emulators" and "kennt-es-nicht" in lage:
    sag(f"No emulator found that matches '{worte[-1]}'.")  # und Exit 0
if worte[0] != "run":
    sys.exit(0)
web = "web-server" in worte
sag(f"Launching lib/main.dart on {'Web Server' if web else 'Medium Phone'} in debug mode...")
if "langsam" in lage:
    time.sleep(2.5)
if "fehler" in lage:
    sag("lib/oberflaeche/seite.dart:76:12: Error: The method 'Scafold' isn't defined for the type '_SeiteState'.",
        "Try correcting the name to the name of an existing method.", "    return Scafold(", "           ^^^^^^^",
        "Failed to compile application.")
    sys.exit(1)
kind = subprocess.Popen(["cat"], stdin=subprocess.PIPE)  # wie der Übersetzer von Dart: endet, wenn die Leitung zugeht
def ende(nummer, _):
    merke("signale", str(int(nummer)))
    if "taub" in lage:
        return
    kind.kill()
    try:
        os.write(1, b"\nApplication finished.\n")
    except OSError:
        pass
    os._exit(0)
signal.signal(signal.SIGINT, ende)
signal.signal(signal.SIGTERM, ende)
tty.setcbreak(0)  # vor der ersten Zeile, auf die ein Test wartet: Das Umstellen verwirft, was schon getippt ist
if web:
    port = int(worte[worte.index("--web-port") + 1])
    class Seite(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'<script src="flutter_bootstrap.js" async></script>')
        def log_message(self, *_):
            pass
    class Server(socketserver.TCPServer):
        allow_reuse_address = True
    threading.Thread(target=Server(("127.0.0.1", port), Seite).serve_forever, daemon=True).start()
    sag("Waiting for connection from debug service on Web Server...          8.6s",
        f"lib/main.dart is being served at http://127.0.0.1:{port}",
        "The web-server device requires the Dart Debug Chrome extension for debugging. Consider using the Chrome …", "")
else:
    sag("Running Gradle task 'assembleDebug'...                 412.3s",
        "✓ Built build/app/outputs/flutter-apk/app-debug.apk",
        "Installing build/app/outputs/flutter-apk/app-debug.apk...   2.1s",
        "D/EGL_emulation( 4711): app_time_stats", "I/flutter ( 4711): 3 Aufgaben geladen",
        "Syncing files to device Medium Phone...    98ms", "")
sag("Flutter run key commands.", "r Hot reload. 🔥🔥🔥", "R Hot restart.", "h List all available interactive commands.",
    'd Detach (terminate "flutter run" but leave application running).', "c Clear the screen",
    "q Quit (terminate the application on the device).")
if not web and lies("vom-handy"):  # Zeilen aus dem Protokoll des Handys (Welle S94)
    sag(*lies("vom-handy").splitlines())
if "handy-weg" in lage:
    sag("Lost connection to device.")
    kind.kill()
    sys.exit(0)
while True:
    taste = os.read(0, 1)
    if taste == b"r" and "tippfehler" in lies("lage").split():
        sag("Performing hot reload...", "lib/main.dart:3:1: Error: Expected ';' after this.",
            "Try again after fixing the above error(s).")
    elif taste == b"r":
        sag("Performing hot reload...                      129ms", "Reloaded application in 129ms.")
    elif taste == b"R":
        sag("Performing hot restart...                      95ms", "Restarted application in 95ms.")
    elif taste == b"q":
        ende(0, None)
'''
# adb devices nennt bei jedem Aufruf den nächsten Stand aus geraete-adb, am Ende immer den letzten; „fährt hoch“ ist ein
# Handy, das adb schon kennt, das aber noch nicht bedient werden kann
ADB = r'''#!@PYTHON@
import sys
from pathlib import Path
ORT = Path(@ORT@)
def lies(name):
    return (ORT / name).read_text() if (ORT / name).is_file() else ""
staende, nr = lies("geraete-adb").split("---\n"), int(lies("adb-stand") or -1)
if sys.argv[1:] == ["devices"]:
    nr = min(nr + 1, len(staende) - 1)
    (ORT / "adb-stand").write_text(str(nr))
    print("List of devices attached\n" + staende[nr].replace("fährt hoch", "device"))
elif sys.argv[3:] == ["shell", "getprop", "sys.boot_completed"]:
    print("" if f"{sys.argv[2]}\tfährt hoch" in staende[nr] else "1")
'''
NOTIERT = """#!/bin/sh
echo "$0 $*" >> {datei}
"""
FAHRER = """import json, os, sys
sys.path.insert(0, os.environ["WERKBANK_ORT"])
import flutterapp
for name, wert in json.loads(os.environ.get("WERTE", "{}")).items():
    setattr(flutterapp, name, wert)
sys.exit(getattr(flutterapp, sys.argv[1])(sys.argv[2:]))
"""
ENGLISCH = ("Launching", "Waiting for", "is being served", "Dart Debug", "key commands", "Hot re", "hot re", "Quit",
            "Reloaded", "Restarted", "Application finished", "Gradle", "Installing", "Syncing", "EGL")


class Maschine:
    """Eine Maschine zum Wegwerfen: der Ordner des Menschen mit einem Projekt in Flutter, dazu Attrappen für alles, was
    flutterapp ruft; jeder Aufruf steht danach in einer Datei."""

    def __init__(self, ort):
        self.ort, self.bin, self.heim = ort, ort / "bin", ort / "heim"
        self.bin.mkdir(parents=True)
        self.projekt = self.heim / "Projects" / "meinprojekt"
        (self.projekt / "src").mkdir(parents=True)
        (self.projekt / "src/main.dart").write_text("void main() {}\n")
        (self.projekt / "werkbank.toml").write_text('[techstack]\nstack = "flutter"\n')
        for name in ("android", "web"):
            (self.projekt / name).mkdir()
        (self.projekt / "lib").symlink_to("src")
        (self.projekt / "pubspec.lock").write_text("")
        (self.projekt / "analysis_options.yaml").write_text("")
        (self.projekt / ".gitignore").write_text("\n".join(flutterprojekt.IGNORIERT))
        self.port = self.paket("meinprojekt")
        self.lege(self.bin / "flutter", FLUTTER)
        for name in ("sudo", "su", "pkexec"):
            self.lege(self.bin / name, NOTIERT.format(datei=ort / "root"))
        self.lege(self.bin / "xdg-open", f'#!/bin/sh\necho $(ps -o pgid= -p $$) "$1" >> {ort / "geoeffnet"}\n')
        self.lege(self.bin / "xdg-user-dir", '#!/bin/sh\necho "$HOME/Downloads"\n')
        (self.heim / "Downloads").mkdir()
        self.sdk, self.studio = self.heim / "Android/Sdk", self.heim / "android-studio"

    def paket(self, name):
        """Gibt der App einen Namen, dessen feste Adresse gerade frei ist, und liefert ihren Port."""
        for nr in range(50):
            (self.projekt / "pubspec.yaml").write_text(f"name: {name}_{os.getpid()}_{nr}\n")
            port = flutterapp.port_der_app(self.projekt)
            if flutterapp._frei(port):
                return port
        raise AssertionError("keine Adresse frei")

    def lege(self, pfad, text):
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(text.replace("@PYTHON@", sys.executable).replace("@ORT@", repr(str(self.ort))))
        pfad.chmod(0o755)

    def lies(self, name):
        return (self.ort / name).read_text().splitlines() if (self.ort / name).is_file() else []

    def aufrufe(self, verb):
        return [a for a in map(json.loads, self.lies("aufrufe")) if a[0] == verb]

    def geoeffnet(self):
        """[(Prozessgruppe, Adresse)] der Aufrufe von xdg-open; es läuft für sich, das Kit wartet nicht darauf."""
        ende = time.monotonic() + 10
        while not self.lies("geoeffnet") and time.monotonic() < ende:
            time.sleep(0.02)
        return [tuple(z.split()) for z in self.lies("geoeffnet")]

    def handy(self, *staende, geraete=()):
        """adb liegt im SDK und kennt der Reihe nach diese Stände; geraete nennt flutter devices."""
        self.lege(self.sdk / "platform-tools/adb", ADB)
        (self.ort / "geraete-adb").write_text("---\n".join(staende))
        (self.ort / "adb-stand").unlink(missing_ok=True)
        (self.ort / "geraete").write_text(json.dumps([
            {"name": n, "id": i, "isSupported": True, "targetPlatform": p, "emulator": e} for n, i, p, e in geraete]))


@pytest.fixture
def maschine(tmp_path, monkeypatch):
    m = Maschine(tmp_path / "maschine")
    for name in ("ANDROID_HOME", "ANDROID_SDK_ROOT", "XDG_CONFIG_HOME", "WAYLAND_DISPLAY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("HOME", str(m.heim))
    monkeypatch.setenv("DISPLAY", ":99")
    monkeypatch.setenv("PATH", f"{m.bin}:/usr/bin:/bin")
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: False)
    monkeypatch.setattr(shutil, "disk_usage", lambda _: types.SimpleNamespace(free=100e9))  # nie der Platz unter /tmp
    yield m
    assert not m.lies("root"), "kein Programm des Kits ruft root"


class Terminal:
    """Ein Terminal mit einer Shell, in der ein Mensch den Befehl tippt; danach bleibt die Shell offen."""

    def __init__(self, maschine, *argumente, ordner=None, **werte):
        import fcntl
        import termios
        fahrer = maschine.ort / "fahrer.py"
        fahrer.write_text(FAHRER)
        self.herr, knecht = os.openpty()
        self.termios, self.vorher, self.roh = termios, termios.tcgetattr(self.herr), b""
        befehl = shlex.join([sys.executable, "-B", str(fahrer), *argumente]) + '; echo "Exit $?"; read -r _'
        self.shell = subprocess.Popen(
            ["bash", "-c", befehl], cwd=ordner or maschine.projekt, stdin=knecht, stdout=knecht, stderr=knecht,
            env=dict(os.environ, WERTE=json.dumps(werte), WERKBANK_ORT=str(Path(flutterapp.__file__).parent)),
            start_new_session=True, preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0))
        os.close(knecht)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        os.killpg(self.shell.pid, signal.SIGKILL)
        self.shell.wait(10)
        os.close(self.herr)

    @property
    def text(self):
        return self.roh.decode("utf-8", errors="replace").replace("\r\n", "\n")

    def warte(self, *stuecke, frist=120):
        """Liest, bis eins der Stücke dasteht."""
        ende = time.monotonic() + frist
        while not any(s in self.text for s in stuecke):
            assert time.monotonic() < ende, f"{stuecke} kommt nicht:\n{self.text}"
            if select.select([self.herr], [], [], 0.2)[0]:
                self.roh += os.read(self.herr, 65536)
        return self.text

    def taste(self, zeichen):
        os.write(self.herr, zeichen.encode())

    def prozesse(self):
        """[(pid, Befehl)] in diesem Terminal, ohne die Shell."""
        liste = subprocess.run(["ps", "-A", "-ww", "-o", "pid=,pgid=,args="], capture_output=True, text=True,
                               check=True).stdout
        teile = (z.split(None, 2) for z in liste.splitlines())
        return [(int(t[0]), t[2]) for t in teile if int(t[1]) == self.shell.pid != int(t[0])]

    def leer(self, frist=5):
        """Ob nach kurzer Zeit nur noch die Shell läuft."""
        ende = time.monotonic() + frist
        while self.prozesse() and time.monotonic() < ende:
            time.sleep(0.05)
        return not self.prozesse()

    def liest_zeilen(self):
        """Ob das Terminal ganze Zeilen liest und zeigt, was der Mensch tippt."""
        art = self.termios.tcgetattr(self.herr)[3]
        return bool(art & self.termios.ICANON) and bool(art & self.termios.ECHO)

    def wie_vorher(self):
        return self.termios.tcgetattr(self.herr) == self.vorher


# --- (1) Im Browser --------------------------------------------------------------------------------------------------

def test_im_browser_vom_start_bis_strg_c(maschine):
    adresse = f"http://127.0.0.1:{maschine.port}/"
    with Terminal(maschine, "app") as t:
        t.warte("Strg+C   beendet sie\n")
        # seit Welle S98 (Kit-BL-692) so breit wie ein Handy, unter einer zweiten Adresse
        rahmen = re.search(r"\nDie App läuft: (http://127\.0\.0\.1:\d+/)\n", t.text).group(1)
        assert (f"{rahmen}\nDort ist sie so breit wie auf einem Handy; im ganzen Fenster: {adresse}\n"
                "Dein Browser öffnet sie jetzt") in t.text and rahmen != adresse
        t.taste("r")
        t.warte("\nNeu geladen.\n")
        t.taste("R")
        t.warte("\nVon vorn gestartet.\n")
        assert not t.liest_zeilen() and len(t.prozesse()) == 3  # das Kit, Flutter und sein Übersetzer
        t.taste("\x03")
        t.warte("Exit 0\n")
        assert "Die App ist beendet.\nExit 0\n" in t.text
        assert t.leer() and t.wie_vorher() and t.liest_zeilen()
        assert not [s for s in ENGLISCH if s in t.text], t.text
    (gruppe, wohin), = maschine.geoeffnet()
    assert wohin == rahmen and int(gruppe) != t.shell.pid  # Strg+C trifft den Browser des Menschen nicht
    assert maschine.aufrufe("run") == [["run", "-d", "web-server", "--web-port", str(maschine.port), "--web-hostname",
                                        "127.0.0.1", "--no-web-resources-cdn"]]


def test_die_adresse_der_app_bleibt_sonst_waere_weg_was_sie_speichert(tmp_path):
    ports = set()
    for name in ("todo_liste", "todo_liste", "einkauf", '"einkauf_2"'):
        (tmp_path / "pubspec.yaml").write_text(f"# meine App\nname: {name}\n")
        ports.add(flutterapp.port_der_app(tmp_path))
    assert len(ports) == 3 and all(8000 <= p < 9000 for p in ports)


def test_ein_abbruch_von_aussen_raeumt_auch_auf(maschine):
    """Das Terminal geht zu oder das System beendet das Kit: SIGTERM kommt nur bei ihm an, nicht bei Flutter."""
    with Terminal(maschine, "app") as t:
        t.warte("beendet sie\n")
        kit = next(pid for pid, befehl in t.prozesse() if "fahrer.py" in befehl)
        os.kill(kit, signal.SIGTERM)
        t.warte("Exit 0\n")
        assert "Die App ist beendet." in t.text and t.leer() and t.wie_vorher()
    assert maschine.lies("signale") == [str(int(signal.SIGTERM))]


@nur_linux
def test_nach_kill_9_bleibt_kein_flutter_zurueck(maschine):
    with Terminal(maschine, "app") as t:
        t.warte("beendet sie\n")
        kit = next(pid for pid, befehl in t.prozesse() if "fahrer.py" in befehl)
        os.kill(kit, signal.SIGKILL)
        t.warte("Exit 137\n")
        assert t.leer()


def test_ein_flutter_das_nicht_aufhoert_wird_beendet(maschine):
    (maschine.ort / "lage").write_text("taub")
    with Terminal(maschine, "app", ENDE_S=0.3) as t:
        t.warte("beendet sie\n")
        t.taste("\x03")
        t.warte("Exit 0\n")
        assert t.leer() and t.wie_vorher()
    assert maschine.lies("signale") == [str(int(signal.SIGINT)), str(int(signal.SIGTERM))]


def test_es_sagt_dass_es_noch_dabei_ist(maschine):
    (maschine.ort / "lage").write_text("langsam")
    with Terminal(maschine, "app", LEBT_S=1) as t:
        t.warte("… Flutter übersetzt die App, noch dabei (0,0 min)")
        t.warte("Die App läuft")
        t.taste("q")
        t.warte("Die App ist beendet.\nExit 0\n")


# --- (2) Was dazwischenkommt -----------------------------------------------------------------------------------------

def test_ein_fehler_im_code_kommt_mit_seinem_ort_in_src(maschine):
    (maschine.ort / "lage").write_text("fehler")
    with Terminal(maschine, "app") as t:
        t.warte("Exit 1\n")
        assert ("Flutter meldet einen Fehler. Kopier die Zeilen darunter in den Chat mit dem Berater:\n"
                "src/oberflaeche/seite.dart:76:12: Error: The method 'Scafold' isn't defined") in t.text
        assert "^^^^^^^\nDarum startet die App nicht.\nExit 1\n" in t.text and "Die App ist beendet" not in t.text
        assert t.text.count("Flutter meldet einen Fehler") == 1 and "lib/" not in t.text and t.wie_vorher()
    assert not maschine.lies("geoeffnet")


def test_ein_fehler_beim_neuladen_laesst_die_app_laufen(maschine):
    with Terminal(maschine, "app") as t:
        t.warte("beendet sie\n")
        (maschine.ort / "lage").write_text("tippfehler")
        t.taste("r")
        t.warte("Die App läuft weiter, noch mit dem alten Code.\n")
        assert "Berater:\nsrc/main.dart:3:1: Error: Expected ';' after this.\nDie App läuft weiter" in t.text
        (maschine.ort / "lage").write_text("")
        t.taste("r")
        t.warte("Neu geladen.")
        t.taste("\x03")
        t.warte("Exit 0\n")


@pytest.mark.parametrize("grund", ["--ohne-browser", "kein Bildschirm", "kein xdg-open"])
def test_ohne_browser_steht_nur_die_adresse_da(maschine, monkeypatch, grund):
    if grund == "kein Bildschirm":
        monkeypatch.delenv("DISPLAY")
    if grund == "kein xdg-open":
        (maschine.bin / "xdg-open").unlink()
        monkeypatch.setenv("PATH", f"{maschine.bin}:{_ohne_xdg_open(maschine)}")
    with Terminal(maschine, "app", *(["--ohne-browser"] if grund.startswith("--") else [])) as t:
        t.warte("beendet sie\n")
        assert f"im ganzen Fenster: http://127.0.0.1:{maschine.port}/\nÖffne diese Adresse in deinem Browser." in t.text
        t.taste("\x03")
        t.warte("Exit 0\n")
    assert not maschine.lies("geoeffnet")


def _ohne_xdg_open(maschine):
    """Ein Ordner mit den Programmen, die der Lauf braucht, ohne das xdg-open der Maschine."""
    ordner = maschine.ort / "wenig"
    ordner.mkdir()
    for name in ("bash", "cat", "ps", "sh"):
        (ordner / name).symlink_to(shutil.which(name))
    return ordner


class _Fremd(BaseHTTPRequestHandler):
    seite = b"ein anderes Programm"

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.seite)

    def log_message(self, *_):
        pass


@pytest.fixture
def besetzt(maschine):
    """Belegt die Adresse der App; der Aufruf nennt die Seite, die dort antwortet."""
    server = []

    def belege(seite):
        s = HTTPServer((flutterapp.HOST, maschine.port), type("Seite", (_Fremd,), {"seite": seite}))
        threading.Thread(target=s.serve_forever, args=(0.02,), daemon=True).start()
        server.append(s)
    yield belege
    for s in server:
        s.shutdown()
        s.server_close()


def test_ein_fremdes_programm_hat_die_adresse(maschine, besetzt):
    besetzt(_Fremd.seite)
    with Terminal(maschine, "app") as t:
        t.warte("beendet sie\n")
        assert f"Die Adresse http://127.0.0.1:{maschine.port}/ hat gerade ein anderes Programm" in t.text
        port = int(re.search(r"im ganzen Fenster: http://127\.0\.0\.1:(\d+)/", t.text).group(1))
        assert maschine.port < port < maschine.port + 100
        t.taste("\x03")
        t.warte("Exit 0\n")


def test_die_app_laeuft_schon_in_einem_anderen_terminal(maschine, besetzt):
    besetzt(b'<script src="flutter_bootstrap.js" async></script>')
    with Terminal(maschine, "app") as t:
        t.warte("Exit 0\n")
        assert f"Die App läuft schon, in einem anderen Terminal: http://127.0.0.1:{maschine.port}/" in t.text
    assert not maschine.aufrufe("run") and len(maschine.geoeffnet()) == 1


# --- (3) Auf dem Handy -----------------------------------------------------------------------------------------------

EMULATOR = ("Medium Phone", "emulator-5554", "android-x64", True)
ECHT = ("Pixel 9", "4A111FDAS0", "android-arm64", False)
BROWSER = ("Web Server", "web-server", "web-javascript", False)


def test_auf_dem_virtuellen_handy(maschine):
    maschine.handy("emulator-5554\tdevice", geraete=[BROWSER, EMULATOR])
    with Terminal(maschine, "app") as t:
        t.warte("beendet sie\n")
        assert "Die App startet auf Medium Phone." in t.text and "\nDie App läuft auf dem Handy.\n" in t.text
        assert "Die App ist gebaut und kommt jetzt auf das Handy.\n" in t.text
        assert "\n3 Aufgaben geladen\n" in t.text  # was die App selbst ausgibt, bleibt stehen
        t.taste("r")
        t.warte("Neu geladen.")
        t.taste("\x03")
        t.warte("Exit 0\n")
        assert t.leer() and t.wie_vorher() and not [s for s in ENGLISCH if s in t.text], t.text
    assert maschine.aufrufe("run") == [["run", "-d", "emulator-5554", flutterapp.ALLES_INS_PROTOKOLL]]
    assert not maschine.lies("geoeffnet") and "abgestürzt" not in t.text and "läuft nicht mehr" not in t.text


def test_das_echte_handy_geht_vor_und_web_nimmt_den_browser(maschine):
    maschine.handy("emulator-5554\tdevice\n4A111FDAS0\tdevice", geraete=[EMULATOR, BROWSER, ECHT])
    assert [g["id"] for g in flutterapp.handys()] == ["4A111FDAS0", "emulator-5554"]
    vorher = len(maschine.aufrufe("devices"))
    with Terminal(maschine, "app", "--web") as t:
        t.warte("Die App läuft: http://")
        t.taste("\x03")
        t.warte("Exit 0\n")
    assert len(maschine.aufrufe("devices")) == vorher and "web-server" in maschine.aufrufe("run")[0]


def test_es_wartet_bis_das_handy_bedient_werden_kann(maschine, capsys):
    maschine.handy("emulator-5554\toffline", "emulator-5554\toffline", "emulator-5554\tfährt hoch",
                   "emulator-5554\tdevice")
    flutterapp.auf_handy_warten(flutterapp._adb(maschine.sdk), pause=0)
    assert capsys.readouterr().out == ("Das virtuelle Handy startet noch, ich warte darauf.\n"
                                       "Das Handy startet noch, ich warte darauf.\n")


def test_das_handy_fragt_ob_dieser_computer_darf(maschine, capsys):
    maschine.handy("4A111FDAS0\tunauthorized", "4A111FDAS0\tdevice")
    flutterapp.auf_handy_warten(flutterapp._adb(maschine.sdk), pause=0)
    assert "Tipp dort auf „Zulassen“" in capsys.readouterr().out
    maschine.handy("4A111FDAS0\tunauthorized")
    flutterapp.auf_handy_warten(flutterapp._adb(maschine.sdk), frist=0, pause=0)
    assert capsys.readouterr().out.endswith("Das dauert zu lange, es geht ohne Handy weiter.\n")


def test_der_benutzer_darf_nicht_auf_das_handy_die_zeile_tippt_der_mensch(maschine, capsys):
    maschine.handy("4A111FDAS0\tno permissions (missing udev rules? user is in the plugdev group)")
    flutterapp.auf_handy_warten(flutterapp._adb(maschine.sdk), pause=0)
    assert 'su - -c "apt install -y android-sdk-platform-tools-common"; echo "Exit $?"' in capsys.readouterr().out


# --- (4) Was fehlt ---------------------------------------------------------------------------------------------------

def test_ohne_terminal_startet_es_nichts(maschine, capsys, monkeypatch):
    """So ruft der Berater: Die App liefe, bis jemand sie beendet, und er käme nie zurück."""
    monkeypatch.setattr(sys, "stdin", open(os.devnull))
    assert flutterapp.app([], maschine.projekt) == flutterapp.EXIT_AN_DICH == 46
    assert ('\n    cd ~/Projects/meinprojekt && python3 team/werkbank/werkbank.py app; echo "Exit $?"\n'
            in capsys.readouterr().out)
    assert not maschine.lies("aufrufe")


def test_was_fehlt_steht_in_einem_satz(maschine, capsys, monkeypatch, tmp_path):
    (maschine.projekt / "src/main.dart").unlink()
    assert flutterapp.app([], maschine.projekt) == 3
    assert "Es gibt noch keine App: src/main.dart fehlt." in capsys.readouterr().out
    for verb in (flutterapp.app, flutterapp.android):
        assert verb(["--schnell"], maschine.projekt) == 2 and "Aufruf: werkbank.py" in capsys.readouterr().err
        assert verb([], tmp_path) == 2 and "nur für ein Projekt in Flutter" in capsys.readouterr().err
    monkeypatch.setenv("PATH", str(tmp_path / "leer"))
    monkeypatch.setattr(flutterprojekt, "ORTE", ())
    for verb in (flutterapp.app, flutterapp.android):
        assert verb([], maschine.projekt) == 3 and "Flutter fehlt." in capsys.readouterr().out


def test_das_geruest_legt_es_vorher_an(maschine, monkeypatch):
    (maschine.projekt / "pubspec.lock").unlink()
    reihe = []
    monkeypatch.setattr(sys, "stdin", types.SimpleNamespace(isatty=lambda: True, fileno=lambda: -1))
    monkeypatch.setattr(signal, "signal", lambda *_: None)
    monkeypatch.setattr(flutterapp, "_im_browser", lambda *_: reihe.append("start") or 0)
    monkeypatch.setattr(flutterprojekt, "anlegen", lambda w, ausgabe: reihe.append(w.name) or len(reihe) > 1)
    assert flutterapp.app(["--web"], maschine.projekt) == 3 and reihe == ["meinprojekt"]  # ein Schritt für den Menschen
    assert flutterapp.app(["--web"], maschine.projekt) == 0 and reihe[1:] == ["meinprojekt", "start"]


def test_ohne_den_verweis_lib_nennt_es_den_start_in_src(maschine):
    assert flutterapp._ziel(maschine.projekt) == []
    (maschine.projekt / "lib").unlink()
    assert flutterapp._ziel(maschine.projekt) == ["-t", "src/main.dart"]


# --- (5) android -----------------------------------------------------------------------------------------------------

@pytest.fixture
def kvm(tmp_path, monkeypatch):
    """/dev/kvm als eigene Datei, die jeder benutzen darf."""
    datei = tmp_path / "kvm"
    datei.write_text("")
    monkeypatch.setattr(flutterapp, "KVM", str(datei))
    return datei


def _schritt(maschine, capsys):
    """Ein Aufruf: (Überschrift, Text) des einen Schritts; prüft, was für jeden gilt."""
    code, text = flutterapp.android([], maschine.projekt), capsys.readouterr().out
    assert code == 46 and text.count("Dein nächster Schritt: ") == 1, text
    assert text.endswith('\nDanach wieder:\n    cd ~/Projects/meinprojekt && python3 team/werkbank/werkbank.py '
                         'android; echo "Exit $?"\n') and "`" not in text and "{" not in text
    m = re.search(r"Dein nächster Schritt: (.*)\n\n([\s\S]*)\n\nDanach wieder:", text)
    return m.group(1), m.group(2)


def _zeile(text):
    """Die eine Zeile zum Kopieren im Text eines Schritts."""
    zeilen = [z.strip() for z in text.splitlines() if z.startswith("    ")]
    assert len(zeilen) == 1 and zeilen[0].endswith('; echo "Exit $?"'), text
    return zeilen[0]


def _kreuze(text):
    """Was im SDK Manager anzukreuzen ist."""
    return re.findall(r"(?m)^    \[ \] (.*)$", text)


def _tippen(maschine, zeile):
    lauf = subprocess.run(["bash", "-c", zeile], cwd=maschine.projekt, capture_output=True, text=True, check=False)
    assert lauf.stdout == "Exit 0\n", lauf.stdout + lauf.stderr


def _teile(maschine, fassung=36):
    """Was der SDK Manager lädt."""
    for ordner in (f"platforms/android-{fassung}", "build-tools/36.0.0", "cmdline-tools/latest", "platform-tools"):
        (maschine.sdk / ordner).mkdir(parents=True, exist_ok=True)
    maschine.lege(maschine.sdk / "platform-tools/adb", ADB)
    maschine.lege(maschine.sdk / "emulator/emulator", f'#!/bin/sh\n[ "$1" = -list-avds ] && cat {maschine.ort}/avds\n')


@nur_linux
def test_der_ganze_weg_von_der_leeren_maschine_zum_virtuellen_handy(maschine, kvm, capsys):
    # 1. Laden, 2. auspacken: Die Zeile läuft, wie sie dasteht.
    was, text = _schritt(maschine, capsys)
    assert was == "Android Studio laden" and flutterapp.STUDIO_SEITE in text and "beschleunigen" not in text
    quelle = maschine.ort / "archiv/android-studio/bin"
    quelle.mkdir(parents=True)
    maschine.lege(quelle / "studio", "#!/bin/sh\n")
    with tarfile.open(maschine.heim / "Downloads/android-studio-rabbit3-patch1-linux.tar.gz", "w:gz") as archiv:
        archiv.add(quelle.parent, "android-studio")
    was, text = _schritt(maschine, capsys)
    assert was == "Android Studio auspacken"
    _tippen(maschine, _zeile(text))
    assert (maschine.studio / "bin/studio").is_file()
    # 3. Der Assistent legt das SDK an, 4. der SDK Manager lädt, was noch fehlt.
    was, text = _schritt(maschine, capsys)
    assert was == "Android Studio einmal einrichten" and "~/android-studio/bin/studio" in text and "Lizenzen" in text
    maschine.lege(maschine.sdk / "platform-tools/adb", ADB)
    was, text = _schritt(maschine, capsys)
    assert was == "Die fehlenden Teile laden" and _kreuze(text) == [
        "die Zeile mit API Level 36 (oder 36.0, nicht 36.1)", "Android SDK Build-Tools",
        "Android SDK Command-line Tools (latest)", "Android Emulator", "CMake", "NDK (Side by side)"]
    _teile(maschine)
    # 5. Die Lizenzen nimmt nur der Mensch an.
    (maschine.ort / "avds").write_text("")
    (maschine.ort / "doctor").write_text(
        "[✓] Flutter (Channel stable, 3.50.0)\n[!] Android toolchain - develop for Android devices (36.0.0)\n"
        "    ! Some Android licenses not accepted. To resolve this, run: flutter doctor --android-licenses\n"
        "[✗] Chrome - develop for the web\n    ✗ Cannot find Chrome\n")
    was, text = _schritt(maschine, capsys)
    assert was == "Die Lizenzen annehmen" and _zeile(text) == 'flutter doctor --android-licenses; echo "Exit $?"'
    (maschine.ort / "doctor").unlink()
    # 6. Ein virtuelles Handy anlegen, dann startet es.
    was, text = _schritt(maschine, capsys)
    assert was == "Ein virtuelles Handy anlegen" and "Virtual Device Manager" in text
    (maschine.ort / "avds").write_text("INFO    | Storing crashdata in: /tmp/x\nMedium_Phone\n")
    assert flutterapp.android([], maschine.projekt) == 0
    text = capsys.readouterr().out
    assert "Das virtuelle Handy Medium_Phone startet" in text and "werkbank.py app; echo" in text
    assert text.count("  ✓ ") == 6 and "Schritt" not in text
    assert maschine.aufrufe("emulators") == [["emulators", "--launch", "Medium_Phone"]]
    # Es sieht nur nach: keine Lizenz angenommen, nichts eingestellt.
    assert {a[0] for a in map(json.loads, maschine.lies("aufrufe"))} == {"doctor", "emulators"}
    assert all(a == ["doctor", "-v"] for a in maschine.aufrufe("doctor"))


@nur_linux
def test_die_beschleunigung(maschine, kvm, capsys, monkeypatch):
    import grp
    import pwd
    maschine.lege(maschine.studio / "bin/studio", "#!/bin/sh\n")
    _teile(maschine)
    kvm.unlink()
    was, text = _schritt(maschine, capsys)
    assert was == "Die Beschleunigung einschalten" and "BIOS" in text and "Entf oder F2" in text
    kvm.write_text("")
    wer, darf = pwd.getpwuid(os.getuid()).pw_name, os.access
    monkeypatch.setattr(os, "access", lambda pfad, *rest: pfad != str(kvm) and darf(pfad, *rest))
    monkeypatch.setattr(grp, "getgrnam", lambda _: types.SimpleNamespace(gr_mem=[]))
    was, text = _schritt(maschine, capsys)
    # mit Strich: usermod liegt unter /usr/sbin, das kennt der Suchpfad des Menschen unter Debian nicht
    assert was == "Die Beschleunigung erlauben" and "su fragt nach dem Passwort von root" in text
    assert _zeile(text) == f'su - -c "usermod -aG kvm {wer}"; echo "Exit $?"'
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: True)
    assert _zeile(_schritt(maschine, capsys)[1]) == f'sudo usermod -aG kvm {wer}; echo "Exit $?"'
    monkeypatch.setattr(grp, "getgrnam", lambda _: types.SimpleNamespace(gr_mem=[wer]))
    assert _schritt(maschine, capsys)[0] == "Einmal ab- und wieder anmelden"


@nur_linux
def test_wenig_platz_und_studio_am_falschen_ort(maschine, kvm, capsys, monkeypatch):
    voll = types.SimpleNamespace(free=6.4e9)
    monkeypatch.setattr(shutil, "disk_usage", lambda _: voll)
    was, text = _schritt(maschine, capsys)
    assert was == "Platz schaffen" and "noch 6 GB frei" in text and "etwa 20 GB" in text
    voll.free = 100e9
    maschine.lege(maschine.heim / "Downloads/android-studio/bin/studio", "#!/bin/sh\n")
    was, text = _schritt(maschine, capsys)
    assert was == "Android Studio an seinen Platz legen"
    _tippen(maschine, _zeile(text))
    assert (maschine.studio / "bin/studio").is_file() and _schritt(maschine, capsys)[0].endswith("einmal einrichten")
    _teile(maschine)
    (maschine.ort / "avds").write_text("")
    voll.free = 6.4e9
    was, text = _schritt(maschine, capsys)
    assert was == "Platz schaffen" and "ein virtuelles Handy braucht etwa 8 GB" in text


def test_was_flutter_am_android_teil_stoert(maschine, kvm, capsys):
    maschine.lege(maschine.studio / "bin/studio", "#!/bin/sh\n")
    _teile(maschine)
    kopf = "[✗] Android toolchain - develop for Android devices\n"
    (maschine.ort / "doctor").write_text(kopf + "    ✗ No Java Development Kit (JDK) found; You must have …\n")
    was, text = _schritt(maschine, capsys)
    assert was == "Flutter zeigen, wo Android Studio liegt"
    _tippen(maschine, _zeile(text))
    assert maschine.aufrufe("config") == [["config", f"--android-studio-dir={maschine.studio}"]]
    (maschine.ort / "doctor").write_text(kopf + "    • Platform android-36\n    ✗ etwas ganz anderes\n\n[✓] Chrome\n")
    was, text = _schritt(maschine, capsys)
    assert was == "Was Flutter noch stört" and text.endswith("Berater:\n    ✗ etwas ganz anderes")


def test_die_fassung_von_android_steht_im_installierten_flutter(maschine, kvm, capsys):
    maschine.lege(maschine.ort / "packages/flutter_tools/lib/src/android/gradle_utils.dart",
                  "const compileSdkVersion = '37';\nconst compileSdkVersionInt = 37;\n")
    maschine.lege(maschine.studio / "bin/studio", "#!/bin/sh\n")
    _teile(maschine, 36)
    was, text = _schritt(maschine, capsys)
    assert _kreuze(text) == ["die Zeile mit API Level 37 (oder 37.0, nicht 37.1)"] and "SDK Tools" not in text
    _teile(maschine, 37)
    (maschine.ort / "avds").write_text("")
    assert _schritt(maschine, capsys)[0] == "Ein virtuelles Handy anlegen"


@nur_linux
def test_ohne_beschleunigung_geht_es_mit_einem_echten_handy_weiter(maschine, kvm, capsys):
    """Keine Sackgasse: Der Hinweis kommt vor dem Laden, und das Handy am Kabel bringt den Menschen ans Ziel."""
    kvm.unlink()
    was, text = _schritt(maschine, capsys)
    assert was == "Android Studio laden" and "auf einem echten Handy am Kabel" in text
    maschine.lege(maschine.studio / "bin/studio", "#!/bin/sh\n")
    _teile(maschine)
    was, text = _schritt(maschine, capsys)
    assert was == "Die Beschleunigung einschalten" and "nimm ein echtes Handy am Kabel" in text
    for zustand in ("unauthorized", "device"):
        maschine.handy(f"4A111FDAS0\t{zustand}")
        assert flutterapp.android([], maschine.projekt) == 0
        text = capsys.readouterr().out
        assert "Ein Handy läuft oder hängt am Kabel." in text and "virtuelle" not in text
        assert text.endswith('werkbank.py app; echo "Exit $?"\n')
    assert not maschine.aufrufe("emulators")


def test_startet_das_virtuelle_handy_gerade_startet_es_kein_zweites(maschine, kvm, capsys):
    maschine.lege(maschine.studio / "bin/studio", "#!/bin/sh\n")
    _teile(maschine)
    (maschine.ort / "avds").write_text("Medium_Phone\n")
    maschine.handy("emulator-5554\toffline")
    assert flutterapp.android([], maschine.projekt) == 0 and not maschine.aufrufe("emulators")
    assert "Ein Handy läuft" in capsys.readouterr().out


@pytest.mark.parametrize("lage, grund", [("startet-nicht", "The Android emulator exited"),
                                         ("kennt-es-nicht", "No emulator found")])
def test_das_virtuelle_handy_startet_nicht(maschine, kvm, capsys, lage, grund):
    maschine.lege(maschine.studio / "bin/studio", "#!/bin/sh\n")
    _teile(maschine)
    (maschine.ort / "avds").write_text("Medium_Phone\n")
    (maschine.ort / "lage").write_text(lage)
    assert flutterapp.android([], maschine.projekt) == 1
    text = capsys.readouterr().out
    assert f"startet nicht. Kopier das in den Chat mit dem Berater:\n{grund}" in text


def test_was_der_mensch_eingestellt_hat_gilt(maschine, kvm, monkeypatch, tmp_path):
    assert flutterapp.studio_ordner() is None and flutterapp.sdk_ordner() == flutterapp.Path.home() / (
        "Library/Android/sdk" if sys.platform == "darwin" else "Android/Sdk")
    monkeypatch.setenv("ANDROID_HOME", str(tmp_path / "umgebung"))
    assert flutterapp.sdk_ordner() == tmp_path / "umgebung"
    (tmp_path / "studio").mkdir()
    maschine.lege(maschine.heim / ".config/flutter/settings", json.dumps(
        {"android-sdk": str(tmp_path / "sdk"), "android-studio-dir": str(tmp_path / "studio")}))
    assert flutterapp.sdk_ordner() == tmp_path / "sdk" and flutterapp.studio_ordner() == tmp_path / "studio"


# --- (6) Mit echtem Flutter ------------------------------------------------------------------------------------------

APP = """import 'package:material_ui/material_ui.dart';

void main() => runApp(const MaterialApp(home: Scaffold(body: Center(child: Text('Hallo')))));
"""


def test_echt_im_browser_modus(tmp_path):
    """Das Gerüst, die App, ihre Seite, neu laden, Strg+C: alles weg, die Adresse wieder frei."""
    if not shutil.which("flutter"):
        pytest.skip("Flutter fehlt")
    projekt = tmp_path / f"probe_{os.getpid()}"
    projekt.mkdir()
    zeilen = []
    if not flutterprojekt.anlegen(projekt, ausgabe=zeilen.append):
        pytest.skip("Die Pakete der App sind nicht da: " + zeilen[-1][:200])
    (projekt / "src/main.dart").write_text(APP, encoding="utf-8")
    (projekt / "werkbank.toml").write_text('[techstack]\nstack = "flutter"\n')
    with Terminal(types.SimpleNamespace(ort=tmp_path), "app", "--web", "--ohne-browser", ordner=projekt) as t:
        t.warte("Strg+C   beendet sie\n", "\nExit ", frist=300)
        if re.search(r"host lookup|SocketException|Flutter lädt noch einen Teil[\s\S]*\nExit ", t.text):
            pytest.skip("Flutter hat seine Teile für den Browser noch nie geladen, und das Netz fehlt")
        rahmen, adresse = (re.search(satz + r" (http://127\.0\.0\.1:\d+/)\n", t.text).group(1)
                           for satz in ("Die App läuft:", "im ganzen Fenster:"))
        with urllib.request.urlopen(rahmen, timeout=60) as antwort:  # Welle S98 (Kit-BL-692)
            assert f'<iframe src="{adresse}"'.encode() in antwort.read()
        with urllib.request.urlopen(adresse, timeout=60) as antwort:
            assert antwort.headers["X-Frame-Options"] is None, "Flutter lässt sich in einem Rahmen zeigen"
        # die Seite, der Teil, der sie zeichnet, und die Schrift kommen von dieser Maschine, nicht von Google
        for datei, stueck in (("", b"flutter_bootstrap.js"), ("flutter_bootstrap.js", b'"useLocalCanvasKit":true'),
                              ("canvaskit/canvaskit.js", b"CanvasKit"),
                              ("assets/FontManifest.json", b"fonts/Roboto-Regular.ttf")):
            with urllib.request.urlopen(adresse + datei, timeout=60) as antwort:
                assert stueck in antwort.read(), datei
        (projekt / "src/main.dart").write_text(APP.replace("Hallo", "Moin"), encoding="utf-8")
        t.taste("r")
        t.warte(f"die App ist aber nirgends offen: {rahmen}")
        t.taste("\x03")
        t.warte("Exit 0\n")
        assert t.text.endswith("Die App ist beendet.\nExit 0\n") and t.leer() and t.wie_vorher()
        assert not [s for s in ENGLISCH if s in t.text], t.text
    port = int(re.search(r":(\d+)/$", adresse).group(1))
    assert flutterapp._frei(port)
    with pytest.raises(OSError):
        socket.create_connection((flutterapp.HOST, port), timeout=2).close()
