"""Die Datenbank zum Ausprobieren eines Projekts in PHP (Skizze H, Welle S86, Kit-BL-602; Welle S86b, Kit-BL-603).

DER ANLASS
    Der Owner am 2026-12-26, als er das erste Projekt in PHP anlegte und die Datenbank von Hand anlegen sollte (zwei
    Befehle abtippen, darin ein selbst ausgedachtes Passwort an zwei Stellen), wörtlich: „3. Sollte in Zukunft das kit
    den user automatisch führen“. Die erste Fassung (S86) rief dafür selbst sudo mariadb. Der Owner darauf, wörtlich:
    „sudo gibt es hier aber nicht“, „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“
    und „Ich breche die Installation ab, das berücksichtigen, den User FÜHREN und nicht su Rechte abnehmen! …“ (S86b).

WAS ES TUT
    `python3 team/werkbank/werkbank.py datenbank` im Ordner des Projekts führt den Menschen zu der Datenbank, in der er
    seine Seiten im Browser ausprobiert. Es bekommt nie root und ruft nie sudo, su oder dergleichen: Den einen Schritt,
    den nur root darf, tippt der Mensch selbst.

    1. Liegt einstellungen.ini und kommt PHP damit an die Datenbank, steht sie (Exit 0); eine übrige einstellungen.sql
       löscht es.
    2. Sonst prüft es, ob der Server von MariaDB läuft (sein Socket) und PHP seinen Treiber hat. Fehlt etwas, nennt es
       die Zeile für apt, die der Mensch als root tippt (Exit 3).
    3. Fehlt einstellungen.ini, denkt es sich ein Passwort aus (24 Buchstaben und Ziffern) und schreibt die Datei, nur
       für den Besitzer lesbar; Datenbank und Benutzer heißen wie der Ordner. Liegt sie schon (der Schritt als root
       fehlt noch oder ging schief), nimmt es ihre Werte. Sehen die nicht so aus, wie es sie selbst schreibt, Exit 5:
       Sie kämen sonst in das SQL, das root ausführt.
    4. Es schreibt einstellungen.sql (die Datenbank, ein Benutzer nur für sie mit dem Passwort aus einstellungen.ini,
       seine Rechte; nur für den Besitzer lesbar), trägt beide Dateien in .gitignore ein und zeigt die EINE Zeile, die
       der Mensch als root tippt: su -c "mariadb < einstellungen.sql" (sudo, wenn sein Benutzer in der Gruppe sudo
       ist), mit diesem Befehl dahinter, der dann prüft. Exit 46: an dich.

    Exit 0 die Datenbank steht · 2 Aufruf falsch oder kein Projekt in PHP · 3 MariaDB, ihr Server, PHP oder sein
    Treiber fehlt · 5 einstellungen.ini passt nicht (löschen, neu fahren) · 46 an dich: die Zeile als root.

    Für die Tests: WERKBANK_MARIADB_SOCKET, der Socket des Servers (sonst der erste aus SOCKETS, den es gibt).
"""
import os
import re
import secrets
import shlex
import shutil
import string
import subprocess
import sys
from pathlib import Path

import wege

DATEI = "einstellungen.ini"
SQL_DATEI = "einstellungen.sql"
SOCKETS = ("/run/mysqld/mysqld.sock", "/var/run/mysqld/mysqld.sock", "/var/lib/mysql/mysql.sock", "/tmp/mysql.sock")
EXIT_OK, EXIT_AUFRUF, EXIT_FEHLT, EXIT_EINSTELLUNGEN, EXIT_AN_DICH = 0, 2, 3, 5, 46
PAKETE = "apt install -y mariadb-server php-mysql"
BEFEHL = "python3 team/werkbank/werkbank.py datenbank"
# Die Gruppen, die unter Debian und Ubuntu (sudo), Fedora und Arch (wheel) sowie älteren Ubuntu (admin) sudo erlauben.
ADMIN_GRUPPEN = ("sudo", "wheel", "admin")
NAME = re.compile(r"[a-z0-9_]{1,32}")
KENNWORT = re.compile(r"[A-Za-z0-9]{12,64}")
# Dieselbe Zeile wie werkbank_gitignore im Installer (dort ohne Umlaute)
GITIGNORE_KOPF = "# Die Datenbank zum Ausprobieren: Zugangsdaten und SQL fuer root, nie in git (Kit-BL-582, Kit-BL-603)"
# Was PHP mit einstellungen.ini tut, wie verbindung() im Projekt: parse_ini_file, PDO, eine Abfrage
_PRUEFEN = ("$e = parse_ini_file($argv[1]); if ($e === false) { fwrite(STDERR, 'einstellungen.ini nicht lesbar'); "
            "exit(1); } try { $db = new PDO($e['dsn'] ?? '', $e['benutzer'] ?? '', $e['passwort'] ?? '', "
            "[PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]); echo $db->query('SELECT DATABASE()')->fetchColumn(); } "
            "catch (Throwable $f) { fwrite(STDERR, $f->getMessage()); exit(1); }")


class DatenbankFalsch(Exception):
    """Etwas fehlt oder passt nicht; code ist der Exit-Code, der Text sagt, was zu tun ist."""

    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


def name_fuer(wurzel):
    """Der Name von Datenbank und Benutzer aus dem Ordner des Projekts: klein, nur Buchstaben, Ziffern und _,
    höchstens 32 Zeichen; beginnt er mit einer Ziffer, steht p_ davor."""
    roh = Path(wurzel).resolve().name.lower()
    roh = roh.translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"}))
    name = re.sub(r"[^a-z0-9_]+", "_", roh).strip("_")[:32] or "projekt"
    return f"p_{name}"[:32] if name[0].isdigit() else name


def passwort():
    """Ein zufälliges Passwort aus 24 Buchstaben und Ziffern (ohne Zeichen, die SQL oder ini stören)."""
    zeichen = string.ascii_letters + string.digits
    return "".join(secrets.choice(zeichen) for _ in range(24))


def socket_pfad():
    """Der Socket des Servers von MariaDB: WERKBANK_MARIADB_SOCKET, sonst der erste, den es gibt; None ohne."""
    gesetzt = os.environ.get("WERKBANK_MARIADB_SOCKET")
    if gesetzt:
        return gesetzt if Path(gesetzt).exists() else None
    return next((s for s in SOCKETS if Path(s).exists()), None)


def ini_text(name, kennwort, sock):
    return (f'; Die Datenbank zum Ausprobieren, eingerichtet von werkbank.py datenbank (Kit-BL-602). Nie in git.\n'
            f'dsn = "mysql:unix_socket={sock};dbname={name};charset=utf8mb4"\nbenutzer = "{name}"\n'
            f'passwort = "{kennwort}"\n')


def sql_text(datenbank, benutzer, kennwort):
    """Das SQL, das root ausführt: die Datenbank, ein Benutzer nur für sie, sein Passwort aus einstellungen.ini.
    Nochmal ausgeführt setzt es nur das Passwort neu."""
    return (f"-- Von werkbank.py datenbank für root geschrieben (Kit-BL-603): die Datenbank zum Ausprobieren.\n"
            f"CREATE DATABASE IF NOT EXISTS `{datenbank}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;\n"
            f"CREATE USER IF NOT EXISTS '{benutzer}'@'localhost' IDENTIFIED BY '{kennwort}';\n"
            f"ALTER USER '{benutzer}'@'localhost' IDENTIFIED BY '{kennwort}';\n"
            f"GRANT ALL PRIVILEGES ON `{datenbank}`.* TO '{benutzer}'@'localhost';\n")


def ini_lesen(datei):
    """(datenbank, benutzer, passwort) aus einstellungen.ini; None, wenn sie nicht so aussieht, wie dieser Befehl sie
    schreibt: Ihre Werte kommen in das SQL, das root ausführt."""
    try:
        text = Path(datei).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    werte = dict(m.groups() for m in re.finditer(r'(?m)^\s*(\w+)\s*=\s*"([^"\n]*)"\s*$', text))
    m = re.search(r"(?:^|;)dbname=([^;]*)", werte.get("dsn", ""))
    datenbank, benutzer, kennwort = (m.group(1) if m else ""), werte.get("benutzer", ""), werte.get("passwort", "")
    if NAME.fullmatch(datenbank) and NAME.fullmatch(benutzer) and KENNWORT.fullmatch(kennwort):
        return datenbank, benutzer, kennwort
    return None


def darf_sudo():
    """Ob der Benutzer in einer Gruppe ist, die sudo erlaubt. Nur nachgesehen, nie ausprobiert: Danach richtet sich
    allein, welche Zeile der Mensch zu sehen bekommt."""
    try:
        # erst hier: grp und pwd gibt es nur unter Linux und macOS, werkbank.py lädt dieses Modul auch unter Windows
        import grp
        import pwd
        name = pwd.getpwuid(os.getuid()).pw_name
        gruppen = set()
        for gid in os.getgrouplist(name, os.getgid()):
            try:
                gruppen.add(grp.getgrgid(gid).gr_name)
            except KeyError:
                continue
    except (ImportError, KeyError, OSError, AttributeError):
        return False
    return bool(gruppen & set(ADMIN_GRUPPEN))


def als_root(befehl):
    """Wie der Mensch befehl selbst als root fährt: mit sudo, wenn er darf, sonst mit su -c (fragt nach dem Passwort
    von root). Das Kit zeigt die Zeile nur; fahren tut sie der Mensch."""
    return f"sudo {befehl}" if darf_sudo() else f'su -c "{befehl}"'


def wer_fragt():
    """Wer bei der Zeile für root nach welchem Passwort fragt: (Werkzeug, wessen Passwort)."""
    return ("sudo", "deinem Passwort") if darf_sudo() else ("su", "dem Passwort von root")


def zeile_fuer_root(wurzel):
    """Die eine Zeile für den Menschen: in den Ordner, das SQL als root, dann prüft dieser Befehl."""
    ordner = Path(wurzel).resolve()
    try:
        ordner_text = "~/" + shlex.quote(str(ordner.relative_to(Path.home())))
    except ValueError:
        ordner_text = shlex.quote(str(ordner))
    return f'cd {ordner_text} && {als_root("mariadb < " + SQL_DATEI)} && {BEFEHL}; echo "Exit $?"'


def verbindung_pruefen(datei):
    """None, wenn PHP mit der Datei an die Datenbank kommt; sonst der Grund."""
    php = shutil.which("php")
    if not php:
        return "PHP fehlt"
    try:
        lauf = subprocess.run([php, "-r", _PRUEFEN, str(datei)], capture_output=True, text=True, timeout=60,
                              check=False)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"php lief nicht: {e}"
    return None if lauf.returncode == 0 else " ".join((lauf.stderr or lauf.stdout).split())[:300] or "unbekannt"


def _pdo_mysql():
    php = shutil.which("php")
    if not php:
        return False
    lauf = subprocess.run([php, "-m"], capture_output=True, text=True, timeout=60, check=False)
    return "pdo_mysql" in lauf.stdout.split()


def _schreiben(pfad, text):
    """Nur für den Besitzer lesbar, von Anfang an (auch eine Datei, die schon lag)."""
    fd = os.open(pfad, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    if hasattr(os, "fchmod"):
        os.fchmod(fd, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _gitignore(wurzel):
    pfad = Path(wurzel) / ".gitignore"
    zeilen = pfad.read_text(encoding="utf-8").splitlines() if pfad.is_file() else []
    fehlen = [z for z in (f"/{DATEI}", f"/{SQL_DATEI}") if z not in zeilen]
    if fehlen:
        with pfad.open("a", encoding="utf-8", newline="\n") as f:
            f.write(("\n" if zeilen and zeilen[-1].strip() else "") + GITIGNORE_KOPF + "\n" + "\n".join(fehlen) + "\n")


def fuehren(wurzel, ausgabe=print):
    """Der Ablauf (siehe oben); der Exit-Code, oder DatenbankFalsch."""
    wurzel = Path(wurzel)
    ini, sql = wurzel / DATEI, wurzel / SQL_DATEI
    werte = None
    if ini.is_file():
        werte = ini_lesen(ini)
        if werte is None:
            raise DatenbankFalsch(EXIT_EINSTELLUNGEN, f"{DATEI} sieht nicht so aus, wie dieser Befehl sie schreibt; ihre "
                                                      f"Werte kämen in das SQL, das root ausführt. Lösch die Datei, "
                                                      f"dann richtet {BEFEHL} alles neu ein.")
        if verbindung_pruefen(ini) is None:
            sql.unlink(missing_ok=True)
            ausgabe(f"Die Datenbank steht: „{werte[0]}“. Die Zugangsdaten liegen in {DATEI} (nicht in git).")
            return EXIT_OK
    werkzeug, wessen = wer_fragt()
    apt = (f"Installieren darf nur root, das machst du selbst ({werkzeug} fragt nach {wessen}): "
           f'{als_root(PAKETE)}; echo "Exit $?"')
    if not socket_pfad():
        raise DatenbankFalsch(EXIT_FEHLT, f"MariaDB fehlt oder ihr Server läuft nicht. {apt}")
    if not _pdo_mysql():
        raise DatenbankFalsch(EXIT_FEHLT, f"PHP oder sein Treiber für MariaDB fehlt. {apt}")
    if werte is None:
        name = name_fuer(wurzel)
        werte = (name, name, passwort())
        _schreiben(ini, ini_text(name, werte[2], socket_pfad()))
    _gitignore(wurzel)
    _schreiben(sql, sql_text(*werte))
    ausgabe(f"Die Datenbank zum Ausprobieren heißt „{werte[0]}“; ihre Zugangsdaten stehen in {DATEI} (nicht in git).\n"
            f"Anlegen darf sie nur root, und das machst du selbst: Kopier diese Zeile in dein Terminal. Dabei fragt "
            f"{werkzeug} nach\n{wessen}, danach prüft das Kit, ob die Datenbank steht.\n\n"
            f"    {zeile_fuer_root(wurzel)}\n\n"
            f"Was root dabei ausführt, steht in {SQL_DATEI}: die Datenbank, ein Benutzer nur für sie und sein "
            f"Passwort.\nDas Kit löscht die Datei, sobald die Datenbank steht.")
    return EXIT_AN_DICH


def main(werte, wurzel):
    """Der Befehl `werkbank.py datenbank`."""
    if werte:
        print("Aufruf: werkbank.py datenbank (im Ordner eines Projekts in PHP)", file=sys.stderr)
        return EXIT_AUFRUF
    if wege.stack_oder_python(wurzel) != "php":
        print("datenbank: nur für ein Projekt in PHP (stack = \"php\" in werkbank.toml).", file=sys.stderr)
        return EXIT_AUFRUF
    try:
        return fuehren(wurzel)
    except DatenbankFalsch as e:
        print(f"datenbank: {e}", file=sys.stderr)
        return e.code
