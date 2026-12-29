"""Welle S107 (Kit-BL-734): Harry und Marv wissen, dass die Datenbank MariaDB ist.

DER ANLASS (2026-12-29, Probe des Kits: die zweite Kaskade in einem kleinen Projekt in PHP)
    Eine Stufe rüstete einer Tabelle, die der Mensch schon hat, eine Spalte nach, so wie die Karte es zeigt. Harry hielt
    das für einen kritischen Fehler, weil MySQL den Befehl nicht kennt. Drei Versuche lang schrieb das Modell einen Test
    dazu, der nie rot wurde; von seinen knapp sieben Minuten gingen fünf darauf.

GEPRÜFT
    Harry, Marv und die Gegenprobe erfahren es, sobald eine Datei mit der Datenbank arbeitet, sonst nicht. Auf dem Server,
    den die Tests benutzen, gibt es die drei Befehle, und die Zeilen bleiben.
"""
import pytest
import sweep
from test_bl582_s84a_php_und_mariadb import MARIADB, PHP, _projekt, _pytest

MIT = "<?php\ndeclare(strict_types=1);\n\nfunction schema_anlegen(PDO $db): void\n{\n    $db->exec('SELECT 1');\n}\n"
OHNE = "<?php\ndeclare(strict_types=1);\n\nfunction zwei(): int\n{\n    return 2;\n}\n"


@pytest.mark.parametrize("rolle", ["harry", "marv"])
def test_die_rollen_wissen_welche_datenbank_es_ist(rolle):
    mit = sweep.anfrage(rolle, "schema.schema_anlegen: rüstet nach.", [], [], "", {"src/daten/schema.php": MIT})
    assert sweep.DATENBANK in mit and mit.index("=== DIE DATENBANK ===") < mit.index("=== DATEIEN ===")
    assert "=== DIE DATENBANK ===" not in sweep.anfrage(rolle, "zahl.zwei: zählt.", [], [], "", {"src/logik/zahl.php": OHNE})
    assert "=== DIE DATENBANK ===" not in sweep.anfrage(rolle, "a.b: PDO", [], [], "", {"src/a.py": "PDO = 1\n"})


@PHP
@pytest.mark.parametrize("datei, inhalt, ruf, sagt", [
    ("src/daten/schema.php", MIT, "schema_anlegen(verbindung());", True), ("src/logik/zahl.php", OHNE, "echo zwei();", False)],
    ids=["mit Datenbank", "ohne"])
def test_die_gegenprobe_weiss_es_auch(tmp_path, datei, inhalt, ruf, sagt):
    seite = f"<?php\ndeclare(strict_types=1);\n\nrequire_once __DIR__ . '/{datei[4:]}';\n{ruf}\n"
    _projekt(tmp_path, {datei: inhalt, "src/index.php": seite})
    text = sweep.anfrage_gegenprobe(tmp_path, "plans/team-kaskade-1-x.md", "### Ein Fund", {datei: inhalt})
    assert "=== DER FUND ===" in text and (sweep.DATENBANK in text) is sagt
    assert not sagt or text.index("=== DIE DATENBANK ===") < text.index("=== DER FUND ===")


@MARIADB
def test_die_befehle_gibt_es_dort_und_die_zeilen_bleiben(tmp_path):
    _projekt(tmp_path, {"src/daten/schema.php": MIT, "tests/test_befehle.py": """from phpbruecke import abfrage, datenbank


def test_befehle():
    with datenbank() as db:
        abfrage(db, "CREATE TABLE sache (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(20) NOT NULL)")
        abfrage(db, "INSERT INTO sache (name) VALUES ('alt')")
        for _ in range(2):  # bei jedem Aufruf wieder
            abfrage(db, "ALTER TABLE sache ADD COLUMN IF NOT EXISTS ort VARCHAR(50) NOT NULL DEFAULT ''")
        abfrage(db, "ALTER TABLE sache MODIFY COLUMN name VARCHAR(200) NOT NULL")
        for _ in range(2):
            abfrage(db, "ALTER TABLE sache CHANGE COLUMN IF EXISTS ort laden VARCHAR(100) NOT NULL DEFAULT ''")
        assert abfrage(db, "SELECT * FROM sache") == [{"id": 1, "name": "alt", "laden": ""}]
"""})
    lauf = _pytest(tmp_path)
    assert lauf.returncode == 0 and "1 passed" in lauf.stdout, lauf.stdout[-1500:]
