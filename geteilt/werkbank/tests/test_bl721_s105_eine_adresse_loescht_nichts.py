"""Welle S105 (Kit-BL-721): Wer eine Adresse nur öffnet, löscht nichts.

DER ANLASS (2026-12-29, Probe des Kits: ein kleines Projekt in PHP vom ersten Satz an)
    In der Sammlung für Rezepte stand der Knopf „Löschen“ in einem Formular mit GET, und die Seite löschte, sobald
    jemand /index.php?loeschen=1 öffnete: beim Neuladen, aus dem Verlauf, über einen geteilten Link. Die Karte sagt seit
    der ersten Fassung, dass ein solches Formular nichts speichern darf; vom Löschen sagte sie nichts. Harry fand es
    nicht, und jeder Test war grün, denn der Test löschte selbst so.

GEPRÜFT
    Mit MariaDB: ein Formular mit GET und ein Verweis löschen, die Probe über die Vorlagen eines Plans meldet beide,
    mit POST ist es gut, und eine Seite, die beim Öffnen etwas mitzählt, ist kein Fund. Nach dem Bau meldet sie es
    nicht: Dann halten die Tests der Stufe an der Adresse fest. Ohne Datenbank: der Fund und wer ihn bekommt.
"""
import absturzprobe
import planer
import pytest
from absturzprobe import Absturz, Fall
from test_bl582_s84a_php_und_mariadb import MARIADB, _projekt

SCHEMA = """<?php
declare(strict_types=1);

function schema_anlegen(PDO $db): void
{
    $db->exec('CREATE TABLE IF NOT EXISTS sache (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(200) NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS besuch (id INT AUTO_INCREMENT PRIMARY KEY)');
}
"""
VERBINDUNG = """<?php
declare(strict_types=1);

require_once __DIR__ . '/schema.php';

function verbindung(): PDO
{
    $db = new PDO(getenv('DB_DSN') ?: '', getenv('DB_BENUTZER') ?: '', getenv('DB_PASSWORT') ?: '',
        [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
    schema_anlegen($db);
    return $db;
}
"""
OBEN = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';

try {
    $db = verbindung();
} catch (PDOException) {
    http_response_code(503);
    exit('Die Datenbank ist nicht erreichbar.');
}
"""
LISTE = OBEN + """OBENDRAUF$name = is_string($_POST['name'] ?? null) ? trim($_POST['name']) : '';
if ($name !== '' && mb_strlen($name) <= 200) {
    $db->prepare('INSERT INTO sache (name) VALUES (?)')->execute([$name]);
    header('Location: /index.php', true, 303);
    exit;
}
?>
<form method="post" action="/index.php"><input name="name"><button type="submit">Dazu</button></form>
<?php foreach ($db->query('SELECT id, name FROM sache') as $sache): ?>
  <p><?= htmlspecialchars($sache['name']) ?></p>
  KNOPF
<?php endforeach; ?>
"""
LOESCHT = """$weg = is_string($_%s['weg'] ?? null) ? (int) $_%s['weg'] : 0;
if ($weg > 0) {
    $db->prepare('DELETE FROM sache WHERE id = ?')->execute([$weg]);
    header('Location: /index.php', true, 303);
    exit;
}
"""
KNOPF = ('<form method="%s" action="%s"><input type="hidden" name="weg" value="<?= (int) $sache[\'id\'] ?>">'
         '<button type="submit">Löschen</button></form>')
VERWEIS = '<a href="/weg.php?weg=<?= (int) $sache[\'id\'] ?>">Löschen</a>'
ZAEHLT = "$db->exec('INSERT INTO besuch () VALUES ()');\n"


def _seiten(knopf, oben="", **weitere):
    return {"src/daten/schema.php": SCHEMA, "src/daten/verbindung.php": VERBINDUNG,
            "src/index.php": LISTE.replace("OBENDRAUF", oben).replace("KNOPF", knopf),
            **{f"src/{name}.php": text for name, text in weitere.items()}}


def _im_plan(monkeypatch, wurzel):
    """Die Probe wie über die Vorlagen eines Plans; hier stehen sie schon im Projekt."""
    monkeypatch.setattr(absturzprobe.selbstpruefung, "_vorlagen_einsetzen", lambda *a: "")
    return absturzprobe.probe(wurzel, stufen=[{"nr": 1}])


@MARIADB
@pytest.mark.parametrize("dateien, pfad, betrifft", [
    (_seiten(KNOPF % ("get", "/index.php"), LOESCHT % ("GET", "GET")), "/index.php?weg=1", ["src/index.php"]),
    (_seiten(VERWEIS, weg=OBEN + LOESCHT % ("GET", "GET") + "?>\n<p>Nichts gewählt.</p>\n"), "/weg.php?weg=1",
     ["src/weg.php", "src/index.php"]),
], ids=["Formular mit GET", "Verweis"])
def test_schon_das_oeffnen_loescht(tmp_path, monkeypatch, dateien, pfad, betrifft):
    _projekt(tmp_path, dateien)
    funde, satz = _im_plan(monkeypatch, tmp_path)
    assert [(a.art, a.schweregrad, a.dateien) for a in funde] == [("adresse", "hoch", betrifft)], satz
    assert satz.endswith(f"kein Absturz; schon das Öffnen dieser Adresse löscht: {pfad}")
    assert absturzprobe.probe(tmp_path)[0] == [], "nach dem Bau halten die Tests der Stufe daran fest"


@MARIADB
@pytest.mark.parametrize("dateien", [
    _seiten(KNOPF % ("post", "/index.php"), LOESCHT % ("POST", "POST")),
    _seiten("", ZAEHLT),
    _seiten('<a href="/index.php?weg=<?= (int) $sache[\'id\'] ?>">Zeigen</a>'),
], ids=["mit POST", "zählt mit", "liest nur"])
def test_hier_loescht_keine_adresse(tmp_path, monkeypatch, dateien):
    _projekt(tmp_path, dateien)
    assert _im_plan(monkeypatch, tmp_path)[0] == []


def _absturz(*dateien):
    return Absturz("adresse", "/weg.php", ("", "", "", 0), [
        Fall("/weg.php?weg=1", None, "weg", "1", False, [("/index.php", {"name": "Test"})])], dateien=list(dateien))


def test_der_fund_sagt_wie_es_richtig_ist():
    f = planer._seiten_fund(_absturz("src/weg.php"))
    assert "/weg.php löscht schon, wenn jemand die Adresse öffnet: /weg.php?weg=1" in f
    assert "So geschieht es: /index.php ausfüllen und abschicken: name = Test. /weg.php?weg=1 öffnen." in f
    assert "Gelöscht wird nur mit POST" in f and '<form method="post" action="/weg.php">, weg als verstecktes' in f


def test_wer_ihn_bekommt():
    """Die Seite mit dem Knopf und die, die löscht; steht keine im Plan, bleibt die Anwendung, wie sie ist."""
    a = _absturz("src/weg.php", "src/index.php")
    assert planer._stellen(a, {"src/index.php": 0, "src/weg.php": 1}, ["", ""]) == [1, 0]
    assert planer._stellen(a, {"src/index.php": 0}, [""]) == [0]
    assert planer._stellen(a, {"src/neu.php": 0}, [""]) == []


def test_der_plan_verspricht_nichts_falsches():
    offen = [absturzprobe.titel(_absturz())]
    satz = planer.app_annahme([], offen, "php")
    assert offen[0] in satz and "Dass eine Adresse löscht, meldet es später nicht noch einmal" in satz
    assert "meldet es später nicht" not in planer.app_annahme([], ["/neu.php stürzt ab"], "php")
    assert "Das findet es nach dem Bau wieder" in planer.app_annahme([], ["/neu.php stürzt ab"], "php")
