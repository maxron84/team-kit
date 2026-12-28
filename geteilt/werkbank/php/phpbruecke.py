"""Die Brücke von pytest zu PHP (vom T.E.A.M.-Kit, Kit-BL-582, Welle S84a). Nicht von Hand ändern: Ein Update des
Kits legt sie neu ab.

Die Tests des Projekts bleiben pytest; sie rufen eine Funktion einer Datei in PHP auf, laden eine Seite über den kleinen
Server von PHP und lesen, was in der Datenbank steht:

    from phpbruecke import DB, PhpFehler, abfrage, datenbank, rufe, seite

    def test_ein_betrag_als_text():
        assert rufe("src/logik/geld.php", "betrag_text", -1234) == "-12,34 €"

    def test_ein_betrag_ohne_zahl():
        with pytest.raises(PhpFehler, match="InvalidArgumentException: Kein Betrag: zwölf"):
            rufe("src/logik/geld.php", "betrag_aus_text", "zwölf")

    def test_eine_buchung_landet_in_der_datenbank():
        with datenbank() as db:
            rufe("src/daten/schema.php", "schema_anlegen", DB, db=db)
            nummer = rufe("src/daten/buchungen.php", "buchung_anlegen", DB, "2026-12-25", -1234, "Brötchen", db=db)
            assert abfrage(db, "SELECT betrag_cent, text FROM buchung WHERE id = ?", nummer) == [
                {"betrag_cent": -1234, "text": "Brötchen"}]

    def test_das_formular_leitet_weiter():
        with datenbank() as db:
            antwort = seite("/neu.php", post={"datum": "2026-12-25", "betrag": "-12,34", "text": "Brötchen"}, db=db)
            assert antwort.status == 303 and antwort.weiter == "/index.php"
            assert "Brötchen" in seite("/index.php", db=db).html

rufe: Argumente und Ergebnis gehen als JSON hin und her: Zahlen, Texte, True/False, None, Listen und dicts (in PHP
Arrays). DB als Argument ist die Verbindung (PDO) zur Datenbank des Tests; dafür braucht der Aufruf db=db. Ein
Objekt kommt mit seinen öffentlichen Feldern als dict, ein Enum mit seinem Wert, NaN und INF als float. Wirft die
Funktion, kommt PhpFehler mit klasse (etwa "InvalidArgumentException") und meldung; jede Warnung und jeder Hinweis von
PHP zählt dabei wie eine Ausnahme (ErrorException). Jeder Aufruf ist ein eigener Lauf von php: Nichts bleibt von einem
Aufruf zum nächsten, außer in der Datenbank.

with datenbank() as db: gibt dem Test eine leere Datenbank auf einem eigenen Server von MariaDB, der nur für die Tests
läuft (in einem Ordner unter /tmp, ohne root, ohne Netz); die Datenbank des Menschen fasst er nie an, und nach dem with
ist sie wieder weg. Die Tabellen legt der Test an (im Beispiel schema_anlegen). abfrage(db, sql, *werte) führt eine
Anweisung mit ?-Werten aus und liefert die Zeilen als Liste von dicts (leer ohne Ergebnis), zum Vorbereiten und zum
Nachsehen. (Keine Fixture von pytest: Ein importierter Name als Parameter wäre für ruff F401 und F811.)

seite(pfad, get=…, post=…, db=db) startet den eingebauten Server von PHP mit src/ als Wurzel (wie die Handabnahme:
php -S localhost:8000 -t src), schickt die Anfrage und liefert Antwort mit status, html, kopf (die Felder des Kopfs,
klein geschrieben) und weiter (das Ziel einer Weiterleitung oder None). Einer Weiterleitung folgt sie nicht. Mit db
liest die Seite die Datenbank des Tests aus DB_DSN, DB_BENUTZER und DB_PASSWORT. Meldet PHP beim Aufruf eine Warnung,
einen Hinweis oder einen Fehler, kommt PhpFehler mit der Meldung.

Ohne db zeigen DB_DSN, DB_BENUTZER und DB_PASSWORT bei rufe und seite auf keine Datenbank (OHNE_DB): Eine Verbindung,
die ohne DB_DSN einstellungen.ini liest, öffnet so nie die Datenbank des Menschen; sie scheitert mit PhpFehler und dem
Hinweis, db=db mitzugeben (Kit-BL-611).

Was die Brücke nicht übertragen kann (etwa ein set oder bytes), ist BrueckenFehler: Das liegt am Aufruf des Tests, nicht
am Code. Bricht php selbst ab oder läuft der Code länger als FRIST_S Sekunden, kommt RuntimeError mit „die Brücke zu PHP
scheiterte“ und dem Grund; für die Werkbank ist das ein Fehler des Codes, wie PhpFehler.
"""
import atexit
import contextlib
import json
import math
import os
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass, field
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
BRUECKE = Path(__file__).resolve().with_name("phpbruecke.php")
QUELLE = "src"  # die Wurzel der Seiten für seite()
FRIST_S = 60
DB = {"$db": True}
# Welle S87 (Kit-BL-611): Ohne db= zeigt die Umgebung auf keine Datenbank. Eine Verbindung nach der Karte geruest nimmt
# DB_DSN, ohne DB_DSN einstellungen.ini, und das ist die Datenbank des Menschen. In der Probe von Kaskade 2 lud ein
# Test aus Kaskade 1 die Startseite ohne db=, und die neue Startseite öffnete eine Verbindung; im Projekt wäre es die
# Datenbank des Menschen gewesen. phpbruecke.php erkennt OHNE_DB am Teil phpbruecke-ohne-db.
OHNE_DB = {"DB_DSN": "mysql:unix_socket=/phpbruecke-ohne-db/mysqld.sock;dbname=ohne_db", "DB_BENUTZER": "ohne_db",
           "DB_PASSWORT": ""}
OHNE_DB_HINWEIS = ("Der Test gab kein db= mit: Ein Test, der die Datenbank braucht, nimmt with datenbank() as db: und "
                   "gibt db=db mit; die Datenbank des Menschen fasst kein Test an (Kit-BL-611).")


class BrueckenFehler(ValueError):
    """Die Brücke kann den Aufruf nicht übertragen: ein Argument, das sie nicht trägt; das liegt am Test, nicht am
    Code."""


class PhpFehler(Exception):
    """Der Code in PHP warf eine Ausnahme oder meldete eine Warnung: klasse (etwa "InvalidArgumentException"),
    meldung, datei und zeile."""

    def __init__(self, klasse, meldung, datei="", zeile=0):
        self.klasse, self.meldung, self.datei, self.zeile = klasse, meldung, datei, zeile
        self.meldungen, self.antwort = [], None  # bei seite(): alles, was PHP meldete, und was die Seite zeigte
        stelle = f" ({Path(datei).name}:{zeile})" if datei else ""
        super().__init__(f"{klasse}: {meldung}{stelle}")


@dataclass
class Datenbank:
    """Die Datenbank eines Tests auf dem Server zum Wegwerfen: name, dsn für PDO, benutzer und passwort."""
    name: str
    dsn: str
    benutzer: str = "root"
    passwort: str = ""

    def umgebung(self):
        return {"DB_DSN": self.dsn, "DB_BENUTZER": self.benutzer, "DB_PASSWORT": self.passwort}


@dataclass
class Antwort:
    """Die Antwort einer Seite: status, html, kopf (dict, Namen klein) und weiter (Location oder None)."""
    status: int
    html: str
    kopf: dict = field(default_factory=dict)
    weiter: str | None = None


def _php():
    php = shutil.which("php")
    if not php:
        raise RuntimeError("die Brücke zu PHP scheiterte: php ist nicht im PATH "
                           "(Debian, als root: apt install php-cli)")
    return php


def _nach_json(wert, pfad="Argument"):
    """Ein Argument für JSON: NaN und INF in eigener Form; was JSON nicht trägt, ist BrueckenFehler."""
    if isinstance(wert, float) and (math.isnan(wert) or math.isinf(wert)):
        return {"$zahl": "NaN" if math.isnan(wert) else ("INF" if wert > 0 else "-INF")}
    if wert is None or isinstance(wert, (bool, int, float, str)):
        return wert
    if isinstance(wert, (list, tuple)):
        return [_nach_json(w, f"{pfad}[{i}]") for i, w in enumerate(wert)]
    if isinstance(wert, dict):
        if wert is DB or wert == DB:
            return DB
        if not all(isinstance(k, (str, int)) for k in wert):
            raise BrueckenFehler(f"{pfad}: ein Schlüssel, der kein Text und keine Zahl ist, geht nicht über die Brücke")
        return {str(k): _nach_json(w, f"{pfad}[{k!r}]") for k, w in wert.items()}
    raise BrueckenFehler(f"{pfad}: {type(wert).__name__} geht nicht über die Brücke zu PHP (nur Zahlen, Texte, "
                         "True/False, None, Listen und dicts)")


def _aus_json(wert):
    if isinstance(wert, dict):
        if set(wert) == {"$zahl"}:
            return {"NaN": math.nan, "INF": math.inf, "-INF": -math.inf}[wert["$zahl"]]
        return {k: _aus_json(w) for k, w in wert.items()}
    if isinstance(wert, list):
        return [_aus_json(w) for w in wert]
    return wert


def _umgebung(db):
    """Die Umgebung für php: mit db die Datenbank des Tests, ohne db OHNE_DB (Welle S87, Kit-BL-611)."""
    umgebung = dict(os.environ)
    umgebung.update(OHNE_DB if db is None else db.umgebung())
    return umgebung


def _lauf(auftrag, db):
    umgebung = _umgebung(db)
    try:
        lauf = subprocess.run([_php(), "-d", "display_errors=stderr", str(BRUECKE)], input=json.dumps(auftrag),
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=FRIST_S,
                              env=umgebung, check=False)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"die Brücke zu PHP scheiterte: der Code lief länger als {FRIST_S} s") from None
    zeile = next((z for z in reversed(lauf.stdout.strip().split("\n")) if z.startswith("{")), "")
    try:
        ergebnis = json.loads(zeile)
    except ValueError:
        grund = " ".join((lauf.stderr or lauf.stdout).split())[:600]
        raise RuntimeError(f"die Brücke zu PHP scheiterte (Code {lauf.returncode}): {grund or 'kein Ergebnis'}") \
            from None
    if not ergebnis.get("ok"):
        meldung = ergebnis.get("meldung", "")
        if db is None and ergebnis.get("klasse") == "PDOException":  # Welle S87 (Kit-BL-611)
            meldung = f"{meldung} — {OHNE_DB_HINWEIS}"
        raise PhpFehler(ergebnis.get("klasse", "Error"), meldung, ergebnis.get("datei", ""), ergebnis.get("zeile", 0))
    return _aus_json(ergebnis.get("wert"))


def rufe(datei, funktion, *argumente, db=None):
    """Ruft funktion aus datei (relativ zur Wurzel des Projekts) mit den Argumenten; ihr Ergebnis oder PhpFehler."""
    pfad = (WURZEL / datei).resolve()
    if not pfad.is_file():
        raise BrueckenFehler(f"{datei}: die Datei gibt es nicht")
    return _lauf({"datei": str(pfad), "anzeige": datei, "funktion": funktion,
                  "argumente": _nach_json(list(argumente))}, db)


def abfrage(db, sql, *werte):
    """Führt sql mit den ?-Werten in der Datenbank des Tests aus; die Zeilen als Liste von dicts (leer ohne Ergebnis)."""
    return _lauf({"abfrage": sql, "werte": _nach_json(list(werte))}, db)


# --- Der Server von MariaDB zum Wegwerfen -----------------------------------------------------------------------------

def _programm(*namen):
    for name in namen:
        gefunden = shutil.which(name) or next((str(Path(o) / name) for o in ("/usr/sbin", "/usr/local/sbin")
                                               if (Path(o) / name).is_file()), None)
        if gefunden:
            return gefunden
    return None


# Welle S91 (Kit-BL-643): Der Server endet mit dem Lauf, der ihn startete, auch wenn der abgeschossen wird (Zeitgrenze
# eines Testlaufs, Terminal zu). Vorher blieb er dann bis zum Neustart des Rechners laufen. Die Shell davor liest aus
# einer Leitung, die nur dieser Lauf offen hält: Ist sie zu, beendet sie den Server und räumt seinen Ordner weg. Endet
# der Server von selbst, bleibt der Ordner; darin steht sein Log. Seit Welle S94 endet er sofort (kill -9), seine Daten
# braucht niemand mehr: Eine Bitte (SIGTERM) in den ersten Millisekunden nach seinem Start verliert MariaDB, und dann
# lief er doch weiter (Kit-BL-684).
WACHE = """exec 3<&0
"$@" 3<&- &
server=$!
(read -r x <&3; kill -9 "$server") &
wache=$!
wait "$server"
kill "$wache" 2>/dev/null
wait "$wache" && rm -rf "$0"
"""


class _Server:
    """Ein eigener Server von MariaDB in einem Ordner unter /tmp, ohne root, ohne Netz (nur ein Socket), ohne
    Rechteprüfung; er läuft, bis der Lauf von Python endet (pytest oder die Probe), wie auch immer er endet (WACHE)."""

    def __init__(self):
        einrichten = _programm("mariadb-install-db", "mysql_install_db")
        dienst = _programm("mariadbd", "mysqld")
        if not einrichten or not dienst:
            raise RuntimeError("MariaDB fehlt: Für die Tests mit Datenbank braucht es den Server "
                               "(Debian, als root: apt install mariadb-server)")
        self.ordner = Path(tempfile.mkdtemp(prefix="phpbruecke-mariadb-"))
        self.socket = self.ordner / "sock"
        # Welle S88a (Kit-BL-618): ein eigener Ordner für Zwischentabellen. MariaDB räumt beim Start jede Datei #sql… in
        # seinem tmpdir weg, ohne Angabe in /tmp. Starteten zwei zugleich, löschte einer dem anderen die Tabelle, an der er
        # gerade schrieb, und ein Test war rot, ohne dass dem Code etwas fehlte.
        (self.ordner / "tmp").mkdir()
        klein = ["--innodb-buffer-pool-size=16M", "--innodb-log-file-size=4M", f"--tmpdir={self.ordner / 'tmp'}"]
        lauf = subprocess.run([einrichten, "--no-defaults", f"--datadir={self.ordner / 'daten'}",
                               "--auth-root-authentication-method=normal", "--skip-test-db", "--skip-name-resolve",
                               *klein], capture_output=True, text=True, timeout=120, check=False)
        if lauf.returncode != 0:
            shutil.rmtree(self.ordner, ignore_errors=True)
            raise RuntimeError("MariaDB ließ sich für die Tests nicht einrichten: "
                               + " ".join((lauf.stderr or lauf.stdout).split())[:400])
        self.prozess = subprocess.Popen(
            ["sh", "-c", WACHE, str(self.ordner),
             dienst, "--no-defaults", f"--datadir={self.ordner / 'daten'}", f"--socket={self.socket}",
             "--skip-networking", "--skip-grant-tables", f"--pid-file={self.ordner / 'pid'}",
             f"--log-error={self.ordner / 'fehler.log'}", *klein],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        ende = time.monotonic() + 60
        while time.monotonic() < ende:
            if self.prozess.poll() is not None:
                break
            if self._bereit():
                atexit.register(self.ende)
                return
            time.sleep(0.05)
        log = self._log()  # vor ende(): Das räumt den Ordner samt dem Log weg
        self.ende()
        raise RuntimeError("MariaDB startete für die Tests nicht; das Log: " + log)

    def _bereit(self):
        if not self.socket.exists():
            return False
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            try:
                s.connect(str(self.socket))
                return True
            except OSError:
                return False

    def _log(self):
        try:
            return " ".join((self.ordner / "fehler.log").read_text(errors="replace").split()[-60:])
        except OSError:
            return "(keins)"

    def dsn(self, name=""):
        return f"mysql:unix_socket={self.socket}" + (f";dbname={name}" if name else "") + ";charset=utf8mb4"

    def ende(self):
        self.prozess.stdin.close()
        try:
            self.prozess.wait(timeout=30)
        except subprocess.TimeoutExpired:
            os.killpg(self.prozess.pid, signal.SIGKILL)  # die Shell und der Server: eine eigene Gruppe
        shutil.rmtree(self.ordner, ignore_errors=True)


_SERVER = []


def _server():
    if not _SERVER:
        _SERVER.append(_Server())
    return _SERVER[0]


@contextlib.contextmanager
def datenbank():
    """Eine leere Datenbank (utf8mb4) auf dem Server zum Wegwerfen, für einen Test: with datenbank() as db: …; danach
    ist sie wieder weg."""
    server = _server()
    name = f"t_{uuid.uuid4().hex[:12]}"
    verwaltung = Datenbank("", server.dsn())
    abfrage(verwaltung, f"CREATE DATABASE {name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
    try:
        yield Datenbank(name, server.dsn(name))
    finally:
        abfrage(verwaltung, f"DROP DATABASE IF EXISTS {name}")


# --- Eine Seite über den eingebauten Server von PHP --------------------------------------------------------------------

class _OhneWeiter(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


@contextlib.contextmanager
def _port():
    """Ein freier Port für eine Seite, unter Linux bis zum Ende des with für sie reserviert. Welle S90 (Kit-BL-632): Bis
    dahin gab die Brücke ihn vor dem Start von PHP wieder her; starteten viele Seiten zugleich, bekamen zwei denselben,
    und ein Test war rot, ohne dass dem Code etwas fehlte, oder die Seite des anderen antwortete ihm. SO_REUSEADDR lässt
    PHP auf ihm lauschen, solange er hier nur gebunden ist; von selbst vergibt Linux ihn so nicht noch einmal."""
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        if not sys.platform.startswith("linux"):  # anderswo nähme PHP einen gebundenen Port nicht an
            s.close()
        yield port


def seite(pfad, get=None, post=None, db=None):
    """Lädt pfad (etwa "/index.php") vom eingebauten Server von PHP mit src/ als Wurzel; mit post als Formular (POST).
    Antwort oder PhpFehler, wenn PHP dabei etwas meldet."""
    wurzel = WURZEL / QUELLE
    if not wurzel.is_dir():
        raise BrueckenFehler(f"{QUELLE}/: den Ordner der Seiten gibt es nicht")
    with _port() as port, tempfile.TemporaryDirectory(prefix="phpbruecke-seite-") as ordner:
        log = Path(ordner) / "fehler.log"
        umgebung = _umgebung(db)
        server = subprocess.Popen([_php(), "-d", "display_errors=0", "-d", "log_errors=1", "-d", f"error_log={log}",
                                   "-d", "error_reporting=-1", "-S", f"127.0.0.1:{port}", "-t", str(wurzel)],
                                  cwd=str(WURZEL), env=umgebung, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            _warten(port, server)
            adresse = f"http://127.0.0.1:{port}{pfad}"
            if get:
                adresse += ("&" if "?" in pfad else "?") + urllib.parse.urlencode(get)
            daten = urllib.parse.urlencode(post).encode() if post is not None else None
            oeffner = urllib.request.build_opener(_OhneWeiter)
            try:
                with oeffner.open(urllib.request.Request(adresse, data=daten), timeout=FRIST_S) as r:
                    antwort = Antwort(r.status, r.read().decode("utf-8", "replace"),
                                      {k.lower(): v for k, v in r.headers.items()})
            except urllib.error.HTTPError as e:
                antwort = Antwort(e.code, e.read().decode("utf-8", "replace"),
                                  {k.lower(): v for k, v in e.headers.items()})
        finally:
            server.terminate()
            try:
                server.wait(timeout=10)
            except subprocess.TimeoutExpired:
                server.kill()
        meldungen = [z for z in (log.read_text(errors="replace").splitlines() if log.exists() else []) if z.strip()]
    if meldungen:
        text = " ".join(meldungen[0].split("] ", 1)[-1].split())
        art, _, rest = text.partition(":")
        meldung = rest.strip() or text
        if db is None and "PDOException" in text:  # Welle S87 (Kit-BL-611)
            meldung = f"{meldung} — {OHNE_DB_HINWEIS}"
        fehler = PhpFehler(art.replace("PHP ", "").strip() or "Fehler", meldung)
        fehler.meldungen, fehler.antwort = meldungen, antwort  # Welle S90 (Kit-BL-627): für die Absturzprobe des Kits
        raise fehler
    antwort.weiter = antwort.kopf.get("location")
    return antwort


def _warten(port, server):
    ende = time.monotonic() + 20
    while time.monotonic() < ende:
        if server.poll() is not None:
            raise RuntimeError(f"die Brücke zu PHP scheiterte: php -S endete mit Code {server.returncode}")
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.02)
    raise RuntimeError("die Brücke zu PHP scheiterte: php -S nahm keine Verbindung an")
