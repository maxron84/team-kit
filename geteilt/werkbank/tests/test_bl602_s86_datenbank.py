"""Skizze H, Welle S86 (Kit-BL-602): Das Kit legt die Datenbank zum Ausprobieren eines Projekts in PHP selbst an.

DER ANLASS
    Seit S84 (Kit-BL-582) baut das Kit Seiten in PHP mit einer Datenbank in MariaDB. Die Datenbank, in der der Mensch
    seine Seiten ausprobiert, legte er von Hand an: zwei Befehle aus dem Howto abtippen, darin ein selbst ausgedachtes
    Passwort an zwei Stellen. Der Owner am 2026-12-26, als er das erste Projekt in PHP anlegte, wörtlich: „3. Sollte in
    Zukunft das kit den user automatisch führen“.

WAS HIER GEPRUEFT WIRD
    (1) Name, Passwort, einstellungen.ini und SQL: klein, sicher, wiederholbar.
    (2) werkbank.py datenbank: nur in einem Projekt in PHP, ohne Argumente; ohne MariaDB Exit 3 mit der Zeile für apt.
    (3) Gegen einen Server zum Wegwerfen MIT Rechteprüfung: Datenbank und Benutzer stehen, der Benutzer darf nur seine
        Datenbank, einstellungen.ini ist nur für den Besitzer lesbar und steht genau einmal in .gitignore; ein zweiter
        Lauf ändert nichts; passt die Datei nicht mehr, Exit 5. Lehnt sudo ab, Exit 4 mit dem Befehl für das eigene
        Terminal.
    (4) Der Installer fährt den Befehl nur, wenn ein Mensch ihn im Terminal fährt; sonst (Tests, Claude, Skript) nennt er
        ihn, frisch wie im Update. Die pwsh-Fassung nennt ihn (blind, plans/windows-nachweis.md).
    (5) Handabnahme, Karte und Howto schicken den Menschen an den Befehl, nicht mehr an Befehle zum Abtippen.
"""
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import pytest
from test_bau import _git

import datenbank
import handabnahme
import werkbank
import wissen

WERKBANK = Path(datenbank.__file__).resolve().parent
KIT = WERKBANK.parents[1]
HOWTO = KIT / "doku" / "howto-lokal-mit-cline.md"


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
def umgebung(monkeypatch):
    """Ohne Socket und Benutzer der Maschine; sudo bleibt `false` (conftest), bis ein Test es selbst setzt."""
    for name in ("WERKBANK_MARIADB_SOCKET", "WERKBANK_MARIADB_BENUTZER"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("WERKBANK_SUDO", "false")
    return monkeypatch


def test_kein_test_ruft_sudo():
    assert os.environ.get("WERKBANK_SUDO") == "false"


@pytest.fixture(scope="module")
def server_mit_rechten():
    """Ein Server von MariaDB zum Wegwerfen, anders als der der Brücke MIT Rechteprüfung: root kommt ohne Passwort
    über den Socket hinein (wie unter Debian mit sudo), jeder andere Benutzer nur mit seinem Passwort."""
    ordner = Path(tempfile.mkdtemp(prefix="bl602-mariadb-"))  # kurz: ein Socket verträgt keine 108 Zeichen
    sock = ordner / "sock"
    lauf = subprocess.run([_programm("mariadb-install-db"), "--no-defaults", f"--datadir={ordner / 'daten'}",
                           "--auth-root-authentication-method=normal", "--skip-test-db", "--skip-name-resolve",
                           *KLEIN], capture_output=True, text=True, timeout=120, check=False)
    assert lauf.returncode == 0, lauf.stderr[-800:]
    prozess = subprocess.Popen([_programm("mariadbd"), "--no-defaults", f"--datadir={ordner / 'daten'}",
                                f"--socket={sock}", "--skip-networking", f"--pid-file={ordner / 'pid'}",
                                f"--log-error={ordner / 'fehler.log'}", *KLEIN],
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


def _ini(datei):
    werte = {}
    for zeile in datei.read_text(encoding="utf-8").splitlines():
        if "=" in zeile and not zeile.startswith(";"):
            name, wert = zeile.split("=", 1)
            werte[name.strip()] = wert.strip().strip('"')
    return werte


# --- (1) Name, Passwort, Datei und SQL ---------------------------------------------------------------------------------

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
    ini = datenbank.ini_text("meinprojekt", "Abc123", "/run/mysqld/mysqld.sock")
    assert 'dsn = "mysql:unix_socket=/run/mysqld/mysqld.sock;dbname=meinprojekt;charset=utf8mb4"' in ini
    assert 'benutzer = "meinprojekt"' in ini and 'passwort = "Abc123"' in ini and ini.startswith("; ")
    sql = datenbank.sql_text("meinprojekt", "Abc123")
    assert "CREATE DATABASE IF NOT EXISTS `meinprojekt` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;" in sql
    assert "CREATE USER IF NOT EXISTS 'meinprojekt'@'localhost' IDENTIFIED BY 'Abc123';" in sql
    assert "ALTER USER 'meinprojekt'@'localhost' IDENTIFIED BY 'Abc123';" in sql
    assert "GRANT ALL PRIVILEGES ON `meinprojekt`.* TO 'meinprojekt'@'localhost';" in sql
    assert "*.*" not in sql


@pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
def test_php_liest_die_datei(tmp_path):
    datei = tmp_path / datenbank.DATEI
    datei.write_text(datenbank.ini_text("meinprojekt", datenbank.passwort(), "/run/mysqld/mysqld.sock"),
                     encoding="utf-8")
    lauf = subprocess.run(["php", "-r", "echo json_encode(parse_ini_file($argv[1]));", str(datei)],
                          capture_output=True, text=True, check=True)
    assert '"dsn":"mysql:unix_socket=\\/run\\/mysqld\\/mysqld.sock;dbname=meinprojekt;charset=utf8mb4"' in lauf.stdout


# --- (2) der Aufruf ----------------------------------------------------------------------------------------------------

def test_nur_in_einem_projekt_in_php(tmp_path, umgebung, capsys):
    umgebung.chdir(_projekt(tmp_path / "py", stack="python"))
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_AUFRUF
    assert "nur für ein Projekt in PHP" in capsys.readouterr().err
    umgebung.chdir(_projekt(tmp_path / "php"))
    assert werkbank.main(["datenbank", "weiter"]) == datenbank.EXIT_AUFRUF
    assert not (tmp_path / "php" / datenbank.DATEI).exists()


def test_die_hilfe_nennt_den_befehl():
    block = werkbank.HILFE_ENDE.split("\n  datenbank ")[1].split("\n\n")[0]
    assert "Datenbank zum Ausprobieren eines Projekts in PHP" in block and "nie der Berater" in block
    for code in (datenbank.EXIT_AUFRUF, datenbank.EXIT_FEHLT, datenbank.EXIT_ANLEGEN, datenbank.EXIT_VERBINDUNG):
        assert f"Exit {code}: " in block, code


def test_ohne_mariadb(tmp_path, umgebung, capsys):
    umgebung.setenv("WERKBANK_MARIADB_SOCKET", str(tmp_path / "gibt-es-nicht.sock"))
    umgebung.chdir(_projekt(tmp_path / "meinprojekt"))
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_FEHLT
    fehler = capsys.readouterr().err
    assert "MariaDB fehlt oder ihr Server läuft nicht" in fehler and datenbank.APT in fehler
    assert not (tmp_path / "meinprojekt" / datenbank.DATEI).exists()


# --- (3) gegen einen Server mit Rechteprüfung --------------------------------------------------------------------------

@MARIADB
def test_legt_datenbank_und_benutzer_an(tmp_path, umgebung, server_mit_rechten, capsys):
    wurzel = _projekt(tmp_path / "meinprojekt", gitignore="/notizen/")
    umgebung.setenv("WERKBANK_SUDO", "")
    umgebung.setenv("WERKBANK_MARIADB_SOCKET", str(server_mit_rechten))
    umgebung.chdir(wurzel)
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_OK, capsys.readouterr().err
    aus = capsys.readouterr().out
    assert "Ich lege die Datenbank „meinprojekt“ zum Ausprobieren an." in aus
    assert "Die Datenbank steht: „meinprojekt“. Die Zugangsdaten liegen in einstellungen.ini (nicht in git)." in aus
    datei = wurzel / datenbank.DATEI
    assert stat.S_IMODE(datei.stat().st_mode) == 0o600
    werte = _ini(datei)
    assert werte["benutzer"] == "meinprojekt" and len(werte["passwort"]) == 24
    assert werte["dsn"] == f"mysql:unix_socket={server_mit_rechten};dbname=meinprojekt;charset=utf8mb4"
    assert (wurzel / ".gitignore").read_text(encoding="utf-8") == (
        "/notizen/\n# Die Zugangsdaten der Datenbank (Kit-BL-582): nie in git\n/einstellungen.ini\n")
    # der Benutzer darf in seiner Datenbank alles, sonst nichts
    r = _client(server_mit_rechten, "meinprojekt", werte["passwort"],
                "USE meinprojekt; CREATE TABLE t (n INT); INSERT INTO t VALUES (7); SELECT n FROM t; "
                "SELECT @@character_set_database;")
    assert r.returncode == 0 and r.stdout.split() == ["7", "utf8mb4"], r.stderr
    r = _client(server_mit_rechten, "meinprojekt", werte["passwort"], "CREATE DATABASE andere")
    assert r.returncode != 0 and "denied" in r.stderr.lower()
    r = _client(server_mit_rechten, "meinprojekt", "falsch", "SELECT 1")
    assert r.returncode != 0
    # ein zweiter Lauf ändert nichts
    vorher = datei.read_bytes()
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_OK
    assert "Die Datenbank steht schon: einstellungen.ini passt" in capsys.readouterr().out
    assert datei.read_bytes() == vorher and (wurzel / ".gitignore").read_text(encoding="utf-8").count(
        "/einstellungen.ini") == 1
    # passt die Datei nicht mehr, Exit 5 mit dem Weg hinaus; gelöscht legt der Befehl alles neu an
    datei.write_text(datei.read_text(encoding="utf-8").replace(werte["passwort"], "falsch"), encoding="utf-8")
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_VERBINDUNG
    assert "Lösch die Datei, dann legt dieser Befehl alles neu an." in capsys.readouterr().err
    datei.unlink()
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_OK
    neu = _ini(datei)["passwort"]
    assert neu != werte["passwort"]
    assert _client(server_mit_rechten, "meinprojekt", neu, "SELECT n FROM meinprojekt.t").stdout.split() == ["7"]


@MARIADB
def test_als_befehl_im_terminal(tmp_path, server_mit_rechten):
    """Der Weg des Menschen: python3 team/werkbank/werkbank.py datenbank im Ordner des Projekts."""
    wurzel = _projekt(tmp_path / "2026 Kasse", gitignore=None)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    env.update(WERKBANK_SUDO="", WERKBANK_MARIADB_SOCKET=str(server_mit_rechten))
    r = subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), "datenbank"], cwd=wurzel, env=env,
                       capture_output=True, text=True, timeout=120, check=False)
    assert r.returncode == 0, r.stderr
    assert "„p_2026_kasse“" in r.stdout and _ini(wurzel / datenbank.DATEI)["benutzer"] == "p_2026_kasse"
    assert (wurzel / ".gitignore").read_text(encoding="utf-8").endswith("/einstellungen.ini\n")


@MARIADB
def test_sudo_lehnt_ab(tmp_path, umgebung, capsys):
    attrappe = tmp_path / "mysqld.sock"
    attrappe.write_text("", encoding="utf-8")
    umgebung.setenv("WERKBANK_SUDO", "false")  # wie sudo ohne Terminal oder mit falschem Passwort
    umgebung.setenv("WERKBANK_MARIADB_SOCKET", str(attrappe))
    wurzel = _projekt(tmp_path / "meinprojekt")
    umgebung.chdir(wurzel)
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_ANLEGEN
    ausgabe = capsys.readouterr()
    assert "false fragt dich gleich nach deinem Passwort." in ausgabe.out
    assert "Die Datenbank ließ sich nicht anlegen" in ausgabe.err
    assert f"Fahr den Befehl in deinem eigenen Terminal, dort fragt sudo nach deinem Passwort: {datenbank.BEFEHL}" \
        in ausgabe.err
    assert not (wurzel / datenbank.DATEI).exists()


# --- (4) der Installer -------------------------------------------------------------------------------------------------

def _installiere(ziel, *argumente, umgebung=None):
    ohne = {k: v for k, v in os.environ.items()
            if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    ohne.update(umgebung or {})
    return subprocess.run(["bash", str(KIT / "bash" / "install.sh"), str(ziel), *argumente], env=ohne,
                          stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600, check=False)


def test_der_installer_nennt_den_befehl(git_repo):
    """Ohne Terminal fährt der Installer den Befehl nie (kein sudo aus einem Skript); er nennt ihn, frisch wie im
    Update, und schweigt, sobald einstellungen.ini liegt."""
    if not (KIT / "bash" / "install.sh").is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    r = _installiere(git_repo, "--lokal", "--nicht-interaktiv", "--ohne-selbsttest",
                     umgebung={"TEAM_INIT_SPRACHE": "php", "TEAM_INIT_ZWECK": "Ein Kassenbuch im Browser."})
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert (git_repo / "team" / "werkbank" / "datenbank.py").read_bytes() == (WERKBANK / "datenbank.py").read_bytes()
    hinweis = "Die Datenbank zum Ausprobieren fehlt noch (einstellungen.ini). Einmal in deinem Terminal:"
    befehl = f'cd "{git_repo}" && python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"'
    assert hinweis in r.stdout and befehl in r.stdout
    assert r.stdout.index(hinweis) < r.stdout.index("Weiter mit dem Berater")
    assert not (git_repo / datenbank.DATEI).exists()
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "installiert")
    r = _installiere(git_repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert hinweis in r.stdout and befehl in r.stdout
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "aktualisiert", "--allow-empty")
    (git_repo / datenbank.DATEI).write_text('dsn = "x"\n', encoding="utf-8")
    r = _installiere(git_repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0 and hinweis not in r.stdout


def test_der_installer_faehrt_ihn_nur_mit_einem_menschen():
    sh = KIT / "bash" / "install.sh"
    if not sh.is_file():
        pytest.skip("install.sh liegt nur im Kit")
    text = sh.read_text(encoding="utf-8")
    funktion = text[text.index("werkbank_datenbank() {"):text.index("# werkbank.toml gehoert dem Projekt")]
    assert '[ "$INTERAKTIV" -eq 1 ] && [ -t 0 ] && [ -t 1 ]' in funktion
    assert '(cd "$ZIEL" && "$PYTHON" team/werkbank/werkbank.py datenbank)' in funktion
    assert '[ -f "$ZIEL/einstellungen.ini" ] && return 0' in funktion
    assert "„Sollte in Zukunft das kit den user automatisch führen“" in text
    assert text.count("werkbank_datenbank  # Kit-BL-602") == 1, "frisch, nach dem Commit"
    assert "if werkbank_gewollt; then werkbank_datenbank; fi  # Kit-BL-602" in text, "im Update"


def test_die_pwsh_fassung_nennt_den_befehl():
    """Blind geschrieben (plans/windows-nachweis.md, Welle S86): unter Windows nur der Hinweis."""
    ps1 = KIT / "pwsh" / "install.ps1"
    if not ps1.is_file():
        pytest.skip("install.ps1 liegt nur im Kit")
    text = ps1.read_text(encoding="utf-8-sig")
    assert "function Werkbank-Datenbank {" in text
    assert "Werkbank-Datenbank  # Kit-BL-602" in text
    assert "if (Werkbank-Gewollt) { Werkbank-Datenbank }  # Kit-BL-602" in text
    assert "$py team/werkbank/werkbank.py datenbank" in text


# --- (5) Handabnahme, Karte und Howto ----------------------------------------------------------------------------------

def test_die_handabnahme_nennt_den_befehl():
    satz = handabnahme.SEITE_PHP.format(ordner="src")
    assert "python3 team/werkbank/werkbank.py datenbank" in satz and "(Kit-BL-602)" in satz
    assert "in seinem eigenen Terminal" in satz and "Du fährst ihn nie selbst" in satz
    assert "Howto" not in satz


def test_die_karte_nennt_den_befehl():
    karte = wissen.lesen("php", next(k for k in wissen.index("php") if k.datei == "geruest.md"))
    assert "`python3 team/werkbank/werkbank.py datenbank`" in karte and "sudo mariadb" not in karte


def test_das_howto_nennt_den_befehl():
    if not HOWTO.is_file():
        pytest.skip("das Howto liegt nur im Kit")
    howto = HOWTO.read_text(encoding="utf-8")
    abschnitt = howto[howto.index("**Deine Datenbank zum Ausprobieren (einmal je Projekt).**"):
                      howto.index("**Die Seiten ausprobieren.**")]
    assert 'python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"' in abschnitt
    assert "Die Datenbank steht: „meinprojekt“." in abschnitt and "`Exit 5`" in abschnitt
    assert "DEIN-PASSWORT" not in howto and "sudo mariadb -e" not in howto
