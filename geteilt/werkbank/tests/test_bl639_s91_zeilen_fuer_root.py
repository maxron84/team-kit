"""Skizze H, Welle S91 (Kit-BL-639): Die Zeilen, die der Mensch selbst als root tippt, gehen auch wirklich; und MariaDB
lässt sich von Hand installieren, einrichten, abschalten und löschen.

DER ANLASS
    Der Owner am 2026-12-27, wörtlich: „du sollst ins Howto schreiben wie das folgende geht, und zwar die MariaDb engine
    installieren einrichten deaktivieren löschen, su Tätigkeit, wird per Hand erledigt“. Beim Schreiben fiel auf, dass
    die Zeile, die das Kit ohne sudo für apt zeigte (su -c "apt install …"), unter Debian abbricht: su ohne Strich lässt
    root den Suchpfad des Menschen, darin fehlt /usr/sbin, und dpkg findet seine Programme nicht („2 expected programs
    not found in PATH“). Der Installer nannte nur sudo, das es nicht auf jeder Maschine gibt. Und war MariaDB nur
    abgeschaltet, riet der Befehl datenbank zum Installieren.

WAS HIER GEPRUEFT WIRD
    (1) als_root: apt mit su -, alles andere mit su -c, mit sudo beides gleich.
    (2) datenbank unterscheidet: abgeschaltet (Zeile zum Anschalten) und nicht da (Zeile zum Installieren).
    (3) Der Installer: apt_zeile je nach Gruppe des Menschen; keine Zeile nennt sudo fest.
    (4) Nirgends im Kit steht noch su -c "apt …".
    (5) Das Howto: jede Zeile für MariaDB; die zum Löschen einer Datenbank nimmt an einem Server zum Wegwerfen
        Datenbank und Benutzer weg, und nur diese. Vor apt autoremove warnt es.
"""
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import berater_terminal
import datenbank
import werkbank
from test_bl602_s86_datenbank import HOWTO, KIT, MARIADB, _client, _projekt, ohne_sudo, server_mit_rechten  # noqa: F401

INSTALLER = KIT / "bash" / "install.sh"


# --- (1) su mit und ohne Strich ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("befehl, su, sudo", [
    ("apt install -y mariadb-server", 'su - -c "apt install -y mariadb-server"', "sudo apt install -y mariadb-server"),
    ("systemctl enable --now mariadb", 'su -c "systemctl enable --now mariadb"', "sudo systemctl enable --now mariadb"),
    ("mariadb < einstellungen.sql", 'su -c "mariadb < einstellungen.sql"', "sudo mariadb < einstellungen.sql")])
def test_wie_root_es_faehrt(monkeypatch, befehl, su, sudo):
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: False)
    assert datenbank.als_root(befehl) == su
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: True)
    assert datenbank.als_root(befehl) == sudo


def test_der_hinweis_auf_tmux(monkeypatch):
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: False)
    assert 'tmux installieren: su - -c "apt install tmux"; dann startet' in berater_terminal.hinweis("fehlt")
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: True)
    assert "tmux installieren: sudo apt install tmux; dann startet" in berater_terminal.hinweis("fehlt")


# --- (2) abgeschaltet oder nicht da -----------------------------------------------------------------------------------

def test_ein_abgeschalteter_server(tmp_path, ohne_sudo, capsys):  # noqa: F811
    ohne_sudo.chdir(_projekt(tmp_path / "meinprojekt"))
    ohne_sudo.setattr(datenbank, "socket_pfad", lambda: None)
    ohne_sudo.setattr(datenbank, "server_installiert", lambda: True)
    assert werkbank.main(["datenbank"]) == datenbank.EXIT_FEHLT
    fehler = capsys.readouterr().err
    assert ("MariaDB ist installiert, ihr Server läuft aber nicht. Anschalten darf ihn nur root, das machst du selbst "
            '(su fragt nach dem Passwort von root): su -c "systemctl enable --now mariadb"; echo "Exit $?"') in fehler
    assert "apt" not in fehler and not (tmp_path / "meinprojekt" / datenbank.DATEI).exists()


def test_ob_der_server_da_ist(tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))
    gesucht = []
    monkeypatch.setattr(datenbank.shutil, "which", lambda name, path=None: gesucht.append((name, path)))
    assert datenbank.server_installiert() is False
    assert gesucht == [("mariadbd", f"{tmp_path}{os.pathsep}/usr/sbin:/usr/local/sbin")], "in /usr/sbin sucht er sonst nicht"
    monkeypatch.undo()
    monkeypatch.setenv("PATH", str(tmp_path))
    programm = tmp_path / ("mariadbd.exe" if os.name == "nt" else "mariadbd")
    programm.write_text("#!/bin/sh\n", encoding="utf-8")
    programm.chmod(0o755)
    assert datenbank.server_installiert() is True


def test_die_hilfe_nennt_beides():
    block = werkbank.HILFE_ENDE.split("\n  datenbank ")[1].split("\n\n")[0]
    assert "oder MariaDB ist abgeschaltet" in block and "Zeile zum Installieren oder Anschalten" in block


# --- (3) der Installer ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("gruppen, zeile", [
    ("mia sudo users", "sudo apt install php-cli php-mysql"), ("mia wheel", "sudo apt install php-cli php-mysql"),
    ("mia users plugdev", 'su - -c "apt install php-cli php-mysql"'),
    ("mia pseudo sudoers", 'su - -c "apt install php-cli php-mysql"')])
def test_die_zeile_des_installers(tmp_path, gruppen, zeile):
    if not INSTALLER.is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    funktion = re.search(r"^apt_zeile\(\) \{\n.*?^\}\n", INSTALLER.read_text(encoding="utf-8"), re.M | re.S)[0]
    skript = f'set -euo pipefail\nid() {{ echo "{gruppen}"; }}\n{funktion}apt_zeile php-cli php-mysql\n'
    lauf = subprocess.run(["bash", "-c", skript], capture_output=True, text=True, check=False)
    assert (lauf.returncode, lauf.stdout, lauf.stderr) == (0, zeile, "")


def test_keine_zeile_nennt_sudo_fest():
    if not INSTALLER.is_file():
        pytest.skip("install.sh liegt nur im Kit")
    text = INSTALLER.read_text(encoding="utf-8")
    assert text.count("sudo apt") == 1, "nur in apt_zeile"
    assert len(re.findall(r"Unter Debian: \$\(apt_zeile ", text)) == 4


# --- (4) nirgends mehr die Zeile, die abbricht ------------------------------------------------------------------------

def test_nirgends_su_ohne_strich_vor_apt():
    werkbank_ordner = Path(datenbank.__file__).resolve().parent
    dateien = [*werkbank_ordner.glob("*.py"), *werkbank_ordner.glob("php/*"), *werkbank_ordner.glob("wissen/**/*.md")]
    if HOWTO.is_file():
        dateien += [HOWTO, INSTALLER, *(KIT / "bootstrap").glob("*.md")]
    for datei in filter(Path.is_file, dateien):
        assert 'su -c "apt' not in datei.read_text(encoding="utf-8", errors="replace"), datei


# --- (5) das Howto ----------------------------------------------------------------------------------------------------

def _abschnitt():
    if not HOWTO.is_file():
        pytest.skip("das Howto liegt nur im Kit")
    howto = HOWTO.read_text(encoding="utf-8")
    return howto.split("### MariaDB: installieren, einrichten, abschalten, löschen\n", 1)[1].split("\n### ", 1)[0]


@pytest.mark.parametrize("zeile", [
    'su - -c "apt install -y mariadb-server"; echo "Exit $?"', "systemctl is-active mariadb",
    'python3 team/werkbank/werkbank.py datenbank; echo "Exit $?"',
    f'su -c "{datenbank.ANSCHALTEN}"; echo "Exit $?"', 'su -c "systemctl disable --now mariadb"; echo "Exit $?"',
    '''su -c "mariadb -e 'SHOW DATABASES'"; echo "Exit $?"''',
    'su - -c "apt purge mariadb-server mariadb-client mariadb-common"; echo "Exit $?"'])
def test_das_howto_zeigt_die_zeile(zeile):
    assert f"\n```bash\n{zeile}\n```\n" in _abschnitt()


def test_das_howto_erklaert_es():
    text = " ".join(_abschnitt().split())
    for satz in ("Alles in diesem Abschnitt darf nur root. Darum machst du es von Hand",
                 "deine Daten bleiben", "die Tests starten ihren eigenen kleinen Server",
                 "„Alle MariaDB-Datenbanken entfernen?“", "**Ja**: Alle Datenbanken sind weg, für immer.",
                 "**Nein**: Das Programm geht, die Daten bleiben unter `/var/lib/mysql`.",
                 "`apt autoremove` räumt nicht nur hinter MariaDB auf"):
        assert satz in text, satz
    assert "--autoremove" not in text


@MARIADB
def test_die_zeile_zum_loeschen_geht(tmp_path, server_mit_rechten):  # noqa: F811
    """Die Zeile aus dem Howto, wie der Mensch sie tippt, nur ohne su: Was root in mariadb ausführt, trifft den Server
    zum Wegwerfen, nie den der Maschine."""
    zeile = next(z for z in _abschnitt().split("\n") if z.startswith('su -c "mariadb -e \'DROP DATABASE'))
    innen = re.fullmatch(r'su -c "([^"$`]+)"; echo "Exit \$\?"', zeile)[1]
    for name in ("meinprojekt", "anderes"):
        lauf = _client(server_mit_rechten, "root", "", datenbank.sql_text(name, name, "geheim12").split("\n", 1)[1])
        assert lauf.returncode == 0, lauf.stderr
    client = tmp_path / "mariadb"
    client.write_text(f'#!/bin/sh\nexec "{shutil.which("mariadb")}" --no-defaults --socket="{server_mit_rechten}" '
                      '--user=root -N "$@"\n', encoding="utf-8")
    client.chmod(0o755)
    for _ in range(2):  # zweimal: Ist schon alles weg, bleibt es bei Exit 0
        lauf = subprocess.run(["sh", "-c", innen], env={"PATH": f"{tmp_path}:/usr/bin:/bin"}, capture_output=True,
                              text=True, check=False)
        assert (lauf.returncode, lauf.stderr) == (0, "")
    namen = _client(server_mit_rechten, "root", "", "SHOW DATABASES; SELECT User FROM mysql.user").stdout.split("\n")
    assert "meinprojekt" not in namen and namen.count("anderes") == 2
