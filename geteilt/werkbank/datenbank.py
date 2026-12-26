"""Die Datenbank zum Ausprobieren eines Projekts in PHP (Skizze H, Welle S86, Kit-BL-602).

DER ANLASS
    Der Owner am 2026-12-26, als er das erste Projekt in PHP anlegte und die Datenbank von Hand anlegen sollte (zwei
    Befehle abtippen, darin ein selbst ausgedachtes Passwort an zwei Stellen), wörtlich: „3. Sollte in Zukunft das kit
    den user automatisch führen“.

WAS ES TUT
    `python3 team/werkbank/werkbank.py datenbank` im Ordner des Projekts legt die Datenbank an, mit der der Mensch die
    Seiten im Browser ausprobiert, und schreibt ihre Zugangsdaten nach einstellungen.ini (nie in git):

    1. Gibt es einstellungen.ini schon und kommt PHP damit an die Datenbank, steht sie: nichts zu tun.
    2. Sonst prüft es, ob MariaDB läuft (der Socket des Servers) und PHP seinen Treiber hat.
    3. Es denkt sich ein Passwort aus (zufällig, 24 Zeichen) und legt über `sudo mariadb` die Datenbank und einen
       Benutzer mit dem Namen des Projekts an (CREATE … IF NOT EXISTS, das Passwort neu gesetzt, alle Rechte auf diese
       eine Datenbank). sudo fragt dabei nach dem Passwort des Menschen; das SQL geht über stdin, nicht über die
       Kommandozeile, damit das neue Passwort in keiner Liste der Prozesse steht.
    4. Es schreibt einstellungen.ini (nur für den Besitzer lesbar), trägt /einstellungen.ini in .gitignore ein und
       prüft mit PHP, dass die Verbindung steht.

    Der Installer ruft es nach einer neuen Einrichtung mit --lokal und der Sprache php selbst auf; danach (oder wenn es
    dort nicht ging) fährt es der Mensch im eigenen Terminal, nie der Berater: sudo will sein Passwort.

    Exit 0 die Datenbank steht · 2 Aufruf falsch oder kein Projekt in PHP · 3 MariaDB, ihr Server, PHP oder sein
    Treiber fehlt · 4 Anlegen gescheitert (etwa sudo abgelehnt) · 5 die Verbindung mit einstellungen.ini scheitert.

    Für die Tests der Werkbank: WERKBANK_SUDO (leer: ohne sudo), WERKBANK_MARIADB_SOCKET (der Socket) und
    WERKBANK_MARIADB_BENUTZER (der Benutzer des Clients, Vorgabe: der von sudo, also root).
"""
import os
import re
import secrets
import shutil
import string
import subprocess
import sys
from pathlib import Path

import wege

DATEI = "einstellungen.ini"
SOCKETS = ("/run/mysqld/mysqld.sock", "/var/run/mysqld/mysqld.sock", "/var/lib/mysql/mysql.sock", "/tmp/mysql.sock")
EXIT_OK, EXIT_AUFRUF, EXIT_FEHLT, EXIT_ANLEGEN, EXIT_VERBINDUNG = 0, 2, 3, 4, 5
APT = "sudo apt install -y mariadb-server php-mysql"
BEFEHL = "python3 team/werkbank/werkbank.py datenbank"
# Was PHP mit einstellungen.ini tut, wie verbindung() im Projekt: parse_ini_file, PDO, eine Abfrage
_PRUEFEN = ("$e = parse_ini_file($argv[1]); if ($e === false) { fwrite(STDERR, 'einstellungen.ini nicht lesbar'); "
            "exit(1); } try { $db = new PDO($e['dsn'] ?? '', $e['benutzer'] ?? '', $e['passwort'] ?? '', "
            "[PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION]); echo $db->query('SELECT DATABASE()')->fetchColumn(); } "
            "catch (Throwable $f) { fwrite(STDERR, $f->getMessage()); exit(1); }")


class DatenbankFalsch(Exception):
    """Etwas fehlt oder scheitert; code ist der Exit-Code, der Text sagt, was."""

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
    return (f'; Die Datenbank zum Ausprobieren, angelegt von werkbank.py datenbank (Kit-BL-602). Nie in git.\n'
            f'dsn = "mysql:unix_socket={sock};dbname={name};charset=utf8mb4"\nbenutzer = "{name}"\n'
            f'passwort = "{kennwort}"\n')


def sql_text(name, kennwort):
    """Das SQL für Datenbank und Benutzer; nochmal ausgeführt setzt es nur das Passwort neu."""
    return (f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;\n"
            f"CREATE USER IF NOT EXISTS '{name}'@'localhost' IDENTIFIED BY '{kennwort}';\n"
            f"ALTER USER '{name}'@'localhost' IDENTIFIED BY '{kennwort}';\n"
            f"GRANT ALL PRIVILEGES ON `{name}`.* TO '{name}'@'localhost';\n")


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


def _gitignore(wurzel):
    pfad = Path(wurzel) / ".gitignore"
    zeilen = pfad.read_text(encoding="utf-8").splitlines() if pfad.is_file() else []
    if "/einstellungen.ini" not in zeilen:
        with pfad.open("a", encoding="utf-8", newline="\n") as f:
            f.write(("\n" if zeilen and zeilen[-1].strip() else "")
                    + "# Die Zugangsdaten der Datenbank (Kit-BL-582): nie in git\n/einstellungen.ini\n")


def anlegen(wurzel, ausgabe=print):
    """Der Ablauf (siehe oben); der Name der Datenbank oder DatenbankFalsch."""
    wurzel = Path(wurzel)
    datei = wurzel / DATEI
    if datei.is_file():
        grund = verbindung_pruefen(datei)
        if grund is None:
            ausgabe(f"Die Datenbank steht schon: {DATEI} passt, PHP kommt an die Datenbank.")
            return name_fuer(wurzel)
        raise DatenbankFalsch(EXIT_VERBINDUNG, f"{DATEI} liegt da, aber PHP kommt damit nicht an die Datenbank: "
                                               f"{grund}. Lösch die Datei, dann legt dieser Befehl alles neu an.")
    client = shutil.which("mariadb") or shutil.which("mysql")
    sock = socket_pfad()
    if not client or not sock:
        raise DatenbankFalsch(EXIT_FEHLT, f"MariaDB fehlt oder ihr Server läuft nicht. Unter Debian: {APT}")
    php = shutil.which("php")
    if not php or "pdo_mysql" not in subprocess.run([php, "-m"], capture_output=True, text=True,
                                                    check=False).stdout.split():
        raise DatenbankFalsch(EXIT_FEHLT, f"PHP oder sein Treiber für MariaDB fehlt. Unter Debian: {APT}")
    name, kennwort = name_fuer(wurzel), passwort()
    sudo = os.environ.get("WERKBANK_SUDO", "sudo")
    befehl = ([sudo] if sudo else []) + [client]
    if "WERKBANK_MARIADB_SOCKET" in os.environ:
        befehl += ["--no-defaults", f"--socket={sock}", f"--user={os.environ.get('WERKBANK_MARIADB_BENUTZER', 'root')}"]
    ausgabe(f"Ich lege die Datenbank „{name}“ zum Ausprobieren an"
            + (f"; {sudo} fragt dich gleich nach deinem Passwort." if sudo else "."))
    lauf = subprocess.run(befehl, input=sql_text(name, kennwort), text=True, capture_output=True,
                          check=False)
    if lauf.returncode != 0:
        raise DatenbankFalsch(EXIT_ANLEGEN, "Die Datenbank ließ sich nicht anlegen: "
                              + (" ".join(lauf.stderr.split())[:300] or f"Code {lauf.returncode}")
                              + (". Fahr den Befehl in deinem eigenen Terminal, dort fragt sudo nach deinem Passwort: "
                                 f"{BEFEHL}" if sudo else ""))
    fd = os.open(datei, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)  # nie für andere lesbar, auch nicht kurz
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        f.write(ini_text(name, kennwort, sock))
    _gitignore(wurzel)
    grund = verbindung_pruefen(datei)
    if grund is not None:
        raise DatenbankFalsch(EXIT_VERBINDUNG, f"Angelegt, aber PHP kommt nicht an die Datenbank: {grund}")
    ausgabe(f"Die Datenbank steht: „{name}“. Die Zugangsdaten liegen in {DATEI} (nicht in git).")
    return name


def main(werte, wurzel):
    """Der Befehl `werkbank.py datenbank`."""
    if werte:
        print("Aufruf: werkbank.py datenbank (im Ordner eines Projekts in PHP)", file=sys.stderr)
        return EXIT_AUFRUF
    if wege.stack_oder_python(wurzel) != "php":
        print("datenbank: nur für ein Projekt in PHP (stack = \"php\" in werkbank.toml).", file=sys.stderr)
        return EXIT_AUFRUF
    try:
        anlegen(wurzel)
    except DatenbankFalsch as e:
        print(f"datenbank: {e}", file=sys.stderr)
        return e.code
    return EXIT_OK
