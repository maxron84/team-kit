"""Skizze H, Welle S91 (Kit-BL-641): Bevor eine Kaskade gebaut wird, sichert das Kit die Daten des Menschen.

DER ANLASS
    Der Mensch probiert ein Projekt in PHP nach jeder Kaskade in seiner eigenen Datenbank aus und trägt dabei echte
    Einträge ein. Seit S90 (Kit-BL-626) ändern spätere Kaskaden auch die Tabellen, in denen schon etwas steht. Ging das
    schief, war es weg: Eine Sicherung gab es nicht, und git kennt die Datenbank nicht.

WAS HIER GEPRUEFT WIRD
    (1) Gegen einen Server zum Wegwerfen: Vor der ersten Stufe entsteht die Sicherung (nur für den Besitzer lesbar, ohne
        Passwort), vor einer späteren bleibt sie; `datenbank zurueck` stellt genau diesen Stand her, auch wenn eine
        Spalte und eine Tabelle dazukamen; was bis dahin darin stand, ist gesichert und kommt ebenso zurück.
    (2) Ohne einstellungen.ini, ohne Tabelle oder in einem Plan, der keine Kaskade ist, geschieht nichts. Fehlt das
        Programm oder läuft der Server nicht, sagt ein Satz es; der Bau läuft weiter.
    (3) Es bleiben die neuesten. Das Passwort steht in keiner Befehlszeile, und root braucht es nicht.
    (4) bau ruft es vor dem Ablauf, nur in PHP und nicht mit --trocken; die Handabnahme sagt dem Berater, was er tut.
    (5) Hilfe, Briefing und Howto nennen es.
"""
import os
import re
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_bl487_s43_handabnahme import _kaskade
from test_bl602_s86_datenbank import (  # noqa: F401
    MARIADB,
    _client,
    _ini,
    _projekt,
    _tippt_als_root,
    server_mit_rechten,
)

import bau
import datenbank
import handabnahme
import werkbank

KIT = Path(datenbank.__file__).resolve().parents[2]
PLAN = "plans/team-kaskade-{}-eintraege.md"
ANFANG = ("CREATE TABLE arten (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(50) NOT NULL);"
          "CREATE TABLE eintraege (id INT AUTO_INCREMENT PRIMARY KEY, art_id INT NOT NULL, text VARCHAR(200), "
          "betrag DECIMAL(10,2), FOREIGN KEY (art_id) REFERENCES arten (id));"
          "INSERT INTO arten (name) VALUES ('Größeres'), ('d''Accord');"
          "INSERT INTO eintraege (art_id, text, betrag) VALUES (1, 'Käse & „Brot“ 🧀', 12.34), (2, NULL, -5.00);")
SPAETER = ("CREATE TABLE marken (id INT PRIMARY KEY, eintrag_id INT, "
           "FOREIGN KEY (eintrag_id) REFERENCES eintraege (id));"
           "ALTER TABLE eintraege ADD COLUMN notiz VARCHAR(20) NOT NULL DEFAULT 'neu';"
           "INSERT INTO marken VALUES (1, 1); DELETE FROM eintraege WHERE id = 2;"
           "UPDATE eintraege SET betrag = 0;")
ALLES = ("SELECT * FROM meinprojekt.eintraege ORDER BY id; SELECT * FROM meinprojekt.arten ORDER BY id;"
         "SHOW TABLES FROM meinprojekt;")


@pytest.fixture
def projekt(tmp_path, monkeypatch, server_mit_rechten):  # noqa: F811
    """Ein Projekt in PHP, dessen Datenbank steht, mit Einträgen des Menschen."""
    wurzel = _projekt(tmp_path / "meinprojekt")
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    monkeypatch.setattr(datenbank, "darf_sudo", lambda: False)
    monkeypatch.setenv("WERKBANK_MARIADB_SOCKET", str(server_mit_rechten))
    monkeypatch.chdir(wurzel)
    _client(server_mit_rechten, "root", "", "DROP DATABASE IF EXISTS meinprojekt")
    assert datenbank.fuehren(wurzel, ausgabe=lambda _: None) == datenbank.EXIT_AN_DICH
    _tippt_als_root(server_mit_rechten, wurzel)
    kennwort = _ini(wurzel / datenbank.DATEI)["passwort"]

    def sql(text):
        lauf = _client(server_mit_rechten, "meinprojekt", kennwort, "SET NAMES utf8mb4; USE meinprojekt; " + text)
        assert lauf.returncode == 0, lauf.stderr
        return lauf.stdout

    return SimpleNamespace(wurzel=wurzel, sql=sql, kennwort=kennwort, ordner=wurzel / "notizen" / "datenbank")


# --- (1) sichern und zurückholen --------------------------------------------------------------------------------------

@MARIADB
def test_vor_der_kaskade_gesichert_und_genau_zurueckgeholt(projekt, capsys):
    wurzel, sql = projekt.wurzel, projekt.sql
    assert datenbank.vor_kaskade(wurzel, PLAN.format(1), 1) == "" and not projekt.ordner.exists(), "noch keine Tabelle"
    sql(ANFANG)
    vorher = sql(ALLES)
    assert "Käse & „Brot“ 🧀" in vorher and "-5.00" in vorher
    satz = datenbank.vor_kaskade(wurzel, PLAN.format(2), 1)
    assert satz == ("Deine Daten sind gesichert: vor-kaskade-2.sql (zurück: python3 team/werkbank/werkbank.py "
                    "datenbank zurueck)")
    datei = projekt.ordner / "vor-kaskade-2.sql"
    assert [p.name for p in projekt.ordner.iterdir()] == [datei.name]
    assert stat.S_IMODE(datei.stat().st_mode) == 0o600 and projekt.kennwort.encode() not in datei.read_bytes()
    # die Kaskade ändert die Tabellen; vor einer späteren Stufe bleibt die Sicherung, wie sie ist
    sql(SPAETER)
    nachher, stand = sql(ALLES), datei.read_bytes()
    assert nachher != vorher and "marken" in nachher
    assert datenbank.vor_kaskade(wurzel, PLAN.format(2), 2) == "" and datei.read_bytes() == stand
    # der Mensch will zurück: genau der alte Stand, ohne die neue Spalte und ohne die neue Tabelle
    assert werkbank.main(["datenbank", "zurueck"]) == datenbank.EXIT_OK, capsys.readouterr().err
    aus = capsys.readouterr().out
    assert re.match(r"Zurückgespielt: vor-kaskade-2, der Stand vom \d\d\.\d\d\.\d{4} \d\d:\d\d\. Was bis eben darin "
                    r"stand, liegt daneben: python3 team/werkbank/werkbank\.py datenbank zurueck "
                    r"vor-dem-zurueckspielen-", aus)
    assert sql(ALLES) == vorher
    # ein zweites Mal ohne Namen: wieder die Sicherung vor der Kaskade, nicht die eben entstandene
    assert werkbank.main(["datenbank", "zurueck"]) == datenbank.EXIT_OK
    assert "Zurückgespielt: vor-kaskade-2," in capsys.readouterr().out and sql(ALLES) == vorher
    # und mit ihrem Namen kommt der neuere Stand wieder
    name = aus.split(" zurueck ")[1].strip()
    assert werkbank.main(["datenbank", "zurueck", name]) == datenbank.EXIT_OK, capsys.readouterr().err
    assert sql(ALLES) == nachher


@MARIADB
def test_die_erste_stufe_sichert_neu_eine_spaetere_nur_wenn_nichts_da_ist(projekt):
    projekt.sql(ANFANG)
    assert "vor-kaskade-3.sql" in datenbank.vor_kaskade(projekt.wurzel, PLAN.format(3), 2), "noch keine da"
    erste = (projekt.ordner / "vor-kaskade-3.sql").read_bytes()
    projekt.sql("INSERT INTO arten (name) VALUES ('Neues')")
    assert datenbank.vor_kaskade(projekt.wurzel, PLAN.format(3), 1)
    assert (projekt.ordner / "vor-kaskade-3.sql").read_bytes() != erste


@MARIADB
def test_von_hand_sichern(projekt, capsys):
    assert werkbank.main(["datenbank", "sichern"]) == datenbank.EXIT_FEHLT
    assert "Es gibt nichts zu sichern: Die Datenbank fehlt oder ist leer." in capsys.readouterr().err
    projekt.sql(ANFANG)
    assert werkbank.main(["datenbank", "sichern"]) == datenbank.EXIT_OK
    assert re.match(r"Deine Daten sind gesichert: von-hand-\d{8}-\d{6}\.sql \(zurück: ", capsys.readouterr().out)


# --- (2) nichts zu tun, und nie ein Grund zu scheitern ----------------------------------------------------------------

def _ini_von(wurzel, sock="/gibt/es/nicht.sock"):
    text = datenbank.ini_text("meinprojekt", "A" * 24, sock)
    (wurzel / datenbank.DATEI).write_text(text, encoding="utf-8")


def test_ohne_ini_und_ohne_kaskade_geschieht_nichts(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    monkeypatch.setattr(datenbank, "_fahren", lambda *a, **k: pytest.fail("nichts zu sichern"))
    wurzel = _projekt(tmp_path / "meinprojekt")
    assert datenbank.vor_kaskade(wurzel, PLAN.format(1), 1) == ""
    _ini_von(wurzel)
    assert datenbank.vor_kaskade(wurzel, "plans/andere.md", 1) == ""
    assert not (wurzel / "notizen").exists()


def test_scheitert_die_sicherung_sagt_es_ein_satz(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    wurzel = _projekt(tmp_path / "meinprojekt")
    _ini_von(wurzel)
    monkeypatch.setattr(datenbank.shutil, "which", lambda *a, **k: None)
    assert datenbank.vor_kaskade(wurzel, PLAN.format(2), 1) == (
        "Deine Daten sind nicht gesichert: mariadb-dump fehlt (Kit-BL-641)")
    # und zurückgespielt wird dann auch nichts: Was jetzt darin steht, wäre sonst weg
    ordner = wurzel / "notizen" / "datenbank"
    ordner.mkdir(parents=True)
    (ordner / "vor-kaskade-2.sql").write_text("CREATE TABLE t (n INT);", encoding="utf-8")
    monkeypatch.chdir(wurzel)
    assert werkbank.main(["datenbank", "zurueck"]) == datenbank.EXIT_FEHLT
    assert "Darum ist nichts zurückgespielt." in capsys.readouterr().err


@MARIADB
def test_laeuft_der_server_nicht_sagt_es_ein_satz(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    wurzel = _projekt(tmp_path / "meinprojekt")
    _ini_von(wurzel)
    satz = datenbank.vor_kaskade(wurzel, PLAN.format(2), 1)
    assert satz.startswith("Deine Daten sind nicht gesichert: ") and "/gibt/es/nicht.sock" in satz and "\n" not in satz
    assert not (wurzel / "notizen" / "datenbank").exists()


def test_zurueck_ohne_sicherung_und_mit_falschem_namen(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    wurzel = _projekt(tmp_path / "meinprojekt")
    monkeypatch.chdir(wurzel)
    _ini_von(wurzel)
    assert werkbank.main(["datenbank", "zurueck"]) == datenbank.EXIT_FEHLT
    assert "Es gibt keine Sicherung." in capsys.readouterr().err
    ordner = wurzel / "notizen" / "datenbank"
    ordner.mkdir(parents=True)
    (ordner / "vor-kaskade-2.sql").write_text("CREATE TABLE t (n INT);", encoding="utf-8")
    monkeypatch.setattr(datenbank, "_fahren", lambda *a, **k: pytest.fail("nichts zurückgespielt"))
    assert werkbank.main(["datenbank", "zurueck", "vor-kaskade-9"]) == datenbank.EXIT_AUFRUF
    assert "Die Sicherung vor-kaskade-9 gibt es nicht. Es gibt: vor-kaskade-2." in capsys.readouterr().err
    assert werkbank.main(["datenbank", "zurueck", "a", "b"]) == datenbank.EXIT_AUFRUF
    assert datenbank.AUFRUF in capsys.readouterr().err


# --- (3) die neuesten, ohne Passwort in der Befehlszeile, ohne root ---------------------------------------------------

def test_es_bleiben_die_neuesten(tmp_path, monkeypatch):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    wurzel = _projekt(tmp_path / "meinprojekt")
    _ini_von(wurzel)
    monkeypatch.setattr(datenbank, "_fahren", lambda *a, **k: b"CREATE TABLE t (n INT);")
    for n in range(1, 10):
        pfad, _ = datenbank.sichern(wurzel, f"vor-kaskade-{n}")
        os.utime(pfad, (n, n))
    assert datenbank.SICHERUNGEN == 6
    assert [p.stem for p in datenbank.sicherungen(wurzel)] == [f"vor-kaskade-{n}" for n in range(9, 3, -1)]


@MARIADB
def test_das_passwort_steht_in_keiner_befehlszeile(projekt, monkeypatch):
    projekt.sql(ANFANG)
    gerufen, echt = [], datenbank.subprocess.run

    def merken(befehl, *args, **kwargs):
        gerufen.append(list(befehl))
        return echt(befehl, *args, **kwargs)

    monkeypatch.setattr(datenbank.subprocess, "run", merken)
    assert datenbank.vor_kaskade(projekt.wurzel, PLAN.format(2), 1)
    assert datenbank.zurueck(projekt.wurzel, ausgabe=lambda _: None) == datenbank.EXIT_OK
    assert {Path(b[0]).name for b in gerufen} <= {"mariadb-dump", "mysqldump", "mariadb", "mysql"} and len(gerufen) == 4
    for befehl in gerufen:
        assert projekt.kennwort not in " ".join(befehl)
        zugang = Path(befehl[1].removeprefix("--defaults-file="))
        assert zugang.name == "zugang.cnf" and not zugang.exists(), "die Datei mit dem Passwort ist wieder weg"


# --- (4) wer es ruft --------------------------------------------------------------------------------------------------

class _Leer:
    """Steht für den Auftrag und den Lauf: Was bau darin sucht, ist leer."""
    def __getattr__(self, name):
        return 0


@pytest.mark.parametrize("stack, trocken, erwartet", [("php", False, ["sichern", "ablauf"]), ("php", True, ["ablauf"]),
                                                      ("python", False, ["ablauf"]), ("js", False, ["ablauf"])])
def test_der_bau_sichert_vor_dem_ablauf(git_repo, monkeypatch, capsys, stack, trocken, erwartet):
    folge = []
    monkeypatch.setattr(bau.wege, "stack", lambda _: stack)
    for teil in (bau.jsteile, bau.phpteile):
        monkeypatch.setattr(teil, "vorbereitung", lambda *a: None)
    monkeypatch.setattr(bau.bauauftrag, "lies", lambda *a: _Leer())
    monkeypatch.setattr(bau, "_Lauf", lambda *a: _Leer())

    def ablauf(*_):
        folge.append("ablauf")
        raise SystemExit  # so weit; der Rest hat eigene Tests

    monkeypatch.setattr(bau, "_ablauf", ablauf)

    def sichern(wurzel, plan, stufe):
        folge.append("sichern")
        assert (Path(wurzel), plan, stufe) == (git_repo, PLAN.format(4), 1)
        return "Deine Daten sind gesichert: x"

    monkeypatch.setattr(bau.datenbank, "vor_kaskade", sichern)
    with pytest.raises(SystemExit):
        bau.baue_stufe(PLAN.format(4), 1, trocken=trocken, wurzel=git_repo)
    assert folge == erwartet
    assert ("> Deine Daten sind gesichert: x\n" in capsys.readouterr().out) == ("sichern" in erwartet)


def test_die_handabnahme_sagt_dem_berater_was_er_tut(git_repo, monkeypatch, capsys):
    monkeypatch.delenv("WERKBANK_NOTIZEN", raising=False)
    _kaskade(git_repo, 1)
    assert handabnahme.main([], git_repo) == 0
    assert "Kit-BL-641" not in capsys.readouterr().out
    ordner = git_repo / "notizen" / "datenbank"
    ordner.mkdir(parents=True)
    for name in ("vor-kaskade-1.sql", "von-hand-20261227-100000.sql"):
        (ordner / name).write_text("CREATE TABLE t (n INT);", encoding="utf-8")
    assert handabnahme.main([], git_repo) == 0
    assert ("Seine Daten von vor der Kaskade sind gesichert (vor-kaskade-1.sql). Fehlt ihm etwas, was vorher da war, "
            "oder steht etwas Falsches darin, schlägst du ihm vor, sie zurückzuholen; erst auf sein ja fährst du "
            "python3 "
            "team/werkbank/werkbank.py datenbank zurueck vor-kaskade-1. Was bis dahin darin steht, sichert der Befehl "
            "vorher (Kit-BL-641).") in capsys.readouterr().out


# --- (5) Hilfe, Briefing, Howto ---------------------------------------------------------------------------------------

def test_hilfe_briefing_und_howto_nennen_es():
    assert "  datenbank zurueck [<name>] " in werkbank.HILFE_ENDE and "  datenbank sichern " in werkbank.HILFE_ENDE
    briefing, howto = KIT / "bootstrap" / "consultant.md", KIT / "doku" / "howto-lokal-mit-cline.md"
    if not briefing.is_file():
        pytest.skip("Briefing und Howto liegen hier nicht (Installation des Projekts)")
    assert ("Eine Ausnahme: Vor jeder Kaskade sichert das Kit seine Daten. Fehlen ihm danach welche, schlägst du ihm "
            "vor, sie zurückzuholen, und erst auf sein ja fährst du `{{PYTHON}} team/werkbank/werkbank.py datenbank "
            "zurueck` (Kit-BL-641).") in " ".join(briefing.read_text(encoding="utf-8").split())
    text = howto.read_text(encoding="utf-8")
    assert 'python3 team/werkbank/werkbank.py datenbank zurueck; echo "Exit $?"' in text
    assert "notizen/datenbank" in text
