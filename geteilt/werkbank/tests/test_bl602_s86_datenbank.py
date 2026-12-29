"""Skizze H, Welle S86 (Kit-BL-602) und S86b (Kit-BL-603, Kit-BL-604): Das Kit führt den Menschen zur Datenbank zum
Ausprobieren eines Projekts in PHP; den einen Schritt als root tippt er selbst.

DER ANLASS
    Seit S84 (Kit-BL-582) baut das Kit Seiten in PHP mit einer Datenbank in MariaDB. Die Datenbank, in der der Mensch
    seine Seiten ausprobiert, legte er von Hand an: zwei Befehle aus dem Howto abtippen, darin ein selbst ausgedachtes
    Passwort an zwei Stellen. Der Owner am 2026-12-26, als er das erste Projekt in PHP anlegte, wörtlich: „3. Sollte in
    Zukunft das kit den user automatisch führen“. S86 ließ den Befehl dafür sudo mariadb selbst rufen. Der Owner darauf,
    wörtlich: „sudo gibt es hier aber nicht“, „Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich
    von Hand.“ und „Ich breche die Installation ab, das berücksichtigen, den User FÜHREN und nicht su Rechte abnehmen!
    So das kit anpassen, das Projekt erneut löschen und alles vorbereiten für einen nächsten Lauf.“ Dabei fiel auf,
    dass ein frisches Projekt /einstellungen.ini nie in .gitignore bekam (Kit-BL-604).

WAS HIER GEPRUEFT WIRD
    (1) Name, Passwort, einstellungen.ini, SQL und was aus einer fremden einstellungen.ini nie ins SQL kommt.
    (2) werkbank.py datenbank: nur in einem Projekt in PHP, ohne Argumente; die Hilfe nennt es.
    (3) Die Zeile für root: su -c oder sudo, je nach den Gruppen des Menschen, ohne Backticks, mit der Prüfung dahinter
        (apt mit su -: test_bl639_s91_zeilen_fuer_root.py).
    (4) Kein Code des Kits ruft sudo, su oder dergleichen; datenbank ruft nur PHP.
    (5) Gegen einen Server zum Wegwerfen MIT Rechteprüfung: Exit 46 mit der Zeile; der Test tippt sie als root, wie
        der Mensch; dann steht die Datenbank (Exit 0), der Benutzer darf nur seine, einstellungen.sql ist weg. Passt
        das Passwort nicht mehr, führt der Befehl wieder zur Zeile, und danach steht sie wieder.
    (6) Der Installer: ein frisches Projekt ohne .gitignore bekommt beide Zeilen; ohne Terminal nennt er den Befehl,
        mit einem Menschen fährt er ihn (ohne root). Die pwsh-Fassung ebenso (blind, plans/windows-nachweis.md).
    (7) Handabnahme, Karte und Howto führen den Menschen und schicken ihn nie an sudo aus dem Kit.
"""
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest

import datenbank
import handabnahme
import werkbank
import wissen

WERKBANK = Path(datenbank.__file__).resolve().parent
KIT = WERKBANK.parents[1]
HOWTO = KIT / "doku" / "howto-lokal-mit-cline.md"
ROOT_WERKZEUGE = ("sudo", "su", "pkexec", "run0", "doas")
NICHT_WINDOWS = pytest.mark.skipif(os.name == "nt", reason="root und seine Gruppen gibt es unter Windows nicht")


def _programm(name):
    return shutil.which(name) or next((str(Path(o) / name) for o in ("/usr/sbin", "/usr/local/sbin")
                                       if (Path(o) / name).is_file()), None)


def _pdo_mysql():
    php = shutil.which("php")
    return bool(php) and "pdo_mysql" in subprocess.run([php, "-m"], capture_output=True, text=True,
                                                       check=False).stdout.split()


MARIADB = pytest.mark.skipif(not (_pdo_mysql() and _programm("mariadb-install-db") and _programm("mariadbd")
                                  and (shutil.which("mariadb") or shutil.which("mysql"))),
                             reason="PHP mit pdo_mysql oder MariaDB fehlt")
KLEIN = ["--innodb-buffer-pool-size=16M", "--innodb-log-file-size=4M"]


def _projekt(wurzel, stack="php", gitignore="/notizen/\n"):
    wurzel.mkdir(parents=True, exist_ok=True)
    (wurzel / "werkbank.toml").write_text(f'[techstack]\nstack = "{stack}"\n', encoding="utf-8")
    if gitignore is not None:
        (wurzel / ".gitignore").write_text(gitignore, encoding="utf-8")
    return wurzel


@pytest.fixture
def ohne_sudo(monkeypatch):
    """Ein Mensch ohne sudo (wie der Owner): die Zeile mit su -c."""
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: False)
    return monkeypatch


@pytest.fixture(scope="module")
def server_mit_rechten():
    """Ein Server von MariaDB zum Wegwerfen, anders als der der Brücke MIT Rechteprüfung: root kommt ohne Passwort über
    den Socket hinein (wie root unter Debian), jeder andere Benutzer nur mit seinem Passwort."""
    ordner = Path(tempfile.mkdtemp(prefix="bl602-mariadb-"))  # kurz: ein Socket verträgt keine 108 Zeichen
    sock = ordner / "sock"
    (ordner / "tmp").mkdir()
    klein = [*KLEIN, f"--tmpdir={ordner / 'tmp'}"]  # Kit-BL-618: wie phpbruecke._Server
    lauf = subprocess.run([_programm("mariadb-install-db"), "--no-defaults", f"--datadir={ordner / 'daten'}",
                           "--auth-root-authentication-method=normal", "--skip-test-db", "--skip-name-resolve",
                           *klein], capture_output=True, text=True, timeout=120, check=False)
    assert lauf.returncode == 0, lauf.stderr[-800:]
    prozess = subprocess.Popen([_programm("mariadbd"), "--no-defaults", f"--datadir={ordner / 'daten'}",
                                f"--socket={sock}", "--skip-networking", f"--pid-file={ordner / 'pid'}",
                                f"--log-error={ordner / 'fehler.log'}", *klein],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        ende = time.monotonic() + 60
        while time.monotonic() < ende and prozess.poll() is None:
            if sock.exists():
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
                    if s.connect_ex(str(sock)) == 0:
                        break
            time.sleep(0.05)
        else:
            pytest.fail("MariaDB startete nicht")
        yield sock
    finally:
        prozess.terminate()
        try:
            prozess.wait(timeout=30)
        except subprocess.TimeoutExpired:
            prozess.kill()
        shutil.rmtree(ordner, ignore_errors=True)


def _client(sock, benutzer, kennwort, sql):
    befehl = [shutil.which("mariadb") or shutil.which("mysql"), "--no-defaults", f"--socket={sock}",
              f"--user={benutzer}", "-N", "-e", sql]
    if kennwort:
        befehl.insert(4, f"--password={kennwort}")
    return subprocess.run(befehl, capture_output=True, text=True, timeout=60, check=False)


def _tippt_als_root(sock, wurzel):
    """Was der Mensch mit der Zeile tut: einstellungen.sql als root in mariadb (hier root des Servers zum Wegwerfen)."""
    with (wurzel / datenbank.SQL_DATEI).open(encoding="utf-8") as sql:
        lauf = subprocess.run([shutil.which("mariadb") or shutil.which("mysql"), "--no-defaults", f"--socket={sock}",
                               "--user=root"], stdin=sql, capture_output=True, text=True, timeout=60, check=False)
    assert lauf.returncode == 0, lauf.stderr


def _ini(datei):
    werte = {}
    for zeile in datei.read_text(encoding="utf-8").splitlines():
        if "=" in zeile and not zeile.startswith(";"):
            name, wert = zeile.split("=", 1)
            werte[name.strip()] = wert.strip().strip('"')
    return werte


def test_kein_test_fasst_den_server_der_maschine_an():
    sock = os.environ.get("WERKBANK_MARIADB_SOCKET", "")
    assert "werkbank-kein-mariadb-im-test" in sock and not Path(sock).exists()


# --- (1) Name, Passwort, Dateien und SQL -------------------------------------------------------------------------------

def test_der_name_kommt_aus_dem_ordner(tmp_path):
    assert datenbank.name_fuer(tmp_path / "meinprojekt") == "meinprojekt"
    assert datenbank.name_fuer(tmp_path / "Mein Projekt") == "mein_projekt"
    assert datenbank.name_fuer(tmp_path / "Über-Äpfel & Söße") == "ueber_aepfel_soesse"
    assert datenbank.name_fuer(tmp_path / "2026-buch") == "p_2026_buch"
    assert datenbank.name_fuer(tmp_path / "---") == "projekt"
    lang = datenbank.name_fuer(tmp_path / ("sehr_langer_name_" * 4))
    assert len(lang) <= 32 and lang.startswith("sehr_langer_name_")


def test_das_passwort_ist_zufaellig_und_harmlos():
    eins, zwei = datenbank.passwort(), datenbank.passwort()
    assert len(eins) == 24 and eins.isalnum() and eins.isascii() and eins != zwei


def test_ini_und_sql():
    ini = datenbank.ini_text("meinprojekt", "Abc123def456", "/run/mysqld/mysqld.sock")
    assert 'dsn = "mysql:unix_socket=/run/mysqld/mysqld.sock;dbname=meinprojekt;charset=utf8mb4"' in ini
    assert 'benutzer = "meinprojekt"' in ini and 'passwort = "Abc123def456"' in ini and ini.startswith("; ")
    sql = datenbank.sql_text("meinprojekt", "meinprojekt", "Abc123def456")
    assert "CREATE DATABASE IF NOT EXISTS `meinprojekt` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" in sql
    assert "CREATE USER IF NOT EXISTS 'meinprojekt'@'localhost' IDENTIFIED BY 'Abc123def456';" in sql
    assert "ALTER USER 'meinprojekt'@'localhost' IDENTIFIED BY 'Abc123def456';" in sql
    assert "GRANT ALL PRIVILEGES ON `meinprojekt`.* TO 'meinprojekt'@'localhost';" in sql
    assert "*.*" not in sql and sql.startswith("-- ")


def test_aus_einer_fremden_ini_kommt_nichts_ins_sql(tmp_path):
    """Die Werte aus einstellungen.ini landen im SQL, das root fährt: nur, was der Befehl selbst schreibt."""
    datei = tmp_path / datenbank.DATEI
    datei.write_text(datenbank.ini_text("meinprojekt", "Abc123def456", "/s"), encoding="utf-8")
    assert datenbank.ini_lesen(datei) == ("meinprojekt", "meinprojekt", "Abc123def456")
    for alt, neu in (("benutzer = \"meinprojekt\"", "benutzer = \"x'; DROP DATABASE mysql; --\""),
                     ("dbname=meinprojekt", "dbname=a`b"), ("Abc123def456", "kurz"), ("Abc123def456", "Abc 123'def")):
        datei.write_text(datenbank.ini_text("meinprojekt", "Abc123def456", "/s").replace(alt, neu), encoding="utf-8")
        assert datenbank.ini_lesen(datei) is None, neu
    datei.write_bytes(b"\xff\xfe")
    assert datenbank.ini_lesen(datei) is None


@pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
def test_php_liest_die_datei(tmp_path):
    datei = tmp_path / datenbank.DATEI
    datei.write_text(datenbank.ini_text("meinprojekt", datenbank.passwort(), "/run/mysqld/mysqld.sock"),
                     encoding="utf-8")
    lauf = subprocess.run(["php", "-r", "echo json_encode(parse_ini_file($argv[1]));", str(datei)],
                          capture_output=True, text=True, check=True)
    assert '"dsn":"mysql:unix_socket=\\/run\\/mysqld\\/mysqld.sock;dbname=meinprojekt;charset=utf8mb4"' in lauf.stdout


# --- (2) der Aufruf ----------------------------------------------------------------------------------------------------

def test_nur_in_einem_projekt_in_php(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(_projekt(tmp_path / "py", stack="python"))
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_AUFRUF
    assert "nur für ein Projekt in PHP" in capsys.readouterr().err
    monkeypatch.chdir(_projekt(tmp_path / "php"))
    assert werkbank.main(["datenbank", "weiter"]) == datenbank.EXIT_AUFRUF
    assert not (tmp_path / "php" / datenbank.DATEI).exists()


def test_die_hilfe_nennt_den_befehl():
    block = werkbank.HILFE_ENDE.split("\n  datenbank ")[1].split("\n\n")[0]
    assert "Datenbank zum Ausprobieren eines Projekts in PHP" in block and "Ruft nie sudo oder su" in block
    for code in (datenbank.EXIT_AUFRUF, datenbank.EXIT_FEHLT, datenbank.EXIT_EINSTELLUNGEN, datenbank.EXIT_AN_DICH):
        assert f"Exit {code}: " in block, code
    assert "WERKBANK_SUDO" not in werkbank.HILFE_ENDE


def test_ohne_mariadb(tmp_path, ohne_sudo, capsys):
    ohne_sudo.chdir(_projekt(tmp_path / "meinprojekt"))
    ohne_sudo.setattr(datenbank, "server_installiert", lambda: False)
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_FEHLT
    fehler = capsys.readouterr().err
    assert "MariaDB fehlt. Installieren darf nur root, das machst du selbst" in fehler
    assert '(su fragt nach dem Passwort von root): su - -c "apt install -y mariadb-server php-mysql"; echo "Exit $?"' \
        in fehler
    assert not (tmp_path / "meinprojekt" / datenbank.DATEI).exists()


# --- (3) die Zeile für root --------------------------------------------------------------------------------------------

@NICHT_WINDOWS
def test_die_zeile_fuer_root(monkeypatch):
    unter_home = Path.home() / "Projects" / "meinprojekt"
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: False)
    assert datenbank.zeile_fuer_root(unter_home) == (
        'cd ~/Projects/meinprojekt && su -c "mariadb < einstellungen.sql" && '
        'python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"')
    assert datenbank.wer_fragt() == ("su", "dem Passwort von root")
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: True)
    assert datenbank.zeile_fuer_root(unter_home) == (
        "cd ~/Projects/meinprojekt && sudo mariadb < einstellungen.sql && "
        'python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"')
    assert datenbank.wer_fragt() == ("sudo", "deinem Passwort")
    mit_leerzeichen = datenbank.zeile_fuer_root(Path.home() / "Projects" / "mein projekt")
    assert mit_leerzeichen.startswith("cd ~/'Projects/mein projekt' && ")
    ausserhalb = Path("/srv/projekt")
    if not str(ausserhalb).startswith(str(Path.home())):
        assert datenbank.zeile_fuer_root(ausserhalb).startswith("cd /srv/projekt && ")
    for zeile in (mit_leerzeichen, datenbank.zeile_fuer_root(unter_home)):
        assert "`" not in zeile


@NICHT_WINDOWS
def test_darf_sudo_sieht_nur_nach(monkeypatch):
    """Die Gruppen entscheiden, welche Zeile der Mensch sieht; sudo selbst wird dafür nie gefahren."""
    import grp
    namen = {101: "plugdev", 27: "sudo", 10: "wheel"}
    monkeypatch.setattr(grp, "getgrgid", lambda gid: type("G", (), {"gr_name": namen[gid]})())
    monkeypatch.setattr(os, "getgrouplist", lambda name, gid: [101])
    assert datenbank.darf_sudo() is False
    monkeypatch.setattr(os, "getgrouplist", lambda name, gid: [101, 27])
    assert datenbank.darf_sudo() is True
    monkeypatch.setattr(os, "getgrouplist", lambda name, gid: [10])
    assert datenbank.darf_sudo() is True


# --- (4) nie root ------------------------------------------------------------------------------------------------------

def test_kein_code_des_kits_ruft_root():
    werkzeuge = "|".join(ROOT_WERKZEUGE)
    for datei in sorted(WERKBANK.rglob("*.py")):
        if "tests" in datei.relative_to(WERKBANK).parts:
            continue
        text = datei.read_text(encoding="utf-8")
        assert not re.search(rf"""\[\s*["'](?:{werkzeuge})["']""", text), datei
        assert not re.search(rf"""which\(\s*["'](?:{werkzeuge})["']""", text), datei
    for name, muster in (("bash/install.sh", rf"(?m)^\s*(?:{werkzeuge})\s"),
                         ("pwsh/install.ps1", rf"(?m)^\s*&?\s*(?:{werkzeuge})\s")):
        datei = KIT / name
        if datei.is_file():
            assert not re.search(muster, datei.read_text(encoding="utf-8-sig")), name


@MARIADB
def test_datenbank_ruft_nur_php(tmp_path, ohne_sudo, server_mit_rechten):
    gerufen = []
    echt = subprocess.run

    def merken(befehl, *args, **kwargs):
        gerufen.append(Path(befehl[0]).name)
        return echt(befehl, *args, **kwargs)

    ohne_sudo.setattr(datenbank.subprocess, "run", merken)
    ohne_sudo.setenv("WERKBANK_MARIADB_SOCKET", str(server_mit_rechten))
    wurzel = _projekt(tmp_path / "nurphp")
    assert datenbank.fuehren(wurzel, ausgabe=lambda _: None) == datenbank.EXIT_AN_DICH
    assert gerufen and set(gerufen) == {"php"}, gerufen


# --- (5) gegen einen Server mit Rechteprüfung --------------------------------------------------------------------------

@MARIADB
def test_fuehrt_zur_zeile_und_dann_steht_die_datenbank(tmp_path, ohne_sudo, server_mit_rechten, capsys):
    wurzel = _projekt(tmp_path / "meinprojekt", gitignore="/notizen/")
    ohne_sudo.setenv("WERKBANK_MARIADB_SOCKET", str(server_mit_rechten))
    ohne_sudo.chdir(wurzel)
    # 1. der Befehl schreibt die Dateien und zeigt die Zeile; angelegt ist noch nichts
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_AN_DICH, capsys.readouterr().err
    aus = capsys.readouterr().out
    assert "Die Datenbank zum Ausprobieren heißt „meinprojekt“; ihre Zugangsdaten stehen in einstellungen.ini" in aus
    assert "Anlegen darf sie nur root, und das machst du selbst: Kopier diese Zeile in dein Terminal. Dabei fragt su " \
           "nach\ndem Passwort von root, danach prüft das Kit, ob die Datenbank steht." in aus
    assert f"\n    {datenbank.zeile_fuer_root(wurzel)}\n" in aus
    ini, sql = wurzel / datenbank.DATEI, wurzel / datenbank.SQL_DATEI
    for datei in (ini, sql):
        assert stat.S_IMODE(datei.stat().st_mode) == 0o600, datei
    werte = _ini(ini)
    assert werte["benutzer"] == "meinprojekt" and len(werte["passwort"]) == 24
    assert werte["dsn"] == f"mysql:unix_socket={server_mit_rechten};dbname=meinprojekt;charset=utf8mb4"
    assert sql.read_text(encoding="utf-8") == datenbank.sql_text("meinprojekt", "meinprojekt", werte["passwort"])
    assert (wurzel / ".gitignore").read_text(encoding="utf-8") == (
        "/notizen/\n" + datenbank.GITIGNORE_KOPF + "\n/einstellungen.ini\n/einstellungen.sql\n")
    assert "meinprojekt" not in _client(server_mit_rechten, "root", "", "SHOW DATABASES").stdout.split()
    # 2. der Mensch tippt die Zeile als root; dahinter prüft der Befehl
    _tippt_als_root(server_mit_rechten, wurzel)
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_OK
    assert "Die Datenbank steht: „meinprojekt“. Die Zugangsdaten liegen in einstellungen.ini (nicht in git)." \
        in capsys.readouterr().out
    assert not sql.exists()
    # der Benutzer darf in seiner Datenbank alles, sonst nichts
    r = _client(server_mit_rechten, "meinprojekt", werte["passwort"],
                "USE meinprojekt; CREATE TABLE t (n INT); INSERT INTO t VALUES (7); SELECT n FROM t; "
                "SELECT @@character_set_database;")
    assert r.returncode == 0 and r.stdout.split() == ["7", "utf8mb4"], r.stderr
    r = _client(server_mit_rechten, "meinprojekt", werte["passwort"], "CREATE DATABASE andere")
    assert r.returncode != 0 and "denied" in r.stderr.lower()
    # 3. ein zweiter Lauf ändert nichts
    vorher = ini.read_bytes()
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_OK
    assert ini.read_bytes() == vorher and (wurzel / ".gitignore").read_text(encoding="utf-8").count(
        "/einstellungen.ini") == 1
    capsys.readouterr()
    # 4. passt das Passwort nicht mehr, führt der Befehl wieder zur Zeile; danach steht sie wieder, mit den Daten
    neu = "Zz" + werte["passwort"][2:]
    ini.write_text(ini.read_text(encoding="utf-8").replace(werte["passwort"], neu), encoding="utf-8")
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_AN_DICH
    assert f"IDENTIFIED BY '{neu}'" in sql.read_text(encoding="utf-8")
    _tippt_als_root(server_mit_rechten, wurzel)
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_OK
    assert _client(server_mit_rechten, "meinprojekt", neu, "SELECT n FROM meinprojekt.t").stdout.split() == ["7"]
    # 5. eine fremde einstellungen.ini: Exit 5, kein SQL
    ini.write_text(ini.read_text(encoding="utf-8").replace('benutzer = "meinprojekt"', "benutzer = \"x'y\""),
                   encoding="utf-8")
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_EINSTELLUNGEN
    assert f"Lösch die Datei, dann richtet {datenbank.BEFEHL} alles neu ein." \
        in capsys.readouterr().err
    assert not sql.exists()


@MARIADB
def test_als_befehl_im_terminal(tmp_path, server_mit_rechten):
    """Der Weg des Menschen: python3 team/werkbank/werkbank.py datenbank im Ordner des Projekts, die Zeile, die Prüfung."""
    wurzel = _projekt(tmp_path / "2026 Kasse", gitignore=None)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    env["WERKBANK_MARIADB_SOCKET"] = str(server_mit_rechten)
    befehl = [sys.executable, str(WERKBANK / "werkbank.py"), "datenbank"]
    r = subprocess.run(befehl, cwd=wurzel, env=env, capture_output=True, text=True, timeout=120, check=False)
    assert r.returncode == datenbank.EXIT_AN_DICH, r.stderr
    assert "„p_2026_kasse“" in r.stdout and "mariadb < einstellungen.sql" in r.stdout
    assert (wurzel / ".gitignore").read_text(encoding="utf-8").endswith("/einstellungen.ini\n/einstellungen.sql\n")
    _tippt_als_root(server_mit_rechten, wurzel)
    r = subprocess.run(befehl, cwd=wurzel, env=env, capture_output=True, text=True, timeout=120, check=False)
    assert r.returncode == datenbank.EXIT_OK, r.stderr
    assert _ini(wurzel / datenbank.DATEI)["benutzer"] == "p_2026_kasse" and not (wurzel / datenbank.SQL_DATEI).exists()


# --- (6) der Installer -------------------------------------------------------------------------------------------------

def _installiere(ziel, *argumente, umgebung=None):
    ohne = {k: v for k, v in os.environ.items()
            if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    ohne.update(umgebung or {})
    return subprocess.run(["bash", str(KIT / "bash" / "install.sh"), str(ziel), *argumente], env=ohne,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600, check=False)


def _git(wurzel, *args):
    return subprocess.run(["git", "-C", str(wurzel), *args], capture_output=True, text=True, check=True).stdout


def _wie_bash(pfad):
    """pfad, wie install.sh ihn nennt: unter Git Bash /tmp/… oder /c/… statt C:\\…, sonst unverändert."""
    return subprocess.run(["bash", "-c", 'cd "$1" && pwd', "_", str(pfad)], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout.strip()


def test_ein_frisches_projekt_haelt_die_datenbank_aus_git(tmp_path):
    """Wie der Owner ein Projekt anlegt: git init und ein leerer Commit, KEINE .gitignore (anders als git_repo). Bis S86
    trug der Installer /einstellungen.ini dann nie ein (Kit-BL-604)."""
    if not (KIT / "bash" / "install.sh").is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    repo = tmp_path / "frisch"
    repo.mkdir()
    _git(repo, "init", "-q")
    for schluessel, wert in (("user.name", "Test"), ("user.email", "test@example.invalid"),
                             ("core.autocrlf", "false"), ("commit.gpgsign", "false")):
        _git(repo, "config", schluessel, wert)
    _git(repo, "commit", "-q", "--allow-empty", "-m", "init")
    r = _installiere(repo, "--lokal", "--nicht-interaktiv", "--ohne-selbsttest",
                     umgebung={"TEAM_INIT_SPRACHE": "php", "TEAM_INIT_ZWECK": "Ein Kassenbuch im Browser."})
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    zeilen = (repo / ".gitignore").read_text(encoding="utf-8").split("\n")
    assert zeilen.count("/einstellungen.ini") == 1 and zeilen.count("/einstellungen.sql") == 1
    assert (repo / "team" / "werkbank" / "datenbank.py").read_bytes() == (WERKBANK / "datenbank.py").read_bytes()
    hinweis = "Die Datenbank zum Ausprobieren fehlt noch (einstellungen.ini). Einmal in deinem Terminal:"
    befehl = f'cd "{_wie_bash(repo)}" && {datenbank.BEFEHL}; echo "Exit $?"'
    fuehrung = "Der Befehl schreibt einstellungen.ini und zeigt dir die eine Zeile, die du selbst als root tippst."
    for teil in (hinweis, befehl, fuehrung):
        assert teil in r.stdout, teil
    assert r.stdout.index(hinweis) < r.stdout.index("Weiter mit dem Berater")
    assert not (repo / datenbank.DATEI).exists()
    # das Update: die Zeilen nicht doppelt, der Hinweis wieder; mit einstellungen.ini schweigt es
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "installiert")
    r = _installiere(repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert hinweis in r.stdout and befehl in r.stdout
    zeilen = (repo / ".gitignore").read_text(encoding="utf-8").split("\n")
    assert zeilen.count("/einstellungen.ini") == 1 and zeilen.count("/einstellungen.sql") == 1
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "aktualisiert", "--allow-empty")
    (repo / datenbank.DATEI).write_text('dsn = "x"\n', encoding="utf-8")
    assert _git(repo, "status", "--short") == ""
    r = _installiere(repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0 and hinweis not in r.stdout


def test_der_installer_fuehrt_ohne_root():
    sh = KIT / "bash" / "install.sh"
    if not sh.is_file():
        pytest.skip("install.sh liegt nur im Kit")
    text = sh.read_text(encoding="utf-8")
    funktion = text[text.index("werkbank_datenbank() {"):text.index("# werkbank.toml gehoert dem Projekt")]
    assert '[ "$INTERAKTIV" -eq 1 ] && [ -t 0 ] && [ -t 1 ]' in funktion
    assert '(cd "$ZIEL" && "$PYTHON" team/werkbank/werkbank.py datenbank) || true' in funktion
    assert "sudo" not in funktion
    assert "„Und root Rechte bekommt kein Programm und auch kein Agent. Das mache ich von Hand.“" in text
    assert text.count("werkbank_datenbank  # Kit-BL-602") == 1, "frisch, nach dem Commit"
    assert "if werkbank_gewollt; then werkbank_datenbank; fi  # Kit-BL-602" in text, "im Update"
    php = text[text.index("werkbank_php() {"):].split("\n}\n")[0]
    assert ".gitignore" not in php, "die Zeilen stehen in werkbank_gitignore"
    gi = text[text.index("werkbank_gitignore() {"):].split("\n}\n")[0]
    assert "for zeile in /einstellungen.ini /einstellungen.sql; do" in gi


def test_die_pwsh_fassung_fuehrt_ebenso():
    """Blind geschrieben (plans/windows-nachweis.md, Welle S86 und S86b)."""
    ps1 = KIT / "pwsh" / "install.ps1"
    if not ps1.is_file():
        pytest.skip("install.ps1 liegt nur im Kit")
    text = ps1.read_text(encoding="utf-8-sig")
    assert "function Werkbank-Datenbank {" in text
    assert "Werkbank-Datenbank  # Kit-BL-602" in text
    assert "if (Werkbank-Gewollt) { Werkbank-Datenbank }  # Kit-BL-602" in text
    assert "$py team/werkbank/werkbank.py datenbank" in text
    assert "die eine Zeile, die du selbst als root tippst" in text
    gi = text[text.index("function Werkbank-Gitignore {"):text.index("function Werkbank-Selbsttest {")]
    assert "@('/einstellungen.ini', '/einstellungen.sql')" in gi
    php = text[text.index("function Werkbank-Php {"):text.index("function Werkbank-Datenbank {")]
    assert "Add-Content" not in php and "/einstellungen.ini" not in php


# --- (7) Handabnahme, Karte und Howto ----------------------------------------------------------------------------------

def test_die_handabnahme_fuehrt():
    satz = handabnahme.SEITE_PHP.format(ordner="src")
    assert datenbank.BEFEHL in satz and "(Kit-BL-602, Kit-BL-603)" in satz
    assert "in seinem eigenen Terminal" in satz and "die eine Zeile, die er selbst als root tippt" in satz
    assert "Du fährst nichts davon selbst, nie sudo oder su" in satz and "Howto" not in satz


def test_die_karte_fuehrt():
    karte = wissen.lesen("php", next(k for k in wissen.index("php") if k.datei == "geruest.md"))
    assert f"`{datenbank.BEFEHL}`" in karte and "sudo mariadb" not in karte
    assert "die eine Zeile, die er selbst als root tippt" in karte and "rufst nie `sudo` oder `su`" in karte


def test_das_howto_fuehrt():
    if not HOWTO.is_file():
        pytest.skip("das Howto liegt nur im Kit")
    howto = HOWTO.read_text(encoding="utf-8")
    abschnitt = howto[howto.index("**Deine Datenbank zum Ausprobieren (einmal je Projekt).**"):
                      howto.index("**Die Seiten ausprobieren.**")]
    assert "Root-Rechte bekommt das Kit nie: Es ruft weder `sudo` noch `su`." in abschnitt
    assert ('    cd ~/Projects/meinprojekt && su -c "mariadb < einstellungen.sql" && '
            'python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"') in abschnitt
    assert 'python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"' in abschnitt
    for code in ("`Exit 0`", "`Exit 46`", "`Exit 3`", "`Exit 5`"):
        assert code in abschnitt, code
    assert "DEIN-PASSWORT" not in howto and "sudo mariadb -e" not in howto
    assert 'su - -c "apt install -y php-cli php-mysql php-mbstring mariadb-server"; echo "Exit $?"' in howto
    assert "**Was root darf, machst du selbst.**" in howto
