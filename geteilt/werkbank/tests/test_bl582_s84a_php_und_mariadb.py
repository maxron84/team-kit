"""Skizze H, Welle S84a (Kit-BL-582): Die Werkbank lernt PHP mit MariaDB — der Stack, die Teile einer Datei, die
Brücke mit einer Datenbank zum Wegwerfen, Plan, Bau, Testschreiber, Prüfrollen, Diagramm, Handabnahme und Installer.

DER ANLASS
    Der Owner am 2026-12-23: „PHP vor Dart Flutter, also im nächsten Projekt.“ Die Probe (Welle S80) löste zehn von
    zehn Aufgaben. Am 2026-12-25, nach dem Abschluss des ersten Projekts in JavaScript, gefragt, wie das nächste
    aussieht (Seiten, die PHP baut, mit einer Datenbank), wörtlich: „Ja genau aber mit MariaDb statt sqlite.“ Der Weg
    wie in JavaScript: Das Produkt ist PHP 8.4 ohne Composer (Seiten in src/, Funktionen in src/logik/, die Datenbank
    in src/daten/), die Tests bleiben pytest und rufen den Code über die Brücke zu PHP (php/phpbruecke.py und
    php/phpbruecke.php, im Projekt unter tests/). Weil MariaDB ein Server ist und keine Datei, startet die Brücke für
    die Tests einen eigenen Server in einem Ordner unter /tmp, ohne root und ohne Netz; die Datenbank des Menschen
    fasst kein Test an.

WAS HIER GEPRUEFT WIRD
    (1) Die Tabelle der Sprachen trägt php, mit dem Stil als ganzer Datei.
    (2) phpteile zerlegt eine Datei mit dem Tokenizer von PHP: Kopf, require_once, const, function, class (mit
        Attributen), Kommentare darüber; setzt Vorlagen ein wie jsteile; eine Seite als Ganzes; Zeichenketten, Muster,
        Maske und php -l.
    (3) phpguete: die Mindestqualität ohne Composer.
    (4) Die Brücke: rufe, PhpFehler, strict_types, NaN, die Datenbank zum Wegwerfen, abfrage, seite mit Formular,
        Weiterleitung, Escaping und Warnungen.
    (5) Plan: Vorgaben für PHP, die Ordner, eine Seite ohne funktion, die Form einer Vorlage, die Namen im Zaun.
    (6) Selbstprüfung, Testschreiber, Bau, Frank, Harry und Marv, Axel, Aushärtung, Diagramm und Handabnahme kennen PHP.
    (7) install --lokal mit der Sprache php legt die Brücke an und schützt einstellungen.ini vor git.
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import abnahmetest
import aufbau_sprachen
import aushaertung
import bau
import bauauftrag
import frank
import guete
import handabnahme
import phpguete
import phpteile
import planer
import pytest
import selbstpruefung
import sweep
import wege
import wissen
from attrappe_server import Attrappe
from test_bau import PLAN, Umg, _commit, _git, _schreibe, antwort_strom, eigen

WERKBANK = Path(bau.__file__).resolve().parent
PHP_ORDNER = WERKBANK / "php"
KIT = WERKBANK.parents[1]
PHP = pytest.mark.skipif(shutil.which("php") is None, reason="PHP fehlt")
MARIADB = pytest.mark.skipif(shutil.which("php") is None or shutil.which("mariadb-install-db") is None
                             or not any(Path(o, "mariadbd").is_file() for o in ("/usr/sbin", "/usr/local/sbin"))
                             and shutil.which("mariadbd") is None, reason="PHP oder MariaDB fehlt")

GELD = """<?php
declare(strict_types=1);

// Beträge in Cent als Text und zurück.
function betrag_text(int $cent): string
{
    $vorzeichen = $cent < 0 ? '-' : '';
    $cent = abs($cent);
    return $vorzeichen . number_format(intdiv($cent, 100), 0, ',', '.') . ',' . sprintf('%02d', $cent % 100) . ' €';
}

function betrag_aus_text(string $text): int
{
    if (!preg_match('/^\\s*(-?)(\\d{1,9})(?:,(\\d{1,2}))?\\s*$/', $text, $m)) {
        throw new InvalidArgumentException("Kein Betrag: $text");
    }
    $cent = (int) $m[2] * 100 + (int) str_pad($m[3] ?? '0', 2, '0');
    return $m[1] === '-' ? -$cent : $cent;
}
"""
SCHEMA = """<?php
declare(strict_types=1);

function schema_anlegen(PDO $db): void
{
    $db->exec('CREATE TABLE IF NOT EXISTS buchung (
        id INT AUTO_INCREMENT PRIMARY KEY,
        datum DATE NOT NULL,
        betrag_cent INT NOT NULL,
        text VARCHAR(200) NOT NULL
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci');
}
"""
VERBINDUNG = """<?php
declare(strict_types=1);

require_once __DIR__ . '/schema.php';

function verbindung(): PDO
{
    $dsn = getenv('DB_DSN') ?: '';
    $benutzer = getenv('DB_BENUTZER') ?: '';
    $passwort = getenv('DB_PASSWORT') ?: '';
    if ($dsn === '') {
        $einstellungen = parse_ini_file(dirname(__DIR__, 2) . '/einstellungen.ini') ?: [];
        $dsn = $einstellungen['dsn'] ?? '';
        $benutzer = $einstellungen['benutzer'] ?? '';
        $passwort = $einstellungen['passwort'] ?? '';
    }
    $db = new PDO($dsn, $benutzer, $passwort, [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);
    schema_anlegen($db);
    return $db;
}
"""
BUCHUNGEN = """<?php
declare(strict_types=1);

function buchung_anlegen(PDO $db, string $datum, int $betrag_cent, string $text): int
{
    $abfrage = $db->prepare('INSERT INTO buchung (datum, betrag_cent, text) VALUES (?, ?, ?)');
    $abfrage->execute([$datum, $betrag_cent, $text]);
    return (int) $db->lastInsertId();
}

function buchungen(PDO $db): array
{
    return $db->query('SELECT id, datum, betrag_cent, text FROM buchung ORDER BY datum DESC, id DESC')->fetchAll();
}
"""
INDEX = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/buchungen.php';
require_once __DIR__ . '/logik/geld.php';

$liste = buchungen(verbindung());
?>
<!doctype html>
<html lang="de">
<head><meta charset="utf-8"><title>Haushaltsbuch</title></head>
<body>
<h1>Haushaltsbuch</h1>
<ul>
<?php foreach ($liste as $b): ?>
  <li><?= htmlspecialchars($b['text']) ?>: <?= betrag_text((int) $b['betrag_cent']) ?></li>
<?php endforeach; ?>
</ul>
</body>
</html>
"""
NEU = """<?php
declare(strict_types=1);

require_once __DIR__ . '/daten/verbindung.php';
require_once __DIR__ . '/daten/buchungen.php';
require_once __DIR__ . '/logik/geld.php';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    buchung_anlegen(verbindung(), $_POST['datum'], betrag_aus_text($_POST['betrag']), $_POST['text']);
    header('Location: /index.php', true, 303);
    exit;
}
echo 'nur POST';
"""
TESTS = """import math

import pytest
from phpbruecke import DB, BrueckenFehler, PhpFehler, abfrage, datenbank, rufe, seite


def test_betrag():
    assert rufe("src/logik/geld.php", "betrag_text", -123456) == "-1.234,56 €"
    assert rufe("src/logik/geld.php", "betrag_aus_text", "-12,3") == -1230


def test_fehler_und_strenge_typen():
    with pytest.raises(PhpFehler, match="InvalidArgumentException: Kein Betrag: zwölf"):
        rufe("src/logik/geld.php", "betrag_aus_text", "zwölf")
    with pytest.raises(PhpFehler, match="TypeError"):
        rufe("src/logik/geld.php", "betrag_text", "12")
    with pytest.raises(PhpFehler, match="BadFunctionCallException: Die Funktion fehlt gibt es"):
        rufe("src/logik/geld.php", "fehlt")
    with pytest.raises(PhpFehler, match="ErrorException: Undefined array key 0"):  # eine Warnung ist ein Fehler
        rufe("src/logik/liste.php", "erster", [])


def test_was_die_bruecke_traegt():
    assert math.isnan(rufe("src/logik/geld.php", "fdiv", 0.0, 0.0))
    assert rufe("src/logik/geld.php", "fdiv", 1.0, 0.0) == math.inf
    with pytest.raises(BrueckenFehler, match="set geht nicht"):
        rufe("src/logik/geld.php", "count", {1, 2})


def test_ohne_datenbank_kein_db():
    with pytest.raises(PhpFehler, match="keine Datenbank"):
        rufe("src/daten/schema.php", "schema_anlegen", DB)


def test_datenbank():
    with datenbank() as db:
        rufe("src/daten/schema.php", "schema_anlegen", DB, db=db)
        nummer = rufe("src/daten/buchungen.php", "buchung_anlegen", DB, "2026-12-25", -1234, "Brötchen", db=db)
        assert abfrage(db, "SELECT betrag_cent, text FROM buchung WHERE id = ?", nummer) == [
            {"betrag_cent": -1234, "text": "Brötchen"}]
    name = db.name
    with datenbank() as zweite:
        assert zweite.name != name
        assert abfrage(zweite, "SELECT COUNT(*) AS n FROM information_schema.schemata WHERE schema_name = ?",
                       name) == [{"n": 0}], "nach dem with ist die erste weg"


def test_jeder_test_hat_seine_eigene_datenbank():
    with datenbank() as db:
        rufe("src/daten/schema.php", "schema_anlegen", DB, db=db)
        assert abfrage(db, "SELECT COUNT(*) AS n FROM buchung") == [{"n": 0}]


def test_seite():
    with datenbank() as db:
        antwort = seite("/neu.php", post={"datum": "2026-12-25", "betrag": "-12,34", "text": "Brötchen <b>"}, db=db)
        assert antwort.status == 303 and antwort.weiter == "/index.php"
        html = seite("/index.php", db=db).html
    assert "Brötchen &lt;b&gt;: -12,34 €" in html


def test_warnung_in_der_seite():
    with datenbank() as db, pytest.raises(PhpFehler, match="Undefined array key"):
        seite("/neu.php", post={"datum": "2026-12-25"}, db=db)
"""
LISTE = """<?php
declare(strict_types=1);

// Das erste Element einer Liste (ohne Prüfung: eine leere Liste ist eine Warnung von PHP).
function erster(array $liste): mixed
{
    return $liste[0];
}
"""
DATEIEN = {"src/logik/geld.php": GELD, "src/logik/liste.php": LISTE, "src/daten/schema.php": SCHEMA, "src/daten/verbindung.php": VERBINDUNG,
           "src/daten/buchungen.php": BUCHUNGEN, "src/index.php": INDEX, "src/neu.php": NEU,
           "tests/test_beispiel.py": TESTS}


def _toml(wurzel, stack):
    _schreibe(wurzel, "werkbank.toml", f'[techstack]\nstack = "{stack}"\n')


def _projekt(wurzel, dateien=None):
    """Das Beispielprojekt (ein kleines Haushaltsbuch) mit der Brücke unter tests/."""
    for name, text in (DATEIEN if dateien is None else dateien).items():
        _schreibe(wurzel, name, text)
    for name in phpteile.BRUECKE:
        ziel = Path(wurzel) / "tests" / name
        ziel.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(PHP_ORDNER / name, ziel)
    _toml(wurzel, "php")


# --- (1) die Tabelle ------------------------------------------------------------------------------------------------

def test_stack_und_tabelle(tmp_path):
    _toml(tmp_path, "php")
    assert wege.stack(tmp_path) == "php"
    s = wege.sprache("php")
    assert (s.endung, s.zaun, s.projekt, s.syntax, s.guete) == (".php", "php", "PHP", ("php", "-l"), ("phpguete",))
    assert wege.GANZE["php"] == {".css": "css"}
    assert wege.funktionen(s, "<?php\nfunction betrag_text(int $c): string\n{\n}\nconst A = 1;\n"
                              "function &ref(): array\n{\n}\n    function innen() {}\n") == ["betrag_text", "A", "ref"]
    assert wege.sprache_aus_dateien(["src/logik/geld.php"]).name == "php"
    assert "phpguete" in guete.EIGENE and guete.EIGENE["phpguete"].name == "phpguete.py"


# --- (2) die Teile einer Datei in PHP ----------------------------------------------------------------------------------

TEILE = """<?php
declare(strict_types=1);

require_once __DIR__ . '/../daten/verbindung.php';

// Die Währung.
const WAEHRUNG = '€';

/**
 * Formatiert einen Betrag.
 */
function betrag_text(int $cent): string
{
    $text = "Summe: {$cent} Cent";
    return $text . ' ' . WAEHRUNG;
}

#[Attribute]
final class Buchung
{
    public function __construct(public int $cent) {}
}

enum Art: string
{
    case Einnahme = 'ein';
}
"""


@PHP
def test_die_teile():
    alle = phpteile.teile(TEILE)
    benannt = [(t.art, t.name, t.zeilen[0]) for t in alle if t.art not in ("leer",)]
    assert benannt == [("kopf", None, "<?php"), ("kopf", None, "declare(strict_types=1);"),
                       ("import", None, "require_once __DIR__ . '/../daten/verbindung.php';"),
                       ("konstante", "WAEHRUNG", "// Die Währung."), ("funktion", "betrag_text", "/**"),
                       ("klasse", "Buchung", "#[Attribute]"), ("klasse", "Art", "enum Art: string")]
    assert "\n".join(z for t in alle for z in t.zeilen) + "\n" == TEILE, "die Teile tragen jede Zeile"
    assert phpteile.namen(TEILE) == ["WAEHRUNG", "betrag_text", "Buchung", "Art"]
    assert phpteile.code_namen("function a(): void {}\nconst B = 2;\n") == ["a", "B"], "ohne <?php oben"
    assert phpteile.code_namen("function a( {") == []


@PHP
def test_eine_seite_ist_ein_ganzes():
    assert phpteile.ist_seite(INDEX) and phpteile.ist_seite(NEU)
    assert not phpteile.ist_seite(GELD) and not phpteile.ist_seite(TEILE) and not phpteile.ist_seite("")
    assert phpteile.einsetzen(GELD, INDEX, neu=False) == INDEX, "eine Seite ersetzt"
    assert phpteile.einsetzen(INDEX, GELD, neu=False) == GELD, "eine Seite wird ersetzt"


@PHP
def test_einsetzen_nach_teilen():
    code = ("<?php\ndeclare(strict_types=1);\n\nrequire_once __DIR__ . '/geld.php';\n\n// neu\n"
            "function betrag_text(int $cent): string\n{\n    return 'x';\n}\n\nfunction neu(): int\n{\n    return 1;\n}\n\n"
            "const ZWEI = 2;\n")
    text = phpteile.einsetzen(TEILE, code, neu=False)
    zeilen = text.split("\n")
    assert zeilen[:5] == ["<?php", "declare(strict_types=1);", "",
                          "require_once __DIR__ . '/../daten/verbindung.php';", "require_once __DIR__ . '/geld.php';"]
    assert text.count("declare(strict_types=1);") == 1, "der Kopf bleibt einmal"
    assert text.index("const ZWEI = 2;") < text.index("// neu\nfunction betrag_text"), "const vor die erste Funktion"
    assert "    return 'x';" in text and "Formatiert einen Betrag" not in text, "ersetzt samt Kommentar"
    assert text.rstrip().endswith("function neu(): int\n{\n    return 1;\n}"), "eine neue hinter die letzte"
    assert phpteile.einsetzen(TEILE, "function x(): void {}\n", neu=True) == "function x(): void {}\n"


@PHP
def test_ausserhalb_und_rest():
    anders = TEILE.replace("return $text . ' ' . WAEHRUNG;", "return $text;")
    assert not phpteile.ausserhalb(TEILE, anders, ["betrag_text"])
    assert phpteile.ausserhalb(TEILE, anders.replace("case Einnahme", "case Ein"), ["betrag_text"])
    assert not phpteile.ausserhalb(TEILE, TEILE.replace("require_once __DIR__ . '/../daten/verbindung.php';",
                                                        "require_once __DIR__ . '/x.php';"), []), "import zählt nicht"
    assert phpteile._rest(TEILE, {"Buchung", "Art", "betrag_text", "WAEHRUNG"}) == []
    assert phpteile._rest("<?php\nfunction a( {", set()) is None


@PHP
def test_zeichenketten_muster_maske_und_syntax():
    code = "$t = \"Summe: {$a} und $b Cent\";\n$u = 'Ein \\'Wort\\'';\n"
    assert phpteile.zeichenketten(code) == ["Summe: ", " und ", " Cent", "Ein 'Wort'"]
    assert phpteile.muster(code) == ["Summe: <> und <> Cent", "Ein 'Wort'"]
    assert phpteile.maske("<?php\n// a == b\n$x = 'a';\n") == "<?php\n         \n$x =    ;\n"
    assert phpteile.syntaxfehler("<?php\nfunction a(): int\n{\n    return 1;\n}\n") is None
    fehler = phpteile.syntaxfehler("<?php\nfunction a( {\n")
    assert fehler.startswith("Zeile 2: Parse error: syntax error") and fehler.endswith("(in: function a( {)"), fehler


def test_ohne_php(monkeypatch):
    monkeypatch.setattr(phpteile.shutil, "which", lambda name: None)
    phpteile._lauf.cache_clear()
    with pytest.raises(phpteile.TeilFalsch, match="PHP fehlt"):
        phpteile.teile("<?php\nfunction ohne_php(): void {}\n")
    assert phpteile.syntaxfehler("<?php") == "PHP fehlt: php ist nicht im PATH."
    phpteile._lauf.cache_clear()


def test_die_vorbereitung(tmp_path):
    satz = phpteile.vorbereitung(tmp_path)
    assert satz.startswith("im Projekt in PHP fehlt") and "tests/phpbruecke.py, tests/phpbruecke.php" in satz
    _projekt(tmp_path, {})
    assert phpteile.vorbereitung(tmp_path) == ("" if shutil.which("php") else
                                               "im Projekt in PHP fehlt php (Debian, als root: apt install php-cli); "
                                               "install --lokal oder --update legt die Brücke an (Kit-BL-582)")


# --- (3) die Mindestqualität -------------------------------------------------------------------------------------------

@PHP
def test_die_mindestqualitaet():
    for text in DATEIEN.values():
        if text.startswith("<?php"):
            assert phpguete.befunde(text) == [], text[:60]
    schlecht = ("<?php\n$x = $_GET['a'];\nif ($x == 1) { var_dump($x); }\n"
                "$db->query(\"SELECT * FROM t WHERE id = $x\");\nrequire 'a.php';\n"
                "try { a(); } catch (Exception $e) {}\neval('x');\nextract($_POST);\nmysqli_connect();\n?>\n"
                "<p><?= $x ?></p>\n")
    regeln = sorted({r for _, _, r, _ in phpguete.befunde(schlecht)})
    assert regeln == [f"PHP{n:02d}" for n in range(1, 11)], regeln
    ohne_strikt = "oben fehlt declare(strict_types=1);"
    assert phpguete.befunde("<?php\n// $db->query(\"x $y\") und == im Kommentar\n") == [(1, 1, "PHP10", ohne_strikt)]


@PHP
def test_die_mindestqualitaet_als_programm(tmp_path):
    (tmp_path / "gut.php").write_text(GELD, encoding="utf-8")
    (tmp_path / "schlecht.php").write_text("<?php\nif ($a != 1) {}\n", encoding="utf-8")
    lauf = subprocess.run([sys.executable, "-B", str(WERKBANK / "phpguete.py"), "gut.php", "schlecht.php"],
                          cwd=tmp_path, capture_output=True, text=True, check=False)
    assert lauf.returncode == 1
    assert lauf.stdout.splitlines() == ["schlecht.php:1:1: PHP10 oben fehlt declare(strict_types=1);",
                                        "schlecht.php:2:8: PHP02 == und != wandeln um: nimm === und !=="]


# --- (4) die Brücke ------------------------------------------------------------------------------------------------------

def _pytest(wurzel, *was):
    ohne = {k: v for k, v in os.environ.items()
            if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER", "PYTEST_"))}
    ohne["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *(was or ("tests",))],
                          cwd=wurzel, env=ohne, capture_output=True, text=True, timeout=600, check=False)


@MARIADB
def test_die_bruecke_mit_datenbank_und_seiten(tmp_path):
    _projekt(tmp_path)
    lauf = _pytest(tmp_path)
    assert lauf.returncode == 0 and "8 passed" in lauf.stdout, lauf.stdout[-2500:] + lauf.stderr[-800:]
    assert not list(Path("/tmp").glob(f"phpbruecke-seite-*{tmp_path.name}*")), "nichts bleibt liegen"


@MARIADB
def test_der_server_hat_seinen_eigenen_ordner_fuer_zwischentabellen(monkeypatch):
    """Welle S88a (Kit-BL-618): MariaDB räumt beim Start jede Datei #sql… in seinem tmpdir weg. Im gemeinsamen /tmp
    löschten sich zwei Server, die zugleich starteten, ihre Zwischentabellen, und ein Test war rot ohne Fehler im Code."""
    sys.path.insert(0, str(PHP_ORDNER))
    try:
        import phpbruecke
    finally:
        sys.path.remove(str(PHP_ORDNER))
    befehle, echt = [], subprocess.run

    def mitlesen(befehl, *a, **k):
        befehle.append([str(b) for b in befehl])
        return echt(befehl, *a, **k)

    monkeypatch.setattr(phpbruecke.subprocess, "run", mitlesen)
    server = phpbruecke._Server()
    try:
        eigener = str(server.ordner / "tmp")
        assert f"--tmpdir={eigener}" in next(b for b in befehle if "install" in Path(b[0]).name)
        zeilen = phpbruecke.abfrage(phpbruecke.Datenbank("", server.dsn()), "SELECT @@tmpdir AS ordner")
        assert zeilen == [{"ordner": eigener}]
    finally:
        server.ende()
    assert not server.ordner.exists(), "nichts bleibt liegen"


def test_die_bruecke_ohne_mariadb(tmp_path, monkeypatch):
    sys.path.insert(0, str(PHP_ORDNER))
    try:
        import phpbruecke
    finally:
        sys.path.remove(str(PHP_ORDNER))
    monkeypatch.setattr(phpbruecke, "_programm", lambda *namen: None)
    monkeypatch.setattr(phpbruecke, "_SERVER", [])
    with pytest.raises(RuntimeError, match="MariaDB fehlt: .*als root: apt install mariadb-server"):
        phpbruecke._server()


@PHP
def test_die_meldung_ohne_datenbank_nennt_keinen_pfad(tmp_path, monkeypatch):
    """Welle S88a (Kit-BL-619): Die Vorlage der Verbindung nannte den vollen Pfad des Rechners. Ohne Zugangsdaten steht die
    Meldung im Log und, je nach PHP, im Browser, und Harry meldete das als Fund. Seit Welle S105 (Kit-BL-714) ist es
    eine PDOException: Jede Seite fängt sie und sagt, dass die Datenbank nicht erreichbar ist. Vorher zeigte sie HTTP
    500, und Harry und Marv suchten je vier Minuten nach einem Test dafür."""
    karte = (WERKBANK / "wissen" / "php" / "geruest.md").read_text(encoding="utf-8")
    (code,) = [c for c in re.findall(r"```php\n(.*?)```", karte, re.DOTALL) if "function verbindung()" in c]
    (tmp_path / "src" / "daten").mkdir(parents=True)
    (tmp_path / "src" / "daten" / "verbindung.php").write_text(code, encoding="utf-8")
    (tmp_path / "src" / "daten" / "schema.php").write_text("<?php\n", encoding="utf-8")
    (tmp_path / "start.php").write_text("<?php\nrequire __DIR__ . '/src/daten/verbindung.php';\ntry {\n    verbindung();\n"
                                        "} catch (PDOException $e) {\n    echo $e->getMessage();\n}\n", encoding="utf-8")
    monkeypatch.delenv("DB_DSN", raising=False)
    lauf = subprocess.run(["php", "start.php"], cwd=tmp_path, capture_output=True, text=True, check=False)
    assert lauf.stdout == "Keine Datenbank: DB_DSN ist leer, und einstellungen.ini fehlt oder nennt keinen dsn"


# --- (5) der Plan --------------------------------------------------------------------------------------------------------

def test_die_vorgaben_fuer_php():
    v = planer.vorgaben(wege.sprache("php"))
    assert v["schnitt"] is planer.SCHNITT_PHP and v["vorlage"] is planer.VORLAGE_PHP
    assert "eines PHP-Projekts" in v["fokus"] and "Codeblock php (bei einem Stil css);" in v["runde"]
    for teil in ("src/logik/<name>.php", "src/daten/<name>.php", "src/<name>.php für eine Seite",
                 "bei einer Seite und bei .css keine Zeile funktion"):
        assert teil in planer.SCHNITT_PHP, teil
    for teil in ("declare(strict_types=1);", "require_once __DIR__ . '/<datei>.php'", "htmlspecialchars",
                 "header('Location: /index.php', true, 303); exit;", "verbindung(): PDO", "?-Platzhalter",
                 "Geld als INT in Cent", "utf8mb4", "=== und !=="):
        assert teil in planer.VORLAGE_PHP, teil


def test_die_ordner_einer_stufe_in_php(tmp_path):
    (tmp_path / "src" / "logik").mkdir(parents=True)
    (tmp_path / "src" / "logik" / "geld.php").write_text(GELD, encoding="utf-8")
    pr, st, en = r"src", r"[A-Za-z0-9_-]", r"\.(?:php|css)"
    fehler = planer._php_datei_fehler
    assert fehler("src/logik/eingabe.php", True, "Stufe 1", tmp_path, set(), pr, st, en, (".php", ".css")) == []
    assert fehler("src/index.php", True, "Stufe 1", tmp_path, set(), pr, st, en, (".php", ".css")) == []
    assert fehler("src/stil/haupt.css", True, "Stufe 1", tmp_path, set(), pr, st, en, (".php", ".css")) == []
    satz = fehler("src/seiten/neu.php", True, "Stufe 1", tmp_path, set(), pr, st, en, (".php", ".css"))
    assert satz and "eine Seite liegt direkt in src/" in satz[0] and "(Kit-BL-582)" in satz[0]
    assert fehler("src/geld.php", False, "Stufe 2", tmp_path, set(), pr, st, en, (".php", ".css")) == [
        "Stufe 2: aendern: src/geld.php, die Datei gibt es nicht; sie liegt unter src/logik/geld.php"]
    assert planer.php_seite("src/index.php") and not planer.php_seite("src/logik/geld.php")
    assert planer._fuer(wege.sprache("php"), {"datei": "src/neu.php"}).seite
    assert not planer._fuer(wege.sprache("php"), {"datei": "src/daten/buchungen.php"}).seite
    assert planer._fuer(wege.sprache("php"), {"datei": "src/stil/a.css"}).zaun == "css"


def _vorlage(code, zaun="php"):
    return f"**Umsetzung:** baut es.\n\n```{zaun}\n{code}```\n"


@PHP
def test_die_form_einer_vorlage_in_php():
    php = wege.sprache("php")
    seite = planer._fuer(php, {"datei": "src/index.php"})
    assert planer.vorlage_lesen(_vorlage(GELD), True, php)
    assert planer.vorlage_lesen(_vorlage(INDEX), False, seite)
    assert planer.vorlage_lesen(_vorlage("function betrag_text(int $c): string\n{\n    return '';\n}\n"), False, php)
    with pytest.raises(planer.NichtInForm, match="die Datei beginnt mit <\\?php"):
        planer.vorlage_lesen(_vorlage("function a(): void\n{\n}\n"), True, php)
    with pytest.raises(planer.NichtInForm, match="besteht php -l nicht: Zeile 3: Parse error: Unclosed '{' on line 2"):
        planer.vorlage_lesen(_vorlage("function a(): void\n{\n"), False, php)
    with pytest.raises(planer.NichtInForm, match="trägt nur Deklarationen .* hier auch: echo"):
        planer.vorlage_lesen(_vorlage("function a(): void\n{\n}\n\necho 'x';\n"), False, php)
    with pytest.raises(planer.NichtInForm, match="der Codeblock ist python, nicht php"):
        planer.vorlage_lesen(_vorlage(GELD, "python"), True, php)
    assert planer.zaun_namen(_vorlage(GELD), php) == ["betrag_text", "betrag_aus_text"]
    assert planer.zaun_namen(_vorlage(INDEX), php) == []


@PHP
def test_die_uebersicht_in_php(tmp_path):
    _projekt(tmp_path, {k: v for k, v in DATEIEN.items() if k.startswith("src/")})
    zeilen = planer._datei_zeilen(tmp_path / "src/logik/geld.php", "src/logik/geld.php", wege.sprache("php"))
    assert zeilen == ["src/logik/geld.php: Beträge in Cent als Text und zurück.",
                      "  function betrag_text(int $cent): string", "  function betrag_aus_text(string $text): int"]
    assert planer._datei_zeilen(tmp_path / "src/index.php", "src/index.php", wege.sprache("php")) == [
        "src/index.php: eine Seite (PHP mit HTML, als Ganzes)"]


# --- (6) Selbstprüfung, Testschreiber, Bau und Prüfrollen ----------------------------------------------------------

@PHP
def test_die_selbstpruefung_setzt_php_ein(tmp_path):
    (tmp_path / "src" / "logik").mkdir(parents=True)
    (tmp_path / "src" / "logik" / "geld.php").write_text(GELD, encoding="utf-8")
    code = "function betrag_text(int $cent): string\n{\n    return 'neu';\n}\n"
    assert selbstpruefung._vorlagen_einsetzen(tmp_path, [("src/logik/geld.php", code, False),
                                                         ("src/index.php", INDEX, True)]) is None
    text = (tmp_path / "src" / "logik" / "geld.php").read_text(encoding="utf-8")
    assert "return 'neu';" in text and "function betrag_aus_text" in text
    assert (tmp_path / "src" / "index.php").read_text(encoding="utf-8") == INDEX
    assert selbstpruefung._zeichenketten("$t = \"Rang {$i}\";", "php") == ["Rang "]
    assert selbstpruefung.muster("$t = \"Rang {$i}. $name\";", "php") == ["Rang <>. <>"]


def test_der_testschreiber_in_php(tmp_path):
    _toml(tmp_path, "php")
    vorlage = abnahmetest.vorlage_fuer(tmp_path)
    assert vorlage is abnahmetest.AUFTRAG_TEST_PHP and "in einem PHP-Projekt" in vorlage
    for teil in ("from phpbruecke import DB, PhpFehler, abfrage, datenbank, rufe, seite", "with datenbank() as db:",
                 "datenbank ist keine Fixture, kein Parameter des Tests",
                 "rufe(\"src/daten/schema.php\", \"schema_anlegen\", DB, db=db)",
                 "seite(\"/<name>.php\", get={…}, post={…}, db=db)", "&lt;", "(Kit-BL-599)"):
        assert teil in vorlage, teil
    assert frank.testschreiber(["src/logik/geld.php"]) is frank.TESTSCHREIBER_PHP
    regeln = abnahmetest.REGELN_PHP.replace(frank.OHNE_DATENBANK, frank.FUND_OHNE_DATENBANK)  # Welle S89 (Kit-BL-621)
    assert regeln in frank.TESTSCHREIBER_PHP and "LM Studio" not in frank.TESTSCHREIBER_PHP


def test_der_testschreiber_liest_was_die_datei_laedt(tmp_path):
    _projekt(tmp_path, {k: v for k, v in DATEIEN.items() if k.startswith("src/")})
    auftrag = type("A", (), {"aendern": ["src/neu.php"], "neu": [], "aufgabe": "", "funktionen": [],
                             "abnahme": [], "bestand": []})()
    assert abnahmetest.gelesene_php(tmp_path, auftrag) == ["src/daten/verbindung.php", "src/daten/buchungen.php",
                                                           "src/logik/geld.php"]
    auftrag.aendern = ["src/daten/verbindung.php"]
    assert abnahmetest.gelesene_php(tmp_path, auftrag) == ["src/daten/schema.php"]


def test_der_bauauftrag_in_php():
    regel = bauauftrag.REGEL_PHP
    assert "declare(strict_types=1);" in regel and "htmlspecialchars" in regel and "?-Platzhaltern" in regel


@PHP
def test_frank_harry_marv_und_axel_lesen_php(tmp_path):
    _projekt(tmp_path, {k: v for k, v in DATEIEN.items() if k.startswith("src/")})
    assert sweep._knoten("src/logik/geld.php", GELD) == [("betrag_text", 4, 10), ("betrag_aus_text", 12, 19)]
    assert frank.php_datei(tmp_path, "geld") == "src/logik/geld.php"
    fund = {"block": "### HM-1 — x\n- **Erwartung**: `geld.betrag_text` liefert -12,34 €\n"}
    code = frank.code_aus_erwartung(tmp_path, fund, set())
    assert "--- src/logik/geld.php: betrag_text ---" in code and "```php" in code
    fund = {"block": "### HM-2 — x\n- **Realität**: wirft `InvalidArgumentException`\n"}
    assert "src/logik/geld.php:15: throw new InvalidArgumentException(\"Kein Betrag: $text\");" in \
        frank.raise_zeilen(tmp_path, fund)


def test_die_aushaertung_kennt_seiten():
    assert aushaertung.php_seite("src/neu.php") and not aushaertung.php_seite("src/daten/buchungen.php")
    assert planer.php_seite is aushaertung.php_seite


@PHP
def test_das_diagramm_zeigt_php(tmp_path):
    _projekt(tmp_path, {k: v for k, v in DATEIEN.items() if k.startswith("src/")})
    knoten, gruppen, kanten, fehler = aufbau_sprachen.aufbau_php(tmp_path)
    assert fehler == [] and gruppen["m__logik_geld_php"] == "src/logik/geld.php"
    assert knoten["s__index_php"] == ("Seite: src/index.php", '(["{}"])', None)
    for kante in (("s__index_php", "f__daten_buchungen_php__buchungen"), ("s__index_php", "q__http"),
                  ("s__neu_php", "f__logik_geld_php__betrag_aus_text"),
                  ("f__daten_buchungen_php__buchung_anlegen", "q__mariadb"),
                  ("f__daten_verbindung_php__verbindung", "f__daten_schema_php__schema_anlegen")):
        assert kante in kanten, kante


def test_die_handabnahme_in_php(tmp_path):
    _toml(tmp_path, "php")
    satz = handabnahme.seite(tmp_path)
    assert satz == handabnahme.SEITE_PHP.format(ordner="src")
    assert "php -S localhost:8000 -t src" in satz and "einstellungen.ini" in satz and "(Kit-BL-580)" in satz


@MARIADB
def test_bau_baut_eine_stufe_in_php(tmp_path, git_repo):
    _schreibe(git_repo, "pyproject.toml", '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n')
    _projekt(git_repo, {"src/logik/geld.php": GELD.replace("return $m[1] === '-' ? -$cent : $cent;",
                                                           "return $cent;")})
    test = ("from phpbruecke import rufe\n\n\ndef test_minus():\n"
            "    assert rufe('src/logik/geld.php', 'betrag_aus_text', '-1,5') == -150\n")
    plan = ("# Plan\n\n## Stufe 1 — Minus\n\nbetrag_aus_text kennt das Minus.\n\n```bauauftrag\n"
            "aendern: src/logik/geld.php\nfunktion: betrag_aus_text\nabnahme: tests/test_minus.py\n```\n")
    _schreibe(git_repo, PLAN, plan)
    _schreibe(git_repo, "plans/plan/stufe-1/tests/test_minus.py", test)
    _commit(git_repo, "projekt in php")
    gut = ("datei: src/logik/geld.php\n<<<<<<< SEARCH\n    return $cent;\n=======\n"
           "    return $m[1] === '-' ? -$cent : $cent;\n>>>>>>> REPLACE\n")
    umg = Umg(tmp_path, git_repo)
    with eigen(gut) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 0, r.stderr[-2500:]
    assert "-$cent : $cent;" in (git_repo / "src/logik/geld.php").read_text(encoding="utf-8")
    kaputt = gut.replace("-$cent : $cent;", "-$cent : $cent")
    _git(git_repo, "reset", "-q", "--hard", "HEAD~1")
    vorher = umg.zustand_repo()
    with Attrappe("drehbuch", drehbuch=[antwort_strom(kaputt)] * bau.VERSUCHE) as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == 6 and "Syntax: php -l src/logik/geld.php:" in r.stderr, r.stderr[-1500:]
    assert umg.zustand_repo() == vorher


def test_ohne_bruecke_lehnt_bau_ab(tmp_path, git_repo):
    _projekt(git_repo, {"src/logik/geld.php": GELD})
    (git_repo / "tests" / "phpbruecke.php").unlink()
    _schreibe(git_repo, PLAN, "# Plan\n\n## Stufe 1 — x\n\n```bauauftrag\naendern: src/logik/geld.php\n"
                              "funktion: betrag_text\nabnahme: tests/test_x.py\n```\n")
    _commit(git_repo, "ohne Brücke")
    umg = Umg(tmp_path, git_repo)
    with eigen("") as a:
        r = umg.starte(a.url, PLAN, 1)
    assert r.returncode == bau.EXIT_ABGELEHNT and "bau: abgelehnt: im Projekt in PHP fehlt" in r.stderr, \
        r.stderr[-800:]
    assert "tests/phpbruecke.php" in r.stderr


# --- (7) der Installer -----------------------------------------------------------------------------------------------

def _installiere(ziel, *argumente, umgebung=None):
    ohne = {k: v for k, v in os.environ.items()
            if not k.startswith(("CLAUDE", "TEAM_", "WERKBANK_", "OPENROUTER"))}
    ohne.update(umgebung or {})
    return subprocess.run(["bash", str(KIT / "bash" / "install.sh"), str(ziel), *argumente], env=ohne,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
                          check=False)


def test_install_lokal_mit_php(git_repo):
    if not (KIT / "bash" / "install.sh").is_file() or shutil.which("bash") is None:
        pytest.skip("install.sh liegt nur im Kit")
    r = _installiere(git_repo, "--lokal", "--nicht-interaktiv", "--ohne-selbsttest",
                     umgebung={"TEAM_INIT_SPRACHE": "php", "TEAM_INIT_ZWECK": "Ein Haushaltsbuch im Browser."})
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert 'stack = "php"' in (git_repo / "werkbank.toml").read_text(encoding="utf-8")
    for name in phpteile.BRUECKE:
        assert (git_repo / "tests" / name).read_bytes() == (PHP_ORDNER / name).read_bytes(), name
        assert (git_repo / "team" / "werkbank" / "php" / name).is_file(), name
    assert (git_repo / "team" / "werkbank" / "php" / "phpteile.php").is_file()
    assert "/einstellungen.ini" in (git_repo / ".gitignore").read_text(encoding="utf-8").split("\n")
    # ein Update legt die Brücke neu ab und trägt die Zeile in .gitignore nicht doppelt ein
    _git(git_repo, "add", "-A")
    _git(git_repo, "commit", "-qm", "installiert")
    (git_repo / "tests" / "phpbruecke.php").write_text("<?php // alt\n", encoding="utf-8")
    r = _installiere(git_repo, "--update", "--ohne-selbsttest")
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-800:]
    assert (git_repo / "tests" / "phpbruecke.php").read_bytes() == (PHP_ORDNER / "phpbruecke.php").read_bytes()
    assert (git_repo / ".gitignore").read_text(encoding="utf-8").count("/einstellungen.ini") == 1


def test_der_installer_fragt_nach_php():
    sh = KIT / "bash" / "install.sh"
    if not sh.is_file():
        pytest.skip("install.sh liegt nur im Kit")
    text = sh.read_text(encoding="utf-8")
    assert "python, bash, js, php, flutter oder powershell?" in text and "php*) printf 'php' ;;" in text
    assert "php -S localhost:8000 -t ${PRODUKTIVCODE%/}" in text and "$(apt_zeile mariadb-server)" in text


def test_die_pwsh_fassung_kennt_php():
    """Blind geschrieben (plans/windows-nachweis.md, Welle S84): die Antwort php, die Brücke, .gitignore."""
    ps1 = KIT / "pwsh" / "install.ps1"
    if not ps1.is_file():
        pytest.skip("install.ps1 liegt nur im Kit")
    text = ps1.read_text(encoding="utf-8-sig")
    assert "function Werkbank-Php {" in text and "{ $_ -like 'php*' } { return 'php' }" in text
    assert text.count("Werkbank-Php\n") + text.count("Werkbank-Php\r\n") >= 2, "frisch und im Update"
    assert "geteilt\\werkbank\\php\\$name" in text and "/einstellungen.ini" in text
    assert "python, bash, js, php, flutter oder powershell?" in text and "$Sprache -eq 'php'" in text


# --- (8) die Karten für PHP --------------------------------------------------------------------------------------------

def _karten_projekt():
    """Die Dateien des Beispielprojekts aus den Karten: je Codezaun der Pfad aus der Zeile davor (`src/…`: …)."""
    dateien = {}
    for k in wissen.index("php"):
        zeilen = wissen.lesen("php", k).split("\n")
        for i, z in enumerate(zeilen):
            if z.startswith("```") and len(z) > 3:
                m = re.match(r"`((?:src|tests)/[^`]+)`", zeilen[i - 1])
                assert m, f"{k.datei}: vor dem Codezaun steht kein Pfad: {zeilen[i - 1]!r}"
                ende = zeilen.index("```", i + 1)
                assert m.group(1) not in dateien, f"{m.group(1)} steht zweimal in den Karten"
                dateien[m.group(1)] = "\n".join(zeilen[i + 1:ende]) + "\n"
    return dateien


def test_die_karten_in_php():
    assert "php" in wissen.sprachen()
    assert sorted(k.datei for k in wissen.index("php")) == sorted(
        f"{t}.md" for t in ("geruest", "seite", "formular", "datenbank", "fehler", "tests", "stil", "fallen"))
    dateien = _karten_projekt()
    assert set(dateien) == {"src/daten/verbindung.php", "src/daten/schema.php", "src/daten/buchungen.php",
                            "src/logik/geld.php", "src/logik/datum.php", "src/logik/eingabe.php", "src/index.php",
                            "src/neu.php", "src/stil/style.css", "tests/test_haushaltsbuch.py"}
    for pfad, text in dateien.items():
        if pfad.endswith(".php") and shutil.which("php"):
            assert phpguete.befunde(text) == [], (pfad, phpguete.befunde(text))
            assert phpteile.ist_seite(text) == planer.php_seite(pfad), pfad
    karte = wissen.lesen("php", wissen.karte("php", "geruest")[0])
    assert "einstellungen.ini" in karte and "DB_DSN" in karte


@MARIADB
def test_die_beispiele_der_karten_ergeben_ein_projekt_mit_gruenen_tests(tmp_path):
    _projekt(tmp_path, _karten_projekt())
    lauf = _pytest(tmp_path)
    assert lauf.returncode == 0 and "8 passed" in lauf.stdout, lauf.stdout[-3000:] + lauf.stderr[-800:]
