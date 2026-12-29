"""Eine App in Flutter ausprobieren, im Browser oder auf einem Handy (Skizze H, Wellen S92 und S94, Kit-BL-396).

DER ANLASS
    Der Owner will seine App sehen und bedienen, auch auf einem virtuellen Handy (Android Emulator), und ist Anwender,
    kein Techniker: `flutter run` verlangt ein Gerät, einen Schalter und Englisch, und bis ein virtuelles Handy läuft,
    fehlen auf einer frischen Maschine ein halbes Dutzend Teile. Das Kit führt ihn, je Aufruf einen Schritt weiter.

app: DIE APP STARTEN
    `python3 team/werkbank/werkbank.py app` im Ordner des Projekts. Läuft ein virtuelles Handy oder hängt ein echtes am
    Kabel, startet die App dort, sonst im Browser, so breit wie ein Handy (handyrahmen.py, Kit-BL-692); --web nimmt
    immer den Browser, --breit zeigt sie dort im ganzen Fenster, --ohne-browser zeigt nur die Adresse.

    1. Es braucht src/main.dart (das baut das T.E.A.M.), Flutter und das Gerüst; fehlt am Gerüst etwas, legt
       flutterprojekt.py es an.
    2. Im Browser hat jede App ihre eigene feste Adresse (http://127.0.0.1:<Port>): Der Browser bewahrt, was die App
       speichert, je Adresse auf; mit wechselnder Adresse wäre jedes Mal alles weg. Alles, was die App lädt, kommt von
       dieser Maschine, nichts von Google.
    3. Die Tasten gehen an Flutter: r lädt die App nach einer Änderung am Code neu, R startet sie von vorn; Strg+C
       beendet sie. Seine Meldungen auf Englisch kommen auf Deutsch an, Fehler im Code Zeichen für Zeichen, ohne die
       Zeilen aus dem Innern von Flutter.
    4. Fehler der App stehen auch im Protokoll des Handys, gleich ob sie von hier oder über ihr Symbol aufging: Dort
       liest sie `werkbank.py handy` (flutterhandy.py, Kit-BL-682). Flutter schickte sie sonst nur an dieses Terminal.
    5. Geht dabei das virtuelle Handy aus, sagt es das, und wie es weitergeht (Kit-BL-681): Stürzt es ab, sieht das für
       den Menschen sonst aus, als wäre die App schuld.

    Ohne Terminal, etwa im Aufruf des Beraters, startet es nichts und zeigt die Zeile für den Menschen (Exit 46): Die
    App läuft, bis er sie beendet.

android: BIS ZUM VIRTUELLEN HANDY
    `python3 team/werkbank/werkbank.py android` prüft der Reihe nach, was fehlt, und nennt genau einen nächsten Schritt
    (Exit 46): Platz, Android Studio, sein Assistent, die Teile aus dem SDK Manager, die Lizenzen, die Beschleunigung
    (/dev/kvm), ein virtuelles Handy. Fehlt nichts mehr, startet es das virtuelle Handy (Exit 0). Es lädt und
    installiert nichts selbst, nimmt keine Lizenz an und bekommt nie root: Alles liegt im Ordner des Menschen; eine
    Zeile für root zeigt es nur, wenn er /dev/kvm nicht benutzen darf. Hängt ein echtes Handy am Kabel, braucht es die
    beiden letzten Schritte nicht; darum kommt die Beschleunigung erst dann, wenn adb da ist und es bemerkt.

    Exit 0 gut · 1 die App oder das virtuelle Handy startet nicht, der Grund steht darüber · 2 Aufruf falsch oder kein
    Projekt in Flutter · 3 es fehlt etwas (Flutter, src/main.dart, das Gerüst) · 46 an dich: der Schritt, der da steht.
"""
import contextlib
import json
import os
import queue
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import zlib
from pathlib import Path

import datenbank
import flutterprojekt
import handyrahmen
import kitpfade
import wege

EXIT_OK, EXIT_STARTET_NICHT, EXIT_AUFRUF, EXIT_FEHLT, EXIT_AN_DICH = 0, 1, 2, 3, 46
BEFEHL = f"{kitpfade.PYTHON} team/werkbank/werkbank.py"
SCHALTER = ("--web", "--breit", "--ohne-browser")
START = "src/main.dart"
HOST = "127.0.0.1"
ERSTER_PORT, PORTS = 8000, 1000
LEBT_S = 30  # so lange ohne eine Zeile von Flutter, dann sagt es, dass es noch dabei ist
ENDE_S = 6  # so lange darf Flutter nach Strg+C aufräumen, bevor das Kit nachhilft
HANDY_S = 180  # so lange wartet es auf ein Handy, das gerade startet
ABSTURZ_S = 30  # geht das virtuelle Handy so kurz nach dem Start der App aus, hat es niemand selbst geschlossen
STUDIO_SEITE = "https://developer.android.com/studio"
PLATZ_STUDIO_GB = 20  # Android Studio, sein SDK, ein virtuelles Handy und was Flutter beim ersten Bauen lädt
PLATZ_HANDY_GB = 8  # das virtuelle Handy; unter 5 GB startet es gar nicht erst
API = 36  # gegen diese Fassung von Android baut Flutter 3.50; die des installierten steht in api()
BAUWERKZEUGE = (28, 0, 3)  # die ältesten, die Flutter nimmt
KVM = "/dev/kvm"
WILLKOMMEN = "Im Fenster „Welcome to Android Studio“ klickst du auf „More Actions“, dann auf"

# Was flutter run auf Englisch sagt: (Anfang der Zeile, was der Mensch liest; None: nichts). Alles andere kommt an, wie
# es ist: Es sind Fehler im Code oder das, was die App selbst ausgibt.
SAETZE = [(re.compile(muster), satz) for muster, satz in (
    (r"Launching .* in \w+ mode\.\.\.", None),
    (r"Waiting for connection from debug service on ", None),
    (r"The web-server device requires the Dart Debug Chrome extension", None),
    (r"Flutter run key commands\.$", None),
    (r"[rRhdcqv] (Hot re|List all|Detach|Clear the|Quit|Open Flutter)", None),
    (r"(Debug service listening on|A Dart VM Service on|The Flutter DevTools debugger)", None),
    (r"(Resolving dependencies|Downloading packages|Got dependencies|Try `flutter pub )", None),
    (r"(\d+ packages? ha(s|ve) newer|  \S+ \S+ \(\S+ available\)$)", None),
    (r"Downloading ", "Flutter lädt noch einen Teil aus dem Netz, das ist nur beim ersten Mal so."),
    (r"Waiting for another flutter command", "Flutter arbeitet gerade noch an etwas anderem, ich warte."),
    (r"Performing hot (reload|restart)\.\.\.", None),
    (r"Reloaded (application|\d+)", "Neu geladen."),
    (r"Restarted application", "Von vorn gestartet."),
    (r"Recompile complete\. No client", "Der neue Code ist übersetzt, die App ist aber nirgends offen: {adresse}"),
    (r"Recompile complete\. Page", "Der neue Code ist übersetzt. Lade die Seite im Browser neu (F5)."),
    (r"Try again after fixing", "Die App läuft weiter, noch mit dem alten Code."),
    (r"Failed to compile application", "Darum startet die App nicht."),
    (r"Application finished", None),
    (r"(Running Gradle task|Checking the license|License for package|Preparing \"Install|\"Install )", None),
    (r".*Built build[/\\]app[/\\]outputs", "Die App ist gebaut und kommt jetzt auf das Handy."),
    (r"(Installing |Syncing files to device |[DVW]/|I/(?!flutter))", None),
    (r"Lost connection to device", "Die Verbindung zum Handy ist weg."),
)]
# So beginnt eine Zeile, die vom Handy selbst kommt: was die App ausgibt und was Flutter darin meldet. Davon weg bleibt,
# was dem Menschen nichts sagt: das Innere von Flutter in einem Fehler und der lange Hinweis, dass Impeller aus ist (das
# trägt flutterprojekt.py ein, Kit-BL-680)
VOM_HANDY = re.compile(r"[VDIWEF]/(flutter|AndroidRuntime) *\( *\d+\): ?")
RAUSCHEN = re.compile(
    r"\s*$|\[(IMPORTANT|INFO|WARNING):flutter/|The Dart VM service is listening|"
    r" +(The application opted out of|`--no-enable-impeller`|`io\.flutter\.embedding\.android\.EnableImpeller`|"
    r"These options are going|the explicit opt-out|the issue\.$|https://github\.com/flutter/flutter/issues/new)|"
    r"#\d+ .*\((dart:|package:(flutter|material_ui|cupertino_ui)/)|\s+at ")
BEREIT_WEB = re.compile(r"is being served at (http\S+)")
BEREIT_HANDY = re.compile(r"Flutter run key commands\.")
FEHLER = re.compile(r"\.dart:\d+:\d+: Error: |FAILURE: |Error: |Exception|EXCEPTION|\[!\]")
FLUTTER_FEHLER = "Flutter meldet einen Fehler. Kopier die Zeilen darunter in den Chat mit dem Berater:"
APP_FEHLER = ("Die App meldet einen Fehler. Sag dem Berater, was du gerade getan hast; die Meldung darunter liest er "
              "selbst\nvom Handy (werkbank.py handy):")
TASTEN = ("\n  r        lädt sie nach einer Änderung am Code neu\n  R        startet sie von vorn\n"
          "  Strg+C   beendet sie\n")

# Ohne diesen Schalter bekommt Fehler der Oberfläche nur, wer die App von hier gestartet hat, und niemand, wenn der
# Mensch sie auf dem Handy über ihr Symbol öffnet; Flutter nimmt ihn selbst, wenn kein Entwickler dranhängt
ALLES_INS_PROTOKOLL = "--dart-define=flutter.inspector.structuredErrors=false"
HANDY_AUS = """
Das virtuelle Handy läuft nicht mehr. So startest du es wieder:
    {android}"""
HANDY_ABGESTUERZT = """
Das virtuelle Handy ist abgestürzt, das liegt nicht an deiner App. Starte es neu, danach die App wie eben:
    {android}
Stürzt es wieder ab, nimm so lange den Browser, dort ist es dieselbe App, und sag es dem Berater:
    {web}"""

WARTET = {"offline": "Das virtuelle Handy startet noch, ich warte darauf.",
          "device": "Das Handy startet noch, ich warte darauf.",
          "unauthorized": "Dein Handy fragt gerade, ob dieser Computer darf. Tipp dort auf „Zulassen“, ich warte."}
NICHT_ERLAUBT = ("Dein Handy hängt am Kabel, aber dein Benutzer darf nicht darauf zugreifen. Die Regel dafür "
                 "installiert nur root,\nalso du selbst: {zeile}; echo \"Exit $?\"\n"
                 "Danach zieh das Kabel ab und steck es wieder an.")

KVM_FEHLT = """\
Dein Prozessor darf virtuelle Handys gerade nicht beschleunigen, und ohne das sind sie unbenutzbar langsam. Meist ist es
nur im BIOS ausgeschaltet: Starte den Rechner neu, drück beim Start Entf oder F2 und schalt die Virtualisierung ein (bei
Intel heißt sie VT-x, bei AMD SVM). Geht das nicht, nimm ein echtes Handy am Kabel; wie, steht im Howto unter „Flutter
und Android“."""
KVM_HINWEIS = """
Vorher gut zu wissen: Dein Prozessor darf virtuelle Handys gerade nicht beschleunigen. Meist lässt sich das später im
BIOS einschalten; sonst läuft die App nur auf einem echten Handy am Kabel. Android Studio brauchst du für beides."""
KVM_ABMELDEN = """\
Dein Benutzer steht schon in der Gruppe kvm. Es gilt, sobald du dich einmal vom Rechner ab- und wieder anmeldest."""
KVM_ERLAUBEN = """\
Dein Benutzer darf die Beschleunigung für virtuelle Handys noch nicht benutzen. Das ändert nur root, also du selbst
({werkzeug} fragt nach {wessen}):
    {zeile}; echo "Exit $?"
Es gilt, sobald du dich danach einmal vom Rechner ab- und wieder anmeldest."""
STUDIO_LADEN = f"""\
1. Öffne {STUDIO_SEITE} im Browser und klick auf „Download Android Studio“.
2. Lies die Bedingungen von Google, stimm ihnen zu und speichere die Datei für Linux (1,6 GB), ohne sie zu öffnen."""
STUDIO_AUSPACKEN = """\
Die Datei ist geladen. Pack sie in deinen Ordner aus, das dauert etwa eine Minute:
    tar -xf {datei} -C ~; echo "Exit $?\""""
STUDIO_VERSCHIEBEN = """\
Es liegt ausgepackt bei deinen Downloads, dort findet Flutter es nicht. Verschieb es:
    mv {von} ~/android-studio; echo "Exit $?\""""
ASSISTENT = """\
{oeffnen}
Beim ersten Mal kommt ein Assistent auf Englisch:
  - Alte Einstellungen übernimmst du nicht: „Do not import settings“.
  - Ob Google Daten über die Benutzung bekommt, entscheidest du: „Don't send“ heißt nein.
  - Dann „Next“, „Standard“ und wieder „Next“.
  - Auf der Seite „License Agreement“ liest du die Lizenzen, nimmst jede an („Accept“) und klickst auf „Finish“.
Dann lädt er, was Android braucht. Am Ende bleibt das Fenster „Welcome to Android Studio“ stehen."""
LIZENZEN = """\
Android verlangt, dass du seine Lizenzen selbst liest und annimmst (je Lizenz y und die Eingabetaste):
    flutter doctor --android-licenses; echo "Exit $?"
Steht dabei auf Englisch ein Tipp zu „android init“: Den brauchst du nicht. Er legte in jedes KI-Programm auf deinem
Rechner eine Anleitung von Google. Was auf dem Handy los ist, liest dein Berater mit werkbank.py handy."""
JAVA = """\
Java bringt Android Studio mit, Flutter findet es nur noch nicht. Sag ihm, wo es liegt:
    flutter config --android-studio-dir={studio}; echo "Exit $?\""""
HANDY_ANLEGEN = """\
{oeffnen}
{willkommen} „Virtual Device Manager“
und auf das Plus. Wähl ein Handy, etwa „Medium Phone“, dann „Next“. Als „System Image“ nimmst du das empfohlene; das
Zeichen zum Laden daneben holt es (gut 2 GB). Zum Schluss „Finish“."""


class _Ende(KeyboardInterrupt):
    """Das Kit soll aufhören, ohne dass Strg+C auch bei Flutter ankam (SIGTERM)."""


def _sag(text=""):
    print(text, flush=True)


def _fahren(befehl, frist=60):
    """Die Ausgabe eines Programms als Text; leer, wenn es nicht läuft oder zu lange braucht."""
    try:
        lauf = subprocess.run(befehl, env=flutterprojekt.umgebung(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", timeout=frist, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return lauf.stdout


def _flutter(*argumente):
    """Der Befehl für flutter; ohne die Frage nach einer neueren Fassung."""
    return [shutil.which("flutter") or "flutter", "--no-version-check", *argumente]


def _kurz(pfad):
    """Ein Pfad, wie ihn der Mensch tippt: ~/… für alles in seinem Ordner."""
    with contextlib.suppress(ValueError):
        return "~/" + shlex.quote(Path(pfad).relative_to(Path.home()).as_posix())
    return shlex.quote(str(pfad))


def zeile(wurzel, verb):
    """Die Zeile, die der Mensch für einen der beiden Befehle in sein Terminal kopiert."""
    return f'cd {_kurz(wurzel)} && {BEFEHL} {verb}; echo "Exit $?"'


def _vorher(verb, argv, erlaubt, wurzel, braucht_flutter=True):
    """Was für jeden Befehl gilt: der Aufruf, ein Projekt in Flutter, Flutter selbst. None oder der Exit-Code."""
    if set(argv) - set(erlaubt):
        schalter = "".join(f" [{s}]" for s in erlaubt)
        print(f"Aufruf: werkbank.py {verb}{schalter} (im Ordner eines Projekts in Flutter)", file=sys.stderr)
        return EXIT_AUFRUF
    if wege.stack_oder_python(wurzel) != "flutter":
        print(f'{verb}: nur für ein Projekt in Flutter (stack = "flutter" in werkbank.toml).', file=sys.stderr)
        return EXIT_AUFRUF
    if braucht_flutter and not shutil.which("flutter"):
        _sag(flutterprojekt.flutter_fehlt())
        return EXIT_FEHLT
    return None


# --- app: auf welchem Handy ------------------------------------------------------------------------------------------

def handys():
    """Die Handys, auf denen die App laufen kann, das echte vor dem virtuellen: je ein dict mit id, name, emulator."""
    text = _fahren(_flutter("devices", "--machine"))
    for m in re.finditer(r"(?m)^\[", text):
        with contextlib.suppress(ValueError, AttributeError):
            alle = json.JSONDecoder().raw_decode(text[m.start():])[0]
            android = [g for g in alle if str(g.get("targetPlatform", "")).startswith("android")]
            return sorted((g for g in android if g.get("isSupported")), key=lambda g: bool(g.get("emulator")))
    return []


def _am_rechner(adb):
    """[(Gerät, Zustand)] aus adb devices; leer ohne adb."""
    if not Path(adb).is_file():
        return []
    text = _fahren([str(adb), "devices"])
    if "daemon started" in text:  # sein Dienst lief noch nicht; ein Handy sieht er erst einen Augenblick später
        time.sleep(2)
        text = _fahren([str(adb), "devices"])
    return [tuple(z.split("\t", 1)) for z in text.splitlines() if "\t" in z]


def _hochgefahren(adb, geraet):
    return _fahren([str(adb), "-s", geraet, "shell", "getprop", "sys.boot_completed"]).strip() == "1"


def auf_handy_warten(adb, frist=HANDY_S, pause=2):
    """Wartet, bis ein Handy bedient werden kann, das gerade startet oder noch fragt, ob dieser Computer darf. Hängt
    keins dran, ist es sofort vorbei; nach der Frist geht es ohne Handy weiter."""
    gesagt, ende = "", time.monotonic() + frist
    while True:
        liste = _am_rechner(adb)
        if not liste or any(zustand == "device" and _hochgefahren(adb, geraet) for geraet, zustand in liste):
            return
        zustand = liste[0][1]
        if zustand.startswith("no permissions"):
            _sag(NICHT_ERLAUBT.format(zeile=datenbank.als_root("apt install -y android-sdk-platform-tools-common")))
            return
        satz = WARTET.get(zustand, WARTET["offline"])
        if satz != gesagt:
            _sag(satz)
            gesagt = satz
        if time.monotonic() > ende:
            _sag("Das dauert zu lange, es geht ohne Handy weiter.")
            return
        time.sleep(pause)


# --- app: im Browser -------------------------------------------------------------------------------------------------

def port_der_app(wurzel):
    """Der feste Port der App, aus dem Namen ihres Pakets: Der Browser bewahrt, was sie speichert, je Adresse auf."""
    with contextlib.suppress(OSError):
        text = (Path(wurzel) / "pubspec.yaml").read_text(encoding="utf-8", errors="replace")
        m = re.search(r"(?m)^name:\s*(\S+)", text)
        if m:
            return ERSTER_PORT + zlib.crc32(m.group(1).encode("utf-8")) % PORTS
    return ERSTER_PORT


def _frei(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if os.name == "posix":  # ein eben beendeter Server hält seinen Port sonst noch eine Weile
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind((HOST, port))
        except OSError:
            return False
    return True


def _laeuft_schon(adresse):
    """Ob unter der Adresse schon eine App in Flutter antwortet."""
    try:
        with urllib.request.urlopen(adresse, timeout=5) as antwort:
            return b"flutter_bootstrap.js" in antwort.read(100_000)
    except (OSError, ValueError):
        return False


def oeffnen(adresse):
    """Öffnet die Adresse im Browser des Menschen; False, wenn es keinen Bildschirm oder kein Programm dafür gibt."""
    if os.name == "nt":
        os.startfile(adresse)
        return True
    programm = shutil.which("open" if sys.platform == "darwin" else "xdg-open")
    schirm = sys.platform == "darwin" or os.environ.get("WAYLAND_DISPLAY") or os.environ.get("DISPLAY")
    if not programm or not schirm:
        return False
    # in einer eigenen Sitzung: Strg+C beendet die App, nicht den Browser
    subprocess.Popen([programm, adresse], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL, start_new_session=True)
    return True


def _im_browser(wurzel, zeigen, breit=False):
    """Startet die App im Browser, seit Welle S98 (Kit-BL-692) im Rahmen eines Handys, mit breit im ganzen Fenster."""
    fest = port_der_app(wurzel)
    port, adresse = fest, f"http://{HOST}:{fest}/"
    if not _frei(port):
        if _laeuft_schon(adresse):
            wo = "" if breit else handyrahmen.laufende(fest + PORTS)
            _sag(f"Die App läuft schon, in einem anderen Terminal: {wo or adresse}")
            if zeigen:
                oeffnen(wo or adresse)
            return EXIT_OK
        port = next((p for p in range(fest + 1, fest + PORTS) if _frei(p)), 0)
        _sag(f"Die Adresse {adresse} hat gerade ein anderes Programm, ich nehme eine andere. Was du in der App\n"
             "gespeichert hast, siehst du dort nicht; es ist wieder da, sobald die Adresse frei ist.")
    _sag("Die App startet im Browser. Zuerst übersetzt Flutter sie, das dauert etwa eine halbe Minute.")

    def bereit(treffer):
        ganz = treffer.group(1).rstrip("/") + "/"
        rahmen = "" if breit else handyrahmen.starten(ganz, port=fest + PORTS)
        wo = rahmen or ganz
        _sag(f"\nDie App läuft: {wo}" + (f"\nDort ist sie so breit wie auf einem Handy; im ganzen Fenster: {ganz}"
                                        if rahmen else ""))
        if zeigen and oeffnen(wo):
            _sag("Dein Browser öffnet sie jetzt; bis sie dort zu sehen ist, dauert es ein paar Sekunden.")
        else:
            _sag("Öffne diese Adresse in deinem Browser.")
        _sag(TASTEN)
        return wo
    return laufen(_flutter("run", "-d", "web-server", "--web-port", str(port), "--web-hostname", HOST,
                           "--no-web-resources-cdn", *_ziel(wurzel)),
                  wurzel, BEREIT_WEB, bereit, "Flutter übersetzt die App")


def _auf_dem_handy(wurzel, geraet):
    _sag(f"Die App startet auf {geraet.get('name') or geraet['id']}. Beim ersten Mal lädt Flutter dafür gut ein GB aus "
         "dem Netz\nund baut lange, das dauert leicht zehn Minuten; danach geht es schnell.")

    seit = []

    def bereit(_):
        seit.append(time.monotonic())
        _sag("\nDie App läuft auf dem Handy.\n" + TASTEN)
        return ""
    code = laufen(_flutter("run", "-d", geraet["id"], ALLES_INS_PROTOKOLL, *_ziel(wurzel)), wurzel, BEREIT_HANDY,
                  bereit, "Flutter baut die App")
    if not geraet.get("emulator") or (geraet["id"], "device") in _am_rechner(_adb(sdk_ordner())):
        return code
    if seit and time.monotonic() - seit[0] > ABSTURZ_S:
        _sag(HANDY_AUS.format(android=zeile(wurzel, "android")))
        return code
    _sag(HANDY_ABGESTUERZT.format(android=zeile(wurzel, "android"), web=zeile(wurzel, "app --web")))
    return EXIT_STARTET_NICHT


def _ziel(wurzel):
    """Ohne den Verweis lib (Windows ohne das Recht dazu) braucht Flutter den Pfad zum Start."""
    return [] if (Path(wurzel) / "lib" / "main.dart").is_file() else ["-t", START]


# --- app: flutter run im Terminal des Menschen -----------------------------------------------------------------------

def quelle(text, name="", wurzel=None):
    """Der Text mit den Pfaden, wie sie im Projekt heißen: lib ist der Verweis auf src, package:<name>/ meint lib."""
    if name:
        text = text.replace(f"package:{name}/", "src/")
    if wurzel:
        text = re.sub(re.escape(Path(wurzel).as_uri()) + r"/(lib|src)/", "src/", text)
    return re.sub(r"(^|[\s'(/])lib/(?=[\w./-]+\.dart\b)", r"\1src/", text)


def paket(wurzel):
    """Der Name, unter dem Dart den Code der App kennt; leer ohne."""
    with contextlib.suppress(OSError):
        return flutterprojekt.name_aus(Path(wurzel) / "pubspec.yaml") or ""
    return ""


def _uebersetzt(roh, adresse="", name="", wurzel=None):
    """Was der Mensch von einer Zeile aus flutter run liest, und ob der Satz vom Kit ist; (None, True) für nichts. name:
    das Paket der App."""
    vom_handy = VOM_HANDY.match(roh)
    if vom_handy:
        text = roh[vom_handy.end():]
        return (None, True) if RAUSCHEN.match(text) else (quelle(text, name, wurzel), False)
    for muster, satz in SAETZE:
        if muster.match(roh):
            return (satz.format(adresse=adresse) if satz else None), True
    if not roh.strip():
        return None, True
    return quelle(roh, name, wurzel), False


def _mit_uns_sterben():
    """Nur unter Linux: Stirbt dieser Prozess, ohne aufzuräumen, beendet der Kern auch Flutter."""
    with contextlib.suppress(Exception):
        import ctypes
        ctypes.CDLL(None).prctl(1, signal.SIGTERM)  # PR_SET_PDEATHSIG


@contextlib.contextmanager
def _terminal_wie_vorher():
    """Flutter liest die Tasten einzeln und ohne Echo; bricht es ab, bliebe das Terminal des Menschen so."""
    vorher = None
    with contextlib.suppress(Exception):  # kein Terminal, oder Windows ohne termios
        import termios
        vorher = termios.tcgetattr(sys.stdin.fileno())
    try:
        yield
    finally:
        if vorher is not None:
            with contextlib.suppress(Exception):
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, vorher)


def _beenden(prozess, gleich=False):
    """Wartet, bis Flutter aufgeräumt hat (Strg+C kam auch bei ihm an), und hilft sonst nach."""
    alt = None
    with contextlib.suppress(ValueError):  # nur im Haupt-Thread; ein zweites Strg+C stört das Aufräumen dann nicht
        alt = signal.signal(signal.SIGINT, signal.SIG_IGN)
    try:
        for nachhelfen in ([] if gleich else [lambda: None]) + [prozess.terminate, prozess.kill]:
            nachhelfen()
            with contextlib.suppress(subprocess.TimeoutExpired):
                return prozess.wait(ENDE_S)
        return prozess.wait()
    finally:
        if alt is not None:
            signal.signal(signal.SIGINT, alt)


def laufen(befehl, wurzel, bereit, wenn_bereit, was):
    """Fährt flutter run, bis der Mensch es beendet: Seine Tasten gehen an Flutter, dessen Zeilen kommen übersetzt an.
    bereit: das Muster der Zeile, ab der die App bedient werden kann; wenn_bereit bekommt den Treffer und liefert die
    Adresse. was: was Flutter bis dahin tut. Der Exit-Code."""
    # SimpleQueue, nicht Queue (Welle S106): Kommt Strg+C, während Queue.get ihre Sperre gerade abgibt, wird daraus ein
    # RuntimeError, und der Mensch sieht einen Traceback; kit-test.sh traf es einmal unter Last
    zeilen, adresse, laeuft, gemeldet, name = queue.SimpleQueue(), "", False, False, paket(wurzel)
    prozess = subprocess.Popen(befehl, cwd=wurzel, env=flutterprojekt.umgebung(), stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
                               preexec_fn=_mit_uns_sterben if sys.platform == "linux" else None)

    def lesen():
        for roh in prozess.stdout:
            zeilen.put(roh.rstrip("\r\n"))
        zeilen.put(None)
    threading.Thread(target=lesen, daemon=True).start()
    start = zuletzt = time.monotonic()
    try:
        while True:
            try:
                roh = zeilen.get(timeout=1)
            except queue.Empty:
                if not laeuft and time.monotonic() - zuletzt >= LEBT_S:
                    zuletzt = time.monotonic()
                    _sag(f"… {was}, noch dabei ({(zuletzt - start) / 60:.1f} min)".replace(".", ","))
                continue
            zuletzt = time.monotonic()
            if roh is None:
                break
            treffer = None if laeuft else bereit.search(roh)
            if treffer:
                laeuft, adresse = True, wenn_bereit(treffer)
                continue
            text, vom_kit = _uebersetzt(roh, adresse, name, wurzel)
            if text is None:
                continue
            if not vom_kit and not gemeldet and FEHLER.search(text):
                _sag(APP_FEHLER if VOM_HANDY.match(roh) else FLUTTER_FEHLER)
            gemeldet = not vom_kit and (gemeldet or bool(FEHLER.search(text)))
            _sag(text)
        code = _beenden(prozess)
    except KeyboardInterrupt as e:
        laeuft, code = True, 0
        _beenden(prozess, gleich=isinstance(e, _Ende))
    except BaseException:
        _beenden(prozess, gleich=True)
        raise
    if laeuft:
        _sag("Die App ist beendet.")
    return EXIT_OK if code == 0 else EXIT_STARTET_NICHT


def _aufhoeren(*_):
    raise _Ende


def app(argv, wurzel=None):
    """Der Befehl `werkbank.py app [--web] [--breit] [--ohne-browser]`; der Exit-Code (siehe oben)."""
    wurzel = Path(wurzel or os.getcwd()).resolve()
    code = _vorher("app", argv, SCHALTER, wurzel)
    if code is not None:
        return code
    if not (wurzel / START).is_file():
        _sag(f"Es gibt noch keine App: {START} fehlt. Sie entsteht mit der ersten Kaskade, die etwas auf den "
             "Bildschirm bringt.")
        return EXIT_FEHLT
    if not sys.stdin.isatty():
        _sag("Die App startet der Mensch selbst, in seinem eigenen Terminal; sie läuft, bis er sie mit Strg+C beendet:"
             f"\n    {zeile(wurzel, 'app')}")
        return EXIT_AN_DICH
    if flutterprojekt.fehlt(wurzel) and not flutterprojekt.anlegen(wurzel, ausgabe=_sag):
        return EXIT_FEHLT
    with contextlib.suppress(ValueError):  # nur im Haupt-Thread
        signal.signal(signal.SIGTERM, _aufhoeren)
    geraet = None
    try:
        if not {"--web", "--breit"} & set(argv):
            sdk = sdk_ordner()
            if _am_rechner(_adb(sdk)):
                auf_handy_warten(_adb(sdk))
                geraet = next(iter(handys()), None)
            elif _virtuelle(sdk):
                _sag(f"Lieber auf dem virtuellen Handy? Dann erst {BEFEHL} android, danach wieder dieser Befehl.")
        with _terminal_wie_vorher():
            if geraet:
                return _auf_dem_handy(wurzel, geraet)
            return _im_browser(wurzel, "--ohne-browser" not in argv, "--breit" in argv)
    except KeyboardInterrupt:  # bevor Flutter lief
        return EXIT_OK


# --- android: was es auf der Maschine gibt ---------------------------------------------------------------------------

def _exe(name):
    return f"{name}.exe" if os.name == "nt" else name


def _adb(sdk):
    return sdk / "platform-tools" / _exe("adb")


def einstellungen():
    """Was mit flutter config eingestellt ist (android-sdk, android-studio-dir); leer ohne."""
    heim = Path(os.environ.get("APPDATA") or Path.home()) if os.name == "nt" else Path.home()
    ordner = Path(os.environ.get("XDG_CONFIG_HOME") or heim / ".config")
    for datei in (heim / ".flutter_settings", ordner / "flutter" / "settings"):
        with contextlib.suppress(OSError, ValueError):
            werte = json.loads(datei.read_text(encoding="utf-8"))
            return werte if isinstance(werte, dict) else {}
    return {}


def sdk_ordner():
    """Der Ordner des Android SDK, wie Flutter ihn sucht: eingestellt, aus der Umgebung, sonst wo Android Studio ihn
    anlegt; ob es ihn gibt, ist damit nicht gesagt."""
    umgebung = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    gesetzt = einstellungen().get("android-sdk") or umgebung
    if gesetzt:
        return Path(gesetzt)
    if sys.platform == "darwin":
        return Path.home() / "Library/Android/sdk"
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "Android/sdk"
    return Path.home() / "Android/Sdk"


def studio_ordner():
    """Der Ordner von Android Studio, wie Flutter ihn sucht; None ohne."""
    orte = [einstellungen().get("android-studio-dir"), Path.home() / "android-studio", "/opt/android-studio"]
    if sys.platform == "darwin":
        orte += ["/Applications/Android Studio.app", Path.home() / "Applications/Android Studio.app"]
    if os.name == "nt":
        orte.append(Path(os.environ.get("PROGRAMFILES") or "C:/Program Files") / "Android/Android Studio")
    return next((Path(o) for o in orte if o and Path(o).is_dir()), None)


def api():
    """Die Fassung von Android, gegen die das installierte Flutter baut."""
    with contextlib.suppress(OSError, TypeError):
        wurzel = Path(shutil.which("flutter")).resolve().parent.parent
        text = (wurzel / "packages/flutter_tools/lib/src/android/gradle_utils.dart").read_text(encoding="utf-8")
        m = re.search(r"compileSdkVersionInt = (\d+)", text)
        if m:
            return int(m.group(1))
    return API


def _downloads():
    """Der Ordner, in den der Browser des Menschen lädt."""
    programm = shutil.which("xdg-user-dir")
    ort = _fahren([programm, "DOWNLOAD"], 10).strip() if programm else ""
    return Path(ort) if ort and Path(ort) != Path.home() else Path.home() / "Downloads"


def _virtuelle(sdk):
    """Die virtuellen Handys, die es auf der Maschine gibt."""
    emulator = sdk / "emulator" / _exe("emulator")
    text = _fahren([str(emulator), "-list-avds"]) if emulator.is_file() else ""
    return [z for z in (z.strip() for z in text.splitlines()) if re.fullmatch(r"[A-Za-z0-9_.-]+", z)]


def virtuelles_handy():
    """Ob es auf dieser Maschine ein virtuelles Handy gibt (Welle S98, Kit-BL-692): Fehlt es, sagt die Handabnahme dem
    Menschen, dass es das gibt."""
    return bool(_virtuelle(sdk_ordner()))


def _fassungen(ordner):
    """Die Fassungen der Unterordner als Zahlen, etwa (36, 0, 0)."""
    namen = [p.name for p in ordner.iterdir() if p.is_dir()] if ordner.is_dir() else []
    treffer = (re.match(r"(\d+)(?:\.(\d+))?(?:\.(\d+))?", n) for n in namen)
    return [tuple(int(z) for z in m.groups(default="0")) for m in treffer if m]


# --- android: je Prüfung None oder (Überschrift, was der Mensch tut) -------------------------------------------------

def _studio_oeffnen():
    """Der Satz, mit dem der Mensch Android Studio öffnet."""
    studio = studio_ordner()
    if sys.platform != "linux" or studio is None:
        return "Öffne Android Studio."
    programm = "studio" if (studio / "bin" / "studio").is_file() else "studio.sh"
    return f"Öffne Android Studio, das Terminal bleibt dabei belegt:\n    {_kurz(studio / 'bin' / programm)}"


def _platz(gb, wofuer):
    frei = shutil.disk_usage(Path.home()).free / 1e9
    if frei >= gb:
        return None
    return "Platz schaffen", f"In deinem Ordner sind noch {frei:.0f} GB frei, {wofuer} etwa {gb} GB. Mach so viel frei."


def schritt_kvm():
    """Die Beschleunigung, ohne die ein virtuelles Handy Minuten je Klick braucht; die Datei gibt es nur in Linux."""
    if sys.platform != "linux" or os.access(KVM, os.R_OK | os.W_OK):
        return None
    if not os.path.exists(KVM):
        return "Die Beschleunigung einschalten", KVM_FEHLT
    import grp
    import pwd
    wer = pwd.getpwuid(os.getuid()).pw_name
    with contextlib.suppress(KeyError):
        if wer in grp.getgrnam("kvm").gr_mem:
            return "Einmal ab- und wieder anmelden", KVM_ABMELDEN
    werkzeug, wessen = datenbank.wer_fragt()
    # su mit Strich: usermod liegt unter /usr/sbin, das findet root unter Debian nur in seinem eigenen Suchpfad
    befehl = f"usermod -aG kvm {wer}"
    zeile_root = f"sudo {befehl}" if werkzeug == "sudo" else f'su - -c "{befehl}"'
    return "Die Beschleunigung erlauben", KVM_ERLAUBEN.format(werkzeug=werkzeug, wessen=wessen, zeile=zeile_root)


def schritt_studio():
    """Platz schaffen, laden, auspacken: bis Android Studio dort liegt, wo Flutter es findet."""
    if studio_ordner():
        return None
    platz = _platz(PLATZ_STUDIO_GB, "Android Studio mit allem, was dazugehört, braucht")
    if platz:
        return platz
    if sys.platform != "linux":
        return "Android Studio installieren", f"Lade es von {STUDIO_SEITE} und installier es."
    laden = _downloads()
    if (laden / "android-studio" / "bin").is_dir():
        return "Android Studio an seinen Platz legen", STUDIO_VERSCHIEBEN.format(von=_kurz(laden / "android-studio"))
    if any(laden.glob("android-studio-*linux*.tar.gz")):
        return ("Android Studio auspacken",
                STUDIO_AUSPACKEN.format(datei=f"{_kurz(laden)}/android-studio-*linux*.tar.gz"))
    # Wer weder die Beschleunigung einschalten kann noch ein Handy hat, lüde sonst umsonst
    return "Android Studio laden", STUDIO_LADEN + ("" if os.path.exists(KVM) else KVM_HINWEIS)


def schritt_assistent():
    """Der erste Start von Android Studio legt das SDK an."""
    sdk = sdk_ordner()
    if (sdk / "platform-tools").is_dir() or (sdk / "licenses").is_dir():
        return None
    return "Android Studio einmal einrichten", ASSISTENT.format(oeffnen=_studio_oeffnen())


def schritt_teile():
    """Was im SDK Manager noch anzukreuzen ist, alles auf einmal: ein Fenster, ein Klick auf Apply."""
    sdk, fassung = sdk_ordner(), api()
    werkzeuge = [name for name, da in (
        ("Android SDK Build-Tools", any(f >= BAUWERKZEUGE for f in _fassungen(sdk / "build-tools"))),
        ("Android SDK Command-line Tools (latest)", (sdk / "cmdline-tools").is_dir()),
        ("Android Emulator", (sdk / "emulator" / _exe("emulator")).is_file()),
        ("Android SDK Platform-Tools", _adb(sdk).is_file())) if not da]
    text = []
    if not (sdk / "platforms" / f"android-{fassung}").is_dir():
        text += ["  Reiter „SDK Platforms“",
                 f"    [ ] die Zeile mit API Level {fassung} (oder {fassung}.0, nicht {fassung}.1)"]
    if werkzeuge:
        text += ["  Reiter „SDK Tools“", *(f"    [ ] {w}" for w in (*werkzeuge, "CMake", "NDK (Side by side)"))]
    if not text:
        return None
    return ("Die fehlenden Teile laden", "\n".join([
        _studio_oeffnen(), f"{WILLKOMMEN} „SDK Manager“. Kreuz\ndort an, was noch fehlt:", *text,
        "Dann „Apply“, „OK“ und am Ende „Finish“; fragt es nach einer Lizenz, liest du sie und nimmst sie an. Es lädt\n"
        "etwa ein GB."]))


def schritt_lizenzen():
    """Was flutter doctor am Android-Teil noch auszusetzen hat: meist die Lizenzen."""
    text = _fahren(_flutter("doctor", "-v"), 180)
    m = re.search(r"(?ms)^\[.\] Android toolchain.*?(?=^\[|\Z)", text)
    teil = m.group(0) if m else ""
    if not teil or teil[1] in "✓√":
        return None
    if re.search(r"licenses? (not accepted|status unknown)", teil):
        return "Die Lizenzen annehmen", LIZENZEN
    studio = studio_ordner()
    if "No Java Development Kit" in teil and studio:
        return "Flutter zeigen, wo Android Studio liegt", JAVA.format(studio=_kurz(studio).replace("~", "$HOME", 1))
    zeilen = "\n".join(z.rstrip() for z in teil.splitlines() if re.match(r"\s+[✗!X]", z)) or teil.strip()
    return "Was Flutter noch stört", f"Kopier das in den Chat mit dem Berater:\n{zeilen}"


def schritt_handy():
    """Ein virtuelles Handy anlegen."""
    if _virtuelle(sdk_ordner()):
        return None
    return (_platz(PLATZ_HANDY_GB, "ein virtuelles Handy braucht")
            or ("Ein virtuelles Handy anlegen",
                HANDY_ANLEGEN.format(oeffnen=_studio_oeffnen(), willkommen=WILLKOMMEN)))


def android(argv, wurzel=None):
    """Der Befehl `werkbank.py android`; der Exit-Code (siehe oben)."""
    wurzel = Path(wurzel or os.getcwd()).resolve()
    code = _vorher("android", argv, (), wurzel)
    if code is not None:
        return code
    haengt_dran = _am_rechner(_adb(sdk_ordner()))  # auch eins, das noch startet oder fragt: Das klärt der Start der App
    for fertig, pruefung, nur_virtuell in (("Android Studio", schritt_studio, False),
                                           ("das Android SDK", schritt_assistent, False),
                                           ("seine Teile", schritt_teile, False),
                                           ("die Lizenzen", schritt_lizenzen, False),
                                           ("die Beschleunigung für virtuelle Handys", schritt_kvm, True),
                                           ("ein virtuelles Handy", schritt_handy, True)):
        if nur_virtuell and haengt_dran:
            continue
        schritt = pruefung()
        if schritt:
            _sag(f"\nDein nächster Schritt: {schritt[0]}\n\n{schritt[1]}\n\nDanach wieder:\n    "
                 + zeile(wurzel, "android"))
            return EXIT_AN_DICH
        _sag(f"  ✓ {fertig}")
    if haengt_dran:
        _sag(f"\nEin Handy läuft oder hängt am Kabel. Die App öffnest du darauf mit:\n    {zeile(wurzel, 'app')}")
        return EXIT_OK
    return _virtuelles_starten(_virtuelle(sdk_ordner())[0], wurzel)


def _virtuelles_starten(name, wurzel):
    """Startet das virtuelle Handy in einer eigenen Sitzung: Es bleibt offen, wenn dieses Terminal zugeht."""
    lauf = subprocess.run(_flutter("emulators", "--launch", name), env=flutterprojekt.umgebung(),
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
                          errors="replace", check=False, start_new_session=os.name == "posix")
    if lauf.returncode != 0 or re.search("No emulator found|More than one emulator", lauf.stdout):
        _sag(f"\nDas virtuelle Handy {name} startet nicht. Kopier das in den Chat mit dem Berater:\n"
             + lauf.stdout.strip())
        return EXIT_STARTET_NICHT
    _sag(f"\nDas virtuelle Handy {name} startet, sein Fenster kommt gleich; beim ersten Mal dauert es ein, zwei "
         f"Minuten.\nDie App öffnest du darauf mit:\n    {zeile(wurzel, 'app')}")
    return EXIT_OK
