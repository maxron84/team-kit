"""Welle S90 (Kit-BL-626 bis 633): Das Kit probiert selbst aus, was sonst erst der Mensch merkt.

DER ANLASS (2026-12-27, Handabnahme, Frank-Fix und Kaskade 3 in `Feld N`)
    Der Owner fand in der Handabnahme drei Fehler, die keine Prüfrolle gemeldet hatte, darunter zwei Abstürze: eine sehr
    große Zahl, und eine Seite ohne die Datenbank. Frank behob sie in vier Minuten, aber nur für das gemeldete Beispiel;
    dieselbe Zahl mit Minus und die zweite Seite ohne Datenbank stürzten weiter ab. Beim Nachstellen verlor der Berater
    vier Minuten mit eigenen Skripten, eines davon an der Datenbank des Owners. Danach legte er ihm einen Fund noch
    einmal vor, der seit zwei Stunden überholt war. Und eine neue Spalte in einer vorhandenen Tabelle erreichte nur die
    leeren Datenbanken der Tests.

WAS DER OWNER SAGTE (2026-12-27)
    „Alles abgeschlossen, Berater angehalten, bitte analysieren und handeln.“ Und zu den vier Punkten dieser Welle:
    „Ohne weitere Nachfrage einschließlich update alles abarbeiten, so dass ich dann sofort im Projekt weitermachen
    kann.“

GEPRÜFT
    BL-626: Eine Änderung an den Tabellen kommt auch in einer Datenbank an, die es schon gibt; plan und bau halten sonst
        an und nennen das SQL. BL-627: Das Kit ruft jede Seite mit extremen Werten und ohne Datenbank auf; jeder Absturz
        wird ein Fund mit dem Test des Kits, bei Harry und nach einem Frank-Fix. BL-628: Was seit dem Abschluss erledigt
        ist, legt der Berater nicht noch einmal vor. BL-629: Das Verb seite stellt einen gemeldeten Fehler nach.
        BL-630: Ein Test, der einen Absturz in PHP zeigt, zählt als rot. BL-631: Das Kit kennt die Endung php überall.
        BL-632: Zwei Seiten zur selben Zeit bekommen nie denselben Port (gefunden von der Gegenprobe unter Last).
        BL-633: plan nimmt die Naht einer Seite an, die keine Funktion hat (gefunden in der Probe mit dem Modell).
"""
import copy
import re
import socket
import subprocess
import sys
from pathlib import Path

import absturzprobe
import altbestand
import bau
import bausteine
import fakten
import frank
import frankfix
import lmzeiten
import phpguete
import planer
import pytest
import stand
import sweep
import wissen
from test_bl487_s43_handabnahme import _antworten, _kaskade
from test_bl552_s64_spontane_frank_fixes import (  # noqa: F401
    BUCH,
    GEMELDET,
    MENSCH,
    _frankfix,
    attrappen,
    projekt,
)
from test_bl582_s84a_php_und_mariadb import (
    MARIADB,
    PHP,
    VERBINDUNG,
    _karten_projekt,
    _projekt,
    _pytest,
    _schreibe,
)

WERKBANK = Path(sweep.__file__).resolve().parent
KIT = WERKBANK.parents[1]
Z = "`" * 3


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8").stdout


def _commit(repo, nachricht="stand"):
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", nachricht)


# --- Eine kleine Vorratsliste, einmal mit sieben Abstürzen und einmal richtig ----------------------------------------

SCHEMA = """<?php
declare(strict_types=1);

function schema_anlegen(PDO $db): void
{
    $db->exec("CREATE TABLE IF NOT EXISTS vorrat (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        menge INT NOT NULL,
        ort VARCHAR(20) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci");
}
"""
VORRAT = """<?php
declare(strict_types=1);

function vorrat(PDO $db): array
{
    return $db->query('SELECT id, name, menge, ort FROM vorrat ORDER BY id')->fetchAll();
}

function vorrat_einer(PDO $db, int $id): ?array
{
    $abfrage = $db->prepare('SELECT id, name, menge, ort FROM vorrat WHERE id = ?');
    $abfrage->execute([$id]);
    return $abfrage->fetch() ?: null;
}

function vorrat_speichern(PDO $db, ?int $id, string $name, int $menge, string $ort): void
{
    if ($id === null) {
        $db->prepare('INSERT INTO vorrat (name, menge, ort) VALUES (?, ?, ?)')->execute([$name, $menge, $ort]);
    } else {
        $db->prepare('UPDATE vorrat SET name = ?, menge = ?, ort = ? WHERE id = ?')
            ->execute([$name, $menge, $ort, $id]);
    }
}

function vorrat_loeschen(PDO $db, int $id): void
{
    $db->prepare('DELETE FROM vorrat WHERE id = ?')->execute([$id]);
}
"""
EINGABE = r"""<?php
declare(strict_types=1);

const ORTE = ['Keller', 'Küche'];

function text_aus(array $quelle, string $feld): string
{
    $wert = $quelle[$feld] ?? '';
    return is_string($wert) ? trim($wert) : '';
}

function tag_aus(string $text): DateTimeImmutable
{
    return new DateTimeImmutable($text === '' ? 'now' : $text);
}

// Je Feld eine Meldung; leer, wenn alles stimmt.
function vorrat_fehler(array $e): array
{
    $fehler = [];
    if (mb_strlen($e['name']) > 100) {
        $fehler['name'] = 'Der Name hat höchstens 100 Zeichen';
    }
    if (!preg_match('/^\d{1,19}$/', $e['menge'])) {
        $fehler['menge'] = "Keine Menge: {$e['menge']}";
    }
    if (!in_array($e['ort'], ORTE, true)) {
        $fehler['ort'] = "Kein Ort: {$e['ort']}";
    }
    return $fehler;
}
"""
KOPF = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/vorrat.php';
require_once __DIR__ . '/logik/eingabe.php';

"""
FORMULAR = """
<ul class="fehler">
<?php foreach ($fehler as $meldung): ?>
  <li><?= htmlspecialchars($meldung) ?></li>
<?php endforeach; ?>
</ul>
<form method="post" action="">
  <label>Name <input name="name" value="<?= htmlspecialchars($e['name']) ?>"></label>
  <label>Menge <input name="menge" value="<?= htmlspecialchars($e['menge']) ?>"></label>
  <label>Ort <select name="ort">
    <?php foreach (ORTE as $o): ?>
      <option value="<?= htmlspecialchars($o) ?>"<?= $o === $e['ort'] ? ' selected' : '' ?>>
        <?= htmlspecialchars($o) ?></option>
    <?php endforeach; ?>
  </select></label>
  <button type="submit">Speichern</button>
</form>
"""
SPEICHERN = """    $e = ['name' => text_aus($_POST, 'name'), 'menge' => text_aus($_POST, 'menge'),
        'ort' => text_aus($_POST, 'ort')];
    $fehler = vorrat_fehler($e);
    if ($fehler === []) {
        vorrat_speichern($db, ID, $e['name'], (int) $e['menge'], $e['ort']);
        header('Location: /index.php', true, 303);
        exit;
    }
    http_response_code(422);
"""
INDEX = KOPF + """$db = verbindung();
$seit = tag_aus(text_aus($_GET, 'seit'));
$liste = vorrat($db);
?>
<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Vorrat</title></head><body>
<h1>Vorrat seit <?= htmlspecialchars($seit->format('d.m.Y')) ?></h1>
<form method="get" action="/index.php"><label>Seit <input name="seit" value=""></label><button>Zeigen</button></form>
<p><a href="/neu.php">Neu</a> <a href="/bericht.php">Bericht</a> <a href="/melden.php">Melden</a>
<a href="https://example.org/hilfe.php">Hilfe</a></p>
<ul>
<?php foreach ($liste as $v): ?>
  <li><?= htmlspecialchars($v['name']) ?> <?= htmlspecialchars(str_repeat('*', intdiv(100, strlen($v['name'])))) ?>
    <a href="/aendern.php?id=<?= htmlspecialchars((string) $v['id']) ?>">ändern</a>
    <form method="post" action="/loeschen.php">
      <input type="hidden" name="id" value="<?= htmlspecialchars((string) $v['id']) ?>"><button>Löschen</button>
    </form></li>
<?php endforeach; ?>
</ul>
</body></html>
"""
NEU = KOPF + """$db = verbindung();
$e = ['name' => '', 'menge' => '', 'ort' => 'Keller'];
$fehler = [];
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
""" + SPEICHERN.replace("ID", "null") + """}
?>
<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Neu</title></head><body>
<h1>Neuer Vorrat</h1>""" + FORMULAR + """</body></html>
"""
AENDERN = KOPF + """$db = verbindung();
$id = (int) text_aus($_GET, 'id');
$v = vorrat_einer($db, $id);
$e = ['name' => $v['name'], 'menge' => (string) $v['menge'], 'ort' => $v['ort']];
$fehler = [];
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
""" + SPEICHERN.replace("ID", "$id") + """}
?>
<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Ändern</title></head><body>
<h1>Vorrat ändern</h1>""" + FORMULAR + """</body></html>
"""
LOESCHEN = KOPF + """if ($_SERVER['REQUEST_METHOD'] !== 'POST') {
    http_response_code(405);
    exit('Nur mit dem Knopf in der Liste.');
}
$db = verbindung();
vorrat_loeschen($db, (int) text_aus($_POST, 'id'));
header('Location: /index.php', true, 303);
exit;
"""
BERICHT = KOPF + """$db = verbindung();
$groesste = max(array_column(vorrat($db), 'menge'));
?>
<!doctype html>
<html lang="de"><head><meta charset="utf-8"><title>Bericht</title></head><body>
<p>Die größte Menge: <?= htmlspecialchars((string) $groesste) ?></p>
</body></html>
"""
MELDEN = """<?php
declare(strict_types=1);

exec('touch MARKE');
?>
<p>Gemeldet.</p>
"""
KAPUTT = {"src/daten/schema.php": SCHEMA, "src/daten/verbindung.php": VERBINDUNG, "src/daten/vorrat.php": VORRAT,
          "src/logik/eingabe.php": EINGABE, "src/index.php": INDEX, "src/neu.php": NEU, "src/aendern.php": AENDERN,
          "src/loeschen.php": LOESCHEN, "src/bericht.php": BERICHT}
SCHUTZ = """try {
    $db = verbindung();
} catch (PDOException) {
    http_response_code(503);
    exit('Die Datenbank ist nicht erreichbar.');
}
"""


def _richtig():
    """Dieselbe Anwendung, wie Frank sie nach allen Funden hinterlässt."""
    dateien = {k: v.replace("$db = verbindung();\n", SCHUTZ) if k.count("/") == 1 else v for k, v in KAPUTT.items()}
    dateien["src/logik/eingabe.php"] = (
        EINGABE.replace("if (mb_strlen($e['name']) > 100)", "if ($e['name'] === '' || mb_strlen($e['name']) > 100)")
        .replace("höchstens 100", "1 bis 100").replace(r"\d{1,19}", r"\d{1,6}")
        .replace("$text === '' ? 'now' : $text", "preg_match('/^\\d{4}-\\d{2}-\\d{2}$/', $text) ? $text : 'now'"))
    dateien["src/aendern.php"] = dateien["src/aendern.php"].replace("$v = vorrat_einer($db, $id);\n", (
        "$v = vorrat_einer($db, $id);\nif ($v === null) {\n    http_response_code(404);\n"
        "    exit('Diesen Vorrat gibt es nicht.');\n}\n"))
    dateien["src/bericht.php"] = BERICHT.replace("max(array_column(vorrat($db), 'menge'))",
                                                 "max([0, ...array_column(vorrat($db), 'menge')])").replace(
        "$db = verbindung();\n", SCHUTZ)
    return dateien


@pytest.fixture(scope="module")
def gefunden(tmp_path_factory):
    """Die Probe an der kaputten Fassung, einmal für alle Tests: (Ordner, Abstürze, Satz, Marke)."""
    ort = tmp_path_factory.mktemp("vorrat")
    marke = ort / "gerufen"
    _projekt(ort, {**KAPUTT, "src/melden.php": MELDEN.replace("MARKE", str(marke))})
    abstuerze, satz = absturzprobe.probe(ort)
    return ort, abstuerze, satz, marke


# --- (1) BL-626: eine Änderung an den Tabellen kommt auch beim Menschen an -------------------------------------------

def _schema(spalten="", danach="", weg=""):
    text = SCHEMA.replace("        ort VARCHAR(20) NOT NULL\n", f"        ort VARCHAR(20) NOT NULL{spalten}\n")
    text = text.replace(weg, "") if weg else text
    return text.replace('COLLATE=utf8mb4_unicode_ci");\n', f'COLLATE=utf8mb4_unicode_ci");\n{danach}')


def _exec(sql):
    return f'    $db->exec("{sql}");\n'


@pytest.fixture
def vorrat(git_repo):
    """Das Projekt nach Kaskade 1, committet: Beim Menschen gibt es die Tabelle vorrat."""
    _projekt(git_repo, _richtig())
    _commit(git_repo, "kaskade 1")
    return git_repo


ART = ",\n        art VARCHAR(30) NOT NULL DEFAULT ''"
ART_SQL = "ALTER TABLE vorrat ADD COLUMN IF NOT EXISTS art VARCHAR(30) NOT NULL DEFAULT ''"


@MARIADB
@pytest.mark.parametrize("neu, satz", [
    (_schema(ART, _exec(ART_SQL)), ""),
    (_schema(ART), f"Dort fehlt in vorrat die Spalte art: {ART_SQL}."),
    (_schema(ART, _exec(ART_SQL.replace("IF NOT EXISTS ", ""))),
     "Schon eine leere Datenbank nimmt deinen Code nicht an: PDOException: "),
    (_schema(danach=_exec(ART_SQL.replace("IF NOT EXISTS ", ""))), "Dort läuft dein Code nur einmal: PDOException: "),
    (_schema(",\n        bis DATE NOT NULL"),
     "ALTER TABLE vorrat ADD COLUMN IF NOT EXISTS bis DATE NULL (für die Zeilen, die es schon gibt, hat niemand einen "
     "Wert;"),
    (_schema(",\n        bis DATE NOT NULL", _exec("ALTER TABLE vorrat ADD COLUMN IF NOT EXISTS bis DATE NOT NULL")),
     "steht vorrat.bis danach auf 0000-00-00: Erlaube NULL"),
    (_schema().replace("menge INT", "menge BIGINT"),
     "Dort ist vorrat.menge noch INT NOT NULL, nicht BIGINT NOT NULL: ALTER TABLE vorrat MODIFY COLUMN menge BIGINT "
     "NOT NULL."),
    (_schema().replace("name VARCHAR(100)", "bezeichnung VARCHAR(100)"),
     "ALTER TABLE vorrat CHANGE COLUMN IF EXISTS name bezeichnung VARCHAR(100) NOT NULL, so bleiben ihre Werte."),
    (_schema(danach=_exec("ALTER TABLE vorrat DROP COLUMN IF EXISTS ort"), weg=",\n        ort VARCHAR(20) NOT NULL"),
     "Der Wert, der in vorrat.ort stand, ist danach weg: Lass die Spalte stehen"),
    (_schema().replace("    $db->exec", "    $db->exec('DROP TABLE IF EXISTS vorrat');\n    $db->exec", 1),
     "Die Zeilen, die in vorrat standen, sind danach weg: Lass die Tabelle stehen"),
    (_schema(danach=_exec("UPDATE vorrat SET menge = menge + 1")),
     "Der Wert, der in vorrat.menge stand, ist danach ein anderer"),
    (_schema(danach=_exec("CREATE TABLE IF NOT EXISTS ort (id INT PRIMARY KEY, name VARCHAR(20) NOT NULL)")), ""),
    (_schema().replace("function schema_anlegen", "// Legt an, was fehlt.\nfunction schema_anlegen"), ""),
])
def test_was_beim_menschen_nicht_ankaeme(vorrat, neu, satz):
    _schreibe(vorrat, "src/daten/schema.php", neu)
    fehler = altbestand.pruefe(vorrat, ["src/daten/schema.php"])
    assert (satz in fehler) if satz else fehler == "", fehler
    if satz:
        assert fehler.startswith("src/daten/schema.php: Diese Tabellen gibt es beim Menschen schon, mit seinen Daten")
        assert "Schreib das SQL in schema_anlegen, gleich nach dem CREATE TABLE seiner Tabelle" in fehler


@MARIADB
def test_auch_eine_aeltere_fassung_kommt_noch_an(vorrat):
    """Der Mensch hat vielleicht eine Fassung von vor zwei Kaskaden: Jede frühere aus git zählt."""
    _schreibe(vorrat, "src/daten/schema.php", _schema(ART, _exec(ART_SQL)))
    _commit(vorrat, "kaskade 2")
    ohne = _schema(ART + ",\n        bis DATE NULL", _exec("ALTER TABLE vorrat ADD COLUMN IF NOT EXISTS bis DATE NULL"))
    _schreibe(vorrat, "src/daten/schema.php", ohne)
    fehler = altbestand.pruefe(vorrat, ["src/daten/schema.php"])
    assert "Dort fehlt in vorrat die Spalte art" in fehler and "bis" not in fehler, fehler
    beide = ohne.replace("    $db->exec(\"ALTER", _exec(ART_SQL) + "    $db->exec(\"ALTER")
    _schreibe(vorrat, "src/daten/schema.php", beide)
    assert altbestand.pruefe(vorrat, ["src/daten/schema.php"]) == ""


def test_ohne_tabelle_in_sicht_kopiert_sie_nichts(git_repo, monkeypatch):
    monkeypatch.setattr(bausteine, "kopie", lambda *_: pytest.fail("keine Kopie nötig"))
    _schreibe(git_repo, "src/logik/zahl.php", "<?php\n")
    assert altbestand.pruefe(git_repo, ["src/logik/zahl.php", "src/fehlt.php", "tests/x.py"]) == ""
    assert altbestand.pruefe(git_repo, ["src/logik/zahl.php"], [("src/logik/zahl.php", "function a() {}", ["a"])]) == ""


@MARIADB
def test_ohne_mariadb_haelt_die_pruefung_niemanden_auf(vorrat, monkeypatch, capsys):
    _schreibe(vorrat, "src/daten/schema.php", _schema(ART))
    monkeypatch.setattr(altbestand, "fehlt", lambda: "MariaDB fehlt")
    assert altbestand.pruefe(vorrat, ["src/daten/schema.php"]) == ""
    aus = capsys.readouterr()
    assert "nicht geprüft, MariaDB fehlt" in aus.out + aus.err


def _vorlage(code):
    return f"**Umsetzung:** die Tabellen.\n\n{Z}php\n{code}{Z}\n"


@MARIADB
def test_plan_nimmt_eine_vorlage_ohne_alter_nicht(vorrat):
    """Der Anlass: Die Vorlage legt die Spalte nur in leeren Datenbanken an. Das Modell bekommt das SQL genannt."""
    a = {"sprache": planer.wege.sprache("php")}
    s = {"nr": 1, "titel": "Tabellen", "datei": "src/daten/schema.php", "neu": False, "funktionen": ["schema_anlegen"]}
    ohne = _schema(ART).split("declare(strict_types=1);\n\n")[1]
    with pytest.raises(planer.NichtInForm, match=re.escape(ART_SQL)):
        planer.mit_tabellen(vorrat, a, [s], [None], s, _vorlage(ohne))
    mit = _schema(ART, _exec(ART_SQL)).split("declare(strict_types=1);\n\n")[1]
    assert planer.mit_tabellen(vorrat, a, [s], [None], s, _vorlage(mit)) == _vorlage(mit)
    assert planer.mit_tabellen(vorrat, {"sprache": planer.PY}, [s], [None], s, _vorlage(ohne)) == _vorlage(ohne)
    assert (vorrat / "src/daten/schema.php").read_text(encoding="utf-8") == SCHEMA, "der Baum bleibt, wie er ist"


def test_plan_fragt_danach_an_jeder_stelle_die_eine_vorlage_annimmt():
    quelle = (WERKBANK / "planer.py").read_text(encoding="utf-8")
    assert quelle.count("mit_tabellen(wurzel, a, schnitt, texte, s") == 5, "die Definition und vier Stellen"
    for satz in ("ALTER TABLE <tabelle> ADD COLUMN IF NOT EXISTS <spalte> <typ> NOT NULL DEFAULT <wert>",
                 "(ein Datum mit NULL statt NOT NULL)", "nimmt nie Daten weg (Kit-BL-626)"):
        assert satz in planer.VORLAGE_PHP, satz


def test_bau_haelt_den_versuch_an(monkeypatch):
    quelle = (WERKBANK / "bau.py").read_text(encoding="utf-8")
    assert 'altbestand.pruefe(wurzel, lauf.aendern) if stack == "php" else ""' in quelle
    assert 'raise _Gescheitert(f"Versuch {nr}: {tabellen}")' in quelle
    assert bau.altbestand is altbestand


# --- (2) BL-627: das Kit ruft jede Seite selbst auf ------------------------------------------------------------------

@MARIADB
def test_die_probe_findet_jede_ursache_einmal(gefunden):
    _, abstuerze, satz, marke = gefunden
    assert sorted((a.schweregrad, absturzprobe.titel(a)) for a in abstuerze) == sorted([
        ("kritisch", "/bericht.php stürzt beim Öffnen ab"),
        ("hoch", "/index.php stürzt ab, wenn name vorher einen extremen Wert bekam"),
        ("mittel", "/index.php stürzt bei manchen Werten für seit ab"),
        ("mittel", "/neu.php und /aendern.php stürzen bei manchen Werten für menge ab"),
        ("mittel", "Ohne Datenbank stürzen /bericht.php, /index.php, /neu.php, /aendern.php und /loeschen.php ab"),
        ("klein", "/aendern.php stürzt bei manchen Angaben für id in der Adresse ab")])
    assert abstuerze[0].schweregrad == "kritisch" and abstuerze[-1].schweregrad == "klein", "die schwersten zuerst"
    assert satz.startswith("Absturzprobe: 5 Seiten, 4 Formulare, ") and "6 Ursachen für einen Absturz" in satz, satz
    assert satz.endswith("nicht aufgerufen, weil dort ein Programm startet, eine Mail abgeht oder ein Dienst gefragt "
                         "wird: /melden.php"), satz
    assert not marke.exists(), "die Seite, die ein Programm startet, ruft sie nie auf"
    seit = next(a for a in abstuerze if a.faelle[0].feld == "seit")
    assert len(seit.faelle) == absturzprobe.FAELLE and len({f.wert for f in seit.faelle}) == absturzprobe.FAELLE, (
        "jede Meldung nennt einen anderen Wert, und es bleibt doch ein Fund mit mehreren Fällen")


@MARIADB
def test_der_fund_sagt_was_der_mensch_sieht_und_wo_es_hingehoert(gefunden):
    a = next(a for a in gefunden[1] if a.art == "eingabe")
    f = absturzprobe.fund(a)
    assert f["Reproschritte"] == ["/neu.php ausfüllen und abschicken: name = Test, menge = 3000000000, ort = Keller"]
    assert f["Erwartung"][0].startswith('Zusicherung "Keine Eingabe lässt /neu.php und /aendern.php abstürzen": Die '
                                        "Seite zeigt das Formular noch einmal (Status 422) mit einer Meldung")
    assert "gilt für beide Grenzen, nach oben und nach unten" in f["Erwartung"][1]
    real = " ".join(f["Realität"])
    assert real.startswith("Im Browser steht nur HTTP ERROR 500, denn PHP bricht ab: PDOException: ")
    assert "So geht es mit: /neu.php mit menge = 3000000000; /aendern.php mit menge = 3000000000." in real
    assert real.endswith("Die Spalte vorrat.menge ist INT und fasst -2147483648 bis 2147483647.")
    assert a.dateien == ["src/neu.php", "src/aendern.php", "src/logik/eingabe.php"], "die Seiten und ihre Prüfung"
    ohne = next(a for a in gefunden[1] if a.art == "ohne-db")
    assert all(d.count("/") == 1 for d in ohne.dateien), "der Schutz gehört in die Seiten"
    danach = next(a for a in gefunden[1] if a.art == "danach")
    assert danach.dateien[:3] == ["src/neu.php", "src/logik/eingabe.php", "src/index.php"]


@MARIADB
def test_jeder_test_des_kits_ist_vorher_rot_und_nachher_gruen(gefunden, tmp_path):
    ort, abstuerze, *_ = gefunden
    _projekt(tmp_path, _richtig())
    assert absturzprobe.probe(tmp_path)[0] == [], "die richtige Fassung übersteht die Probe"
    faelle = 0
    for i, a in enumerate(abstuerze, 1):
        text = absturzprobe.reproducer(a, f"HM-{i}")
        assert max(len(z) for z in text.split("\n")) <= 200 and compile(text, f"test_hm{i}.py", "exec")
        assert frank._geteilte_datei(text) is False
        faelle += len(a.faelle)
        for ziel in (ort, tmp_path):
            _schreibe(ziel, f"tests/test_hm{i}.py", text)
    vorher, nachher = _pytest(ort), _pytest(tmp_path)
    assert f"\n{faelle} failed in " in vorher.stdout, vorher.stdout[-1500:]
    assert nachher.returncode == 0 and f"\n{faelle} passed in " in nachher.stdout, nachher.stdout[-1500:]


@MARIADB
def test_eine_seite_die_erst_mit_ganz_normalen_daten_abstuerzt(tmp_path):
    """Leer geht sie auf, mit einer Zeile nicht: Das liegt an keinem extremen Wert, und so steht es im Fund."""
    zahlen = BERICHT.replace("max(array_column(vorrat($db), 'menge'))", "intdiv(100, count(vorrat($db)) - 1)")
    _projekt(tmp_path, {**_richtig(), "src/zahlen.php": zahlen.replace("$db = verbindung();\n", SCHUTZ)})
    abstuerze, _ = absturzprobe.probe(tmp_path)
    assert [absturzprobe.titel(a) for a in abstuerze] == ["/zahlen.php stürzt beim Öffnen ab"]
    assert abstuerze[0].schweregrad == "kritisch" and absturzprobe.fund(abstuerze[0])["Reproschritte"] == [
        "1. /neu.php ausfüllen und abschicken: name = Test, menge = 7, ort = Keller", "2. /zahlen.php öffnen"]
    _schreibe(tmp_path, "tests/test_hm1.py", absturzprobe.reproducer(abstuerze[0], "HM-1"))
    r = _pytest(tmp_path)
    assert "DivisionByZeroError" in r.stdout and "1 failed" in r.stdout, r.stdout[-1500:]


@MARIADB
def test_die_beispiele_der_karten_stuerzen_mit_nichts_ab(tmp_path):
    """Was die Karten zeigen, schreibt das Modell ab: Bis S89 fehlte dort die Grenze der Spalte und der Schutz ohne
    Datenbank, und beides fand der Owner in der Handabnahme."""
    _projekt(tmp_path, _karten_projekt())
    abstuerze, satz = absturzprobe.probe(tmp_path)
    assert abstuerze == [] and "2 Seiten, 1 Formular" in satz, (satz, [absturzprobe.titel(a) for a in abstuerze])


@PHP
@pytest.mark.parametrize("code, ja", [
    ("exec('ls');", True), ("\\exec('ls');", True), ("$x = `ls`;", True), ("mail('a@b.de', 'x', 'y');", True),
    ("$c = curl_init('x'); curl_exec($c);", True), ("$t = file_get_contents('https://example.org/api');", True),
    ("$db->exec('CREATE TABLE x (id INT)');", False), ("$t = file_get_contents(__DIR__ . '/x.txt');", False),
    ("// exec('ls')\n$a = 'mail(1)';", False), ("$q = 'SELECT `a` FROM `b`'; $l = 'https://example.org';", False),
])
def test_was_ausserhalb_der_kopie_ankommt(tmp_path, code, ja):
    _schreibe(tmp_path, "src/logik/x.php", f"<?php\ndeclare(strict_types=1);\n{code}\n")
    _schreibe(tmp_path, "src/index.php", "<?php\nrequire_once __DIR__ . '/logik/x.php';\n?>\n<p>Hallo</p>\n")
    assert absturzprobe.draussen(tmp_path, "/index.php") is ja


@pytest.fixture
def halb(git_repo, monkeypatch, tmp_path):
    """Die richtige Fassung mit zwei Lücken, committet, mit leerem Beutebuch."""
    dateien = _richtig()
    dateien["src/logik/eingabe.php"] = dateien["src/logik/eingabe.php"].replace(r"\d{1,6}", r"\d{1,19}")
    dateien["src/loeschen.php"] = LOESCHEN
    _projekt(git_repo, dateien)
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _commit(git_repo, "kaskade 1")
    return git_repo


MENGE = "/neu.php und /aendern.php stürzen bei manchen Werten für menge ab"
OHNE = "Ohne Datenbank stürzt /loeschen.php ab"


@MARIADB
def test_harry_meldet_jeden_absturz_mit_rotem_test_und_nie_zweimal(halb, capsys, monkeypatch):
    assert absturzprobe.harry(halb, "plans/team-kaskade-1-x.md") == 2
    aus = capsys.readouterr().out
    assert f"Absturzprobe: Fund HM-1: {MENGE}" in aus and f"Absturzprobe: Fund HM-2: {OHNE}" in aus, aus
    buch = (halb / "plans/beutebuch.md").read_text(encoding="utf-8")
    f = frank.fund(buch, "HM-1")
    assert "- **Angreifer**: Harry (lokal), Absturzprobe des Kits\n" in f["block"]
    assert f["status"].startswith("an Frank übergeben") and f["reproducer"] == "tests/test_hm1_neu.py", f
    assert frank.pruefe(f, halb)[0] == ["src/neu.php", "src/aendern.php", "src/logik/eingabe.php"]
    test = (halb / "plans/frank/hm-1/stufe-1/tests/test_hm1_neu.py").read_text(encoding="utf-8")
    assert test.startswith('"""Reproducer zu HM-1, geschrieben von der Absturzprobe des Kits (Kit-BL-627): ')
    assert _git(halb, "status", "--short") == "" and not (halb / "tests/test_hm1_neu.py").exists()
    log = _git(halb, "log", "--format=%s")
    assert f"docs(beute): Absturzprobe: HM-1 — {MENGE}" in log
    # ein zweites Mal nicht, auch nicht, was der Mensch auf überholt setzte; wohl aber, was als erledigt gilt
    abstuerze, _ = absturzprobe.probe(halb)
    monkeypatch.setattr(absturzprobe, "probe", lambda _: (copy.deepcopy(abstuerze), "Absturzprobe"))
    assert absturzprobe.harry(halb, "plans/team-kaskade-1-x.md") == 0
    assert "2 davon stehen schon im Beutebuch" in capsys.readouterr().out
    for status, titel, wieder in (("überholt (will er so)", MENGE, []), ("überholt (x)", "X", [MENGE]),
                                  ("erledigt (Frank-Fix, abc)", MENGE, [MENGE, OHNE])):
        _schreibe(halb, "plans/beutebuch.md", buch.replace(f"HM-1 — {MENGE}", f"HM-1 — {titel}", 1).replace(
            "**Status**: an Frank übergeben", f"**Status**: {status}"))
        assert [absturzprobe.titel(a) for a in absturzprobe._pruefen(halb)[0]] == wieder, status
    # ein Fund über zwei Seiten, von denen eine schon geht, gilt weiter für die andere
    _schreibe(halb, "plans/beutebuch.md", buch.replace(f"HM-2 — {OHNE}", "HM-2 — Ohne Datenbank stürzen /index.php und "
                                                                         "/loeschen.php ab", 1))
    assert absturzprobe._pruefen(halb)[0] == []


@MARIADB
def test_nach_einem_frank_fix_behebt_frank_den_rest_gleich_mit(halb, capsys):
    """Frank behob im Feld nur das gemeldete Beispiel. Hier behebt er je Fund, was sein Test verlangt."""
    richtig, gerufen = _richtig(), []

    def beheben(wurzel, hm):
        gerufen.append(hm)
        for datei in frank.pruefe(frank.fund((halb / "plans/beutebuch.md").read_text(encoding="utf-8"), hm), halb)[0]:
            _schreibe(halb, datei, richtig[datei])
        _commit(halb, f"fix: {hm}")
        return 0, f"{hm} behoben", "erledigt (Frank-Fix, abc1234)"
    assert absturzprobe.nach_fix(halb, beheben) == (["HM-1", "HM-2"], True) and gerufen == ["HM-1", "HM-2"]
    aus = capsys.readouterr().out
    assert aus.count("Nach dem Fix ruft das Kit jede Seite auf: Absturzprobe: ") == 2 and "kein Absturz" in aus, aus
    # scheitert Frank, endet es dort und sagt es
    _schreibe(halb, "src/loeschen.php", LOESCHEN)
    _commit(halb, "wieder kaputt")
    buch = (halb / "plans/beutebuch.md").read_text(encoding="utf-8")
    _schreibe(halb, "plans/beutebuch.md", buch.replace("**Status**: an Frank übergeben", "**Status**: erledigt (abc)"))
    _commit(halb, "erledigt")
    assert absturzprobe.nach_fix(halb, lambda *_: (6, "", frank.AN_MENSCH)) == ([], False)


@MARIADB
def test_mehr_als_drei_fixes_macht_es_nicht_am_stueck(gefunden, monkeypatch, capsys):
    """Ein Frank-Fix, dem noch sechs Abstürze folgen: drei gleich, den Rest meldet Harry."""
    monkeypatch.setattr(absturzprobe, "_pruefen", lambda _: (list(gefunden[1]), "Absturzprobe: …"))
    zaehler = iter(range(1, 10))
    monkeypatch.setattr(absturzprobe, "anlegen", lambda *_: (f"HM-{next(zaehler)}", "Fund"))
    assert absturzprobe.nach_fix("x", lambda _, hm: (0, "", "erledigt (x)")) == (["HM-1", "HM-2", "HM-3"], True)
    assert "Absturzprobe: 3 weitere Abstürze meldet Harry in der nächsten Kaskade" in capsys.readouterr().out


@pytest.mark.parametrize("dazu, code", [(([], True), 0), ((["HM-9"], True), 0), ((["HM-9"], False), 6)])
def test_frankfix_ruft_die_probe_nach_jedem_fix(projekt, attrappen, monkeypatch, dazu, code):  # noqa: F811
    gerufen, diagramm = [], []
    monkeypatch.setattr(absturzprobe, "nach_fix", lambda wurzel, beheben: gerufen.append(beheben) or dazu)
    monkeypatch.setattr(frankfix, "diagramm_neu", lambda wurzel, hms: diagramm.append(list(hms)))
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == code
    assert gerufen == [frankfix.beheben] and diagramm == [["HM-8", *dazu[0]]], "das Diagramm kennt alle"


def test_ohne_einen_fix_keine_probe(projekt, attrappen, monkeypatch):  # noqa: F811
    monkeypatch.setattr(absturzprobe, "nach_fix", lambda *_: pytest.fail("nichts behoben"))
    attrappen["antworten"]["anlegen"] = [(6, "HM-8: der Test schlägt ohne Fix nicht fehl")]
    _frankfix(projekt, f"Gemeldet: {GEMELDET}\n{MENSCH}")
    assert frankfix.main([], projekt) == 6


def test_harry_beginnt_damit_und_marv_nicht(git_repo, monkeypatch, capsys):
    _schreibe(git_repo, "plans/beutebuch.md", "# Beutebuch\n")
    _schreibe(git_repo, "plans/k.md", f"# K\n\n{Z}fokus\nnaht: die Liste\n{Z}\n")
    _commit(git_repo, "von")
    _schreibe(git_repo, "src/a.py", "x = 1\n")
    _commit(git_repo, "stand")
    folge = []
    monkeypatch.setattr(absturzprobe, "harry", lambda wurzel, plan: folge.append(plan) or 2)
    monkeypatch.setattr(sweep, "pruefe_punkt", lambda *_: folge.append("punkt") or ("ohne", "ohne Befund"))
    assert "Funde 2, " in sweep.sweep(git_repo, "harry", "plans/k.md", "HEAD~1")[1]
    assert folge == ["plans/k.md", "punkt"], "erst die Probe, dann das Modell"
    assert "Funde 0, " in sweep.sweep(git_repo, "marv", "plans/k.md", "HEAD~1")[1] and folge[2:] == ["punkt"]


def test_in_anderen_sprachen_oder_ohne_mariadb_haelt_sie_nichts_auf(git_repo, monkeypatch, capsys):
    monkeypatch.setattr(absturzprobe, "probe", lambda _: pytest.fail("nicht hier"))
    _schreibe(git_repo, "src/a.py", "x = 1\n")
    assert absturzprobe.harry(git_repo, "p") == 0 and capsys.readouterr().out == ""
    _projekt(git_repo, KAPUTT)
    monkeypatch.setattr(altbestand, "fehlt", lambda: "MariaDB fehlt")
    assert absturzprobe.harry(git_repo, "p") == 0
    assert capsys.readouterr().out == "Absturzprobe: nicht gelaufen, MariaDB fehlt (Kit-BL-627)\n"
    monkeypatch.setattr(altbestand, "fehlt", lambda: "")
    monkeypatch.setattr(absturzprobe, "probe", lambda _: 1 / 0)
    assert absturzprobe.harry(git_repo, "p") == 0
    assert "nicht gelaufen, ZeroDivisionError" in capsys.readouterr().out


# --- (3) BL-629: einen gemeldeten Fehler in Sekunden nachstellen -----------------------------------------------------

@pytest.fixture(scope="module")
def kaputt(tmp_path_factory):
    ort = tmp_path_factory.mktemp("kaputt")
    _projekt(ort, KAPUTT)
    return ort


@MARIADB
@pytest.mark.parametrize("werte, ohne, code, saetze", [
    (["/neu.php", "menge=3000000000"], False, 6, [
        "/neu.php abgeschickt mit name=Test, ort=Keller, menge=3000000000 (vom Kit ausgefüllt: name=Test, ort=Keller):",
        "Absturz, im Browser steht nur HTTP ERROR 500. PDOException: ", "(src/daten/vorrat.php, Zeile 19)"]),
    (["/neu.php", "menge=5", "name=Brot"], False, 0, [
        "Status 303, weiter zu /index.php.", "In der Datenbank neu: vorrat: id=1, name=Brot, menge=5, ort=Keller",
        "/index.php geöffnet:", "Status 200. Im Browser steht: Vorrat seit "]),
    (["/neu.php", "menge=viel"], False, 0, ["Status 422. Im Browser steht: Neuer Vorrat · Keine Menge: viel",
                                           "In der Datenbank neu: nichts"]),
    (["/neu.php", "name=Brot", "/aendern.php?id=1", "menge=9"], False, 0, [
        "/aendern.php?id=1 abgeschickt mit name=Brot, ort=Keller, menge=9 (vom Kit ausgefüllt: name=Brot, ort=Keller):",
        "In der Datenbank neu: vorrat: id=1, name=Brot, menge=9, ort=Keller; nicht mehr da: 1"]),
    (["/neu.php", "name=Brot", "/loeschen.php", "id=1"], False, 0, ["In der Datenbank neu: nichts; nicht mehr da: 1"]),
    (["/index.php"], True, 6, ["ohne Datenbank, als liefe MariaDB nicht", "/index.php geöffnet:",
                               "Absturz, im Browser steht nur HTTP ERROR 500. PDOException: "]),
    (["/index.php", "seit=abc"], False, 6, ["/index.php?seit=abc geöffnet:", "DateMalformedStringException"]),
])
def test_seite_zeigt_was_der_mensch_saehe(kaputt, capsys, werte, ohne, code, saetze):
    assert absturzprobe.seite_main(werte, kaputt, ohne) == code
    aus = capsys.readouterr().out
    assert "die des Menschen bleibt unberührt (Kit-BL-629)" in aus
    for satz in saetze:
        assert satz in aus, (satz, aus)


@MARIADB
def test_ohne_datenbank_auch_eine_seite_die_vorher_daten_braucht(tmp_path, capsys):
    """/aendern.php?id=1 zeigt sein Formular nur, wenn es die Zeile gibt: Dafür läuft der Aufruf davor mit Datenbank,
    der, um den es geht, ohne."""
    _projekt(tmp_path, _richtig())
    assert absturzprobe.seite_main(["/neu.php", "name=Brot", "/aendern.php?id=1", "menge=9"], tmp_path, True) == 0
    aus = capsys.readouterr().out
    assert "/aendern.php?id=1 abgeschickt mit name=Brot, ort=Keller, menge=9 (vom Kit ausgefüllt: " in aus, aus
    assert aus.count("Status 503. Im Browser steht: Die Datenbank ist nicht erreichbar.") == 2, aus


@pytest.mark.parametrize("werte", [[], ["menge=5"], ["neu.php"], ["/neu.php", "menge"]])
def test_seite_falsch_aufgerufen(kaputt, capsys, werte):
    assert absturzprobe.seite_main(werte, kaputt) == 2
    assert "Aufruf: werkbank.py seite <Seite> [<Feld>=<Wert> …]" in capsys.readouterr().err


@MARIADB
def test_die_verben_der_werkbank(kaputt):
    def verb(*args):
        return subprocess.run([sys.executable, str(WERKBANK / "werkbank.py"), *args], cwd=kaputt, capture_output=True,
                              text=True, encoding="utf-8", timeout=60)
    r = verb("seite", "/fehlt.php")
    assert r.returncode == 2 and "/fehlt.php gibt es nicht; es gibt /aendern.php, /bericht.php, " in r.stderr, r.stderr
    r = verb("seite", "/neu.php", "--ohne-datenbank")
    assert r.returncode == 6 and "HTTP ERROR 500" in r.stdout, r.stdout + r.stderr
    r = verb("absturzprobe")
    assert r.returncode == 6 and f"- {MENGE} (mittel). Im Browser steht nur HTTP ERROR 500" in r.stdout, r.stdout
    assert "  Nachstellen: werkbank.py seite /neu.php menge=3000000000\n" in r.stdout
    assert "  Nachstellen: werkbank.py seite /neu.php name='' /index.php\n" in r.stdout
    assert re.search(r"Nachstellen: werkbank.py seite /bericht.php --ohne-datenbank\n", r.stdout)
    assert not (kaputt / "plans").exists(), "die Liste trägt nichts ein"


# --- (4) BL-628: was erledigt ist, bleibt erledigt -------------------------------------------------------------------

BUCH_628 = """# Beutebuch

### HM-1 — Eins
- **Status**: erledigt (Frank-Fix, abc1234)

### HM-2 — Zwei
- **Status**: überholt (Verhalten steht seit dem Frank-Fix HM-1, abc1234)

### HM-3 — Drei
- **Status**: an Mensch eskaliert
"""


def _fragen(antwort):
    return "".join(f"## {n}. Frage\n\nAntwort:\n{antwort if n == 5 else 'x'}\n\n" for n in range(1, 7))


def test_was_antwort_5_noch_nennt_aber_erledigt_ist(git_repo):
    _schreibe(git_repo, "plans/beutebuch.md", BUCH_628)
    _schreibe(git_repo, "plans/kaskade-2-abschluss-fragen.md", _fragen("- Fund HM-2 (Zwei): A oder B? HM-3, HM-9."))
    erledigt = stand.seither_erledigt(git_repo, "plans/kaskade-2-abschluss-fragen.md")
    assert erledigt == [("HM-2", "überholt (Verhalten steht seit dem Frank-Fix HM-1, abc1234)")]
    assert stand.seither_erledigt(git_repo, "plans/fehlt.md") == []
    for gebucht in (True, False):
        schritt = stand.naechster_schritt("plans/k.md", {"doc": True}, 1, 1, [], False, 2, gebucht=gebucht,
                                          erledigt=erledigt)
        assert schritt.endswith(stand.OFFEN_VORLEGEN + " Schon erledigt, auch wenn Antwort 5 sie noch nennt: HM-2: "
                                "überholt (Verhalten steht seit dem Frank-Fix HM-1, abc1234). Das legst du ihm nicht "
                                "noch einmal vor (Kit-BL-628)."), schritt


def test_stand_sagt_es_nach_dem_abschluss(git_repo, capsys):
    _kaskade(git_repo, 1)
    _antworten(git_repo, 1, "A")
    fragen = git_repo / "plans/kaskade-1-abschluss-fragen.md"
    _schreibe(git_repo, "plans/beutebuch.md", BUCH_628)
    _schreibe(git_repo, "plans/kaskade-1-abschluss-fragen.md", _fragen("- HM-2 ist offen: A oder B?"))
    _commit(git_repo, "docs(plan): Fragen")
    assert stand.stand(git_repo) == 0 and fragen.is_file()
    aus = capsys.readouterr().out
    assert "Schon erledigt, auch wenn Antwort 5 sie noch nennt: HM-2: überholt (" in aus, aus


def test_auch_die_belege_des_naechsten_abschlusses_sagen_es(git_repo, monkeypatch, capsys):
    _schreibe(git_repo, "plans/beutebuch.md", BUCH_628)
    _schreibe(git_repo, "plans/kaskade-2-abschluss-fragen.md", _fragen("- Fund HM-2 und HM-3."))
    _schreibe(git_repo, "plans/team-kaskade-3-x.md", "# Kaskade 3\n")
    _commit(git_repo)
    monkeypatch.setattr(fakten, "WURZEL", git_repo)
    fakten.vorige({"n": 3, "plan": "plans/team-kaskade-3-x.md"}, "je Punkt ein Urteil")
    aus = capsys.readouterr().out
    assert ("- HM-2 steht dort noch; heute ist er überholt (Verhalten steht seit dem Frank-Fix HM-1, abc1234): keine "
            "Frage an den Menschen mehr (Kit-BL-628).") in aus, aus
    assert "- HM-3 steht" not in aus


# --- (5) BL-630 und BL-631: ein Absturz in PHP zählt als rot, und php ist überall eine Endung ------------------------

ORT_SEITE = "tests/test_hm1_neu.py:9: in test_x\n    seite(\"/neu.php\")\ntests/phpbruecke.py:360: in seite\n"


@pytest.mark.parametrize("nachricht, selbst", [
    ("phpbruecke.PhpFehler: PDOException: Out of range value for column 'menge'", False),
    ("PhpFehler: TypeError: f(): Argument #1 must be of type int, string given", False),
    ("RuntimeError: die Brücke zu PHP scheiterte (Code 255)", False),
    ("phpbruecke.PhpFehler: BadFunctionCallException: Die Funktion fehlt gibt es nicht in src/x.php", True),
    ("phpbruecke.PhpFehler: PDOException: x — Der Test gab kein db= mit: Ein Test, der die Datenbank braucht", True),
    ("KeyError: 'menge'", True),
])
def test_ein_absturz_der_seite_ist_kein_fehler_des_tests(tmp_path, nachricht, selbst):
    text = ORT_SEITE + "E   " + nachricht
    assert bausteine.an_sich_selbst(text, nachricht, ["tests/test_hm1_neu.py"], tmp_path) is selbst


@pytest.mark.parametrize("block, zaehlt", [
    ("- **Realität**: Ohne Datenbank steht nur HTTP ERROR 500.", True),
    ("- **Realität**: Ist die Datenbank nicht erreichbar, stürzt die Seite ab.", True),
    ("- **Realität**: Die Summe in der Datenbank ist falsch.", False), ("", False),
])
def test_ohne_datenbank_zaehlt_nur_wenn_es_um_sie_geht(block, zaehlt):
    erg = {"code": 1, "gescheitert": 1, "an_sich": ["test_x: PhpFehler: x — Der Test gab kein db= mit: Ein Test, …"]}
    assert (frank._urteil(erg, block) is None) is zaehlt
    assert frank._urteil({**erg, "an_sich": ["test_x: KeyError: 1"]}, block) is not None, "alles andere bleibt"


def test_der_auftrag_bringt_dem_architekten_die_dateien_in_php_mit(git_repo):
    """Bis S89 sah plan in einem Projekt in PHP keine Datei, die der Auftrag nennt: nur ihre Übersicht."""
    _projekt(git_repo, KAPUTT)
    _schreibe(git_repo, "plans/team-kaskade-2-x/auftrag.md", (
        "Plan: Kaskade 2 — X\nTyp: Bau\nAuftrag: Neu.\nVorbild: keins\n\n---\n\n## Lage\n\n- `src/index.php` zeigt die "
        "Liste aus `src/daten/vorrat.php`; neu ist `src/fehlt.php`.\n"))
    a = planer.auftrag_lesen(git_repo, "plans/team-kaskade-2-x/auftrag.md")
    assert a["dateien"] == ["src/index.php", "src/daten/vorrat.php"]
    a["sprache"] = planer.wege.sprache("php")
    assert "function vorrat_loeschen(PDO $db, int $id): void\n{\n" in planer.anfrage_schnitt(a, git_repo)


def test_ein_doppelter_fund_in_php_wird_erkannt():
    block = ("### HM-1 — Null geht durch\n- **Status**: an Frank übergeben\n- **Erwartung**: Zusicherung \"Null ist "
             "keine Menge\": x\n- **Ort des Fixes**: `src/logik/eingabe.php`\n- **Reproducer-Test**: "
             "`tests/test_hm1_eingabe.py`\n")
    fund = {"Erwartung": ['Zusicherung "Null ist keine Menge": y']}
    assert sweep.doppel(f"# Beutebuch\n\n{block}", fund, ["src/logik/eingabe.php"]) == "HM-1"
    assert sweep.doppel(f"# Beutebuch\n\n{block}", fund, ["src/index.php"]) is None


def test_eine_datei_ist_kein_name_einer_funktion(tmp_path):
    assert frank.ort_namen("- **Ort des Fixes**: `eingabe.php`, `vorrat_fehler()` in `src/logik/eingabe.php`") == [
        "vorrat_fehler"]
    _schreibe(tmp_path, "src/index.php", "<?php\n$url = 'http://127.0.0.1:1234/v1/chat/completions';\n")
    assert lmzeiten.programm_nutzt_modell(tmp_path) is True


# --- (6) BL-632: zwei Seiten zur selben Zeit bekommen nie denselben Port ---------------------------------------------

@PHP
@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="nur unter Linux bleibt der Port reserviert")
def test_den_port_einer_seite_bekommt_kein_anderer(tmp_path):
    """Er ist belegt, solange die Seite läuft, und PHP lauscht trotzdem auf ihm."""
    _schreibe(tmp_path, "src/index.php", "<?php\ndeclare(strict_types=1);\n?>\n<p>Hallo</p>\n")
    b = altbestand.bruecke(tmp_path)
    with b._port() as port, socket.socket() as anderer:
        with pytest.raises(OSError):
            anderer.bind(("127.0.0.1", port))
    assert "<p>Hallo</p>" in b.seite("/index.php").html


@MARIADB
def test_eine_seite_die_nicht_antwortet_nennt_die_probe(tmp_path, monkeypatch):
    """Ob sie abstürzt, weiß die Probe dann nicht; verschweigen darf sie es nicht. Sie wartet nur einmal auf sie, und
    die übrigen Seiten prüft sie weiter."""
    warten = BERICHT.replace("max(array_column(vorrat($db), 'menge'))", "sleep(5)")
    _projekt(tmp_path, {**_richtig(), "src/warten.php": warten.replace("$db = verbindung();\n", SCHUTZ)})
    monkeypatch.setattr(absturzprobe, "FRIST_S", 2)
    laden, gewartet = altbestand.bruecke, []

    def zaehlend(ort):
        b = laden(ort)
        if b.seite.__name__ != "seite_gezaehlt":
            seite = b.seite

            def seite_gezaehlt(pfad, **weiter):
                gewartet.extend([pfad] if pfad.startswith("/warten.php") else [])
                return seite(pfad, **weiter)
            monkeypatch.setattr(b, "seite", seite_gezaehlt)
        return b
    monkeypatch.setattr(altbestand, "bruecke", zaehlend)
    abstuerze, satz = absturzprobe.probe(tmp_path, 30)
    assert gewartet == ["/warten.php"], "einmal"
    assert abstuerze == [] and "; ohne Antwort in 2 s: /warten.php, dort ist der Rest nicht geprüft" in satz, satz
    assert "der Rest ist nicht geprüft" not in satz.split("/warten.php")[0] and "beendet" not in satz, satz


# --- (7) BL-633: eine Seite hat keine Funktion, aber eine Naht -------------------------------------------------------

def test_plan_nimmt_die_naht_einer_seite_an():
    schnitt = [{"nr": 1, "datei": "src/logik/eingabe.php", "neu": False, "funktionen": ["vorrat_fehler"]},
               {"nr": 2, "datei": "src/neu.php", "neu": False, "funktionen": []}]
    zeilen = planer.fokus_lesen(f"{Z}fokus\nnaht: eingabe.vorrat_fehler: prüft.\nnaht: neu: speichert, was stimmt.\n{Z}",
                                schnitt)
    assert zeilen == ["naht: eingabe.vorrat_fehler: prüft.", "naht: neu.seite: speichert, was stimmt."]
    assert sweep.dateien(zeilen[1], ["src/neu.php", "src/index.php"], (".php",)) == ["src/neu.php"], "Harry sieht sie"
    with pytest.raises(planer.NichtInForm, match="nicht in der Form"):  # diese Datei hat Funktionen: welche?
        planer.fokus_lesen(f"{Z}fokus\nnaht: eingabe: prüft.\n{Z}", schnitt)


# --- (8) Karten, Vorgaben und Briefing sagen es ----------------------------------------------------------------------

@PHP
def test_der_schutz_ohne_datenbank_ist_erlaubt_und_steht_in_den_karten():
    seite = _karten_projekt()["src/index.php"]
    assert SCHUTZ in seite and phpguete.befunde(seite) == []
    assert "http_response_code(503); exit('Die Datenbank ist nicht erreichbar.');" in planer.VORLAGE_PHP
    assert "http_response_code(503); und exit('Die Datenbank ist nicht erreichbar.')" in planer.STILLES_CATCH
    datenbank = wissen.lesen("php", wissen.karte("php", "datenbank")[0])
    assert "ALTER TABLE buchung ADD COLUMN IF NOT EXISTS" in datenbank and "„Unknown column“" in datenbank
    assert "ALTER TABLE" not in _karten_projekt()["src/daten/schema.php"], "das Beispiel schriebe das Modell sonst ab"


def test_der_berater_kennt_den_befehl():
    briefing = KIT / "bootstrap" / "consultant.md"
    if not briefing.is_file():
        pytest.skip("Briefing liegt hier nicht (Installation des Projekts)")
    text = " ".join(briefing.read_text(encoding="utf-8").split())
    assert ("mit `{{PYTHON}} team/werkbank/werkbank.py seite /<seite>.php <feld>=<wert>` auf: das Formular mit diesen "
            "Werten, in einer Kopie mit leerer Datenbank") in text
    assert ("Eigene Skripte schreibst du dafür nicht, und die Datenbank des Menschen fasst du nie an (Kit-BL-629)."
            in text)
    assert "was so noch abstürzt, behebt Frank gleich mit (Kit-BL-627)" in text
